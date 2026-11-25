"""
Exports all 5 single-page reports and the master document to PDF.
"""

import os
import win32com.client

BASE_DIR = r"d:\mindcraft hackethon"

def export_pdfs():
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False

    files = [
        "DeepPhish_Progress_Report_1.docx",
        "DeepPhish_Progress_Report_2.docx",
        "DeepPhish_Progress_Report_3.docx",
        "DeepPhish_Progress_Report_4.docx",
        "DeepPhish_Progress_Report_5.docx",
        "DeepPhish_All_Progress_Reports_1_to_5.docx"
    ]

    try:
        for f in files:
            doc_path = os.path.abspath(os.path.join(BASE_DIR, f))
            pdf_path = os.path.abspath(os.path.join(BASE_DIR, f.replace(".docx", ".pdf")))
            doc = word.Documents.Open(doc_path)
            # 17 = wdFormatPDF
            doc.SaveAs(pdf_path, FileFormat=17)
            pages = doc.ComputeStatistics(2)
            doc.Close(False)
            print(f"Exported: {os.path.basename(pdf_path)} ({pages} page(s))")

    finally:
        word.Quit()

if __name__ == "__main__":
    export_pdfs()
