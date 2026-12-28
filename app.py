import os
from datetime import datetime
from urllib.parse import urlparse

from flask import Flask, abort, redirect, render_template, send_from_directory


STREAMLIT_APP_URL = "https://snapclass-as-app.streamlit.app/"

TEACHER_WORKFLOW = [
    ("Teacher registration", "Create a teacher profile with your name, username, and password.", "person-plus"),
    ("Teacher login", "Sign in with the username and password for your teacher profile.", "box-arrow-in-right"),
    ("Create a subject", "Add a subject code, name, and section to set up a class.", "book"),
    ("Share a join code", "Share the subject code or its QR link so students can join.", "qr-code"),
    ("Review enrollment", "Review your subject list and the enrolled student count.", "people"),
    ("Choose a subject", "Select the class whose attendance you are taking.", "journal-check"),
    ("Capture or upload photos", "Use the camera or upload classroom photos for analysis.", "camera"),
    ("Run face analysis", "SnapClass compares detected faces with enrolled student profiles.", "scan"),
    ("Review the results", "Check who is marked present or absent before saving.", "clipboard-check"),
    ("Confirm and save", "Confirm the attendance results to save the class session.", "cloud-check"),
    ("View attendance records", "Review session summaries with present and total counts.", "bar-chart"),
]

STUDENT_WORKFLOW = [
    ("Student registration", "Create a profile with your name and camera-captured face.", "person-badge"),
    ("Optional voice enrollment", "Add a voice profile during registration for voice-based attendance.", "mic"),
    ("Sign in with your face", "Use the camera-based face recognition sign-in.", "person-check"),
    ("Join a subject", "Enter the code from your teacher or open the shared join link.", "key"),
    ("See your subjects", "View the subjects you have joined in your student dashboard.", "bookshelf"),
    ("Review attendance totals", "See total attendance entries and present counts for each subject.", "calendar2-check"),
]


def create_app(test_config=None):
    app = Flask(__name__, static_folder=None)
    app.config.from_mapping(
        STREAMLIT_APP_URL=os.environ.get(
            "STREAMLIT_APP_URL",
            STREAMLIT_APP_URL,
        )
    )
    if test_config:
        app.config.update(test_config)

    @app.context_processor
    def inject_template_values():
        return {"current_year": datetime.now().year}

    # Vercel serves public files from its CDN; this keeps the same URLs working locally.
    @app.route("/static/<path:filename>", endpoint="static")
    def serve_static_file(filename):
        return send_from_directory(
            os.path.join(app.root_path, "public", "static"),
            filename,
        )

    @app.route("/")
    def index():
        return render_template("index.html", page="home")

    @app.route("/features")
    def features():
        return render_template("features.html", page="features")

    @app.route("/workflow")
    def workflow():
        return render_template(
            "workflow.html",
            page="workflow",
            teacher_steps=TEACHER_WORKFLOW,
            student_steps=STUDENT_WORKFLOW,
        )

    @app.route("/about")
    def about():
        return render_template("about.html", page="about")

    @app.route("/contact")
    def contact():
        return render_template("contact.html", page="contact")

    @app.route("/launch-app")
    def launch_app():
        app_url = str(app.config.get("STREAMLIT_APP_URL") or "").strip()
        try:
            parsed_url = urlparse(app_url)
            valid_url = parsed_url.scheme in {"http", "https"} and bool(
                parsed_url.hostname
            )
            parsed_url.port
        except ValueError:
            valid_url = False
        if not valid_url:
            abort(503)
        return redirect(app_url, code=302)

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", page="error", code=404), 404

    @app.errorhandler(503)
    def unavailable(_error):
        return render_template("error.html", page="error", code=503), 503

    @app.errorhandler(500)
    def server_error(_error):
        return render_template("error.html", page="error", code=500), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )
