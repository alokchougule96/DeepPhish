from typing import List, Tuple
from config.settings import settings
from api.v1.schemas import VerdictEnum, IOCItem, DOMIndicators, DomainIntelResult, RedirectHop


class DeterministicScoringEngine:
    def calculate_score(
        self,
        pdf_actions: List[str],
        qr_codes: List[str],
        domain_intel: DomainIntelResult,
        redirect_chain: List[RedirectHop],
        dom_indicators: DOMIndicators
    ) -> Tuple[int, VerdictEnum, List[IOCItem]]:
        iocs: List[IOCItem] = []
        raw_score = 0

        # PDF Actions (+30)
        if pdf_actions:
            raw_score += settings.WEIGHT_PDF_SUSPICIOUS_ACTION
            iocs.append(
                IOCItem(
                    rule="SUSPICIOUS_PDF_ACTIONS",
                    points=settings.WEIGHT_PDF_SUSPICIOUS_ACTION,
                    category="PDF Forensics",
                    details=f"PDF contains {len(pdf_actions)} action directive(s): {', '.join(pdf_actions[:2])}"
                )
            )

        # Quishing QR Payload (+20)
        if qr_codes:
            raw_score += settings.WEIGHT_QR_PAYLOAD
            iocs.append(
                IOCItem(
                    rule="QR_CODE_CONCEALED_PAYLOAD",
                    points=settings.WEIGHT_QR_PAYLOAD,
                    category="Quishing Forensics",
                    details=f"Decoded {len(qr_codes)} QR code target payload(s): {', '.join(qr_codes[:2])}"
                )
            )

        # Typosquatting / Punycode / Homoglyph (+35)
        if domain_intel.is_lookalike or domain_intel.is_punycode or domain_intel.is_homoglyph:
            raw_score += settings.WEIGHT_TYPOSQUATTING_HOMOGLYPH
            evidence = []
            if domain_intel.is_lookalike and domain_intel.target_matched:
                evidence.append(
                    f"Domain '{domain_intel.domain}' is a typosquatted lookalike of target brand '{domain_intel.target_matched}' (Levenshtein dist={domain_intel.levenshtein_distance})"
                )
            if domain_intel.is_punycode:
                evidence.append(
                    f"Domain utilizes Punycode IDN encoding (xn-- -> {domain_intel.unicode_domain})"
                )
            if domain_intel.is_homoglyph:
                evidence.append(
                    f"Domain utilizes Cyrillic/Greek homoglyph character spoofing"
                )
            iocs.append(
                IOCItem(
                    rule="TYPOSQUATTING_HOMOGLYPH_DOMAIN",
                    points=settings.WEIGHT_TYPOSQUATTING_HOMOGLYPH,
                    category="Domain Intelligence",
                    details="; ".join(evidence)
                )
            )

        # Newly Registered Domain (+25)
        if domain_intel.is_new_domain:
            raw_score += settings.WEIGHT_NEW_DOMAIN
            age_str = f"{domain_intel.domain_age_days} days" if domain_intel.domain_age_days is not None else "unknown"
            iocs.append(
                IOCItem(
                    rule="NEWLY_REGISTERED_DOMAIN",
                    points=settings.WEIGHT_NEW_DOMAIN,
                    category="Infrastructure",
                    details=f"Domain '{domain_intel.domain}' was registered recently ({age_str} old, creation: {domain_intel.whois_creation_date or 'N/A'})"
                )
            )

        # Multi-Hop Redirect (>= 3 hops) or Link Shortener (+15)
        hop_count = len(redirect_chain)
        if hop_count >= 3 or domain_intel.is_shortener:
            raw_score += settings.WEIGHT_MULTI_HOP_SHORTENER
            reasons = []
            if hop_count >= 3:
                reasons.append(f"Redirect chain contains {hop_count} hops")
            if domain_intel.is_shortener:
                reasons.append(f"Utilizes known link shortener service domain '{domain_intel.domain}'")
            iocs.append(
                IOCItem(
                    rule="MULTI_HOP_OR_LINK_SHORTENER",
                    points=settings.WEIGHT_MULTI_HOP_SHORTENER,
                    category="Redirect Chain",
                    details="; ".join(reasons)
                )
            )

        # Credential Harvesting DOM Indicators (+30)
        if dom_indicators.has_password_input or dom_indicators.has_off_domain_form or dom_indicators.has_deceptive_title:
            raw_score += settings.WEIGHT_CREDENTIAL_HARVESTING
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
                    points=settings.WEIGHT_CREDENTIAL_HARVESTING,
                    category="DOM Inspection",
                    details="; ".join(evidence)
                )
            )

        final_score = min(raw_score, 100)

        if final_score <= settings.THRESHOLD_SAFE_MAX:
            verdict = VerdictEnum.SAFE
        elif final_score <= settings.THRESHOLD_SUSPICIOUS_MAX:
            verdict = VerdictEnum.SUSPICIOUS
        else:
            verdict = VerdictEnum.CRITICAL_PHISHING

        return final_score, verdict, iocs
