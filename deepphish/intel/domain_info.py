"""
Domain Age & SSL Infrastructure Inspector
Queries WHOIS/RDAP to evaluate domain registration age and inspects SSL certificate validity and issuer.
"""

import ssl
import socket
import whois
from datetime import datetime, timezone
from urllib.parse import urlparse
from typing import Dict, Any, Optional, Tuple
from deepphish.config import DOMAIN_AGE_SUSPICIOUS_DAYS, LINK_SHORTENERS


class DomainInfoInspector:
    def extract_hostname(self, url_or_domain: str) -> str:
        """
        Extracts clean hostname from URL or raw domain string.
        """
        clean = url_or_domain.strip().lower()
        if not clean.startswith(("http://", "https://")):
            clean = "http://" + clean
        parsed = urlparse(clean)
        hostname = parsed.hostname or url_or_domain.lower()
        return hostname

    def check_link_shortener(self, domain: str) -> bool:
        """
        Checks if the domain is a known link shortener service.
        """
        domain_clean = domain.lower().strip()
        if domain_clean.startswith("www."):
            domain_clean = domain_clean[4:]
        return domain_clean in LINK_SHORTENERS

    def get_domain_age(self, domain: str) -> Tuple[Optional[int], bool, Optional[str], Optional[str]]:
        """
        Queries WHOIS for domain creation date and calculates domain age in days.
        Returns: (age_in_days, is_new_domain, creation_date_str, error_msg)
        """
        hostname = self.extract_hostname(domain)
        original_timeout = socket.getdefaulttimeout()
        try:
            socket.setdefaulttimeout(3.0)
            w = whois.whois(hostname)
            creation_date = w.creation_date

            if isinstance(creation_date, list):
                creation_date = creation_date[0]

            if not creation_date or not isinstance(creation_date, datetime):
                return None, False, None, "Creation date not found in WHOIS record"

            # Normalize datetime to UTC
            now = datetime.now(timezone.utc)
            if creation_date.tzinfo is None:
                creation_date = creation_date.replace(tzinfo=timezone.utc)

            age_days = (now - creation_date).days
            if age_days < 0:
                age_days = 0

            is_new = age_days < DOMAIN_AGE_SUSPICIOUS_DAYS
            creation_str = creation_date.strftime("%Y-%m-%d %H:%M:%S UTC")

            return age_days, is_new, creation_str, None

        except Exception as e:
            return None, False, None, f"WHOIS query failed: {str(e)}"
        finally:
            socket.setdefaulttimeout(original_timeout)

    def check_ssl_certificate(self, domain: str, port: int = 443, timeout: float = 5.0) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Inspects SSL certificate using standard ssl and socket.
        Returns: (ssl_valid, issuer_name, error_message)
        """
        hostname = self.extract_hostname(domain)
        context = ssl.create_default_context()

        try:
            with socket.create_connection((hostname, port), timeout=timeout) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()

                    # Extract Issuer Organization or Common Name
                    issuer_info = cert.get("issuer", ())
                    issuer_str = "Unknown Issuer"
                    for entry in issuer_info:
                        for key, val in entry:
                            if key == "organizationName":
                                issuer_str = val
                                break
                            elif key == "commonName" and issuer_str == "Unknown Issuer":
                                issuer_str = val

                    # Check certificate validity expiration date
                    not_after_str = cert.get("notAfter")
                    if not_after_str:
                        not_after_dt = datetime.strptime(not_after_str, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
                        now_dt = datetime.now(timezone.utc)
                        if now_dt > not_after_dt:
                            return False, issuer_str, "Certificate has expired"

                    return True, issuer_str, None

        except ssl.SSLCertVerificationError as e:
            return False, None, f"SSL verification error: {e.verify_message}"
        except ssl.SSLError as e:
            return False, None, f"SSL handshake error: {str(e)}"
        except socket.timeout:
            return False, None, f"Connection timeout connecting to {hostname}:{port}"
        except socket.gaierror:
            return False, None, f"DNS resolution failed for {hostname}"
        except Exception as e:
            return False, None, f"SSL check error: {str(e)}"
