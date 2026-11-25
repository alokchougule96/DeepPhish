"""
Merges the 5 progress reports into a single consolidated Word document:
DeepPhish_All_Progress_Reports_1_to_5.docx
"""

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import os

TEMPLATE_PATH = r"C:\Users\alokc\.gemini\antigravity\brain\38987896-b860-4048-a5df-782dee6099e3\.user_uploaded\media_1793548444018_ca89e77d.docx"
BASE_DIR = r"d:\mindcraft hackethon"

from generate_progress_reports import populate_report, REPORTS_DATA

master_doc = docx.Document(TEMPLATE_PATH)
populate_report(master_doc, REPORTS_DATA[0])

# For reports 2 through 5, append a page break and the contents of each report
for report_data in REPORTS_DATA[1:]:
    master_doc.add_page_break()
    temp_doc = docx.Document(TEMPLATE_PATH)
    populate_report(temp_doc, report_data)

    # Append all body elements of temp_doc to master_doc body
    for element in temp_doc._body._element:
        tag = element.tag.split("}")[-1]
        if tag != "sectPr":  # Avoid copying the final document section property until the end
            master_doc._body._element.append(element)

out_master_path = os.path.join(BASE_DIR, "DeepPhish_All_Progress_Reports_1_to_5.docx")
master_doc.save(out_master_path)
print(f"Generated Consolidated Master Report: {out_master_path}")
