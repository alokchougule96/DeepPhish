import uuid
from typing import Set, List, Optional
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from fastapi.responses import JSONResponse

from config.settings import settings
from core.exceptions import DeepPhishException, InvalidInputFormatError, SSRFSecurityError
from core.logging import logger
from core.security import compute_sha256, sanitize_url, is_safe_public_url
from api.v1.schemas import URLScanRequest, ScanResult, InputModality, DomainIntelResult, DOMIndicators
from services.extractors.pdf_scanner import PDFScanner
from services.extractors.qr_decoder import QRDecoder
from services.sandbox.browser_tracer import run_sync_browser_trace
from services.heuristics.typosquat import TyposquatDetector
from services.heuristics.whois_lookup import WhoisSSLInspector
from services.heuristics.scoring_engine import DeterministicScoringEngine

router = APIRouter()

pdf_scanner = PDFScanner()
qr_decoder = QRDecoder()
typosquat_detector = TyposquatDetector()
whois_ssl_inspector = WhoisSSLInspector()
scoring_engine = DeterministicScoringEngine()


def execute_domain_intel(terminal_url: str) -> DomainIntelResult:
    domain = typosquat_detector.extract_domain(terminal_url)

    typosquat_res = typosquat_detector.analyze(terminal_url)
    is_shortener = whois_ssl_inspector.check_link_shortener(domain)
    age_days, is_new, creation_str, whois_err = whois_ssl_inspector.get_domain_age(domain)
    ssl_valid, ssl_issuer, ssl_err = whois_ssl_inspector.inspect_ssl(domain)

    return DomainIntelResult(
        domain=domain,
        is_lookalike=typosquat_res.is_lookalike,
        target_matched=typosquat_res.target_matched,
        levenshtein_distance=typosquat_res.levenshtein_distance,
        is_punycode=typosquat_res.is_punycode,
        is_homoglyph=typosquat_res.is_homoglyph,
        unicode_domain=typosquat_res.unicode_domain,
        domain_age_days=age_days,
        is_new_domain=is_new,
        whois_creation_date=creation_str,
        ssl_valid=ssl_valid,
        ssl_issuer=ssl_issuer,
        ssl_error=ssl_err,
        is_shortener=is_shortener
    )


@router.post("/scan/url", response_model=ScanResult, tags=["Phishing Triage"])
def scan_url(payload: URLScanRequest):
    if not payload.url or not payload.url.strip():
        raise InvalidInputFormatError("Target URL string parameter cannot be empty.")

    clean_url = sanitize_url(payload.url)

    # SSRF Protection Check
    if settings.ENABLE_SSRF_PROTECTION:
        is_safe, reason = is_safe_public_url(clean_url)
        if not is_safe:
            raise SSRFSecurityError(f"Security Alert (SSRF Blocked): {reason}")

    scan_id = str(uuid.uuid4())
    sha256_hash = compute_sha256(clean_url.encode("utf-8"))

    try:
        browser_res = run_sync_browser_trace(clean_url)
        terminal_url = browser_res.terminal_url or clean_url

        domain_intel = execute_domain_intel(terminal_url)

        score, verdict, iocs = scoring_engine.calculate_score(
            pdf_actions=[],
            qr_codes=[],
            domain_intel=domain_intel,
            redirect_chain=browser_res.redirect_chain,
            dom_indicators=browser_res.dom_indicators
        )

        return ScanResult(
            scan_id=scan_id,
            sha256_hash=sha256_hash,
            modality=InputModality.URL,
            input_source=clean_url,
            verdict=verdict,
            threat_score=score,
            extracted_urls=[clean_url],
            qr_codes_detected=[],
            pdf_suspicious_actions=[],
            terminal_url=terminal_url,
            redirect_chain=browser_res.redirect_chain,
            hop_count=len(browser_res.redirect_chain),
            dom_indicators=browser_res.dom_indicators,
            domain_intel=domain_intel,
            iocs=iocs,
            screenshot_base64=browser_res.screenshot_base64,
            error_message=None
        )
    except DeepPhishException as dpe:
        logger.error("DeepPhish exception during URL triage", extra={"context": {"error": dpe.message}})
        raise HTTPException(status_code=dpe.status_code, detail=dpe.message)
    except Exception as e:
        logger.error("Unhandled exception during URL scan execution", extra={"context": {"error": str(e)}})
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("/scan/file", response_model=ScanResult, tags=["Phishing Triage"])
def scan_file(file: UploadFile = File(...)):
    try:
        if not file or not file.filename:
            raise InvalidInputFormatError("No upload payload supplied or missing filename attribute.")

        filename = file.filename

        # Read with size limit validation to prevent memory exhaustion / DoS
        max_bytes = settings.MAX_UPLOAD_SIZE_BYTES
        file_bytes = file.file.read(max_bytes + 1)

        if not file_bytes:
            raise InvalidInputFormatError("Uploaded payload is 0 bytes.")

        if len(file_bytes) > max_bytes:
            raise InvalidInputFormatError(f"Uploaded file exceeds maximum permitted size of {max_bytes // (1024 * 1024)} MB.")

        scan_id = str(uuid.uuid4())
        sha256_hash = compute_sha256(file_bytes)
        filename_lower = filename.lower()

        extracted_urls: Set[str] = set()
        qr_payloads: Set[str] = set()
        pdf_actions: List[str] = []

        if filename_lower.endswith(".pdf"):
            modality = InputModality.PDF
            pdf_res = pdf_scanner.scan_pdf(file_bytes)
            extracted_urls.update(pdf_res.urls)
            qr_payloads.update(pdf_res.qr_payloads)
            pdf_actions = pdf_res.suspicious_actions

        elif filename_lower.endswith((".png", ".jpg", ".jpeg", ".bmp", ".webp")):
            modality = InputModality.IMAGE
            qr_found = qr_decoder.decode_bytes(file_bytes)
            qr_payloads.update(qr_found)

        else:
            modality = InputModality.URL
            try:
                text_content = file_bytes.decode("utf-8", errors="ignore")
                found = pdf_scanner.URL_REGEX.findall(text_content)
                extracted_urls.update(found)
            except Exception:
                pass

        all_candidates = list(extracted_urls.union(qr_payloads))

        primary_url: Optional[str] = None
        if qr_payloads:
            primary_url = list(qr_payloads)[0]
        elif extracted_urls:
            primary_url = list(extracted_urls)[0]

        if not primary_url:
            empty_intel = DomainIntelResult(domain="none", is_shortener=False)
            empty_dom = DOMIndicators()
            score, verdict, iocs = scoring_engine.calculate_score(
                pdf_actions=pdf_actions,
                qr_codes=list(qr_payloads),
                domain_intel=empty_intel,
                redirect_chain=[],
                dom_indicators=empty_dom
            )
            return ScanResult(
                scan_id=scan_id,
                sha256_hash=sha256_hash,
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
                dom_indicators=empty_dom,
                domain_intel=empty_intel,
                iocs=iocs,
                screenshot_base64=None,
                error_message="No actionable target URL detected in file payload."
            )

        # Validate primary URL against SSRF
        if settings.ENABLE_SSRF_PROTECTION:
            is_safe, reason = is_safe_public_url(primary_url)
            if not is_safe:
                raise SSRFSecurityError(f"Embedded target URL blocked by SSRF filter: {reason}")

        browser_res = run_sync_browser_trace(primary_url)
        terminal_url = browser_res.terminal_url or primary_url

        domain_intel = execute_domain_intel(terminal_url)

        score, verdict, iocs = scoring_engine.calculate_score(
            pdf_actions=pdf_actions,
            qr_codes=list(qr_payloads),
            domain_intel=domain_intel,
            redirect_chain=browser_res.redirect_chain,
            dom_indicators=browser_res.dom_indicators
        )

        return ScanResult(
            scan_id=scan_id,
            sha256_hash=sha256_hash,
            modality=modality,
            input_source=filename,
            verdict=verdict,
            threat_score=score,
            extracted_urls=all_candidates,
            qr_codes_detected=list(qr_payloads),
            pdf_suspicious_actions=pdf_actions,
            terminal_url=terminal_url,
            redirect_chain=browser_res.redirect_chain,
            hop_count=len(browser_res.redirect_chain),
            dom_indicators=browser_res.dom_indicators,
            domain_intel=domain_intel,
            iocs=iocs,
            screenshot_base64=browser_res.screenshot_base64,
            error_message=None
        )

    except DeepPhishException as dpe:
        logger.error("DeepPhish exception during file scan", extra={"context": {"error": dpe.message}})
        raise HTTPException(status_code=dpe.status_code, detail=dpe.message)
    except Exception as e:
        logger.error("Unhandled exception during file scan execution", extra={"context": {"error": str(e)}})
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
