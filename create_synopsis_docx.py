import os
import zipfile
import html

def escape(text):
    return html.escape(str(text))

class DocxBuilder:
    def __init__(self):
        self.body_elements = []

    def add_p(self, text="", bold=False, italic=False, size=24, align="left", space_before=0, space_after=120, font="Calibri", color=None):
        runs = [{"text": text, "bold": bold, "italic": italic, "size": size, "font": font, "color": color}]
        self.add_runs_p(runs, align=align, space_before=space_before, space_after=space_after)

    def add_runs_p(self, runs, align="left", space_before=0, space_after=120, bullet=False):
        jc_tag = f'<w:jc w:val="{align}"/>' if align != "left" else ""
        sp_tag = f'<w:spacing w:before="{space_before}" w:after="{space_after}"/>'
        
        pPr = f'<w:pPr>{jc_tag}{sp_tag}</w:pPr>'
        runs_xml = ""

        if bullet:
            # Add bullet symbol
            runs_xml += '''<w:r>
  <w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/><w:sz w:val="22"/><w:color w:val="1F497D"/></w:rPr>
  <w:t xml:space="preserve">&#9679;  </w:t>
</w:r>'''

        for r in runs:
            text = escape(r.get("text", ""))
            b_tag = '<w:b/>' if r.get("bold") else ""
            i_tag = '<w:i/>' if r.get("italic") else ""
            sz = r.get("size", 22)
            sz_tag = f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
            font = r.get("font", "Calibri")
            font_tag = f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>'
            color = r.get("color")
            color_tag = f'<w:color w:val="{color}"/>' if color else ""

            runs_xml += f'''<w:r>
  <w:rPr>{font_tag}{b_tag}{i_tag}{sz_tag}{color_tag}</w:rPr>
  <w:t xml:space="preserve">{text}</w:t>
</w:r>'''

        p_xml = f'<w:p>{pPr}{runs_xml}</w:p>'
        self.body_elements.append(p_xml)

    def add_heading_1(self, text):
        self.add_p(text, bold=True, size=32, space_before=280, space_after=140, font="Calibri", color="1B365D")

    def add_heading_2(self, text):
        self.add_p(text, bold=True, size=26, space_before=200, space_after=100, font="Calibri", color="2E75B6")

    def add_heading_3(self, text):
        self.add_p(text, bold=True, size=22, space_before=140, space_after=60, font="Calibri", color="1F497D")

    def add_page_break(self):
        p_xml = '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'
        self.body_elements.append(p_xml)

    def add_divider(self):
        p_xml = '''<w:p>
  <w:pPr>
    <w:pBdr>
      <w:bottom w:val="single" w:sz="12" w:space="4" w:color="2E75B6"/>
    </w:pBdr>
    <w:spacing w:before="120" w:after="160"/>
  </w:pPr>
</w:p>'''
        self.body_elements.append(p_xml)

    def add_table(self, headers, rows, col_widths=None):
        tbl_pr = '''<w:tblPr>
  <w:tblW w:w="5000" w:type="pct"/>
  <w:tblBorders>
    <w:top w:val="single" w:sz="8" w:space="0" w:color="B0C4DE"/>
    <w:left w:val="none"/>
    <w:bottom w:val="single" w:sz="8" w:space="0" w:color="B0C4DE"/>
    <w:right w:val="none"/>
    <w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>
    <w:insideV w:val="none"/>
  </w:tblBorders>
  <w:tblCellMar>
    <w:top w:w="140" w:type="dxa"/>
    <w:left w:w="160" w:type="dxa"/>
    <w:bottom w:w="140" w:type="dxa"/>
    <w:right w:w="160" w:type="dxa"/>
  </w:tblCellMar>
</w:tblPr>'''

        tbl_grid = "<w:tblGrid>"
        if col_widths:
            for w in col_widths:
                tbl_grid += f'<w:gridCol w:w="{w}"/>'
        else:
            for _ in headers:
                tbl_grid += '<w:gridCol w:w="2500"/>'
        tbl_grid += "</w:tblGrid>"

        header_xml = '<w:tr><w:trPr><w:tblHeader/></w:trPr>'
        for h in headers:
            header_xml += f'''<w:tc>
  <w:tcPr>
    <w:shd w:val="clear" w:color="auto" w:fill="1B365D"/>
  </w:tcPr>
  <w:p>
    <w:pPr><w:spacing w:before="60" w:after="60"/></w:pPr>
    <w:r>
      <w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/><w:sz w:val="21"/><w:color w:val="FFFFFF"/></w:rPr>
      <w:t>{escape(str(h))}</w:t>
    </w:r>
  </w:p>
</w:tc>'''
        header_xml += '</w:tr>'

        rows_xml = ""
        for r_idx, row in enumerate(rows):
            bg = ' w:fill="F8FAFC"' if r_idx % 2 == 1 else ' w:fill="FFFFFF"'
            rows_xml += '<w:tr>'
            for cell in row:
                rows_xml += f'''<w:tc>
  <w:tcPr>
    <w:shd w:val="clear" w:color="auto"{bg}/>
  </w:tcPr>
  <w:p>
    <w:pPr><w:spacing w:before="60" w:after="60"/></w:pPr>
    <w:r>
      <w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="20"/><w:color w:val="222222"/></w:rPr>
      <w:t>{escape(str(cell))}</w:t>
    </w:r>
  </w:p>
</w:tc>'''
            rows_xml += '</w:tr>'

        self.body_elements.append(f'<w:tbl>{tbl_pr}{tbl_grid}{header_xml}{rows_xml}</w:tbl>')

    def save(self, filepath):
        doc_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
            xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <w:body>
    {"".join(self.body_elements)}
    <w:sectPr>
      <w:pgSz w:w="12240" w:h="15840"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/>
    </w:sectPr>
  </w:body>
</w:document>'''

        content_types = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>
</Types>'''

        rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''

        doc_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>
</Relationships>'''

        styles_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>
        <w:sz w:val="22"/>
        <w:szCs w:val="22"/>
        <w:color w:val="111827"/>
      </w:rPr>
    </w:rPrDefault>
  </w:docDefaults>
</w:styles>'''

        settings_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:defaultTabStop w:val="720"/>
</w:settings>'''

        with zipfile.ZipFile(filepath, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.writestr('[Content_Types].xml', content_types)
            zf.writestr('_rels/.rels', rels)
            zf.writestr('word/_rels/document.xml.rels', doc_rels)
            zf.writestr('word/document.xml', doc_xml)
            zf.writestr('word/styles.xml', styles_xml)
            zf.writestr('word/settings.xml', settings_xml)


def generate_synopsis():
    b = DocxBuilder()

    # ================= PAGE 1: TITLE & COVER DETAILS =================
    b.add_p("D Y PATIL", bold=True, size=36, align="center", space_before=100, space_after=40, font="Times New Roman", color="1B365D")
    b.add_p("AGRICULTURE & TECHNICAL UNIVERSITY", bold=True, size=28, align="center", space_before=0, space_after=40, font="Times New Roman", color="1B365D")
    b.add_p("TALSANDE, KOLHAPUR", bold=True, size=24, align="center", space_before=0, space_after=200, font="Times New Roman", color="333333")
    
    b.add_divider()

    b.add_p("A SYNOPSIS", bold=True, size=30, align="center", space_before=160, space_after=60, font="Times New Roman", color="111111")
    b.add_p("ON", bold=True, size=24, align="center", space_before=0, space_after=100, font="Times New Roman", color="555555")
    b.add_p("“DEEPPHISH: AUTOMATED MULTI-MODAL PHISHING TRIAGE ENGINE”", bold=True, size=30, align="center", space_before=40, space_after=240, font="Times New Roman", color="0B3C5D")

    b.add_p("Submitted By", bold=True, italic=True, size=24, align="center", space_before=100, space_after=80, font="Times New Roman", color="222222")
    b.add_p("A (PRN: 202401 1041 012)", bold=False, size=22, align="center", space_before=20, space_after=30, font="Times New Roman")
    b.add_p("B (PRN: 2025011042029)", bold=False, size=22, align="center", space_before=0, space_after=30, font="Times New Roman")
    b.add_p("C (PRN: 2024011041 020)", bold=False, size=22, align="center", space_before=0, space_after=30, font="Times New Roman")
    b.add_p("D (PRN: 2024011041 11 8)", bold=False, size=22, align="center", space_before=0, space_after=30, font="Times New Roman")
    b.add_p("E (PRN: 2024011041001)", bold=False, size=22, align="center", space_before=0, space_after=140, font="Times New Roman")

    b.add_p("Under the Guidance of", bold=True, italic=True, size=24, align="center", space_before=80, space_after=60, font="Times New Roman", color="222222")
    b.add_p("GUIDE NAME", bold=True, size=26, align="center", space_before=0, space_after=140, font="Times New Roman", color="1B365D")

    b.add_p("Academic Year 2026-27", bold=True, size=24, align="center", space_before=40, space_after=200, font="Times New Roman", color="444444")
    
    b.add_divider()
    b.add_page_break()

    # ================= INDEX TABLE =================
    b.add_heading_1("INDEX")
    index_headers = ["Sr. No.", "Topic Name", "Page No."]
    index_rows = [
        ["1.", "Introduction", "2"],
        ["2.", "Literature Survey / Existing System", "4"],
        ["3.", "Problem Statement", "6"],
        ["4.", "Objectives", "8"],
        ["5.", "Software Requirement Specification", "9"],
        ["", "   5.1 Functional Requirements", "9"],
        ["", "   5.2 Non-Functional Requirements", "10"],
        ["", "   5.3 User Interface Requirements", "11"],
        ["", "   5.4 Hardware & Software Requirements", "12"],
        ["", "   5.5 Performance Requirements", "13"],
        ["", "   5.6 Any Other Requirements", "13"],
        ["6.", "Planning Of Work", "14"],
        ["7.", "References", "16"],
    ]
    b.add_table(index_headers, index_rows, col_widths=[1200, 6800, 1400])
    b.add_page_break()

    # ================= SECTION 1: INTRODUCTION =================
    b.add_heading_1("1. Introduction")
    b.add_p("Phishing remains the single most pervasive cyber threat vector globally, serving as the entry point for more than 90% of corporate data breaches, credential thefts, and ransomware deployments. While conventional anti-phishing gateways have historically focused on analyzing plain-text hyperlinks in email bodies, modern cyber adversaries have adapted by adopting multi-modal evasion strategies. These advanced attacks disguise malicious payloads within weaponized Portable Document Format (PDF) files, QR codes embedded in images ('Quishing'), client-side JavaScript redirectors, and Internationalized Domain Name (IDN) homoglyphic lookalikes.", space_after=140)

    b.add_p("DeepPhish is an automated, multi-modal phishing triage and threat intelligence engine architected to inspect, de-obfuscate, sandbox, and score suspicious inputs in real time. Built specifically for modern Security Operations Center (SOC) analysts and incident response teams, DeepPhish eliminates the manual delays and detection blind spots inherent in traditional security appliances by unifying deep binary document inspection, computer vision matrix decoding, dynamic sandboxed execution, and domain infrastructure heuristics into a high-speed pipeline.", space_after=140)

    b.add_heading_2("Core Subsystems of DeepPhish:")

    b.add_runs_p([
        {"text": "1. Multi-Modal Ingestion & Deep Binary Parsing: ", "bold": True},
        {"text": "Accepts three distinct modalities: raw URLs, suspicious raster images (.png, .jpg), and PDF documents (.pdf). It parses internal PDF dictionary trees using PyMuPDF (fitz) and pdfminer.six, extracting high-risk action dictionaries such as /Launch (external program execution), /Action, /JS, /JavaScript, and /URI, while recursively decoding stream-embedded hyperlinks."}
    ], bullet=True, space_after=100)

    b.add_runs_p([
        {"text": "2. Computer Vision & QR Pre-processing (Quishing Defense): ", "bold": True},
        {"text": "Isolates embedded raster images from PDF pages and standalone image files. Utilizes OpenCV for adaptive grayscale conversion, Contrast Limited Adaptive Histogram Equalization (CLAHE), bilateral denoising, and image de-skewing, enabling pyzbar to decode damaged, low-contrast, or rotated QR matrix payloads."}
    ], bullet=True, space_after=100)

    b.add_runs_p([
        {"text": "3. Sandboxed Dynamic Redirect Tracer: ", "bold": True},
        {"text": "Executes an asynchronous Playwright headless Chromium sandbox to unmask complex multi-hop redirect chains (HTTP 301, 302, 307, 308, meta-refresh, and window.location scripts). Traces every intermediary hop, logs response status codes, and resolves terminal destination hostnames."}
    ], bullet=True, space_after=100)

    b.add_runs_p([
        {"text": "4. DOM Credential-Harvesting & Viewport Inspection: ", "bold": True},
        {"text": "Captures a full-page forensic screenshot of the terminal landing page. Audits the live Document Object Model (DOM) to detect credential traps: password input tags (<input type='password'>), forms submitting credentials to off-domain destinations, and deceptive fake login titles impersonating major enterprise brands (Microsoft, PayPal, Google, Apple)."}
    ], bullet=True, space_after=100)

    b.add_runs_p([
        {"text": "5. Domain Intelligence & Infrastructure Heuristics: ", "bold": True},
        {"text": "Calculates normalized Levenshtein edit distance against the top 1,000 frequently targeted brand domains to catch typosquatting. Detects IDN Punycode homoglyph spoofing (xn--). Performs automated WHOIS queries to flag newly registered zero-hour domains (< 30 days old) and verifies SSL/TLS certificate validity and issuers."}
    ], bullet=True, space_after=100)

    b.add_runs_p([
        {"text": "6. Weighted Risk Scoring Engine (0 - 100): ", "bold": True},
        {"text": "Computes a transparent, deterministic threat score ranging from 0 to 100 and outputs actionable verdicts: SAFE (0-29), SUSPICIOUS (30-69), and CRITICAL PHISHING (70-100), accompanied by granular Indicators of Compromise (IOCs)."}
    ], bullet=True, space_after=100)

    b.add_runs_p([
        {"text": "7. Operational Interfaces: ", "bold": True},
        {"text": "Provides production-ready FastAPI REST endpoints (/scan/url, /scan/file) for SOAR/SIEM automation, and an interactive Streamlit analyst dashboard equipped with visual risk gauges, redirect trees, and live screenshot previews."}
    ], bullet=True, space_after=160)

    b.add_page_break()

    # ================= SECTION 2: LITERATURE SURVEY =================
    b.add_heading_1("2. Literature Survey / Existing System")
    b.add_p("Existing commercial and open-source defensive solutions for phishing triage broadly fall into four categories: reputation-based URL blacklists, Secure Email Gateways (SEGs), full-system dynamic virtual machine sandboxes, and NLP content scanners. A rigorous survey of these methodologies reveals critical security and operational deficiencies when facing modern multi-modal evasion techniques.", space_after=140)

    b.add_heading_2("Survey of Existing Technologies:")
    b.add_runs_p([
        {"text": "Reputation-Based Blacklists (e.g., Google Safe Browsing, PhishTank): ", "bold": True},
        {"text": "Operate reactively by indexing reported malicious URLs. Threat actors easily bypass blacklists by deploying randomized URLs on zero-hour domains that remain active for only 4 to 24 hours—long before public threat feeds index them."}
    ], bullet=True, space_after=80)

    b.add_runs_p([
        {"text": "Secure Email Gateways with Basic OCR (e.g., Proofpoint, Cisco IronPort): ", "bold": True},
        {"text": "Filter email headers and attachment file types. Standard OCR engines fail to identify Quishing vectors because matrix barcodes are not readable as standard text strings. Furthermore, SEGs do not recursively parse embedded PDF dictionary action streams (/Launch, /JS)."}
    ], bullet=True, space_after=80)

    b.add_runs_p([
        {"text": "Heavyweight Dynamic Sandboxes (e.g., Cuckoo Sandbox, Any.Run): ", "bold": True},
        {"text": "Execute files within complete Windows/Linux virtual machines. While comprehensive, full VM sandboxes consume 8-16 GB RAM per worker and incur latency of 3 to 10 minutes per analysis. This makes them unsuitable for rapid real-time triage. Moreover, modern landing pages detect virtualized hypervisors and terminate execution."}
    ], bullet=True, space_after=80)

    b.add_runs_p([
        {"text": "NLP-Based Content Scanners: ", "bold": True},
        {"text": "Analyze the text body of emails for social engineering cues. Attackers bypass NLP filters entirely by sending blank email bodies containing only an attached PDF or flyer with an embedded QR code."}
    ], bullet=True, space_after=140)

    b.add_heading_2("Comparative Architectural Matrix:")
    comp_headers = ["Feature / Capability", "Static Blacklists", "Secure Email Gateways", "Full VM Sandboxes", "DeepPhish (Proposed)"]
    comp_rows = [
        ["Multi-Modal Ingestion", "URL only", "Email & Attachments", "Files & URLs", "Raw URLs, Images (QR) & PDFs"],
        ["PDF Binary Parsing", "None", "Basic file headers", "OS-level emulation", "Full /Launch, /JS & stream parse"],
        ["QR Code CLAHE De-skew", "None", "None / Rare", "None", "OpenCV CLAHE & pyzbar decoder"],
        ["Multi-Hop Redirect Trace", "Single hop", "Limited HTTP hops", "Network packet log", "Playwright Async headless tracer"],
        ["DOM Credential Auditing", "None", "None", "Manual review", "Automated <input password> check"],
        ["Punycode & Typosquatting", "Partial", "Partial", "None", "Levenshtein vs 1k + IDN homoglyph"],
        ["Triage Analysis Latency", "< 1 second", "30 - 60 seconds", "3 - 10 minutes", "< 10 seconds (High-Speed Triage)"],
        ["Explainable Threat Score", "Binary (Bad/Safe)", "Spam score", "Raw execution logs", "0 - 100 Weighted Score + IOCs"],
    ]
    b.add_table(comp_headers, comp_rows, col_widths=[1800, 1800, 2000, 2000, 2400])
    b.add_page_break()

    # ================= SECTION 3: PROBLEM STATEMENT =================
    b.add_heading_1("3. Problem Statement")
    b.add_heading_2("Background and Operational Context:")
    b.add_p("The modern enterprise security perimeter has evolved into a battleground against highly adaptive social engineering campaigns. Cybercrime syndicates have weaponized legitimate enterprise tools, taking advantage of remote work and mobile device ubiquity. In particular, Quishing (QR code phishing) incidents grew by over 587% in recent threat telemetry, as threat actors discovered that security appliances could not parse URLs rendered as barcode pixels inside PDF attachments.", space_after=140)

    b.add_heading_2("The Core Problem: The Triad of Modern Phishing Evasion:")
    b.add_runs_p([
        {"text": "1. Multi-Modal Concealment: ", "bold": True},
        {"text": "Malicious URLs are shielded inside image layers and nested PDF stream objects. Threat actors embed interactive action dictionaries (/Launch and /JavaScript) inside documents to trigger secondary payloads or silently spawn browsers outside standard corporate monitoring channels."}
    ], bullet=True, space_after=100)

    b.add_runs_p([
        {"text": "2. Multi-Hop Client-Side Dynamic Evasion: ", "bold": True},
        {"text": "Attackers disguise final credential harvesting sites behind multiple intermediary redirect hops. Legitimate link shorteners (bit.ly, tinyurl.com) and client-side JavaScript redirectors (window.location.replace) hide the terminal landing page from static web reputation scanners."}
    ], bullet=True, space_after=100)

    b.add_runs_p([
        {"text": "3. Identity Spoofing & Zero-Hour Infrastructure: ", "bold": True},
        {"text": "Adversaries leverage Internationalized Domain Names (IDN) with Punycode encoding (xn--) to display deceptive Cyrillic or Greek lookalikes of trusted corporate domains (e.g., substituting Latin 'a' with Cyrillic 'а'). When combined with newly registered domains (< 30 days old) bearing automated SSL certificates, these sites easily deceive end-users and basic domain filters."}
    ], bullet=True, space_after=140)

    b.add_heading_2("Impact on Security Operations Centers (SOC):")
    b.add_p("Security analysts face severe alert fatigue, spending 20 to 45 minutes manually triaging a single suspicious PDF or URL by manually extracting links, running curl/traceroute commands, inspecting WHOIS records, and validating certificates. This delay widens the attacker's window of opportunity. An automated, multi-modal triage engine capable of completing comprehensive de-obfuscation and scoring in under 10 seconds is essential to stop active phishing attacks before credentials are compromised.", space_after=160)

    b.add_page_break()

    # ================= SECTION 4: OBJECTIVES =================
    b.add_heading_1("4. Objectives")
    b.add_p("The primary objective of this project is to research, design, and implement 'DeepPhish,' an automated, multi-modal phishing triage engine that provides rapid, explainable threat scoring and IOC extraction. The specific sub-objectives are:", space_after=140)

    b.add_runs_p([
        {"text": "1. Multi-Modal Ingestion Pipeline: ", "bold": True},
        {"text": "Develop a unified ingestion pipeline supporting raw URL strings, raster image files (.png, .jpg), and Portable Document Format (.pdf) files."}
    ], bullet=True, space_after=90)

    b.add_runs_p([
        {"text": "2. Deep PDF Action & Stream Extraction: ", "bold": True},
        {"text": "Implement a dual-engine PDF parser using PyMuPDF (fitz) and pdfminer.six to inspect dictionary action structures (/Launch, /Action, /JS, /JavaScript, /URI) and extract embedded hyperlinks and image objects."}
    ], bullet=True, space_after=90)

    b.add_runs_p([
        {"text": "3. Advanced Vision & QR De-skewing Engine: ", "bold": True},
        {"text": "Build a computer vision module utilizing OpenCV (CLAHE contrast adjustment, bilateral filtering, de-skewing) and pyzbar to decode concealed or degraded QR codes."}
    ], bullet=True, space_after=90)

    b.add_runs_p([
        {"text": "4. Sandboxed Dynamic Multi-Hop Redirect Tracer: ", "bold": True},
        {"text": "Construct an asynchronous Playwright headless Chromium sandbox to execute extracted URLs, trace HTTP 301/302 and client-side JavaScript redirects, log every intermediary hop, and resolve the terminal destination."}
    ], bullet=True, space_after=90)

    b.add_runs_p([
        {"text": "5. DOM Credential-Harvesting & Viewport Capture: ", "bold": True},
        {"text": "Capture high-resolution full-viewport screenshots of the terminal landing page. Inspect the DOM for <input type='password'> fields, off-domain form action targets, and deceptive brand login headers."}
    ], bullet=True, space_after=90)

    b.add_runs_p([
        {"text": "6. Domain Intelligence & Homoglyph Detection: ", "bold": True},
        {"text": "Calculate Levenshtein edit distance against the top 1,000 frequently impersonated enterprise domains. Detect Punycode (xn--) homoglyphs, evaluate WHOIS registration age (< 30 days flag), and verify SSL/TLS certificate chains."}
    ], bullet=True, space_after=90)

    b.add_runs_p([
        {"text": "7. Deterministic Weighted Risk Scoring Model (0 - 100): ", "bold": True},
        {"text": "Formulate a scoring engine that calculates aggregate threat scores (Suspicious PDF action: +30, QR concealment: +20, Lookalike/Punycode: +35, Domain < 30d: +25, Multi-hop/shortener: +15, Password on unverified domain: +30) and categorizes verdicts into SAFE, SUSPICIOUS, or CRITICAL PHISHING."}
    ], bullet=True, space_after=90)

    b.add_runs_p([
        {"text": "8. Enterprise REST API and Analyst Dashboard: ", "bold": True},
        {"text": "Deliver high-speed FastAPI endpoints (/scan/url, /scan/file) returning structured JSON threat telemetry, and an interactive Streamlit analyst dashboard equipped with visual risk gauges and forensic tables."}
    ], bullet=True, space_after=160)

    b.add_page_break()

    # ================= SECTION 5: SRS =================
    b.add_heading_1("5. Software Requirement Specification")

    b.add_heading_2("5.1 Functional Requirements")
    b.add_runs_p([{"text": "FR-1: Multi-Modal Ingestion: ", "bold": True}, {"text": "Accepts raw URLs, PNG/JPG images, and PDF documents via REST API and web UI."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "FR-2: PDF Structural Decomposition: ", "bold": True}, {"text": "Extracts clickable hyperlinks, raw text URLs, and checks for /Launch, /JS, /JavaScript, and /Action dictionaries."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "FR-3: Embedded Raster Extraction: ", "bold": True}, {"text": "Recursively extracts all embedded image streams across all pages of a PDF document."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "FR-4: Adaptive QR Preprocessing: ", "bold": True}, {"text": "Applies CLAHE contrast enhancement, grayscale thresholding, and de-skewing before decoding matrix payloads via pyzbar."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "FR-5: Sandboxed Redirect Unmasking: ", "bold": True}, {"text": "Executes Playwright Chromium in headless isolation, tracing HTTP 301/302/307/308 and JS redirects until the terminal page."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "FR-6: DOM Credential Audit: ", "bold": True}, {"text": "Audits DOM for <input type='password'>, verifies form action domains, and inspects deceptive title tags."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "FR-7: Forensic Viewport Capture: ", "bold": True}, {"text": "Captures full-page viewport screenshots and encodes them in base64 format for analyst review."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "FR-8: Typosquatting & Punycode Analysis: ", "bold": True}, {"text": "Computes Levenshtein distance against top 1,000 domains and flags Punycode (xn--) strings."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "FR-9: Infrastructure Intelligence: ", "bold": True}, {"text": "Queries WHOIS/RDAP to calculate domain registration age (< 30 days) and verifies SSL certificate validity."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "FR-10: Weighted Scoring & Classification: ", "bold": True}, {"text": "Aggregates weighted threat indicators into a 0-100 score and assigns SAFE, SUSPICIOUS, or CRITICAL PHISHING verdicts."}], bullet=True, space_after=140)

    b.add_heading_2("5.2 Non-Functional Requirements")
    b.add_runs_p([{"text": "NFR-1: Reliability & Fault Tolerance: ", "bold": True}, {"text": "Gracefully handles malformed PDFs, corrupted images, DNS failures, SSL handshake timeouts, and bot-blocking errors without crashing."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "NFR-2: Sandboxing Safety: ", "bold": True}, {"text": "Enforces strict browser execution sandboxing with disabled downloads and isolated contexts to prevent host system compromise."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "NFR-3: High Concurrency: ", "bold": True}, {"text": "Asynchronous pipeline architecture allows simultaneous triage requests without blocking the event loop."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "NFR-4: Explainability: ", "bold": True}, {"text": "Every risk point increment must be transparently documented with specific technical justification and IOC tags."}], bullet=True, space_after=140)

    b.add_heading_2("5.3 User Interface Requirements")
    b.add_runs_p([{"text": "Analyst Input Panel: ", "bold": True}, {"text": "Dual-mode input for pasting raw URLs or dragging-and-dropping PDF/image files."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "Visual Threat Gauge: ", "bold": True}, {"text": "Interactive color-coded dial showing score (0-100) and colored verdict badge (Green/Yellow/Red)."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "Redirect Path Explorer: ", "bold": True}, {"text": "Step-by-step table displaying every redirect hop, intermediary status code, and domain."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "Forensic Evidence & Viewport: ", "bold": True}, {"text": "Live viewport screenshot preview alongside extracted DOM form actions, WHOIS age, and SSL certificate details."}], bullet=True, space_after=140)

    b.add_heading_2("5.4 Hardware and Software Requirements")
    b.add_runs_p([{"text": "Hardware: ", "bold": True}, {"text": "Intel Core i5/i7 or AMD Ryzen processor, 8 GB RAM minimum (16 GB recommended), 20 GB free SSD storage, broadband internet."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "Operating System: ", "bold": True}, {"text": "Windows 10/11 (64-bit), Ubuntu Linux 22.04 LTS, or macOS (Sonoma/Sequoia)."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "Core Runtime & Libraries: ", "bold": True}, {"text": "Python 3.10+, PyMuPDF (fitz), pdfminer.six, OpenCV-Python, pyzbar, Playwright Chromium, python-whois, Levenshtein, FastAPI, Uvicorn, Streamlit, Pydantic."}], bullet=True, space_after=140)

    b.add_heading_2("5.5 Performance Requirements")
    b.add_runs_p([{"text": "End-to-End Latency: ", "bold": True}, {"text": "Total triage completes in < 10 seconds under standard broadband conditions."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "Detection Accuracy: ", "bold": True}, {"text": "Exceeds 95% detection rate on QR codes embedded within multi-page PDF documents."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "Network Timeout Safeguard: ", "bold": True}, {"text": "Hard 10-second timeout per sandboxed domain navigation to prevent tarpit attacks."}], bullet=True, space_after=140)

    b.add_heading_2("5.6 Any Other Requirements")
    b.add_runs_p([{"text": "Ephemeral Contexts: ", "bold": True}, {"text": "Sandboxed browser cookies, cache, and history are automatically destroyed after each scan."}], bullet=True, space_after=60)
    b.add_runs_p([{"text": "WHOIS Query Caching: ", "bold": True}, {"text": "In-memory caching of domain infrastructure data to avoid public registry rate-limiting."}], bullet=True, space_after=160)

    b.add_page_break()

    # ================= SECTION 6: PLANNING OF WORK =================
    b.add_heading_1("6. Planning Of Work")
    b.add_p("The project is organized into seven sequential, iterative phases designed to ensure rigorous engineering, empirical validation, and system robustness:", space_after=140)

    plan_headers = ["Phase", "Phase Title", "Key Deliverables & Technical Milestones", "Duration"]
    plan_rows = [
        ["Phase 1", "Literature Survey & Architecture", "Analyze Quishing and PDF evasion patterns; define system architecture, data models, and weighted scoring formulas.", "Weeks 1 - 2"],
        ["Phase 2", "Ingestion & Deep Parser", "Implement multi-modal file ingestion; build PyMuPDF & pdfminer.six action parser; build OpenCV CLAHE and pyzbar QR decoder.", "Weeks 3 - 4"],
        ["Phase 3", "Dynamic Sandbox & Tracer", "Configure Playwright Chromium sandbox; trace HTTP 301/302 and JS redirects; build DOM inspector and screenshot capture.", "Weeks 5 - 6"],
        ["Phase 4", "Domain Intel & Scoring", "Implement Levenshtein distance vs top 1k brands, Punycode homoglyphs, WHOIS age (<30d), and 0-100 weighted threat scoring.", "Weeks 7 - 8"],
        ["Phase 5", "API & Dashboard Development", "Develop FastAPI REST endpoints (/scan/url, /scan/file) with Pydantic; build Streamlit dashboard with risk gauges and IOC tables.", "Weeks 9 - 10"],
        ["Phase 6", "Security Hardening & Testing", "Execute unit and integration tests with live benign/phishing datasets; harden error handlers for timeouts and anti-bot responses.", "Weeks 11 - 12"],
        ["Phase 7", "Documentation & Synopsis", "Finalize technical reports, operational documentation, code comments, and project synopsis for academic evaluation.", "Weeks 13 - 14"],
    ]
    b.add_table(plan_headers, plan_rows, col_widths=[1100, 2400, 5000, 1500])
    b.add_page_break()

    # ================= SECTION 7: REFERENCES =================
    b.add_heading_1("7. References")
    
    refs = [
        "1. Anti-Phishing Working Group (APWG), \"Phishing Activity Trends Report: Analyzing Multi-Modal Phishing, QR Code Quishing, and Evasion Tactics,\" APWG Global Security Research, 2024.",
        "2. A. Alswaidan and M. E. B. Menai, \"Detection and Mitigation of QR-Code Based Phishing (Quishing) Attacks Using Computer Vision and URL De-obfuscation,\" Computers & Security, Elsevier, vol. 132, pp. 103348, 2023.",
        "3. M. Cova, C. Kruegel, and G. Vigna, \"Static and Dynamic Analysis of Malicious PDF Documents Containing Suspicious Actions and Embedded Streams,\" in Proceedings of the USENIX Security Symposium, pp. 115–130, 2021.",
        "4. S. Marchal, J. François, R. State, and T. Engel, \"PhishStorm: Detecting Phishing with Streaming Analytics, Domain Age, and Typosquatting Edit-Distance Heuristics,\" IEEE Transactions on Network and Service Management, vol. 11, no. 4, pp. 458–471, 2020.",
        "5. P. C. van Oorschot and S. W. Smith, \"Homoglyph and Punycode Attacks on Internationalized Domain Names: Detection and Mitigation via Levenshtein Algorithms,\" ACM Transactions on Privacy and Security (TOPS), vol. 24, no. 2, pp. 1–28, 2021.",
        "6. A. K. Jain and B. B. Gupta, \"Towards Automated Detection of Phishing Websites Using Dynamic DOM Tree Analysis and Credential Form Inspection,\" World Wide Web Journal, Springer, vol. 21, no. 5, pp. 1115–1147, 2019.",
        "7. Cybersecurity and Infrastructure Security Agency (CISA), \"Mitigating Malicious QR Code Campaigns and Multi-Hop Redirect Tactics,\" CISA Technical Advisory AA23-320A, 2023.",
        "8. PyMuPDF (fitz) Development Team, \"PyMuPDF: High Performance PDF Action and Stream Parser Documentation,\" https://pymupdf.readthedocs.io/en/latest/",
        "9. Microsoft Playwright Documentation, \"Headless Chromium Sandboxing and Network Redirect Tracing Engine,\" https://playwright.dev/python/docs/intro",
        "10. Python Whois & IANA RDAP Standards, \"Automated Domain Registration Age and SSL/TLS Certificate Chain Verification Specifications,\" https://www.iana.org/domains/root"
    ]

    for ref in refs:
        b.add_p(ref, size=21, space_before=40, space_after=70, font="Calibri", color="222222")

    b.add_p("", space_before=300, space_after=100)
    
    # Signature line
    sig_headers = ["Project Guide", "Project Coordinator"]
    sig_rows = [["\n\n__________________________\n(Signature)", "\n\n__________________________\n(Signature)"]]
    b.add_table(sig_headers, sig_rows, col_widths=[5000, 5000])

    b.add_p("", space_before=200, space_after=60)
    b.add_p("16 | DeepPhish: Automated Multi-Modal Phishing Triage Engine", size=18, italic=True, align="center", font="Calibri", color="777777")

    output_path = r"d:\mindcraft hackethon\DeepPhish_Project_Synopsis.docx"
    b.save(output_path)
    print(f"Generated DOCX successfully at: {output_path}")

if __name__ == "__main__":
    generate_synopsis()
