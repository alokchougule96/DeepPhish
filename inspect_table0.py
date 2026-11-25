import docx

doc = docx.Document(r"C:\Users\alokc\.gemini\antigravity\brain\38987896-b860-4048-a5df-782dee6099e3\.user_uploaded\media_1793548444018_ca89e77d.docx")

t0 = doc.tables[0]
print("T0 rows:", len(t0.rows), "cols:", len(t0.columns))
for r_idx, row in enumerate(t0.rows):
    print(f"\nRow {r_idx}:")
    for c_idx, cell in enumerate(row.cells):
        print(f"  Col {c_idx} (width={cell.width}): text={repr(cell.text[:40])}, paras={len(cell.paragraphs)}")
        for p in cell.paragraphs:
            if len(p.runs) > 0:
                print(f"    Run count: {len(p.runs)}")
                for run in p.runs:
                    if 'graphic' in run._element.xml:
                        print(f"    --> Graphic/Image found in Row {r_idx}, Col {c_idx}!")

print("\n--- Document XML inspection of Table 0 ---")
for r_idx, row in enumerate(t0.rows):
    for c_idx, cell in enumerate(row.cells):
        if "blip" in cell._element.xml:
            print(f"Blip (image) in Cell ({r_idx}, {c_idx})")
