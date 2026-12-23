import re
import secrets

passwords = {str(i): secrets.token_urlsafe() for i in range(4821, 4824)}


def form_token(client):
    return re.search('name="csrf" value="([^"]+)"', client.get("/login").text)[1]


def signed_in(client, sid="4821"):
    response = client.post("/login", data=dict(student_id=sid, password=passwords[sid], csrf=form_token(client)))
    assert response.location == "/grades/" + sid
    return response
