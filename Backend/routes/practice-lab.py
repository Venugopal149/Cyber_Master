from flask import Blueprint, jsonify, request
from database import get_connection


lab_bp = Blueprint("lab", __name__)


# ============================================================
# GET ALL PRACTICE LAB TOPICS
# URL: /api/lab/topics
# ============================================================

@lab_bp.get("/api/lab/topics")
def get_lab_topics():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                id,
                title,
                description,
                difficulty,
                order_number,
                is_active
            FROM lab_topics
            WHERE is_active = 1
            ORDER BY order_number ASC, id ASC
        """)

        topics = cursor.fetchall()

        return jsonify({
            "success": True,
            "topics": topics
        })

    except Exception as error:

        print("Lab topics error:", error)

        return jsonify({
            "success": False,
            "error": "Unable to load practice lab topics."
        }), 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ============================================================
# GET SINGLE PRACTICE LAB TOPIC
# URL: /api/lab/topics/<topic_id>
# ============================================================

@lab_bp.get("/api/lab/topics/<int:topic_id>")
def get_lab_topic(topic_id):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                id,
                title,
                description,
                difficulty,
                order_number,
                is_active
            FROM lab_topics
            WHERE id = %s
              AND is_active = 1
        """, (topic_id,))

        topic = cursor.fetchone()

        if not topic:

            return jsonify({
                "success": False,
                "error": "Lab topic not found."
            }), 404

        return jsonify({
            "success": True,
            "topic": topic
        })

    except Exception as error:

        print("Lab topic error:", error)

        return jsonify({
            "success": False,
            "error": "Unable to load lab topic."
        }), 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ============================================================
# SAVE LAB ATTEMPT
# URL: /api/lab/attempt
# METHOD: POST
# ============================================================

@lab_bp.post("/api/lab/attempt")
def save_lab_attempt():

    payload = request.get_json(
        silent=True
    ) or {}

    user_id = payload.get("user_id")
    topic_id = payload.get("topic_id")
    score = payload.get("score", 0)
    max_score = payload.get("max_score", 100)
    completed = payload.get("completed", False)

    if not user_id:

        return jsonify({
            "success": False,
            "error": "User ID is required."
        }), 400

    if not topic_id:

        return jsonify({
            "success": False,
            "error": "Topic ID is required."
        }), 400

    # Keep score within safe limits
    try:
        score = max(
            0,
            int(score)
        )
    except (TypeError, ValueError):
        score = 0

    try:
        max_score = max(
            1,
            int(max_score)
        )
    except (TypeError, ValueError):
        max_score = 100

    completed = bool(completed)

    connection = None
    cursor = None

    try:

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO lab_attempts
            (
                user_id,
                topic_id,
                score,
                max_score,
                completed
            )
            VALUES
            (
                %s,
                %s,
                %s,
                %s,
                %s
            )
        """, (
            user_id,
            topic_id,
            score,
            max_score,
            completed
        ))

        connection.commit()

        attempt_id = cursor.lastrowid

        return jsonify({
            "success": True,
            "message": "Lab attempt saved successfully.",
            "attempt_id": attempt_id,
            "score": score,
            "max_score": max_score,
            "completed": completed
        }), 201

    except Exception as error:

        print(
            "Lab attempt error:",
            error
        )

        return jsonify({
            "success": False,
            "error": "Unable to save lab attempt."
        }), 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ============================================================
# GET USER LAB ATTEMPTS
# URL: /api/lab/attempts?user_id=4
# ============================================================

@lab_bp.get("/api/lab/attempts")
def get_lab_attempts():

    user_id = request.args.get(
        "user_id",
        type=int
    )

    if not user_id:

        return jsonify({
            "success": False,
            "error": "User ID is required."
        }), 400

    connection = None
    cursor = None

    try:

        connection = get_connection()
        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute("""
            SELECT
                la.id,
                la.topic_id,
                lt.title AS topic_title,
                la.score,
                la.max_score,
                la.completed,
                la.attempted_at
            FROM lab_attempts la
            LEFT JOIN lab_topics lt
                ON la.topic_id = lt.id
            WHERE la.user_id = %s
            ORDER BY la.attempted_at DESC
        """, (user_id,))

        attempts = cursor.fetchall()

        for attempt in attempts:

            if attempt.get("attempted_at"):

                attempt["attempted_at"] = str(
                    attempt["attempted_at"]
                )

            attempt["completed"] = bool(
                attempt["completed"]
            )

        return jsonify({
            "success": True,
            "attempts": attempts
        })

    except Exception as error:

        print(
            "Lab attempts error:",
            error
        )

        return jsonify({
            "success": False,
            "error": "Unable to load lab attempts."
        }), 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ============================================================
# UPDATE PRACTICE LAB PROGRESS
# URL: /api/lab/progress
# METHOD: POST
# ============================================================

@lab_bp.post("/api/lab/progress")
def update_lab_progress():

    payload = request.get_json(
        silent=True
    ) or {}

    user_id = payload.get("user_id")
    progress_percentage = payload.get(
        "progress_percentage",
        0
    )

    if not user_id:

        return jsonify({
            "success": False,
            "error": "User ID is required."
        }), 400

    try:

        progress_percentage = max(
            0,
            min(
                100,
                int(progress_percentage)
            )
        )

    except (TypeError, ValueError):

        progress_percentage = 0

    connection = None
    cursor = None

    try:

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO progress
            (
                user_id,
                module_name,
                module_id,
                progress_percentage,
                status
            )
            VALUES
            (
                %s,
                'Practice Lab',
                0,
                %s,
                %s
            )
            ON DUPLICATE KEY UPDATE
                progress_percentage = VALUES(progress_percentage),
                status = VALUES(status),
                last_activity = CURRENT_TIMESTAMP
        """, (
            user_id,
            progress_percentage,
            (
                "Completed"
                if progress_percentage >= 100
                else "In Progress"
            )
        ))

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Practice Lab progress updated.",
            "progress_percentage": progress_percentage
        })

    except Exception as error:

        print(
            "Lab progress error:",
            error
        )

        return jsonify({
            "success": False,
            "error": "Unable to update lab progress."
        }), 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()