from app import app
from helpers import form_token


def test_invalid_login_offers_recovery_without_revealing_account():
    client = app.test_client()
    response = client.post("/login", data={
        "student_id": "9999", "password": "incorrect", "csrf": form_token(client)
    })
    assert response.status_code == 401
    assert "Sign in failed" in response.text
    assert 'href="/login"' in response.text


def test_expired_form_offers_recovery():
    response = app.test_client().post("/login")
    assert response.status_code == 403
    assert "form may have expired" in response.text
    assert 'href="/login"' in response.text
