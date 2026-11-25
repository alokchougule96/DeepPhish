"""
Typosquatting & IDN Homoglyph Analyzer
Calculates Levenshtein distance against top targeted brand domains and detects Punycode/IDN homoglyphs.
"""

import idna
import Levenshtein
from urllib.parse import urlparse
from typing import Tuple, Optional, Set
from deepphish.config import TOP_TARGET_DOMAINS, MAX_LEVENSHTEIN_DISTANCE


class TyposquattingAnalyzer:
    def __init__(self, target_domains: Optional[Set[str]] = None):
        self.target_domains = target_domains if target_domains is not None else TOP_TARGET_DOMAINS

    def extract_domain(self, url_or_domain: str) -> str:
        """
        Extracts lowercase registered hostname from a URL or raw domain string.
        """
        clean_input = url_or_domain.strip().lower()
        if not clean_input.startswith(("http://", "https://")):
            clean_input = "http://" + clean_input

        parsed = urlparse(clean_input)
        hostname = parsed.hostname or url_or_domain.lower()
        
        # Remove leading 'www.' if present for clean comparison
        if hostname.startswith("www."):
            hostname = hostname[4:]
        return hostname

    def check_punycode_and_homoglyphs(self, domain: str) -> Tuple[bool, str]:
        """
        Checks if the domain is Punycode (starts with xn--) or contains IDN homoglyphs.
        Returns (is_punycode, unicode_domain).
        """
        domain_lower = domain.lower()
        is_punycode = False
        unicode_domain = domain_lower

        if "xn--" in domain_lower:
            is_punycode = True
            try:
                # Decode punycode labels to unicode
                unicode_domain = idna.decode(domain_lower)
            except Exception:
                unicode_domain = domain_lower
        else:
            try:
                # Try encoding to ASCII to see if it's already unicode non-ASCII
                encoded = idna.encode(domain_lower).decode("ascii")
                if "xn--" in encoded:
                    is_punycode = True
                    unicode_domain = domain_lower
            except Exception:
                pass

        return is_punycode, unicode_domain

    def analyze_domain(self, domain_or_url: str) -> Tuple[bool, Optional[str], Optional[int], bool, str]:
        """
        Analyzes a domain/URL for typosquatting lookalikes and Punycode homoglyphs.
        
        Returns:
            (is_lookalike, matched_target, min_distance, is_punycode, unicode_domain)
        """
        domain = self.extract_domain(domain_or_url)
        is_punycode, unicode_domain = self.check_punycode_and_homoglyphs(domain)

        # Exact match check against target domains -> NOT a typosquatting attack
        if domain in self.target_domains:
            return False, domain, 0, is_punycode, unicode_domain

        best_match: Optional[str] = None
        min_distance: int = 999

        # Calculate Levenshtein distance against reference brand domains
        for target in self.target_domains:
            # Compare primary SLD parts (e.g. 'paypa1' vs 'paypal')
            domain_sld = domain.split(".")[0]
            target_sld = target.split(".")[0]

            dist_sld = Levenshtein.distance(domain_sld, target_sld)
            dist_full = Levenshtein.distance(domain, target)
            dist = min(dist_sld, dist_full)

            if dist < min_distance:
                min_distance = dist
                best_match = target

        # Flag as lookalike if Levenshtein distance <= 2 or Punycode homoglyph attack
        is_lookalike = (min_distance <= MAX_LEVENSHTEIN_DISTANCE and min_distance > 0) or is_punycode

        return is_lookalike, (best_match if is_lookalike else None), (min_distance if is_lookalike else None), is_punycode, unicode_domain
