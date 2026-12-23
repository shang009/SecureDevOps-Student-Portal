import json
import secrets
from getpass import getpass
from werkzeug.security import generate_password_hash


def settings(passwords):
    hashes = {k: generate_password_hash(v) for k, v in passwords.items()}
    return "SECRET_KEY=" + secrets.token_hex(32) + "\nSTUDENT_HASHES=" + json.dumps(hashes, separators=(",", ":")) + "\n"


if __name__ == "__main__":
    passwords = {}
    for sid in ("4821", "4822", "4823"):
        while True:
            value = getpass(f"Choose a unique demo password for {sid} (15+ characters): ")
            if len(value) >= 15 and value not in passwords.values() and value == getpass("Confirm: "):
                passwords[sid] = value
                break
            print("Use a distinct password of at least 15 characters and confirm it.")
    with open(".env", "x", encoding="utf-8", newline="\n") as out:
        out.write(settings(passwords))
    print("Created .env. Keep it private.")
