import docx

doc = docx.Document(r"C:\Users\alokc\.gemini\antigravity\brain\38987896-b860-4048-a5df-782dee6099e3\.user_uploaded\media_1793548444018_ca89e77d.docx")

print("Tables in doc:", len(doc.tables))
t0 = doc.tables[0]
for r_i, row in enumerate(t0.rows):
    print(f"T0 R{r_i}: {[c.text.replace(chr(10), ' ') for c in row.cells]}")

t1 = doc.tables[1]
print("T1 rows:", len(t1.rows), "cols:", len(t1.columns))
for r_i, row in enumerate(t1.rows):
    print(f"T1 R{r_i}: {[c.text.replace(chr(10), ' ') for c in row.cells]}")

t2 = doc.tables[2]
print("T2 rows:", len(t2.rows), "cols:", len(t2.columns))
for r_i, row in enumerate(t2.rows):
    print(f"T2 R{r_i}: {[c.text.replace(chr(10), ' ') for c in row.cells]}")
