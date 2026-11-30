from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from config.settings import settings
from core.exceptions import DeepPhishException
from api.v1.endpoints import health, scan

app = FastAPI(
    title=settings.APP_NAME,
    description="Enterprise Multi-Modal Phishing Triage Engine & URL Forensics Platform API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Secure CORS: credentials disabled when allowing all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.exception_handler(DeepPhishException)
async def deepphish_exception_handler(request: Request, exc: DeepPhishException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message, "error_code": exc.error_code}
    )


app.include_router(health.router, prefix=settings.API_V1_STR)
app.include_router(scan.router, prefix=settings.API_V1_STR)
