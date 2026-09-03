from pathlib import Path

from flask import Flask, jsonify, request

from dashboard import get_dashboard_data
from password_security import analyze_password
from routes.auth import authenticate_user, register_user
from lessons.lesson_routes import lesson_bp


def create_app():
    app = Flask(__name__)

    # Frontend location
    frontend_dir = Path(__file__).resolve().parent.parent / "frontend"

    # Register lesson API
    app.register_blueprint(lesson_bp)

    # -------------------------
    # Health Check
    # -------------------------
    @app.get("/api/health")
    def health():
        return jsonify({
            "status": "ok",
            "service": "cyber-master"
        })

    # -------------------------
    # Dashboard
    # -------------------------
    @app.get("/api/dashboard")
    def dashboard():
        try:
            return jsonify(get_dashboard_data())
        except Exception:
            return jsonify({
                "security_score": 0,
                "lessons_completed": 0,
                "simulations_completed": 0,
                "achievements": 0,
                "total_users": 0,
                "admin_users": 0,
                "normal_users": 0
            })

    # -------------------------
    # LOGIN
    # -------------------------
    @app.post("/api/auth/login")
    def login():
        payload = request.get_json(silent=True) or {}

        username = str(payload.get("username", "")).strip()
        password = payload.get("password", "")

        if not username or not isinstance(password, str) or not password:
            return jsonify({
                "success": False,
                "error": "Username and password are required."
            }), 400

        try:
            user = authenticate_user(username, password)

        except Exception:
            return jsonify({
                "success": False,
                "error": "Authentication service is unavailable."
            }), 503

        if not user:
            return jsonify({
                "success": False,
                "error": "Invalid username or password."
            }), 401

        return jsonify({
            "success": True,
            "message": "Login successful.",
            "user": user
        }), 200

    # -------------------------
    # REGISTER
    # -------------------------
    @app.post("/api/auth/register")
    def register():
        payload = request.get_json(silent=True) or {}

        username = str(payload.get("username", "")).strip()
        password = payload.get("password", "")

        if len(username) < 3 or not isinstance(password, str) or not password:
            return jsonify({
                "success": False,
                "error": "Username and password are required."
            }), 400

        # Check password strength
        analysis = analyze_password(password)

        if analysis["score"] < 50:
            return jsonify({
                "success": False,
                "error": analysis["recommendation"],
                "analysis": analysis
            }), 400

        try:
            user = register_user(username, password)

        except ValueError as error:
            return jsonify({
                "success": False,
                "error": str(error)
            }), 409

        except Exception:
            return jsonify({
                "success": False,
                "error": "Registration service is unavailable."
            }), 503

        return jsonify({
            "success": True,
            "message": "Registration successful.",
            "user": user
        }), 201

    # -------------------------
    # PASSWORD ANALYZER
    # -------------------------
    @app.post("/api/password/analyze")
    def password_analysis():
        payload = request.get_json(silent=True) or {}

        password = payload.get("password", "")

        return jsonify(
            analyze_password(password)
        )

    # -------------------------
    # FRONTEND
    # -------------------------
    app.static_folder = str(frontend_dir)

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    return app


# Create Flask application
app = create_app()


if __name__ == "__main__":
    print("Cyber Master backend started")
    print("Server: http://127.0.0.1:5000")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
    