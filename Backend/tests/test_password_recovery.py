import hashlib
import os
import unittest
from contextlib import contextmanager
from unittest.mock import MagicMock, patch

from app import create_app
from routes import password_recovery as recovery
from werkzeug.security import check_password_hash


class PasswordRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()
        self.cursor = MagicMock()

        @contextmanager
        def database():
            yield self.cursor

        self.patches = [
            patch.object(recovery, 'database', database),
            patch.object(recovery, 'prepare_storage'),
            patch.object(recovery, 'limited', return_value=False),
            patch.object(recovery, 'mail_settings', return_value=('smtp.example.com', 'sender@example.com', 'https://cyber.example.com')),
            patch.object(recovery, 'send_reset_email'),
        ]
        self.started = [p.start() for p in self.patches]
        self.addCleanup(lambda: [p.stop() for p in reversed(self.patches)])
        self.token = 'a' * 43

    def reset(self, **overrides):
        data = dict(token=self.token, password='Unique-River!4729-Sky')
        data.update(overrides)
        return self.client.post('/api/auth/reset-password', json=data)

    def test_request_sends_token_but_only_stores_hash(self):
        self.cursor.fetchall.return_value = [dict(id=7, email='learner@example.com')]
        response = self.client.post('/api/auth/forgot-password', json={'email': 'Learner@example.com'})
        self.assertEqual(response.status_code, 200)
        email, token = self.started[4].call_args.args
        self.assertEqual(email, 'learner@example.com')
        inserts = [c.args for c in self.cursor.execute.call_args_list if 'INSERT INTO password_reset_tokens' in c.args[0]]
        self.assertEqual(inserts[0][1], (hashlib.sha256(token.encode()).hexdigest(), 7))
        self.assertNotIn(token, response.text)
        self.assertIn('INTERVAL 30 MINUTE', inserts[0][0])

    def test_unknown_email_has_same_response(self):
        self.cursor.fetchall.return_value = []
        response = self.client.post('/api/auth/forgot-password', json={'email': 'unknown@example.com'})
        self.assertEqual(response.json, dict(success=True, message=recovery.GENERIC_MESSAGE))
        self.started[4].assert_not_called()

    def test_username_sends_link_to_registered_email(self):
        self.cursor.fetchall.return_value = [dict(id=7, email='learner@example.com')]
        response = self.client.post('/api/auth/forgot-password', json={'identifier': 'Learner'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.started[4].call_args.args[0], 'learner@example.com')
        self.assertTrue(any('WHERE username=%s' in c.args[0] for c in self.cursor.execute.call_args_list))

    def test_ambiguous_username_does_not_send_link(self):
        self.cursor.fetchall.return_value = [dict(id=7, email='a@example.com'), dict(id=8, email='b@example.com')]
        response = self.client.post('/api/auth/forgot-password', json={'identifier': 'Learner'})
        self.assertEqual(response.json, dict(success=True, message=recovery.GENERIC_MESSAGE))
        self.started[4].assert_not_called()

    def test_invalid_input_and_missing_mail_configuration(self):
        for value in [None, [], {}, {'email': 'wrong'}, {'email': 'x@example.com\nBcc: other@example.com'}]:
            self.assertEqual(self.client.post('/api/auth/forgot-password', json=value).status_code, 400)
        self.started[3].side_effect = ValueError('Email not configured')
        self.assertEqual(self.client.post('/api/auth/forgot-password', json={'email': 'a@example.com'}).status_code, 503)

    def test_reset_hashes_password_and_invalidates_all_user_links(self):
        self.cursor.fetchone.return_value = {'user_id': 7}
        response = self.reset()
        self.assertEqual(response.status_code, 200)
        calls = [c.args for c in self.cursor.execute.call_args_list]
        update = next(c for c in calls if c[0].startswith('UPDATE users'))
        self.assertTrue(check_password_hash(update[1][0], 'Unique-River!4729-Sky'))
        self.assertEqual(update[1][1], 7)
        self.assertTrue(any('DELETE FROM password_reset_tokens WHERE user_id=' in c[0] for c in calls))
        lookup = next(c[0] for c in calls if c[0].startswith('SELECT user_id'))
        self.assertIn('expires_at > UTC_TIMESTAMP()', lookup)
        self.assertIn('FOR UPDATE', lookup)

    def test_expired_or_consumed_token_cannot_change_password(self):
        self.cursor.fetchone.return_value = None
        self.assertEqual(self.reset().status_code, 400)
        self.assertFalse(any(c.args[0].startswith('UPDATE users') for c in self.cursor.execute.call_args_list))

    def test_bad_token_and_weak_password_cannot_change_password(self):
        self.assertEqual(self.reset(token='bad').status_code, 400)
        self.assertEqual(self.reset(password='password').status_code, 400)
        self.assertEqual(self.reset(password='x' * 257).status_code, 400)
        self.cursor.execute.assert_not_called()

    def test_rate_limit(self):
        self.started[2].return_value = True
        self.assertEqual(self.reset().status_code, 429)
        self.assertEqual(self.client.post('/api/auth/forgot-password', json={'email': 'a@example.com'}).status_code, 429)
        self.started[4].assert_not_called()

    def test_mail_failure_does_not_expose_account(self):
        self.cursor.fetchall.return_value = [dict(id=7, email='learner@example.com')]
        self.started[4].side_effect = RuntimeError('SMTP down')
        response = self.client.post('/api/auth/forgot-password', json={'email': 'learner@example.com'})
        self.assertEqual(response.json, dict(success=True, message=recovery.GENERIC_MESSAGE))
        self.assertTrue(any('DELETE FROM password_reset_tokens WHERE token_hash=' in c.args[0] for c in self.cursor.execute.call_args_list))

    def test_reset_email_uses_configured_origin_and_tls(self):
        # Exercise the real sender separately from the route's delivery mock.
        self.patches[4].stop()
        with patch.dict(os.environ, {'CYBER_SMTP_SSL': '0', 'CYBER_SMTP_USER': 'sender', 'CYBER_SMTP_PASSWORD': 'test'}), patch.object(recovery.ssl, 'create_default_context'), patch.object(recovery.smtplib, 'SMTP') as smtp:
            recovery.send_reset_email('learner@example.com', self.token)
            server = smtp.return_value.__enter__.return_value
            server.starttls.assert_called_once()
            message = server.send_message.call_args.args[0]
            self.assertIn('https://cyber.example.com/forgot-password.html?token=' + self.token, message.get_content())


if __name__ == '__main__':
    unittest.main()
