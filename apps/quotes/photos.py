"""Decode one image at a time and retain only bounded, metadata-free JPEGs."""

from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from struct import error as StructError
from tempfile import TemporaryFile
from typing import BinaryIO

from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _
from PIL import Image, ImageOps

from .limits import MAX_FILES, MAX_SIZE, MAX_TOTAL

FORMATS = ("JPEG", "PNG", "WEBP")
MAX_PIXELS = 24_000_000
MAX_EDGE = 8192


@dataclass
class Photo:
    content: BinaryIO
    digest: str
    size: int


def check_sizes(files):
    if len(files) > MAX_FILES or sum(f.size for f in files) > MAX_TOTAL:
        raise ValidationError(_("Select up to 10 photos and try again."))
    if any(not 0 < f.size <= MAX_SIZE for f in files):
        raise ValidationError(_("Each photo must be between 1 byte and 5 MB."))


def decode(upload, stack):
    data = upload.read(MAX_SIZE + 1)
    if len(data) != upload.size:
        raise ValidationError(_("The photo could not be read."))
    try:
        with Image.open(BytesIO(data), formats=FORMATS) as image:
            if max(image.size) > MAX_EDGE or image.width * image.height > MAX_PIXELS:
                raise ValidationError(
                    _("Use photos up to 24 megapixels and 8192 pixels per side.")
                )
            if getattr(image, "n_frames", 1) != 1 or getattr(
                image, "is_animated", False
            ):
                raise ValidationError(_("Animated photos are not supported."))
            image.verify()
        with Image.open(BytesIO(data), formats=FORMATS) as image:
            image.load()
            oriented = ImageOps.exif_transpose(image)
            oriented.thumbnail((2400, 2400))
            clean = Image.new("RGB", oriented.size, "white")
            if "A" in oriented.getbands() or "transparency" in oriented.info:
                rgba = oriented.convert("RGBA")
                clean.paste(rgba, mask=rgba.getchannel("A"))
            else:
                clean.paste(oriented.convert("RGB"))
            output = stack.enter_context(TemporaryFile())
            clean.save(output, "JPEG", quality=86)
            size = output.tell()
            if not 0 < size <= MAX_SIZE:
                raise ValidationError(_("Choose a smaller photo."))
            output.seek(0)
            return Photo(output, sha256(data).hexdigest(), size)
    except (
        OSError,
        ValueError,
        SyntaxError,
        EOFError,
        IndexError,
        StructError,
        Image.DecompressionBombError,
    ) as error:
        raise ValidationError(_("Use a valid JPEG, PNG or WebP photo.")) from error
