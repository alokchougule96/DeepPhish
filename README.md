# 🛡️ DeepPhish: Automated Multi-Modal Phishing Triage Engine

**DeepPhish** is an enterprise cybersecurity triage platform that inspects raw URLs, suspicious PDF documents, and QR code images ("quishing") to detect evasion tactics, typosquatting, multi-hop redirect chains, and credential harvesting landing pages.

---

## 🌟 Key Features

1. **Multi-Modal Ingestion & Parsing Pipeline**:
   - **PDF Parser**: Uses `PyMuPDF` (`fitz`) and `pdfminer.six` to extract embedded clickable links, raw text URLs, stream links, dictionary action objects (`/URI`, `/Launch`, `/Action`, `/JS`, `/JavaScript`), and embedded images.
   - **Quishing / QR Parser**: Uses `OpenCV` and `pyzbar` (with fallback to `cv2.QRCodeDetector`) with image de-skewing, grayscale thresholding, and contrast enhancement to decode QR codes.

2. **Playwright Dynamic Sandbox & Redirect Tracer**:
   - Executes target URLs inside a strict headless Chromium sandbox.
   - Traces multi-hop HTTP 301/302/307/308 redirects and client-side JavaScript / Meta-refresh redirects until terminal landing page is reached.
   - Scans DOM for credential harvesting indicators: `<input type="password">`, off-domain `<form action="...">`, deceptive brand titles, sensitive inputs (SSN, credit card, email).
   - Captures full-page viewport screenshots.

3. **Domain Intelligence & Threat Heuristics**:
   - **Typosquatting & IDN Homoglyphs**: Computes Levenshtein distance against a reference list of top 1,000 targeted brand domains. Detects Punycode (`xn--`) and unicode homoglyphs.
   - **WHOIS Infrastructure & SSL**: Queries WHOIS/RDAP to flag domains registered < 30 days ago. Verifies SSL certificate validity and issuer using standard `ssl` and `socket`.
   - **Link Shorteners**: Identifies known link shortener domains (bit.ly, tinyurl, t.co, etc.).

4. **Weighted Risk Scoring Engine (0 – 100)**:
   - Suspicious PDF actions (`/Launch`, embedded `/JS`): **+30**
   - Payload concealed inside QR code: **+20**
   - Lookalike / Punycode domain (Levenshtein $\le 2$ or homoglyph): **+35**
   - Newly registered domain (< 30 days): **+25**
   - Multi-hop redirect ($\ge 3$ hops) or link shortener: **+15**
   - Password / Credential form on unverified domain: **+30**
   - **Triage Verdicts**:
     - 🟢 **SAFE**: 0 – 29
     - 🟠 **SUSPICIOUS**: 30 – 69
     - 🔴 **CRITICAL PHISHING**: 70 – 100

5. **Interfaces & Deliverables**:
   - **FastAPI REST API**: Endpoints `/scan/url` and `/scan/file` returning structured JSON scan reports with base64 screenshots and IOC breakdowns.
   - **Streamlit Analyst Dashboard**: Interactive web UI with risk gauges, metric cards, redirect timelines, screenshot previews, and JSON export.

---

## 🛠️ Project Structure

```
d:/mindcraft hackethon/
├── deepphish/
│   ├── __init__.py
│   ├── config.py             # Threat weights, domain lists, constants
│   ├── pipeline.py           # Master TriageEngine orchestrator
│   ├── schemas/              # Pydantic data schemas
│   │   ├── __init__.py
│   │   └── scan.py
│   ├── parsers/              # Modality ingestion & parsing
│   │   ├── __init__.py
│   │   ├── pdf_parser.py
│   │   └── qr_parser.py
│   ├── sandbox/              # Playwright dynamic execution & DOM analysis
│   │   ├── __init__.py
│   │   └── redirect_tracer.py
│   ├── intel/                # Domain age, WHOIS, SSL, Typosquatting/Punycode
│   │   ├── __init__.py
│   │   ├── typosquatting.py
│   │   └── domain_info.py
│   ├── engine/               # Risk scoring engine & verdict aggregator
│   │   ├── __init__.py
│   │   └── scoring.py
│   └── api/                  # FastAPI app & endpoints
│       ├── __init__.py
│       └── main.py
├── tests/                    # Comprehensive pytest test suite
│   ├── __init__.py
│   ├── test_parsers.py
│   ├── test_intel.py
│   ├── test_scoring.py
│   └── test_api.py
├── app.py                    # Streamlit Analyst Dashboard
├── requirements.txt          # Python dependencies
└── README.md                 # System documentation
```

---

## 🚀 Running DeepPhish

### 1. Run Automated Test Suite
```bash
python -m pytest tests/ -v
```

### 2. Launch FastAPI REST Service
```bash
uvicorn deepphish.api.main:app --host 0.0.0.0 --port 8000 --reload
```
Interactive Swagger docs available at: `http://localhost:8000/docs`

### 3. Launch Streamlit Analyst Dashboard
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 📡 API Usage Examples

### Scan a Raw URL
```bash
curl -X POST "http://localhost:8000/scan/url" \
     -H "Content-Type: application/json" \
     -d '{"url": "http://paypa1-security.com/login"}'
```

### Scan an Uploaded PDF Document or QR Image
```bash
curl -X POST "http://localhost:8000/scan/file" \
     -F "file=@suspicious_invoice.pdf"
```
