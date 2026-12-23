import os
from configure import settings
from helpers import passwords

# Disposable values only. No CI or runtime secrets are needed by pytest.
for line in settings(passwords).splitlines():
    key, value = line.split("=", 1)
    os.environ[key] = value
