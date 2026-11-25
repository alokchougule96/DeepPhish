import docx

for i in range(1, 6):
    path = f"d:\\mindcraft hackethon\\DeepPhish_Progress_Report_{i}.docx"
    doc = docx.Document(path)
    print(f"\n=================== REPORT {i} ===================")
    print(f"Tables: {len(doc.tables)}, Paragraphs: {len(doc.paragraphs)}")
    t0 = doc.tables[0]
    print("Project:", t0.rows[5].cells[2].text.strip())
    print("Duration:", t0.rows[4].cells[2].text.strip())
    t1 = doc.tables[1]
    print(f"T1 rows: {len(t1.rows)}")
    for r in t1.rows[:3]:
        print("  Activity row:", [c.text.strip().replace('\n', ' ') for c in r.cells])
    t2 = doc.tables[2]
    print("Conclusion excerpt:", t2.rows[1].cells[0].text[:80], "...")
