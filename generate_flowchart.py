import os
from PIL import Image, ImageDraw, ImageFont

def create_flowchart(output_path="deepphish_flowchart.png"):
    # Canvas dimensions
    W, H = 2400, 3450
    img = Image.new("RGBA", (W, H), (248, 250, 252, 255)) # Slate 50
    draw = ImageDraw.Draw(img)

    # Fonts
    font_dir = "C:/Windows/Fonts"
    font_title = ImageFont.truetype(f"{font_dir}/segoeuib.ttf", 64)
    font_subtitle = ImageFont.truetype(f"{font_dir}/segoeui.ttf", 34)
    font_phase_title = ImageFont.truetype(f"{font_dir}/segoeuib.ttf", 36)
    font_card_title = ImageFont.truetype(f"{font_dir}/segoeuib.ttf", 30)
    font_card_bold = ImageFont.truetype(f"{font_dir}/segoeuib.ttf", 24)
    font_card_text = ImageFont.truetype(f"{font_dir}/segoeui.ttf", 23)
    font_card_subtext = ImageFont.truetype(f"{font_dir}/segoeui.ttf", 20)
    font_tag = ImageFont.truetype(f"{font_dir}/segoeuib.ttf", 20)
    font_verdict_title = ImageFont.truetype(f"{font_dir}/segoeuib.ttf", 32)
    font_verdict_sub = ImageFont.truetype(f"{font_dir}/segoeui.ttf", 24)

    # Helper: draw rounded rectangle with border & shadow
    def draw_card(box, fill_color, border_color, border_width=2, radius=18, shadow=True):
        x0, y0, x1, y1 = box
        if shadow:
            # Subtle drop shadow
            for offset in range(4, 0, -1):
                alpha = int(25 - offset * 4)
                draw.rounded_rectangle([x0 + offset, y0 + offset, x1 + offset, y1 + offset], radius=radius, fill=(15, 23, 42, alpha))
        draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill_color, outline=border_color, width=border_width)

    # Helper: draw arrow line
    def draw_arrow(start, end, color=(100, 116, 139), width=5, arrow_size=16):
        x0, y0 = start
        x1, y1 = end
        draw.line([x0, y0, x1, y1], fill=color, width=width)
        # Arrowhead pointing downwards
        if y1 > y0 and x0 == x1:
            draw.polygon([
                (x1, y1),
                (x1 - arrow_size, y1 - arrow_size * 1.5),
                (x1 + arrow_size, y1 - arrow_size * 1.5)
            ], fill=color)
        elif x1 > x0 and y0 == y1:
            draw.polygon([
                (x1, y1),
                (x1 - arrow_size * 1.5, y1 - arrow_size),
                (x1 - arrow_size * 1.5, y1 + arrow_size)
            ], fill=color)

    # 1. HEADER SECTION
    draw.rectangle([0, 0, W, 220], fill=(15, 23, 42)) # Slate 900
    # Accent top border
    draw.rectangle([0, 0, W, 10], fill=(59, 130, 246)) # Blue 500

    draw.text((100, 45), "DeepPhish: Automated Multi-Modal Phishing Triage Engine", font=font_title, fill=(255, 255, 255))
    draw.text((100, 135), "End-to-End Architectural Pipeline  |  PDF Deconstruction • Quishing Vision • Dynamic Sandbox • Heuristics", font=font_subtitle, fill=(148, 163, 184))

    # Badge in Header
    draw.rounded_rectangle([2050, 75, 2300, 145], radius=12, fill=(30, 41, 59), outline=(59, 130, 246), width=2)
    draw.text((2085, 95), "SYSTEM PIPELINE", font=font_tag, fill=(96, 165, 250))

    # ================= PHASE 1: INGESTION =================
    y_p1 = 260
    draw.text((100, y_p1), "PHASE 1: MULTI-MODAL INGESTION LAYER", font=font_phase_title, fill=(30, 41, 59))

    # 3 Input Cards
    card_w = 680
    gap = 80
    
    # Input A: Raw URL
    x_a = 100
    draw_card([x_a, y_p1 + 60, x_a + card_w, y_p1 + 220], fill_color=(255, 255, 255), border_color=(203, 213, 225))
    draw.rounded_rectangle([x_a + 20, y_p1 + 80, x_a + 180, y_p1 + 120], radius=8, fill=(239, 246, 255))
    draw.text((x_a + 35, y_p1 + 88), "MODALITY 1", font=font_tag, fill=(37, 99, 235))
    draw.text((x_a + 25, y_p1 + 135), "Raw URL String", font=font_card_title, fill=(15, 23, 42))
    draw.text((x_a + 25, y_p1 + 175), "Direct web address submission (HTTP / HTTPS)", font=font_card_subtext, fill=(100, 116, 139))

    # Input B: Image File
    x_b = x_a + card_w + gap
    draw_card([x_b, y_p1 + 60, x_b + card_w, y_p1 + 220], fill_color=(255, 255, 255), border_color=(203, 213, 225))
    draw.rounded_rectangle([x_b + 20, y_p1 + 80, x_b + 180, y_p1 + 120], radius=8, fill=(240, 253, 250))
    draw.text((x_b + 35, y_p1 + 88), "MODALITY 2", font=font_tag, fill=(13, 148, 136))
    draw.text((x_b + 25, y_p1 + 135), "Image Document", font=font_card_title, fill=(15, 23, 42))
    draw.text((x_b + 25, y_p1 + 175), "Standalone image (.png, .jpg) with QR matrix", font=font_card_subtext, fill=(100, 116, 139))

    # Input C: PDF Document
    x_c = x_b + card_w + gap
    draw_card([x_c, y_p1 + 60, x_c + card_w, y_p1 + 220], fill_color=(255, 255, 255), border_color=(203, 213, 225))
    draw.rounded_rectangle([x_c + 20, y_p1 + 80, x_c + 180, y_p1 + 120], radius=8, fill=(254, 242, 242))
    draw.text((x_c + 35, y_p1 + 88), "MODALITY 3", font=font_tag, fill=(225, 29, 72))
    draw.text((x_c + 25, y_p1 + 135), "PDF Document", font=font_card_title, fill=(15, 23, 42))
    draw.text((x_c + 25, y_p1 + 175), "Suspicious invoice, memo, or weaponized PDF", font=font_card_subtext, fill=(100, 116, 139))

    # ================= PHASE 2: DEEP PARSING & VISION =================
    y_p2 = y_p1 + 290
    draw.text((100, y_p2), "PHASE 2: DEEP BINARY DECONSTRUCTION & VISION PARSING", font=font_phase_title, fill=(30, 41, 59))

    # Connecting arrows from Phase 1 to Phase 2
    # From PDF to PDF Parser
    draw_arrow((x_c + card_w // 2, y_p1 + 220), (x_c + card_w // 2, y_p2 + 60))

    # PDF Parser Box (Right)
    pdf_box = [x_c - 100, y_p2 + 60, x_c + card_w, y_p2 + 370]
    draw_card(pdf_box, fill_color=(255, 255, 255), border_color=(251, 113, 133), border_width=3)
    draw.rounded_rectangle([pdf_box[0] + 25, pdf_box[1] + 20, pdf_box[0] + 320, pdf_box[1] + 65], radius=8, fill=(255, 228, 230))
    draw.text((pdf_box[0] + 40, pdf_box[1] + 28), "PDF DEEP INSPECTOR", font=font_tag, fill=(190, 18, 60))
    draw.text((pdf_box[0] + 25, pdf_box[1] + 80), "PyMuPDF (fitz) + pdfminer.six", font=font_card_bold, fill=(15, 23, 42))
    draw.text((pdf_box[0] + 25, pdf_box[1] + 120), "• Recursive PDF dictionary object tree traversal", font=font_card_text, fill=(51, 65, 85))
    draw.text((pdf_box[0] + 25, pdf_box[1] + 160), "• Action audit: /Launch, /JS, /JavaScript, /Action, /URI", font=font_card_text, fill=(225, 29, 72))
    draw.text((pdf_box[0] + 25, pdf_box[1] + 200), "• Stream decoding for embedded clickable hyperlinks", font=font_card_text, fill=(51, 65, 85))
    draw.text((pdf_box[0] + 25, pdf_box[1] + 240), "• Extract all raster images from all PDF pages", font=font_card_text, fill=(51, 65, 85))

    # Vision & QR Box (Middle)
    qr_box = [x_b - 200, y_p2 + 60, x_b + card_w - 200, y_p2 + 370]
    draw_card(qr_box, fill_color=(255, 255, 255), border_color=(45, 212, 191), border_width=3)
    draw.rounded_rectangle([qr_box[0] + 25, qr_box[1] + 20, qr_box[0] + 340, qr_box[1] + 65], radius=8, fill=(204, 251, 241))
    draw.text((qr_box[0] + 40, qr_box[1] + 28), "QUISHING VISION ENGINE", font=font_tag, fill=(15, 118, 110))
    draw.text((qr_box[0] + 25, qr_box[1] + 80), "OpenCV (cv2) + pyzbar", font=font_card_bold, fill=(15, 23, 42))
    draw.text((qr_box[0] + 25, qr_box[1] + 120), "• Adaptive CLAHE contrast enhancement & grayscale", font=font_card_text, fill=(51, 65, 85))
    draw.text((qr_box[0] + 25, qr_box[1] + 160), "• Perspective transformation & matrix de-skewing", font=font_card_text, fill=(51, 65, 85))
    draw.text((qr_box[0] + 25, qr_box[1] + 200), "• pyzbar matrix decoding for degraded/low-res QR", font=font_card_text, fill=(51, 65, 85))
    draw.text((qr_box[0] + 25, qr_box[1] + 240), "• Extract concealed payload URL & flag Quishing (+20)", font=font_card_text, fill=(13, 148, 136))

    # Connect Standalone Image to Vision Box
    draw_arrow((x_b + card_w // 2, y_p1 + 220), (qr_box[0] + (qr_box[2]-qr_box[0])//2, y_p2 + 60))

    # Connect PDF extracted images to Vision Box (horizontal arrow)
    draw.line([(pdf_box[0], y_p2 + 255), (qr_box[2], y_p2 + 255)], fill=(13, 148, 136), width=4)
    draw.polygon([(qr_box[2], y_p2 + 255), (qr_box[2] + 20, y_p2 + 245), (qr_box[2] + 20, y_p2 + 265)], fill=(13, 148, 136))
    draw.text((qr_box[2] + 25, y_p2 + 220), "Extracted Images", font=font_card_subtext, fill=(13, 148, 136))

    # Pass-through line from Raw URL
    draw.line([(x_a + card_w // 2, y_p1 + 220), (x_a + card_w // 2, y_p2 + 450)], fill=(59, 130, 246), width=4)

    # Line gathering URLs from PDF and QR into single convergence
    mid_y_conv = y_p2 + 450
    # From PDF box bottom
    draw.line([(pdf_box[0] + (pdf_box[2]-pdf_box[0])//2, pdf_box[3]), (pdf_box[0] + (pdf_box[2]-pdf_box[0])//2, mid_y_conv)], fill=(100, 116, 139), width=4)
    # From QR box bottom
    draw.line([(qr_box[0] + (qr_box[2]-qr_box[0])//2, qr_box[3]), (qr_box[0] + (qr_box[2]-qr_box[0])//2, mid_y_conv)], fill=(100, 116, 139), width=4)
    # Horizontal bus line
    draw.line([(x_a + card_w // 2, mid_y_conv), (pdf_box[0] + (pdf_box[2]-pdf_box[0])//2, mid_y_conv)], fill=(59, 130, 246), width=4)

    # Convergence Badge
    conv_box = [1000, mid_y_conv - 25, 1400, mid_y_conv + 25]
    draw.rounded_rectangle(conv_box, radius=12, fill=(30, 58, 138))
    draw.text((1030, mid_y_conv - 15), "EXTRACTED / TARGET URLS", font=font_tag, fill=(255, 255, 255))

    # Downward arrow into Sandbox
    draw_arrow((1200, mid_y_conv + 25), (1200, mid_y_conv + 80), color=(30, 58, 138), width=5)

    # ================= PHASE 3: DYNAMIC SANDBOX & DOM =================
    y_p3 = mid_y_conv + 80
    draw.text((100, y_p3), "PHASE 3: DYNAMIC SANDBOX & MULTI-HOP REDIRECT TRACER", font=font_phase_title, fill=(30, 41, 59))

    # Full Width Sandbox Box
    sb_box = [100, y_p3 + 60, 2300, y_p3 + 370]
    draw_card(sb_box, fill_color=(255, 255, 255), border_color=(147, 51, 234), border_width=3)
    
    # Left Sub-card: Playwright Tracer
    draw.rounded_rectangle([130, y_p3 + 85, 1180, y_p3 + 340], radius=12, fill=(250, 245, 255), outline=(233, 213, 255), width=2)
    draw.text((160, y_p3 + 105), "Headless Chromium Sandbox (Playwright Async)", font=font_card_bold, fill=(107, 33, 168))
    draw.text((160, y_p3 + 150), "• Isolated, non-persistent browser context (no cookies/cache)", font=font_card_text, fill=(51, 65, 85))
    draw.text((160, y_p3 + 185), "• Multi-hop redirect tracing: HTTP 301, 302, 307, 308 & Meta-refresh", font=font_card_text, fill=(51, 65, 85))
    draw.text((160, y_p3 + 220), "• Client-side JavaScript execution (window.location, obfuscated scripts)", font=font_card_text, fill=(51, 65, 85))
    draw.text((160, y_p3 + 255), "• Unmask link shorteners (bit.ly, tinyurl) & intermediate evasion hops", font=font_card_text, fill=(51, 65, 85))
    draw.text((160, y_p3 + 290), "• Flag >= 3 Redirect Hops or Shortener (+15)", font=font_card_bold, fill=(147, 51, 234))

    # Right Sub-card: DOM Inspector & Viewport Capture
    draw.rounded_rectangle([1220, y_p3 + 85, 2270, y_p3 + 340], radius=12, fill=(255, 241, 242), outline=(254, 205, 211), width=2)
    draw.text((1250, y_p3 + 105), "Terminal DOM Auditing & Visual Evidence Capture", font=font_card_bold, fill=(190, 18, 60))
    draw.text((1250, y_p3 + 150), "• Full-page viewport screenshot capture (Base64 encoded forensic artifact)", font=font_card_text, fill=(51, 65, 85))
    draw.text((1250, y_p3 + 185), "• DOM scan for credential inputs: <input type='password'>", font=font_card_text, fill=(51, 65, 85))
    draw.text((1250, y_p3 + 220), "• Form target verification: Off-domain <form action='...'> credential posting", font=font_card_text, fill=(51, 65, 85))
    draw.text((1250, y_p3 + 255), "• Deceptive title & brand spoofing detection (Microsoft, PayPal, Google, Apple)", font=font_card_text, fill=(51, 65, 85))
    draw.text((1250, y_p3 + 290), "• Flag Password Field on Unverified Domain (+30)", font=font_card_bold, fill=(225, 29, 72))

    # Downward arrow to Phase 4
    draw_arrow((1200, y_p3 + 370), (1200, y_p3 + 440), color=(147, 51, 234), width=5)

    # ================= PHASE 4: DOMAIN INTELLIGENCE =================
    y_p4 = y_p3 + 440
    draw.text((100, y_p4), "PHASE 4: DOMAIN INTELLIGENCE & HEURISTICS ENGINE", font=font_phase_title, fill=(30, 41, 59))

    # 3 Intelligence Columns
    intel_w = 680
    
    # Intel 1: Typosquatting & Punycode
    draw_card([x_a, y_p4 + 60, x_a + intel_w, y_p4 + 310], fill_color=(255, 255, 255), border_color=(251, 146, 60), border_width=3)
    draw.rounded_rectangle([x_a + 25, y_p4 + 80, x_a + 300, y_p4 + 120], radius=8, fill=(255, 237, 213))
    draw.text((x_a + 40, y_p4 + 88), "TYPOSQUATTING", font=font_tag, fill=(194, 65, 12))
    draw.text((x_a + 25, y_p4 + 135), "Levenshtein Distance", font=font_card_bold, fill=(15, 23, 42))
    draw.text((x_a + 25, y_p4 + 175), "• Compare against top 1,000 brand domains", font=font_card_text, fill=(51, 65, 85))
    draw.text((x_a + 25, y_p4 + 210), "• Flag edit distance <= 2 lookalike", font=font_card_text, fill=(51, 65, 85))
    draw.text((x_a + 25, y_p4 + 255), "Weight: +35 Risk Points", font=font_card_bold, fill=(194, 65, 12))

    # Intel 2: IDN Homoglyph / Punycode
    draw_card([x_b, y_p4 + 60, x_b + intel_w, y_p4 + 310], fill_color=(255, 255, 255), border_color=(251, 146, 60), border_width=3)
    draw.rounded_rectangle([x_b + 25, y_p4 + 80, x_b + 320, y_p4 + 120], radius=8, fill=(255, 237, 213))
    draw.text((x_b + 40, y_p4 + 88), "HOMOGLYPH DETECTION", font=font_tag, fill=(194, 65, 12))
    draw.text((x_b + 25, y_p4 + 135), "Punycode & IDN Engine", font=font_card_bold, fill=(15, 23, 42))
    draw.text((x_b + 25, y_p4 + 175), "• Decode Punycode representation (xn--)", font=font_card_text, fill=(51, 65, 85))
    draw.text((x_b + 25, y_p4 + 210), "• Flag Cyrillic/Greek script substitution", font=font_card_text, fill=(51, 65, 85))
    draw.text((x_b + 25, y_p4 + 255), "Weight: +35 Risk Points", font=font_card_bold, fill=(194, 65, 12))

    # Intel 3: WHOIS Age & SSL
    draw_card([x_c, y_p4 + 60, x_c + intel_w, y_p4 + 310], fill_color=(255, 255, 255), border_color=(59, 130, 246), border_width=3)
    draw.rounded_rectangle([x_c + 25, y_p4 + 80, x_c + 320, y_p4 + 120], radius=8, fill=(239, 246, 255))
    draw.text((x_c + 40, y_p4 + 88), "INFRASTRUCTURE INTEL", font=font_tag, fill=(37, 99, 235))
    draw.text((x_c + 25, y_p4 + 135), "WHOIS / RDAP & SSL Audit", font=font_card_bold, fill=(15, 23, 42))
    draw.text((x_c + 25, y_p4 + 175), "• Query registration date via python-whois", font=font_card_text, fill=(51, 65, 85))
    draw.text((x_c + 25, y_p4 + 210), "• Flag zero-hour domains (< 30 days old: +25)", font=font_card_bold, fill=(225, 29, 72))
    draw.text((x_c + 25, y_p4 + 255), "• Validate SSL cert chain, issuer & expiry", font=font_card_text, fill=(51, 65, 85))

    # Convergence line to Risk Scoring
    y_conv2 = y_p4 + 360
    draw.line([(x_a + intel_w//2, y_p4 + 310), (x_a + intel_w//2, y_conv2)], fill=(100, 116, 139), width=4)
    draw.line([(x_b + intel_w//2, y_p4 + 310), (x_b + intel_w//2, y_conv2)], fill=(100, 116, 139), width=4)
    draw.line([(x_c + intel_w//2, y_p4 + 310), (x_c + intel_w//2, y_conv2)], fill=(100, 116, 139), width=4)
    draw.line([(x_a + intel_w//2, y_conv2), (x_c + intel_w//2, y_conv2)], fill=(100, 116, 139), width=4)
    draw_arrow((1200, y_conv2), (1200, y_conv2 + 60), color=(15, 23, 42), width=5)

    # ================= PHASE 5: RISK SCORING ENGINE =================
    y_p5 = y_conv2 + 60
    draw.text((100, y_p5), "PHASE 5: WEIGHTED RISK SCORING ENGINE (0 - 100)", font=font_phase_title, fill=(30, 41, 59))

    score_box = [100, y_p5 + 60, 2300, y_p5 + 280]
    draw_card(score_box, fill_color=(15, 23, 42), border_color=(30, 41, 59), border_width=3)
    
    # Mathematical Formula Graphic
    draw.text((150, y_p5 + 90), "Aggregate Threat Score Calculation Formula:", font=font_card_title, fill=(255, 255, 255))
    
    weights_text = "Score = Σ ( Suspicious PDF Actions [+30]  +  QR Code Concealment [+20]  +  Lookalike / Punycode [+35]\n            +  New Domain <30 Days [+25]  +  Multi-Hop (>=3) / Shortener [+15]  +  Password Form Target [+30] )"
    draw.text((150, y_p5 + 140), weights_text, font=font_card_bold, fill=(96, 165, 250))
    draw.text((150, y_p5 + 220), "• Score is normalized and capped in range [0, 100]  |  Each triggered factor outputs granular IOC forensic evidence", font=font_card_subtext, fill=(148, 163, 184))

    # Downward arrow to Verdicts
    draw_arrow((1200, y_p5 + 280), (1200, y_p5 + 340), color=(15, 23, 42), width=5)

    # ================= PHASE 6: CLASSIFICATION VERDICTS =================
    y_p6 = y_p5 + 340
    draw.text((100, y_p6), "PHASE 6: FINAL CLASSIFICATION VERDICT", font=font_phase_title, fill=(30, 41, 59))

    verdict_w = 680
    
    # Verdict 1: SAFE
    draw_card([x_a, y_p6 + 60, x_a + verdict_w, y_p6 + 230], fill_color=(240, 253, 244), border_color=(34, 197, 94), border_width=3)
    draw.text((x_a + 35, y_p6 + 85), "SAFE VERDICT", font=font_verdict_title, fill=(21, 128, 61))
    draw.text((x_a + 35, y_p6 + 130), "Risk Score: 0 – 29", font=font_card_bold, fill=(22, 101, 52))
    draw.text((x_a + 35, y_p6 + 170), "No malicious indicators detected. Established domain.", font=font_verdict_sub, fill=(21, 128, 61))

    # Verdict 2: SUSPICIOUS
    draw_card([x_b, y_p6 + 60, x_b + verdict_w, y_p6 + 230], fill_color=(254, 252, 232), border_color=(234, 179, 8), border_width=3)
    draw.text((x_b + 35, y_p6 + 85), "SUSPICIOUS VERDICT", font=font_verdict_title, fill=(161, 98, 7))
    draw.text((x_b + 35, y_p6 + 130), "Risk Score: 30 – 69", font=font_card_bold, fill=(133, 77, 14))
    draw.text((x_b + 35, y_p6 + 170), "Anomalies detected (new domain, multi-hop or QR).", font=font_verdict_sub, fill=(161, 98, 7))

    # Verdict 3: CRITICAL PHISHING
    draw_card([x_c, y_p6 + 60, x_c + verdict_w, y_p6 + 230], fill_color=(254, 242, 242), border_color=(239, 68, 68), border_width=3)
    draw.text((x_c + 35, y_p6 + 85), "CRITICAL PHISHING", font=font_verdict_title, fill=(185, 28, 28))
    draw.text((x_c + 35, y_p6 + 130), "Risk Score: 70 – 100", font=font_card_bold, fill=(153, 27, 27))
    draw.text((x_c + 35, y_p6 + 170), "Confirmed active credential harvesting / typosquatting.", font=font_verdict_sub, fill=(185, 28, 28))

    # Convergence line to Deliverables
    y_conv3 = y_p6 + 270
    draw.line([(x_a + verdict_w//2, y_p6 + 230), (x_a + verdict_w//2, y_conv3)], fill=(100, 116, 139), width=4)
    draw.line([(x_b + verdict_w//2, y_p6 + 230), (x_b + verdict_w//2, y_conv3)], fill=(100, 116, 139), width=4)
    draw.line([(x_c + verdict_w//2, y_p6 + 230), (x_c + verdict_w//2, y_conv3)], fill=(100, 116, 139), width=4)
    draw.line([(x_a + verdict_w//2, y_conv3), (x_c + verdict_w//2, y_conv3)], fill=(100, 116, 139), width=4)
    draw_arrow((1200, y_conv3), (1200, y_conv3 + 50), color=(15, 23, 42), width=5)

    # ================= PHASE 7: DELIVERABLES & INTERFACES =================
    y_p7 = y_conv3 + 50
    draw.text((100, y_p7), "PHASE 7: INTERFACES & OPERATIONAL DELIVERABLES", font=font_phase_title, fill=(30, 41, 59))

    deliv_w = 1060
    
    # Deliverable 1: FastAPI
    draw_card([100, y_p7 + 60, 100 + deliv_w, y_p7 + 240], fill_color=(255, 255, 255), border_color=(2, 132, 199), border_width=3)
    draw.rounded_rectangle([130, y_p7 + 80, 400, y_p7 + 120], radius=8, fill=(224, 242, 254))
    draw.text((145, y_p7 + 88), "REST API BACKEND", font=font_tag, fill=(3, 105, 161))
    draw.text((130, y_p7 + 135), "FastAPI Automated Triage Engine", font=font_card_title, fill=(15, 23, 42))
    draw.text((130, y_p7 + 175), "• POST /scan/url  &  POST /scan/file endpoints (JSON response)", font=font_card_text, fill=(51, 65, 85))
    draw.text((130, y_p7 + 205), "• Returns risk score, verdict, IOC forensic tags, and base64 screenshot", font=font_card_subtext, fill=(100, 116, 139))

    # Deliverable 2: Streamlit Dashboard
    draw_card([1240, y_p7 + 60, 1240 + deliv_w, y_p7 + 240], fill_color=(255, 255, 255), border_color=(234, 88, 12), border_width=3)
    draw.rounded_rectangle([1270, y_p7 + 80, 1580, y_p7 + 120], radius=8, fill=(255, 237, 213))
    draw.text((1285, y_p7 + 88), "SOC ANALYST UI", font=font_tag, fill=(194, 65, 12))
    draw.text((1270, y_p7 + 135), "Streamlit Interactive Dashboard", font=font_card_title, fill=(15, 23, 42))
    draw.text((1270, y_p7 + 175), "• Live visual risk gauges, verdict badge, and redirect chain trees", font=font_card_text, fill=(51, 65, 85))
    draw.text((1270, y_p7 + 205), "• Full viewport screenshot previews & DOM forensic audit tables", font=font_card_subtext, fill=(100, 116, 139))

    # Save high-res image
    img.save(output_path, "PNG", dpi=(300, 300))
    print(f"Flowchart successfully generated at: {output_path}")

if __name__ == "__main__":
    create_flowchart()
