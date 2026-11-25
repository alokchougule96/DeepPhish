"""
Generates the 10-Slide Round 1 Idea Submission Pitch Deck (.pptx and .pdf)
for Zero Syntax (No-Code Hackathon - Technovision 2026, CSI MIT-WPU).
"""

import os
import fitz  # PyMuPDF
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE


SLIDES_DATA = [
    {
        "slide_num": 1,
        "tag": "ZERO SYNTAX // TECHNOVISION 2026 (CSI MIT-WPU)",
        "title": "DeepPhish AI",
        "subtitle": "Autonomous Multi-Modal Phishing & 'Quishing' Triage Studio\nBuilt 100% with No-Code Workflows & Multi-Modal AI Prompts",
        "bullets": [
            "Category: Cybersecurity, AI Automation & Digital Trust",
            "Core Mission: Unmasking malicious QR codes ('Quishing'), weaponized PDFs, and multi-hop phishing links without writing a single line of code.",
            "Target Users: University Campuses, Students, SMBs, and Everyday Digital Citizens",
            "Round 1 Idea Submission | Zero Syntax No-Code Hackathon"
        ],
        "highlight_box": ("100% NO-CODE + AI", "Powered by n8n / Make.com + Gemini 1.5 Pro Vision + URLScan Sandbox + Softr UI")
    },
    {
        "slide_num": 2,
        "tag": "01 // THE PROBLEM STATEMENT",
        "title": "Phishing Has Evolved Beyond Plain-Text Links",
        "subtitle": "Why modern cyberattacks bypass traditional email filters and fool everyday users:",
        "bullets": [
            "1. Surge in 'Quishing' (QR Code Phishing): Attackers embed malicious links inside QR codes on fake UPI payment requests, campus event posters, and HR notices—invisible to text scanners.",
            "2. Weaponized PDF Documents: Fraudulent invoices, internship offers, and fee receipts hide clickable /URI redirects and deceptive overlays inside PDF streams.",
            "3. Multi-Hop Evasion Chains: Phishers hide behind 3–5 link shorteners (bit.ly -> t.co -> tinyurl) before landing on a credential-harvesting page.",
            "4. Lookalike Homoglyph Domains: Attackers use Cyrillic/Punycode characters (e.g., 'pаypal.com' or 'micros0ft-verify.com') that look identical on mobile screens."
        ],
        "highlight_box": ("THE REAL-WORLD THREAT", "Over 74% of modern phishing attacks now use QR codes, PDF attachments, or multi-hop redirects to evade text filters.")
    },
    {
        "slide_num": 3,
        "tag": "02 // RELEVANCE & THE SECURITY GAP",
        "title": "Why Existing Tools Leave Students & SMBs Vulnerable",
        "subtitle": "A massive gap exists between enterprise security tools and everyday users:",
        "bullets": [
            "Blind Spots in Standard Filters: Gmail/Outlook basic filters scan text strings but rarely decode skewed QR images inside PDFs or follow client-side JavaScript redirects.",
            "High Cost & Complexity: Enterprise SOC sandboxes (CrowdStrike, Palo Alto) cost $50,000+/year and require trained cybersecurity analysts.",
            "Mobile Vulnerability: On smartphones, users cannot hover over a QR code or inspect a PDF's underlying redirect chain before opening it.",
            "No Self-Service Verification: When a student receives a 'Urgent Scholarship PDF' or 'Scan QR to Verify Account', there is no instant, safe, one-click verifier."
        ],
        "highlight_box": ("OUR OPPORTUNITY", "Democratize enterprise-grade threat forensics into a zero-cost, 1-click No-Code AI assistant accessible to anyone.")
    },
    {
        "slide_num": 4,
        "tag": "03 // OUR SOLUTION",
        "title": "DeepPhish AI: Multi-Modal Triage in Under 8 Seconds",
        "subtitle": "An automated no-code security studio that inspects files, images, and links safely in the cloud:",
        "bullets": [
            "Multi-Modal Ingestion: Users drop a suspicious PDF, QR Code Image (.png/.jpg), or raw URL into our Web Portal or WhatsApp/Telegram Bot.",
            "Automated Payload Extraction: Vision AI & document parsers extract hidden URLs from QR codes, PDF text layers, and document metadata.",
            "Cloud Sandbox Unmasking: Traces all HTTP 301/302 & JavaScript redirects to the final destination and captures a quarantined screenshot.",
            "AI Visual & DOM Forensics: Multi-modal LLM prompts inspect the landing page screenshot for fake login forms, brand logo spoofing, and domain age.",
            "Instant 0–100 Risk Verdict: Outputs a clear SAFE (0–29), SUSPICIOUS (30–69), or CRITICAL PHISHING (70–100) badge with plain-English explanations."
        ],
        "highlight_box": ("ZERO USER RISK", "The user never visits the malicious link—DeepPhish AI opens, photographs, and audits the link in an isolated cloud sandbox.")
    },
    {
        "slide_num": 5,
        "tag": "04 // NO-CODE SYSTEM ARCHITECTURE",
        "title": "End-to-End Visual Workflow (Zero Code Written)",
        "subtitle": "How data flows seamlessly across our no-code automation pipeline:",
        "bullets": [
            "Step 1 — User Frontend (Softr / Glide): Drag-and-drop dashboard where users upload a PDF, QR image, or URL and view live forensic reports.",
            "Step 2 — Automation Brain (Make.com / n8n): Webhook receives the input and routes it by modality (PDF branch vs. Image branch vs. URL branch).",
            "Step 3 — Extraction & Cloud Sandbox Nodes: PDF.co / Cloudmersive extracts links & QR payloads -> URLScan.io API traces redirects & captures page screenshot.",
            "Step 4 — Multi-Modal AI Reasoning Node: Google Gemini 1.5 Pro / GPT-4o Vision analyzes the screenshot, domain WHOIS age, and redirect hops.",
            "Step 5 — Storage & Alerting (Airtable + Slack/WhatsApp): Logs structured JSON results to Airtable and pushes an instant alert back to the user UI."
        ],
        "highlight_box": ("PIPELINE LATENCY", "Upload -> Webhook -> QR/PDF Extract -> Sandbox Screenshot -> AI Verdict -> UI Display in ~6–8 seconds.")
    },
    {
        "slide_num": 6,
        "tag": "05 // NO-CODE & AI TOOL STACK",
        "title": "Smart Tool Stack Built for 'Zero Syntax'",
        "subtitle": "Combining best-in-class No-Code platforms, APIs, and Multi-Modal LLMs:",
        "bullets": [
            "Frontend & SOC Dashboard: Softr / FlutterFlow (Responsive web & mobile interface with risk gauges, screenshot viewer, and search filter).",
            "Workflow Orchestration: Make.com / n8n (Visual node-based routing, HTTP request chaining, error handling, and webhook triggers).",
            "Multi-Modal AI Models: Google Gemini 1.5 Pro & OpenAI GPT-4o Vision (Visual brand clone detection, OCR on skewed QR codes, structured JSON scoring).",
            "Security & Sandbox APIs: URLScan.io API (Headless browser trace & screenshot), VirusTotal API (Reputation check), WhoisXML API (Domain age < 30 days).",
            "Database & Threat Ledger: Airtable (Stores scan logs, SHA-256 hashes, community-reported phishing indicators, and analytics)."
        ],
        "highlight_box": ("WHY THIS STACK WINS", "Every component connects via native no-code integrations and REST webhooks—100% compliant with Zero Syntax rules.")
    },
    {
        "slide_num": 7,
        "tag": "06 // PROMPT ENGINEERING ARCHITECTURE",
        "title": "Sharper Prompts: 3-Stage Deterministic AI Pipeline",
        "subtitle": "Preventing AI hallucinations using structured system prompts and strict JSON schemas:",
        "bullets": [
            "Prompt Stage 1 — Multi-Modal Extractor Prompt: 'Examine this image/PDF page. Decode any QR payloads, extract visible URLs, and identify urgency/coercion language.'",
            "Prompt Stage 2 — Visual Brand & Login Auditor: 'Compare the sandbox screenshot against the actual domain hostname. Flag if the page visually mimics Microsoft, PayPal, Google, or a Bank while hosted on an unrelated domain.'",
            "Prompt Stage 3 — Deterministic Rubric Scorer (JSON Mode): Forces the LLM to calculate exact points: Lookalike/Punycode (+35), Password Form (+30), Suspicious PDF Action (+30), New Domain <30d (+25), QR Payload (+20), 3+ Redirects (+15).",
            "Output Guarantee: Returns a validated JSON object with `threat_score`, `verdict`, `triggered_rules[]`, and `user_recommendation`."
        ],
        "highlight_box": ("PROMPT PRECISION", "By binding AI reasoning to a deterministic scoring rubric in JSON mode, we achieve repeatable, explainable security verdicts.")
    },
    {
        "slide_num": 8,
        "tag": "07 // FEASIBILITY & ROUND 2 EXECUTION PLAN",
        "title": "100% Buildable Within the 1-Day Hackathon Window",
        "subtitle": "A realistic, hour-by-hour execution roadmap for Round 2 live building:",
        "bullets": [
            "Phase 1 (Hours 1–2) — Data & UI Foundation: Configure Airtable base schema and build the Softr/Glide user submission portal.",
            "Phase 2 (Hours 3–5) — No-Code API Chaining: Build the Make.com / n8n workflow connecting webhook triggers to QR/PDF extraction and URLScan.io sandbox.",
            "Phase 3 (Hours 6–8) — Prompt Engineering & Calibration: Test and refine the 3-stage Gemini 1.5 Pro / GPT-4o Vision prompts against 20+ phishing samples.",
            "Phase 4 (Hours 9–10) — Live Demo & Edge-Case Polish: Add WhatsApp/Telegram quick-check bot integration and finalize live judge demonstration."
        ],
        "highlight_box": ("FEASIBILITY SCORE: HIGH", "All APIs (Gemini, URLScan, VirusTotal, Make, Airtable) have free tiers and ready-to-use webhook endpoints.")
    },
    {
        "slide_num": 9,
        "tag": "08 // EXPECTED IMPACT & USE CASES",
        "title": "Real-World Impact Across Campus, SMBs & Daily Life",
        "subtitle": "Measurable cybersecurity protection for non-technical users:",
        "bullets": [
            "Campus Protection (MIT-WPU & Universities): Shields students from fake internship PDFs, fraudulent exam/fee payment QR codes, and WhatsApp group scams.",
            "Small Businesses & Merchants: Verifies supplier PDF invoices and payment QR codes in seconds, preventing financial fraud.",
            "90% Faster Threat Triage: Reduces link/document verification time from 30+ minutes of manual checking to under 8 seconds.",
            "Community Threat Intelligence: Every malicious QR code or URL scanned is logged to a shared Airtable ledger, protecting the next person automatically."
        ],
        "highlight_box": ("EXPECTED IMPACT", "Empowers 10,000+ students and everyday users to verify any suspicious file, QR code, or link with zero technical skills.")
    },
    {
        "slide_num": 10,
        "tag": "09 // CONCLUSION & SUMMARY",
        "title": "Why DeepPhish AIembodies the Spirit of Zero Syntax",
        "subtitle": "Where Sharp Prompt Engineering Meets Smart No-Code Architecture:",
        "bullets": [
            "High Originality: Moves beyond generic AI text wrappers—combines Computer Vision, Cloud Browser Sandboxing, and Multi-Modal Reasoning.",
            "Urgent Relevance: Directly counters the #1 fastest-growing cyber threat of 2026: QR Code Phishing ('Quishing') and evasive PDF scams.",
            "Complete Feasibility: Modular no-code workflow (Softr + Make/n8n + URLScan + Gemini Vision + Airtable) ready for live Round 2 deployment.",
            "Accessible to All: Built without code so any student, designer, or organization can deploy, customize, and stay safe online."
        ],
        "highlight_box": ("THANK YOU! // TEAM DEEPPHISH AI", "Ready to build a safer digital world at Zero Syntax — Technovision 2026 (CSI MIT-WPU).")
    }
]


def create_pptx(output_path: str):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Colors (Enterprise Dark Slate Theme)
    BG_DARK = RGBColor(15, 23, 42)       # #0F172A
    CARD_BG = RGBColor(30, 41, 59)       # #1E293B
    BORDER_CLR = RGBColor(51, 65, 85)    # #334155
    ACCENT_CYAN = RGBColor(56, 189, 248) # #38BDF8
    ACCENT_GREEN = RGBColor(52, 211, 153)# #34D399
    TEXT_WHITE = RGBColor(248, 250, 252) # #F8FAFC
    TEXT_MUTED = RGBColor(148, 163, 184) # #94A3B8

    for slide_info in SLIDES_DATA:
        slide = prs.slides.add_slide(blank_layout)

        # Background fill
        bg_shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
        )
        bg_shape.fill.solid()
        bg_shape.fill.fore_color.rgb = BG_DARK
        bg_shape.line.fill.background()

        # Top Header Strip
        header_bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(0.4), Inches(12.133), Inches(0.45)
        )
        header_bar.fill.solid()
        header_bar.fill.fore_color.rgb = CARD_BG
        header_bar.line.color.rgb = BORDER_CLR

        tf_hdr = header_bar.text_frame
        tf_hdr.word_wrap = True
        p_hdr = tf_hdr.paragraphs[0]
        p_hdr.text = f"  {slide_info['tag']}   |   SLIDE {slide_info['slide_num']} OF 10"
        p_hdr.font.size = Pt(11)
        p_hdr.font.bold = True
        p_hdr.font.color.rgb = ACCENT_CYAN
        p_hdr.font.name = "Consolas"

        # Title Text Box
        title_box = slide.shapes.add_textbox(Inches(0.6), Inches(1.0), Inches(12.133), Inches(0.8))
        tf_title = title_box.text_frame
        tf_title.word_wrap = True
        p_title = tf_title.paragraphs[0]
        p_title.text = slide_info["title"]
        p_title.font.size = Pt(32 if slide_info["slide_num"] > 1 else 42)
        p_title.font.bold = True
        p_title.font.color.rgb = TEXT_WHITE
        p_title.font.name = "Segoe UI"

        # Subtitle Text Box
        sub_box = slide.shapes.add_textbox(Inches(0.6), Inches(1.75 if slide_info["slide_num"] > 1 else 1.85), Inches(12.133), Inches(0.75))
        tf_sub = sub_box.text_frame
        tf_sub.word_wrap = True
        p_sub = tf_sub.paragraphs[0]
        p_sub.text = slide_info["subtitle"]
        p_sub.font.size = Pt(16)
        p_sub.font.color.rgb = TEXT_MUTED
        p_sub.font.name = "Segoe UI"

        # Main Content Card
        content_card = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(2.6), Inches(12.133), Inches(3.4)
        )
        content_card.fill.solid()
        content_card.fill.fore_color.rgb = CARD_BG
        content_card.line.color.rgb = BORDER_CLR

        tf_body = content_card.text_frame
        tf_body.word_wrap = True
        tf_body.margin_left = Inches(0.35)
        tf_body.margin_right = Inches(0.35)
        tf_body.margin_top = Inches(0.25)

        for idx, bullet in enumerate(slide_info["bullets"]):
            p = tf_body.paragraphs[0] if idx == 0 else tf_body.add_paragraph()
            p.text = f"▸  {bullet}"
            p.font.size = Pt(15.5)
            p.font.color.rgb = TEXT_WHITE
            p.font.name = "Segoe UI"
            p.space_after = Pt(12)

        # Bottom Callout / Highlight Banner
        hl_label, hl_text = slide_info["highlight_box"]
        hl_card = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(6.25), Inches(12.133), Inches(0.75)
        )
        hl_card.fill.solid()
        hl_card.fill.fore_color.rgb = RGBColor(15, 45, 58)
        hl_card.line.color.rgb = ACCENT_CYAN

        tf_hl = hl_card.text_frame
        tf_hl.word_wrap = True
        tf_hl.margin_left = Inches(0.25)
        p_hl = tf_hl.paragraphs[0]
        p_hl.text = f"[{hl_label}]  {hl_text}"
        p_hl.font.size = Pt(13.5)
        p_hl.font.bold = True
        p_hl.font.color.rgb = ACCENT_GREEN
        p_hl.font.name = "Segoe UI"

    prs.save(output_path)


def create_pdf(output_path: str):
    doc = fitz.open()
    width, height = 960, 540  # 16:9 widescreen PDF points

    for slide_info in SLIDES_DATA:
        page = doc.new_page(width=width, height=height)

        # Dark Slate Background
        page.draw_rect(fitz.Rect(0, 0, width, height), color=(0.06, 0.09, 0.16), fill=(0.06, 0.09, 0.16))

        # Top Tag Bar
        header_rect = fitz.Rect(40, 28, width - 40, 60)
        page.draw_rect(header_rect, color=(0.2, 0.25, 0.33), fill=(0.12, 0.16, 0.23), width=1)
        page.insert_text(
            (52, 48),
            f"{slide_info['tag']}   |   SLIDE {slide_info['slide_num']} OF 10",
            fontsize=10,
            fontname="cour",
            color=(0.22, 0.74, 0.97)
        )

        # Title
        page.insert_text(
            (40, 98),
            slide_info["title"],
            fontsize=24 if slide_info["slide_num"] > 1 else 30,
            fontname="helv",
            color=(0.97, 0.98, 0.99)
        )

        # Subtitle
        sub_rect = fitz.Rect(40, 112, width - 40, 165)
        page.insert_textbox(
            sub_rect,
            slide_info["subtitle"],
            fontsize=12.5,
            fontname="helv",
            color=(0.58, 0.64, 0.72)
        )

        # Content Box
        content_rect = fitz.Rect(40, 175, width - 40, 435)
        page.draw_rect(content_rect, color=(0.2, 0.25, 0.33), fill=(0.12, 0.16, 0.23), width=1)

        bullet_text = "\n\n".join([f"•  {b}" for b in slide_info["bullets"]])
        inner_rect = fitz.Rect(58, 192, width - 58, 425)
        page.insert_textbox(
            inner_rect,
            bullet_text,
            fontsize=12.5,
            fontname="helv",
            color=(0.95, 0.96, 0.98)
        )

        # Highlight Box
        hl_label, hl_text = slide_info["highlight_box"]
        hl_rect = fitz.Rect(40, 450, width - 40, 505)
        page.draw_rect(hl_rect, color=(0.22, 0.74, 0.97), fill=(0.06, 0.18, 0.23), width=1.2)
        hl_inner = fitz.Rect(55, 464, width - 55, 498)
        page.insert_textbox(
            hl_inner,
            f"[{hl_label}]  {hl_text}",
            fontsize=11.5,
            fontname="helv",
            color=(0.20, 0.83, 0.60)
        )

    doc.save(output_path)
    doc.close()


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    pptx_path = os.path.join(base_dir, "DeepPhish_ZeroSyntax_Round1_Pitch.pptx")
    pdf_path = os.path.join(base_dir, "DeepPhish_ZeroSyntax_Round1_Pitch.pdf")

    create_pptx(pptx_path)
    create_pdf(pdf_path)
    print(f"Generated PPTX: {pptx_path}")
    print(f"Generated PDF:  {pdf_path}")
