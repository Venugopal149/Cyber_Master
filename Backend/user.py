from database import get_connection


def get_all_users():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT id, username, role
            FROM users
            ORDER BY id
        """

        cursor.execute(query)
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def get_user_by_id(user_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT id, username, role
            FROM users
            WHERE id = %s
        """

        cursor.execute(query, (user_id,))
        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


def delete_user(user_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            DELETE FROM users
            WHERE id = %s
        """

        cursor.execute(query, (user_id,))
        connection.commit()

        return cursor.rowcount > 0

    finally:
        cursor.close()
        connection.close()