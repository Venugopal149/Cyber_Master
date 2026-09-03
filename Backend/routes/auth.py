from werkzeug.security import check_password_hash, generate_password_hash

from database import get_connection


def authenticate_user(username, password):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT id, username, password, role
            FROM users
            WHERE username = %s
            """,
            (username,),
        )

        user = cursor.fetchone()

        if not user:
            return None

        # Verify the stored hashed password
        if not check_password_hash(user["password"], password):
            return None

        return {
            "id": user["id"],
            "username": user["username"],
            "role": user["role"] or "user"
        }

    finally:
        cursor.close()
        connection.close()


def register_user(username, password):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Check whether username already exists
        cursor.execute(
            "SELECT id FROM users WHERE username = %s",
            (username,),
        )

        if cursor.fetchone():
            raise ValueError("Username is already registered.")

        # Securely hash the password
        password_hash = generate_password_hash(password)

        # New registrations are normal users
        cursor.execute(
            """
            INSERT INTO users (username, password, role)
            VALUES (%s, %s, %s)
            """,
            (username, password_hash, "user"),
        )

        connection.commit()

        return {
            "id": cursor.lastrowid,
            "username": username,
            "role": "user"
        }

    finally:
        cursor.close()
        connection.close()