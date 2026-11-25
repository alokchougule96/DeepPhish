"""
Unit tests for Typosquatting and Domain Intelligence modules.
"""

import pytest
from deepphish.intel.typosquatting import TyposquattingAnalyzer
from deepphish.intel.domain_info import DomainInfoInspector


def test_typosquatting_exact_match():
    analyzer = TyposquattingAnalyzer()
    is_lookalike, matched, dist, is_punycode, _ = analyzer.analyze_domain("https://paypal.com/login")
    assert is_lookalike is False
    assert matched == "paypal.com"
    assert dist == 0


def test_typosquatting_levenshtein_lookalike():
    analyzer = TyposquattingAnalyzer()
    # 'paypa1.com' vs 'paypal.com' (dist = 1)
    is_lookalike, matched, dist, is_punycode, _ = analyzer.analyze_domain("http://paypa1.com/verify")
    assert is_lookalike is True
    assert matched == "paypal.com"
    assert dist == 1


def test_typosquatting_punycode_homoglyph():
    analyzer = TyposquattingAnalyzer()
    # 'xn--pypal-4ve.com'
    is_lookalike, matched, dist, is_punycode, unicode_domain = analyzer.analyze_domain("http://xn--pypal-4ve.com")
    assert is_punycode is True
    assert is_lookalike is True


def test_link_shortener_check():
    inspector = DomainInfoInspector()
    assert inspector.check_link_shortener("bit.ly") is True
    assert inspector.check_link_shortener("tinyurl.com") is True
    assert inspector.check_link_shortener("google.com") is False
