from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location
import os
import secrets
from flask import Flask, jsonify, request, session
from routes.admin import admin_bp, account_enabled
from routes.learner import learner_bp
from system_vulnerabilities import check_system_vulnerabilities
from dashboard import get_dashboard_data
from password_security import analyze_password
from routes.auth import authenticate_user, register_user
from routes.progress import progress_bp
from lessons.lesson_routes import lesson_bp
from routes.voice import voice_bp
from routes.password_recovery import recovery_bp

# The existing Practice Lab module uses a hyphenated filename, so load its
# blueprint explicitly until the project is reorganized into import-safe names.
_lab_module_path = Path(__file__).resolve().parent / "routes" / "practice-lab.py"
_lab_spec = spec_from_file_location("practice_lab_routes", _lab_module_path)
if _lab_spec is None or _lab_spec.loader is None:
    raise RuntimeError("Unable to load Practice Lab routes.")
_lab_module = module_from_spec(_lab_spec)
_lab_spec.loader.exec_module(_lab_module)
lab_bp = _lab_module.lab_bp


def create_app():
    frontend_dir = Path(__file__).resolve().parent.parent / "frontend"

    app = Flask(__name__, static_folder=str(frontend_dir))

    app.secret_key = os.environ.get("CYBER_SESSION_SECRET") or secrets.token_hex(32)
    app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Strict", SESSION_COOKIE_SECURE=os.environ.get("CYBER_COOKIE_SECURE") == "1", MAX_CONTENT_LENGTH=1024 * 1024)
    app.register_blueprint(admin_bp)
    app.register_blueprint(learner_bp)
    app.register_blueprint(lesson_bp)
    app.register_blueprint(progress_bp)
    app.register_blueprint(lab_bp)
    app.register_blueprint(voice_bp)
    app.register_blueprint(recovery_bp)

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "cyber-master"})

    @app.get("/api/dashboard")
    def dashboard():
        try:
            return jsonify(get_dashboard_data())
        except Exception as e:
            print("Dashboard error:", e)
            return jsonify({
                "security_score": 0,
                "lessons_completed": 0,
                "simulations_completed": 0,
                "achievements": 0
            })

    @app.post("/api/auth/login")
    def login():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="A JSON object is required."), 400
        email = str(data.get("identifier", data.get("username", data.get("email", "")))).strip().lower()
        password = data.get("password", "")

        if not email or not isinstance(password, str) or not password:
            return jsonify({"success": False, "error": "Username or email and password are required."}), 400

        try:
            user = authenticate_user(email, password)
        except Exception as e:
            print("Login error:", e)
            return jsonify({"success": False, "error": "Authentication service is unavailable."}), 503

        if not user:
            return jsonify({"success": False, "error": "Invalid username/email or password."}), 401

        if not account_enabled(user['id']):
            return jsonify(success=False, error='This account is disabled.'), 403
        session.clear()
        session["user_id"] = user["id"]
        session["csrf"] = secrets.token_hex(32)
        return jsonify({"success": True, "message": "Login successful.", "user": user})

    @app.post("/api/auth/register")
    def register():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="A JSON object is required."), 400

        username = str(data.get("username", "")).strip()
        email = str(data.get("email", "")).strip().lower()
        password = data.get("password", "")
        role = "user"  # Public registration cannot create administrators.

        if len(username) < 3:
            return jsonify({"success": False, "error": "Username must be at least 3 characters."}), 400

        if "@" not in email:
            return jsonify({"success": False, "error": "Enter a valid email address."}), 400

        if not isinstance(password, str) or not password:
            return jsonify({"success": False, "error": "Password is required."}), 400

        if role not in ("admin", "user"):
            role = "user"

        analysis = analyze_password(password)

        if analysis["score"] < 50:
            return jsonify({
                "success": False,
                "error": analysis["recommendation"],
                "analysis": analysis
            }), 400

        try:
            user = register_user(username, email, password, role)
        except ValueError as e:
            return jsonify({"success": False, "error": str(e)}), 409
        except Exception as e:
            print("Registration error:", e)
            return jsonify({"success": False, "error": "Registration service is unavailable."}), 503

        return jsonify({
            "success": True,
            "message": "Registration successful.",
            "user": user
        }), 201

    @app.post("/api/password/analyze")
    def password_analysis():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="A JSON object is required."), 400
        return jsonify(analyze_password(data.get("password", "")))

    # SYSTEM VULNERABILITY SCANNER
    @app.get("/api/system-vulnerabilities/scan")
    def system_vulnerability_scan():
        try:
            return jsonify(check_system_vulnerabilities())
        except Exception as e:
            print("Scanner error:", e)
            return jsonify({
                "success": False,
                "error": "Scanner unavailable"
            }), 500

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    @app.get("/<path:filename>")
    def frontend(filename):
        return app.send_static_file(filename)

    return app


app = create_app()

if __name__ == "__main__":
    print("Cyber Master backend started")
    print("Server: http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=True)
