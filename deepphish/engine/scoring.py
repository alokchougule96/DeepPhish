"""
Comprehensive Risk Scoring Engine (0 - 100)
Calculates aggregate threat score based on weighted forensic schema and outputs final triage verdict.
"""

from typing import List, Tuple
from deepphish.schemas.scan import (
    VerdictEnum, IOCItem, DOMIndicators, DomainIntelResult, RedirectHop
)
from deepphish.config import (
    WEIGHT_SUSPICIOUS_PDF_ACTION,
    WEIGHT_QR_PAYLOAD,
    WEIGHT_TYPOSQUATTING_PUNYCODE,
    WEIGHT_NEW_DOMAIN,
    WEIGHT_MULTI_HOP_SHORTENER,
    WEIGHT_CREDENTIAL_HARVESTING,
    THRESHOLD_SAFE_MAX,
    THRESHOLD_SUSPICIOUS_MAX,
    MULTI_HOP_THRESHOLD
)


class RiskScoringEngine:
    def calculate_score(
        self,
        pdf_actions: List[str],
        qr_codes: List[str],
        domain_intel: DomainIntelResult,
        redirect_chain: List[RedirectHop],
        dom_indicators: DOMIndicators
    ) -> Tuple[int, VerdictEnum, List[IOCItem]]:
        """
        Calculates aggregate threat score (0-100), categorizes final verdict,
        and constructs itemized Indicators of Compromise (IOC) breakdown.
        """
        iocs: List[IOCItem] = []
        raw_score = 0

        # 1. Suspicious PDF Actions (/Launch, embedded JS) -> +30
        if pdf_actions:
            raw_score += WEIGHT_SUSPICIOUS_PDF_ACTION
            iocs.append(
                IOCItem(
                    rule="SUSPICIOUS_PDF_ACTIONS",
                    points=WEIGHT_SUSPICIOUS_PDF_ACTION,
                    category="PDF Forensics",
                    details=f"PDF contains {len(pdf_actions)} suspicious action object(s): {', '.join(pdf_actions[:2])}"
                )
            )

        # 2. Payload Concealed inside QR Code ("Quishing") -> +20
        if qr_codes:
            raw_score += WEIGHT_QR_PAYLOAD
            iocs.append(
                IOCItem(
                    rule="QR_CODE_CONCEALED_PAYLOAD",
                    points=WEIGHT_QR_PAYLOAD,
                    category="Quishing Forensics",
                    details=f"Extracted {len(qr_codes)} QR code payload(s): {', '.join(qr_codes[:2])}"
                )
            )

        # 3. Lookalike / Punycode Domain (Levenshtein <= 2 or homoglyph) -> +35
        if domain_intel.is_lookalike or domain_intel.is_punycode:
            raw_score += WEIGHT_TYPOSQUATTING_PUNYCODE
            details_str = []
            if domain_intel.is_lookalike and domain_intel.target_matched:
                details_str.append(
                    f"Domain '{domain_intel.domain}' is a typosquatted lookalike of target brand '{domain_intel.target_matched}' (Levenshtein dist={domain_intel.levenshtein_distance})"
                )
            if domain_intel.is_punycode:
                details_str.append(
                    f"Domain utilizes Punycode IDN homoglyph encoding (xn-- -> {domain_intel.unicode_domain})"
                )
            iocs.append(
                IOCItem(
                    rule="TYPOSQUATTING_PUNYCODE_DOMAIN",
                    points=WEIGHT_TYPOSQUATTING_PUNYCODE,
                    category="Domain Intelligence",
                    details="; ".join(details_str)
                )
            )

        # 4. Newly Registered Domain (< 30 days) -> +25
        if domain_intel.is_new_domain:
            raw_score += WEIGHT_NEW_DOMAIN
            age_str = f"{domain_intel.domain_age_days} days" if domain_intel.domain_age_days is not None else "unknown"
            iocs.append(
                IOCItem(
                    rule="NEWLY_REGISTERED_DOMAIN",
                    points=WEIGHT_NEW_DOMAIN,
                    category="Infrastructure",
                    details=f"Domain '{domain_intel.domain}' was registered recently ({age_str} old, creation: {domain_intel.whois_creation_date or 'N/A'})"
                )
            )

        # 5. Multi-Hop Redirect (>= 3 hops) or Link Shortener -> +15
        hop_count = len(redirect_chain)
        is_shortener = domain_intel.is_shortener
        if hop_count >= MULTI_HOP_THRESHOLD or is_shortener:
            raw_score += WEIGHT_MULTI_HOP_SHORTENER
            reasons = []
            if hop_count >= MULTI_HOP_THRESHOLD:
                reasons.append(f"Redirect chain contains {hop_count} hops (threshold >= {MULTI_HOP_THRESHOLD})")
            if is_shortener:
                reasons.append(f"Utilizes known link shortener service domain '{domain_intel.domain}'")
            iocs.append(
                IOCItem(
                    rule="MULTI_HOP_OR_LINK_SHORTENER",
                    points=WEIGHT_MULTI_HOP_SHORTENER,
                    category="Redirect Chain",
                    details="; ".join(reasons)
                )
            )

        # 6. Password/Credential Form on Unverified Domain -> +30
        if dom_indicators.has_password_input or dom_indicators.has_off_domain_form or dom_indicators.has_deceptive_title:
            raw_score += WEIGHT_CREDENTIAL_HARVESTING
            evidence = []
            if dom_indicators.has_password_input:
                evidence.append("Terminal DOM contains password input field (<input type='password'>)")
            if dom_indicators.has_off_domain_form:
                evidence.append(f"Form action points off-domain ({', '.join(dom_indicators.off_domain_form_actions[:2])})")
            if dom_indicators.has_deceptive_title:
                evidence.append(f"Page title '{dom_indicators.page_title}' displays brand/login phishing keywords")
            iocs.append(
                IOCItem(
                    rule="CREDENTIAL_HARVESTING_INDICATORS",
                    points=WEIGHT_CREDENTIAL_HARVESTING,
                    category="DOM Inspection",
                    details="; ".join(evidence)
                )
            )

        # Cap score at 100
        final_score = min(raw_score, 100)

        # Determine Verdict
        if final_score <= THRESHOLD_SAFE_MAX:
            verdict = VerdictEnum.SAFE
        elif final_score <= THRESHOLD_SUSPICIOUS_MAX:
            verdict = VerdictEnum.SUSPICIOUS
        else:
            verdict = VerdictEnum.CRITICAL_PHISHING

        return final_score, verdict, iocs
