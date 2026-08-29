from database import get_connection


def get_all_lessons():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT id, title, short_description, content, order_number, is_active
        FROM lessons
        WHERE is_active = 1
        ORDER BY order_number ASC
    """)

    lessons = cursor.fetchall()

    cursor.close()
    connection.close()

    return lessons


def get_lesson_by_id(lesson_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT id, title, short_description, content, order_number, is_active
        FROM lessons
        WHERE id = %s AND is_active = 1
    """, (lesson_id,))

    lesson = cursor.fetchone()

    cursor.close()
    connection.close()

    return lesson