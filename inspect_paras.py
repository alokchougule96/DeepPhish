import docx

doc = docx.Document(r"C:\Users\alokc\.gemini\antigravity\brain\38987896-b860-4048-a5df-782dee6099e3\.user_uploaded\media_1793548444018_ca89e77d.docx")

print("Total paragraphs:", len(doc.paragraphs))
for i, p in enumerate(doc.paragraphs):
    print(f"P{i:02d}: text={repr(p.text)}")
