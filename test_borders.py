import docx
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

template_path = r"C:\Users\alokc\.gemini\antigravity\brain\38987896-b860-4048-a5df-782dee6099e3\.user_uploaded\media_1793548444018_ca89e77d.docx"
doc = docx.Document(template_path)
t1 = doc.tables[1]

# Check borders on row 0 and row 1
print("Row 0 XML:", t1.rows[0]._element.xml[:300])
print("Row 1 XML:", t1.rows[1]._element.xml[:300])
