from database import get_connection


def login(username, password):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT id, username, role
        FROM users
        WHERE username = %s AND password = %s
    """

    cursor.execute(query, (username, password))
    user = cursor.fetchone()

    cursor.close()
    connection.close()

    return user


if __name__ == "__main__":
    result = login("admin", "admin123")
    print(result)