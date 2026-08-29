from pathlib import Path
from lessons.lesson_routes import lesson_bp
from flask import Flask, jsonify, request

from dashboard import get_dashboard_data
from password_security import analyze_password
from routes.auth import authenticate_user, register_user


def create_app():
    app = Flask(__name__)
    app.register_blueprint(lesson_bp)
    frontend_dir = Path(__file__).resolve().parent.parent / "frontend"

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "cyber-master"})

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
                "normal_users": 0,
            })

    @app.post("/api/auth/login")
    def login():
        payload = request.get_json(silent=True) or {}
        username = str(payload.get("username", "")).strip()
        password = payload.get("password", "")
        if not username or not isinstance(password, str) or not password:
            return jsonify({"error": "Username and password are required."}), 400

        try:
            user = authenticate_user(username, password)
        except Exception:
            return jsonify({"error": "Authentication service is unavailable."}), 503
        if not user:
            return jsonify({"error": "Invalid username or password."}), 401
        return jsonify({"user": user})

    @app.post("/api/auth/register")
    def register():
        payload = request.get_json(silent=True) or {}
        username = str(payload.get("username", "")).strip()
        password = payload.get("password", "")
        if len(username) < 3 or not isinstance(password, str):
            return jsonify({"error": "Username and password are required."}), 400
        analysis = analyze_password(password)
        if analysis["score"] < 50:
            return jsonify({"error": analysis["recommendation"], "analysis": analysis}), 400

        try:
            user = register_user(username, password)
        except ValueError as error:
            return jsonify({"error": str(error)}), 409
        except Exception:
            return jsonify({"error": "Registration service is unavailable."}), 503
        return jsonify({"user": user}), 201

    @app.post("/api/password/analyze")
    def password_analysis():
        payload = request.get_json(silent=True) or {}
        return jsonify(analyze_password(payload.get("password", "")))

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    app.static_folder = str(frontend_dir)
    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)