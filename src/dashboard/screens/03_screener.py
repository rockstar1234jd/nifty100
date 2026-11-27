"""
03_screener.py — Institutional Stock Screener Screen.
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

import streamlit as st
import pandas as pd
from src.dashboard.utils.db import get_latest_universe
from src.dashboard.utils.ui import inject_locomotive_ui, render_locomotive_ticker, render_page_header

# ── Inject Locomotive Styles & Live Ticker (when run standalone) ──────────────
if not st.session_state.get('_router_active'):
    inject_locomotive_ui()
    render_locomotive_ticker()

# ── Page Header ───────────────────────────────────────────────────────────────
render_page_header(
    title="Institutional Multi-Factor Stock Screener",
    subtitle="Nifty 100 Financial Analytics  •  Real-Time Quantitative Filtering Across 92 Enterprises",
    badge_text="Dynamic Sliders",
    badge_class="badge-green"
)

# ── Load Latest Universe ──────────────────────────────────────────────────────
df = get_latest_universe()

if df.empty:
    st.warning('No data available for screening.')
    st.stop()

# ── Preset Filter Configurations ──────────────────────────────────────────────
PRESETS = {
    '💎 Quality Leaders': {
        'roe_min': 15.0, 'roce_min': 15.0, 'npm_min': 10.0,
        'de_max': 0.8, 'icr_min': 4.0,
        'rev_cagr_min': 8.0, 'fcf_min': 0.0, 'pe_max': 60.0, 'mcap_min': 1000.0
    },
    '🏷️ Value Buys': {
        'roe_min': 10.0, 'roce_min': 10.0, 'npm_min': 5.0,
        'de_max': 1.5, 'icr_min': 2.5,
        'rev_cagr_min': 5.0, 'fcf_min': 0.0, 'pe_max': 20.0, 'mcap_min': 500.0
    },
    '🚀 Growth Stars': {
        'roe_min': 14.0, 'roce_min': 12.0, 'npm_min': 8.0,
        'de_max': 1.2, 'icr_min': 3.0,
        'rev_cagr_min': 12.0, 'fcf_min': -500.0, 'pe_max': 80.0, 'mcap_min': 1000.0
    },
    '👑 Dividend Kings': {
        'roe_min': 12.0, 'roce_min': 12.0, 'npm_min': 8.0,
        'de_max': 0.5, 'icr_min': 5.0,
        'rev_cagr_min': 5.0, 'fcf_min': 500.0, 'pe_max': 40.0, 'mcap_min': 2000.0
    },
    '🛡️ Debt-Free Fortress': {
        'roe_min': 10.0, 'roce_min': 10.0, 'npm_min': 5.0,
        'de_max': 0.05, 'icr_min': 0.0,
        'rev_cagr_min': 5.0, 'fcf_min': 0.0, 'pe_max': 60.0, 'mcap_min': 500.0
    },
    '🔥 High ROE Compounders': {
        'roe_min': 20.0, 'roce_min': 18.0, 'npm_min': 10.0,
        'de_max': 1.5, 'icr_min': 4.0,
        'rev_cagr_min': 8.0, 'fcf_min': 0.0, 'pe_max': 100.0, 'mcap_min': 1000.0
    },
}

# ── Preset Buttons Row (On Top) ───────────────────────────────────────────────
st.subheader('⚡ One-Click Institutional Presets')
preset_cols = st.columns(6)
selected_preset = None

for idx, (p_name, p_vals) in enumerate(PRESETS.items()):
    if preset_cols[idx].button(p_name, use_container_width=True):
        st.session_state['active_preset'] = p_name

if 'active_preset' in st.session_state and st.session_state['active_preset'] in PRESETS:
    active_name = st.session_state['active_preset']
    preset_vals = PRESETS[active_name]
    st.info(f"Active Preset Filter: **{active_name}**")
else:
    preset_vals = {
        'roe_min': 0.0, 'roce_min': 0.0, 'npm_min': 0.0,
        'de_max': 5.0, 'icr_min': 0.0,
        'rev_cagr_min': -20.0, 'fcf_min': -2000.0, 'pe_max': 150.0, 'mcap_min': 0.0
    }

# ── Sidebar Metric Sliders ────────────────────────────────────────────────────
st.sidebar.markdown("### 🎚️ Custom Quantitative Sliders")

roe_min = st.sidebar.slider('Min ROE (%)', -20.0, 60.0, float(preset_vals.get('roe_min', 0.0)), 1.0)
roce_min = st.sidebar.slider('Min ROCE (%)', -20.0, 60.0, float(preset_vals.get('roce_min', 0.0)), 1.0)
npm_min = st.sidebar.slider('Min Net Margin (%)', -20.0, 50.0, float(preset_vals.get('npm_min', 0.0)), 1.0)
de_max = st.sidebar.slider('Max Debt-to-Equity (×)', 0.0, 5.0, float(preset_vals.get('de_max', 5.0)), 0.1)
icr_min = st.sidebar.slider('Min Interest Coverage (×)', 0.0, 30.0, float(preset_vals.get('icr_min', 0.0)), 1.0)
rev_cagr_min = st.sidebar.slider('Min 5-Yr Rev CAGR (%)', -20.0, 40.0, float(preset_vals.get('rev_cagr_min', -20.0)), 1.0)
fcf_min = st.sidebar.slider('Min Free Cash Flow (₹ Cr)', -5000.0, 20000.0, float(preset_vals.get('fcf_min', -2000.0)), 200.0)
pe_max = st.sidebar.slider('Max P/E Multiple (×)', 5.0, 150.0, float(preset_vals.get('pe_max', 150.0)), 5.0)
mcap_min = st.sidebar.slider('Min Market Cap (₹ Cr)', 0.0, 200000.0, float(preset_vals.get('mcap_min', 0.0)), 5000.0)

# ── In-Page Sector & Keyword Filter ───────────────────────────────────────────
c_filter1, c_filter2 = st.columns([1.5, 2.5])
with c_filter1:
    available_sectors = ['All Sectors'] + sorted(df['broad_sector'].dropna().unique().tolist())
    chosen_sector = st.selectbox('🏢 Filter by Broad Sector', available_sectors)

with c_filter2:
    search_query = st.text_input('🔎 Search by Company Name or Ticker', '', placeholder='e.g. Tata, Infosys, RELIANCE, HDFC...')

# ── Filtering Execution ───────────────────────────────────────────────────────
filtered = df.copy()

if chosen_sector != 'All Sectors':
    filtered = filtered[filtered['broad_sector'] == chosen_sector]

if search_query.strip():
    q = search_query.strip().lower()
    filtered = filtered[
        filtered['company_name'].fillna('').str.lower().str.contains(q) |
        filtered['company_id'].fillna('').str.lower().str.contains(q)
    ]

# Apply numeric filters
filtered = filtered[
    (filtered['return_on_equity_pct'].fillna(-999) >= roe_min) &
    (filtered['return_on_capital_employed_pct'].fillna(-999) >= roce_min) &
    (filtered['net_profit_margin_pct'].fillna(-999) >= npm_min) &
    (filtered['debt_to_equity'].fillna(999) <= de_max) &
    (filtered['interest_coverage'].fillna(0) >= icr_min) &
    (filtered['revenue_cagr_5yr'].fillna(-999) >= rev_cagr_min) &
    (filtered['free_cash_flow_cr'].fillna(-999) >= fcf_min) &
    (filtered['pe_ratio'].fillna(999) <= pe_max) &
    (filtered['market_cap_crore'].fillna(0) >= mcap_min)
]

filtered = filtered.sort_values('composite_quality_score', ascending=False)

# ── Results Header & Download Button ──────────────────────────────────────────
res_col1, res_col2 = st.columns([3, 1])
with res_col1:
    st.subheader(f'📊 Filtered Universe: {len(filtered)} of {len(df)} Enterprises Match')
with res_col2:
    if not filtered.empty:
        csv_data = filtered.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Export Filtered CSV",
            data=csv_data,
            file_name="Nifty100_Filtered_Screener.csv",
            mime="text/csv",
            use_container_width=True
        )

if filtered.empty:
    st.warning('No companies match the combined criteria. Try relaxing slider parameters.')
else:
    # Formatted display columns
    display_df = filtered[[
        'company_id', 'company_name', 'broad_sector',
        'composite_quality_score', 'return_on_equity_pct', 'return_on_capital_employed_pct',
        'net_profit_margin_pct', 'debt_to_equity', 'revenue_cagr_5yr',
        'pe_ratio', 'free_cash_flow_cr', 'market_cap_crore'
    ]].copy().rename(columns={
        'company_id': 'Ticker',
        'company_name': 'Enterprise Name',
        'broad_sector': 'Sector',
        'composite_quality_score': 'Quality Score',
        'return_on_equity_pct': 'ROE (%)',
        'return_on_capital_employed_pct': 'ROCE (%)',
        'net_profit_margin_pct': 'NPM (%)',
        'debt_to_equity': 'D/E (×)',
        'revenue_cagr_5yr': '5Y CAGR (%)',
        'pe_ratio': 'P/E (×)',
        'free_cash_flow_cr': 'FCF (₹ Cr)',
        'market_cap_crore': 'MCap (₹ Cr)'
    })
    
    st.dataframe(
        display_df.style.format({
            'Quality Score': '{:.1f}/100',
            'ROE (%)': '{:.1f}%',
            'ROCE (%)': '{:.1f}%',
            'NPM (%)': '{:.1f}%',
            'D/E (×)': '{:.2f}×',
            '5Y CAGR (%)': '{:.1f}%',
            'P/E (×)': '{:.1f}×',
            'FCF (₹ Cr)': '₹{:,.0f}',
            'MCap (₹ Cr)': '₹{:,.0f}'
        }),
        use_container_width=True,
        hide_index=True,
        height=450
    )
