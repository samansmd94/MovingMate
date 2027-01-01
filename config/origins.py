"""Canonical URLs must use an explicitly approved public HTTPS host."""

import re


def valid_origin(origin, allowed):
    if not origin.startswith("https://"):
        return False
    host = origin.removeprefix("https://")
    if (
        host not in allowed
        or len(host) > 253
        or host.endswith((".localhost", ".local", ".trycloudflare.com"))
    ):
        return False
    parts = host.split(".")
    return (
        len(parts) > 1
        and re.fullmatch(r"[a-z]{2,63}", parts[-1]) is not None
        and all(
            re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", part)
            for part in parts
        )
    )
