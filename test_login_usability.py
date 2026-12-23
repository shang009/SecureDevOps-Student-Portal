from html.parser import HTMLParser

from app import app


class FormElements(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inputs = {}
        self.labels = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "input" and "id" in attrs:
            self.inputs[attrs["id"]] = attrs
        if tag == "label":
            self.labels.add(attrs.get("for"))


def test_login_fields_have_labels_and_autofill():
    response = app.test_client().get("/login")
    form = FormElements()
    form.feed(response.text)
    assert response.status_code == 200
    assert {"student-id", "password"} <= form.labels
    assert form.inputs["student-id"]["pattern"] == "[0-9]{4}"
    assert form.inputs["student-id"]["autocomplete"] == "username"
    assert form.inputs["student-id"]["aria-describedby"] == "id-help"
    assert form.inputs["password"]["type"] == "password"
    assert form.inputs["password"]["autocomplete"] == "current-password"
