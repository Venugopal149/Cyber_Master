"""Email recovery with hashed, expiring, single-use tokens."""
import hashlib
import os
import re
import secrets
import smtplib
import ssl
from email.message import EmailMessage
from urllib.parse import urlencode, urlsplit

from flask import Blueprint, current_app, jsonify, request, session
from werkzeug.security import generate_password_hash

from password_security import analyze_password
from services.admin_repository import database

recovery_bp = Blueprint('password_recovery', __name__)
GENERIC_MESSAGE = 'If that username or email belongs to an account, a reset link will arrive shortly. Check your spam folder too.'


def prepare_storage():
    # Match the existing MySQL deployment without requiring a manual migration.
    with database() as cursor:
        cursor.execute('''CREATE TABLE IF NOT EXISTS password_reset_tokens (
            token_hash CHAR(64) PRIMARY KEY, user_id INT NOT NULL,
            expires_at DATETIME NOT NULL, INDEX (user_id), INDEX (expires_at)
        ) ENGINE=InnoDB''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS password_reset_limits (
            bucket_hash CHAR(64) PRIMARY KEY, attempts INT NOT NULL,
            expires_at DATETIME NOT NULL, INDEX (expires_at)
        ) ENGINE=InnoDB''')


def limited(key, maximum):
    digest = hashlib.sha256(key.encode()).hexdigest()
    with database() as cursor:
        cursor.execute('DELETE FROM password_reset_limits WHERE expires_at <= UTC_TIMESTAMP()')
        cursor.execute('''INSERT INTO password_reset_limits VALUES (%s,1,DATE_ADD(UTC_TIMESTAMP(), INTERVAL 15 MINUTE))
            ON DUPLICATE KEY UPDATE attempts=attempts+1''', (digest,))
        cursor.execute('SELECT attempts FROM password_reset_limits WHERE bucket_hash=%s', (digest,))
        return cursor.fetchone()['attempts'] > maximum


def mail_settings():
    host = os.getenv('CYBER_SMTP_HOST', '')
    sender = os.getenv('CYBER_SMTP_FROM', '')
    base = os.getenv('CYBER_PUBLIC_URL', '').rstrip('/')
    parsed = urlsplit(base)
    if not host or not sender or parsed.scheme not in ('https', 'http') or not parsed.netloc or parsed.query or parsed.fragment:
        raise ValueError('Password recovery email is not configured. Please contact the administrator.')
    return host, sender, base


def send_reset_email(email, token):
    host, sender, base = mail_settings()
    message = EmailMessage()
    message['Subject'] = 'Reset your Cyber Master password'
    message['From'] = sender
    message['To'] = email
    link = base + '/forgot-password.html?' + urlencode({'token': token})
    message.set_content('Use this link to choose a new Cyber Master password:\n\n' + link +
                        '\n\nThis link expires in 30 minutes and can only be used once. '
                        'If you did not request this, you can ignore this email.')
    deliver_message(host, message)


def deliver_message(host, message):
    use_ssl = os.getenv('CYBER_SMTP_SSL') == '1'
    port = int(os.getenv('CYBER_SMTP_PORT', '465' if use_ssl else '587'))
    smtp = smtplib.SMTP_SSL if use_ssl else smtplib.SMTP
    options = {'context': ssl.create_default_context()} if use_ssl else {}
    with smtp(host, port, timeout=15, **options) as server:
        if not use_ssl:
            server.starttls(context=ssl.create_default_context())
        username = os.getenv('CYBER_SMTP_USER')
        if username:
            server.login(username, os.getenv('CYBER_SMTP_PASSWORD', ''))
        server.send_message(message)


@recovery_bp.post('/api/auth/forgot-password')
def forgot_password():
    data = request.get_json(silent=True)
    identifier = data.get('identifier', data.get('email')) if isinstance(data, dict) else None
    if not isinstance(identifier, str) or not 1 <= len(identifier.strip()) <= 254 or any(c in identifier for c in '\r\n'):
        return jsonify(error='Enter your username or account email.'), 400
    if ('@' in identifier or 'identifier' not in data) and not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', identifier.strip()):
        return jsonify(error='Enter a valid account email.'), 400
    identifier = identifier.strip().lower()
    try:
        mail_settings()
    except ValueError as error:
        return jsonify(error=str(error)), 503
    try:
        prepare_storage()
        if limited('request-ip:' + (request.remote_addr or ''), 20):
            return jsonify(error='Too many requests. Please try again in 15 minutes.'), 429
        if limited('recovery-account:' + identifier, 3):
            return jsonify(success=True, message=GENERIC_MESSAGE)
        token = secrets.token_urlsafe(32)
        digest = hashlib.sha256(token.encode()).hexdigest()
        with database() as cursor:
            cursor.execute('DELETE FROM password_reset_tokens WHERE expires_at <= UTC_TIMESTAMP()')
            field = 'email' if '@' in identifier else 'username'
            cursor.execute('SELECT id,email FROM users WHERE ' + field + '=%s LIMIT 2', (identifier,))
            matches = cursor.fetchall()
            if len(matches) != 1:
                return jsonify(success=True, message=GENERIC_MESSAGE)
            user = matches[0]
            cursor.execute('''INSERT INTO password_reset_tokens VALUES (%s,%s,
                DATE_ADD(UTC_TIMESTAMP(), INTERVAL 30 MINUTE))''', (digest, user['id']))
        try:
            send_reset_email(user['email'], token)
        except Exception:
            # Do not expose account existence or tokens through errors or logs.
            with database() as cursor:
                cursor.execute('DELETE FROM password_reset_tokens WHERE token_hash=%s', (digest,))
            current_app.logger.error('Password recovery email delivery failed; check SMTP settings.')
        return jsonify(success=True, message=GENERIC_MESSAGE)
    except Exception:
        return jsonify(error='Password recovery is temporarily unavailable. Please try again later.'), 503


@recovery_bp.post('/api/auth/reset-password')
def reset_password():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error='A JSON object is required.'), 400
    token, password = data.get('token'), data.get('password')
    if not isinstance(token, str) or not re.fullmatch(r'[A-Za-z0-9_-]{43}', token):
        return jsonify(error='This reset link is invalid or expired. Request a new link.'), 400
    if not isinstance(password, str) or not 8 <= len(password) <= 256:
        return jsonify(error='Use a password between 8 and 256 characters.'), 400
    analysis = analyze_password(password)
    if analysis['score'] < 50:
        return jsonify(error=analysis['recommendation']), 400
    try:
        prepare_storage()
        if limited('reset-ip:' + (request.remote_addr or ''), 20):
            return jsonify(error='Too many attempts. Please try again in 15 minutes.'), 429
        digest = hashlib.sha256(token.encode()).hexdigest()
        with database() as cursor:
            cursor.execute('''SELECT user_id FROM password_reset_tokens
                WHERE token_hash=%s AND expires_at > UTC_TIMESTAMP() FOR UPDATE''', (digest,))
            record = cursor.fetchone()
            if not record:
                return jsonify(error='This reset link is invalid or expired. Request a new link.'), 400
            cursor.execute('UPDATE users SET password=%s WHERE id=%s',
                           (generate_password_hash(password), record['user_id']))
            cursor.execute('DELETE FROM password_reset_tokens WHERE user_id=%s', (record['user_id'],))
        session.clear()
        return jsonify(success=True, message='Password updated. You can now sign in with your new password.')
    except Exception:
        return jsonify(error='Password recovery is temporarily unavailable. Please try again later.'), 503
