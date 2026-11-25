import docx

doc = docx.Document(r"C:\Users\alokc\.gemini\antigravity\brain\38987896-b860-4048-a5df-782dee6099e3\.user_uploaded\media_1793548444018_ca89e77d.docx")

print("Sections:", len(doc.sections))
for i, s in enumerate(doc.sections):
    print(f"Section {i}: page_height={s.page_height.pt}pt, page_width={s.page_width.pt}pt, top={s.top_margin.pt}pt, bottom={s.bottom_margin.pt}pt, left={s.left_margin.pt}pt, right={s.right_margin.pt}pt")

# Let's check paragraph page breaks or if it was 2 pages in template
print("\nParagraphs with page breaks:")
for i, p in enumerate(doc.paragraphs):
    for r in p.runs:
        if 'lastRenderedPageBreak' in r._element.xml or 'w:br' in r._element.xml:
            print(f"P{i} has page break: {p.text[:40]}")
