"""Keeps links to ibm.com out of reach of strangers' addresses.

clean_links() is applied to every reply. A link stays only when its parsed
hostname is ibm.com or ends in .ibm.com. Every other link is removed, and so
is every image, so nothing loads from or leads to another site.
"""

import re
from urllib.parse import urlparse

REMOVED = "[link removed]"

# A markdown image: ![alt](address). Always removed.
_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
# An HTML image or embed. Always removed.
_HTML_EMBED = re.compile(r"<\s*(?:img|iframe|embed|object|video|audio|source)\b[^>]*>", re.IGNORECASE)
# An address: a scheme, "//", or "www." up to the first space, bracket or quote.
_URL = re.compile(
    r"(?:[a-z][a-z0-9+.\-]*:)?//[^\s()\[\]<>\"'\\]+|\bwww\.[^\s()\[\]<>\"'\\]+",
    re.IGNORECASE,
)
_TRAILING = ".,;:!?"


def _is_ibm(address):
    if not re.match(r"(?:[a-z][a-z0-9+.\-]*:)?//", address, re.IGNORECASE):
        address = "//" + address  # an address that starts with www.
    try:
        parsed = urlparse(address)
        host = (parsed.hostname or "").lower().rstrip(".")
    except ValueError:
        return False
    if parsed.scheme not in ("", "http", "https"):
        return False
    return host == "ibm.com" or host.endswith(".ibm.com")


def _check(match):
    address = match.group(0)
    stripped = address.rstrip(_TRAILING)
    tail = address[len(stripped):]
    return (stripped + tail) if _is_ibm(stripped) else (REMOVED + tail)


def clean_links(text):
    """Return the text with every non-ibm.com link and every image removed."""
    text = _IMAGE.sub(REMOVED, text)
    text = _HTML_EMBED.sub(REMOVED, text)
    return _URL.sub(_check, text)
