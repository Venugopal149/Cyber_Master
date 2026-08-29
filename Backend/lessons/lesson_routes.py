from flask import Blueprint, jsonify, request

from lessons.lesson_service import get_all_lessons, get_lesson_by_id
from lessons.lesson_simulation import get_simulation, check_answer


lesson_bp = Blueprint(
    "lesson_bp",
    __name__,
    url_prefix="/api/lessons"
)


# Get all lessons
@lesson_bp.route("/", methods=["GET"])
def get_lessons():
    try:
        lessons = get_all_lessons()

        return jsonify({
            "success": True,
            "lessons": lessons
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 500


# Get one lesson
@lesson_bp.route("/<int:lesson_id>", methods=["GET"])
def get_lesson(lesson_id):
    try:
        lesson = get_lesson_by_id(lesson_id)

        if not lesson:
            return jsonify({
                "success": False,
                "message": "Lesson not found"
            }), 404

        return jsonify({
            "success": True,
            "lesson": lesson
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 500


# Get simulation for a lesson
@lesson_bp.route("/<int:lesson_id>/simulation", methods=["GET"])
def get_lesson_simulation(lesson_id):
    simulation = get_simulation(lesson_id)

    if not simulation:
        return jsonify({
            "success": False,
            "message": "Simulation not found"
        }), 404

    return jsonify({
        "success": True,
        "simulation": simulation
    }), 200


# Submit simulation answer
@lesson_bp.route("/<int:lesson_id>/simulation/answer", methods=["POST"])
def submit_simulation_answer(lesson_id):
    payload = request.get_json(silent=True) or {}

    answer = payload.get("answer")

    result = check_answer(lesson_id, answer)

    if not result["success"]:
        return jsonify(result), 400

    return jsonify(result), 200