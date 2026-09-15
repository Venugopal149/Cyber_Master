from flask import Blueprint, jsonify, request
from database import get_connection


progress_bp = Blueprint("progress", __name__)


# ============================================================
# GET USER PROGRESS
# URL: /api/progress?user_id=4
# ============================================================

@progress_bp.get("/api/progress")
def get_progress():

    user_id = request.args.get("user_id", type=int)

    if not user_id:
        return jsonify({
            "success": False,
            "error": "User ID is required."
        }), 400

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                module_name,
                progress_percentage,
                status,
                last_activity
            FROM progress
            WHERE user_id = %s
            ORDER BY last_activity DESC
        """, (user_id,))

        rows = cursor.fetchall()

        # Main Cyber Master modules shown on Progress page
        modules = {
            "lessons": 0,
            "practice_lab": 0,
            "challenges": 0,
            "simulations": 0,
            "main_quiz": 0,
            "achievements": 0
        }

        activities = []

        for row in rows:

            module_name = (
                row["module_name"]
                .lower()
                .replace(" ", "_")
            )

            if module_name in modules:
                modules[module_name] = int(
                    row["progress_percentage"] or 0
                )

            activities.append({
                "module": row["module_name"],
                "progress": int(
                    row["progress_percentage"] or 0
                ),
                "status": row["status"],
                "last_activity": (
                    str(row["last_activity"])
                    if row["last_activity"]
                    else None
                )
            })

        # Calculate overall progress
        overall_progress = round(
            sum(modules.values()) / len(modules)
        )

        # Completed modules
        completed_modules = sum(
            1
            for value in modules.values()
            if value >= 100
        )

        # Modules currently being worked on
        active_modules = sum(
            1
            for value in modules.values()
            if 0 < value < 100
        )

        # Get security score
        cursor.execute("""
            SELECT overall_score
            FROM security_scores
            WHERE user_id = %s
        """, (user_id,))

        score_row = cursor.fetchone()

        security_score = 0

        if score_row:
            security_score = int(
                score_row["overall_score"] or 0
            )

        return jsonify({
            "success": True,
            "overall_progress": overall_progress,
            "completed_modules": completed_modules,
            "active_modules": active_modules,
            "security_score": security_score,
            "modules": modules,
            "activities": activities
        })

    except Exception as error:

        print("Progress error:", error)

        return jsonify({
            "success": False,
            "error": "Unable to load progress."
        }), 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ============================================================
# UPDATE USER PROGRESS
# URL: /api/progress/update
# Method: POST
# ============================================================

@progress_bp.post("/api/progress/update")
def update_progress():

    payload = request.get_json(silent=True) or {}

    user_id = payload.get("user_id")

    module_name = str(
        payload.get("module_name", "")
    ).strip()

    module_id = payload.get(
        "module_id",
        0
    )

    progress_percentage = payload.get(
        "progress_percentage",
        0
    )

    status = str(
        payload.get(
            "status",
            "In Progress"
        )
    ).strip()

    # Validate required information
    if not user_id or not module_name:

        return jsonify({
            "success": False,
            "error": "User ID and module name are required."
        }), 400

    # Make sure progress is between 0 and 100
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
                %s,
                %s,
                %s,
                %s
            )

            ON DUPLICATE KEY UPDATE

                module_id = VALUES(module_id),
                progress_percentage = VALUES(progress_percentage),
                status = VALUES(status),
                last_activity = CURRENT_TIMESTAMP

        """, (
            user_id,
            module_name,
            module_id,
            progress_percentage,
            status
        ))

        connection.commit()

        return jsonify({

            "success": True,

            "message": "Progress saved successfully.",

            "user_id": user_id,

            "module_name": module_name,

            "progress_percentage": progress_percentage,

            "status": status

        })

    except Exception as error:

        print(
            "Progress update error:",
            error
        )

        return jsonify({
            "success": False,
            "error": "Unable to save progress."
        }), 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()