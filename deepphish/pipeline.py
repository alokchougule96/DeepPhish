"""
DeepPhish Master Triage Pipeline
Orchestrates ingestion, PDF parsing, QR decoding, Playwright sandbox execution,
domain intelligence heuristics, and risk scoring engine into a unified workflow.
"""

import uuid
import asyncio
from typing import Optional, Union, Tuple, Set, List
from deepphish.schemas.scan import (
    ScanResult, InputModality, VerdictEnum, DomainIntelResult
)
from deepphish.parsers.pdf_parser import PDFParser
from deepphish.parsers.qr_parser import QRParser
from deepphish.intel.typosquatting import TyposquattingAnalyzer
from deepphish.intel.domain_info import DomainInfoInspector
from deepphish.sandbox.redirect_tracer import run_sync_sandbox_trace
from deepphish.engine.scoring import RiskScoringEngine


class TriageEngine:
    def __init__(self):
        self.pdf_parser = PDFParser()
        self.qr_parser = QRParser()
        self.typosquatting_analyzer = TyposquattingAnalyzer()
        self.domain_inspector = DomainInfoInspector()
        self.scoring_engine = RiskScoringEngine()

    def triage_url(self, raw_url: str) -> ScanResult:
        """
        Triages a single submitted raw URL string.
        """
        scan_id = str(uuid.uuid4())
        clean_url = raw_url.strip()

        # Step 1: Execute Sandbox Trace
        sandbox_res = run_sync_sandbox_trace(clean_url)
        terminal_url = sandbox_res.terminal_url or clean_url

        # Step 2: Domain Intelligence Check on Terminal Domain
        domain_intel = self._run_domain_intel(terminal_url)

        # Step 3: Calculate Risk Score and Verdict
        score, verdict, iocs = self.scoring_engine.calculate_score(
            pdf_actions=[],
            qr_codes=[],
            domain_intel=domain_intel,
            redirect_chain=sandbox_res.redirect_chain,
            dom_indicators=sandbox_res.dom_indicators
        )

        return ScanResult(
            scan_id=scan_id,
            modality=InputModality.URL,
            input_source=clean_url,
            verdict=verdict,
            threat_score=score,
            extracted_urls=[clean_url],
            qr_codes_detected=[],
            pdf_suspicious_actions=[],
            terminal_url=terminal_url,
            redirect_chain=sandbox_res.redirect_chain,
            hop_count=len(sandbox_res.redirect_chain),
            dom_indicators=sandbox_res.dom_indicators,
            domain_intel=domain_intel,
            iocs=iocs,
            screenshot_base64=sandbox_res.screenshot_base64,
            error_message=sandbox_res.error_message
        )

    def triage_file(self, file_bytes: bytes, filename: str) -> ScanResult:
        """
        Triages an uploaded document file (.pdf) or image file (.png, .jpg, .jpeg).
        """
        scan_id = str(uuid.uuid4())
        filename_lower = filename.lower()

        extracted_urls: Set[str] = set()
        qr_payloads: Set[str] = set()
        pdf_actions: List[str] = []

        if filename_lower.endswith(".pdf"):
            modality = InputModality.PDF
            # Parse PDF
            pdf_res = self.pdf_parser.parse_pdf(file_bytes)
            extracted_urls.update(pdf_res.urls)
            pdf_actions = pdf_res.suspicious_actions

            # Process extracted embedded images for QR codes ("quishing")
            for img_bytes in pdf_res.extracted_images:
                qr_found = self.qr_parser.parse_image_data(img_bytes)
                qr_payloads.update(qr_found)

        elif filename_lower.endswith((".png", ".jpg", ".jpeg", ".bmp", ".webp")):
            modality = InputModality.IMAGE
            # Process standalone image for QR codes
            qr_found = self.qr_parser.parse_image_data(file_bytes)
            qr_payloads.update(qr_found)

        else:
            modality = InputModality.URL
            # Fallback text scan for URLs
            try:
                text_content = file_bytes.decode("utf-8", errors="ignore")
                found_urls = self.pdf_parser.URL_REGEX.findall(text_content)
                extracted_urls.update(found_urls)
            except Exception:
                pass

        # Combine all candidate target URLs
        all_candidate_urls = list(extracted_urls.union(qr_payloads))

        # Select primary URL for Sandbox Tracing
        primary_url: Optional[str] = None
        if qr_payloads:
            primary_url = list(qr_payloads)[0]
        elif extracted_urls:
            primary_url = list(extracted_urls)[0]

        if not primary_url:
            # No actionable URL found in file
            score, verdict, iocs = self.scoring_engine.calculate_score(
                pdf_actions=pdf_actions,
                qr_codes=list(qr_payloads),
                domain_intel=DomainIntelResult(domain="none", is_shortener=False),
                redirect_chain=[],
                dom_indicators=self._empty_dom_indicators()
            )
            return ScanResult(
                scan_id=scan_id,
                modality=modality,
                input_source=filename,
                verdict=verdict,
                threat_score=score,
                extracted_urls=list(extracted_urls),
                qr_codes_detected=list(qr_payloads),
                pdf_suspicious_actions=pdf_actions,
                terminal_url="",
                redirect_chain=[],
                hop_count=0,
                dom_indicators=self._empty_dom_indicators(),
                domain_intel=DomainIntelResult(domain="none", is_shortener=False),
                iocs=iocs,
                screenshot_base64=None,
                error_message="No actionable HTTP/HTTPS URLs detected in uploaded file."
            )

        # Step 2: Trace target URL in Sandbox
        sandbox_res = run_sync_sandbox_trace(primary_url)
        terminal_url = sandbox_res.terminal_url or primary_url

        # Step 3: Domain Intelligence Check on Terminal Domain
        domain_intel = self._run_domain_intel(terminal_url)

        # Step 4: Calculate Risk Score & Verdict
        score, verdict, iocs = self.scoring_engine.calculate_score(
            pdf_actions=pdf_actions,
            qr_codes=list(qr_payloads),
            domain_intel=domain_intel,
            redirect_chain=sandbox_res.redirect_chain,
            dom_indicators=sandbox_res.dom_indicators
        )

        return ScanResult(
            scan_id=scan_id,
            modality=modality,
            input_source=filename,
            verdict=verdict,
            threat_score=score,
            extracted_urls=all_candidate_urls,
            qr_codes_detected=list(qr_payloads),
            pdf_suspicious_actions=pdf_actions,
            terminal_url=terminal_url,
            redirect_chain=sandbox_res.redirect_chain,
            hop_count=len(sandbox_res.redirect_chain),
            dom_indicators=sandbox_res.dom_indicators,
            domain_intel=domain_intel,
            iocs=iocs,
            screenshot_base64=sandbox_res.screenshot_base64,
            error_message=sandbox_res.error_message
        )

    def _run_domain_intel(self, terminal_url: str) -> DomainIntelResult:
        """
        Helper method to run typosquatting, WHOIS age, and SSL checks on the terminal URL domain.
        """
        domain = self.typosquatting_analyzer.extract_domain(terminal_url)

        # 1. Typosquatting / Punycode
        is_lookalike, matched_target, levenshtein_dist, is_punycode, unicode_domain = \
            self.typosquatting_analyzer.analyze_domain(terminal_url)

        # 2. Link Shortener
        is_shortener = self.domain_inspector.check_link_shortener(domain)

        # 3. WHOIS Domain Age
        age_days, is_new_domain, creation_str, whois_err = self.domain_inspector.get_domain_age(domain)

        # 4. SSL Certificate
        ssl_valid, ssl_issuer, ssl_err = self.domain_inspector.check_ssl_certificate(domain)

        return DomainIntelResult(
            domain=domain,
            is_lookalike=is_lookalike,
            target_matched=matched_target,
            levenshtein_distance=levenshtein_dist,
            is_punycode=is_punycode,
            unicode_domain=unicode_domain,
            domain_age_days=age_days,
            is_new_domain=is_new_domain,
            whois_creation_date=creation_str,
            ssl_valid=ssl_valid,
            ssl_issuer=ssl_issuer,
            ssl_error=ssl_err,
            is_shortener=is_shortener
        )

    def _empty_dom_indicators(self):
        from deepphish.schemas.scan import DOMIndicators
        return DOMIndicators()
