import pytest

from app import app
from helpers import form_token, signed_in


@pytest.mark.parametrize("owner", ["4821", "4822", "4823"])
@pytest.mark.parametrize("target", ["4821", "4822", "4823"])
def test_grade_access_for_every_student_pair(owner, target):
    client = app.test_client()
    signed_in(client, owner)
    response = client.get("/grades/" + target)
    assert response.status_code == (200 if owner == target else 404)
    if owner != target:
        assert "Grade:" not in response.text


@pytest.mark.parametrize("token", ["", "invalid-token", "different-token"])
def test_login_rejects_invalid_csrf_without_starting_session(token):
    client = app.test_client()
    form_token(client)
    response = client.post("/login", data={
        "student_id": "4821", "password": "incorrect", "csrf": token
    })
    assert response.status_code == 403
    assert client.get("/grades/4821").location == "/login"


def test_logout_rejects_invalid_csrf_and_keeps_session():
    client = app.test_client()
    signed_in(client)
    assert client.post("/logout", data={"csrf": "invalid-token"}).status_code == 403
    assert client.get("/grades/4821").status_code == 200
