import base64
import json
import io
from datetime import datetime, timezone
import streamlit as st
from PIL import Image

from api.v1.endpoints.scan import scan_url, scan_file, execute_domain_intel
from api.v1.schemas import URLScanRequest, ScanResult, VerdictEnum
from services.extractors.pdf_scanner import PDFScanner
from services.extractors.qr_decoder import QRDecoder
from services.sandbox.browser_tracer import run_sync_browser_trace
from services.heuristics.scoring_engine import DeterministicScoringEngine
from core.security import compute_sha256, sanitize_url

# Page Configuration - High-Density Enterprise SOC Layout
st.set_page_config(
    page_title="DeepPhish SOC Forensics Console",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom High-Density Slate/Zinc SOC Styling
st.markdown("""
<style>
    /* Dark Slate & Zinc Enterprise Base Palette */
    .stApp {
        background-color: #0F172A;
        color: #F1F5F9;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }
    
    /* Monospace Utility Overrides for IOCs, Hashes & Hostnames */
    .mono-code {
        font-family: "JetBrains Mono", "Fira Code", "Consolas", monospace !important;
        font-size: 0.85rem !important;
        color: #38BDF8 !important;
        background-color: #1E293B;
        padding: 2px 6px;
        border-radius: 4px;
        border: 1px solid #334155;
    }
    
    /* SOC Header Bar */
    .soc-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.8rem 1.2rem;
        background-color: #1E293B;
        border-bottom: 1px solid #334155;
        margin-bottom: 1rem;
        border-radius: 4px;
    }
    .soc-title {
        font-size: 1.25rem;
        font-weight: 700;
        letter-spacing: 0.5px;
        color: #F8FAFC;
    }
    .soc-badge {
        font-size: 0.75rem;
        font-family: monospace;
        background-color: #334155;
        color: #94A3B8;
        padding: 4px 8px;
        border-radius: 3px;
        border: 1px solid #475569;
    }

    /* Subdued Functional Verdict Badges */
    .badge-verdict {
        padding: 6px 14px;
        border-radius: 4px;
        font-weight: 700;
        font-size: 0.9rem;
        letter-spacing: 0.5px;
        display: inline-block;
    }
    .badge-safe {
        background-color: #064E3B;
        color: #34D399;
        border: 1px solid #059669;
    }
    .badge-suspicious {
        background-color: #78350F;
        color: #FBBF24;
        border: 1px solid #D97706;
    }
    .badge-critical {
        background-color: #7F1D1D;
        color: #FCA5A5;
        border: 1px solid #DC2626;
    }

    /* High Density Metric Cards */
    .metric-box {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 4px;
        padding: 0.75rem;
        text-align: center;
    }
    .metric-label {
        font-size: 0.75rem;
        text-transform: uppercase;
        color: #94A3B8;
        letter-spacing: 0.5px;
        margin-bottom: 0.25rem;
    }
    .metric-value {
        font-size: 1.1rem;
        font-weight: 600;
        color: #F8FAFC;
    }
</style>
""", unsafe_allow_html=True)

# SOC Top Header Bar
st.markdown("""
<div class="soc-header">
    <div class="soc-title">DEEPPHISH // SOC FORENSICS CONSOLE</div>
    <div class="soc-badge">SYSTEM STATUS: OPERATIONAL | VER: 1.0.0-PROD</div>
</div>
""", unsafe_allow_html=True)

# Sidebar System Telemetry
with st.sidebar:
    st.markdown("### **SOC Telemetry & Rules**")
    st.markdown("""
    - **Engine Mode**: Production Triage
    - **Sandbox Timeout**: 10.0s Hard Limit
    - **Homoglyph Engine**: Cyrillic / Greek Mapping
    - **Mime Intercept**: `.exe`, `.iso`, `.bat`, `.msi`
    - **Cert Audit**: X.509 Standard Socket Inspector
    """)
    st.divider()
    st.markdown("### **Threat Score Schema**")
    st.markdown("""
    - `0 - 29`: **SAFE** (Low Risk)
    - `30 - 69`: **SUSPICIOUS** (Medium Risk)
    - `70 - 100`: **CRITICAL PHISHING** (High Risk)
    """)

# Ingestion Modality Panel
st.markdown("##### 📥 INGESTION MODALITY")
modality_selection = st.radio(
    "Target Ingestion Channel",
    ["Raw Target URL", "PDF Document Payload (.pdf)", "Quishing Image Artifact (.png, .jpg)"],
    horizontal=True,
    label_visibility="collapsed"
)

url_input = ""
uploaded_file = None

if modality_selection == "Raw Target URL":
    url_input = st.text_input(
        "Target URL Input",
        placeholder="https://login.microsoftonline.com.suspicious-domain.com/verify",
        label_visibility="collapsed"
    )
elif modality_selection == "PDF Document Payload (.pdf)":
    uploaded_file = st.file_uploader(
        "Upload PDF Artifact",
        type=["pdf"],
        label_visibility="collapsed"
    )
else:
    uploaded_file = st.file_uploader(
        "Upload Quishing Image Artifact",
        type=["png", "jpg", "jpeg", "webp", "bmp"],
        label_visibility="collapsed"
    )

col_btn, _ = st.columns([1, 4])
with col_btn:
    trigger_scan = st.button("⚡ EXECUTE FORENSIC TRIAGE", use_container_width=True, type="primary")

if trigger_scan:
    scan_result: ScanResult = None
    timestamp_now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    with st.spinner("Running Playwright Sandbox, WHOIS/SSL Socket Inspector, and Risk Engine..."):
        try:
            if modality_selection == "Raw Target URL":
                if not url_input.strip():
                    st.error("Target URL string parameter is required.")
                    st.stop()
                req = URLScanRequest(url=url_input)
                scan_result = scan_url(req)

            elif modality_selection == "PDF Document Payload (.pdf)":
                if not uploaded_file:
                    st.error("PDF artifact binary is required.")
                    st.stop()
                file_bytes = uploaded_file.read()
                # Run sync scan logic directly for Streamlit session
                pdf_scanner = PDFScanner()
                qr_decoder = QRDecoder()
                scoring_engine = DeterministicScoringEngine()
                
                pdf_res = pdf_scanner.scan_pdf(file_bytes)
                all_urls = list(pdf_res.urls.union(pdf_res.qr_payloads))
                primary_url = all_urls[0] if all_urls else "https://unknown-target.local"
                
                browser_res = run_sync_browser_trace(primary_url)
                terminal_url = browser_res.terminal_url or primary_url
                domain_intel = execute_domain_intel(terminal_url)
                
                score, verdict, iocs = scoring_engine.calculate_score(
                    pdf_actions=pdf_res.suspicious_actions,
                    qr_codes=list(pdf_res.qr_payloads),
                    domain_intel=domain_intel,
                    redirect_chain=browser_res.redirect_chain,
                    dom_indicators=browser_res.dom_indicators
                )
                
                scan_result = ScanResult(
                    scan_id=f"scan-{datetime.now().microsecond}",
                    sha256_hash=compute_sha256(file_bytes),
                    modality="PDF",
                    input_source=uploaded_file.name,
                    verdict=verdict,
                    threat_score=score,
                    extracted_urls=all_urls,
                    qr_codes_detected=list(pdf_res.qr_payloads),
                    pdf_suspicious_actions=pdf_res.suspicious_actions,
                    terminal_url=terminal_url,
                    redirect_chain=browser_res.redirect_chain,
                    hop_count=len(browser_res.redirect_chain),
                    dom_indicators=browser_res.dom_indicators,
                    domain_intel=domain_intel,
                    iocs=iocs,
                    screenshot_base64=browser_res.screenshot_base64,
                    error_message=None
                )

            else:
                if not uploaded_file:
                    st.error("Image artifact binary is required.")
                    st.stop()
                file_bytes = uploaded_file.read()
                qr_decoder = QRDecoder()
                scoring_engine = DeterministicScoringEngine()
                
                qr_found = qr_decoder.decode_bytes(file_bytes)
                primary_url = list(qr_found)[0] if qr_found else "https://unknown-target.local"
                
                browser_res = run_sync_browser_trace(primary_url)
                terminal_url = browser_res.terminal_url or primary_url
                domain_intel = execute_domain_intel(terminal_url)
                
                score, verdict, iocs = scoring_engine.calculate_score(
                    pdf_actions=[],
                    qr_codes=list(qr_found),
                    domain_intel=domain_intel,
                    redirect_chain=browser_res.redirect_chain,
                    dom_indicators=browser_res.dom_indicators
                )
                
                scan_result = ScanResult(
                    scan_id=f"scan-{datetime.now().microsecond}",
                    sha256_hash=compute_sha256(file_bytes),
                    modality="IMAGE",
                    input_source=uploaded_file.name,
                    verdict=verdict,
                    threat_score=score,
                    extracted_urls=list(qr_found),
                    qr_codes_detected=list(qr_found),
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

        except Exception as ex:
            st.error(f"Execution Error: {str(ex)}")
            st.stop()

    if scan_result:
        st.divider()

        # Verdict Header Strip
        v = scan_result.verdict
        if v == VerdictEnum.SAFE:
            badge_html = '<span class="badge-verdict badge-safe">VERDICT: SAFE (LOW RISK)</span>'
        elif v == VerdictEnum.SUSPICIOUS:
            badge_html = '<span class="badge-verdict badge-suspicious">VERDICT: SUSPICIOUS (MEDIUM RISK)</span>'
        else:
            badge_html = '<span class="badge-verdict badge-critical">VERDICT: CRITICAL PHISHING (HIGH RISK)</span>'

        v_col1, v_col2 = st.columns([3, 1])
        with v_col1:
            st.markdown(f"#### {badge_html} &nbsp; Threat Score: **{scan_result.threat_score} / 100**", unsafe_allow_html=True)
            st.markdown(f"**SHA-256:** <span class='mono-code'>{scan_result.sha256_hash}</span>", unsafe_allow_html=True)
        with v_col2:
            st.markdown(f"**Scan Timestamp:** `{timestamp_now}`")
            st.markdown(f"**Scan UUID:** `{scan_result.scan_id[:18]}...`")

        st.markdown("&nbsp;")

        # High-Density Metric Grid
        m1, m2, m3, m4, m5, m6 = st.columns(6)
        with m1:
            st.markdown('<div class="metric-box"><div class="metric-label">Modality</div><div class="metric-value">' + scan_result.modality + '</div></div>', unsafe_allow_html=True)
        with m2:
            st.markdown('<div class="metric-box"><div class="metric-label">Hops</div><div class="metric-value">' + str(scan_result.hop_count) + '</div></div>', unsafe_allow_html=True)
        with m3:
            age_d = scan_result.domain_intel.domain_age_days if scan_result.domain_intel else "N/A"
            st.markdown('<div class="metric-box"><div class="metric-label">Domain Age</div><div class="metric-value">' + (f"{age_d}d" if isinstance(age_d, int) else "N/A") + '</div></div>', unsafe_allow_html=True)
        with m4:
            ssl_txt = "VALID" if (scan_result.domain_intel and scan_result.domain_intel.ssl_valid) else "INVALID"
            st.markdown('<div class="metric-box"><div class="metric-label">SSL Cert</div><div class="metric-value">' + ssl_txt + '</div></div>', unsafe_allow_html=True)
        with m5:
            pass_txt = "DETECTED" if scan_result.dom_indicators.has_password_input else "NONE"
            st.markdown('<div class="metric-box"><div class="metric-label">Password Input</div><div class="metric-value">' + pass_txt + '</div></div>', unsafe_allow_html=True)
        with m6:
            homo_txt = "DETECTED" if (scan_result.domain_intel and (scan_result.domain_intel.is_homoglyph or scan_result.domain_intel.is_punycode)) else "NONE"
            st.markdown('<div class="metric-box"><div class="metric-label">Homoglyph</div><div class="metric-value">' + homo_txt + '</div></div>', unsafe_allow_html=True)

        st.markdown("&nbsp;")

        # SOC Inspector Tabs
        t_iocs, t_waterfall, t_intel, t_dom, t_json = st.tabs([
            "⚠️ IOC Breakdown",
            "🔀 Redirect Chain Waterfall",
            "🌐 Domain Infrastructure",
            "🖼️ Quarantined Viewport & DOM",
            "📄 Raw JSON Inspection"
        ])

        with t_iocs:
            st.markdown("##### TRIGGERED INDICATORS OF COMPROMISE (IOCS)")
            if scan_result.iocs:
                ioc_rows = []
                for ioc in scan_result.iocs:
                    ioc_rows.append({
                        "Rule ID": ioc.rule,
                        "Category": ioc.category,
                        "Weight": f"+{ioc.points}",
                        "Evidence Details": ioc.details
                    })
                st.dataframe(ioc_rows, use_container_width=True)
            else:
                st.info("No malicious IOC rules triggered.")

        with t_waterfall:
            st.markdown("##### HTTP & CLIENT-SIDE REDIRECT CHAIN WATERFALL")
            st.markdown(f"**Terminal Landing URL:** <span class='mono-code'>{scan_result.terminal_url}</span>", unsafe_allow_html=True)
            if scan_result.redirect_chain:
                chain_rows = []
                for hop in scan_result.redirect_chain:
                    chain_rows.append({
                        "Step": f"#{hop.step}",
                        "Type": hop.redirect_type,
                        "Status": hop.status_code if hop.status_code else "Client JS",
                        "Target Host": hop.domain,
                        "Target URL": hop.url
                    })
                st.dataframe(chain_rows, use_container_width=True)
            else:
                st.info("No redirect hops recorded.")

        with t_intel:
            st.markdown("##### DOMAIN HEURISTICS & INFRASTRUCTURE")
            d = scan_result.domain_intel
            if d:
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown(f"**Target Hostname:** <span class='mono-code'>{d.domain}</span>", unsafe_allow_html=True)
                    st.markdown(f"**Typosquatting Lookalike:** `{d.is_lookalike}`")
                    if d.is_lookalike and d.target_matched:
                        st.markdown(f"↳ *Matched Brand Target:* `{d.target_matched}` (Levenshtein Dist={d.levenshtein_distance})")
                    st.markdown(f"**Punycode IDN:** `{d.is_punycode}` (Unicode: `{d.unicode_domain}`)")
                    st.markdown(f"**Cyrillic/Greek Homoglyph:** `{d.is_homoglyph}`")
                with c2:
                    st.markdown(f"**WHOIS Creation Date:** `{d.whois_creation_date or 'N/A'}`")
                    st.markdown(f"**Newly Registered (< 30 days):** `{d.is_new_domain}`")
                    st.markdown(f"**SSL Certificate Issuer:** `{d.ssl_issuer or 'N/A'}`")
                    st.markdown(f"**Link Shortener Domain:** `{d.is_shortener}`")

        with t_dom:
            st.markdown("##### QUARANTINED LANDING PAGE VIEWPORT & DOM AUDIT")
            d_ind = scan_result.dom_indicators
            st.markdown(f"**Page Title:** `{d_ind.page_title or 'N/A'}`")
            st.markdown(f"**Sensitive Inputs Detected:** `{', '.join(d_ind.sensitive_inputs_found) if d_ind.sensitive_inputs_found else 'None'}`")
            if d_ind.off_domain_form_actions:
                st.markdown("**Off-Domain Form Action Targets:**")
                for act in d_ind.off_domain_form_actions:
                    st.code(act, language="html")

            st.divider()
            if scan_result.screenshot_base64:
                try:
                    img_b = base64.b64decode(scan_result.screenshot_base64)
                    img_obj = Image.open(io.BytesIO(img_b))
                    st.image(img_obj, caption=f"Quarantined Viewport Screenshot - {scan_result.terminal_url}", use_container_width=True)
                except Exception as ex_img:
                    st.error(f"Failed to decode base64 viewport image: {str(ex_img)}")
            else:
                st.info("No viewport screenshot captured.")

        with t_json:
            st.markdown("##### RAW JSON INSPECTION TREE")
            res_dict = scan_result.dict()
            st.json(res_dict)
            st.download_button(
                label="📥 Export JSON Scan Report",
                data=json.dumps(res_dict, indent=2),
                file_name=f"deepphish_scan_{scan_result.scan_id}.json",
                mime="application/json"
            )
