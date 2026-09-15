from pathlib import Path

from flask import Flask, jsonify, request

from dashboard import get_dashboard_data
from password_security import analyze_password
from routes.auth import authenticate_user, register_user
from routes.progress import progress_bp
from lessons.lesson_routes import lesson_bp


def create_app():

    # Frontend location
    frontend_dir = Path(__file__).resolve().parent.parent / "frontend"

    app = Flask(
        __name__,
        static_folder=str(frontend_dir)
    )

    # -------------------------
    # REGISTER BLUEPRINTS
    # -------------------------

    app.register_blueprint(lesson_bp)
    app.register_blueprint(progress_bp)

    # -------------------------
    # HEALTH CHECK
    # -------------------------

    @app.get("/api/health")
    def health():

        return jsonify({
            "status": "ok",
            "service": "cyber-master"
        })

    # -------------------------
    # DASHBOARD
    # -------------------------

    @app.get("/api/dashboard")
    def dashboard():

        try:

            return jsonify(
                get_dashboard_data()
            )

        except Exception as error:

            print("Dashboard error:", error)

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

        payload = request.get_json(
            silent=True
        ) or {}

        email = str(
            payload.get("email", "")
        ).strip().lower()

        password = payload.get(
            "password",
            ""
        )

        if (
            not email
            or not isinstance(password, str)
            or not password
        ):

            return jsonify({
                "success": False,
                "error": "Email and password are required."
            }), 400

        try:

            user = authenticate_user(
                email,
                password
            )

        except Exception as error:

            print(
                "Login error:",
                error
            )

            return jsonify({
                "success": False,
                "error": "Authentication service is unavailable."
            }), 503

        if not user:

            return jsonify({
                "success": False,
                "error": "Invalid email or password."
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

        payload = request.get_json(
            silent=True
        ) or {}

        username = str(
            payload.get("username", "")
        ).strip()

        email = str(
            payload.get("email", "")
        ).strip().lower()

        password = payload.get(
            "password",
            ""
        )

        role = str(
            payload.get(
                "role",
                "user"
            )
        ).strip().lower()

        if len(username) < 3:

            return jsonify({
                "success": False,
                "error": "Username must be at least 3 characters."
            }), 400

        if "@" not in email:

            return jsonify({
                "success": False,
                "error": "Enter a valid email address."
            }), 400

        if (
            not isinstance(password, str)
            or not password
        ):

            return jsonify({
                "success": False,
                "error": "Password is required."
            }), 400

        if role not in (
            "admin",
            "user"
        ):

            role = "user"

        analysis = analyze_password(
            password
        )

        if analysis["score"] < 50:

            return jsonify({
                "success": False,
                "error": analysis["recommendation"],
                "analysis": analysis
            }), 400

        try:

            user = register_user(
                username,
                email,
                password,
                role
            )

        except ValueError as error:

            return jsonify({
                "success": False,
                "error": str(error)
            }), 409

        except Exception as error:

            print(
                "Registration error:",
                error
            )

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

        payload = request.get_json(
            silent=True
        ) or {}

        password = payload.get(
            "password",
            ""
        )

        return jsonify(
            analyze_password(password)
        )

    # -------------------------
    # FRONTEND
    # -------------------------

    @app.get("/")
    def index():

        return app.send_static_file(
            "index.html"
        )

    @app.get("/<path:filename>")
    def frontend(filename):

        return app.send_static_file(
            filename
        )

    return app


# ============================================================
# CREATE FLASK APPLICATION
# ============================================================

app = create_app()


# ============================================================
# START SERVER
# ============================================================

if __name__ == "__main__":

    print(
        "Cyber Master backend started"
    )

    print(
        "Server: http://127.0.0.1:5000"
    )

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )