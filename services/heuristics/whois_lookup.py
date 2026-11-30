import ssl
import socket
import whois
from datetime import datetime, timezone
from urllib.parse import urlparse
from typing import Optional, Tuple

from config.settings import settings
from core.exceptions import UnresolvableDomainError
from core.logging import logger
from core.security import is_ip_private_or_blocked


class WhoisSSLInspector:
    def extract_hostname(self, target: str) -> str:
        clean = target.strip().lower()
        if not clean.startswith(("http://", "https://")):
            clean = "http://" + clean
        parsed = urlparse(clean)
        return parsed.hostname or target.lower()

    def check_link_shortener(self, domain: str) -> bool:
        clean = domain.lower().strip()
        if clean.startswith("www."):
            clean = clean[4:]
        return clean in settings.LINK_SHORTENERS

    def get_domain_age(self, domain: str) -> Tuple[Optional[int], bool, Optional[str], Optional[str]]:
        hostname = self.extract_hostname(domain)
        # SSRF check: do not query whois for internal/private hosts
        if hostname in ("localhost", "127.0.0.1", "0.0.0.0") or is_ip_private_or_blocked(hostname):
            return None, False, None, "Internal host queried; WHOIS check blocked."

        try:
            w = whois.whois(hostname)
            creation_date = w.creation_date

            if isinstance(creation_date, list):
                creation_date = creation_date[0]

            if not creation_date or not isinstance(creation_date, datetime):
                return None, False, None, "Creation date missing in WHOIS record"

            now = datetime.now(timezone.utc)
            if creation_date.tzinfo is None:
                creation_date = creation_date.replace(tzinfo=timezone.utc)

            age_days = max((now - creation_date).days, 0)
            is_new = age_days < settings.DOMAIN_AGE_THRESHOLD_DAYS
            creation_str = creation_date.strftime("%Y-%m-%d %H:%M:%S UTC")

            return age_days, is_new, creation_str, None
        except Exception as e:
            return None, False, None, f"WHOIS query error: {str(e)}"

    def inspect_ssl(self, domain: str, port: int = 443, timeout: float = 3.0) -> Tuple[bool, Optional[str], Optional[str]]:
        hostname = self.extract_hostname(domain)
        # SSRF check
        if hostname in ("localhost", "127.0.0.1", "0.0.0.0") or is_ip_private_or_blocked(hostname):
            return False, None, "Internal host; SSL check blocked."

        ctx = ssl.create_default_context()

        try:
            with socket.create_connection((hostname, port), timeout=timeout) as sock:
                with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()

                    issuer_info = cert.get("issuer", ())
                    issuer_str = "Unknown Issuer"
                    for entry in issuer_info:
                        for key, val in entry:
                            if key == "organizationName":
                                issuer_str = val
                                break
                            elif key == "commonName" and issuer_str == "Unknown Issuer":
                                issuer_str = val

                    not_after = cert.get("notAfter")
                    if not_after:
                        exp_dt = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
                        if datetime.now(timezone.utc) > exp_dt:
                            return False, issuer_str, "Certificate has expired"

                    return True, issuer_str, None
        except ssl.SSLCertVerificationError as e:
            return False, None, f"SSL verification failure: {e.verify_message}"
        except ssl.SSLError as e:
            return False, None, f"SSL handshake error: {str(e)}"
        except socket.timeout:
            return False, None, f"Connection timeout: {hostname}:{port}"
        except socket.gaierror:
            return False, None, f"DNS resolution failed: {hostname}"
        except Exception as e:
            return False, None, f"SSL check error: {str(e)}"
