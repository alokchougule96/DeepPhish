"""
DeepPhish Configuration Module
Contains threat scoring weights, verdict thresholds, reference domains for typosquatting detection,
and operational constants.
"""

from typing import Set, List

# Risk Scoring Weights (Schema max cap: 100)
WEIGHT_SUSPICIOUS_PDF_ACTION: int = 30    # /Launch, /JS, /JavaScript, /Action
WEIGHT_QR_PAYLOAD: int = 20               # Payload concealed in QR code ("quishing")
WEIGHT_TYPOSQUATTING_PUNYCODE: int = 35    # Levenshtein distance <= 2 or Punycode IDN homoglyph
WEIGHT_NEW_DOMAIN: int = 25               # Domain registered < 30 days ago
WEIGHT_MULTI_HOP_SHORTENER: int = 15       # Redirect chain >= 3 hops or link shortener
WEIGHT_CREDENTIAL_HARVESTING: int = 30    # Password field or off-domain form on unverified domain

# Verdict Thresholds
THRESHOLD_SAFE_MAX: int = 29
THRESHOLD_SUSPICIOUS_MAX: int = 69
# 70+ is CRITICAL PHISHING

# Target Domain Sensitivity
MAX_LEVENSHTEIN_DISTANCE: int = 2
DOMAIN_AGE_SUSPICIOUS_DAYS: int = 30
MULTI_HOP_THRESHOLD: int = 3

# Top Frequently Targeted Domains for Typosquatting / Homoglyph Detection
TOP_TARGET_DOMAINS: Set[str] = {
    # Tech & Cloud Giants
    "microsoft.com", "office.com", "office365.com", "login.microsoftonline.com",
    "google.com", "accounts.google.com", "gmail.com", "drive.google.com",
    "apple.com", "icloud.com", "amazon.com", "aws.amazon.com",
    "meta.com", "facebook.com", "instagram.com", "whatsapp.com",
    "linkedin.com", "twitter.com", "x.com", "github.com", "gitlab.com",
    "dropbox.com", "adobe.com", "docusign.com", "docusign.net",
    "salesforce.com", "zoom.us", "slack.com", "atlassian.com", "trello.com",
    "box.com", "canva.com", "notion.so", "figma.com",
    
    # Financial & Payment Platforms
    "paypal.com", "stripe.com", "square.com", "venmo.com", "zellepay.com",
    "chase.com", "bankofamerica.com", "wellsfargo.com", "citi.com",
    "capitalone.com", "usbank.com", "pnc.com", "truist.com", "hsbc.com",
    "barclays.co.uk", "revolut.com", "wise.com", "coinbase.com", "binance.com",
    "kraken.com", "blockchain.com", "metamask.io", "trustwallet.com",
    "americanexpress.com", "discover.com", "fidelity.com", "schwab.com",
    "vanguard.com", "robinhood.com", "etrade.com",

    # E-Commerce & Shipping Services
    "ebay.com", "walmart.com", "target.com", "bestbuy.com", "aliexpress.com",
    "usps.com", "ups.com", "fedex.com", "dhl.com", "royalmail.com",

    # Streaming & Telecommunications
    "netflix.com", "spotify.com", "hulu.com", "disneyplus.com", "hbo.com",
    "att.com", "verizon.com", "t-mobile.com", "vodafone.com",

    # Common Auth & Security Providers
    "okta.com", "auth0.com", "pingidentity.com", "duo.com", "onelogin.com",
    "lastpass.com", "1password.com", "bitwarden.com"
}

# Known Link Shortener Domains
LINK_SHORTENERS: Set[str] = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd",
    "buff.ly", "adf.ly", "bit.do", "cutt.ly", "rb.gy", "rebrand.ly",
    "shorturl.at", "tiny.cc", "t2m.io", "v.gd", "qr.ae", "tr.ee"
}

# Sensitive Keyword Phrases in Page Titles / Forms for Deceptive Login Detection
DECEPTIVE_TITLE_KEYWORDS: List[str] = [
    "sign in", "login", "log in", "logon", "log on", "authenticate",
    "verify your account", "account suspended", "security check",
    "update billing", "password reset", "confirm password",
    "microsoft online", "office 365 login", "paypal verify", "apple id"
]
