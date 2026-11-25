"""
DeepPhish FastAPI Application
Provides RESTful API endpoints for URL and document/image file phishing triage.
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from deepphish.schemas.scan import URLScanRequest, ScanResult
from deepphish.pipeline import TriageEngine

app = FastAPI(
    title="DeepPhish Automated Triage Engine API",
    description="Automated multi-modal triage engine inspecting suspicious PDFs, QR codes, and raw URLs to detect evasion tactics, typosquatting, and malicious landing pages.",
    version="1.0.0"
)

# Enable CORS for external dashboard & frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instantiate singleton TriageEngine
engine = TriageEngine()


@app.get("/", tags=["Health Check"])
@app.get("/health", tags=["Health Check"])
def health_check():
    """
    Service health check endpoint.
    """
    return {
        "status": "online",
        "service": "DeepPhish Triage Engine",
        "version": "1.0.0"
    }


@app.post("/scan/url", response_model=ScanResult, tags=["Scanning"])
def scan_url(payload: URLScanRequest):
    """
    Scans a raw URL for typosquatting, multi-hop redirects, credential harvesting DOM indicators,
    WHOIS age, SSL validity, and generates a weighted threat score and verdict.
    """
    if not payload.url or not payload.url.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="URL parameter must be a non-empty string."
        )

    try:
        result = engine.triage_url(payload.url)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred during URL triage: {str(e)}"
        )


@app.post("/scan/file", response_model=ScanResult, tags=["Scanning"])
async def scan_file(file: UploadFile = File(...)):
    """
    Scans an uploaded PDF document (.pdf) or image file (.png, .jpg, .jpeg) for embedded links,
    suspicious PDF actions (/Launch, /JS), and QR code payloads ("quishing").
    """
    if not file or not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No file uploaded or filename is missing."
        )

    filename = file.filename
    try:
        contents = await file.read()
        if not contents:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file is empty (0 bytes)."
            )

        result = engine.triage_file(file_bytes=contents, filename=filename)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred during file triage: {str(e)}"
        )
