import hashlib
import re
from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode


def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compute_md5(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def sanitize_url(raw_url: str) -> str:
    url_str = raw_url.strip()
    if not url_str.startswith(("http://", "https://")):
        url_str = "https://" + url_str

    parsed = urlparse(url_str)
    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()

    if netloc.startswith("www."):
        netloc = netloc[4:]

    params = parse_qsl(parsed.query, keep_blank_values=True)
    clean_query = urlencode(params)

    clean_url = urlunparse((
        scheme,
        netloc,
        parsed.path,
        parsed.params,
        clean_query,
        ""
    ))
    return clean_url
