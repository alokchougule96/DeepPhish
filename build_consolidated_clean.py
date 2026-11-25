"""
Builds the consolidated 5-page document where each of the 5 reports
occupies exactly 1 page (Total: 5 pages).
"""

import os
import docx
from docx.shared import Inches, Pt
import win32com.client
from generate_single_page_reports import (
    build_single_report_doc, REPORTS_DATA, BASE_DIR
)

def build_consolidated_5pages():
    # Use Word COM to merge the 5 single-page documents with section breaks
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False

    try:
        # Create a new document in Word
        master_doc = word.Documents.Add()

        # Insert each single-page docx
        for i, data in enumerate(REPORTS_DATA):
            r_num = data["report_num"]
            doc_path = os.path.abspath(os.path.join(BASE_DIR, f"DeepPhish_Progress_Report_{r_num}.docx"))
            
            # Select end of master doc
            sel = word.Selection
            sel.EndKey(6) # 6 = wdStory (go to end)
            
            if i > 0:
                # Insert section break (Next Page) = 2 (wdSectionBreakNextPage)
                sel.InsertBreak(2)
            
            # Insert the file
            sel.InsertFile(doc_path)

        out_master = os.path.abspath(os.path.join(BASE_DIR, "DeepPhish_All_Progress_Reports_1_to_5.docx"))
        master_doc.SaveAs2(out_master)
        
        pages = master_doc.ComputeStatistics(2)
        print(f"Consolidated Document: {pages} Total Page(s) (Expected: 5, exactly 1 page per report)!")
        master_doc.Close(False)

    finally:
        word.Quit()

if __name__ == "__main__":
    build_consolidated_5pages()
