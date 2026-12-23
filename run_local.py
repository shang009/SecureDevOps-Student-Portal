import os
from pathlib import Path

if __name__ == "__main__":
    for line in Path(".env").read_text(encoding="utf-8").splitlines():
        key, value = line.split("=", 1)
        if key in ("SECRET_KEY", "STUDENT_HASHES"):
            os.environ[key] = value
    from app import app
    app.run(host="127.0.0.1", port=5001, debug=False)
