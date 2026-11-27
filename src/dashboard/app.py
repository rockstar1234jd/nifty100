"""
app.py
Main Streamlit entry point — N100 Financial Intelligence Platform dashboard.

Run from project root:
    streamlit run src/dashboard/app.py
"""

import os
import sys

# Make project root importable (covers all page files)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

import pandas as pd
import streamlit as st
from src.dashboard.utils.db import get_latest_universe, get_companies
from src.dashboard.utils.ui import inject_locomotive_ui, render_locomotive_ticker

# ── Page config (must be the FIRST Streamlit call) ───────────────────────────
st.set_page_config(
    page_title='Nifty 100 Financial Intelligence | Data Science Platform',
    page_icon='📈',
    layout='wide',
    initial_sidebar_state='expanded',
)

# ── Executive Dark FinTech Global CSS with Locomotive Motion ─────────────────
inject_locomotive_ui()

# ── Live Animated Locomotive Ticker ──────────────────────────────────────────
render_locomotive_ticker()

# ── Hero Banner ──────────────────────────────────────────────────────────────
st.html("""
<div class="hero-card">
    <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 10px;">
        <div>
            <h1 style="font-size: 2.2rem; margin: 0; letter-spacing: -0.02em;">
                📈 <span class="shimmer-text">NIFTY 100 FINANCIAL INTELLIGENCE PLATFORM</span>
            </h1>
            <p style="font-size: 1.05rem; color: #cbd5e1; margin-top: 8px; margin-bottom: 14px; font-weight: 400;">
                Production-Grade Quantitative Equity Analytics, Unsupervised Machine Learning Archetypes &amp; Forensic Cash Flow Auditing
            </p>
            <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                <span class="badge-green"><span class="live-pulse"></span>LIVE DATA PIPELINE</span>
                <span class="badge-blue">🏛️ 92 Enterprise Universe</span>
                <span class="badge-green">📅 10-Year Longitudinal History</span>
                <span class="badge-purple">🤖 KMeans Archetypes &amp; Centroids</span>
                <span class="badge-blue">⚡ 14 Automated DQ Rules</span>
            </div>
        </div>
    </div>
</div>
""")

# ── Summary KPI Strip ─────────────────────────────────────────────────────────
try:
    df = get_latest_universe()
    cos = get_companies()

    def safe_fmt(val, decimals=1, suffix=''):
        if pd.isna(val) or val is None:
            return 'N/A'
        return f"{val:.{decimals}f}{suffix}"

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric('🏢 Companies Analyzed', f'{len(cos)}')
    c2.metric('📈 Mean ROE (%)', safe_fmt(df['return_on_equity_pct'].mean(), 1, '%'))
    c3.metric('⚖️ Median D/E', safe_fmt(df['debt_to_equity'].median(), 2, '×'))
    c4.metric('🛡️ Debt-Free Leaders', f"{(df['debt_to_equity'] == 0).sum()}")
    c5.metric('💰 Positive FCF', f"{(df['free_cash_flow_cr'] > 0).sum()}")
    c6.metric('⭐ Median Quality Score', safe_fmt(df['composite_quality_score'].median(), 0, '/100'))
except Exception as exc:
    st.warning(f'Could not load summary metrics: {exc}')

st.divider()

# ── Examiner Executive Tour & Navigation Guide ────────────────────────────────
with st.expander('🎯 **FOR EXTERNAL EXAMINER: Platform Architecture & Viva Guided Tour**', expanded=True):
    col_a, col_b = st.columns([1.2, 1])
    with col_a:
        st.markdown("""
        ### **🎓 Project Highlights & Technical Rigor**
        This platform delivers end-to-end Data Science automation across India's premier **Nifty 100** enterprise universe:
        
        1. **Robust Data Engineering (ETL)**:
           - Ingests **10+ years** of Balance Sheet, P&L, Cash Flow, and Market Cap filings for 92 companies.
           - Enforces **14 strict Data Quality (DQ) Rules** with sector-median imputation for graceful degradation.
        
        2. **Financial Ratio & Scoring Engine**:
           - Vectorized calculation of **20+ financial ratios** (ROCE, ROE, NPM, D/E, ICR, FCF).
           - Multi-period compound growth (**3yr, 5yr, 10yr CAGR**) with division-by-zero protection.
           - Multi-factor **Composite Quality Score (0-100)** ranking top fundamental compounders.
        
        3. **Machine Learning & Forensic Intelligence**:
           - **Unsupervised K-Means Clustering (k=5)** with StandardScaler to discover company archetypes.
           - **Forensic Cash Flow Quality**: Accrual anomaly detection (CFO vs Net Profit conversion).
           - **Capital Allocation Classifier**: 8 behavioral patterns (Growth Reinvestor, Dividend King, Deleverager).
        
        4. **Institutional Reporting & PDF Generation**:
           - Real-time generation of **2-Page Executive PDF Tearsheets** using Python ReportLab.
        """)
    with col_b:
        st.markdown("""
        ### **🧭 Recommended Viva Demonstration Flow**
        Click through the **left sidebar** in this sequence for an optimal demonstration:
        
        - **01 Home / Market Overview**: Macro Nifty 100 benchmark, sector distribution, top quality leaders.
        - **02 Company Profile**: Deep-dive single ticker analysis, 10-yr trends, and automated pros/cons.
        - **03 Stock Screener**: Real-time multi-slider quantitative screening with 6 pre-built institutional presets.
        - **04 Peer Comparison**: Plotly radar charts benchmarking any company against its industry peers.
        - **05 Trends Analysis**: Multi-variable longitudinal 10-year trajectory comparison.
        - **06 Sector Analysis**: Bubble visualization (X=Revenue, Y=ROE, Size=MarketCap) across 11 sectors.
        - **07 Capital Allocation**: Treemap of 8 behavioral cash allocation regimes.
        - **08 Annual Reports & Tearsheets**: Download BSE annual filings and **Instant Executive Tearsheets**.
        - **09 Machine Learning & Forensics**: K-Means clustering archetypes, PCA projection, and distress alerts.
        """)

st.info('👈 **Navigate through all 9 interactive analytical screens using the left sidebar.**')
