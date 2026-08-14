from database import get_connection


def get_user_profile(user_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT id, username, role
            FROM users
            WHERE id = %s
        """

        cursor.execute(query, (user_id,))
        user = cursor.fetchone()

        return user

    finally:
        cursor.close()
        connection.close()


def update_username(user_id, new_username):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            UPDATE users
            SET username = %s
            WHERE id = %s
        """

        cursor.execute(query, (new_username, user_id))
        connection.commit()

        return cursor.rowcount > 0

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    print("Cyber Master - User Profile")
    print("---------------------------")

    user_id = 1

    profile = get_user_profile(user_id)

    if profile:
        print("User ID  :", profile["id"])
        print("Username :", profile["username"])
        print("Role     :", profile["role"])
    else:
        print("User not found")