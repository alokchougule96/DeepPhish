import docx

doc = docx.Document(r"C:\Users\alokc\.gemini\antigravity\brain\38987896-b860-4048-a5df-782dee6099e3\.user_uploaded\media_1793548444018_ca89e77d.docx")

body_elements = doc._body._element
for idx, child in enumerate(body_elements):
    tag = child.tag.split("}")[-1]
    text_snip = child.text if hasattr(child, "text") and child.text else ""
    if tag == "tbl":
        print(f"Child {idx}: <tbl> (rows={len(child.xpath('./w:tr'))})")
    elif tag == "p":
        p_text = "".join(child.itertext()).strip()
        print(f"Child {idx}: <p> text={repr(p_text[:60])}")
    elif tag == "sectPr":
        print(f"Child {idx}: <sectPr>")
    else:
        print(f"Child {idx}: <{tag}>")
