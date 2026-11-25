from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class VerdictEnum(str, Enum):
    SAFE = "SAFE"
    SUSPICIOUS = "SUSPICIOUS"
    CRITICAL_PHISHING = "CRITICAL PHISHING"


class InputModality(str, Enum):
    URL = "URL"
    PDF = "PDF"
    IMAGE = "IMAGE"


class URLScanRequest(BaseModel):
    url: str = Field(
        ...,
        min_length=3,
        max_length=2048,
        description="Target raw URL string to evaluate"
    )


class IOCItem(BaseModel):
    rule: str = Field(..., description="Triggered forensic rule identifier")
    points: int = Field(..., description="Threat points contributed to total score")
    category: str = Field(..., description="Forensic category")
    details: str = Field(..., description="Itemized evidence description")


class RedirectHop(BaseModel):
    step: int = Field(..., ge=1, description="Hop sequence index")
    url: str = Field(..., description="URL at this hop")
    status_code: Optional[int] = Field(None, description="HTTP status code (301, 302, 200) or null if client JS redirect")
    domain: str = Field(..., description="Domain name for hop target")
    redirect_type: str = Field("HTTP", description="Redirect category: HTTP, JavaScript / Meta-Refresh")


class DOMIndicators(BaseModel):
    has_password_input: bool = Field(False, description="Presence of <input type='password'> field")
    has_off_domain_form: bool = Field(False, description="Presence of form action target pointing off-domain")
    off_domain_form_actions: List[str] = Field(default_factory=list, description="Target off-domain form action URLs")
    has_deceptive_title: bool = Field(False, description="Presence of brand/login keywords in title on unverified domain")
    page_title: str = Field("", description="Document title of terminal landing page")
    sensitive_inputs_found: List[str] = Field(default_factory=list, description="Sensitive input field types detected")


class DomainIntelResult(BaseModel):
    domain: str = Field(..., description="Target hostname evaluated")
    is_lookalike: bool = Field(False, description="True if domain is a typosquatted lookalike")
    target_matched: Optional[str] = Field(None, description="Matched reference brand domain")
    levenshtein_distance: Optional[int] = Field(None, description="Minimum Levenshtein edit distance to reference domain")
    is_punycode: bool = Field(False, description="True if domain utilizes Punycode IDN encoding (xn--)")
    is_homoglyph: bool = Field(False, description="True if domain uses Cyrillic/Greek homoglyph character spoofing")
    unicode_domain: str = Field("", description="Decoded Unicode string representation")
    domain_age_days: Optional[int] = Field(None, description="Age of domain in days calculated from WHOIS")
    is_new_domain: bool = Field(False, description="True if domain registration age is < 30 days")
    whois_creation_date: Optional[str] = Field(None, description="WHOIS creation date string")
    ssl_valid: bool = Field(False, description="True if SSL certificate is valid and active")
    ssl_issuer: Optional[str] = Field(None, description="SSL certificate issuing authority")
    ssl_error: Optional[str] = Field(None, description="SSL verification error message")
    is_shortener: bool = Field(False, description="True if domain is a known link shortener service")


class ScanResult(BaseModel):
    scan_id: str = Field(..., description="Unique scan execution UUID")
    sha256_hash: str = Field(..., description="SHA-256 cryptographic hash of target input/file")
    modality: InputModality = Field(..., description="Input modality: URL, PDF, IMAGE")
    input_source: str = Field(..., description="Original input source name or raw URL")
    verdict: VerdictEnum = Field(..., description="Final triage verdict")
    threat_score: int = Field(..., ge=0, le=100, description="Aggregate threat score from 0 to 100")
    
    extracted_urls: List[str] = Field(default_factory=list, description="All extracted HTTP/HTTPS URLs")
    qr_codes_detected: List[str] = Field(default_factory=list, description="Decoded QR code target URLs")
    pdf_suspicious_actions: List[str] = Field(default_factory=list, description="Suspicious PDF dictionary action objects")
    
    terminal_url: str = Field("", description="Final terminal URL reached after redirect tracing")
    redirect_chain: List[RedirectHop] = Field(default_factory=list, description="Trace of HTTP & JS redirect hops")
    hop_count: int = Field(0, description="Total redirect hop count")
    
    dom_indicators: DOMIndicators = Field(default_factory=DOMIndicators, description="DOM audit findings")
    domain_intel: Optional[DomainIntelResult] = Field(None, description="Domain intelligence analysis")
    
    iocs: List[IOCItem] = Field(default_factory=list, description="Triggered indicators of compromise")
    screenshot_base64: Optional[str] = Field(None, description="Base64-encoded PNG screenshot of terminal landing page")
    error_message: Optional[str] = Field(None, description="Error details if execution degraded")
