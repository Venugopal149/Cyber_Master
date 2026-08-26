`from database import get_connection

def get_dashboard_data():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        # Total number of users
        cursor.execute("SELECT COUNT(*) AS total_users FROM users")
        total_users = cursor.fetchone()["total_users"]

        # Number of admin users
        cursor.execute(
            "SELECT COUNT(*) AS admin_users FROM users WHERE role = %s",
            ("admin",)
        )
        admin_users = cursor.fetchone()["admin_users"]

        # Number of normal users
        cursor.execute(
            "SELECT COUNT(*) AS normal_users FROM users WHERE role = %s",
            ("user",)
        )
        normal_users = cursor.fetchone()["normal_users"]

        return {
            "total_users": total_users,
            "admin_users": admin_users,
            "normal_users": normal_users
        }

    finally:
        cursor.close()
        connection.close()