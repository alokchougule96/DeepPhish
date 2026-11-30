from typing import Any, Dict, Optional
from fastapi import status


class DeepPhishException(Exception):
    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "INTERNAL_SERVER_ERROR"

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class InvalidInputFormatError(DeepPhishException):
    status_code = status.HTTP_400_BAD_REQUEST
    error_code = "INVALID_INPUT_FORMAT"


class SSRFSecurityError(DeepPhishException):
    status_code = status.HTTP_400_BAD_REQUEST
    error_code = "SSRF_SECURITY_VIOLATION"


# Use HTTP_422_UNPROCESSABLE_CONTENT to fix StarletteDeprecationWarning
_HTTP_422 = getattr(status, "HTTP_422_UNPROCESSABLE_CONTENT", 422)


class PDFStreamParsingError(DeepPhishException):
    status_code = _HTTP_422
    error_code = "PDF_STREAM_PARSING_FAILED"


class QRDecodingError(DeepPhishException):
    status_code = _HTTP_422
    error_code = "QR_DECODING_FAILED"


class SandboxTimeoutException(DeepPhishException):
    status_code = status.HTTP_504_GATEWAY_TIMEOUT
    error_code = "SANDBOX_NAVIGATION_TIMEOUT"


class SandboxExecutionError(DeepPhishException):
    status_code = status.HTTP_502_BAD_GATEWAY
    error_code = "SANDBOX_EXECUTION_FAILED"


class UnresolvableDomainError(DeepPhishException):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "DOMAIN_RESOLUTION_FAILED"


class TyposquatAnalysisError(DeepPhishException):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code = "TYPOSQUAT_ANALYSIS_FAILED"
