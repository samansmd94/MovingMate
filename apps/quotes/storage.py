"""Private local storage. All operations use a pinned directory descriptor."""

import os
import shutil
from contextlib import contextmanager
from pathlib import Path
from uuid import UUID

from django.conf import settings


@contextmanager
def directory():
    root = Path(settings.MEDIA_ROOT)
    root.mkdir(mode=0o700, exist_ok=True)
    fd = os.open(root, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        if os.fstat(fd).st_mode & 0o077:
            raise PermissionError("Private media requires owner-only permissions")
        yield fd
    finally:
        os.close(fd)


def filename(key):
    if not isinstance(key, UUID):
        raise ValueError("Invalid storage key")
    return f"{key.hex}.jpg"


def store(key, photo):
    with directory() as root:
        name = filename(key)
        fd = os.open(
            name,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            0o600,
            dir_fd=root,
        )
        try:
            with os.fdopen(fd, "wb") as stream:
                shutil.copyfileobj(photo.content, stream)
                stream.flush()
                os.fsync(stream.fileno())
            os.fsync(root)
        except OSError:
            os.unlink(name, dir_fd=root)
            raise


def open_photo(key):
    with directory() as root:
        fd = os.open(
            filename(key), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=root
        )
        return os.fdopen(fd, "rb")


def remove(key):
    with directory() as root:
        os.unlink(filename(key), dir_fd=root)
