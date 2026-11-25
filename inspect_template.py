import docx
import zipfile
import os

docx_path = r"C:\Users\alokc\.gemini\antigravity\brain\38987896-b860-4048-a5df-782dee6099e3\.user_uploaded\media_1793548444018_ca89e77d.docx"

with zipfile.ZipFile(docx_path, 'r') as z:
    for name in z.namelist():
        if 'media' in name:
            print("Extracting media:", name)
            z.extract(name, r"d:\mindcraft hackethon\template_media")

doc = docx.Document(docx_path)
print("=== PARAGRAPHS ===")
for i, p in enumerate(doc.paragraphs):
    if p.text.strip():
        print(f"P{i}: {p.text}")

for t_idx, table in enumerate(doc.tables):
    print(f"\n=== TABLE {t_idx} (rows={len(table.rows)}, cols={len(table.columns)}) ===")
    for r_idx, row in enumerate(table.rows):
        cells_text = [cell.text.replace("\n", " ") for cell in row.cells]
        print(f"  Row {r_idx}: {cells_text}")
