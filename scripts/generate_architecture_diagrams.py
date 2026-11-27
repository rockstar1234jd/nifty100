"""
generate_architecture_diagrams.py
Generates crisp 300-DPI publication-grade DFD, ERD, System Architecture,
and empirical Machine Learning / Forensic Data Science figures directly
from `data/nifty100.db` for the formal Minor Project Report (CSE 483C).
"""
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
import pandas as pd

OUT_DIR = Path("reports/figures")
OUT_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = "data/nifty100.db"

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8


def _box(ax, x, y, w, h, title, subtitle="", fc="#EFF6FF", ec="#1D4ED8", title_color="#0F172A", sub_color="#334155", title_fs=10, sub_fs=8, lw=1.6, radius=0.02):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.01,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
    )
    ax.add_patch(patch)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.65, title, ha="center", va="center", fontsize=title_fs, fontweight="bold", color=title_color, zorder=4)
        ax.text(x + w / 2, y + h * 0.30, subtitle, ha="center", va="center", fontsize=sub_fs, color=sub_color, zorder=4)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=title_fs, fontweight="bold", color=title_color, zorder=4)


def _arrow(ax, x1, y1, x2, y2, label="", color="#334155", rad=0.0, fs=7.8, label_offset=(0, 0)):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=7,head_width=4",
        connectionstyle=f"arc3,rad={rad}",
        color=color, linewidth=1.4, zorder=2
    )
    ax.add_patch(arr)
    if label:
        mx, my = (x1 + x2) / 2 + label_offset[0], (y1 + y2) / 2 + label_offset[1]
        ax.text(mx, my, label, ha="center", va="center", fontsize=fs, fontweight="bold", color="#1E293B",
                bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="#E2E8F0", lw=0.6), zorder=5)


def make_system_architecture():
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=300)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(5.5, 5.9, "Four-Tier Modular System Architecture — Nifty 100 Intelligence Platform",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#0F172A")

    # Tier backgrounds
    tiers = [
        (0.3, 4.45, 10.4, 1.15, "#F8FAFC", "#94A3B8", "TIER 1: DATA SOURCES & ETL INGESTION"),
        (0.3, 3.05, 10.4, 1.15, "#F0F9FF", "#0284C7", "TIER 2: VALIDATION (14 DQ RULES) & SQLITE WAREHOUSE"),
        (0.3, 1.55, 10.4, 1.25, "#F5F3FF", "#7C3AED", "TIER 3: QUANTITATIVE, MACHINE LEARNING & FORENSIC ENGINE"),
        (0.3, 0.15, 10.4, 1.15, "#ECFDF5", "#059669", "TIER 4: PRESENTATION, VISUALIZATION & REPORTING LAYER"),
    ]
    for x, y, w, h, fc, ec, lbl in tiers:
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                           facecolor=fc, edgecolor=ec, linewidth=1.2, linestyle="--", zorder=1)
        ax.add_patch(p)
        ax.text(x + 0.15, y + h - 0.14, lbl, ha="left", va="center", fontsize=8.2, fontweight="bold", color=ec, zorder=2)

    # Tier 1 boxes
    _box(ax, 0.6, 4.6, 2.8, 0.72, "Raw Financial Workbooks", "P&L, Balance Sheet, Cash Flow (92 Cos)", fc="#FFFFFF", ec="#64748B", title_fs=9.5, sub_fs=7.5)
    _box(ax, 4.1, 4.6, 2.8, 0.72, "Schema & Ticker Normalizer", "Regex Header Mapping + YYYY-03 ISO", fc="#FFFFFF", ec="#475569", title_fs=9.5, sub_fs=7.5)
    _box(ax, 7.6, 4.6, 2.8, 0.72, "BSE Filings & Market Cap", "Historical Valuation Multiples & Links", fc="#FFFFFF", ec="#64748B", title_fs=9.5, sub_fs=7.5)

    # Tier 2 boxes
    _box(ax, 0.6, 3.2, 4.3, 0.72, "14 Automated Data Quality (DQ) Rules", "Identity Checks, Bounds, Duplicate Guard, Imputation", fc="#E0F2FE", ec="#0369A1", title_fs=9.5, sub_fs=7.5)
    _box(ax, 5.6, 3.2, 4.8, 0.72, "SQLite 3 Relational Warehouse (nifty100.db)", "14+ Normalized Tables | 1,055+ Company-Year Rows", fc="#DBEAFE", ec="#1D4ED8", title_fs=9.5, sub_fs=7.5)

    # Tier 3 boxes
    _box(ax, 0.55, 1.72, 2.25, 0.78, "Vectorized Ratios & CAGR", "20+ Ratios, 3/5/10Y CAGR\nComposite Quality (0-100)", fc="#EDE9FE", ec="#6D28D9", title_fs=9, sub_fs=7.2)
    _box(ax, 3.05, 1.72, 2.35, 0.78, "K-Means Clustering (k=5)", "StandardScaler + Centroids\n5 Corporate Archetypes", fc="#EDE9FE", ec="#6D28D9", title_fs=9, sub_fs=7.2)
    _box(ax, 5.65, 1.72, 2.35, 0.78, "Cash Flow Forensics", "CFO vs PAT Accrual Risk\nEarly-Warning Distress", fc="#EDE9FE", ec="#6D28D9", title_fs=9, sub_fs=7.2)
    _box(ax, 8.25, 1.72, 2.2, 0.78, "NLP & Capital Classifier", "8 Allocation Patterns\n633 Pros/Cons Rules", fc="#EDE9FE", ec="#6D28D9", title_fs=9, sub_fs=7.2)

    # Tier 4 boxes
    _box(ax, 0.6, 0.3, 4.3, 0.72, "9-Screen Streamlit Executive Dashboard", "Plotly Charts, Radar, Treemap, Locomotive CSS UI", fc="#D1FAE5", ec="#047857", title_fs=9.5, sub_fs=7.5)
    _box(ax, 5.6, 0.3, 4.8, 0.72, "ReportLab 5.0 Institutional PDF Compiler", "On-Demand 2-Page Tearsheets (92 Enterprises)", fc="#D1FAE5", ec="#047857", title_fs=9.5, sub_fs=7.5)

    # Arrows
    _arrow(ax, 3.4, 4.96, 4.1, 4.96)
    _arrow(ax, 7.6, 4.96, 6.9, 4.96)
    _arrow(ax, 5.5, 4.6, 2.8, 3.92)
    _arrow(ax, 4.9, 3.56, 5.6, 3.56)
    for cx in [1.67, 4.22, 6.82, 9.35]:
        _arrow(ax, 8.0, 3.2, cx, 2.50, color="#6D28D9")
    _arrow(ax, 3.5, 1.72, 2.75, 1.02, color="#047857")
    _arrow(ax, 7.5, 1.72, 8.0, 1.02, color="#047857")

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_1_1_system_architecture.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def make_dfd_level0():
    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.2)
    ax.axis("off")

    ax.text(5.0, 3.9, "Data Flow Diagram — Level 0 (Context Diagram)",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#0F172A")

    # External Entities (Rectangles)
    _box(ax, 0.4, 2.35, 2.1, 0.9, "Corporate Financial\nFilings (Excel/BSE)", "P&L, BS, CF, Annual PDFs", fc="#F1F5F9", ec="#334155", radius=0.01)
    _box(ax, 0.4, 0.75, 2.1, 0.9, "NSE Market &\nSector Registry", "Market Cap, P/E, P/B, Peers", fc="#F1F5F9", ec="#334155", radius=0.01)

    # Central Process (Rounded circle/pill)
    circle = patches.Circle((5.0, 2.0), 1.15, facecolor="#DBEAFE", edgecolor="#1D4ED8", linewidth=2.2, zorder=3)
    ax.add_patch(circle)
    ax.text(5.0, 2.35, "0.0", ha="center", va="center", fontsize=11, fontweight="bold", color="#1E3A8A", zorder=4)
    ax.text(5.0, 1.90, "Nifty 100 Financial\nIntelligence\nPlatform", ha="center", va="center", fontsize=10, fontweight="bold", color="#0F172A", zorder=4)

    # Output External Entities
    _box(ax, 7.5, 2.35, 2.1, 0.9, "Equity Analyst /\nExternal Examiner", "Interactive Web UI", fc="#ECFDF5", ec="#047857", radius=0.01)
    _box(ax, 7.5, 0.75, 2.1, 0.9, "Investment\nCommittee", "2-Page PDF Tearsheets", fc="#ECFDF5", ec="#047857", radius=0.01)

    _arrow(ax, 2.5, 2.8, 3.92, 2.35, "Raw Statements\n(92 Companies)", label_offset=(0, 0.22))
    _arrow(ax, 2.5, 1.2, 3.92, 1.65, "Valuation & Sector\nMappings", label_offset=(0, -0.24))
    _arrow(ax, 6.08, 2.35, 7.5, 2.8, "Visualizations, Screener\n& ML Clusters", label_offset=(0, 0.22))
    _arrow(ax, 6.08, 1.65, 7.5, 1.2, "Compiled PDF Reports\n& Distress Alerts", label_offset=(0, -0.24))

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_2_1_dfd_level0.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def make_dfd_level1():
    fig, ax = plt.subplots(figsize=(11, 5.8), dpi=300)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5.8)
    ax.axis("off")

    ax.text(5.5, 5.5, "Data Flow Diagram — Level 1 (Subsystem Decomposition)",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#0F172A")

    # Processes
    _box(ax, 0.4, 3.9, 2.6, 0.95, "1.0 Data Ingestion\n& Normalization", "Regex + Fiscal YYYY-03", fc="#EFF6FF", ec="#2563EB", radius=0.12)
    _box(ax, 4.1, 3.9, 2.8, 0.95, "2.0 Data Quality\nValidation Engine", "14 Automated DQ Rules", fc="#EFF6FF", ec="#2563EB", radius=0.12)
    _box(ax, 8.0, 3.9, 2.6, 0.95, "3.0 Financial Ratio &\nCAGR Computation", "20+ Ratios + Quality Score", fc="#EFF6FF", ec="#2563EB", radius=0.12)

    # Data Store D1 (Open-ended rectangle style)
    ax.plot([3.3, 7.7], [2.85, 2.85], color="#0F172A", lw=1.8)
    ax.plot([3.3, 7.7], [2.35, 2.35], color="#0F172A", lw=1.8)
    ax.plot([3.3, 3.3], [2.35, 2.85], color="#0F172A", lw=1.8)
    ax.plot([3.95, 3.95], [2.35, 2.85], color="#0F172A", lw=1.2)
    ax.fill_between([3.3, 7.7], 2.35, 2.85, color="#FEF3C7", alpha=0.8)
    ax.text(3.62, 2.60, "D1", ha="center", va="center", fontsize=9.5, fontweight="bold", color="#92400E")
    ax.text(5.82, 2.60, "SQLite Data Warehouse (data/nifty100.db)", ha="center", va="center", fontsize=9.2, fontweight="bold", color="#0F172A")

    _box(ax, 0.4, 0.65, 2.7, 0.95, "4.0 Unsupervised ML\n& Peer Benchmarking", "KMeans (k=5) & Percentiles", fc="#F5F3FF", ec="#7C3AED", radius=0.12)
    _box(ax, 4.1, 0.65, 2.8, 0.95, "5.0 Forensic Audit &\nCapital Allocation", "CFO/PAT + 8 Regimes", fc="#F5F3FF", ec="#7C3AED", radius=0.12)
    _box(ax, 8.0, 0.65, 2.6, 0.95, "6.0 Streamlit UI &\nPDF Tearsheet Gen.", "9 Interactive Screens", fc="#ECFDF5", ec="#059669", radius=0.12)

    _arrow(ax, 3.0, 4.38, 4.1, 4.38, "Clean\nFrames")
    _arrow(ax, 6.9, 4.38, 8.0, 4.38, "Validated\nRecords")
    _arrow(ax, 5.5, 3.9, 5.5, 2.85, "Audit Trail &\nNormalized Rows", label_offset=(0.8, 0))
    _arrow(ax, 9.3, 3.9, 7.1, 2.85, "Computed Ratios\n& Scores", label_offset=(0.75, 0.05))
    _arrow(ax, 4.4, 2.35, 1.75, 1.6, "Feature Vectors", label_offset=(-0.55, 0.08))
    _arrow(ax, 5.5, 2.35, 5.5, 1.6, "Cash Flow &\nP&L History")
    _arrow(ax, 3.1, 1.12, 4.1, 1.12, "Cluster IDs")
    _arrow(ax, 6.9, 1.12, 8.0, 1.12, "Signals &\nInsights")
    _arrow(ax, 6.7, 2.35, 9.1, 1.6, "Cached Queries", label_offset=(0.55, 0.08))

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_2_2_dfd_level1.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def make_dfd_level2():
    fig, ax = plt.subplots(figsize=(11, 5.4), dpi=300)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5.4)
    ax.axis("off")

    ax.text(5.5, 5.1, "Data Flow Diagram — Level 2 (Machine Learning & Forensic Pipeline)",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#0F172A")

    _box(ax, 0.4, 3.4, 2.3, 0.9, "4.1 Feature\nExtraction", "ROCE, D/E, 5Y CAGR,\nOPM, FCF", fc="#F5F3FF", ec="#6D28D9", radius=0.1)
    _box(ax, 3.2, 3.4, 2.3, 0.9, "4.2 Sector Median\nImputation & Scaling", "Z-Score: z=(x-μ)/σ", fc="#F5F3FF", ec="#6D28D9", radius=0.1)
    _box(ax, 6.0, 3.4, 2.3, 0.9, "4.3 K-Means\nClustering (k=5)", "Euclidean Centroids\n& Silhouette Check", fc="#EDE9FE", ec="#5B21B6", radius=0.1)
    _box(ax, 8.7, 3.4, 1.9, 0.9, "4.4 Archetype\nLabeling", "cluster_labels Table", fc="#DBEAFE", ec="#1D4ED8", radius=0.1)

    _box(ax, 0.4, 1.2, 2.3, 0.9, "5.1 Cash Flow\nStream Parsing", "Extract CFO, CFI, CFF\nacross 10 Years", fc="#FEF2F2", ec="#DC2626", radius=0.1)
    _box(ax, 3.2, 1.2, 2.3, 0.9, "5.2 Accrual Quality\nAuditor", "Compare CFO vs PAT\nRatio < 0.5 Flag", fc="#FEF2F2", ec="#DC2626", radius=0.1)
    _box(ax, 6.0, 1.2, 2.3, 0.9, "5.3 Distress Early-\nWarning Engine", "Check (CFO < 0 AND\nCFF > 0) Cycles", fc="#FEE2E2", ec="#B91C1C", radius=0.1)
    _box(ax, 8.7, 1.2, 1.9, 0.9, "5.4 Forensic Tables\n& Rule Insights", "distress_alerts &\n633 Pros/Cons", fc="#D1FAE5", ec="#047857", radius=0.1)

    _arrow(ax, 2.7, 3.85, 3.2, 3.85)
    _arrow(ax, 5.5, 3.85, 6.0, 3.85)
    _arrow(ax, 8.3, 3.85, 8.7, 3.85)

    _arrow(ax, 2.7, 1.65, 3.2, 1.65)
    _arrow(ax, 5.5, 1.65, 6.0, 1.65)
    _arrow(ax, 8.3, 1.65, 8.7, 1.65)

    ax.text(5.5, 0.35, "Automated Output Persistence: All ML centroids, accrual flags, and alerts are synced into SQLite for zero-latency Streamlit retrieval.",
            ha="center", va="center", fontsize=8.8, style="italic", color="#475569")

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_2_3_dfd_level2.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def make_erd():
    fig, ax = plt.subplots(figsize=(11.5, 7.0), dpi=300)
    ax.set_xlim(0, 11.5)
    ax.set_ylim(0, 7.0)
    ax.axis("off")

    ax.text(5.75, 6.7, "Entity-Relationship Diagram (ERD) — SQLite Warehouse (nifty100.db)",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#0F172A")

    def draw_entity(x, y, w, h, name, fields, header_col="#1E3A8A"):
        # outer
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.05",
                           facecolor="#FFFFFF", edgecolor=header_col, linewidth=1.4, zorder=3)
        ax.add_patch(p)
        # header
        hdr_h = 0.34
        hp = FancyBboxPatch((x, y + h - hdr_h), w, hdr_h, boxstyle="round,pad=0.0,rounding_size=0.05",
                            facecolor=header_col, edgecolor=header_col, linewidth=1.0, zorder=4)
        ax.add_patch(hp)
        ax.text(x + w / 2, y + h - hdr_h / 2, name, ha="center", va="center", fontsize=9, fontweight="bold", color="white", zorder=5)
        body_text = "\n".join(fields)
        ax.text(x + 0.12, y + h - hdr_h - 0.1, body_text, ha="left", va="top", fontsize=7.4, color="#1E293B", linespacing=1.35, zorder=5)

    # Central Master Entity
    draw_entity(4.2, 2.7, 3.1, 1.55, "companies (Master)", [
        "PK  id (Ticker e.g. TCS)",
        "    company_name (TEXT)",
        "    about_company (TEXT)",
        "    face_value, website",
        "    nse_profile (TEXT)"
    ], header_col="#0F172A")

    # Top row
    draw_entity(0.4, 4.75, 2.8, 1.45, "sectors", [
        "PK/FK company_id",
        "      broad_sector (11)",
        "      sub_sector (32)",
        "      index_weight_pct",
        "      market_cap_category"
    ], header_col="#0369A1")

    draw_entity(4.2, 4.85, 3.1, 1.4, "market_cap", [
        "PK/FK company_id, year",
        "      market_cap_crore",
        "      pe_ratio, pb_ratio",
        "      ev_ebitda, div_yield"
    ], header_col="#0369A1")

    draw_entity(8.2, 4.75, 2.9, 1.45, "documents", [
        "PK/FK company_id",
        "      Year (TEXT)",
        "      Annual_Report (URL)"
    ], header_col="#0369A1")

    # Middle left & right
    draw_entity(0.4, 2.6, 2.9, 1.75, "profitandloss & balancesheet", [
        "PK/FK company_id, year",
        "      sales, net_profit, ebit",
        "      equity_capital, reserves",
        "      borrowings, total_assets"
    ], header_col="#1D4ED8")

    draw_entity(8.1, 2.6, 3.0, 1.75, "financial_ratios (48 Cols)", [
        "PK/FK company_id, year",
        "      roce_pct, roe_pct, npm_pct",
        "      debt_to_equity, icr, fcf_cr",
        "      revenue_cagr_3/5/10yr",
        "      composite_quality_score"
    ], header_col="#1D4ED8")

    # Bottom row (Analytics & ML)
    draw_entity(0.4, 0.4, 2.4, 1.55, "cluster_labels", [
        "PK/FK company_id",
        "      cluster_id (0..4)",
        "      cluster_name",
        "      distance_from_centroid"
    ], header_col="#6D28D9")

    draw_entity(3.15, 0.4, 2.55, 1.55, "cashflow_intelligence", [
        "PK/FK company_id",
        "      cfo_quality_label",
        "      capex_intensity_label",
        "      distress_signal (YES/NO)"
    ], header_col="#6D28D9")

    draw_entity(6.05, 0.4, 2.5, 1.55, "capital_allocation", [
        "PK/FK company_id, year",
        "      cfo_sign, cfi_sign, cff_sign",
        "      pattern_label (8 Regimes)"
    ], header_col="#047857")

    draw_entity(8.9, 0.4, 2.25, 1.55, "pros_cons_generated", [
        "PK/FK company_id",
        "      type (PRO / CON)",
        "      text (Rule Insight)",
        "      confidence_pct"
    ], header_col="#B91C1C")

    # Relationships
    _arrow(ax, 4.2, 3.85, 3.2, 5.1, "1:1", color="#0369A1")
    _arrow(ax, 5.75, 4.25, 5.75, 4.85, "1:N", color="#0369A1")
    _arrow(ax, 7.3, 3.85, 8.2, 5.1, "1:N", color="#0369A1")
    _arrow(ax, 4.2, 3.45, 3.3, 3.45, "1:N", color="#1D4ED8")
    _arrow(ax, 7.3, 3.45, 8.1, 3.45, "1:N", color="#1D4ED8")
    _arrow(ax, 4.5, 2.7, 1.8, 1.95, "1:1", color="#6D28D9")
    _arrow(ax, 5.2, 2.7, 4.4, 1.95, "1:1", color="#6D28D9")
    _arrow(ax, 6.2, 2.7, 7.1, 1.95, "1:N", color="#047857")
    _arrow(ax, 7.0, 2.7, 9.6, 1.95, "1:N", color="#B91C1C")

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_2_4_erd.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def make_data_science_plots():
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql("""
            SELECT fr.company_id, fr.return_on_capital_employed_pct as roce,
                   fr.return_on_equity_pct as roe, fr.revenue_cagr_5yr,
                   fr.debt_to_equity, fr.composite_quality_score,
                   mc.market_cap_crore, s.broad_sector,
                   cl.cluster_name, cf.cfo_quality_label, cf.cfo_cr, cf.net_profit_cr as pat_cr
            FROM financial_ratios fr
            JOIN (SELECT company_id, MAX(year) AS yr FROM financial_ratios GROUP BY company_id) l
              ON fr.company_id = l.company_id AND fr.year = l.yr
            LEFT JOIN market_cap mc ON fr.company_id = mc.company_id AND mc.year = CAST(SUBSTR(fr.year,1,4) AS INTEGER)
            LEFT JOIN sectors s ON fr.company_id = s.company_id
            LEFT JOIN cluster_labels cl ON fr.company_id = cl.company_id
            LEFT JOIN cashflow_intelligence cf ON fr.company_id = cf.company_id
        """, conn)
        cap_df = pd.read_sql("""
            SELECT ca.* FROM capital_allocation ca
            JOIN (SELECT company_id, MAX(year) AS yr FROM capital_allocation GROUP BY company_id) l
              ON ca.company_id = l.company_id AND ca.year = l.yr
        """, conn)

    # 1. KMeans Clusters Scatter
    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=300)
    palette = ["#2563EB", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6"]
    clusters = sorted(df["cluster_name"].dropna().unique())
    for i, cl_name in enumerate(clusters):
        sub = df[df["cluster_name"] == cl_name].copy()
        sub = sub[sub["roce"].between(-20, 90) & sub["revenue_cagr_5yr"].between(-20, 60)]
        sizes = np.clip(sub["market_cap_crore"].fillna(50000) / 3500, 35, 380)
        ax.scatter(sub["roce"], sub["revenue_cagr_5yr"], s=sizes, alpha=0.78,
                   color=palette[i % len(palette)], edgecolors="white", linewidth=0.8, label=f"{cl_name} (n={len(df[df['cluster_name']==cl_name])})")
    ax.set_title("Unsupervised K-Means Clustering (k=5): ROCE vs 5-Year Revenue CAGR", fontsize=12, fontweight="bold", color="#0F172A", pad=12)
    ax.set_xlabel("Return on Capital Employed — ROCE (%)", fontsize=10, fontweight="bold", color="#334155")
    ax.set_ylabel("5-Year Revenue CAGR (%)", fontsize=10, fontweight="bold", color="#334155")
    ax.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
    ax.legend(title="Discovered ML Archetypes", fontsize=8.5, title_fontsize=9, frameon=True, facecolor="#F8FAFC")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_3_1_kmeans_clusters.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 2. Forensic CFO vs PAT
    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=300)
    q_colors = {"Cash-Backed Quality": "#10B981", "High Quality": "#059669", "Moderate": "#F59E0B", "Accrual Risk": "#EF4444"}
    sub_cf = df.dropna(subset=["pat_cr", "cfo_cr"]).copy()
    sub_cf = sub_cf[sub_cf["pat_cr"].between(-5000, 45000) & sub_cf["cfo_cr"].between(-15000, 65000)]
    for lbl in sub_cf["cfo_quality_label"].dropna().unique():
        s = sub_cf[sub_cf["cfo_quality_label"] == lbl]
        ax.scatter(s["pat_cr"], s["cfo_cr"], s=55, alpha=0.82,
                   color=q_colors.get(lbl, "#3B82F6"), edgecolors="white", linewidth=0.7, label=f"{lbl} (n={len(s)})")
    lims = [min(sub_cf["pat_cr"].min(), sub_cf["cfo_cr"].min()), max(sub_cf["pat_cr"].max(), sub_cf["cfo_cr"].max())]
    ax.plot(lims, lims, "--", color="#475569", linewidth=1.4, label="Parity Line (CFO = PAT)")
    ax.axhline(0, color="#94A3B8", linewidth=0.8)
    ax.axvline(0, color="#94A3B8", linewidth=0.8)
    ax.set_title("Forensic Earnings Quality: Operating Cash Flow (CFO) vs Net Profit (PAT)", fontsize=12, fontweight="bold", color="#0F172A", pad=12)
    ax.set_xlabel("Reported Net Profit — PAT (₹ Crore)", fontsize=10, fontweight="bold", color="#334155")
    ax.set_ylabel("Cash Flow from Operations — CFO (₹ Crore)", fontsize=10, fontweight="bold", color="#334155")
    ax.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
    ax.legend(fontsize=8.5, frameon=True, facecolor="#F8FAFC")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_3_2_forensic_cfo_pat.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 3. Capital Allocation & Sector ROCE Dual Plot
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6), dpi=300)
    cap_counts = cap_df["pattern_label"].value_counts().sort_values(ascending=True)
    ax1.barh(cap_counts.index, cap_counts.values, color="#3B82F6", edgecolor="#1E40AF", alpha=0.88)
    ax1.set_title("Capital Allocation Regime Distribution (92 Cos)", fontsize=10.5, fontweight="bold", color="#0F172A")
    ax1.set_xlabel("Number of Enterprises", fontsize=9, color="#334155")
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    for idx, val in enumerate(cap_counts.values):
        ax1.text(val + 0.5, idx, str(val), va="center", fontsize=8.5, fontweight="bold", color="#0F172A")

    sec_roce = df.groupby("broad_sector")["roce"].median().dropna().sort_values(ascending=True)
    ax2.barh(sec_roce.index, sec_roce.values, color="#10B981", edgecolor="#047857", alpha=0.88)
    ax2.set_title("Sector-Wise Median Capital Efficiency (ROCE %)", fontsize=10.5, fontweight="bold", color="#0F172A")
    ax2.set_xlabel("Median ROCE (%)", fontsize=9, color="#334155")
    ax2.grid(axis="x", linestyle="--", alpha=0.4)
    for idx, val in enumerate(sec_roce.values):
        ax2.text(val + 0.4, idx, f"{val:.1f}%", va="center", fontsize=8, fontweight="bold", color="#0F172A")

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_3_3_capital_and_sectors.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    make_system_architecture()
    make_dfd_level0()
    make_dfd_level1()
    make_dfd_level2()
    make_erd()
    make_data_science_plots()
    print("✅ Generated all 8 architectural & empirical figures in reports/figures/")
