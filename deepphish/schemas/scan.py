"""
Pydantic Schemas for DeepPhish API and Pipeline
"""

from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, HttpUrl


class VerdictEnum(str, Enum):
    SAFE = "SAFE"
    SUSPICIOUS = "SUSPICIOUS"
    CRITICAL_PHISHING = "CRITICAL PHISHING"


class InputModality(str, Enum):
    URL = "URL"
    PDF = "PDF"
    IMAGE = "IMAGE"


class URLScanRequest(BaseModel):
    url: str = Field(..., description="Raw URL string to triage")


class IOCItem(BaseModel):
    rule: str = Field(..., description="Triggered indicator rule name")
    points: int = Field(..., description="Threat score points contributed")
    category: str = Field(..., description="Category (PDF, QR, Typosquatting, Domain, Redirect, DOM)")
    details: str = Field(..., description="Detailed explanation / evidence")


class RedirectHop(BaseModel):
    step: int = Field(..., description="Hop index starting at 1")
    url: str = Field(..., description="URL at this hop")
    status_code: Optional[int] = Field(None, description="HTTP status code (e.g. 301, 302, 200) or null if client redirect")
    domain: str = Field(..., description="Domain name for this hop")
    redirect_type: str = Field("HTTP", description="Type of redirect: HTTP, JavaScript, Meta-Refresh, or Terminal")


class DOMIndicators(BaseModel):
    has_password_input: bool = Field(False, description="Presence of <input type='password'>")
    has_off_domain_form: bool = Field(False, description="Presence of form action pointing outside terminal domain")
    off_domain_form_actions: List[str] = Field(default_factory=list, description="List of off-domain form action targets")
    has_deceptive_title: bool = Field(False, description="Title containing brand/login keywords on unverified domain")
    page_title: str = Field("", description="Terminal page document title")
    sensitive_inputs_found: List[str] = Field(default_factory=list, description="Detected input fields (password, email, ssn, card)")


class DomainIntelResult(BaseModel):
    domain: str = Field(..., description="Extracted domain name")
    is_lookalike: bool = Field(False, description="True if domain is typosquatted against reference targets")
    target_matched: Optional[str] = Field(None, description="Reference domain matched if lookalike")
    levenshtein_distance: Optional[int] = Field(None, description="Levenshtein distance to target domain")
    is_punycode: bool = Field(False, description="True if domain uses Punycode IDN (xn--)")
    unicode_domain: str = Field("", description="Decoded unicode domain representation")
    domain_age_days: Optional[int] = Field(None, description="Age of domain in days from WHOIS/RDAP")
    is_new_domain: bool = Field(False, description="True if domain is < 30 days old")
    whois_creation_date: Optional[str] = Field(None, description="WHOIS creation timestamp string")
    ssl_valid: bool = Field(False, description="True if SSL certificate is valid and active")
    ssl_issuer: Optional[str] = Field(None, description="SSL certificate issuing authority")
    ssl_error: Optional[str] = Field(None, description="SSL error message if verification failed")
    is_shortener: bool = Field(False, description="True if domain is a known link shortener")


class ScanResult(BaseModel):
    scan_id: str = Field(..., description="Unique scan execution ID")
    modality: InputModality = Field(..., description="Ingestion modality (URL, PDF, IMAGE)")
    input_source: str = Field(..., description="Original input source name or URL")
    verdict: VerdictEnum = Field(..., description="Final triage verdict: SAFE, SUSPICIOUS, CRITICAL PHISHING")
    threat_score: int = Field(..., ge=0, le=100, description="Aggregate threat score from 0 to 100")
    
    # Forensic Findings
    extracted_urls: List[str] = Field(default_factory=list, description="All URLs extracted from file or initial input")
    qr_codes_detected: List[str] = Field(default_factory=list, description="Decoded URLs from QR code payloads")
    pdf_suspicious_actions: List[str] = Field(default_factory=list, description="Suspicious PDF elements (/Launch, /JS, etc.)")
    
    # Redirect & Sandbox Trace
    terminal_url: str = Field("", description="Final terminal URL reached after tracing redirects")
    redirect_chain: List[RedirectHop] = Field(default_factory=list, description="Full trace of redirect hops")
    hop_count: int = Field(0, description="Total number of redirect hops")
    
    # Forensic Sub-Results
    dom_indicators: DOMIndicators = Field(default_factory=DOMIndicators, description="DOM analysis findings")
    domain_intel: Optional[DomainIntelResult] = Field(None, description="Domain intelligence analysis for terminal domain")
    
    # IOC Breakdown
    iocs: List[IOCItem] = Field(default_factory=list, description="List of triggered threat indicators and weights")
    
    # Evidence Media
    screenshot_base64: Optional[str] = Field(None, description="Base64-encoded PNG screenshot of terminal page")
    error_message: Optional[str] = Field(None, description="Error message if processing degraded or partially failed")
