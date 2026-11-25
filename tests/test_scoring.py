"""
Unit tests for Risk Scoring Engine.
"""

import pytest
from deepphish.engine.scoring import RiskScoringEngine
from deepphish.schemas.scan import (
    DomainIntelResult, DOMIndicators, RedirectHop, VerdictEnum
)


def test_scoring_safe_verdict():
    engine = RiskScoringEngine()
    domain_intel = DomainIntelResult(
        domain="example.com",
        is_lookalike=False,
        is_punycode=False,
        is_new_domain=False,
        ssl_valid=True
    )
    score, verdict, iocs = engine.calculate_score(
        pdf_actions=[],
        qr_codes=[],
        domain_intel=domain_intel,
        redirect_chain=[RedirectHop(step=1, url="http://example.com", status_code=200, domain="example.com")],
        dom_indicators=DOMIndicators()
    )
    assert score == 0
    assert verdict == VerdictEnum.SAFE
    assert len(iocs) == 0


def test_scoring_suspicious_verdict():
    engine = RiskScoringEngine()
    domain_intel = DomainIntelResult(
        domain="example.com",
        is_lookalike=False,
        is_punycode=False,
        is_new_domain=True,  # +25
        ssl_valid=True
    )
    # Plus QR payload (+20) -> Score = 45 -> SUSPICIOUS
    score, verdict, iocs = engine.calculate_score(
        pdf_actions=[],
        qr_codes=["https://example.com/qr"],
        domain_intel=domain_intel,
        redirect_chain=[RedirectHop(step=1, url="http://example.com", status_code=200, domain="example.com")],
        dom_indicators=DOMIndicators()
    )
    assert score == 45
    assert verdict == VerdictEnum.SUSPICIOUS
    assert len(iocs) == 2


def test_scoring_critical_phishing_verdict():
    engine = RiskScoringEngine()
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
    # Sum: 35 + 25 + 15 + 30 = 105 -> capped at 100 -> CRITICAL PHISHING
    score, verdict, iocs = engine.calculate_score(
        pdf_actions=["/Launch action"], # +30
        qr_codes=[],
        domain_intel=domain_intel,
        redirect_chain=[
            RedirectHop(step=1, url="http://bit.ly/123", domain="bit.ly"),
            RedirectHop(step=2, url="http://short.url/456", domain="short.url"),
            RedirectHop(step=3, url="http://paypa1.com", domain="paypa1.com")
        ],
        dom_indicators=dom
    )
    assert score == 100
    assert verdict == VerdictEnum.CRITICAL_PHISHING
    assert len(iocs) >= 4
