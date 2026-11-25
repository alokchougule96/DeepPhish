from fastapi import APIRouter
from config.settings import settings

router = APIRouter()


@router.get("/health", tags=["Health Probes"])
@router.get("/health/liveness", tags=["Health Probes"])
def liveness_probe():
    return {
        "status": "UP",
        "app_name": settings.APP_NAME,
        "version": "1.0.0"
    }


@router.get("/health/readiness", tags=["Health Probes"])
def readiness_probe():
    return {
        "status": "READY",
        "app_name": settings.APP_NAME,
        "services": {
            "pdf_scanner": "READY",
            "qr_decoder": "READY",
            "browser_sandbox": "READY",
            "heuristics_engine": "READY"
        }
    }
