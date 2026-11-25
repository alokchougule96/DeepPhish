import idna
import Levenshtein
from urllib.parse import urlparse
from typing import Tuple, Optional, Set, Dict

from config.settings import settings
from core.exceptions import TyposquatAnalysisError
from core.logging import logger


class TyposquatAnalysisResult:
    def __init__(self):
        self.domain: str = ""
        self.is_lookalike: bool = False
        self.target_matched: Optional[str] = None
        self.levenshtein_distance: Optional[int] = None
        self.is_punycode: bool = False
        self.is_homoglyph: bool = False
        self.unicode_domain: str = ""
        self.normalized_ascii_domain: str = ""


class TyposquatDetector:
    HOMOGLYPH_MAP: Dict[str, str] = {
        # Cyrillic Homoglyphs
        '\u0430': 'a', '\u0431': 'b', '\u0432': 'v', '\u0433': 'g', '\u0435': 'e',
        '\u0455': 's', '\u0456': 'i', '\u0457': 'i', '\u0458': 'j', '\u043e': 'o',
        '\u0440': 'p', '\u0441': 'c', '\u0443': 'y', '\u0445': 'x', '\u044c': 'b',
        # Greek Homoglyphs
        '\u03b1': 'a', '\u03b2': 'b', '\u03b5': 'e', '\u03b7': 'h', '\u03b9': 'i',
        '\u03ba': 'k', '\u03bf': 'o', '\u03c1': 'p', '\u03c5': 'y', '\u03c7': 'x'
    }

    def __init__(self, target_domains: Optional[Set[str]] = None):
        self.target_domains = target_domains or settings.TARGET_DOMAINS

    def extract_domain(self, input_str: str) -> str:
        clean = input_str.strip().lower()
        if not clean.startswith(("http://", "https://")):
            clean = "http://" + clean
        parsed = urlparse(clean)
        hostname = parsed.hostname or input_str.lower()
        if hostname.startswith("www."):
            hostname = hostname[4:]
        return hostname

    def detect_homoglyphs(self, domain: str) -> Tuple[bool, str]:
        normalized = []
        found_homoglyph = False
        for char in domain:
            if char in self.HOMOGLYPH_MAP:
                found_homoglyph = True
                normalized.append(self.HOMOGLYPH_MAP[char])
            else:
                normalized.append(char)
        return found_homoglyph, "".join(normalized)

    def analyze(self, target_input: str) -> TyposquatAnalysisResult:
        result = TyposquatAnalysisResult()
        domain = self.extract_domain(target_input)
        result.domain = domain

        # Punycode check
        if "xn--" in domain:
            result.is_punycode = True
            try:
                result.unicode_domain = idna.decode(domain)
            except Exception:
                result.unicode_domain = domain
        else:
            try:
                encoded = idna.encode(domain).decode("ascii")
                if "xn--" in encoded:
                    result.is_punycode = True
                    result.unicode_domain = domain
                else:
                    result.unicode_domain = domain
            except Exception:
                result.unicode_domain = domain

        # Homoglyph check
        is_homo, normalized_ascii = self.detect_homoglyphs(result.unicode_domain)
        result.is_homoglyph = is_homo
        result.normalized_ascii_domain = normalized_ascii

        # Exact match check
        if domain in self.target_domains or normalized_ascii in self.target_domains:
            if not result.is_homoglyph and not result.is_punycode:
                result.is_lookalike = False
                result.target_matched = domain
                result.levenshtein_distance = 0
                return result

        best_match: Optional[str] = None
        min_dist: int = 999
        eval_domain = normalized_ascii if result.is_homoglyph else domain

        for target in self.target_domains:
            domain_sld = eval_domain.split(".")[0]
            target_sld = target.split(".")[0]

            dist_sld = Levenshtein.distance(domain_sld, target_sld)
            dist_full = Levenshtein.distance(eval_domain, target)
            dist = min(dist_sld, dist_full)

            if dist < min_dist:
                min_dist = dist
                best_match = target

        result.is_lookalike = (min_dist <= settings.LEVENSHTEIN_MAX_DISTANCE and min_dist > 0) or result.is_punycode or result.is_homoglyph
        result.target_matched = best_match if result.is_lookalike else None
        result.levenshtein_distance = min_dist if result.is_lookalike else None

        return result
