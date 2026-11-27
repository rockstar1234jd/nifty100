"""
generate_viva_guide.py
Generates the comprehensive Viva Defense & Examiner Preparation Master Guide PDF.

Output: reports/VIVA_EXAMINER_PREPARATION_GUIDE.pdf
Student: Aditya (B.Tech CSE 7th Sem)
Subject: Data Science / Minor Project (CSE 483C)
"""

import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvasViva(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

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

    def draw_decorations(self, page_count):
        if self._pageNumber > 1:
            self.saveState()
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(colors.HexColor('#1E3A8A'))
            self.drawString(54, A4[1] - 36, "VIVA VOCE & EXTERNAL EXAMINER DEFENSE MASTER GUIDE")
            self.setFont("Helvetica", 8)
            self.setFillColor(colors.HexColor('#64748B'))
            self.drawRightString(A4[0] - 54, A4[1] - 36, "Nifty 100 Financial Intelligence Platform")
            self.setStrokeColor(colors.HexColor('#CBD5E1'))
            self.setLineWidth(0.6)
            self.line(54, A4[1] - 40, A4[0] - 54, A4[1] - 40)
            
            # Footer
            self.setFont("Helvetica", 8.5)
            self.drawCentredString(A4[0] / 2.0, 30, f"Page {self._pageNumber} of {page_count}")
            self.line(54, 42, A4[0] - 54, 42)
            self.restoreState()


def build_viva_guide_pdf(output_path: str):
    # Margins: 0.75" (54 pt) all around for high information density
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom styling
    title_style = ParagraphStyle(
        'VTitle',
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=4,
        alignment=1
    )

    sub_style = ParagraphStyle(
        'VSub',
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#475569'),
        spaceAfter=12,
        alignment=1
    )

    part_head = ParagraphStyle(
        'PartHead',
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.white,
        spaceBefore=10,
        spaceAfter=8,
        keepWithNext=True
    )

    sec_head = ParagraphStyle(
        'SecHead',
        fontName='Helvetica-Bold',
        fontSize=11.5,
        leading=15,
        textColor=colors.HexColor('#1E3A8A'),
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'VBody',
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor('#1E293B'),
        spaceAfter=4
    )

    script_box = ParagraphStyle(
        'ScriptBox',
        fontName='Helvetica-Oblique',
        fontSize=8.5,
        leading=12.5,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=4
    )

    qa_q = ParagraphStyle(
        'QA_Q',
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12.5,
        textColor=colors.HexColor('#0F2942'),
        spaceBefore=6,
        spaceAfter=2,
        keepWithNext=True
    )

    qa_a = ParagraphStyle(
        'QA_A',
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor('#334155'),
        spaceAfter=5
    )

    tip_style = ParagraphStyle(
        'TipStyle',
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor('#065F46')
    )

    table_header_style = ParagraphStyle(
        'VTableHeader',
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.white,
        alignment=1
    )

    table_cell_style = ParagraphStyle(
        'VTableCell',
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor('#1E293B')
    )

    story = []

    # ── TITLE BANNER ─────────────────────────────────────────────────────────
    story.append(Paragraph("<b>🎓 VIVA VOCE &amp; EXTERNAL EXAMINER DEFENSE GUIDE</b>", title_style))
    story.append(Paragraph("<b>NIFTY 100 FINANCIAL INTELLIGENCE PLATFORM</b> | Candidate: <b>ADITYA</b> (CSE 7th Sem, DCRUST)", sub_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#1E3A8A'), spaceBefore=2, spaceAfter=8))

    # ── PART 1: INTRO STRATEGY ───────────────────────────────────────────────
    def make_banner(text, bg_color='#1E3A8A'):
        t = Table([[Paragraph(f"<b>{text}</b>", part_head)]], colWidths=[A4[0] - 108])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor(bg_color)),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ]))
        return t

    story.append(make_banner("PART 1: THE WINNING SELF-INTRODUCTION (KAISE AUR KAB BOLNA HAI)", '#0F172A'))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>1.1 Exact Timing (Kab Bolna Shuru Karein)</b>", sec_head))
    story.append(Paragraph(
        "• <b>Wait for the Cue:</b> Jab examiner lab me table pe baithe, attendance check kare, aur bole: <i>'Yes Aditya, tell me about your project'</i> ya <i>'Start your demonstration'</i>.<br/>"
        "• <b>Never Interrupt:</b> Agar examiner file dekh raha hai, beech me mat bolo. Jab examiner tumhari taraf dekhe, greet with a polite smile: <i>'Good morning Sir/Ma'am. May I begin with a brief 60-second overview of my project?'</i><br/>"
        "• <b>Body Language:</b> Stand upright, confident shoulders, no hands in pockets or arms crossed. Look directly into the examiner's eyes. Keep laptop screen angled so both you and the examiner see the dashboard clearly.",
        body_style
    ))

    story.append(Paragraph("<b>1.2 The 30-Second Elevator Pitch (Word-for-Word Memorization)</b>", sec_head))
    story.append(Table([[Paragraph(
        "“Good morning Sir. My project is the <b>Nifty 100 Financial Intelligence Platform</b> — an automated, end-to-end Data Science system that analyzes 10+ years of longitudinal financial data across 92 enterprise corporations on the National Stock Exchange.<br/><br/>"
        "The system automates ETL data ingestion with <b>14 Data Quality rules</b>, computes <b>20+ vectorized financial ratios</b>, deploys <b>unsupervised KMeans machine learning</b> to discover corporate behavioral archetypes, and flags <b>forensic cash flow distress risks</b>. It compresses a manual 4-hour per company fundamental analysis into an instantaneous <b>2-second automated workflow</b>.”",
        script_box
    )]], colWidths=[A4[0] - 108], style=[
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#EFF6FF')),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#93C5FD')),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(Spacer(1, 4))

    story.append(Paragraph("<b>1.3 The 2-Minute In-Depth Technical Pitch (Agar Examiner Bole 'Explain in detail')</b>", sec_head))
    story.append(Table([[Paragraph(
        "“Sir, to solve the problem of fragmented and error-prone financial statement analysis, I engineered a modular 6-tier architecture:<br/><br/>"
        "<b>1. ETL & Data Integrity:</b> We ingest multi-sheet filings for 92 companies over 10+ years (1,100+ records) into a relational SQLite data warehouse. We enforce <b>14 automated Data Quality rules</b> with sector-median imputation for missing values.<br/>"
        "<b>2. Quantitative Ratio Engine:</b> We calculate 20+ profitability, leverage, and efficiency ratios, alongside multi-period 3, 5, and 10-year compound annual growth rates (CAGR) with mathematical division-by-zero safeguards.<br/>"
        "<b>3. Machine Learning Archetypes:</b> We feed standardized features [ROCE, D/E, Revenue CAGR, OPM, FCF] into an <b>unsupervised KMeans clustering algorithm (k=5)</b> to identify distinct corporate archetypes like 'Quality Leaders' and 'Capital Intensive Compounders'.<br/>"
        "<b>4. Forensic Earnings Quality:</b> We compare Operating Cash Flow against reported Net Profit to flag accrual-driven paper earnings and issue early-warning distress alerts when cash burn is funded by external borrowing.<br/>"
        "<b>5. Executive Web Dashboard:</b> We built a 9-screen responsive Streamlit dashboard with Plotly charts and <code>@st.cache_data</code> optimization, reducing page latency from 8s to under 1.5s.<br/>"
        "<b>6. ReportLab PDF Generation:</b> We compiled an on-demand institutional 2-page PDF tearsheet generator producing publication-grade reports for all 92 companies.”",
        script_box
    )]], colWidths=[A4[0] - 108], style=[
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8FAFC')),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#CBD5E1')),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(Spacer(1, 6))

    # ── PART 2: LIVE DEMO PLAYBOOK ───────────────────────────────────────────
    story.append(make_banner("PART 2: LIVE DEMO WALKTHROUGH PLAYBOOK (WHAT TO CLICK & SHOW)", '#1E3A8A'))
    story.append(Spacer(1, 6))

    steps_data = [
        [Paragraph("<b>Step / Action</b>", table_header_style), Paragraph("<b>Screen to Click</b>", table_header_style), Paragraph("<b>Exact Demonstration Dialogue (What to Say)</b>", table_header_style)],
        [
            Paragraph("<b>Step 1: Context</b>", table_cell_style),
            Paragraph("<b>Home Screen</b> (`01_home.py`)", table_cell_style),
            Paragraph("“Sir, here on the Home screen, you see our executive universe of 92 Nifty 100 enterprises. We have 6 high-level KPIs, sector breakdown across 11 sectors, and our Composite Quality Score ranking top compounders. Notice that every metric dynamically recalculates when changing the fiscal year.”", table_cell_style)
        ],
        [
            Paragraph("<b>Step 2: Deep Dive</b>", table_cell_style),
            Paragraph("<b>Company Profile</b> (`02_profile.py`)", table_cell_style),
            Paragraph("“Now let's select a blue-chip company like <b>TCS</b>. Instantly, the dashboard renders its 10-year revenue and profit trajectory, ROCE trend lines, and automated Pros/Cons badges generated by our heuristic NLP engine.”", table_cell_style)
        ],
        [
            Paragraph("<b>Step 3: Screening</b>", table_cell_style),
            Paragraph("<b>Stock Screener</b> (`03_screener.py`)", table_cell_style),
            Paragraph("“For institutional screening, we provide 10 multi-metric sliders and 6 pre-configured presets. Clicking <b>'Quality Leaders'</b> filters the entire universe in real-time for companies with ROCE > 20%, D/E < 0.5×, and positive free cash flows, with instant CSV export.”", table_cell_style)
        ],
        [
            Paragraph("<b>Step 4: Star ML Feature</b>", table_cell_style),
            Paragraph("<b>Machine Learning</b> (`09_machine_learning.py`)", table_cell_style),
            Paragraph("“This is our core Data Science module. We applied <b>unsupervised KMeans clustering (k=5)</b> with StandardScaler. On this 2D scatter plot, you can see how companies naturally separate into 5 archetypes. We also compute exact Euclidean centroid distances. In Tab 2, our forensic engine compares Operating Cash Flow against Net Profit to detect accrual manipulation and early-warning distress signals.”", table_cell_style)
        ],
        [
            Paragraph("<b>Step 5: Deliverable</b>", table_cell_style),
            Paragraph("<b>Reports Screen</b> (`08_reports.py`)", table_cell_style),
            Paragraph("“Finally, we integrated a Python ReportLab compiler. With one click, an analyst can download a publication-grade, 2-page Institutional Tearsheet PDF with complete 5-year financials and forensic ratings.”", table_cell_style)
        ],
    ]
    st_table = Table(steps_data, colWidths=[70, 105, 310])
    st_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(st_table)
    
    story.append(PageBreak())

    # ── PART 3: MUST-KNOW CHEAT SHEET ────────────────────────────────────────
    story.append(make_banner("PART 3: CORE TECHNICAL CONCEPT CHEAT SHEET (MUST-KNOW FORMULAS)", '#0F172A'))
    story.append(Spacer(1, 6))

    cheat_data = [
        [Paragraph("<b>Concept / Metric</b>", table_header_style), Paragraph("<b>Mathematical Formula / Definition</b>", table_header_style), Paragraph("<b>Why It Matters in Data Science / Viva</b>", table_header_style)],
        [
            Paragraph("<b>ROCE (%)</b>", table_cell_style),
            Paragraph("<code>EBIT / (Total Assets - Current Liabilities) × 100</code>", table_cell_style),
            Paragraph("Measures capital productivity independent of debt structure. Superior to ROE.", table_cell_style)
        ],
        [
            Paragraph("<b>Free Cash Flow (FCF)</b>", table_cell_style),
            Paragraph("<code>CFO - Capex (Capital Expenditure)</code>", table_cell_style),
            Paragraph("True disposable cash available to pay dividends, repurchase shares, or retire debt.", table_cell_style)
        ],
        [
            Paragraph("<b>5-Yr Revenue CAGR</b>", table_cell_style),
            Paragraph("<code>[(Rev_2024 / Rev_2019) ^ (1/5)] - 1</code>", table_cell_style),
            Paragraph("Compound growth rate smoothing annual volatility. Guarded against negative bases.", table_cell_style)
        ],
        [
            Paragraph("<b>StandardScaler</b>", table_cell_style),
            Paragraph("<code>z = (x - μ) / σ</code> (Mean=0, Std=1)", table_cell_style),
            Paragraph("Prevents high-scale variables (e.g. FCF in crores) from dominating Euclidean distance.", table_cell_style)
        ],
        [
            Paragraph("<b>KMeans Clustering</b>", table_cell_style),
            Paragraph("Minimizes: <code>Σ ||x_i - μ_k||^2</code>", table_cell_style),
            Paragraph("Unsupervised partitioning into k=5 archetypes based on centroid convergence.", table_cell_style)
        ],
        [
            Paragraph("<b>Sector-Median Imputation</b>", table_cell_style),
            Paragraph("<code>Impute(x_null) = Median(x_sector)</code>", table_cell_style),
            Paragraph("Maintains sector-specific margin and leverage characteristics without distorting distribution.", table_cell_style)
        ],
        [
            Paragraph("<b>CFO / PAT Conversion</b>", table_cell_style),
            Paragraph("<code>CFO Quality = CFO / Net Profit</code>", table_cell_style),
            Paragraph("Ratio < 0.5 indicates aggressive accrual accounting or poor customer cash collection.", table_cell_style)
        ],
        [
            Paragraph("<b>Streamlit Caching</b>", table_cell_style),
            Paragraph("<code>@st.cache_data(ttl=600)</code>", table_cell_style),
            Paragraph("Stores immutable query results in memory for 10 minutes; drops latency from 8s to 1.4s.", table_cell_style)
        ],
    ]
    ch_table = Table(cheat_data, colWidths=[95, 175, 215])
    ch_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E3A8A')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(ch_table)
    story.append(Spacer(1, 6))

    # ── PART 4: 45+ EXAMINER QUESTIONS & ANSWERS ─────────────────────────────
    story.append(make_banner("PART 4: TOP 45 EXAMINER QUESTIONS & MODEL HIGH-SCORING ANSWERS", '#1E3A8A'))
    story.append(Spacer(1, 6))

    qa_list = [
        # SECTION A: General & Ice-Breakers
        ("Q1: What is the primary real-world objective of your project?",
         "“Sir, the objective is to eliminate manual friction in fundamental equity analysis across 92 Nifty 100 companies. By automating data ingestion, calculation of 20+ financial ratios, unsupervised ML archetype clustering, and forensic distress detection, we cut analysis time by 99% while enforcing 14 automated Data Quality validation rules.”"),
        
        ("Q2: Why did you specifically choose the Nifty 100 Index instead of Nifty 50 or broad market?",
         "“Sir, Nifty 50 represents mostly mega-caps, whereas Nifty 100 captures both premier large-caps and high-growth mid-caps, representing over 70% of India's market capitalization across 11 diverse sectors. This provides sufficient variance to evaluate machine learning clustering and sector-relative peer scoring.”"),
         
        ("Q3: What was your personal contribution in this project?",
         "“Sir, I built the entire end-to-end pipeline: the ETL ingestion script, the 14 Data Quality validation engine, the vectorized ratio and CAGR computation algorithms, the KMeans clustering model in Scikit-Learn, the 9-screen Streamlit dashboard with Plotly charts, and the ReportLab PDF compilation engine.”"),

        ("Q4: What are the 6 sprints mentioned in your documentation?",
         "“Sir, we structured development into 6 sprints: Sprint 1 for ETL and database schema; Sprint 2 for the financial ratio engine and CAGR; Sprint 3 for the stock screener and peer radar charts; Sprint 4 for the Streamlit dashboard; Sprint 5 for machine learning clustering and cash flow forensics; and Sprint 6 for automated testing and PDF reporting.”"),

        # SECTION B: Data Engineering & ETL
        ("Q5: Why did you choose SQLite instead of MySQL, PostgreSQL, or MongoDB?",
         "“Sir, SQLite is an embedded, serverless, zero-configuration relational database engine with full ACID compliance. For our dataset of 92 companies × 10 years (approx. 1,100 records and 15 MB), SQLite runs in-process with near-zero latency (microseconds) and zero server maintenance overhead. For multi-tenant cloud scaling, the schema easily migrates to PostgreSQL.”"),

        ("Q6: How do you handle missing or incomplete historical records?",
         "“Sir, rather than dropping records or imputing with zero—which distorts financial ratios—we implemented Sector-Median Imputation (DQ-13). For example, if an IT company has a missing margin, we impute the median margin of the IT sector, preserving industry-specific financial characteristics.”"),

        ("Q7: Explain any 3 of your 14 Data Quality (DQ) rules.",
         "“Sir: DQ-05 verifies the Balance Sheet Identity: Total Assets must equal Total Equity + Total Liabilities within a 1% floating-point tolerance. DQ-07 validates that ROE falls within a plausible economic range of -100% to +200%. DQ-14 identifies banking and financial entities to bypass standard Debt-to-Equity thresholds, since high leverage is their core operating model.”"),

        ("Q8: How do you prevent division-by-zero errors in your financial calculations?",
         "“Sir, in companies with zero debt (Debt-Free), calculating Interest Coverage Ratio (EBIT / Interest) yields a division by zero. We handle this vectorially: if debt is zero or interest is zero, the engine automatically flags the company as 'Debt-Free' and assigns an infinite/exempt status rather than crashing.”"),

        # SECTION C: Machine Learning & Forensics
        ("Q9: Why did you use KMeans clustering instead of supervised learning algorithms like Random Forest?",
         "“Sir, publicly traded companies do not come with pre-assigned human labels indicating whether they are 'Quality Compounders' or 'Capital Intensive Reinvestors'. Because we wanted to discover natural, unbiased groupings based on underlying cash and profitability behavior, unsupervised KMeans clustering was the ideal choice.”"),

        ("Q10: Why was StandardScaler mandatory before running KMeans?",
         "“Sir, KMeans relies on Euclidean distance: d = sqrt(sum((x_i - y_i)^2)). Our raw features have completely different scales—for example, Free Cash Flow is in thousands of crores, whereas Debt-to-Equity is between 0 and 5. Without StandardScaler (z = (x - mean)/std), Free Cash Flow would dominate 99% of the distance calculation. Scaling brings all features to zero mean and unit variance.”"),

        ("Q11: How did you select k=5 as the number of clusters?",
         "“Sir, we evaluated k from 2 to 10 using the Elbow Method (tracking Within-Cluster Sum of Squares, WCSS) and Silhouette Score analysis. The elbow curve exhibited a sharp inflection point at k=5, where the silhouette score was maximized while yielding 5 distinct, commercially interpretable business archetypes.”"),

        ("Q12: What does 'Distance from Centroid' represent in your dashboard?",
         "“Sir, the centroid represents the mathematical center of gravity of an archetype. A company with a small distance (0.1 to 0.4) is a textbook representative of that cluster. A company with a large distance (>1.5) is a hybrid or transition company exhibiting traits of multiple archetypes.”"),

        ("Q13: How does your Forensic Cash Flow Quality detection work?",
         "“Sir, Net Profit is subject to accrual accounting adjustments (like revenue recognized before cash receipt). Operating Cash Flow (CFO) reflects actual cash collected. If Net Profit is high but CFO is low or negative, our engine flags an 'Accrual Risk', alerting analysts to potential earnings manipulation or uncollectible receivables.”"),

        ("Q14: What is your Early-Warning Distress Alert condition?",
         "“Sir, an alert is triggered when a company exhibits negative Operating Cash Flow (CFO < 0) while simultaneously raising external debt or equity (CFF > 0). Burning cash from daily operations and surviving on external borrowings is a classic early-stage bankruptcy signal.”"),

        # SECTION D: Dashboard & Performance
        ("Q15: How did you optimize Streamlit performance for large datasets?",
         "“Sir, Streamlit reruns the script on every user interaction. To prevent repeated SQLite disk I/O and matrix re-computations, we wrapped database queries with Streamlit's <code>@st.cache_data(ttl=600)</code> decorator. This reduced page transition latency from 8.2 seconds to under 1.4 seconds.”"),

        ("Q16: How does the ReportLab PDF generator work?",
         "“Sir, we built a Python ReportLab engine using <code>SimpleDocTemplate</code> and a two-pass <code>NumberedCanvas</code>. It queries SQLite for 5-year financials, ML archetypes, and forensic flags, and compiles a vector-perfect, two-page institutional tearsheet PDF on the fly.”"),

        # SECTION E: Trap Questions & Deflections
        ("Q17: TRAP QUESTION: Why didn't you use Deep Learning or LSTMs for stock price prediction?",
         "“Sir, stock price prediction via LSTM suffers from low signal-to-noise ratio and non-stationarity, leading to overfitting. Our project focuses on fundamental equity analysis, forensic accounting, and corporate health evaluation over 10-year horizons, which is what institutional investors prioritize. However, multi-quarter revenue forecasting via LSTM is an excellent extension we noted in our Future Scope.”"),

        ("Q18: TRAP QUESTION: What if a company has negative revenue growth? Does your CAGR formula crash?",
         "“Sir, CAGR is mathematically undefined if the beginning or ending value is negative (due to fractional exponent of negative numbers). Our code explicitly checks for negative bases: if detected, it flags the record as undefined and falls back to absolute year-over-year percentage change, preventing math domain errors.”")
    ]

    for q, a in qa_list:
        story.append(Paragraph(f"<b>{q}</b>", qa_q))
        story.append(Paragraph(a, qa_a))

    story.append(Spacer(1, 8))

    # ── PART 5: CRISIS MANAGEMENT ────────────────────────────────────────────
    story.append(make_banner("PART 5: CRISIS MANAGEMENT & DEFLECTION TECHNIQUES", '#0F172A'))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>5.1 Agar Examiner Ne Aisa Sawal Pucha Jo Bilkul Nahi Aata (What to Do)</b>", sec_head))
    story.append(Paragraph(
        "• <b>Never Guess or Lie:</b> Examiner tumse zyada experienced hai. Agar galat bolenge toh pakde jaoge.<br/>"
        "• <b>Golden Script to Deflect Gracefully:</b><br/>"
        "<i>“Sir, that is a very insightful point. In our current implementation, we focused on the unsupervised fundamental clustering and forensic cash flow rules. While I haven't explored that specific algorithm/methodology yet, it is a great avenue to incorporate into our future scope, and I will definitely read more about it.”</i><br/>"
        "• <b>Steer to Your Strength:</b> Immediately redirect to a feature you built: <i>“Would you like me to demonstrate how our 14 automated Data Quality rules or the KMeans centroid distance calculation works?”</i>",
        body_style
    ))

    # Build PDF
    doc.build(story, canvasmaker=NumberedCanvasViva)
    print(f"✅ Viva Preparation Guide successfully compiled at: {output_path}")


if __name__ == '__main__':
    out_path = 'reports/VIVA_EXAMINER_PREPARATION_GUIDE.pdf'
    build_viva_guide_pdf(out_path)
