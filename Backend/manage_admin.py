"""Promote an existing account using access to the server, never public signup."""
import argparse
from database import get_connection

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Grant administrator access to an existing account.')
    parser.add_argument('email', help='Email of the account to promote')
    args = parser.parse_args()
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute('SELECT id FROM users WHERE email=%s', (args.email.strip().lower(),))
        row = cursor.fetchone()
        if not row:
            raise SystemExit('Account not found. Register the account through the learning site first.')
        cursor.execute("UPDATE users SET role='admin' WHERE id=%s", (row[0],))
        connection.commit()
        print('Administrator access granted. Sign in again to open the admin page.')
    finally:
        cursor.close()
        connection.close()
