import docx

doc = docx.Document(r"C:\Users\alokc\.gemini\antigravity\brain\38987896-b860-4048-a5df-782dee6099e3\.user_uploaded\media_1793548444018_ca89e77d.docx")

print("Section margins:")
for s in doc.sections:
    print(f"  top={s.top_margin.pt}pt, bottom={s.bottom_margin.pt}pt, left={s.left_margin.pt}pt, right={s.right_margin.pt}pt")

for i, p in enumerate(doc.paragraphs):
    runs_info = [(r.text, r.font.name, r.font.size.pt if r.font.size else None, r.font.bold) for r in p.runs]
    if p.text.strip():
        print(f"P{i} [align={p.alignment}]: {runs_info}")
