"""Serve only reviewed, fingerprinted files from a private, read-only directory."""

import hashlib
import os
import stat
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from apps.core.trust import eligible_video

from .publication import catalog

FILES = ("source", "poster", "captions")
TYPES = {
    ".webm": "video/webm",
    ".mp4": "video/mp4",
    ".vtt": "text/vtt",
    ".jpg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}


def approved_video(video):
    return (
        eligible_video(video)
        and video.consent_acknowledged
        and len(video.approved_assets) == 3
        and all(len(digest) == 64 for digest in video.approved_assets)
    )


def open_asset(video, part):
    name = Path(getattr(video, part)).name
    root = os.open(settings.EDITORIAL_VIDEO_ROOT, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=root)
    finally:
        os.close(root)
    stream = os.fdopen(fd, "rb")
    try:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= 100_000_000:
            raise ValueError
        header = stream.read(16)
        suffix = Path(name).suffix
        if not {
            ".mp4": header[4:8] == b"ftyp",
            ".webm": header.startswith(b"\x1aE\xdf\xa3"),
            ".webp": header.startswith(b"RIFF") and header[8:12] == b"WEBP",
            ".jpg": header.startswith(b"\xff\xd8\xff"),
            ".png": header.startswith(b"\x89PNG\r\n\x1a\n"),
            ".vtt": header.startswith(b"WEBVTT") and info.st_size <= 500_000,
        }[suffix]:
            raise ValueError
        stream.seek(0)
        if (
            hashlib.file_digest(stream, "sha256").hexdigest()
            != video.approved_assets[FILES.index(part)]
        ):
            raise ValueError
        stream.seek(0)
        return stream
    except Exception:
        stream.close()
        raise


def files_ready(video):
    try:
        for part in FILES:
            with open_asset(video, part) as stream:
                if part == "captions":
                    captions = stream.read().decode("utf-8")
                    if "-->" not in captions:
                        return False
    except (OSError, ValueError):
        return False
    return True


@never_cache
@require_safe
def asset(request, identifier, part):
    if part not in FILES or not settings.CMS_ENABLED:
        raise Http404
    if not any(item.identifier == identifier for item in catalog(request).videos()):
        raise Http404
    video = next(
        item for item in settings.EDITORIAL_VIDEOS if item.identifier == identifier
    )
    try:
        stream = open_asset(video, part)
    except (OSError, ValueError):
        raise Http404 from None
    response = FileResponse(
        stream, content_type=TYPES[Path(getattr(video, part)).suffix]
    )
    response["X-Robots-Tag"] = "noindex"
    response["X-Content-Type-Options"] = "nosniff"
    return response
