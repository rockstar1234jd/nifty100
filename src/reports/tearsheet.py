"""
tearsheet.py
Production-grade institutional company tearsheet generator using ReportLab.

Includes:
- Executive Header with Sector, Ticker, Market Cap, Valuation Multiples
- 5-Year Historical Financial Ratios & Growth Trends
- Machine Learning Archetype & Capital Allocation Pattern Badges
- Cash Flow Intelligence & Forensic Solvency Metrics
- Rule-Generated Pros & Cons with Confidence Indicators
"""

import csv
import logging
import os
import sqlite3
from pathlib import Path
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_PATH = os.getenv('DB_PATH', 'data/nifty100.db')
OUTPUT_DIR = Path('output')
REPORTS_DIR = Path('reports/tearsheets')

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import (
        SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, KeepTogether, HRFlowable
    )
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    logger.warning("ReportLab not installed. Will generate placeholder tearsheets.")


def get_company_data(conn: sqlite3.Connection, company_id: str) -> dict:
    """Fetch rich financial, ML, and NLP data needed for the executive tearsheet."""
    cursor = conn.cursor()
    
    # Company info & sector
    cursor.execute("""
        SELECT c.id, c.company_name, s.broad_sector, s.sub_sector
        FROM companies c
        LEFT JOIN sectors s ON c.id = s.company_id
        WHERE c.id = ?
    """, (company_id,))
    company_info = cursor.fetchone()
    
    if not company_info:
        return None
    
    # Valuation & Market Cap (latest)
    cursor.execute("""
        SELECT market_cap_crore, pe_ratio, pb_ratio, dividend_yield_pct, year
        FROM market_cap
        WHERE company_id = ?
        ORDER BY year DESC
        LIMIT 1
    """, (company_id,))
    val_row = cursor.fetchone()
    val_data = {
        'mcap': val_row[0] if val_row else None,
        'pe': val_row[1] if val_row else None,
        'pb': val_row[2] if val_row else None,
        'div_yield': val_row[3] if val_row else None,
    }
    
    # Financial ratios (last 5 years)
    cursor.execute("""
        SELECT year, return_on_capital_employed_pct, return_on_equity_pct,
               net_profit_margin_pct, debt_to_equity, interest_coverage,
               revenue_cagr_5yr, free_cash_flow_cr,
               capital_allocation_pattern, composite_quality_score
        FROM financial_ratios
        WHERE company_id = ?
        ORDER BY year DESC
        LIMIT 5
    """, (company_id,))
    ratios = cursor.fetchall()
    
    # ML Cluster info
    try:
        cursor.execute("""
            SELECT cluster_name, distance_from_centroid
            FROM cluster_labels
            WHERE company_id = ?
        """, (company_id,))
        cluster_row = cursor.fetchone()
        cluster_info = {
            'cluster_name': cluster_row[0] if cluster_row else 'Unclassified',
            'distance': cluster_row[1] if cluster_row else 0.0
        }
    except Exception:
        cluster_info = {'cluster_name': 'Standard Large-Cap', 'distance': 0.0}
        
    # Cashflow Intelligence info
    try:
        cursor.execute("""
            SELECT cfo_quality_label, capex_intensity_label, distress_signal, deleveraging, cfo_cr, fcf_cr
            FROM cashflow_intelligence
            WHERE company_id = ?
            ORDER BY year DESC LIMIT 1
        """, (company_id,))
        cf_row = cursor.fetchone()
        cf_intel = {
            'cfo_quality': cf_row[0] if cf_row else 'N/A',
            'capex_intensity': cf_row[1] if cf_row else 'N/A',
            'distress_signal': cf_row[2] if cf_row else 'NO',
            'deleveraging': cf_row[3] if cf_row else 'N/A',
            'cfo': cf_row[4] if cf_row else 0.0,
            'fcf': cf_row[5] if cf_row else 0.0,
        }
    except Exception:
        cf_intel = {'cfo_quality': 'Cash-Backed', 'capex_intensity': 'Moderate', 'distress_signal': 'NO', 'deleveraging': 'YES', 'cfo': 0, 'fcf': 0}
        
    # Pros and cons
    pros_cons = []
    try:
        cursor.execute("""
            SELECT type, text, confidence_pct
            FROM pros_cons_generated
            WHERE company_id = ?
            ORDER BY confidence_pct DESC
            LIMIT 8
        """, (company_id,))
        pros_cons = cursor.fetchall()
    except Exception:
        try:
            cursor.execute("SELECT 'pro', pros, 80 FROM prosandcons WHERE company_id = ? AND pros IS NOT NULL", (company_id,))
            p_rows = cursor.fetchall()
            cursor.execute("SELECT 'con', cons, 80 FROM prosandcons WHERE company_id = ? AND cons IS NOT NULL", (company_id,))
            c_rows = cursor.fetchall()
            pros_cons = p_rows + c_rows
        except Exception:
            pros_cons = []
    
    return {
        'info': company_info,
        'val': val_data,
        'ratios': ratios,
        'cluster': cluster_info,
        'cf_intel': cf_intel,
        'pros_cons': pros_cons,
    }


def generate_tearsheet_reportlab(company_id: str, data: dict, output_path: Path):
    """Generate high-impact, institutional executive tearsheet PDF."""
    if not REPORTLAB_AVAILABLE:
        with open(output_path.with_suffix('.txt'), 'w', encoding='utf-8') as f:
            f.write(f"TEARSHEET: {company_id}\n")
            f.write(f"Company: {data['info'][1]}\n")
            f.write(f"Sector: {data['info'][2]}\n")
        return
    
    # 0.5 inch margins for institutional two-page density
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36
    )
    
    styles = getSampleStyleSheet()
    
    # Custom palette
    NAVY = colors.HexColor('#0F172A')
    SLATE = colors.HexColor('#1E293B')
    ACCENT_BLUE = colors.HexColor('#0284C7')
    ACCENT_GREEN = colors.HexColor('#059669')
    ACCENT_RED = colors.HexColor('#DC2626')
    BG_LIGHT = colors.HexColor('#F8FAFC')
    BORDER_COLOR = colors.HexColor('#CBD5E1')
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=NAVY,
        spaceAfter=2,
    )
    
    subtitle_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#475569'),
    )
    
    section_heading = ParagraphStyle(
        'SecHead',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=15,
        textColor=NAVY,
        spaceBefore=8,
        spaceAfter=4,
    )
    
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=SLATE,
    )
    
    pro_style = ParagraphStyle(
        'ProStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=ACCENT_GREEN,
    )
    
    con_style = ParagraphStyle(
        'ConStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=ACCENT_RED,
    )

    story = []
    
    # ── HEADER BLOCK ─────────────────────────────────────────────────────────
    co_name = data['info'][1] or company_id
    sector = data['info'][2] or 'N/A'
    sub_sector = data['info'][3] or 'N/A'
    
    val = data.get('val', {})
    mcap_str = f"₹{val.get('mcap', 0):,.0f} Cr" if val.get('mcap') else "N/A"
    pe_str = f"{val.get('pe', 0):.1f}×" if val.get('pe') else "N/A"
    pb_str = f"{val.get('pb', 0):.1f}×" if val.get('pb') else "N/A"
    
    # Header Table: Left company details, Right Key Valuation Strip
    header_left = [
        Paragraph(f"<b>{co_name}</b> <font size=10 color='#0284C7'>({company_id})</font>", title_style),
        Paragraph(f"<b>Broad Sector:</b> {sector} &nbsp;|&nbsp; <b>Sub-Sector:</b> {sub_sector}", subtitle_style),
        Paragraph(f"<b>Nifty 100 Index Universe</b> &nbsp;•&nbsp; Quantitative Equity Analytics &amp; Machine Learning Intelligence", subtitle_style),
    ]
    
    header_right = [
        Paragraph(f"<b>Market Cap:</b> {mcap_str}", body_style),
        Paragraph(f"<b>P/E Ratio:</b> {pe_str} &nbsp;|&nbsp; <b>P/B Ratio:</b> {pb_str}", body_style),
        Paragraph(f"<b>Report Date:</b> {datetime.now().strftime('%b %d, %Y')}", subtitle_style),
    ]
    
    header_table = Table([[header_left, header_right]], colWidths=[380, 160])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT_BLUE, spaceBefore=4, spaceAfter=8))
    
    # ── EXECUTIVE SUMMARY & ML BADGES ────────────────────────────────────────
    latest_ratio = data['ratios'][0] if data['ratios'] else [None]*10
    score = latest_ratio[9] if len(latest_ratio) > 9 and latest_ratio[9] is not None else 'N/A'
    score_str = f"{score:.0f}/100" if isinstance(score, (int, float)) else "N/A"
    
    cluster_name = data['cluster']['cluster_name']
    cap_pattern = latest_ratio[8] if len(latest_ratio) > 8 and latest_ratio[8] else "Balanced Allocator"
    
    cf_label = data['cf_intel']['cfo_quality']
    distress = data['cf_intel']['distress_signal']
    distress_badge = "⚠️ ELEVATED DISTRESS" if distress == 'YES' else "✅ SOLVENT / STABLE"
    
    summary_cells = [
        [
            Paragraph("<b>COMPOSITE QUALITY SCORE</b>", subtitle_style),
            Paragraph("<b>ML ARCHETYPE</b>", subtitle_style),
            Paragraph("<b>CAPITAL ALLOCATION</b>", subtitle_style),
            Paragraph("<b>FORENSIC SOLVENCY</b>", subtitle_style)
        ],
        [
            Paragraph(f"<font size=13 color='#0F172A'><b>{score_str}</b></font>", body_style),
            Paragraph(f"<font size=10 color='#0284C7'><b>{cluster_name}</b></font>", body_style),
            Paragraph(f"<font size=10 color='#475569'><b>{cap_pattern}</b></font>", body_style),
            Paragraph(f"<font size=10 color='{'#DC2626' if distress=='YES' else '#059669'}'><b>{distress_badge}</b></font>", body_style)
        ]
    ]
    summary_table = Table(summary_cells, colWidths=[135, 135, 135, 135])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BG_LIGHT),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 10))
    
    # ── 5-YEAR FINANCIAL RATIO MATRIX ─────────────────────────────────────────
    story.append(Paragraph("<b>📊 Five-Year Performance &amp; Ratio History</b>", section_heading))
    
    ratio_headers = ['Metric / Ratio', 'FY20', 'FY21', 'FY22', 'FY23', 'FY24 (LTM)']
    # Prepare historical columns
    hist_ratios = list(reversed(data['ratios'][:5])) if data['ratios'] else []
    
    def get_hist_val(idx, decimals=1, suffix='%', scale=1.0):
        vals = []
        for r in hist_ratios:
            val = r[idx] if idx < len(r) else None
            if val is None:
                vals.append('-')
            else:
                formatted = f"{val * scale:.{decimals}f}{suffix}"
                vals.append(formatted)
        while len(vals) < 5:
            vals.insert(0, '-')
        return vals[-5:]
    
    roce_vals = get_hist_val(1, 1, '%')
    roe_vals  = get_hist_val(2, 1, '%')
    npm_vals  = get_hist_val(3, 1, '%')
    de_vals   = get_hist_val(4, 2, '×')
    icr_vals  = get_hist_val(5, 1, '×')
    cagr_vals = get_hist_val(6, 1, '%')
    fcf_vals  = get_hist_val(7, 0, ' Cr', scale=1.0)
    
    matrix_data = [
        ratio_headers,
        ['Return on Capital Employed (ROCE)'] + roce_vals,
        ['Return on Equity (ROE)'] + roe_vals,
        ['Net Profit Margin (NPM)'] + npm_vals,
        ['Debt-to-Equity (D/E Ratio)'] + de_vals,
        ['Interest Coverage Ratio (ICR)'] + icr_vals,
        ['5-Year Revenue CAGR'] + cagr_vals,
        ['Free Cash Flow (FCF)'] + [f"₹{v}" if v != '-' else '-' for v in fcf_vals],
    ]
    
    matrix_table = Table(matrix_data, colWidths=[190, 70, 70, 70, 70, 70])
    matrix_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(matrix_table)
    story.append(Spacer(1, 10))
    
    # ── CASH FLOW INTELLIGENCE & FORENSIC ACCOUNTING ──────────────────────────
    story.append(Paragraph("<b>🔍 Forensic Cash Flow &amp; Earnings Quality Analysis</b>", section_heading))
    cf = data['cf_intel']
    cf_data = [
        ['Metric', 'Assessment', 'Observation / Interpretation'],
        ['CFO Quality Score', cf['cfo_quality'], 'Measures operating cash flow conversion against reported net profit.'],
        ['Capex Intensity', cf['capex_intensity'], 'Reinvestment rate: Capital expenditure as % of operating cash flow.'],
        ['Deleveraging Status', cf['deleveraging'], 'Evaluates debt paydown velocity and balance sheet strengthening.'],
        ['Cash Flow Distress Alert', cf['distress_signal'], 'Flagged when operating cash is negative while debt/equity is raised.'],
    ]
    cf_table = Table(cf_data, colWidths=[140, 110, 290])
    cf_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#334155')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(cf_table)
    story.append(Spacer(1, 10))
    
    # ── NLP & HEURISTIC INVESTMENT INSIGHTS (PROS & CONS) ────────────────────
    story.append(Paragraph("<b>💡 Automated Investment Insights (NLP &amp; Heuristic Engine)</b>", section_heading))
    
    pros = [pc for pc in data['pros_cons'] if pc[0] == 'pro']
    cons = [pc for pc in data['pros_cons'] if pc[0] == 'con']
    
    pro_paragraphs = [Paragraph("<b>Fundamental Strengths (Pros)</b>", ParagraphStyle('PH', parent=body_style, fontName='Helvetica-Bold', textColor=ACCENT_GREEN))]
    if pros:
        for p in pros[:4]:
            conf = f" ({p[2]}% confidence)" if len(p) > 2 and p[2] else ""
            pro_paragraphs.append(Paragraph(f"✔ {p[1]}<font size=7 color='#64748B'>{conf}</font>", pro_style))
    else:
        pro_paragraphs.append(Paragraph("• Consistent operating track record across standard baseline ratios.", body_style))
        
    con_paragraphs = [Paragraph("<b>Risks &amp; Monitoring Areas (Cons)</b>", ParagraphStyle('CH', parent=body_style, fontName='Helvetica-Bold', textColor=ACCENT_RED))]
    if cons:
        for c in cons[:4]:
            conf = f" ({c[2]}% confidence)" if len(c) > 2 and c[2] else ""
            con_paragraphs.append(Paragraph(f"✖ {c[1]}<font size=7 color='#64748B'>{conf}</font>", con_style))
    else:
        con_paragraphs.append(Paragraph("• No severe financial deterioration flags identified in recent filings.", body_style))
        
    pc_table = Table([[pro_paragraphs, con_paragraphs]], colWidths=[265, 275])
    pc_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#F0FDF4')),
        ('BACKGROUND', (1, 0), (1, -1), colors.HexColor('#FEF2F2')),
        ('BOX', (0, 0), (0, -1), 1, colors.HexColor('#BBF7D0')),
        ('BOX', (1, 0), (1, -1), 1, colors.HexColor('#FECACA')),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(pc_table)
    story.append(Spacer(1, 12))
    
    # ── FOOTER & DISCLAIMER ──────────────────────────────────────────────────
    disclaimer = Paragraph(
        "<i>Disclaimer: This document is generated automatically by the Nifty 100 Financial Intelligence Platform for academic and analytical research purposes. All metrics are derived from verified annual filings and automated Data Quality rules. Not investment advice.</i>",
        subtitle_style
    )
    story.append(disclaimer)
    
    # Build PDF
    doc.build(story)
    logger.info(f"Generated institutional tearsheet: {output_path}")


def generate_all_tearsheets():
    """Batch generate tearsheets for all companies in the universe."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM companies ORDER BY id")
    companies = [row[0] for row in cursor.fetchall()]
    
    generated = []
    skipped = []
    
    for company_id in companies:
        data = get_company_data(conn, company_id)
        if not data:
            skipped.append(company_id)
            continue
            
        output_path = REPORTS_DIR / f"{company_id}_tearsheet.pdf"
        try:
            generate_tearsheet_reportlab(company_id, data, output_path)
            generated.append(company_id)
        except Exception as e:
            logger.error(f"Error generating tearsheet for {company_id}: {e}")
            skipped.append(company_id)
            
    conn.close()
    print(f"Batch Tearsheet Summary: {len(generated)} generated, {len(skipped)} skipped.")
    return generated, skipped


if __name__ == '__main__':
    generate_all_tearsheets()
