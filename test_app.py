
import pytest
from app import app
from helpers import signed_in, form_token


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Student Portal" in response.data


def test_students_page(client):
    response = client.get("/students")
    assert response.status_code == 200
    assert b"Ali" in response.data


def test_student_grades(client):
    signed_in(client)
    response = client.get("/grades/4821")
    assert response.status_code == 200
    assert b"Ali" in response.data


def test_unknown_student(client):
    signed_in(client)
    response = client.get("/grades/9999")
    assert response.status_code == 404

def test_public_directory_omits_grades(client):
    for url in ("/", "/students"):
        page = client.get(url)
        assert b"Grade:" not in page.data
        assert all(value not in page.data for value in (b"72", b"65", b"58"))


def test_sign_in_required(client):
    assert client.get("/grades/4821").location == "/login"


@pytest.mark.parametrize("sid,grade", [("4821", "72"), ("4822", "65"), ("4823", "58")])
def test_owner_only(client, sid, grade):
    signed_in(client, sid)
    assert "Grade: " + grade in client.get("/grades/" + sid).text
    other = "4822" if sid == "4821" else "4821"
    response = client.get("/grades/" + other)
    assert response.status_code == 404 and "Grade:" not in response.text


def test_login_and_logout(client):
    assert client.post("/login").status_code == 403
    data = dict(student_id="4821", password="incorrect", csrf=form_token(client))
    assert client.post("/login", data=data).status_code == 401
    response = signed_in(client)
    assert all(flag in response.headers["Set-Cookie"] for flag in ("Secure", "HttpOnly", "SameSite=Strict"))
    assert client.post("/logout", data=data).status_code == 403
    assert client.post("/logout", data={"csrf": form_token(client)}).status_code == 302
    assert client.get("/grades/4821").location == "/login"


def test_startup_requires_key():
    import os
    import subprocess
    import sys
    env = os.environ.copy()
    env.pop("SECRET_KEY", None)
    result = subprocess.run([sys.executable, "-c", "import app"], env=env, capture_output=True)
    assert result.returncode and b"Provide SECRET_KEY" in result.stderr


def test_ready_and_headers(client):
    response = client.get("/ready")
    assert response.data == b"ready" and response.status_code == 200
    assert response.headers["Cache-Control"] == "no-store"
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
    assert not app.debug
    assert client.post("/login", data={"password": "x"*9000}).status_code == 413


def test_grade_page_keeps_url_private(client):
    signed_in(client)
    response = client.get("/grades/4821")
    assert response.status_code == 200
    policy = response.headers.get("Referrer-Policy")
    assert policy == "no-referrer"
