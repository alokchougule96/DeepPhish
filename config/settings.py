from typing import Set, List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="DEEPPHISH_", case_sensitive=False)

    APP_NAME: str = "DeepPhish Forensic Engine"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = False

    # Security & Protection Settings
    ENABLE_SSRF_PROTECTION: bool = Field(default=True)
    MAX_UPLOAD_SIZE_BYTES: int = Field(default=25 * 1024 * 1024)  # 25 MB max upload
    MAX_PDF_PAGES: int = Field(default=100)  # PDF decompression bomb protection

    # Weighted Threat Scoring Parameters (Cap: 100)
    WEIGHT_PDF_SUSPICIOUS_ACTION: int = Field(default=30)
    WEIGHT_QR_PAYLOAD: int = Field(default=20)
    WEIGHT_TYPOSQUATTING_HOMOGLYPH: int = Field(default=35)
    WEIGHT_NEW_DOMAIN: int = Field(default=25)
    WEIGHT_MULTI_HOP_SHORTENER: int = Field(default=15)
    WEIGHT_CREDENTIAL_HARVESTING: int = Field(default=30)

    # Threshold Boundaries
    THRESHOLD_SAFE_MAX: int = Field(default=29)
    THRESHOLD_SUSPICIOUS_MAX: int = Field(default=69)

    # Sandbox Crawler Limits
    PLAYWRIGHT_TIMEOUT_MS: int = Field(default=10000)
    PLAYWRIGHT_VIEWPORT_WIDTH: int = Field(default=1280)
    PLAYWRIGHT_VIEWPORT_HEIGHT: int = Field(default=800)
    BLOCKED_EXTENSIONS: Set[str] = Field(
        default={".exe", ".iso", ".zip", ".tar", ".gz", ".bat", ".cmd", ".msi", ".scr", ".vbs", ".dll", ".ps1"}
    )

    # Domain Evaluation Constants
    DOMAIN_AGE_THRESHOLD_DAYS: int = Field(default=30)
    LEVENSHTEIN_MAX_DISTANCE: int = Field(default=2)

    # Reference Target Domains for Brand Spoofing Inspection
    TARGET_DOMAINS: Set[str] = Field(
        default={
            "microsoft.com", "office.com", "office365.com", "login.microsoftonline.com",
            "google.com", "accounts.google.com", "gmail.com", "drive.google.com",
            "apple.com", "icloud.com", "amazon.com", "aws.amazon.com",
            "meta.com", "facebook.com", "instagram.com", "whatsapp.com",
            "linkedin.com", "twitter.com", "x.com", "github.com", "gitlab.com",
            "dropbox.com", "adobe.com", "docusign.com", "docusign.net",
            "salesforce.com", "zoom.us", "slack.com", "atlassian.com", "trello.com",
            "paypal.com", "stripe.com", "square.com", "venmo.com", "zellepay.com",
            "chase.com", "bankofamerica.com", "wellsfargo.com", "citi.com",
            "capitalone.com", "usbank.com", "coinbase.com", "binance.com",
            "kraken.com", "blockchain.com", "metamask.io", "trustwallet.com",
            "ebay.com", "walmart.com", "usps.com", "ups.com", "fedex.com", "dhl.com",
            "netflix.com", "spotify.com", "okta.com", "auth0.com", "duo.com"
        }
    )

    # Known Link Shorteners
    LINK_SHORTENERS: Set[str] = Field(
        default={
            "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd",
            "buff.ly", "adf.ly", "bit.do", "cutt.ly", "rb.gy", "rebrand.ly",
            "shorturl.at", "tiny.cc", "t2m.io", "v.gd", "qr.ae", "tr.ee"
        }
    )

    # Deceptive Brand Keywords in Login Headers
    DECEPTIVE_KEYWORDS: List[str] = Field(
        default=[
            "sign in", "login", "log in", "logon", "authenticate",
            "verify account", "account suspended", "security check",
            "update billing", "password reset", "microsoft online",
            "office 365", "paypal verify", "apple id"
        ]
    )


settings = Settings()
