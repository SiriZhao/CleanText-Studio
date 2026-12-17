"""One allowlist for links made clickable by preview, Markdown and Word."""

from urllib.parse import urlsplit


def safe_hyperlink(target: str) -> bool:
    if not target or "\\" in target or any(c.isspace() or ord(c) < 32 for c in target):
        return False
    try:
        url = urlsplit(target)
        if target.startswith("#"):
            return bool(url.fragment)
        if url.scheme == "mailto":
            return bool(url.path)
        return url.scheme in {"http", "https"} and bool(url.hostname) and url.username is None
    except ValueError:
        return False
