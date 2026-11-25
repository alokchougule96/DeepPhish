import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

template_path = r"C:\Users\alokc\.gemini\antigravity\brain\38987896-b860-4048-a5df-782dee6099e3\.user_uploaded\media_1793548444018_ca89e77d.docx"
doc = docx.Document(template_path)

print("T0 cell count in row 1:", len(doc.tables[0].rows[1].cells))
for i, cell in enumerate(doc.tables[0].rows[1].cells):
    print(f"Cell {i}: {repr(cell.text)}")

t1 = doc.tables[1]
print("T1 row count:", len(t1.rows))
print("T1 row 0:", [c.text for c in t1.rows[0].cells])
print("T1 row 1:", [c.text for c in t1.rows[1].cells])
