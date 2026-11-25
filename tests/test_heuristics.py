import pytest
from services.heuristics.typosquat import TyposquatDetector
from services.heuristics.whois_lookup import WhoisSSLInspector
from services.heuristics.scoring_engine import DeterministicScoringEngine
from api.v1.schemas import DomainIntelResult, DOMIndicators, RedirectHop, VerdictEnum


def test_typosquat_exact_brand_match():
    detector = TyposquatDetector()
    res = detector.analyze("https://paypal.com/login")
    assert res.is_lookalike is False
    assert res.levenshtein_distance == 0


def test_typosquat_levenshtein_edit_distance():
    detector = TyposquatDetector()
    # 'paypa1.com' vs 'paypal.com' (dist = 1)
    res = detector.analyze("http://paypa1.com/verify")
    assert res.is_lookalike is True
    assert res.target_matched == "paypal.com"
    assert res.levenshtein_distance == 1


def test_cyrillic_homoglyph_detection():
    detector = TyposquatDetector()
    # 'pаypal.com' using Cyrillic 'а' (\u0430)
    cyrillic_domain = "p\u0430ypal.com"
    res = detector.analyze(cyrillic_domain)
    assert res.is_homoglyph is True
    assert res.is_lookalike is True
    assert res.normalized_ascii_domain == "paypal.com"


def test_link_shortener_recognition():
    inspector = WhoisSSLInspector()
    assert inspector.check_link_shortener("bit.ly") is True
    assert inspector.check_link_shortener("t.co") is True
    assert inspector.check_link_shortener("microsoft.com") is False


def test_scoring_engine_critical_phishing():
    engine = DeterministicScoringEngine()
    domain_intel = DomainIntelResult(
        domain="paypa1.com",
        is_lookalike=True,  # +35
        target_matched="paypal.com",
        levenshtein_distance=1,
        is_new_domain=True,  # +25
        is_shortener=True,   # +15
        ssl_valid=False
    )
    dom = DOMIndicators(
        has_password_input=True,  # +30
        has_deceptive_title=True
    )
    score, verdict, iocs = engine.calculate_score(
        pdf_actions=["/Launch action directive"],  # +30
        qr_codes=["https://paypa1.com/qr"],      # +20
        domain_intel=domain_intel,
        redirect_chain=[
            RedirectHop(step=1, url="http://bit.ly/xyz", domain="bit.ly"),
            RedirectHop(step=2, url="http://paypa1.com", domain="paypa1.com")
        ],
        dom_indicators=dom
    )
    assert score == 100
    assert verdict == VerdictEnum.CRITICAL_PHISHING
    assert len(iocs) >= 5
