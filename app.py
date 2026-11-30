"""
DeepPhish Analyst Dashboard
Streamlit interactive UI displaying risk gauges, forensic breakdown tables, multi-hop redirect timelines,
and terminal page viewport screenshot previews.
"""

import base64
import html
import json
import streamlit as st
from PIL import Image
import io

from deepphish.pipeline import TriageEngine
from deepphish.schemas.scan import ScanResult, VerdictEnum

# Page Configuration
st.set_page_config(
    page_title="DeepPhish | Automated Phishing Triage Engine",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Cyber Threat Dashboard Theme
st.markdown("""
<style>
    .main-title {
        font-size: 2.5rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
        background: linear-gradient(90deg, #3B82F6 0%, #1D4ED8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sub-title {
        font-size: 1.1rem;
        color: #64748B;
        margin-bottom: 1.5rem;
    }
    .verdict-card {
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 1.5rem;
        color: white;
    }
    .verdict-safe {
        background-color: #10B981;
    }
    .verdict-suspicious {
        background-color: #F59E0B;
    }
    .verdict-critical {
        background-color: #EF4444;
    }
    .verdict-text {
        font-size: 2.2rem;
        font-weight: 900;
        letter-spacing: 1px;
    }
    .score-text {
        font-size: 1.4rem;
        font-weight: 600;
    }
    .metric-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Header Banner
st.title("🛡️ DeepPhish Triage Engine")
st.caption("Automated Multi-Modal Phishing, Quishing & URL Evasion Analysis Platform")
st.divider()

# Initialize Triage Engine in Session State (Cached)
@st.cache_resource
def get_triage_engine():
    return TriageEngine()

engine = get_triage_engine()

# Sidebar Information
with st.sidebar:
    st.image("https://img.icons8.com/color/96/shield.png", width=70)
    st.markdown("### **DeepPhish Capabilities**")
    st.markdown("""
    - **PDF Action Parser**: Detects `/Launch`, embedded `/JS`, `/JavaScript`.
    - **Quishing Decoder**: De-skews & extracts QR code URL payloads.
    - **Playwright Sandbox**: Multi-hop 301/302 & client JS redirect tracing.
    - **DOM Inspector**: Password inputs, off-domain forms, deceptive titles.
    - **Domain Intel**: Levenshtein typosquatting, Punycode, WHOIS age, SSL validity.
    """)
    st.divider()
    st.markdown("### **Threat Verdict Schema**")
    st.markdown("- 🟢 **SAFE**: 0 - 29\n- 🟠 **SUSPICIOUS**: 30 - 69\n- 🔴 **CRITICAL PHISHING**: 70 - 100")

# Ingestion Modality Input Selector
st.markdown("### 📥 Select Input Modality")
modality_tab = st.radio(
    "Choose input modality to analyze:",
    ["🌐 Raw URL String", "📄 PDF Document (.pdf)", "🖼️ Image File (.png, .jpg, .jpeg)"],
    horizontal=True
)

url_input = ""
uploaded_file = None

if modality_tab == "🌐 Raw URL String":
    url_input = st.text_input(
        "Enter suspicious target URL:",
        placeholder="https://login.microsoftonline.com.suspicious-domain.com/login",
        help="Paste a raw URL string to trace redirects and analyze page indicators."
    )
elif modality_tab == "📄 PDF Document (.pdf)":
    uploaded_file = st.file_uploader(
        "Upload PDF document for analysis:",
        type=["pdf"],
        help="Analyzes dictionary action objects, embedded links, stream text, and embedded QR images."
    )
else:
    uploaded_file = st.file_uploader(
        "Upload image file containing QR code (Quishing):",
        type=["png", "jpg", "jpeg", "webp", "bmp"],
        help="De-skews, contrast-enhances, and decodes QR codes inside images."
    )

analyze_button = st.button("🚀 Run Forensic Triage", type="primary", use_container_width=True)

if analyze_button:
    scan_result: ScanResult = None

    with st.spinner("Executing Playwright Sandbox, Domain WHOIS/SSL, and Risk Engine..."):
        try:
            if modality_tab == "🌐 Raw URL String":
                if not url_input.strip():
                    st.error("Please enter a valid URL string.")
                    st.stop()
                scan_result = engine.triage_url(url_input)

            elif modality_tab == "📄 PDF Document (.pdf)":
                if not uploaded_file:
                    st.error("Please upload a PDF document file.")
                    st.stop()
                # 25 MB max limit
                if uploaded_file.size > 25 * 1024 * 1024:
                    st.error("Uploaded file exceeds 25 MB maximum size limit.")
                    st.stop()
                file_bytes = uploaded_file.read()
                scan_result = engine.triage_file(file_bytes, uploaded_file.name)

            else:  # Image File
                if not uploaded_file:
                    st.error("Please upload an image file.")
                    st.stop()
                if uploaded_file.size > 25 * 1024 * 1024:
                    st.error("Uploaded file exceeds 25 MB maximum size limit.")
                    st.stop()
                file_bytes = uploaded_file.read()
                scan_result = engine.triage_file(file_bytes, uploaded_file.name)

        except Exception as e:
            st.error(f"Triage Execution Error: {str(e)}")
            st.stop()

    if scan_result:
        st.divider()

        # Verdict Card Styling with HTML escaping
        verdict = scan_result.verdict
        score = scan_result.threat_score
        safe_verdict_str = html.escape(str(verdict.value))

        if verdict == VerdictEnum.SAFE:
            card_class = "verdict-safe"
            badge_icon = "✅"
        elif verdict == VerdictEnum.SUSPICIOUS:
            card_class = "verdict-suspicious"
            badge_icon = "⚠️"
        else:
            card_class = "verdict-critical"
            badge_icon = "🚨"

        st.markdown(f"""
        <div class="verdict-card {card_class}">
            <div class="verdict-text">{badge_icon} VERDICT: {safe_verdict_str}</div>
            <div class="score-text">AGGREGATE THREAT SCORE: {score} / 100</div>
        </div>
        """, unsafe_allow_html=True)

        # Forensic Metrics Grid
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.metric("Modality", scan_result.modality.value)
        with col2:
            st.metric("Redirect Hops", scan_result.hop_count)
        with col3:
            age_val = scan_result.domain_intel.domain_age_days if scan_result.domain_intel else "N/A"
            st.metric("Domain Age", f"{age_val} days" if isinstance(age_val, int) else "Unknown")
        with col4:
            ssl_status = "Valid" if (scan_result.domain_intel and scan_result.domain_intel.ssl_valid) else "Invalid / None"
            st.metric("SSL Certificate", ssl_status)
        with col5:
            pass_inputs = "YES ⚠️" if scan_result.dom_indicators.has_password_input else "NO"
            st.metric("Password Input", pass_inputs)

        # Tabbed Forensic Findings
        tab_iocs, tab_redirects, tab_dom, tab_media, tab_raw = st.tabs([
            "📋 IOC Forensic Breakdown",
            "🔀 Multi-Hop Redirect Trace",
            "🔍 DOM & Domain Intel",
            "🖼️ Viewport Screenshot",
            "📄 Raw JSON Report"
        ])

        with tab_iocs:
            st.markdown("### ⚠️ Triggered Indicators of Compromise (IOCs)")
            if scan_result.iocs:
                table_data = []
                for ioc in scan_result.iocs:
                    table_data.append({
                        "Rule": ioc.rule,
                        "Category": ioc.category,
                        "Points Added": f"+{ioc.points}",
                        "Evidence Details": ioc.details
                    })
                st.dataframe(table_data, use_container_width=True)
            else:
                st.success("No suspicious IOC indicators triggered. Content analyzed as safe.")

        with tab_redirects:
            st.markdown("### 🔀 Multi-Hop HTTP / Client-Side Redirect Chain")
            st.markdown(f"**Terminal URL Reached:** `{scan_result.terminal_url}`")
            if scan_result.redirect_chain:
                hop_data = []
                for hop in scan_result.redirect_chain:
                    hop_data.append({
                        "Step": f"Hop #{hop.step}",
                        "Redirect Type": hop.redirect_type,
                        "Status Code": hop.status_code if hop.status_code else "Client JS",
                        "Domain": hop.domain,
                        "URL": hop.url
                    })
                st.dataframe(hop_data, use_container_width=True)
            else:
                st.info("No redirect hops recorded.")

        with tab_dom:
            st.markdown("### 🔍 DOM Inspection Findings")
            dom = scan_result.dom_indicators
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(f"**Terminal Page Title:** `{dom.page_title or 'N/A'}`")
                st.markdown(f"**Password Input Present:** `{dom.has_password_input}`")
                st.markdown(f"**Deceptive Title Detected:** `{dom.has_deceptive_title}`")
                st.markdown(f"**Sensitive Inputs Found:** `{', '.join(dom.sensitive_inputs_found) if dom.sensitive_inputs_found else 'None'}`")
            with col_b:
                st.markdown(f"**Off-Domain Form Action:** `{dom.has_off_domain_form}`")
                if dom.off_domain_form_actions:
                    st.markdown("**Off-Domain Action URLs:**")
                    for act in dom.off_domain_form_actions:
                        st.code(act, language="html")

            st.divider()
            st.markdown("### 🌐 Domain Infrastructure & Typosquatting")
            d_intel = scan_result.domain_intel
            if d_intel:
                col_c, col_d = st.columns(2)
                with col_c:
                    st.markdown(f"**Target Domain:** `{d_intel.domain}`")
                    st.markdown(f"**Typosquatting Lookalike:** `{d_intel.is_lookalike}`")
                    if d_intel.is_lookalike and d_intel.target_matched:
                        st.markdown(f"↳ *Matched Brand Target:* `{d_intel.target_matched}` (Levenshtein Dist={d_intel.levenshtein_distance})")
                    st.markdown(f"**Punycode / Homoglyph:** `{d_intel.is_punycode}` (Unicode: `{d_intel.unicode_domain}`)")
                with col_d:
                    st.markdown(f"**WHOIS Creation Date:** `{d_intel.whois_creation_date or 'N/A'}`")
                    st.markdown(f"**Newly Registered (< 30 days):** `{d_intel.is_new_domain}`")
                    st.markdown(f"**SSL Issuer:** `{d_intel.ssl_issuer or 'N/A'}`")
                    st.markdown(f"**Link Shortener:** `{d_intel.is_shortener}`")

            if scan_result.pdf_suspicious_actions:
                st.divider()
                st.markdown("### 📄 PDF Suspicious Action Objects")
                for act in scan_result.pdf_suspicious_actions:
                    st.warning(act)

            if scan_result.qr_codes_detected:
                st.divider()
                st.markdown("### 📱 Decoded QR Code Payloads")
                for qr in scan_result.qr_codes_detected:
                    st.info(f"QR Target: {qr}")

        with tab_media:
            st.markdown("### 🖼️ Terminal Page Viewport Screenshot Preview")
            if scan_result.screenshot_base64:
                try:
                    img_bytes = base64.b64decode(scan_result.screenshot_base64)
                    img = Image.open(io.BytesIO(img_bytes))
                    st.image(img, caption=f"Viewport Screenshot - {scan_result.terminal_url}", use_container_width=True)
                except Exception as img_err:
                    st.error(f"Failed to display base64 screenshot: {str(img_err)}")
            else:
                st.info("No viewport screenshot captured for this target.")

        with tab_raw:
            st.markdown("### 📄 Structured JSON Forensic Scan Report")
            json_dict = scan_result.dict()
            st.json(json_dict)
            st.download_button(
                label="📥 Download JSON Scan Report",
                data=json.dumps(json_dict, indent=2),
                file_name=f"deepphish_scan_{scan_result.scan_id}.json",
                mime="application/json"
            )
