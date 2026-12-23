import json
import os
import secrets
from datetime import timedelta

from flask import Flask, abort, redirect, render_template, request, session, url_for
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash

app = Flask(__name__)
key = os.environ.get("SECRET_KEY", "")
if len(key.strip()) < 32:
    raise RuntimeError("Provide SECRET_KEY with at least 32 random characters")
try:
    hashes = json.loads(os.environ.get("STUDENT_HASHES", "{}"))
    if set(hashes) != {"4821", "4822", "4823"} or not all(
        h.startswith("scrypt:") and h.count("$") == 2 for h in hashes.values()
    ):
        raise ValueError
except (ValueError, TypeError, AttributeError):
    raise RuntimeError("Provide three student password hashes using configure.py") from None

app.config.update(
    SECRET_KEY=key, HASHES=hashes, DEBUG=False, MAX_CONTENT_LENGTH=8192,
    SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Strict",
    SESSION_COOKIE_SECURE=True, PERMANENT_SESSION_LIFETIME=timedelta(minutes=20),
)


students = [
    {"id": 4821, "name": "Ali", "grade": 72},
    {"id": 4822, "name": "Sara", "grade": 65},
    {"id": 4823, "name": "Ahmed", "grade": 58}
]


directory = [{"id": row["id"], "name": row["name"]} for row in students]


@app.before_request
def verify_form():
    if request.method == "POST":
        expected = session.get("csrf")
        provided = request.form.get("csrf", "")
        if not expected or not secrets.compare_digest(expected.encode(), provided.encode()):
            abort(403)


@app.after_request
def privacy(response):
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.errorhandler(HTTPException)
def error(exc):
    return render_template("error.html", code=exc.code), exc.code


@app.get("/ready")
def ready():
    return "ready", 200


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        session.setdefault("csrf", secrets.token_urlsafe(32))
        return render_template("login.html")
    student_id = request.form.get("student_id", "")
    password_hash = app.config["HASHES"].get(student_id)
    if not password_hash or not check_password_hash(password_hash, request.form.get("password", "")):
        abort(401)
    session.clear()
    session.permanent = True
    session.update(student_id=int(student_id), csrf=secrets.token_urlsafe(32))
    return redirect(url_for("grades", student_id=int(student_id)))


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/")
def home():
    current_student = next(
        (row for row in directory if row["id"] == session.get("student_id")), None
    )
    return render_template("index.html", students=directory, current_student=current_student)


@app.route("/students")
def student_list():
    return render_template("students.html", students=directory)


@app.route("/grades/<int:student_id>")
def grades(student_id):
    if "student_id" not in session:
        return redirect(url_for("login"))
    if student_id != session["student_id"]:
        abort(404)
    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        abort(404)

    return render_template("grades.html", student=student)


if __name__ == "__main__":
    app.run(host=os.getenv("BIND_HOST", "127.0.0.1"), port=5001, debug=False)
