from app import app
from helpers import signed_in


def test_guest_dashboard_offers_sign_in_and_directory():
    response = app.test_client().get("/")
    assert response.status_code == 200
    assert 'href="/login"' in response.text
    assert 'href="/students"' in response.text
    assert 'href="/grades/' not in response.text


def test_signed_in_dashboard_links_only_to_own_grade():
    client = app.test_client()
    signed_in(client, "4822")
    response = client.get("/")
    assert "Welcome, Sara." in response.text
    assert 'href="/grades/4822"' in response.text
    assert 'href="/grades/4821"' not in response.text
    assert 'action="/logout"' in response.text
