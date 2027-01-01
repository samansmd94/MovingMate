"""Create local Compose credentials once using only Python's standard library."""

import os
import secrets
from base64 import urlsafe_b64encode
from pathlib import Path


def setup(path: Path) -> bool:
    values = {
        "DJANGO_SECRET_KEY": secrets.token_hex(48),
        "POSTGRES_BOOTSTRAP_PASSWORD": secrets.token_hex(32),
        "POSTGRES_PASSWORD": secrets.token_hex(32),
        "TEST_POSTGRES_PASSWORD": secrets.token_hex(32),
        "MOVEMATE_MFA_KEY": urlsafe_b64encode(secrets.token_bytes(32)).decode(),
        "MOVEMATE_CAPTURE": "1",
    }
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        return False
    with os.fdopen(fd, "w") as stream:
        for name, value in values.items():
            stream.write(f"{name}={value}\n")
    return True


if __name__ == "__main__":
    created = setup(Path(__file__).resolve().parents[1] / ".env")
    print("Created local .env." if created else "Kept existing .env unchanged.")
