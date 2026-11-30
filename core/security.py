import hashlib
import ipaddress
import re
import socket
from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode
from typing import Tuple


def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compute_md5(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def is_ip_private_or_blocked(ip_str: str) -> bool:
    """Checks if an IP address is private, loopback, link-local, multicast, or reserved."""
    try:
        ip = ipaddress.ip_address(ip_str.strip())
        return (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_unspecified
        )
    except ValueError:
        return False


def is_safe_public_url(raw_url: str) -> Tuple[bool, str]:
    """
    Validates that a URL is a safe public target and prevents Server-Side Request Forgery (SSRF).
    Blocks localhost, private IP subnets (10/8, 172.16/12, 192.168/16), cloud metadata (169.254.169.254),
    and non-HTTP(S) schemes.
    """
    if not raw_url or not isinstance(raw_url, str):
        return False, "Target URL is empty or invalid"

    url_str = raw_url.strip()
    parsed = urlparse(url_str)
    scheme = parsed.scheme.lower()

    if scheme not in ("http", "https"):
        return False, f"Prohibited URL scheme '{scheme}'. Only http and https are permitted."

    hostname = (parsed.hostname or "").lower()
    if not hostname:
        return False, "URL does not contain a valid hostname."

    # Prohibited hostnames
    if hostname in ("localhost", "127.0.0.1", "0.0.0.0", "::1", "local") or hostname.endswith(".local") or hostname.endswith(".localhost"):
        return False, f"Access to localhost/internal domain '{hostname}' is blocked for SSRF prevention."

    # Check direct IP
    if is_ip_private_or_blocked(hostname):
        return False, f"Target IP '{hostname}' resolves to private/internal infrastructure and is blocked."

    # DNS Resolution check to catch DNS rebinding or internal domain names (e.g., metadata.google.internal)
    try:
        addr_info = socket.getaddrinfo(hostname, None)
        for entry in addr_info:
            resolved_ip = entry[4][0]
            if is_ip_private_or_blocked(resolved_ip):
                return False, f"Domain '{hostname}' resolves to private IP '{resolved_ip}' (SSRF blocked)."
    except (socket.gaierror, socket.herror):
        # Allow domain through to sandbox if unresolvable at lookup time (might be newly registered or test domain)
        pass

    return True, "URL is valid"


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
