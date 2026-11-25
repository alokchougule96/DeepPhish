"""
Script to test single-page layout for DeepPhish Progress Report
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
import win32com.client

LOGO_PATH = r"d:\mindcraft hackethon\template_media\word\media\image1.jpeg"
OUTPUT_TEST_PATH = r"d:\mindcraft hackethon\test_single_page.docx"

def set_cell_borders(cell, top=4, bottom=4, left=4, right=4, color="000000"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="{"single" if top else "none"}" w:sz="{top}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="{"single" if left else "none"}" w:sz="{left}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="{"single" if bottom else "none"}" w:sz="{bottom}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="{"single" if right else "none"}" w:sz="{right}" w:space="0" w:color="{color}"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(tcBorders)

def set_cell_margins(cell, top=40, bottom=40, left=80, right=80):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def test_build():
    doc = docx.Document()

    # Set 1-page margins (A4: 595.3 x 841.9 pt, margins: top=20pt, bottom=18pt, left=32pt, right=32pt)
    section = doc.sections[0]
    section.page_width = Inches(8.27)   # A4
    section.page_height = Inches(11.69) # A4
    section.top_margin = Pt(20)
    section.bottom_margin = Pt(18)
    section.left_margin = Pt(32)
    section.right_margin = Pt(32)

    # 1. Header Table (Logo + Title)
    header_table = doc.add_table(rows=1, cols=2)
    header_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    header_table.autofit = False

    # Left cell: Logo
    c0 = header_table.rows[0].cells[0]
    c0.width = Inches(1.8)
    set_cell_borders(c0, 6, 6, 6, 0)
    set_cell_margins(c0, top=40, bottom=40, left=40, right=40)
    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_after = Pt(0)
    p0.paragraph_format.line_spacing = 1.0
    r0 = p0.add_run()
    if os.path.exists(LOGO_PATH):
        r0.add_picture(LOGO_PATH, width=Inches(1.6))

    # Right cell: University title & report title
    c1 = header_table.rows[0].cells[1]
    c1.width = Inches(5.6)
    set_cell_borders(c1, 6, 6, 0, 6)
    set_cell_margins(c1, top=50, bottom=40, left=60, right=60)
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_after = Pt(1)
    p1.paragraph_format.line_spacing = 1.05
    r_uni = p1.add_run("D. Y. Patil Agriculture & Technical University, Talsande\n")
    r_uni.font.name = "Calibri"
    r_uni.font.size = Pt(13)
    r_uni.font.bold = True
    r_uni.font.color.rgb = RGBColor(16, 44, 87)

    r_dept = p1.add_run("Department of Artificial Intelligence & Machine Learning\n")
    r_dept.font.name = "Calibri"
    r_dept.font.size = Pt(10)
    r_dept.font.bold = True
    r_dept.font.color.rgb = RGBColor(70, 70, 70)

    r_rep = p1.add_run("PROJECT PROGRESS REPORT - 01")
    r_rep.font.name = "Calibri"
    r_rep.font.size = Pt(11.5)
    r_rep.font.bold = True
    r_rep.font.color.rgb = RGBColor(180, 20, 20)

    # 2. Metadata Table
    meta_table = doc.add_table(rows=4, cols=4)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_table.autofit = False

    meta_rows = [
        ("Project Title:", "DeepPhish: Automated Multi-Modal Phishing Triage Engine & URL Forensics Platform", "Duration:", "01/08/2026 to 15/08/2026"),
        ("Class & Sem:", "B.TECH - TY AIML (Sem VI)", "Phase:", "Phase 1: Architecture & Ingestion Setup"),
        ("Roll Numbers:", "TY-AIML-01, TY-AIML-02, TY-AIML-03, TY-AIML-04, TY-AIML-05, TY-AIML-06", "", ""),
        ("Team Members:", "1. Alok Chougule (Leader)  2. Shreya Patil  3. Prathamesh More\n4. Ananya Kulkarni  5. Rohan Deshmukh  6. Tanvi Shinde", "", "")
    ]

    # Row 0: Project & Duration
    r0 = meta_table.rows[0]
    r0.cells[0].width = Inches(1.1); r0.cells[1].width = Inches(3.9)
    r0.cells[2].width = Inches(0.8); r0.cells[3].width = Inches(1.6)
    r0.cells[0].paragraphs[0].add_run("Project:").font.bold = True
    r0.cells[1].paragraphs[0].add_run("DeepPhish: Automated Multi-Modal Phishing Triage Engine")
    r0.cells[2].paragraphs[0].add_run("Duration:").font.bold = True
    r0.cells[3].paragraphs[0].add_run("01/08/26 - 15/08/26")

    # Row 1: Class & Phase
    r1 = meta_table.rows[1]
    r1.cells[0].width = Inches(1.1); r1.cells[1].width = Inches(3.9)
    r1.cells[2].width = Inches(0.8); r1.cells[3].width = Inches(1.6)
    r1.cells[0].paragraphs[0].add_run("Class:").font.bold = True
    r1.cells[1].paragraphs[0].add_run("B.TECH-TY AIML")
    r1.cells[2].paragraphs[0].add_run("Phase:").font.bold = True
    r1.cells[3].paragraphs[0].add_run("Phase 1: Architecture")

    # Row 2: Roll Nos (merge cols 1..3)
    r2 = meta_table.rows[2]
    r2.cells[0].width = Inches(1.1)
    r2.cells[1].merge(r2.cells[2]).merge(r2.cells[3])
    r2.cells[1].width = Inches(6.3)
    r2.cells[0].paragraphs[0].add_run("Roll Nos:").font.bold = True
    r2.cells[1].paragraphs[0].add_run("TY-AIML-01, TY-AIML-02, TY-AIML-03, TY-AIML-04, TY-AIML-05, TY-AIML-06")

    # Row 3: Names (merge cols 1..3)
    r3 = meta_table.rows[3]
    r3.cells[0].width = Inches(1.1)
    r3.cells[1].merge(r3.cells[2]).merge(r3.cells[3])
    r3.cells[1].width = Inches(6.3)
    r3.cells[0].paragraphs[0].add_run("Students:").font.bold = True
    r3.cells[1].paragraphs[0].add_run("1. Alok Chougule (Lead)  2. Shreya Patil  3. Prathamesh More  4. Ananya Kulkarni  5. Rohan Deshmukh  6. Tanvi Shinde")

    for row in meta_table.rows:
        for cell in row.cells:
            set_cell_borders(cell, 4, 4, 4, 4)
            set_cell_margins(cell, top=30, bottom=30, left=50, right=50)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.05
            for run in p.runs:
                run.font.name = "Calibri"
                run.font.size = Pt(9.5)

    # 3. Activity Table
    p_act_space = doc.add_paragraph()
    p_act_space.paragraph_format.space_after = Pt(1)
    p_act_space.paragraph_format.line_spacing = 1.0

    act_table = doc.add_table(rows=1, cols=3)
    act_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    act_table.autofit = False

    # Header
    for i, h in enumerate(["Activity", "Task", "Resource Used"]):
        c = act_table.rows[0].cells[i]
        c.paragraphs[0].text = h
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.0
        for run in p.runs:
            run.font.name = "Calibri"
            run.font.size = Pt(10)
            run.font.bold = True
        set_cell_borders(c, 6, 6, 4, 4)
        set_cell_margins(c, top=40, bottom=40, left=50, right=50)

    col_widths = [Inches(1.8), Inches(3.7), Inches(1.9)]
    for i, w in enumerate(col_widths):
        act_table.rows[0].cells[i].width = w

    # Activities data
    activities = [
        ("Literature Review & Threat Analysis", "Conducted literature review on modern phishing vectors: QR codes ('Quishing'), weaponized PDF action objects, and multi-hop link shorteners.", "IEEE Xplore, CISA & PhishLabs Reports 2026"),
        ("System Architecture & SRS", "Formulated Software Requirement Specification (SRS) and established domain-driven folder structure (config/, core/, services/, api/, frontend/).", "Enterprise Architecture Blueprint, UML Tools"),
        ("Environment & Dependency Setup", "Initialized Python 3.10+ workspace, configured pyproject.toml with strict pinning, verified OpenCV, Playwright, PyMuPDF, Pydantic packages.", "Poetry, Git, GitHub, VS Code, Python 3.14"),
        ("Ingestion Pipeline Prototype", "Implemented multi-modal ingestion interfaces for handling raw URLs, standalone image artifacts (.png, .jpg), and binary PDF documents.", "Pydantic-Settings, Python standard file I/O")
    ]

    for act, task, res in activities:
        row = act_table.add_row()
        for idx, (val, is_b) in enumerate([(act, True), (task, False), (res, False)]):
            cell = row.cells[idx]
            cell.width = col_widths[idx]
            p = cell.paragraphs[0]
            p.text = val
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.05
            for r in p.runs:
                r.font.name = "Calibri"
                r.font.size = Pt(9)
                r.font.bold = is_b
            set_cell_borders(cell, 4, 4, 4, 4)
            set_cell_margins(cell, top=30, bottom=30, left=50, right=50)

    # 4. Conclusion Table
    p_con_space = doc.add_paragraph()
    p_con_space.paragraph_format.space_after = Pt(1)
    p_con_space.paragraph_format.line_spacing = 1.0

    con_table = doc.add_table(rows=2, cols=1)
    con_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    con_table.autofit = False
    con_table.rows[0].cells[0].width = Inches(7.4)
    con_table.rows[1].cells[0].width = Inches(7.4)

    # Header
    ch = con_table.rows[0].cells[0]
    ch.paragraphs[0].text = "Conclusion & Milestones Achieved"
    ch.paragraphs[0].paragraph_format.space_after = Pt(1)
    ch.paragraphs[0].runs[0].font.name = "Calibri"
    ch.paragraphs[0].runs[0].font.size = Pt(10)
    ch.paragraphs[0].runs[0].font.bold = True
    set_cell_borders(ch, 6, 4, 4, 4)
    set_cell_margins(ch, top=30, bottom=30, left=50, right=50)

    # Body
    cb = con_table.rows[1].cells[0]
    cb.paragraphs[0].text = "Phase 1 successfully finalized project architecture and ingestion baseline for DeepPhish. The team resolved blind spots in legacy filters, established domain-driven modularity, and confirmed readiness for deep PDF parsing and computer vision QR decoding in Phase 2."
    cb.paragraphs[0].paragraph_format.space_after = Pt(1)
    cb.paragraphs[0].paragraph_format.line_spacing = 1.05
    cb.paragraphs[0].runs[0].font.name = "Calibri"
    cb.paragraphs[0].runs[0].font.size = Pt(9)
    set_cell_borders(cb, 4, 6, 4, 4)
    set_cell_margins(cb, top=30, bottom=30, left=50, right=50)

    # 5. Work Contribution (Compact 2-Column Table)
    p_wc_space = doc.add_paragraph()
    p_wc_space.paragraph_format.space_after = Pt(1)
    p_wc_space.paragraph_format.line_spacing = 1.0

    wc_table = doc.add_table(rows=4, cols=2)
    wc_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    wc_table.autofit = False

    # Title row merged
    wc_table.rows[0].cells[0].merge(wc_table.rows[0].cells[1])
    wc_title = wc_table.rows[0].cells[0]
    wc_title.width = Inches(7.4)
    wc_title.paragraphs[0].text = "Work Contribution (Total: 100%)"
    wc_title.paragraphs[0].paragraph_format.space_after = Pt(1)
    wc_title.paragraphs[0].runs[0].font.name = "Calibri"
    wc_title.paragraphs[0].runs[0].font.size = Pt(10)
    wc_title.paragraphs[0].runs[0].font.bold = True
    set_cell_borders(wc_title, 6, 4, 4, 4)
    set_cell_margins(wc_title, top=30, bottom=30, left=50, right=50)

    contributions_left = [
        "Student A (Alok C.) – 20% (System architecture, SRS & folder blueprint)",
        "Student B (Shreya P.) – 18% (Research on Quishing & CV extraction)",
        "Student C (Prathamesh M.) – 18% (Environment setup & ingestion pipeline)"
    ]
    contributions_right = [
        "Student D (Ananya K.) – 15% (Data flow diagrams & threat modeling)",
        "Student E (Rohan D.) – 15% (Git repository structure & documentation)",
        "Student F (Tanvi S.) – 14% (Sandbox feasibility & initial test cases)"
    ]

    for row_idx in range(1, 4):
        c_l = wc_table.rows[row_idx].cells[0]
        c_r = wc_table.rows[row_idx].cells[1]
        c_l.width = Inches(3.7); c_r.width = Inches(3.7)

        c_l.paragraphs[0].text = contributions_left[row_idx - 1]
        c_r.paragraphs[0].text = contributions_right[row_idx - 1]

        for cell in (c_l, c_r):
            set_cell_borders(cell, 4, 4, 4, 4)
            set_cell_margins(cell, top=20, bottom=20, left=40, right=40)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            p.runs[0].font.name = "Calibri"
            p.runs[0].font.size = Pt(8.5)

    # 6. Signatures (Single compact horizontal table)
    p_sig_space = doc.add_paragraph()
    p_sig_space.paragraph_format.space_after = Pt(2)
    p_sig_space.paragraph_format.line_spacing = 1.0

    sig_table = doc.add_table(rows=2, cols=3)
    sig_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig_table.autofit = False

    sig_col_widths = [Inches(3.4), Inches(2.0), Inches(2.0)]
    for row in sig_table.rows:
        for idx, w in enumerate(sig_col_widths):
            row.cells[idx].width = w

    # Row 0: Headers
    sig_table.rows[0].cells[0].paragraphs[0].text = "Student Names & Signatures (TY AIML)"
    sig_table.rows[0].cells[1].paragraphs[0].text = "Project Guide"
    sig_table.rows[0].cells[2].paragraphs[0].text = "Project Coordinator"

    for c_i in range(3):
        c = sig_table.rows[0].cells[c_i]
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(1)
        p.runs[0].font.name = "Calibri"
        p.runs[0].font.size = Pt(9.5)
        p.runs[0].font.bold = True
        set_cell_borders(c, 4, 4, 4, 4)
        set_cell_margins(c, top=20, bottom=20, left=30, right=30)

    # Row 1: Signatures
    c_s = sig_table.rows[1].cells[0]
    c_s.paragraphs[0].text = "1. Alok C. [   ]  2. Shreya P. [   ]  3. Prathamesh M. [   ]\n4. Ananya K. [   ]  5. Rohan D. [   ]  6. Tanvi S. [   ]"
    p_s = c_s.paragraphs[0]
    p_s.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_s.paragraph_format.space_after = Pt(1)
    p_s.paragraph_format.line_spacing = 1.05
    p_s.runs[0].font.name = "Calibri"
    p_s.runs[0].font.size = Pt(8.5)
    set_cell_borders(c_s, 4, 4, 4, 4)
    set_cell_margins(c_s, top=20, bottom=20, left=30, right=30)

    c_g = sig_table.rows[1].cells[1]
    c_g.paragraphs[0].text = "\n___________________\nSignature of Guide"
    p_g = c_g.paragraphs[0]
    p_g.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_g.paragraph_format.space_after = Pt(1)
    p_g.paragraph_format.line_spacing = 1.05
    p_g.runs[0].font.name = "Calibri"
    p_g.runs[0].font.size = Pt(8.5)
    set_cell_borders(c_g, 4, 4, 4, 4)
    set_cell_margins(c_g, top=20, bottom=20, left=30, right=30)

    c_c = sig_table.rows[1].cells[2]
    c_c.paragraphs[0].text = "\n___________________\nSignature of Coordinator"
    p_c = c_c.paragraphs[0]
    p_c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_c.paragraph_format.space_after = Pt(1)
    p_c.paragraph_format.line_spacing = 1.05
    p_c.runs[0].font.name = "Calibri"
    p_c.runs[0].font.size = Pt(8.5)
    set_cell_borders(c_c, 4, 4, 4, 4)
    set_cell_margins(c_c, top=20, bottom=20, left=30, right=30)

    doc.save(OUTPUT_TEST_PATH)
    print("Saved test document:", OUTPUT_TEST_PATH)

def verify_page_count():
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    doc_word = word.Documents.Open(os.path.abspath(OUTPUT_TEST_PATH))
    page_count = doc_word.ComputeStatistics(2) # 2 = wdStatisticPages
    doc_word.Close(False)
    word.Quit()
    print(f"VERIFICATION: Computed Page Count in MS Word = {page_count} page(s)!")
    return page_count

if __name__ == "__main__":
    test_build()
    verify_page_count()
