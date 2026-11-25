import os
import io
import qrcode
import fitz
from PIL import Image, ImageDraw
import shutil

DEMO_DIR = r"d:\mindcraft hackethon\demo_samples"
ARTIFACT_DIR = r"C:\Users\alokc\.gemini\antigravity\brain\38987896-b860-4048-a5df-782dee6099e3"
os.makedirs(DEMO_DIR, exist_ok=True)

# ---------------------------------------------------------
# 1. GENERATE QR CODES
# ---------------------------------------------------------

# 1A. SAFE QR CODE: Official Google / College URL
safe_qr_path = os.path.join(DEMO_DIR, "1_SAFE_QR_Google.png")
qr1 = qrcode.QRCode(box_size=10, border=3)
qr1.add_data("https://www.google.com")
qr1.make(fit=True)
img_safe = qr1.make_image(fill_color="#1A73E8", back_color="white").convert("RGB")

w, h = img_safe.size
canvas1 = Image.new("RGB", (w, h + 50), "white")
draw1 = ImageDraw.Draw(canvas1)
draw1.rectangle([0, 0, w, 40], fill="#10B981")
draw1.text((w // 2 - 80, 12), "[SAFE VERIFIED QR] - Google", fill="white")
canvas1.paste(img_safe, (0, 45, w, 45 + h))
canvas1.save(safe_qr_path)
print("Saved:", safe_qr_path)

# 1B. MALICIOUS QR CODE (Quishing): Fake Bank Login Lure
mal_qr_path = os.path.join(DEMO_DIR, "2_MALICIOUS_Quishing_QR.png")
qr2 = qrcode.QRCode(box_size=10, border=3)
qr2.add_data("http://sbi-online-kyc-update-alert.xyz/login.php?user=urgent_verify")
qr2.make(fit=True)
img_mal = qr2.make_image(fill_color="#B91C1C", back_color="white").convert("RGB")

w, h = img_mal.size
canvas2 = Image.new("RGB", (w, h + 50), "white")
draw2 = ImageDraw.Draw(canvas2)
draw2.rectangle([0, 0, w, 40], fill="#EF4444")
draw2.text((w // 2 - 110, 12), "[MALICIOUS QUISHING] - Fake SBI KYC", fill="white")
canvas2.paste(img_mal, (0, 45, w, 45 + h))
canvas2.save(mal_qr_path)
print("Saved:", mal_qr_path)

# 1C. ADVANCED MALICIOUS QR: Homoglyph Punycode Phishing Lure
homo_qr_path = os.path.join(DEMO_DIR, "3_MALICIOUS_Homoglyph_PayPal_QR.png")
qr3 = qrcode.QRCode(box_size=10, border=3)
qr3.add_data("http://xn--pypal-4ve.com/signin/verify_account")
qr3.make(fit=True)
img_homo = qr3.make_image(fill_color="#7F1D1D", back_color="#FEF2F2").convert("RGB")

w, h = img_homo.size
canvas3 = Image.new("RGB", (w, h + 50), "#FEF2F2")
draw3 = ImageDraw.Draw(canvas3)
draw3.rectangle([0, 0, w, 40], fill="#DC2626")
draw3.text((w // 2 - 120, 12), "[MALICIOUS HOMOGLYPH] - Fake PayPal", fill="white")
canvas3.paste(img_homo, (0, 45, w, 45 + h))
canvas3.save(homo_qr_path)
print("Saved:", homo_qr_path)


# ---------------------------------------------------------
# 2. GENERATE PDF TEST FILES
# ---------------------------------------------------------

# 2A. SAFE PDF: Official Clean Academic Announcement
safe_pdf_path = os.path.join(DEMO_DIR, "4_SAFE_Document_AcademicNotice.pdf")
doc_safe = fitz.open()
page_safe = doc_safe.new_page(width=595, height=842) # A4

rect_banner = fitz.Rect(40, 40, 555, 95)
page_safe.draw_rect(rect_banner, color=(0.1, 0.4, 0.7), fill=(0.95, 0.97, 1.0), width=1.5)
page_safe.insert_text((55, 65), "D. Y. Patil Agriculture & Technical University, Talsande", fontsize=14, fontname="helv", color=(0.1, 0.2, 0.5))
page_safe.insert_text((55, 83), "Department of Computer Science & Engineering (AIML) - Academic Circular", fontsize=10, fontname="helv", color=(0.3, 0.3, 0.3))

page_safe.insert_text((40, 140), "NOTICE: Third Year Project Evaluation Schedule (Academic Year 2025-26)", fontsize=13, fontname="helv", color=(0, 0, 0))
body_safe = (
    "This is to inform all Third Year B.Tech (AIML) students that the Mini Project Phase-II\n"
    "evaluations are scheduled from 25th November 2026 onwards.\n\n"
    "Please verify the project rubrics and university guidelines on the official portal:\n"
    "Official Portal: https://dypatil.edu/engineering/aiml\n\n"
    "All project reports, synopsis, and architecture diagrams must be submitted in Word/PDF\n"
    "format to the project coordinator before the viva voce examination.\n\n"
    "Coordinator: Mr. R. S. Todkar                HOD AIML: Mr. R. S. Kamble"
)
page_safe.insert_text((40, 180), body_safe, fontsize=11, fontname="helv", color=(0.2, 0.2, 0.2))

link_rect = fitz.Rect(120, 240, 360, 260)
page_safe.insert_link({
    "kind": fitz.LINK_URI,
    "from": link_rect,
    "uri": "https://dypatil.edu/engineering/aiml"
})
doc_safe.save(safe_pdf_path)
doc_safe.close()
print("Saved:", safe_pdf_path)


# 2B. MALICIOUS PDF 1: Weaponized PDF with Hidden Malicious Action Dictionary
mal_pdf1_path = os.path.join(DEMO_DIR, "5_MALICIOUS_PDF_Weaponized_URI_Action.pdf")
doc_mal1 = fitz.open()
page_mal1 = doc_mal1.new_page(width=595, height=842)

rect_warn = fitz.Rect(40, 40, 555, 110)
page_mal1.draw_rect(rect_warn, color=(0.85, 0.1, 0.1), fill=(1.0, 0.92, 0.92), width=2)
page_mal1.insert_text((55, 70), "CRITICAL SECURITY ALERT: Immediate Account Verification Required", fontsize=13, fontname="helv", color=(0.8, 0, 0))
page_mal1.insert_text((55, 92), "Reference ID: SEC-INCIDENT-99248 | Priority: URGENT / 24-HOUR DEADLINE", fontsize=10, fontname="helv", color=(0.5, 0, 0))

body_mal1 = (
    "Dear Customer,\n\n"
    "Our automated threat intelligence systems have detected unauthorized IP login attempts\n"
    "originating from outside your normal operating region.\n\n"
    "Your access has been temporarily restricted. To prevent permanent suspension, you must\n"
    "re-verify your biometric and NetBanking credentials through our secure gateway.\n\n"
    "Click the link below to resolve this security hold immediately:\n\n"
    "    >> CLICK HERE TO RESTORE BANKING ACCESS IMMEDIATELY <<\n\n"
    "Failure to verify within 24 hours will result in permanent account deactivation.\n\n"
    "Customer Security Team - Automated Fraud Prevention Unit"
)
page_mal1.insert_text((40, 150), body_mal1, fontsize=11, fontname="helv", color=(0.1, 0.1, 0.1))

mal_link_rect = fitz.Rect(60, 270, 480, 300)
page_mal1.insert_link({
    "kind": fitz.LINK_URI,
    "from": mal_link_rect,
    "uri": "http://sbi-secure-update-credential.xyz/restore_access.php?session=active_lure"
})
doc_mal1.save(mal_pdf1_path)
doc_mal1.close()
print("Saved:", mal_pdf1_path)


# 2C. MALICIOUS PDF 2: Quishing PDF (Embedded QR Code Inside Document)
mal_pdf2_path = os.path.join(DEMO_DIR, "6_MALICIOUS_PDF_Quishing_Invoice_QR.pdf")
doc_mal2 = fitz.open()
page_mal2 = doc_mal2.new_page(width=595, height=842)

rect_inv = fitz.Rect(40, 40, 555, 100)
page_mal2.draw_rect(rect_inv, color=(0.2, 0.2, 0.3), fill=(0.96, 0.96, 0.98), width=1.5)
page_mal2.insert_text((55, 65), "TAX INVOICE & COMPLIANCE MANDATE", fontsize=14, fontname="helv", color=(0.1, 0.1, 0.3))
page_mal2.insert_text((55, 85), "Invoice #: INV-2026-90412 | Due Date: IMMEDIATE", fontsize=10, fontname="helv", color=(0.4, 0.4, 0.4))

body_mal2 = (
    "Vendor: Global Cloud Infrastructure Billing Ltd.\n"
    "Client: Enterprise Account #88219\n"
    "Outstanding Amount: Rs. 48,500.00\n\n"
    "MANDATORY ACTION:\n"
    "In accordance with updated cyber regulations, all outstanding vendor settlements must be\n"
    "validated via encrypted Dynamic QR authentication.\n\n"
    "Scan the QR code below using your mobile camera or banking app to approve payment\n"
    "and download your digital certificate:"
)
page_mal2.insert_text((40, 140), body_mal2, fontsize=11, fontname="helv", color=(0.15, 0.15, 0.15))

# Generate clean QR byte stream for embedding into PDF
qr_embed = qrcode.QRCode(box_size=8, border=2)
qr_embed.add_data("http://secure-payment-gateway-settlement.top/invoice_pay.php?id=90412")
qr_embed.make(fit=True)
img_embed = qr_embed.make_image(fill_color="#1E3A8A", back_color="white").convert("RGB")
buf = io.BytesIO()
img_embed.save(buf, format="PNG")
buf.seek(0)

# Insert the QR image directly onto the PDF page
img_rect = fitz.Rect(180, 270, 400, 490)
page_mal2.insert_image(img_rect, stream=buf.getvalue())

page_mal2.insert_text((195, 510), "Scan with Camera / Banking App to Verify", fontsize=9.5, fontname="helv", color=(0.4, 0.4, 0.4))
doc_mal2.save(mal_pdf2_path)
doc_mal2.close()
print("Saved:", mal_pdf2_path)


# ---------------------------------------------------------
# 3. COPY ALL SAMPLES TO ARTIFACT DIRECTORY
# ---------------------------------------------------------
for f in os.listdir(DEMO_DIR):
    src = os.path.join(DEMO_DIR, f)
    dst = os.path.join(ARTIFACT_DIR, f)
    shutil.copy2(src, dst)
    print(f"Copied {f} to artifacts directory ({os.path.getsize(dst):,} bytes)")

print("\nAll Safe & Malicious Demo Samples Successfully Generated!")
