from database import get_connection
from werkzeug.security import generate_password_hash, check_password_hash


# =========================================================
# LOGIN
# =========================================================

def authenticate_user(email, password):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT id, username, email, password, role
            FROM users
            WHERE email = %s OR username = %s
            LIMIT 2
        """

        cursor.execute(query, (email, email))
        matches = cursor.fetchall()
        user = matches[0] if len(matches) == 1 else None

        if not user:
            return None

        stored_password = user["password"]

        # Check hashed password
        password_valid = False

        try:
            password_valid = check_password_hash(
                stored_password,
                password
            )
        except Exception:
            password_valid = False

        # Support your old accounts that may have plain passwords
        if not password_valid and stored_password == password:
            password_valid = True

        if not password_valid:
            return None

        # Never send password to frontend
        user.pop("password", None)

        return user

    finally:
        cursor.close()
        connection.close()


# =========================================================
# REGISTER
# =========================================================

def register_user(username, email, password, role="user"):
    role = "user"
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        # Check username
        cursor.execute(
            "SELECT id FROM users WHERE username = %s",
            (username,)
        )

        if cursor.fetchone():
            raise ValueError("Username already exists.")

        # Check email
        cursor.execute(
            "SELECT id FROM users WHERE email = %s",
            (email,)
        )

        if cursor.fetchone():
            raise ValueError("Email already exists.")

        # Allow only admin or user
        if role not in ("admin", "user"):
            role = "user"

        # Hash password before saving
        hashed_password = generate_password_hash(password)

        query = """
            INSERT INTO users
            (username, email, password, role)
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (
                username,
                email,
                hashed_password,
                role
            )
        )

        connection.commit()

        user_id = cursor.lastrowid

        return {
            "id": user_id,
            "username": username,
            "email": email,
            "role": role
        }

    finally:
        cursor.close()
        connection.close()


# =========================================================
# OLD LOGIN FUNCTION
# =========================================================

def login(username, password):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT id, username, email, role, password
            FROM users
            WHERE username = %s
        """

        cursor.execute(query, (username,))
        user = cursor.fetchone()

        if not user:
            return None

        stored_password = user["password"]

        password_valid = False

        try:
            password_valid = check_password_hash(
                stored_password,
                password
            )
        except Exception:
            password_valid = False

        if not password_valid and stored_password == password:
            password_valid = True

        if not password_valid:
            return None

        user.pop("password", None)

        return user

    finally:
        cursor.close()
        connection.close()


# =========================================================
# TEST
# =========================================================

if __name__ == "__main__":
    result = login("admin", "admin123")
    print(result)