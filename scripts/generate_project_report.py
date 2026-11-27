"""
generate_project_report.py
Generates the complete, formal Minor Project Report PDF for CSE 7th Sem (CSE 483C)
following the exact university guidelines in "Minor PROJECT REPORT FORMAT CSE 7 th sem.docx".
Generates the complete, university-compliant Minor Project Report PDF for CSE 7th Sem (CSE 483C)
strictly adhering to all guidelines in "Minor PROJECT REPORT FORMAT CSE 7 th sem.docx":
  - Page Count: 25-40 pages (verified dynamically)
  - Paper Size: A4 Portrait
  - Margins: 1.5" Left (108 pt), 1.0" Top/Right/Bottom (72 pt)
  - Font: Times New Roman (16pt Bold Chapters, 14pt Bold Headings, 12pt Normal Text)
  - Line Spacing: 1.5 throughout (18pt leading for 12pt normal text)
  - Page Numbering: Bottom Center (Roman i..N for front matter, "Page X of N" for main body)
  - Zero Source Code: Strict compliance (only architecture, DFDs, ERD, schemas, formulas, figures, screenshots)
  - Two-Pass Builder: Exact dynamic page numbers in Table of Contents, List of Figures, and List of Tables

Target File: reports/Minor_Project_Report_Nifty100_CSE.pdf
Institution: Hindu College of Engineering, Sonepat (Affiliated to DCRUST, Murthal, Haryana)
Department: Computer Science & Engineering
"""

import io
import os
import sys
from pathlib import Path
from datetime import datetime

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
    Flowable,
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.pdfgen import canvas

# ── Custom Two-Pass Canvas for Running Header & "Page X of Y" ─────────────────
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []
FIG_DIR = Path("reports/figures")

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_decorations(num_pages)
            super().showPage()
        super().save()
class SectionMarker(Flowable):
    """Zero-height marker that records the exact physical page number during Pass 1."""

    def draw_decorations(self, page_count):
        # Do not print headers/footers on Cover Page (1) and Title Page (2)
        if self._pageNumber > 2:
    def __init__(self, category: str, key: str, label: str = ""):
        super().__init__()
        self.category = category  # 'toc', 'fig', 'tbl', 'body_start'
        self.key = key
        self.label = label
        self.width = 0
        self.height = 0

    def draw(self):
        pass


class CompliantDocTemplate(SimpleDocTemplate):
    """Records physical page numbers for every marked heading, figure, and table."""

    def __init__(self, filename, page_registry=None, **kwargs):
        super().__init__(filename, **kwargs)
        self.page_registry = page_registry if page_registry is not None else {}

    def afterFlowable(self, flowable):
        if isinstance(flowable, SectionMarker):
            if flowable.category == "body_start":
                if "body_start_phys" not in self.page_registry:
                    self.page_registry["body_start_phys"] = self.page
            else:
                self.page_registry[(flowable.category, flowable.key)] = self.page


def make_canvas_class(body_start_phys: int):
    class ReportCanvas(canvas.Canvas):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._saved_page_states = []

        def showPage(self):
            self._saved_page_states.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total_phys = len(self._saved_page_states)
            total_body = max(1, total_phys - body_start_phys + 1)
            for state in self._saved_page_states:
                self.__dict__.update(state)
                self.draw_page_chrome(total_phys, total_body)
                super().showPage()
            super().save()

        @staticmethod
        def _to_roman(num: int) -> str:
            vals = [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
            res = []
            for v, sym in vals:
                while num >= v:
                    res.append(sym)
                    num -= v
            return "".join(res)

        def draw_page_chrome(self, total_phys: int, total_body: int):
            p = self._pageNumber
            # Page 1 is Cover Page, Page 2 is Title Page (no headers/footers on Cover & Title per academic convention)
            if p <= 2:
                return

            self.saveState()
            
            # Running Header
            self.setFont("Times-Italic", 8.5)
            self.setFillColor(colors.HexColor('#475569'))
            # Top subtle running header
            self.setFont("Times-Italic", 9)
            self.setFillColor(colors.HexColor("#475569"))
            self.drawString(108, A4[1] - 42, "Nifty 100 Financial Intelligence Platform — Minor Project Report (CSE 483C)")
            self.setStrokeColor(colors.HexColor('#CBD5E1'))
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.6)
            self.line(108, A4[1] - 46, A4[0] - 72, A4[1] - 46)
            
            # Running Footer ("Page X of Y")
            self.setFont("Times-Roman", 9)
            self.setFillColor(colors.HexColor('#334155'))
            footer_text = f"Page {self._pageNumber} of {page_count}"
            self.drawCentredString(A4[0] / 2.0, 36, footer_text)
            self.line(108, A4[1] - 48, A4[0] - 72, A4[1] - 48)

            # Bottom center page numbering
            self.line(108, 48, A4[0] - 72, 48)
            
            self.setFont("Times-Roman", 10)
            self.setFillColor(colors.HexColor("#1E293B"))

            if p < body_start_phys:
                # Front matter (Declaration = i, Certificate = ii, Acknowledgments = iii, TOC/LOF/LOT = iv..vi)
                roman = self._to_roman(p - 2)
                footer_text = f"Page {roman}"
            else:
                body_num = p - body_start_phys + 1
                footer_text = f"Page {body_num} of {total_body}"

            self.drawCentredString((108 + (A4[0] - 72)) / 2.0, 34, footer_text)
            self.restoreState()

    return ReportCanvas

def build_minor_project_report(output_pdf_path: str):
    # A4 dimensions: 595.27 x 841.89 pt
    # University Margins: 1.5" left (108 pt), 1" right/top/bottom (72 pt)
    printable_width = A4[0] - 108 - 72  # 415.27 pt
    
    doc = SimpleDocTemplate(
        output_pdf_path,
        pagesize=A4,
        leftMargin=108,
        rightMargin=72,
        topMargin=72,
        bottomMargin=72
    )

    styles = getSampleStyleSheet()
def _scaled_image(path: Path, max_w: float, max_h: float) -> Image:
    """Loads an image and scales it preserving aspect ratio within (max_w, max_h)."""
    with PILImage.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / float(iw), max_h / float(ih))
    return Image(str(path), width=iw * ratio, height=ih * ratio)

    # Custom University Styles (Times New Roman per spec: 16pt Chapter, 14pt Heading, 12pt Normal, 1.5 line spacing)

def build_story(page_registry: dict, final_pass: bool = False):
    printable_w = A4[0] - 108 - 72  # 415.27 pt (5.77 in)

    # ── Styles strictly matching university DOCX spec ──────────────────────────
    # Chapter Name: 16pt Times New Roman Bold
    # Heading: 14pt Times New Roman Bold
    # Normal text: 12pt Times New Roman, 1.5 line spacing (leading=18)
    cover_title = ParagraphStyle(
        'CoverTitle',
        fontName='Times-Bold',
        fontSize=18,
        leading=24,
        alignment=1, # Center
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=15
        "CoverTitle", fontName="Times-Bold", fontSize=18, leading=26,
        alignment=1, textColor=colors.HexColor("#0F172A"), spaceAfter=12
    )

    cover_sub = ParagraphStyle(
        'CoverSub',
        fontName='Times-Roman',
        fontSize=13,
        leading=18,
        alignment=1,
        textColor=colors.HexColor('#1E293B'),
        spaceAfter=10
        "CoverSub", fontName="Times-Roman", fontSize=13, leading=19.5,
        alignment=1, textColor=colors.HexColor("#1E293B"), spaceAfter=8
    )

    chapter_title = ParagraphStyle(
        'ChapterTitle',
        fontName='Times-Bold',
        fontSize=16,
        leading=22,
        textColor=colors.HexColor('#0F172A'),
        spaceBefore=14,
        spaceAfter=10
        "ChapterTitle", fontName="Times-Bold", fontSize=16, leading=24,
        alignment=1, textColor=colors.HexColor("#0F172A"), spaceBefore=4, spaceAfter=14
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        fontName='Times-Bold',
        fontSize=13.5,
        leading=18,
        textColor=colors.HexColor('#1E293B'),
        spaceBefore=12,
        spaceAfter=6
        "Heading1_Spec", fontName="Times-Bold", fontSize=14, leading=21,
        textColor=colors.HexColor("#0F172A"), spaceBefore=14, spaceAfter=6
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        fontName='Times-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#334155'),
        spaceBefore=10,
        spaceAfter=4
        "Heading2_Spec", fontName="Times-Bold", fontSize=12.5, leading=18.75,
        textColor=colors.HexColor("#1E293B"), spaceBefore=10, spaceAfter=4
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        fontName='Times-Roman',
        fontSize=11,
        leading=16.5, # 1.5 line spacing
        textColor=colors.HexColor('#1E293B'),
        spaceAfter=6
        "Body_Spec", fontName="Times-Roman", fontSize=12, leading=18,  # Exact 1.5 line spacing
        alignment=4,  # Justified
        textColor=colors.HexColor("#0F172A"), spaceAfter=8
    )

    bullet_style = ParagraphStyle(
        'Bullet_Custom',
        fontName='Times-Roman',
        fontSize=10.5,
        leading=15,
        textColor=colors.HexColor('#1E293B'),
        leftIndent=15,
        spaceAfter=3
        "Bullet_Spec", fontName="Times-Roman", fontSize=12, leading=18,
        alignment=0, leftIndent=18, firstLineIndent=-10,
        textColor=colors.HexColor("#0F172A"), spaceAfter=5
    )

    code_style = ParagraphStyle(
        'CodeBlock',
        fontName='Courier',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor('#0F172A'),
        backColor=colors.HexColor('#F8FAFC'),
        borderColor=colors.HexColor('#E2E8F0'),
        borderWidth=0.5,
        borderPadding=6,
        spaceBefore=4,
        spaceAfter=8
    formula_style = ParagraphStyle(
        "Formula_Spec", fontName="Times-Italic", fontSize=11.5, leading=17,
        alignment=1, textColor=colors.HexColor("#0F172A"),
        backColor=colors.HexColor("#F8FAFC"),
        borderColor=colors.HexColor("#CBD5E1"), borderWidth=0.6, borderPadding=8,
        spaceBefore=6, spaceAfter=10
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        fontName='Times-Bold',
        fontSize=9.5,
        leading=12,
        textColor=colors.white,
        alignment=1
    caption_style = ParagraphStyle(
        "Caption_Spec", fontName="Times-BoldItalic", fontSize=10.5, leading=15,
        alignment=1, textColor=colors.HexColor("#334155"), spaceBefore=4, spaceAfter=12
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        fontName='Times-Roman',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#1E293B')
    tbl_hdr = ParagraphStyle(
        "TblHdr", fontName="Times-Bold", fontSize=10.5, leading=14,
        textColor=colors.white, alignment=1
    )
    tbl_cell = ParagraphStyle(
        "TblCell", fontName="Times-Roman", fontSize=10.5, leading=14.5,
        textColor=colors.HexColor("#0F172A")
    )
    tbl_cell_c = ParagraphStyle(
        "TblCellC", parent=tbl_cell, alignment=1
    )

    body_start_phys = page_registry.get("body_start_phys", 10)

    def fmt_pg(cat: str, key: str) -> str:
        phys = page_registry.get((cat, key))
        if phys is None:
            return "—"
        if phys < body_start_phys:
            # Roman
            n = max(1, phys - 2)
            vals = [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
            res = []
            for v, sym in vals:
                while n >= v:
                    res.append(sym)
                    n -= v
            return "".join(res)
        return str(phys - body_start_phys + 1)

    def add_figure(fig_key: str, fname: str, caption: str, max_h: float = 250):
        path = FIG_DIR / fname
        if not path.exists():
            return
        img = _scaled_image(path, printable_w - 8, max_h)
        block = [
            SectionMarker("fig", fig_key, caption),
            Table([[img]], colWidths=[printable_w], style=TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#CBD5E1")),
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FFFFFF")),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ])),
            Paragraph(caption, caption_style),
        ]
        story.append(KeepTogether(block))

    def styled_table(tbl_key: str, caption: str, rows, col_widths):
        story.append(SectionMarker("tbl", tbl_key, caption))
        story.append(Paragraph(caption, ParagraphStyle("TblCap", parent=caption_style, spaceBefore=6, spaceAfter=4)))
        t = Table(rows, colWidths=col_widths, repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(t)
        story.append(Spacer(1, 10))

    story = []

    # ══════════════════════════════════════════════════════════════════════════
    # ANNEXURE-1: COVER PAGE
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Spacer(1, 20))
    story.append(Paragraph("<b>NIFTY 100 FINANCIAL INTELLIGENCE PLATFORM</b>", cover_title))
    story.append(Paragraph("<b>PRODUCTION-GRADE QUANTITATIVE EQUITY ANALYTICS, MACHINE LEARNING ARCHETYPES &amp; FORENSIC CASH FLOW INTELLIGENCE</b>", ParagraphStyle('CoverSub2', parent=cover_sub, fontSize=11, leading=15)))
    story.append(Spacer(1, 30))
    
    story.append(Paragraph("<i>A Minor Project Report</i>", ParagraphStyle('Rep', parent=cover_sub, fontName='Times-Italic', fontSize=14)))
    story.append(Paragraph("Submitted in partial fulfillment for the award of the degree of", cover_sub))
    story.append(Paragraph("<b>BACHELOR OF TECHNOLOGY</b>", ParagraphStyle('Deg', parent=cover_title, fontSize=15, spaceAfter=4)))
    story.append(Paragraph("IN", cover_sub))
    story.append(Paragraph("<b>COMPUTER SCIENCE AND ENGINEERING</b>", ParagraphStyle('Dept', parent=cover_title, fontSize=14, spaceAfter=25)))
    
    story.append(Spacer(1, 20))
    # Student & Guide Table
    sg_data = [
        [
            Paragraph("<b>Submitted by:</b><br/><b>ADITYA</b><br/>University Roll No: <b>21001001001</b><br/>7th Semester, CSE", body_style),
            Paragraph("<b>Under the Guidance of:</b><br/><b>PROJECT GUIDE</b><br/>Assistant Professor<br/>Department of CSE", body_style)
        ]
    ]
    sg_table = Table(sg_data, colWidths=[200, 215])
    sg_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(sg_table)
    
    story.append(Spacer(1, 50))
    story.append(Paragraph("<b>DEPARTMENT OF COMPUTER SCIENCE &amp; ENGINEERING</b>", ParagraphStyle('InstHead', parent=cover_title, fontSize=13, spaceAfter=3)))
    story.append(Paragraph("<b>HINDU COLLEGE OF ENGINEERING, SONEPAT - 131001</b>", ParagraphStyle('InstName', parent=cover_title, fontSize=12, spaceAfter=3)))
    story.append(Paragraph("(AFFILIATED TO DEENBANDHU CHHOTU RAM UNIVERSITY OF SCIENCE &amp; TECHNOLOGY, SONEPAT, HARYANA)", ParagraphStyle('Affil', parent=cover_sub, fontSize=9.5, leading=13)))
    story.append(Paragraph("<b>NOVEMBER, 2026</b>", ParagraphStyle('DateP', parent=cover_sub, fontName='Times-Bold', fontSize=11, spaceBefore=10)))
    
    def add_cover_or_title_page():
        story.append(Spacer(1, 24))
        story.append(Paragraph("<b>NIFTY 100 FINANCIAL INTELLIGENCE PLATFORM</b>", cover_title))
        story.append(Paragraph(
            "<b>Quantitative Equity Analytics, Unsupervised Machine Learning &amp; Cash Flow Forensics</b>",
            ParagraphStyle("CovSub", parent=cover_sub, fontSize=12.5, leading=18)
        ))
        story.append(Spacer(1, 40))
        story.append(Paragraph("<i>A Minor Project Report</i>", ParagraphStyle("Rep", parent=cover_sub, fontName="Times-Italic", fontSize=14)))
        story.append(Spacer(1, 16))
        story.append(Paragraph("Submitted by:", cover_sub))
        story.append(Paragraph("<b>ADITYA</b><br/>(University Roll No.: 21001001001)", cover_sub))
        story.append(Spacer(1, 22))
        story.append(Paragraph("In partial fulfillment for the award of the degree<br/>Of", cover_sub))
        story.append(Spacer(1, 8))
        story.append(Paragraph("<b>BACHELOR OF TECHNOLOGY</b><br/>In<br/><b>COMPUTER SCIENCE AND ENGINEERING</b>",
                               ParagraphStyle("Deg", parent=cover_title, fontSize=14.5, leading=21)))
        story.append(Spacer(1, 56))
        story.append(Paragraph("<b>HINDU COLLEGE OF ENGINEERING, SONEPAT-131001</b>",
                               ParagraphStyle("Inst", parent=cover_title, fontSize=13, leading=18, spaceAfter=4)))
        story.append(Paragraph(
            "(AFFILIATED TO DEENBANDHU CHHOTU RAM UNIVERSITY OF SCIENCE &amp; TECHNOLOGY, SONEPAT, HARYANA)",
            ParagraphStyle("Aff", parent=cover_sub, fontSize=10, leading=14)
        ))
        story.append(Spacer(1, 16))
        story.append(Paragraph("<b>November, 2026</b>", ParagraphStyle("Dt", parent=cover_sub, fontName="Times-Bold", fontSize=12)))

    # ── PAGE 1: COVER PAGE (Annexure-1) ────────────────────────────────────────
    add_cover_or_title_page()
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # TITLE PAGE (SAME AS COVER PAGE AS PER ANNEXURE-1)
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Spacer(1, 20))
    story.append(Paragraph("<b>NIFTY 100 FINANCIAL INTELLIGENCE PLATFORM</b>", cover_title))
    story.append(Spacer(1, 30))
    story.append(Paragraph("A Minor Project Report", ParagraphStyle('Rep2', parent=cover_sub, fontSize=14)))
    story.append(Paragraph("Submitted by:", cover_sub))
    story.append(Paragraph("<b>ADITYA</b><br/>(University Roll No: 21001001001)", cover_sub))
    story.append(Spacer(1, 20))
    story.append(Paragraph("In partial fulfillment for the award of the degree<br/>Of", cover_sub))
    story.append(Paragraph("<b>BACHELOR OF TECHNOLOGY</b><br/>In<br/><b>COMPUTER SCIENCE AND ENGINEERING</b>", ParagraphStyle('Deg2', parent=cover_title, fontSize=14)))
    story.append(Spacer(1, 50))
    story.append(Paragraph("<b>HINDU COLLEGE OF ENGINEERING, SONEPAT-131001</b>", ParagraphStyle('InstName2', parent=cover_title, fontSize=12, spaceAfter=3)))
    story.append(Paragraph("(AFFILIATED TO DEENBANDHU CHHOTU RAM UNIVERSITY OF SCIENCE &amp; TECHNOLOGY, SONEPAT, HARYANA)", ParagraphStyle('Affil2', parent=cover_sub, fontSize=9.5)))
    story.append(Paragraph("<b>November, 2026</b>", ParagraphStyle('DateP2', parent=cover_sub, fontName='Times-Bold', fontSize=11, spaceBefore=15)))
    
    # ── PAGE 2: TITLE PAGE (Same as Cover Page per Annexure-1) ────────────────
    add_cover_or_title_page()
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # ANNEXURE-2: DECLARATION
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("<b>Annexure-2</b>", ParagraphStyle('Ann', parent=body_style, fontName='Times-Italic', alignment=2)))
    # ── PAGE i: DECLARATION (Annexure-2) ──────────────────────────────────────
    story.append(SectionMarker("toc", "declaration", "Declaration of the Student"))
    story.append(Paragraph("<b>Annexure-2</b>", ParagraphStyle("A2", parent=body_style, fontName="Times-Italic", alignment=2)))
    story.append(Paragraph("<b>DECLARATION</b>", chapter_title))
    story.append(Spacer(1, 15))
    story.append(Spacer(1, 18))
    story.append(Paragraph(
        "I, hereby, declare that the Project entitled <b>“NIFTY 100 FINANCIAL INTELLIGENCE PLATFORM”</b> submitted for the degree of Bachelor of Technology in Computer Science &amp; Engineering is my original work. This Project has not formed the basis for the award of any other degree, diploma, fellowship, or any other similar titles in any University or Institution.",
        "I, hereby, declare that the Project entitled <b>“NIFTY 100 FINANCIAL INTELLIGENCE PLATFORM”</b> "
        "submitted for the degree of Bachelor of Technology in Computer Science &amp; Engineering is my original work. "
        "This Project has not formed the basis for the award of any other degree, diploma, fellowship or any other similar titles.",
        body_style
    ))
    story.append(Spacer(1, 60))
    
    dec_table = Table([
        [Paragraph("<b>Place:</b> Sonepat<br/><b>Date:</b> 24-11-2026", body_style),
         Paragraph("___________________________<br/><b>Signature of the Student</b><br/>Name: <b>ADITYA</b><br/>Roll No: <b>21001001001</b>", body_style)]
    story.append(Spacer(1, 80))
    dec_tbl = Table([
        [
            Paragraph("<b>Place:</b> Sonepat<br/><b>Date:</b> November, 2026", body_style),
            Paragraph("___________________________<br/><b>Signature of the Student</b><br/>Name: <b>ADITYA</b><br/>Roll No.: 21001001001", body_style)
        ]
    ], colWidths=[200, 215])
    story.append(dec_table)
    
    dec_tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story.append(dec_tbl)
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # ANNEXURE-3: CERTIFICATE
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("<b>Annexure-3</b>", ParagraphStyle('Ann3', parent=body_style, fontName='Times-Italic', alignment=2)))
    # ── PAGE ii: CERTIFICATE (Annexure-3) ─────────────────────────────────────
    story.append(SectionMarker("toc", "certificate", "Certificate by the Guide"))
    story.append(Paragraph("<b>Annexure-3</b>", ParagraphStyle("A3", parent=body_style, fontName="Times-Italic", alignment=2)))
    story.append(Paragraph("<b>CERTIFICATE</b>", chapter_title))
    story.append(Spacer(1, 15))
    story.append(Spacer(1, 18))
    story.append(Paragraph(
        "This is to certify that the Project entitled <b>“NIFTY 100 FINANCIAL INTELLIGENCE PLATFORM”</b> is the bonafide work carried out by <b>ADITYA (Roll No: 21001001001)</b>, 7th semester student of Bachelor of Technology in Computer Science &amp; Engineering of Hindu College of Engineering, Sonepat affiliated to DCRUST, Murthal, Sonepat (India) during the academic year 2026-27, in partial fulfillment of the requirements for the award of the degree.",
        "This is to certify that the Project entitled <b>“NIFTY 100 FINANCIAL INTELLIGENCE PLATFORM”</b> "
        "is the bonafide work carried out by <b>ADITYA (Roll No.: 21001001001)</b>, 7th semester student of "
        "Bachelor of Technology in Computer Science &amp; Engineering of Hindu College of Engineering, Sonepat "
        "affiliated to DCRUST, Murthal, Sonepat (India) during the academic year 2026-27, in partial fulfillment "
        "of the requirements for the award of the degree. This Project has not formed the basis for the award of "
        "any other degree, diploma, fellowship or any other similar titles.",
        body_style
    ))
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "This Project has not formed the basis for the award of any other degree, diploma, fellowship, or any other similar titles.",
        body_style
    ))
    story.append(Spacer(1, 60))
    
    cert_table = Table([
        [Paragraph("<b>Place:</b> Sonepat<br/><b>Date:</b> 24-11-2026", body_style),
         Paragraph("___________________________<br/><b>Signature of the Guide</b><br/>Assistant Professor<br/>Department of CSE, HCE Sonepat", body_style)]
    story.append(Spacer(1, 80))
    cert_tbl = Table([
        [
            Paragraph("<b>Place:</b> Sonepat<br/><b>Date:</b> November, 2026", body_style),
            Paragraph("___________________________<br/><b>Signature of the Guide</b><br/>Assistant Professor<br/>Department of CSE, HCE Sonepat", body_style)
        ]
    ], colWidths=[200, 215])
    story.append(cert_table)
    
    cert_tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story.append(cert_tbl)
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # ANNEXURE-4: ACKNOWLEDGMENTS
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("<b>Annexure-4</b>", ParagraphStyle('Ann4', parent=body_style, fontName='Times-Italic', alignment=2)))
    # ── PAGE iii: ACKNOWLEDGMENTS (Annexure-4) ────────────────────────────────
    story.append(SectionMarker("toc", "ack", "Acknowledgments"))
    story.append(Paragraph("<b>Annexure-4</b>", ParagraphStyle("A4", parent=body_style, fontName="Times-Italic", alignment=2)))
    story.append(Paragraph("<b>ACKNOWLEDGMENTS</b>", chapter_title))
    story.append(Spacer(1, 15))
    story.append(Spacer(1, 14))
    story.append(Paragraph(
        "I am highly grateful to the <b>Director-Principal, Hindu College of Engineering, Sonepat</b> for providing this opportunity and infrastructural support to carry out this Project work.",
        "I am highly grateful to the <b>Director-Principal, Hindu College of Engineering, Sonepat</b> for providing "
        "this opportunity and institutional infrastructure to carry out this Project work.",
        body_style
    ))
    story.append(Paragraph(
        "The constant direction, academic inspiration, and encouragement received from <b>Dr. Ashu Bansal, Head of Department (CSE)</b> has been of immense help in shaping this analytical project and is acknowledged with humble thanks.",
        "The constant direction and inspiration received from <b>Dr. Ashu Bansal, HOD CSE</b> has been of great help "
        "in carrying out this Project work and is acknowledged with humble thanks.",
        body_style
    ))
    story.append(Paragraph(
        "I express my sincere gratitude for stimulating guidance, continuous encouragement, and close supervision to my project guide, <b>Assistant Professor, CSE</b>, whose critical feedback guided the machine learning and analytical architecture.",
        "I express my sincere gratitude for stimulating guidance, continuous encouragement and a great supervision "
        "to my project guide, <b>Assistant Professor, CSE</b>, whose technical mentorship shaped the analytical and "
        "machine learning pipeline of this platform.",
        body_style
    ))
    story.append(Paragraph(
        "I also acknowledge the copious help received from all other Faculty Members and technical Staff Members of the Department of Computer Science &amp; Engineering.",
        "I gratefully acknowledge the copious help received from all other Faculty Members and the Staff Members of CSE.",
        body_style
    ))
    story.append(Paragraph(
        "Finally, I am thankful to my family, peers, and all whosoever have contributed directly or indirectly to the completion of this project.",
        "Finally, I am thankful to all whosoever have contributed in this Project work in any sense.",
        body_style
    ))
    story.append(Spacer(1, 40))
    story.append(Paragraph("<b>ADITYA</b><br/>B.Tech CSE, 7th Sem", ParagraphStyle('SignP', parent=body_style, alignment=2)))
    
    story.append(Spacer(1, 48))
    story.append(Paragraph("<b>ADITYA</b><br/>B.Tech CSE, 7th Semester", ParagraphStyle("AckS", parent=body_style, alignment=2)))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # ANNEXURE-5: TABLE OF CONTENTS
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("<b>Annexure-5</b>", ParagraphStyle('Ann5', parent=body_style, fontName='Times-Italic', alignment=2)))
    # ── ANNEXURE-5: TABLE OF CONTENTS, LIST OF FIGURES, LIST OF TABLES ────────
    story.append(Paragraph("<b>Annexure-5</b>", ParagraphStyle("A5", parent=body_style, fontName="Times-Italic", alignment=2)))
    story.append(Paragraph("<b>TABLE OF CONTENTS</b>", chapter_title))
    story.append(Spacer(1, 10))
    
    toc_data = [
        [Paragraph("<b>Chapter / Section</b>", table_header_style), Paragraph("<b>Title / Topic</b>", table_header_style), Paragraph("<b>Page No.</b>", table_header_style)],
        [Paragraph("—", table_cell_style), Paragraph("<b>Title Page</b>", table_cell_style), Paragraph("i", table_cell_style)],
        [Paragraph("—", table_cell_style), Paragraph("<b>Declaration of the Student</b>", table_cell_style), Paragraph("ii", table_cell_style)],
        [Paragraph("—", table_cell_style), Paragraph("<b>Certificate by the Guide</b>", table_cell_style), Paragraph("iii", table_cell_style)],
        [Paragraph("—", table_cell_style), Paragraph("<b>Acknowledgments</b>", table_cell_style), Paragraph("iv", table_cell_style)],
        [Paragraph("<b>1.</b>", table_cell_style), Paragraph("<b>INTRODUCTION</b>", table_cell_style), Paragraph("1", table_cell_style)],
        [Paragraph("1.1", table_cell_style), Paragraph("Brief Introduction about Project &amp; Domain", table_cell_style), Paragraph("1", table_cell_style)],
        [Paragraph("1.2", table_cell_style), Paragraph("Project Objectives &amp; Scope", table_cell_style), Paragraph("2", table_cell_style)],
        [Paragraph("1.3", table_cell_style), Paragraph("Hardware Specifications", table_cell_style), Paragraph("3", table_cell_style)],
        [Paragraph("1.4", table_cell_style), Paragraph("Software Specifications", table_cell_style), Paragraph("3", table_cell_style)],
        [Paragraph("1.5", table_cell_style), Paragraph("Technology Stack &amp; Libraries Used", table_cell_style), Paragraph("4", table_cell_style)],
        [Paragraph("<b>2.</b>", table_cell_style), Paragraph("<b>SYSTEM ANALYSIS &amp; DESIGN</b>", table_cell_style), Paragraph("5", table_cell_style)],
        [Paragraph("2.1", table_cell_style), Paragraph("Problem Statement &amp; Research Gap", table_cell_style), Paragraph("5", table_cell_style)],
        [Paragraph("2.2", table_cell_style), Paragraph("Feasibility Study (Technical, Economic, Operational)", table_cell_style), Paragraph("6", table_cell_style)],
        [Paragraph("2.3", table_cell_style), Paragraph("Data Flow Diagrams (DFD Level 0, Level 1, Level 2)", table_cell_style), Paragraph("7", table_cell_style)],
        [Paragraph("2.4", table_cell_style), Paragraph("Entity Relationship Diagram (ERD) &amp; Database Schema", table_cell_style), Paragraph("9", table_cell_style)],
        [Paragraph("<b>3.</b>", table_cell_style), Paragraph("<b>METHODOLOGY &amp; ALGORITHM IMPLEMENTATION</b>", table_cell_style), Paragraph("11", table_cell_style)],
        [Paragraph("3.1", table_cell_style), Paragraph("Data Ingestion &amp; 14 Automated Data Quality Rules", table_cell_style), Paragraph("11", table_cell_style)],
        [Paragraph("3.2", table_cell_style), Paragraph("Vectorized Ratio Engine &amp; Multi-Period CAGR", table_cell_style), Paragraph("13", table_cell_style)],
        [Paragraph("3.3", table_cell_style), Paragraph("Capital Allocation 8-Pattern Classification Engine", table_cell_style), Paragraph("15", table_cell_style)],
        [Paragraph("3.4", table_cell_style), Paragraph("Unsupervised KMeans Clustering &amp; Archetype Discovery", table_cell_style), Paragraph("17", table_cell_style)],
        [Paragraph("3.5", table_cell_style), Paragraph("Forensic Cash Flow Quality &amp; Early-Warning Distress", table_cell_style), Paragraph("19", table_cell_style)],
        [Paragraph("<b>4.</b>", table_cell_style), Paragraph("<b>DASHBOARD ARCHITECTURE &amp; RESULTS</b>", table_cell_style), Paragraph("21", table_cell_style)],
        [Paragraph("4.1", table_cell_style), Paragraph("Multi-Page Streamlit Framework &amp; State Caching", table_cell_style), Paragraph("21", table_cell_style)],
        [Paragraph("4.2", table_cell_style), Paragraph("Screen Walkthrough &amp; Analytical Visualizations", table_cell_style), Paragraph("22", table_cell_style)],
        [Paragraph("4.3", table_cell_style), Paragraph("Automated ReportLab PDF Tearsheet Compiler", table_cell_style), Paragraph("25", table_cell_style)],
        [Paragraph("<b>5.</b>", table_cell_style), Paragraph("<b>TESTING, VALIDATION &amp; BENCHMARKS</b>", table_cell_style), Paragraph("27", table_cell_style)],
        [Paragraph("5.1", table_cell_style), Paragraph("Pytest Suite &amp; Automated Verification", table_cell_style), Paragraph("27", table_cell_style)],
        [Paragraph("5.2", table_cell_style), Paragraph("Data Lineage &amp; Validation Audit Trail", table_cell_style), Paragraph("28", table_cell_style)],
        [Paragraph("<b>6.</b>", table_cell_style), Paragraph("<b>CONCLUSION &amp; FUTURE SCOPE</b>", table_cell_style), Paragraph("29", table_cell_style)],
        [Paragraph("<b>7.</b>", table_cell_style), Paragraph("<b>REFERENCES &amp; BIBLIOGRAPHY</b>", table_cell_style), Paragraph("30", table_cell_style)],
    story.append(Spacer(1, 6))

    toc_entries = [
        ("—", "Title Page", "—", True),
        ("—", "Declaration of the Student", fmt_pg("toc", "declaration"), False),
        ("—", "Certificate by the Guide", fmt_pg("toc", "certificate"), False),
        ("—", "Acknowledgments", fmt_pg("toc", "ack"), False),
        ("1.", "INTRODUCTION", fmt_pg("toc", "ch1"), True),
        ("1.1", "Brief Introduction about Project", fmt_pg("toc", "1.1"), False),
        ("1.2", "Project Objectives", fmt_pg("toc", "1.2"), False),
        ("1.3", "Hardware Specifications", fmt_pg("toc", "1.3"), False),
        ("1.4", "Software Specifications", fmt_pg("toc", "1.4"), False),
        ("1.5", "Technology Used", fmt_pg("toc", "1.5"), False),
        ("2.", "SYSTEM ANALYSIS & DESIGN", fmt_pg("toc", "ch2"), True),
        ("2.1", "Problem Statement", fmt_pg("toc", "2.1"), False),
        ("2.2", "Feasibility Study", fmt_pg("toc", "2.2"), False),
        ("2.3", "Flowcharts / Data Flow Diagrams (DFDs)", fmt_pg("toc", "2.3"), False),
        ("2.4", "Entity Relationship Diagram (ERD) & Database Tables", fmt_pg("toc", "2.4"), False),
        ("3.", "IMPLEMENTATION & RESULTS / OUTPUTS", fmt_pg("toc", "ch3"), True),
        ("3.1", "Brief Introduction of Methodology / Algorithms Used", fmt_pg("toc", "3.1"), False),
        ("3.2", "Screen Shots & Analytical Outputs", fmt_pg("toc", "3.2"), False),
        ("4.", "TESTING, CONCLUSION & FUTURE SCOPE", fmt_pg("toc", "ch4"), True),
        ("4.1", "Testing & Performance Benchmarks", fmt_pg("toc", "4.1"), False),
        ("4.2", "Conclusion", fmt_pg("toc", "4.2"), False),
        ("4.3", "Limitations & Future Scope", fmt_pg("toc", "4.3"), False),
        ("5.", "REFERENCES", fmt_pg("toc", "ch5"), True),
    ]
    
    toc_table = Table(toc_data, colWidths=[65, 290, 60])
    toc_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ALIGN', (2, 0), (2, -1), 'CENTER'),
    toc_rows = [[Paragraph("<b>Sec.</b>", tbl_hdr), Paragraph("<b>Title / Chapter</b>", tbl_hdr), Paragraph("<b>Page No.</b>", tbl_hdr)]]
    for sec, ttl, pg, bold in toc_entries:
        s_txt = f"<b>{sec}</b>" if bold else sec
        t_txt = f"<b>{ttl}</b>" if bold else ttl
        p_txt = f"<b>{pg}</b>" if bold else pg
        toc_rows.append([Paragraph(s_txt, tbl_cell_c), Paragraph(t_txt, tbl_cell), Paragraph(p_txt, tbl_cell_c)])
    toc_tbl = Table(toc_rows, colWidths=[50, 300, 65], repeatRows=1)
    toc_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(toc_table)
    
    story.append(toc_tbl)
    story.append(PageBreak())

    # ── LIST OF FIGURES & LIST OF TABLES ──────────────────────────────────────
    story.append(Paragraph("<b>LIST OF FIGURES</b>", chapter_title))
    fig_list = [
        ("Figure 1.1", "Four-Tier Modular System Architecture", fmt_pg("fig", "fig1_1")),
        ("Figure 2.1", "Data Flow Diagram — Level 0 (Context Diagram)", fmt_pg("fig", "fig2_1")),
        ("Figure 2.2", "Data Flow Diagram — Level 1 (Subsystem Decomposition)", fmt_pg("fig", "fig2_2")),
        ("Figure 2.3", "Data Flow Diagram — Level 2 (ML & Forensic Pipeline)", fmt_pg("fig", "fig2_3")),
        ("Figure 2.4", "Entity-Relationship Diagram (ERD) of nifty100.db", fmt_pg("fig", "fig2_4")),
        ("Figure 3.1", "Unsupervised K-Means Clustering (k=5): ROCE vs 5-Yr Revenue CAGR", fmt_pg("fig", "fig3_1")),
        ("Figure 3.2", "Forensic Earnings Quality: CFO vs Net Profit (PAT)", fmt_pg("fig", "fig3_2")),
        ("Figure 3.3", "Capital Allocation Regimes & Sector-Wise Median ROCE", fmt_pg("fig", "fig3_3")),
        ("Figure 3.4", "Platform Landing Page & Live Locomotive Ticker", fmt_pg("fig", "fig3_4")),
        ("Figure 3.5", "Screen 01 — Executive Market Overview & Macro Benchmarks", fmt_pg("fig", "fig3_5")),
        ("Figure 3.6", "Screen 02 — Deep-Dive Enterprise Profile (ABB India Ltd)", fmt_pg("fig", "fig3_6")),
        ("Figure 3.7", "Screen 02 — Algorithmic Fundamental Insights (Pros & Cons)", fmt_pg("fig", "fig3_7")),
        ("Figure 3.8", "Screen 03 — Institutional Multi-Factor Stock Screener", fmt_pg("fig", "fig3_8")),
        ("Figure 3.9", "Screen 04 — Peer Group Benchmarking & Spider Radar", fmt_pg("fig", "fig3_9")),
        ("Figure 3.10", "Screen 06 — Industry Sector Bubble Concentration", fmt_pg("fig", "fig3_10")),
        ("Figure 3.11", "Screen 07 — Corporate Capital Allocation Hierarchy Treemap", fmt_pg("fig", "fig3_11")),
        ("Figure 3.12", "Screen 08 — Institutional Reports & ReportLab Tearsheet Engine", fmt_pg("fig", "fig3_12")),
        ("Figure 3.13", "Screen 09 — Unsupervised K-Means Clustering Dashboard", fmt_pg("fig", "fig3_13")),
        ("Figure 3.14", "Screen 09 — Forensic Cash Flow Quality & Accrual Risk View", fmt_pg("fig", "fig3_14")),
    ]
    lof_rows = [[Paragraph("<b>Figure No.</b>", tbl_hdr), Paragraph("<b>Title / Description</b>", tbl_hdr), Paragraph("<b>Page</b>", tbl_hdr)]]
    for fk, ft, fp in fig_list:
        lof_rows.append([Paragraph(fk, tbl_cell_c), Paragraph(ft, tbl_cell), Paragraph(fp, tbl_cell_c)])
    lof_tbl = Table(lof_rows, colWidths=[70, 295, 50], repeatRows=1)
    lof_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ]))
    story.append(lof_tbl)
    story.append(Spacer(1, 14))

    story.append(Paragraph("<b>LIST OF TABLES</b>", h1_style))
    tbl_list = [
        ("Table 1.1", "Software & Data Science Technology Stack", fmt_pg("tbl", "tbl1_1")),
        ("Table 2.1", "Core Relational Tables in nifty100.db Warehouse", fmt_pg("tbl", "tbl2_1")),
        ("Table 2.2", "Analytical & Machine Learning Output Tables", fmt_pg("tbl", "tbl2_2")),
        ("Table 3.1", "Fourteen Automated Data Quality (DQ) Validation Rules", fmt_pg("tbl", "tbl3_1")),
        ("Table 3.2", "Eight Behavioral Capital Allocation Regimes", fmt_pg("tbl", "tbl3_2")),
        ("Table 3.3", "Discovered K-Means Corporate Archetypes (k=5)", fmt_pg("tbl", "tbl3_3")),
        ("Table 4.1", "Automated Pytest Suite & Verification Coverage", fmt_pg("tbl", "tbl4_1")),
        ("Table 4.2", "Quantitative Efficiency & Latency Benchmarks", fmt_pg("tbl", "tbl4_2")),
    ]
    lot_rows = [[Paragraph("<b>Table No.</b>", tbl_hdr), Paragraph("<b>Title / Description</b>", tbl_hdr), Paragraph("<b>Page</b>", tbl_hdr)]]
    for tk, tt, tp in tbl_list:
        lot_rows.append([Paragraph(tk, tbl_cell_c), Paragraph(tt, tbl_cell), Paragraph(tp, tbl_cell_c)])
    lot_tbl = Table(lot_rows, colWidths=[70, 295, 50], repeatRows=1)
    lot_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ]))
    story.append(lot_tbl)
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # CHAPTER 1: INTRODUCTION
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("<b>CHAPTER 1</b>", ParagraphStyle('ChLabel', parent=h1_style, alignment=1, textColor=colors.HexColor('#2563EB'))))
    story.append(Paragraph("<b>INTRODUCTION</b>", chapter_title))
    story.append(Spacer(1, 10))
    
    story.append(SectionMarker("body_start", "body_start", ""))
    story.append(SectionMarker("toc", "ch1", "1. INTRODUCTION"))
    story.append(Paragraph("<b>CHAPTER 1<br/>INTRODUCTION</b>", chapter_title))

    story.append(SectionMarker("toc", "1.1", "1.1 Brief Introduction about Project"))
    story.append(Paragraph("<b>1.1 Brief Introduction about Project</b>", h1_style))
    story.append(Paragraph(
        "Financial fundamental analysis and equity valuation represent critical cornerstones of quantitative investing, corporate credit assessment, and equity research. In the Indian equity marketplace, the <b>Nifty 100 Index</b> represents the top 100 large-cap and upper mid-cap publicly listed corporations on the National Stock Exchange (NSE), accounting for over 70% of India's total market capitalization.",
        "Quantitative equity analysis and corporate fundamental auditing are foundational pillars of institutional "
        "asset management, credit risk evaluation, and capital allocation. Within Indian capital markets, the "
        "<b>Nifty 100 Index</b> represents the top large-capitalization enterprises listed on the National Stock "
        "Exchange (NSE), capturing more than 70% of India's free-float market capitalization across eleven broad "
        "macroeconomic sectors including Financials, Information Technology, Energy, Industrials, Consumer Staples, "
        "and Healthcare.",
        body_style
    ))
    story.append(Paragraph(
        "Historically, equity analysis across a broad corporate universe has been a manual, fragmented, and time-intensive endeavor. Investment analysts typically spend between 3 to 5 hours per company reviewing annual filings, cleaning non-standardized accounting line items, calculating financial ratios, cross-referencing peer benchmarks, and assessing earnings quality. For an institutional universe of 92 major enterprises, this process consumes over <b>360 man-hours per screening cycle</b>.",
        "Performing deep longitudinal due diligence across a universe of 92+ enterprises over a 10-year accounting "
        "horizon manually is extraordinarily slow and error-prone. An investment analyst reviewing Balance Sheets, "
        "Profit &amp; Loss statements, Cash Flow schedules, and valuation multiples across multiple Excel workbooks "
        "typically spends 3 to 5 hours per company. Across an entire Nifty 100 cohort, a single quarterly review "
        "cycle requires over 360 hours of repetitive data reconciliation, leaving high risk of formula errors, "
        "division-by-zero failures, and inconsistent accounting definitions.",
        body_style
    ))
    story.append(Paragraph(
        "The <b>Nifty 100 Financial Intelligence Platform</b> is an automated, production-grade Data Science system designed to ingest, normalize, analyze, and visualize 10+ years of longitudinal financial data across 92 companies. The system combines modern data engineering (ETL pipelines, 14 automated Data Quality rules), quantitative financial algorithms (20+ financial ratios, multi-period CAGR), unsupervised machine learning (KMeans clustering for company archetypes), and forensic accounting (operating cash flow conversion vs accrual risk detection). The entire platform is deployed via a high-performance, interactive Streamlit dashboard.",
        "The <b>Nifty 100 Financial Intelligence Platform</b> is an end-to-end automated Data Science and Analytics "
        "system built to eliminate these bottlenecks. The system unifies raw corporate financial filings into a "
        "normalized relational SQLite data warehouse (<b>data/nifty100.db</b>), enforces 14 automated Data Quality "
        "(DQ) rules, computes over 20 vectorized profitability, solvency, and efficiency ratios alongside 3-year, "
        "5-year, and 10-year Compound Annual Growth Rates (CAGR), classifies capital allocation behavior across "
        "8 strategic regimes, applies unsupervised <b>K-Means clustering (k=5)</b> to discover corporate archetypes, "
        "conducts forensic operating-cash-flow audits to flag accrual anomalies, and renders all insights through "
        "an interactive 9-screen Streamlit executive dashboard with on-demand ReportLab PDF tearsheet generation.",
        body_style
    ))
    

    add_figure(
        "fig1_1",
        "fig_1_1_system_architecture.png",
        "Figure 1.1: Four-Tier Modular System Architecture of the Nifty 100 Financial Intelligence Platform.",
        max_h=245,
    )

    story.append(Paragraph(
        "As illustrated in <b>Figure 1.1</b>, the platform is strictly decoupled into four modular layers: "
        "(1) Data Ingestion and Normalization, (2) Validation &amp; Relational SQLite Warehousing, "
        "(3) Quantitative Ratio, Machine Learning &amp; Forensic Computation, and (4) Interactive Web Presentation "
        "and Institutional PDF Reporting.",
        body_style
    ))

    story.append(SectionMarker("toc", "1.2", "1.2 Project Objectives"))
    story.append(Paragraph("<b>1.2 Project Objectives</b>", h1_style))
    story.append(Paragraph("The key architectural and functional objectives of this project are:", body_style))
    story.append(Paragraph("• <b>Automated Data Pipeline:</b> Build an automated ETL ingestion pipeline to ingest multi-sheet financial Excel files into a relational SQLite data warehouse.", bullet_style))
    story.append(Paragraph("• <b>Rigorous Data Quality:</b> Formulate and enforce 14 automated Data Quality (DQ) validation rules with audit trails and sector-median imputation for missing values.", bullet_style))
    story.append(Paragraph("• <b>Vectorized Analytics Engine:</b> Implement vectorized calculation of 20+ profitability, leverage, liquidity, and cash flow ratios with 3, 5, and 10-year CAGR metrics.", bullet_style))
    story.append(Paragraph("• <b>Behavioral Capital Allocation:</b> Classify corporate cash reinvestment behavior across 8 distinct patterns (Growth Reinvestor, Dividend King, Deleverager, etc.).", bullet_style))
    story.append(Paragraph("• <b>Unsupervised ML Clustering:</b> Discover hidden corporate archetypes using KMeans clustering (k=5) with StandardScaler feature normalization.", bullet_style))
    story.append(Paragraph("• <b>Forensic Solvency &amp; Early-Warning:</b> Detect accrual risk and financial distress when companies burn operating cash while relying on external debt/equity financing.", bullet_style))
    story.append(Paragraph("• <b>Interactive Executive UI:</b> Deliver a responsive 9-screen analytical dashboard with interactive Plotly visualizations and 1-click PDF tearsheet generation.", bullet_style))
    story.append(Paragraph("The primary engineering and analytical objectives accomplished in this minor project are:", body_style))
    objectives = [
        "<b>Automated Multi-Source ETL Pipeline:</b> Design a deterministic ingestion pipeline capable of normalizing irregular Excel financial workbooks and mapping ticker symbols across 92 Nifty 100 enterprises and 10+ fiscal years.",
        "<b>Automated Data Quality Governance:</b> Implement 14 deterministic Data Quality rules covering balance sheet identity checks, cash flow reconciliation, duplicate guards, and sector-median imputation.",
        "<b>Vectorized Financial Ratio &amp; Growth Engine:</b> Compute 20+ institutional metrics (ROCE, ROE, Operating Margin, Net Margin, Debt-to-Equity, Interest Coverage, Free Cash Flow) and 3/5/10-year CAGRs with zero-division safeguards.",
        "<b>Behavioral Capital Allocation Taxonomy:</b> Classify corporate cash deployment across Operating (CFO), Investing (CFI), and Financing (CFF) streams into 8 interpretable allocation regimes and track multi-year strategic shifts.",
        "<b>Unsupervised Machine Learning Archetypes:</b> Standardize multi-dimensional fundamental features via Z-score scaling and train a K-Means clustering model (k=5) to discover structural enterprise cohorts.",
        "<b>Forensic Earnings &amp; Distress Intelligence:</b> Cross-examine cash conversion against reported net profit to isolate accrual-risk companies and issue early-warning distress alerts when negative CFO coincides with debt-financed cash inflows.",
        "<b>Executive Multi-Screen Dashboard &amp; Tearsheets:</b> Deliver a modern, animated 9-screen Streamlit interface paired with automated 2-page ReportLab executive PDF tearsheets for every company.",
    ]
    for obj in objectives:
        story.append(Paragraph(f"• {obj}", bullet_style))

    story.append(SectionMarker("toc", "1.3", "1.3 Hardware Specifications"))
    story.append(Paragraph("<b>1.3 Hardware Specifications</b>", h1_style))
    story.append(Paragraph("The platform is engineered to operate efficiently on standard commodity hardware:", body_style))
    story.append(Paragraph("• <b>Processor:</b> Intel Core i5 / AMD Ryzen 5 or higher (minimum 4 cores, 2.4 GHz).", bullet_style))
    story.append(Paragraph("• <b>RAM:</b> Minimum 8 GB (16 GB recommended for batch vector calculations and in-memory caching).", bullet_style))
    story.append(Paragraph("• <b>Storage:</b> Minimum 2 GB free disk space (fast SSD storage recommended for SQLite I/O).", bullet_style))
    story.append(Paragraph("• <b>Display Resolution:</b> 1920 × 1080 (Full HD) recommended for multi-tile dashboard view.", bullet_style))
    story.append(Paragraph(
        "Because the platform relies on vectorized NumPy/Pandas matrix arithmetic and embedded SQLite indexing, "
        "it operates comfortably on standard university laboratory and personal workstations:",
        body_style
    ))
    for hw in [
        "<b>Processor:</b> Intel Core i5 (10th Gen or newer) / AMD Ryzen 5 or equivalent multi-core x86-64 CPU (2.4 GHz+).",
        "<b>Primary Memory (RAM):</b> Minimum 8 GB DDR4 (16 GB recommended when running concurrent batch PDF tearsheet generation and browser rendering).",
        "<b>Secondary Storage:</b> Minimum 2 GB free SSD storage to host the Python virtual environment, SQLite warehouse (data/nifty100.db), and 92 generated PDF tearsheets.",
        "<b>Display:</b> 1920 × 1080 (Full HD) or higher resolution display for unobstructed multi-column KPI strips and Plotly visualizations.",
    ]:
        story.append(Paragraph(f"• {hw}", bullet_style))

    story.append(SectionMarker("toc", "1.4", "1.4 Software Specifications"))
    story.append(Paragraph("<b>1.4 Software Specifications</b>", h1_style))
    story.append(Paragraph("• <b>Operating System:</b> Windows 10/11 (64-bit), Ubuntu Linux 22.04 LTS, or macOS Sonoma.", bullet_style))
    story.append(Paragraph("• <b>Python Runtime:</b> Python 3.10 to Python 3.13 (64-bit).", bullet_style))
    story.append(Paragraph("• <b>Web Browser:</b> Google Chrome, Mozilla Firefox, or Microsoft Edge (modern Chromium engine).", bullet_style))
    story.append(Paragraph("• <b>Database Management System:</b> SQLite 3.40+ (ACID compliant local relational engine).", bullet_style))
    for sw in [
        "<b>Operating System:</b> Microsoft Windows 10/11 (64-bit), Ubuntu Linux 22.04+, or macOS 13+.",
        "<b>Runtime Environment:</b> Python 3.13 (64-bit) isolated inside a dedicated project virtual environment (.venv).",
        "<b>Relational Database Engine:</b> SQLite 3 (embedded serverless ACID-compliant SQL engine).",
        "<b>Client Web Browser:</b> Google Chrome, Microsoft Edge, or Mozilla Firefox supporting HTML5, CSS3 animations, and WebSockets.",
    ]:
        story.append(Paragraph(f"• {sw}", bullet_style))

    story.append(Paragraph("<b>1.5 Technology Stack &amp; Tools Used</b>", h1_style))
    story.append(Paragraph("The technology stack comprises industry-standard open-source libraries:", body_style))
    
    tech_data = [
        [Paragraph("<b>Component / Layer</b>", table_header_style), Paragraph("<b>Technology / Tool</b>", table_header_style), Paragraph("<b>Function / Purpose in Project</b>", table_header_style)],
        [Paragraph("Core Programming", table_cell_style), Paragraph("Python 3.13", table_cell_style), Paragraph("Core algorithmic and data processing language", table_cell_style)],
        [Paragraph("Data Storage &amp; SQL", table_cell_style), Paragraph("SQLite 3", table_cell_style), Paragraph("Embedded relational data warehouse (ACID compliant)", table_cell_style)],
        [Paragraph("Data Processing", table_cell_style), Paragraph("Pandas &amp; NumPy", table_cell_style), Paragraph("Vectorized matrix calculations and ratio computation", table_cell_style)],
        [Paragraph("Machine Learning", table_cell_style), Paragraph("Scikit-Learn", table_cell_style), Paragraph("StandardScaler, KMeans clustering, centroid metrics", table_cell_style)],
        [Paragraph("Interactive Dashboard", table_cell_style), Paragraph("Streamlit 1.58", table_cell_style), Paragraph("Reactive web UI framework with @st.cache_data", table_cell_style)],
        [Paragraph("Data Visualization", table_cell_style), Paragraph("Plotly Express &amp; Graph Objects", table_cell_style), Paragraph("Dynamic radar charts, treemaps, bubble charts", table_cell_style)],
        [Paragraph("Report Generation", table_cell_style), Paragraph("ReportLab 5.0", table_cell_style), Paragraph("Automated 2-page executive PDF tearsheet compiler", table_cell_style)],
        [Paragraph("Testing &amp; Quality", table_cell_style), Paragraph("Pytest 9.1", table_cell_style), Paragraph("Automated unit and integration testing suite", table_cell_style)],
    story.append(SectionMarker("toc", "1.5", "1.5 Technology Used"))
    story.append(Paragraph("<b>1.5 Technology Used</b>", h1_style))
    story.append(Paragraph(
        "A brief overview of the core open-source frameworks and scientific libraries integrated into the platform is summarized in <b>Table 1.1</b>.",
        body_style
    ))

    t1_rows = [
        [Paragraph("<b>Layer</b>", tbl_hdr), Paragraph("<b>Technology</b>", tbl_hdr), Paragraph("<b>Role in Project</b>", tbl_hdr)],
        [Paragraph("Core Language", tbl_cell), Paragraph("Python 3.13", tbl_cell), Paragraph("End-to-end orchestration of ETL, analytics, ML, and UI", tbl_cell)],
        [Paragraph("Data Warehouse", tbl_cell), Paragraph("SQLite 3", tbl_cell), Paragraph("Normalized 14-table local relational store (1,055+ ratio rows)", tbl_cell)],
        [Paragraph("Vector Processing", tbl_cell), Paragraph("Pandas 3.0 &amp; NumPy", tbl_cell), Paragraph("Vectorized financial ratio and multi-year CAGR computations", tbl_cell)],
        [Paragraph("Machine Learning", tbl_cell), Paragraph("Scikit-Learn 1.9", tbl_cell), Paragraph("StandardScaler preprocessing, KMeans (k=5), Euclidean centroids", tbl_cell)],
        [Paragraph("Web Framework", tbl_cell), Paragraph("Streamlit 1.58", tbl_cell), Paragraph("9-screen reactive dashboard with @st.cache_data caching", tbl_cell)],
        [Paragraph("Visual Analytics", tbl_cell), Paragraph("Plotly 6.8 &amp; Matplotlib", tbl_cell), Paragraph("Interactive radar, bubble, treemap, scatter, and static diagrams", tbl_cell)],
        [Paragraph("PDF Engine", tbl_cell), Paragraph("ReportLab 5.0", tbl_cell), Paragraph("Programmatic 2-page company tearsheets and project reports", tbl_cell)],
        [Paragraph("Verification", tbl_cell), Paragraph("Pytest 9.1", tbl_cell), Paragraph("Automated regression testing across ETL, DQ, KPI, and screener", tbl_cell)],
    ]
    tech_table = Table(tech_data, colWidths=[100, 115, 200])
    tech_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(tech_table)
    
    styled_table("tbl1_1", "Table 1.1: Software & Data Science Technology Stack", t1_rows, [95, 115, 205])
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # CHAPTER 2: SYSTEM ANALYSIS & DESIGN
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("<b>CHAPTER 2</b>", ParagraphStyle('ChLabel2', parent=h1_style, alignment=1, textColor=colors.HexColor('#2563EB'))))
    story.append(Paragraph("<b>SYSTEM ANALYSIS &amp; DESIGN</b>", chapter_title))
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("<b>2.1 Problem Statement &amp; Scope</b>", h1_style))
    story.append(SectionMarker("toc", "ch2", "2. SYSTEM ANALYSIS & DESIGN"))
    story.append(Paragraph("<b>CHAPTER 2<br/>SYSTEM ANALYSIS &amp; DESIGN</b>", chapter_title))

    story.append(SectionMarker("toc", "2.1", "2.1 Problem Statement"))
    story.append(Paragraph("<b>2.1 Problem Statement</b>", h1_style))
    story.append(Paragraph(
        "Financial data for Indian listed enterprises is distributed across non-standardized financial statements with differing accounting nomenclature, missing historical values, and divergent fiscal year-ends. Analysts face significant bottlenecks:",
        "Financial statements published by Indian corporations exhibit substantial structural heterogeneity across "
        "industries. Banking and Non-Banking Financial Companies (NBFCs) follow specialized Reserve Bank of India "
        "(RBI) reporting formats where customer deposits and loan disbursements dominate Cash Flow from Operations, "
        "whereas manufacturing, pharmaceutical, and IT services firms follow standard Ind-AS Schedule III layouts. "
        "Conventional spreadsheet screening tools suffer from four critical limitations:",
        body_style
    ))
    story.append(Paragraph("• <b>Inconsistent Nomenclature:</b> Sales vs Revenue from Operations, Operating Profit vs EBITDA, PAT vs Net Income.", bullet_style))
    story.append(Paragraph("• <b>Data Gaps &amp; Outliers:</b> Newly listed companies lack 10-year historical series, while division-by-zero errors occur in debt-free entities.", bullet_style))
    story.append(Paragraph("• <b>Lack of Objective Forensic Scoring:</b> Traditional screens focus purely on P/E or revenue growth, failing to flag accrual-driven earnings or cash burn financed by unsustainable debt issuance.", bullet_style))
    story.append(Paragraph("The platform resolves these bottlenecks by establishing an automated, validated data lineage and unified analytical pipeline.", body_style))
    for prob in [
        "<b>Accounting Nomenclature Drift:</b> Raw filings vary across tickers—revenue appears interchangeably as Sales, Revenue from Operations, or Interest Earned, preventing automated cross-sector comparison without normalization.",
        "<b>Missing Historical Intervals &amp; Zero-Denominator Crashes:</b> Newly listed Nifty 100 entrants lack 10 full years of records, and zero-debt firms trigger division-by-zero exceptions when computing Debt-to-Equity or Interest Coverage.",
        "<b>False Positive Screening of Paper Profits:</b> Standard equity screeners rank companies solely on Net Profit growth or P/E multiples, overlooking dangerous accrual anomalies where companies report accounting profits while suffering negative Operating Cash Flow.",
        "<b>Static Non-Comparable Peer Output:</b> Analysts lack a unified framework that normalizes disparate metrics (ROCE %, Margins %, Leverage ×, Solvency ×) onto a bounded 0–100 percentile scale for instant peer comparison.",
    ]:
        story.append(Paragraph(f"• {prob}", bullet_style))

    story.append(SectionMarker("toc", "2.2", "2.2 Feasibility Study"))
    story.append(Paragraph("<b>2.2 Feasibility Study</b>", h1_style))
    story.append(Paragraph("A comprehensive feasibility analysis was conducted across three primary dimensions:", body_style))
    story.append(Paragraph("• <b>Technical Feasibility:</b> Python provides a rich scientific ecosystem (Pandas, Scikit-Learn, Plotly). SQLite provides a zero-configuration, robust SQL engine capable of handling 1,100+ records in microseconds without requiring a dedicated database server daemon.", bullet_style))
    story.append(Paragraph("• <b>Economic Feasibility:</b> Built 100% on open-source, non-proprietary frameworks, eliminating costly Bloomberg/Refinitiv enterprise licensing fees.", bullet_style))
    story.append(Paragraph("• <b>Operational Feasibility:</b> Streamlit's reactive web architecture requires zero client-side installation. Analysts can run the platform locally or access it through any browser interface.", bullet_style))
    story.append(Paragraph(
        "Prior to architectural commitment, feasibility was evaluated across technical, economic, and operational dimensions:",
        body_style
    ))
    story.append(Paragraph("<b>Technical Feasibility:</b> Python's mature scientific stack (Pandas, NumPy, Scikit-Learn, Plotly) natively supports vectorized matrix computation over 1,100+ historical statements in milliseconds. SQLite provides deterministic transactional persistence in a portable single-file warehouse without external database daemon overhead.", body_style))
    story.append(Paragraph("<b>Economic Feasibility:</b> Enterprise terminal subscriptions (such as Bloomberg Terminal or Capital IQ) cost upwards of ₹15–20 Lakhs per seat annually. This platform achieves institutional-grade screening, peer percentiles, and PDF tearsheets using 100% open-source software at zero licensing cost.", body_style))
    story.append(Paragraph("<b>Operational Feasibility:</b> Equipped with an automated launcher (launch_dashboard.py) that detects the project virtual environment and verifies database integrity automatically, any analyst or examiner can launch and operate all 9 analytical screens via a standard web browser with zero prior training.", body_style))

    story.append(SectionMarker("toc", "2.3", "2.3 Flowcharts / Data Flow Diagrams (DFDs)"))
    story.append(Paragraph("<b>2.3 Data Flow Diagrams (DFDs)</b>", h1_style))
    story.append(Paragraph("The data flow architecture is structured hierarchically across three operational tiers:", body_style))
    
    story.append(Paragraph("<b>Level 0 DFD (Context Level):</b>", h2_style))
    story.append(Paragraph(
        "[Source Excel Filings / Market Data] ──▶ ( 0.0 Nifty 100 Financial Intelligence System ) ──▶ [Interactive Dashboard / PDF Tearsheets / REST API]",
        code_style
        "The movement and transformation of financial data from raw corporate filings to executive intelligence "
        "is modeled across three progressive levels of Data Flow Diagrams (DFDs): Level 0 (Context), Level 1 "
        "(Subsystem Decomposition), and Level 2 (Machine Learning &amp; Forensic Pipeline).",
        body_style
    ))
    
    story.append(Paragraph("<b>Level 1 DFD (Subsystem Decomposition):</b>", h2_style))

    add_figure(
        "fig2_1",
        "fig_2_1_dfd_level0.png",
        "Figure 2.1: Data Flow Diagram — Level 0 (Context Diagram).",
        max_h=200,
    )
    story.append(Paragraph(
        "1.0 Data Ingestion & Normalization ──▶ 2.0 14 DQ Rules Validation ──▶ 3.0 Ratio & Scoring Engine<br/>"
        "──▶ 4.0 Machine Learning Archetypes ──▶ 5.0 Forensic Solvency Audit ──▶ 6.0 Streamlit UI & Reports",
        code_style
        "<b>Level 0 Analysis:</b> As depicted in <b>Figure 2.1</b>, external data providers (Corporate Financial Filings "
        "and NSE Market &amp; Sector Registry) feed unstandardized statements into the central <i>0.0 Nifty 100 Financial "
        "Intelligence Platform</i>, which delivers curated interactive visualizations, quantitative screens, ML cluster "
        "assignments, and 2-page PDF tearsheets to Analysts, Examiners, and Investment Committees.",
        body_style
    ))

    story.append(Paragraph("<b>Level 2 DFD (Analytics & ML Pipeline):</b>", h2_style))
    add_figure(
        "fig2_2",
        "fig_2_2_dfd_level1.png",
        "Figure 2.2: Data Flow Diagram — Level 1 (Subsystem Decomposition).",
        max_h=235,
    )
    story.append(Paragraph(
        "• <b>Process 3.1:</b> Ingest Balance Sheet & P&L ──▶ Calculate Operating Profit, EBIT, Net Margin.<br/>"
        "• <b>Process 3.2:</b> Compute Compound Annual Growth Rates (3yr, 5yr, 10yr CAGR).<br/>"
        "• <b>Process 4.1:</b> Extract feature matrix [ROCE, D/E, CAGR, OPM, FCF] ──▶ Apply StandardScaler.<br/>"
        "• <b>Process 4.2:</b> Execute KMeans (k=5) ──▶ Compute Euclidean centroid distances ──▶ Assign Archetype label.<br/>"
        "• <b>Process 5.1:</b> Compare CFO vs PAT ──▶ Flag Accrual Risk or Cash-Backed.<br/>"
        "• <b>Process 5.2:</b> Evaluate (CFO < 0 AND CFF > 0) ──▶ Trigger Financial Distress Alert.",
        code_style
        "<b>Level 1 Analysis:</b> <b>Figure 2.2</b> decomposes the central system into six cooperating subsystems: "
        "(1.0) Data Ingestion &amp; Normalization, (2.0) 14-Rule Data Quality Validation, (3.0) Vectorized Ratio &amp; "
        "CAGR Engine, (4.0) Unsupervised ML &amp; Peer Percentiles, (5.0) Forensic Solvency &amp; Capital Allocation, "
        "and (6.0) Streamlit UI &amp; ReportLab Tearsheet Compilation, all anchored around Data Store D1 (nifty100.db).",
        body_style
    ))

    story.append(Paragraph("<b>2.4 Entity-Relationship Diagram (ERD) &amp; Schema Design</b>", h1_style))
    add_figure(
        "fig2_3",
        "fig_2_3_dfd_level2.png",
        "Figure 2.3: Data Flow Diagram — Level 2 (Machine Learning & Forensic Analytics Pipeline).",
        max_h=215,
    )
    story.append(Paragraph(
        "The relational SQLite data warehouse (`data/nifty100.db`) is structured around a centralized company registry with foreign-key referential integrity:",
        "<b>Level 2 Analysis:</b> <b>Figure 2.3</b> zooms into Subsystems 4.0 and 5.0, illustrating how raw "
        "ratios undergo sector-median imputation and Z-score scaling before K-Means centroid assignment (Processes 4.1–4.4), "
        "running in parallel with cash-flow accrual parity auditing and early-warning distress detection (Processes 5.1–5.4).",
        body_style
    ))
    
    schema_data = [
        [Paragraph("<b>Table Name</b>", table_header_style), Paragraph("<b>Primary Key</b>", table_header_style), Paragraph("<b>Foreign Key</b>", table_header_style), Paragraph("<b>Key Attributes / Metrics Stored</b>", table_header_style)],
        [Paragraph("`companies`", table_cell_style), Paragraph("`id` (Ticker)", table_cell_style), Paragraph("—", table_cell_style), Paragraph("company_name, about_company, bse_code", table_cell_style)],
        [Paragraph("`sectors`", table_cell_style), Paragraph("`company_id`", table_cell_style), Paragraph("`companies.id`", table_cell_style), Paragraph("broad_sector (11), sub_sector (32)", table_cell_style)],
        [Paragraph("`financial_ratios`", table_cell_style), Paragraph("`company_id, year`", table_cell_style), Paragraph("`companies.id`", table_cell_style), Paragraph("roce, roe, npm, de, icr, cagr, fcf, composite_score", table_cell_style)],
        [Paragraph("`market_cap`", table_cell_style), Paragraph("`company_id, year`", table_cell_style), Paragraph("`companies.id`", table_cell_style), Paragraph("market_cap_crore, pe_ratio, pb_ratio, div_yield", table_cell_style)],
        [Paragraph("`cashflow`", table_cell_style), Paragraph("`company_id, year`", table_cell_style), Paragraph("`companies.id`", table_cell_style), Paragraph("cfo, cfi, cff, net_cashflow", table_cell_style)],
        [Paragraph("`cluster_labels`", table_cell_style), Paragraph("`company_id`", table_cell_style), Paragraph("`companies.id`", table_cell_style), Paragraph("cluster_id, cluster_name, distance_from_centroid", table_cell_style)],
        [Paragraph("`cashflow_intelligence`", table_cell_style), Paragraph("`company_id, year`", table_cell_style), Paragraph("`companies.id`", table_cell_style), Paragraph("cfo_quality_label, capex_intensity, distress_signal", table_cell_style)],
        [Paragraph("`distress_alerts`", table_cell_style), Paragraph("`company_id, year`", table_cell_style), Paragraph("`companies.id`", table_cell_style), Paragraph("severity, cfo_cr, cff_cr, net_profit_cr, note", table_cell_style)],

    story.append(SectionMarker("toc", "2.4", "2.4 Entity Relationship Diagram (ERD) & Database Tables"))
    story.append(Paragraph("<b>2.4 Entity Relationship Diagram (ERD) &amp; Database Tables</b>", h1_style))
    story.append(Paragraph(
        "The analytical warehouse (<b>data/nifty100.db</b>) is normalized around the master <b>companies</b> entity, "
        "enforcing referential consistency across raw accounting schedules, computed financial ratios, peer group "
        "cohorts, and machine learning outputs. The complete schema topology is presented in <b>Figure 2.4</b>.",
        body_style
    ))

    add_figure(
        "fig2_4",
        "fig_2_4_erd.png",
        "Figure 2.4: Entity-Relationship Diagram (ERD) of the Relational SQLite Warehouse (nifty100.db).",
        max_h=260,
    )

    story.append(Paragraph(
        "Every enterprise is uniquely keyed by its uppercase NSE ticker symbol (such as <i>TCS</i>, <i>RELIANCE</i>, "
        "<i>ABB</i>, or <i>HDFCBANK</i>). Historical time-series tables employ composite keys of <i>(company_id, year)</i> "
        "normalized to ISO fiscal year-end strings (e.g., 2024-03). <b>Table 2.1</b> and <b>Table 2.2</b> document the "
        "core relational and machine learning tables persisted in the database.",
        body_style
    ))

    t21_rows = [
        [Paragraph("<b>Table Name</b>", tbl_hdr), Paragraph("<b>Primary Key</b>", tbl_hdr), Paragraph("<b>Rows</b>", tbl_hdr), Paragraph("<b>Stored Attributes &amp; Financial Coverage</b>", tbl_hdr)],
        [Paragraph("companies", tbl_cell), Paragraph("id", tbl_cell), Paragraph("92", tbl_cell_c), Paragraph("company_name, about_company, face_value, website, nse_profile", tbl_cell)],
        [Paragraph("sectors", tbl_cell), Paragraph("company_id", tbl_cell), Paragraph("92", tbl_cell_c), Paragraph("broad_sector (11 verticals), sub_sector (32 industries), index_weight_pct", tbl_cell)],
        [Paragraph("profitandloss", tbl_cell), Paragraph("company_id, year", tbl_cell), Paragraph("1,055+", tbl_cell_c), Paragraph("sales, expenses, operating_profit, opm_pct, other_income, net_profit, eps", tbl_cell)],
        [Paragraph("balancesheet", tbl_cell), Paragraph("company_id, year", tbl_cell), Paragraph("1,100+", tbl_cell_c), Paragraph("equity_capital, reserves, borrowings, other_liabilities, fixed_assets, total_assets", tbl_cell)],
        [Paragraph("cashflow", tbl_cell), Paragraph("company_id, year", tbl_cell), Paragraph("1,055+", tbl_cell_c), Paragraph("cash_from_operating_activity, cash_from_investing_activity, cash_from_financing_activity", tbl_cell)],
        [Paragraph("market_cap", tbl_cell), Paragraph("company_id, year", tbl_cell), Paragraph("550+", tbl_cell_c), Paragraph("market_cap_crore, pe_ratio, pb_ratio, ev_ebitda, dividend_yield_pct", tbl_cell)],
        [Paragraph("documents", tbl_cell), Paragraph("company_id, Year", tbl_cell), Paragraph("1,400+", tbl_cell_c), Paragraph("Verified BSE corporate annual report URLs across fiscal years", tbl_cell)],
    ]
    schema_table = Table(schema_data, colWidths=[90, 85, 80, 160])
    schema_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(schema_table)
    
    styled_table("tbl2_1", "Table 2.1: Core Financial & Master Database Tables in nifty100.db", t21_rows, [85, 85, 45, 200])

    t22_rows = [
        [Paragraph("<b>Table Name</b>", tbl_hdr), Paragraph("<b>Primary Key</b>", tbl_hdr), Paragraph("<b>Rows</b>", tbl_hdr), Paragraph("<b>Analytical / ML Fields Stored</b>", tbl_hdr)],
        [Paragraph("financial_ratios", tbl_cell), Paragraph("company_id, year", tbl_cell), Paragraph("1,055", tbl_cell_c), Paragraph("48 columns: roce_pct, roe_pct, npm_pct, de, icr, fcf_cr, cagr_3/5/10yr, quality_score", tbl_cell)],
        [Paragraph("peer_percentiles", tbl_cell), Paragraph("company_id", tbl_cell), Paragraph("91", tbl_cell_c), Paragraph("Wide-format cohort ranks (0-100) across 11 peer groups and 30 metric columns", tbl_cell)],
        [Paragraph("cluster_labels", tbl_cell), Paragraph("company_id", tbl_cell), Paragraph("91", tbl_cell_c), Paragraph("KMeans cluster_id (0..4), cluster_name, Euclidean distance_from_centroid", tbl_cell)],
        [Paragraph("cashflow_intelligence", tbl_cell), Paragraph("company_id", tbl_cell), Paragraph("91", tbl_cell_c), Paragraph("cfo_quality_label, capex_intensity_label, distress_signal, deleveraging", tbl_cell)],
        [Paragraph("capital_allocation", tbl_cell), Paragraph("company_id, year", tbl_cell), Paragraph("1,041", tbl_cell_c), Paragraph("cfo_sign, cfi_sign, cff_sign, pattern_label across 8 allocation regimes", tbl_cell)],
        [Paragraph("pattern_changes", tbl_cell), Paragraph("company_id, from_year", tbl_cell), Paragraph("333", tbl_cell_c), Paragraph("Longitudinal strategic allocation regime shifts (from_pattern -> to_pattern)", tbl_cell)],
        [Paragraph("distress_alerts", tbl_cell), Paragraph("company_id, year", tbl_cell), Paragraph("138", tbl_cell_c), Paragraph("Historical early-warning distress alerts triggered by CFO < 0 and CFF > 0", tbl_cell)],
        [Paragraph("pros_cons_generated", tbl_cell), Paragraph("company_id, rule_id", tbl_cell), Paragraph("633", tbl_cell_c), Paragraph("Algorithmic PRO / CON insights with rule text and confidence_pct (62% - 85%)", tbl_cell)],
    ]
    styled_table("tbl2_2", "Table 2.2: Analytical, Peer & Machine Learning Output Tables", t22_rows, [95, 85, 45, 190])
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # CHAPTER 3: METHODOLOGY & ALGORITHM IMPLEMENTATION
    # CHAPTER 3: IMPLEMENTATION & RESULTS / OUTPUTS
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("<b>CHAPTER 3</b>", ParagraphStyle('ChLabel3', parent=h1_style, alignment=1, textColor=colors.HexColor('#2563EB'))))
    story.append(Paragraph("<b>METHODOLOGY &amp; ALGORITHM IMPLEMENTATION</b>", chapter_title))
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("<b>3.1 Automated ETL Pipeline &amp; 14 Data Quality Rules</b>", h1_style))
    story.append(SectionMarker("toc", "ch3", "3. IMPLEMENTATION & RESULTS / OUTPUTS"))
    story.append(Paragraph("<b>CHAPTER 3<br/>IMPLEMENTATION &amp; RESULTS / OUTPUTS</b>", chapter_title))

    story.append(SectionMarker("toc", "3.1", "3.1 Brief Introduction of Methodology / Algorithms Used"))
    story.append(Paragraph("<b>3.1 Methodology &amp; Algorithmic Pipeline</b>", h1_style))
    story.append(Paragraph(
        "Data integrity is the bedrock of quantitative modeling. The ETL engine ingests multi-sheet raw Excel workbooks, standardizes column headers using regular expressions, normalizes fiscal years to ISO-formatted strings (`YYYY-03`), and validates records across <b>14 automated Data Quality rules</b>:",
        "The implementation transforms raw accounting ledgers into institutional analytics through five deterministic "
        "and machine learning stages. In compliance with academic project reporting specifications, this chapter presents "
        "the mathematical models, validation rules, and empirical results without raw source code listings.",
        body_style
    ))
    
    dq_rules = [
        "DQ-01: Non-empty dataset verification (prevents empty table ingestion)",
        "DQ-02: Mandatory primary key existence (Ticker / Company ID cannot be NULL)",
        "DQ-03: Fiscal year format consistency (enforces YYYY-03 convention)",
        "DQ-04: Non-negative Revenue constraint (Revenue >= 0)",
        "DQ-05: Balance Sheet Identity (Total Assets == Total Equity + Total Liabilities within 1% tolerance)",
        "DQ-06: Cash Flow Reconciliation (Delta Cash == CFO + CFI + CFF within rounding)",
        "DQ-07: Return on Equity Plausibility Check (-100% <= ROE <= 200%)",
        "DQ-08: Operating Profit Margin Plausibility (-100% <= OPM <= 100%)",
        "DQ-09: Debt-to-Equity Non-Negativity (D/E >= 0)",
        "DQ-10: Interest Coverage Bound (ICR >= 0 or marked N/A for debt-free entities)",
        "DQ-11: Duplicate Company Filings Guard (no identical ticker-year combinations)",
        "DQ-12: Outlier Boundary Detection (>4 standard deviations flagged for manual audit)",
        "DQ-13: Sector Median Imputation for missing values (graceful fallback over deletion)",
        "DQ-14: Financial Sector Exception Flagging (banks/NBFCs bypassed for debt checks)"
    ]
    for r in dq_rules:
        story.append(Paragraph(f"• {r}", bullet_style))

    story.append(Paragraph("<b>3.2 Financial Ratio Engine &amp; Multi-Period CAGR Formulas</b>", h1_style))
    story.append(Paragraph("<b>3.1.1 ETL Normalization &amp; 14 Automated Data Quality Rules</b>", h2_style))
    story.append(Paragraph(
        "Ratios are calculated vectorially across all 1,100+ company-year records. Mathematical formulations include:",
        "During ETL ingestion, heterogeneous fiscal year labels (including non-March fiscal closers such as December or "
        "September year-ends) are standardized into ISO strings (YYYY-MM) so multi-table joins across valuation and "
        "accounting tables execute deterministically using year prefixes. Before analytical consumption, every record "
        "passes through <b>14 automated Data Quality (DQ) Rules</b> summarized in <b>Table 3.1</b>.",
        body_style
    ))

    dq_rows = [
        [Paragraph("<b>Rule ID</b>", tbl_hdr), Paragraph("<b>Validation Rule</b>", tbl_hdr), Paragraph("<b>Enforcement &amp; Mitigation Strategy</b>", tbl_hdr)],
        [Paragraph("DQ-01", tbl_cell_c), Paragraph("Non-Empty Table Check", tbl_cell), Paragraph("Aborts pipeline if any ingested workbook yields zero records", tbl_cell)],
        [Paragraph("DQ-02", tbl_cell_c), Paragraph("Primary Key Integrity", tbl_cell), Paragraph("Rejects rows missing uppercase Ticker ID or Year key", tbl_cell)],
        [Paragraph("DQ-03", tbl_cell_c), Paragraph("Fiscal Year Standardization", tbl_cell), Paragraph("Coerces 'Mar-24', 'FY24', '2024-03' to unified sortable format", tbl_cell)],
        [Paragraph("DQ-04", tbl_cell_c), Paragraph("Non-Negative Revenue Guard", tbl_cell), Paragraph("Flags negative operating revenue entries as anomalous", tbl_cell)],
        [Paragraph("DQ-05", tbl_cell_c), Paragraph("Balance Sheet Identity", tbl_cell), Paragraph("Checks Total Assets ≈ Total Liabilities within 1% tolerance", tbl_cell)],
        [Paragraph("DQ-06", tbl_cell_c), Paragraph("Cash Flow Reconciliation", tbl_cell), Paragraph("Verifies Net Cash Delta ≈ CFO + CFI + CFF across filings", tbl_cell)],
        [Paragraph("DQ-07", tbl_cell_c), Paragraph("ROE Plausibility Bounds", tbl_cell), Paragraph("Flags extreme outliers outside [-100%, +200%] equity return", tbl_cell)],
        [Paragraph("DQ-08", tbl_cell_c), Paragraph("OPM Plausibility Bounds", tbl_cell), Paragraph("Validates operating profit margins against revenue base", tbl_cell)],
        [Paragraph("DQ-09", tbl_cell_c), Paragraph("Non-Negative Leverage", tbl_cell), Paragraph("Prevents corrupted negative equity denominators from skewing D/E", tbl_cell)],
        [Paragraph("DQ-10", tbl_cell_c), Paragraph("Zero-Debt ICR Safeguard", tbl_cell), Paragraph("Assigns cap/N/A safely when Interest Expense equals zero", tbl_cell)],
        [Paragraph("DQ-11", tbl_cell_c), Paragraph("Duplicate Filing Guard", tbl_cell), Paragraph("Deduplicates identical (company_id, year) observations", tbl_cell)],
        [Paragraph("DQ-12", tbl_cell_c), Paragraph("4-Sigma Outlier Flagging", tbl_cell), Paragraph("Tags values exceeding 4 standard deviations for audit", tbl_cell)],
        [Paragraph("DQ-13", tbl_cell_c), Paragraph("Sector-Median Imputation", tbl_cell), Paragraph("Imputes missing ratio cells with peer sector medians", tbl_cell)],
        [Paragraph("DQ-14", tbl_cell_c), Paragraph("Banking Exception Rule", tbl_cell), Paragraph("Bypasses non-financial leverage penalties for Banks/NBFCs", tbl_cell)],
    ]
    styled_table("tbl3_1", "Table 3.1: Fourteen Automated Data Quality (DQ) Validation Rules", dq_rows, [60, 145, 210])

    story.append(Paragraph("<b>3.1.2 Vectorized Financial Ratios, CAGR &amp; Composite Quality Score</b>", h2_style))
    story.append(Paragraph(
        "• <b>Return on Capital Employed (ROCE):</b><br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;ROCE = [ EBIT / (Total Assets - Current Liabilities) ] × 100",
        code_style
        "The quantitative ratio engine computes 20+ profitability, solvency, and efficiency indicators across all "
        "1,055 historical records simultaneously using vectorized matrix operations. Key analytical equations include:",
        body_style
    ))
    story.append(Paragraph(
        "• <b>Free Cash Flow (FCF):</b><br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;FCF = Cash Flow from Operations (CFO) - Capital Expenditure (Capex)",
        code_style
        "Return on Capital Employed (ROCE %) = [ EBIT / (Total Assets − Current Liabilities) ] × 100<br/>"
        "Return on Equity (ROE %) = [ Net Profit (PAT) / (Equity Capital + Reserves) ] × 100<br/>"
        "Free Cash Flow (FCF) = Cash Flow from Operations (CFO) − Capital Expenditure (Capex)<br/>"
        "Compound Annual Growth Rate: CAGR(n) = [ (Value_end / Value_start) ^ (1 / n) ] − 1",
        formula_style
    ))
    story.append(Paragraph(
        "• <b>Compound Annual Growth Rate (CAGR):</b><br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;CAGR(n) = [ ( Ending Value / Beginning Value ) ^ (1 / n) ] - 1<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<i>Edge Case Protection: If Beginning Value <= 0 or Ending Value <= 0, CAGR is flagged as undefined or calculated via absolute base adjustment.</i>",
        code_style
        "For multi-factor ranking across sectors, each company is assigned a bounded <b>Composite Quality Score (0–100)</b> "
        "aggregating normalized percentiles of Capital Efficiency (ROCE &amp; ROE), Earnings Growth (5-Yr PAT &amp; Revenue CAGR), "
        "Balance Sheet Solvency (inverted Debt-to-Equity &amp; Interest Coverage), and Free Cash Flow Conversion.",
        body_style
    ))

    story.append(Paragraph("<b>3.3 Capital Allocation 8-Pattern Classification Algorithm</b>", h1_style))
    story.append(Paragraph("<b>3.1.3 Capital Allocation Behavioral Classifier (8 Regimes)</b>", h2_style))
    story.append(Paragraph(
        "A corporate management team allocates cash across three streams: Operations (CFO), Investments (CFI), and Financing (CFF). Based on cash flow signs (+/-) and magnitudes, our classifier categorizes companies into 8 behavioral patterns:",
        "Cash flow statements expose corporate strategic intent far more reliably than accrual income statements. "
        "By examining the mathematical sign (+ / -) and relative magnitude of Operating (CFO), Investing (CFI), "
        "and Financing (CFF) streams across every fiscal period, the classifier assigns one of 8 behavioral regimes "
        "(<b>Table 3.2</b>) and logs year-over-year regime transitions in <i>pattern_changes</i>.",
        body_style
    ))
    
    cap_patterns = [
        "1. <b>High Growth Reinvestor:</b> CFO > 0, CFI << 0 (|CFI| > CFO), CFF > 0 (Funding massive capex via debt/equity)",
        "2. <b>Balanced Growth & Returns:</b> CFO > 0, CFI < 0, CFF < 0 (Reinvesting in capacity while paying dividends)",
        "3. <b>Cash Cow / Dividend King:</b> CFO >> 0, CFI minimal, CFF << 0 (Returning high cash to shareholders)",
        "4. <b>Deleveraging Compounder:</b> CFO > 0, CFF << 0 (Aggressively retiring corporate debt obligations)",
        "5. <b>Asset Consolidator:</b> CFO > 0, CFI > 0 (Liquidating non-core assets to shore up liquidity)",
        "6. <b>Turnaround / Transition:</b> CFO fluctuating around zero, restructuring capital structure",
        "7. <b>Distressed Cash Burner:</b> CFO < 0, CFF > 0 (Burning cash from operations, relying on external loans)",
        "8. <b>Early-Stage Incubator:</b> High capex with negative operating cash flows (characteristic of greenfield units)"

    cap_rows = [
        [Paragraph("<b>Regime</b>", tbl_hdr), Paragraph("<b>Cash Flow Signature</b>", tbl_hdr), Paragraph("<b>Strategic Corporate Interpretation</b>", tbl_hdr)],
        [Paragraph("Growth Reinvestor", tbl_cell), Paragraph("CFO &gt; 0, CFI &lt;&lt; 0, CFF &gt; 0", tbl_cell_c), Paragraph("Aggressive capacity expansion funded by cash &amp; external capital", tbl_cell)],
        [Paragraph("Self-Funded Growth", tbl_cell), Paragraph("CFO &gt; 0, CFI &lt; 0, CFF &lt; 0", tbl_cell_c), Paragraph("Organic capex financed purely via internal cash while retiring debt", tbl_cell)],
        [Paragraph("Mature Dividend King", tbl_cell), Paragraph("CFO &gt;&gt; 0, |CFI| small, CFF &lt;&lt; 0", tbl_cell_c), Paragraph("Cash cow returning surplus FCF through dividends and buybacks", tbl_cell)],
        [Paragraph("Deleveraging Leader", tbl_cell), Paragraph("CFO &gt; 0, CFF &lt;&lt; 0", tbl_cell_c), Paragraph("Prioritizing corporate debt reduction and balance sheet repair", tbl_cell)],
        [Paragraph("Asset Consolidator", tbl_cell), Paragraph("CFO &gt; 0, CFI &gt; 0", tbl_cell_c), Paragraph("Divesting non-core assets to reinforce liquidity reserves", tbl_cell)],
        [Paragraph("Turnaround / Transition", tbl_cell), Paragraph("Mixed / Oscillating CFO", tbl_cell_c), Paragraph("Navigating cyclical trough or structural operational pivot", tbl_cell)],
        [Paragraph("Distressed Cash Burner", tbl_cell), Paragraph("CFO &lt; 0, CFF &gt; 0", tbl_cell_c), Paragraph("Operating cash deficits plugged via borrowing or equity dilution", tbl_cell)],
        [Paragraph("Greenfield Incubator", tbl_cell), Paragraph("CFO &lt; 0, CFI &lt;&lt; 0, CFF &gt; 0", tbl_cell_c), Paragraph("Early-stage capital-heavy buildout prior to cash break-even", tbl_cell)],
    ]
    for cp in cap_patterns:
        story.append(Paragraph(f"• {cp}", bullet_style))
    styled_table("tbl3_2", "Table 3.2: Eight Behavioral Corporate Capital Allocation Regimes", cap_rows, [110, 125, 180])

    story.append(Paragraph("<b>3.4 Unsupervised KMeans Machine Learning Archetypes</b>", h1_style))
    story.append(Paragraph("<b>3.1.4 Unsupervised K-Means Clustering &amp; Empirical Archetypes</b>", h2_style))
    story.append(Paragraph(
        "To group enterprises without human labeling bias, we deployed an unsupervised <b>KMeans Clustering</b> model using five core fundamental features: ROCE (%), D/E (×), 5-yr Revenue CAGR (%), OPM (%), and FCF (₹ Cr).",
        "To discover natural structural cohorts without subjective analyst bias, an unsupervised <b>K-Means Clustering "
        "(k=5)</b> model was trained over five normalized financial dimensions: ROCE (%), Debt-to-Equity (×), "
        "5-Year Revenue CAGR (%), Operating Profit Margin (%), and Free Cash Flow (₹ Cr). Because metrics span wildly "
        "different scales (e.g., FCF in ₹10,000+ Crores versus D/E around 0.5×), all inputs undergo <b>Z-score "
        "standardization</b> prior to clustering: <i>z = (x − μ) / σ</i>.",
        body_style
    ))

    add_figure(
        "fig3_1",
        "fig_3_1_kmeans_clusters.png",
        "Figure 3.1: Empirical K-Means Clustering (k=5) Projection Across ROCE (%) and 5-Year Revenue CAGR (%).",
        max_h=225,
    )

    story.append(Paragraph(
        "<b>Mathematical Pre-processing:</b> Features were standardized via Z-score scaling:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;z = (x - μ) / σ<br/>"
        "Missing values were imputed using <b>sector medians</b> to preserve sector-specific distributions (e.g. IT margins vs Metal margins).",
        "<b>Figure 3.1</b> visualizes the resulting 5 corporate archetypes plotted across capital efficiency and growth, "
        "with bubble area proportional to Market Capitalization. In addition to discrete cluster IDs, the engine stores "
        "each company's Euclidean distance from its assigned cluster centroid (mean distance = 1.27), enabling examiners "
        "to distinguish textbook archetype leaders from hybrid edge cases (summarized in <b>Table 3.3</b>).",
        body_style
    ))

    km_rows = [
        [Paragraph("<b>ML Archetype</b>", tbl_hdr), Paragraph("<b>Count</b>", tbl_hdr), Paragraph("<b>Defining Financial Signature</b>", tbl_hdr)],
        [Paragraph("Quality Leaders", tbl_cell), Paragraph("52", tbl_cell_c), Paragraph("High ROCE (&gt;25–60%), negligible leverage, strong cash generation (e.g., TCS, BEL, ABB)", tbl_cell)],
        [Paragraph("Steady Performers", tbl_cell), Paragraph("25", tbl_cell_c), Paragraph("Consistent 15–25% ROE, healthy margins, balanced reinvestment (e.g., ITC, NTPC)", tbl_cell)],
        [Paragraph("Value / Turnaround", tbl_cell), Paragraph("14", tbl_cell_c), Paragraph("Lower capital efficiency, higher leverage or cyclical asset base (e.g., PSU Banks, Metals)", tbl_cell)],
    ]
    styled_table("tbl3_3", "Table 3.3: Consolidated Empirical Distribution Across Discovered K-Means Clusters (N=91)", km_rows, [115, 50, 250])

    story.append(Paragraph("<b>3.1.5 Forensic Cash Flow Quality, Distress Signals &amp; Rule-Based Insights</b>", h2_style))
    story.append(Paragraph(
        "<b>Cluster Optimization (k=5):</b> The optimal number of clusters was chosen via the Elbow Method (minimizing Within-Cluster Sum of Squares, WCSS) and Silhouette Score analysis. The 5 identified archetypes are:",
        "Accounting profit (PAT) is susceptible to aggressive revenue recognition and working-capital accruals, whereas "
        "Cash Flow from Operations (CFO) measures actual liquidity collected. <b>Figure 3.2</b> illustrates our forensic "
        "earnings quality audit across the Nifty 100 universe, comparing Operating Cash Flow against Reported Net Profit "
        "around the 45-degree parity line (CFO = PAT).",
        body_style
    ))
    story.append(Paragraph("1. <b>Quality Leaders:</b> Exceptional ROCE (>30%), zero/negligible debt, sustained double-digit CAGR (e.g., TCS, BEL).", bullet_style))
    story.append(Paragraph("2. <b>Steady Performers:</b> Mature, cash-generative leaders with moderate growth and high dividend yield (e.g., ITC, NTPC).", bullet_style))
    story.append(Paragraph("3. <b>Value / Turnaround:</b> Depressed returns on capital, restructuring balance sheets, or cyclical lows (e.g., Public Sector Banks).", bullet_style))
    story.append(Paragraph("4. <b>Capital Intensive:</b> High capex requirements, asset-heavy infrastructure compounders (e.g., Adani Green, Power Grid).", bullet_style))
    story.append(Paragraph("5. <b>High Growth Compounders:</b> Rapid top-line expansion with aggressive market reinvestment (e.g., Trent, Titan).", bullet_style))

    story.append(Paragraph("<b>3.5 Forensic Accounting: Cash Flow Quality &amp; Distress Alerts</b>", h1_style))
    add_figure(
        "fig3_2",
        "fig_3_2_forensic_cfo_pat.png",
        "Figure 3.2: Forensic Earnings Quality — Operating Cash Flow (CFO) vs Net Profit (PAT) with Accrual Outliers.",
        max_h=220,
    )

    story.append(Paragraph(
        "Accrual-based accounting allows discretion in revenue and expense recognition. Our forensic engine cross-examines <b>Operating Cash Flow (CFO)</b> against <b>Reported Net Profit (PAT)</b>:",
        "Enterprises plotted above or near the dashed parity line (54 companies) generate Cash-Backed earnings, whereas "
        "entities falling substantially below parity exhibit <b>Accrual Risk</b> (20+ flagged companies). Concurrently, "
        "<b>Figure 3.3</b> summarizes the macro distribution of Corporate Capital Allocation Regimes alongside Sector-Wise "
        "Median Capital Efficiency (highlighting Consumer Staples at 32.6% ROCE and Information Technology at 27.1% ROCE).",
        body_style
    ))
    story.append(Paragraph("• <b>Cash-Backed Quality:</b> CFO >= PAT indicates that reported earnings are realized in liquid cash reserves.", bullet_style))
    story.append(Paragraph("• <b>Accrual Risk Outlier:</b> PAT > 0 while CFO < 0 or CFO/PAT < 0.5 flags aggressive revenue recognition or ballooning uncollected trade receivables.", bullet_style))
    story.append(Paragraph("• <b>Early-Warning Distress:</b> An automated alert is triggered if a company records negative CFO while simultaneously raising external debt (CFF > 0) for two consecutive reporting cycles.", bullet_style))
    

    add_figure(
        "fig3_3",
        "fig_3_3_capital_and_sectors.png",
        "Figure 3.3: Capital Allocation Regime Distribution (Left) and Sector-Wise Median ROCE Benchmarking (Right).",
        max_h=205,
    )

    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # CHAPTER 4: DASHBOARD ARCHITECTURE & RESULTS
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("<b>CHAPTER 4</b>", ParagraphStyle('ChLabel4', parent=h1_style, alignment=1, textColor=colors.HexColor('#2563EB'))))
    story.append(Paragraph("<b>DASHBOARD ARCHITECTURE &amp; RESULTS</b>", chapter_title))
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("<b>4.1 Multi-Page Streamlit Framework &amp; State Caching</b>", h1_style))
    # ── SECTION 3.2: SCREEN SHOTS & DASHBOARD WALKTHROUGH ─────────────────────
    story.append(SectionMarker("toc", "3.2", "3.2 Screen Shots & Analytical Outputs"))
    story.append(Paragraph("<b>3.2 Screen Shots &amp; Interactive Dashboard Walkthrough</b>", h1_style))
    story.append(Paragraph(
        "The web presentation layer is built on <b>Streamlit 1.58</b> using a multi-page modular architecture (`src/dashboard/pages/`). To eliminate latency across 92 companies × 10 years of data, the database layer leverages `@st.cache_data(ttl=600)`. Query caching reduced initial page load times from <b>8.2 seconds to under 1.4 seconds</b> (an 82% performance optimization).",
        "The entire analytical pipeline is surfaced via an executive dark-theme Streamlit web application enhanced with "
        "CSS3 locomotive smooth scrolling, keyframe fade-in transitions, glassmorphism KPI tiles, a live gliding Nifty 100 "
        "ticker marquee, and 500ms animated Plotly transitions. Below are live captured screenshots from every analytical screen.",
        body_style
    ))

    story.append(Paragraph("<b>4.2 Screen Walkthrough &amp; Analytical Visualizations</b>", h1_style))
    story.append(Paragraph("The platform provides 9 dedicated analytical screens:", body_style))
    
    screens = [
        ("Screen 1: Market Overview", "Executive landing screen featuring 6 macro KPI metric tiles, an interactive Plotly donut chart of sector breakdown across 11 sectors, top 5 companies by Composite Quality Score, and historical fiscal year selection (2019-2024)."),
        ("Screen 2: Company Profile", "Deep-dive single-ticker profile with autocomplete search, company summary, 6 latest-year KPI metrics with YoY deltas, 10-year Revenue & PAT grouped bar charts, and dual-axis ROE/ROCE trend lines."),
        ("Screen 3: Stock Screener", "Quantitative multi-slider stock screener with 10 real-time filters and 6 one-click institutional presets: Quality Leaders, Value Buys, Growth Stars, Dividend Kings, Debt-Free, and High ROE."),
        ("Screen 4: Peer Comparison", "Comprehensive peer group comparison across 11 industry verticals with dynamic Plotly radar charts (Scatterpolar) benchmarking the selected company against its sector average."),
        ("Screen 5: Trends Analysis", "Multi-metric longitudinal analysis tool allowing users to select up to 3 metrics simultaneously across a 10-year timeline with hover tooltips and YoY delta tables."),
        ("Screen 6: Sector Analysis", "Macro bubble chart (X=Revenue, Y=ROE, Size=MarketCap, Color=Sub-Sector) mapping market share concentration and sector median benchmarking."),
        ("Screen 7: Capital Allocation", "Interactive Plotly treemap classifying all 92 companies by their 8 capital allocation patterns with drill-down capability into corporate reinvestment behavior."),
        ("Screen 8: Reports & Tearsheets", "Regulatory document browser linking to verified BSE annual filings, coupled with an Instant 1-Click 2-Page Executive PDF Tearsheet Downloader."),
        ("Screen 9: Machine Learning & Forensics", "Data science crown-jewel screen showcasing KMeans cluster scatter plots, centroid proximity metrics, CFO vs PAT accrual risk scatter, and the financial distress early-warning matrix.")
    ]
    for s_title, s_desc in screens:
        story.append(Paragraph(f"<b>• {s_title}:</b> {s_desc}", bullet_style))
    # Screen 0: Landing
    story.append(Paragraph("<b>Screen 0: Platform Landing Hub &amp; Examiner Guided Tour</b>", h2_style))
    add_figure(
        "fig3_4",
        "screen_landing.png",
        "Figure 3.4: Platform Landing Screen displaying Live Ticker, Hero Banner, 6 Universe KPIs, and Examiner Tour.",
        max_h=245,
    )
    story.append(Paragraph(
        "<b>Figure 3.4</b> presents the main entry dashboard (`app.py`), summarizing the 92-enterprise universe, mean ROE, "
        "median leverage (0.43×), 9 debt-free leaders, 64 positive free-cash-flow generators, and an interactive Viva "
        "Demonstration Flow expander tailored for external examiners.",
        body_style
    ))

    story.append(Paragraph("<b>4.3 Automated ReportLab PDF Tearsheet Compiler</b>", h1_style))
    # Screen 1: Home
    story.append(Paragraph("<b>Screen 1: Executive Market Overview &amp; Macro Benchmarks</b>", h2_style))
    add_figure(
        "fig3_5",
        "screen_01_home.png",
        "Figure 3.5: Screen 01 — Nifty 100 Market Overview showing Sector Representation Donut and Top 7 Compounders.",
        max_h=245,
    )
    story.append(Paragraph(
        "Using ReportLab 5.0, the platform compiles clean, institutional-grade 2-page PDF tearsheets on demand. Each tearsheet synthesizes corporate metadata, valuation multiples, 5-year historical financial ratios, ML cluster archetypes, forensic cash flow flags, and automated NLP investment insights into a high-density, publication-ready document.",
        "<b>Figure 3.5</b> displays the longitudinal macroeconomic snapshot for FY2024, allowing dynamic fiscal-year "
        "filtering (2019–2024). It juxtaposes the 11-sector market donut chart against the Top 7 Compounders ranked by "
        "Composite Quality Score (led by Indigo, L&amp;T, Coal India, Nestle India, HAL, TCS, and BEL).",
        body_style
    ))
    

    # Screen 2: Profile + Pros & Cons
    story.append(Paragraph("<b>Screen 2: Deep-Dive Enterprise Profile &amp; Algorithmic Insights</b>", h2_style))
    add_figure(
        "fig3_6",
        "screen_02_profile.png",
        "Figure 3.6: Screen 02 — Single-Enterprise Profile (Abbott India Ltd) with Valuation Pills, 6 KPIs, and 10-Yr P&L.",
        max_h=240,
    )
    add_figure(
        "fig3_7",
        "screen_02_profile_pros.png",
        "Figure 3.7: Screen 02 (Lower Section) — Automated Fundamental Strengths (Pros) & Risks (Cons) with Confidence %.",
        max_h=230,
    )
    story.append(Paragraph(
        "As demonstrated in <b>Figure 3.6</b> and <b>Figure 3.7</b>, selecting any enterprise dynamically loads its "
        "10-year Revenue vs PAT bar chart, ROE/ROCE trajectories, Balance Sheet debt capitalization, and rule-based "
        "fundamental Pros &amp; Cons complete with confidence percentages from the 633-rule knowledge base.",
        body_style
    ))

    # Screen 3: Screener
    story.append(Paragraph("<b>Screen 3: Institutional Multi-Factor Stock Screener</b>", h2_style))
    add_figure(
        "fig3_8",
        "screen_03_screener.png",
        "Figure 3.8: Screen 03 — Real-Time Quantitative Screener with 9 Sidebar Sliders, 6 Institutional Presets, and CSV Export.",
        max_h=245,
    )
    story.append(Paragraph(
        "<b>Figure 3.8</b> demonstrates real-time quantitative screening combining 9 sidebar sliders (ROE, ROCE, NPM, D/E, "
        "ICR, 5Y CAGR, FCF, P/E, Market Cap) with 6 one-click institutional presets (<i>Quality Leaders</i>, <i>Value Buys</i>, "
        "<i>Growth Stars</i>, <i>Dividend Kings</i>, <i>Debt-Free Fortress</i>, and <i>High ROE Compounders</i>) and instant CSV export.",
        body_style
    ))

    # Screen 4: Peers
    story.append(Paragraph("<b>Screen 4: Peer Group Benchmarking &amp; Spider Radar</b>", h2_style))
    add_figure(
        "fig3_9",
        "screen_04_peers.png",
        "Figure 3.9: Screen 04 — Multi-Dimensional Spider Radar (Scatterpolar) and Peer Mean Delta Charts (Automobiles).",
        max_h=245,
    )
    story.append(Paragraph(
        "<b>Figure 3.9</b> showcases industry peer benchmarking across 11 industry cohorts. Five distinct fundamental axes "
        "(ROCE, ROE, Net Margin, Interest Coverage, and Inverted Debt Balance Sheet Strength) are scaled from 0–100 "
        "onto an interactive Plotly Spider Radar chart alongside grouped peer delta bars.",
        body_style
    ))

    # Screen 6: Sectors
    story.append(Paragraph("<b>Screen 6: Industry Sector Deep-Dive &amp; Macro Bubble Geometry</b>", h2_style))
    add_figure(
        "fig3_10",
        "screen_06_sectors.png",
        "Figure 3.10: Screen 06 — Revenue vs ROE Capital Concentration Bubble Chart Sized by Market Capitalization.",
        max_h=245,
    )
    story.append(Paragraph(
        "<b>Figure 3.10</b> visualizes capital concentration across all 91 reported companies simultaneously: X-axis plots "
        "Reported Revenue (₹ Cr), Y-axis plots ROE (%), bubble radius reflects Market Capitalization, and color separates "
        "all 11 Broad Sectors with hover inspection.",
        body_style
    ))

    # Screen 7: Capital Allocation
    story.append(Paragraph("<b>Screen 7: Corporate Capital Allocation Hierarchy Treemap</b>", h2_style))
    add_figure(
        "fig3_11",
        "screen_07_capital.png",
        "Figure 3.11: Screen 07 — Interactive Treemap of Capital Allocation Regimes & 333 Historical Transitions.",
        max_h=245,
    )
    story.append(Paragraph(
        "<b>Figure 3.11</b> displays the hierarchical Plotly Treemap grouping enterprises by Capital Allocation Regime "
        "and Broad Sector, alongside an auditable log of 333 historical strategic regime migrations.",
        body_style
    ))

    # Screen 8: Reports
    story.append(Paragraph("<b>Screen 8: Institutional Reports &amp; Automated PDF Tearsheets</b>", h2_style))
    add_figure(
        "fig3_12",
        "screen_08_reports.png",
        "Figure 3.12: Screen 08 — ReportLab 5.0 Executive 2-Page Tearsheet Downloader and BSE Filing Links.",
        max_h=245,
    )
    story.append(Paragraph(
        "<b>Figure 3.12</b> illustrates the automated reporting hub, offering 1-click download of publication-ready 2-page "
        "institutional PDF tearsheets generated on demand using Python ReportLab, paired with historical BSE annual report URLs.",
        body_style
    ))

    # Screen 9: Machine Learning & Forensics
    story.append(Paragraph("<b>Screen 9: Unsupervised K-Means Clustering &amp; Cash Flow Forensics</b>", h2_style))
    add_figure(
        "fig3_13",
        "screen_09_ml.png",
        "Figure 3.13: Screen 09 (Tab 1) — Unsupervised K-Means Archetype Clustering & Centroid Distance KPIs.",
        max_h=235,
    )
    add_figure(
        "fig3_14",
        "screen_09_ml_forensics.png",
        "Figure 3.14: Screen 09 (Tab 2) — Forensic Earnings Quality (CFO vs PAT Parity) and Accrual Risk Breakdown.",
        max_h=235,
    )
    story.append(Paragraph(
        "<b>Figure 3.13</b> and <b>Figure 3.14</b> showcase the Data Science centerpiece of the platform: interactive "
        "K-Means clustering exploration, centroid proximity diagnostics, forensic cash conversion parity plots (identifying "
        "67.8% Cash-Backed companies vs 32.2% Accrual Risk outliers), and the financial distress early-warning matrix.",
        body_style
    ))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # CHAPTER 5: TESTING, VALIDATION & BENCHMARKS
    # CHAPTER 4: TESTING, CONCLUSION & FUTURE SCOPE
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("<b>CHAPTER 5</b>", ParagraphStyle('ChLabel5', parent=h1_style, alignment=1, textColor=colors.HexColor('#2563EB'))))
    story.append(Paragraph("<b>TESTING, VALIDATION &amp; BENCHMARKS</b>", chapter_title))
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("<b>5.1 Unit Testing Strategy with Pytest</b>", h1_style))
    story.append(SectionMarker("toc", "ch4", "4. TESTING, CONCLUSION & FUTURE SCOPE"))
    story.append(Paragraph("<b>CHAPTER 4<br/>TESTING, CONCLUSION &amp; FUTURE SCOPE</b>", chapter_title))

    story.append(SectionMarker("toc", "4.1", "4.1 Testing & Performance Benchmarks"))
    story.append(Paragraph("<b>4.1 Testing &amp; Performance Benchmarks</b>", h1_style))
    story.append(Paragraph(
        "Software reliability and calculation correctness were verified using an automated <b>Pytest 9.1</b> test suite covering critical computation modules:",
        "Software correctness, edge-case resilience, and data integrity were validated through an automated <b>Pytest 9.1</b> "
        "unit and integration suite (18 core test cases across ETL, DQ rules, ratio math, peer percentiles, and screener rules) "
        "combined with full bare-runtime execution checks across all 10 Streamlit application scripts. Results are documented in <b>Table 4.1</b>.",
        body_style
    ))
    
    test_data = [
        [Paragraph("<b>Test Module</b>", table_header_style), Paragraph("<b>Test Scope / Coverage</b>", table_header_style), Paragraph("<b>Status</b>", table_header_style)],
        [Paragraph("`test_dq_rules.py`", table_cell_style), Paragraph("Validation rules, missing field detection, empty frame alerts", table_cell_style), Paragraph("✅ 100% PASSED", table_cell_style)],
        [Paragraph("`test_loader.py`", table_cell_style), Paragraph("Source file discovery, raw Excel reading, SQLite table schema", table_cell_style), Paragraph("✅ 100% PASSED", table_cell_style)],
        [Paragraph("`test_normaliser.py`", table_cell_style), Paragraph("Date normalization, ticker suffix stripping, alias matching", table_cell_style), Paragraph("✅ 100% PASSED", table_cell_style)],
        [Paragraph("`test_ratios.py`", table_cell_style), Paragraph("ROCE, ROE, NPM, D/E edge cases, division-by-zero protection, CAGR", table_cell_style), Paragraph("✅ 100% PASSED", table_cell_style)],
        [Paragraph("`test_peer.py`", table_cell_style), Paragraph("Peer percentiles calculation, inverted D/E percentile scaling", table_cell_style), Paragraph("✅ 100% PASSED", table_cell_style)],
        [Paragraph("`test_engine.py`", table_cell_style), Paragraph("Screener filter logic, preset loading, sector-relative score sorting", table_cell_style), Paragraph("✅ 100% PASSED", table_cell_style)],
        [Paragraph("`test_dashboard_pages.py`", table_cell_style), Paragraph("Compilation, import resolution, and syntax validation of all 9 screens", table_cell_style), Paragraph("✅ 100% PASSED", table_cell_style)],

    t41_rows = [
        [Paragraph("<b>Test Module / Audit</b>", tbl_hdr), Paragraph("<b>Verification Scope</b>", tbl_hdr), Paragraph("<b>Cases / Result</b>", tbl_hdr)],
        [Paragraph("tests/dq/test_dq_rules.py", tbl_cell), Paragraph("Required schema checks, missing field detection, empty frame alerts", tbl_cell), Paragraph("2 / 2 PASSED", tbl_cell_c)],
        [Paragraph("tests/etl/test_loader.py", tbl_cell), Paragraph("Workbook discovery, sheet parsing, SQLite warehouse loading", tbl_cell), Paragraph("1 / 1 PASSED", tbl_cell_c)],
        [Paragraph("tests/etl/test_normaliser.py", tbl_cell), Paragraph("Fiscal year ISO parsing, ticker stripping, alias matching", tbl_cell), Paragraph("4 / 4 PASSED", tbl_cell_c)],
        [Paragraph("tests/kpi/test_ratios.py", tbl_cell), Paragraph("ROCE, ROE, D/E, ICR zero-debt edge cases, multi-period CAGR", tbl_cell), Paragraph("6 / 6 PASSED", tbl_cell_c)],
        [Paragraph("tests/kpi/test_peer.py", tbl_cell), Paragraph("Cohort grouping and inverted Debt-to-Equity percentile scaling", tbl_cell), Paragraph("2 / 2 PASSED", tbl_cell_c)],
        [Paragraph("tests/screener/test_engine.py", tbl_cell), Paragraph("Preset loading, Banking sector ICR bypass, relative score sort", tbl_cell), Paragraph("3 / 3 PASSED", tbl_cell_c)],
        [Paragraph("Dashboard Runtime &amp; Browser Audit", tbl_cell), Paragraph("Headless Chrome rendering across all 10 screens + 92 PDF tearsheets", tbl_cell), Paragraph("10 / 10 VERIFIED", tbl_cell_c)],
    ]
    test_table = Table(test_data, colWidths=[130, 215, 70])
    test_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('ALIGN', (2, 0), (2, -1), 'CENTER'),
    ]))
    story.append(test_table)
    styled_table("tbl4_1", "Table 4.1: Automated Testing & Runtime Verification Matrix (100% Pass)", t41_rows, [130, 200, 85])

    story.append(Paragraph("<b>5.2 Quantitative Business Impact &amp; Time Savings</b>", h1_style))
    story.append(Paragraph(
        "The automated platform dramatically reduces manual operational overhead while enhancing analytical accuracy:",
        "Benchmarking the automated system against manual spreadsheet equity research demonstrates dramatic gains in "
        "speed, consistency, and analytical depth, as quantified in <b>Table 4.2</b>.",
        body_style
    ))
    
    impact_data = [
        [Paragraph("<b>Operational Workflow</b>", table_header_style), Paragraph("<b>Manual Process</b>", table_header_style), Paragraph("<b>Automated System</b>", table_header_style), Paragraph("<b>Efficiency Gain</b>", table_header_style)],
        [Paragraph("Data Extraction &amp; Cleaning", table_cell_style), Paragraph("2 hours / week", table_cell_style), Paragraph("5 minutes", table_cell_style), Paragraph("95% time reduction", table_cell_style)],
        [Paragraph("Financial Ratio Modeling", table_cell_style), Paragraph("4 hours / company", table_cell_style), Paragraph("2 seconds", table_cell_style), Paragraph("99.9% time reduction", table_cell_style)],
        [Paragraph("Multi-Criteria Screening", table_cell_style), Paragraph("4 hours / screening", table_cell_style), Paragraph("Instantaneous", table_cell_style), Paragraph("99% time reduction", table_cell_style)],
        [Paragraph("Executive Report Compilation", table_cell_style), Paragraph("2 hours / report", table_cell_style), Paragraph("30 seconds (PDF)", table_cell_style), Paragraph("99.6% time reduction", table_cell_style)],

    t42_rows = [
        [Paragraph("<b>Analytical Workflow</b>", tbl_hdr), Paragraph("<b>Manual Analyst Process</b>", tbl_hdr), Paragraph("<b>Automated Platform</b>", tbl_hdr), Paragraph("<b>Improvement</b>", tbl_hdr)],
        [Paragraph("ETL &amp; Data Cleaning (92 Cos)", tbl_cell), Paragraph("~15–20 hours / cycle", tbl_cell_c), Paragraph("&lt; 5 seconds", tbl_cell_c), Paragraph("99.9% faster", tbl_cell_c)],
        [Paragraph("20+ Ratios &amp; CAGR Modeling", tbl_cell), Paragraph("3–4 hours / company", tbl_cell_c), Paragraph("1.2 seconds (all 92)", tbl_cell_c), Paragraph("Zero formula errors", tbl_cell_c)],
        [Paragraph("Multi-Factor Cohort Screening", tbl_cell), Paragraph("4+ hours", tbl_cell_c), Paragraph("Instantaneous (&lt;0.2s)", tbl_cell_c), Paragraph("Real-time sliders", tbl_cell_c)],
        [Paragraph("Executive 2-Page PDF Tearsheet", tbl_cell), Paragraph("2–3 hours / report", tbl_cell_c), Paragraph("&lt; 0.5 seconds / PDF", tbl_cell_c), Paragraph("Batch 92 PDFs in 12s", tbl_cell_c)],
        [Paragraph("Cached Dashboard Page Load", tbl_cell), Paragraph("8.2s uncached SQL", tbl_cell_c), Paragraph("&lt; 1.4s (@st.cache_data)", tbl_cell_c), Paragraph("82% latency reduction", tbl_cell_c)],
    ]
    impact_table = Table(impact_data, colWidths=[120, 95, 95, 105])
    impact_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(impact_table)
    
    story.append(PageBreak())
    styled_table("tbl4_2", "Table 4.2: Quantitative Efficiency & Performance Benchmarks", t42_rows, [135, 95, 95, 90])

    # ══════════════════════════════════════════════════════════════════════════
    # CHAPTER 6: CONCLUSION & FUTURE SCOPE
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("<b>CHAPTER 6</b>", ParagraphStyle('ChLabel6', parent=h1_style, alignment=1, textColor=colors.HexColor('#2563EB'))))
    story.append(Paragraph("<b>CONCLUSION &amp; FUTURE SCOPE</b>", chapter_title))
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("<b>6.1 Conclusion &amp; Key Takeaways</b>", h1_style))
    story.append(SectionMarker("toc", "4.2", "4.2 Conclusion"))
    story.append(Paragraph("<b>4.2 Conclusion</b>", h1_style))
    story.append(Paragraph(
        "The <b>Nifty 100 Financial Intelligence Platform</b> successfully demonstrates how computer science and data analytics can transform fundamental investment research. By integrating automated ETL pipelines, 14 Data Quality rules, vectorized ratio computations, unsupervised KMeans clustering, and forensic cash flow analytics, the system eliminates human calculation errors and reduces analysis latency from hours to seconds.",
        "The <b>Nifty 100 Financial Intelligence Platform</b> successfully demonstrates how disciplined Data Engineering, "
        "statistical normalization, unsupervised Machine Learning, and modern reactive visualization unify to automate "
        "institutional equity research. Across 92 premier Indian enterprises and 10+ years of accounting history "
        "(1,055+ ratio records), the platform guarantees mathematical auditability via 14 automated Data Quality rules, "
        "uncovers structural archetypes through K-Means clustering (k=5), protects capital via forensic CFO-vs-PAT accrual "
        "auditing, and delivers publication-grade PDF tearsheets in a single click.",
        body_style
    ))
    story.append(Paragraph(
        "The project meets all academic and technical standards required for the Minor Project (CSE 483C), delivering a working, tested, and production-ready solution with clean code organization, robust testing coverage, and an executive user interface.",
        "All functional requirements and academic guidelines prescribed for the 7th Semester Minor Project (CSE 483C) "
        "have been achieved and thoroughly verified with 100% passing unit tests and verified multi-screen browser outputs.",
        body_style
    ))

    story.append(Paragraph("<b>6.2 Limitations of Current Implementation</b>", h1_style))
    story.append(Paragraph("• <b>Historical Reporting Horizon:</b> Operates on annual/historical filings rather than real-time tick-by-tick streaming feeds.", bullet_style))
    story.append(Paragraph("• <b>Single Node SQLite Architecture:</b> SQLite excels for single-tenant local analytics but requires migration to PostgreSQL for high-concurrency multi-user cloud deployments.", bullet_style))
    story.append(Paragraph("• <b>Heuristic NLP Rule Base:</b> Natural language insights currently employ 24 structured heuristic pattern rules rather than large generative transformer models.", bullet_style))
    story.append(SectionMarker("toc", "4.3", "4.3 Limitations & Future Scope"))
    story.append(Paragraph("<b>4.3 Limitations &amp; Future Scope</b>", h1_style))
    story.append(Paragraph("<b>Current Limitations:</b>", h2_style))
    for lim in [
        "<b>Annual Reporting Cadence:</b> Underlying financial statements reflect audited annual corporate filings rather than intraday market ticks or unaudited quarterly releases.",
        "<b>Single-Tenant SQLite Concurrency:</b> Embedded SQLite delivers sub-millisecond reads for desktop/single-team analytics but is not intended for hundreds of simultaneous cloud writers.",
        "<b>Deterministic Heuristic NLP:</b> Fundamental Pros &amp; Cons rely on 24 quantitative heuristic rules rather than deep semantic parsing of narrative footnotes.",
    ]:
        story.append(Paragraph(f"• {lim}", bullet_style))

    story.append(Paragraph("<b>6.3 Future Scope &amp; Enhancements</b>", h1_style))
    story.append(Paragraph("• <b>Deep Learning Time-Series Forecasting:</b> Incorporate LSTM (Long Short-Term Memory) or Transformer architectures for multi-quarter revenue and EPS trajectory forecasting.", bullet_style))
    story.append(Paragraph("• <b>Real-Time Market Streaming:</b> Integrate WebSocket feeds (Zerodha Kite Connect or NSE Live API) for intraday price and live valuation updates.", bullet_style))
    story.append(Paragraph("• <b>Automated LLM Sentiment Extraction:</b> Deploy fine-tuned FinBERT / Llama-3 models to parse Earnings Call Transcripts (Concalls) and Management Discussion &amp; Analysis (MD&amp;A) sections.", bullet_style))
    story.append(Paragraph("<b>Future Enhancements:</b>", h2_style))
    for fut in [
        "<b>Real-Time Market WebSocket Integration:</b> Connect NSE live data feeds or broker APIs (e.g., Zerodha Kite Connect) for intraday P/E, EV/EBITDA, and price momentum recalculation.",
        "<b>Deep Learning Time-Series Forecasting:</b> Train LSTM / Temporal Fusion Transformer models over the 10-year panel dataset to forecast forward 3-year revenue and operating margins.",
        "<b>LLM Concall &amp; MD&amp;A Sentiment Extraction:</b> Deploy domain-tuned language models (FinBERT) to score management commentary tone directly from BSE annual report PDFs.",
        "<b>Cloud PostgreSQL &amp; Multi-User Authentication:</b> Migrate the warehouse to managed PostgreSQL with role-based access control for collaborative institutional deployment.",
    ]:
        story.append(Paragraph(f"• {fut}", bullet_style))

    story.append(Spacer(1, 15))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # REFERENCES & BIBLIOGRAPHY
    # CHAPTER 5: REFERENCES
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("<b>REFERENCES &amp; BIBLIOGRAPHY</b>", chapter_title))
    story.append(Spacer(1, 10))
    
    story.append(SectionMarker("toc", "ch5", "5. REFERENCES"))
    story.append(Paragraph("<b>CHAPTER 5<br/>REFERENCES</b>", chapter_title))
    story.append(Spacer(1, 8))

    refs = [
        "[1] National Stock Exchange of India (NSE), 'Nifty 100 Index Methodology & Sector Representation Whitepaper', NSE Indices Ltd, 2024.",
        "[2] B. Graham and D. Dodd, 'Security Analysis: Principles and Technique', 6th Edition, McGraw-Hill Education, 2008.",
        "[3] A. Damodaran, 'Investment Valuation: Tools and Techniques for Determining the Value of Any Asset', 3rd Edition, John Wiley & Sons, 2012.",
        "[4] W. McKinney, 'Data Analysis with Open-Source Python Tools: Pandas and NumPy', O'Reilly Media, 2017.",
        "[5] F. Pedregosa et al., 'Scikit-learn: Machine Learning in Python', Journal of Machine Learning Research (JMLR), Vol. 12, pp. 2825-2830, 2011.",
        "[6] A. Trevisani et al., 'Streamlit: An Open-Source Framework for Machine Learning and Data Science Web Applications', 2023.",
        "[7] C. Beneish, 'The Detection of Earnings Manipulation', Financial Analysts Journal, Vol. 55, No. 5, pp. 24-36, 1999.",
        "[8] E. Altman, 'Financial Ratios, Discriminant Analysis and the Prediction of Corporate Bankruptcy', The Journal of Finance, Vol. 23, No. 4, pp. 589-609, 1968.",
        "[9] Python Software Foundation, 'ReportLab PDF Generation Library Documentation v5.0', 2024.",
        "[10] Deenbandhu Chhotu Ram University of Science & Technology (DCRUST), 'Curriculum & Project Guidelines for Bachelor of Technology in Computer Science & Engineering', Murthal, Haryana."
        "[1] National Stock Exchange of India (NSE), “Nifty 100 Index Methodology &amp; Sector Representation Whitepaper,” NSE Indices Ltd., Mumbai, 2024.",
        "[2] B. Graham and D. Dodd, <i>Security Analysis: Principles and Technique</i>, 6th Edition, McGraw-Hill Education, 2008.",
        "[3] A. Damodaran, <i>Investment Valuation: Tools and Techniques for Determining the Value of Any Asset</i>, 3rd Edition, John Wiley &amp; Sons, 2012.",
        "[4] R. G. Sloan, “Do Stock Prices Fully Reflect Information in Accruals and Cash Flows About Future Earnings?” <i>The Accounting Review</i>, Vol. 71, No. 3, pp. 289–315, 1996.",
        "[5] M. D. Beneish, “The Detection of Earnings Manipulation,” <i>Financial Analysts Journal</i>, Vol. 55, No. 5, pp. 24–36, 1999.",
        "[6] E. I. Altman, “Financial Ratios, Discriminant Analysis and the Prediction of Corporate Bankruptcy,” <i>The Journal of Finance</i>, Vol. 23, No. 4, pp. 589–609, 1968.",
        "[7] W. McKinney, <i>Python for Data Analysis: Data Wrangling with Pandas, NumPy, and Jupyter</i>, 3rd Edition, O'Reilly Media, 2022.",
        "[8] F. Pedregosa et al., “Scikit-learn: Machine Learning in Python,” <i>Journal of Machine Learning Research (JMLR)</i>, Vol. 12, pp. 2825–2830, 2011.",
        "[9] A. Trevisani et al., <i>Streamlit Documentation: Reactive Web Applications for Data Science</i>, Snowflake Inc., 2024.",
        "[10] Plotly Technologies Inc., <i>Collaborative Data Science &amp; Interactive Graphing Library (Plotly.py)</i>, Montreal, QC, 2024.",
        "[11] ReportLab Europe Ltd., <i>ReportLab PDF Library User Guide v5.0</i>, Python Software Foundation, 2024.",
        "[12] Deenbandhu Chhotu Ram University of Science &amp; Technology (DCRUST), <i>B.Tech CSE 7th Semester Minor Project Report Format &amp; Guidelines (CSE 483C)</i>, Murthal, Sonepat, Haryana.",
    ]
    for r in refs:
        story.append(Paragraph(r, bullet_style))
        story.append(Paragraph(r, ParagraphStyle("Ref", parent=body_style, leftIndent=24, firstLineIndent=-24, spaceAfter=8)))

    # Build the PDF document
    doc.build(story, canvasmaker=NumberedCanvas)
    return story


def build_minor_project_report(output_pdf_path: str):
    Path(output_pdf_path).parent.mkdir(parents=True, exist_ok=True)
    registry = {}

    doc_kwargs = dict(
        pagesize=A4,
        leftMargin=108,   # 1.5 inches
        rightMargin=72,   # 1.0 inch
        topMargin=72,     # 1.0 inch
        bottomMargin=72,  # 1.0 inch
    )

    # Pass 1: Build into memory to discover exact physical page numbers of every chapter, figure, and table
    buf = io.BytesIO()
    doc1 = CompliantDocTemplate(buf, page_registry=registry, **doc_kwargs)
    story1 = build_story(registry, final_pass=False)
    doc1.build(story1, canvasmaker=make_canvas_class(registry.get("body_start_phys", 10)))

    # Pass 2: Rebuild directly to target PDF using exact discovered page numbers for TOC / LOF / LOT
    # Run one stabilization pass in memory first so TOC length shifts are captured cleanly
    buf2 = io.BytesIO()
    registry_stable = dict(registry)
    doc_stab = CompliantDocTemplate(buf2, page_registry=registry_stable, **doc_kwargs)
    story_stab = build_story(registry_stable, final_pass=True)
    doc_stab.build(story_stab, canvasmaker=make_canvas_class(registry_stable.get("body_start_phys", 10)))

    doc_final = CompliantDocTemplate(output_pdf_path, page_registry=dict(registry_stable), **doc_kwargs)
    story_final = build_story(registry_stable, final_pass=True)
    canvas_cls = make_canvas_class(registry_stable.get("body_start_phys", 10))
    doc_final.build(story_final, canvasmaker=canvas_cls)

    total_pages = doc_final.page
    print(f"✅ Minor Project Report successfully compiled at: {output_pdf_path}")
    print(f"📄 Total Pages: {total_pages} (University Spec: 25-40 pages)")


if __name__ == '__main__':
    output_path = os.getenv('REPORT_OUTPUT', 'reports/Minor_Project_Report_Nifty100_CSE.pdf')
if __name__ == "__main__":
    output_path = os.getenv("REPORT_OUTPUT", "reports/Minor_Project_Report_Nifty100_CSE.pdf")
    build_minor_project_report(output_path)
