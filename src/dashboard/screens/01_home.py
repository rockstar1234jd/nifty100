"""
01_home.py — Executive Market Overview & Macro Intelligence Screen.
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.dashboard.utils.db import get_companies
from src.dashboard.utils.ui import (
    apply_plotly_locomotive,
    inject_locomotive_ui,
    render_kpi_cards,
    render_locomotive_ticker,
    render_page_header,
)

DB_PATH = os.getenv('DB_PATH', 'data/nifty100.db')

# ── Inject Locomotive Styles & Live Ticker (when run standalone) ──────────────
if not st.session_state.get('_router_active'):
    inject_locomotive_ui()
    render_locomotive_ticker()

# ── Page Header ───────────────────────────────────────────────────────────────
render_page_header(
    title="Market Overview & Macro Intelligence",
    subtitle="Nifty 100 Financial Analytics  •  Longitudinal Performance  •  Sector Capital Concentration",
    badge_text="11 Broad Sectors",
    badge_class="badge-blue"
)

# ── Sidebar Year Selector ─────────────────────────────────────────────────────
with sqlite3.connect(DB_PATH) as conn:
    years = pd.read_sql(
        "SELECT DISTINCT SUBSTR(year,1,4) AS yr FROM financial_ratios ORDER BY yr",
        conn
    )['yr'].tolist()

year_options = [y for y in years if 2019 <= int(y) <= 2024]
selected_yr = st.sidebar.selectbox('📅 Fiscal Year Horizon', year_options, index=len(year_options)-1)

@st.cache_data(ttl=600)
def load_macro_data(yr: str) -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql("""
            SELECT fr.*, mc.pe_ratio, mc.pb_ratio, mc.market_cap_crore,
                   s.broad_sector, s.sub_sector, c.company_name
            FROM financial_ratios fr
            LEFT JOIN market_cap mc
                   ON fr.company_id = mc.company_id
                  AND mc.year = CAST(? AS INTEGER)
            LEFT JOIN sectors s ON fr.company_id = s.company_id
            LEFT JOIN companies c ON fr.company_id = c.id
            WHERE SUBSTR(fr.year, 1, 4) = ?
        """, conn, params=(yr, yr))

df = load_macro_data(selected_yr)

if df.empty:
    st.warning(f"No financial records found for FY{selected_yr}. Showing latest available.")
    with sqlite3.connect(DB_PATH) as conn:
        latest_yr = pd.read_sql("SELECT MAX(SUBSTR(year,1,4)) AS yr FROM financial_ratios", conn).iloc[0]['yr']
    df = load_macro_data(latest_yr)
    selected_yr = latest_yr

# ── Safe Formatting Helper ────────────────────────────────────────────────────
def _fmt(val, suffix='%', decimals=1, prefix=''):
    if pd.isna(val) or val is None:
        return 'N/A'
    return f"{prefix}{val:.{decimals}f}{suffix}"

# ── Executive KPI Metric Strip ────────────────────────────────────────────────
st.subheader(f'📌 Executive Universe Snapshot — FY{selected_yr}')

total_cos = df['company_id'].nunique()
avg_roe = df['return_on_equity_pct'].median()
median_roce = df['return_on_capital_employed_pct'].median()
median_de = df['debt_to_equity'].median()
median_pe = df['pe_ratio'].median()
debt_free_count = (df['debt_to_equity'] == 0).sum()

render_kpi_cards([
    {'icon': '🏢', 'label': 'Universe Analyzed', 'value': f'{total_cos} Cos', 'sub': f'Fiscal Horizon FY{selected_yr}', 'tone': 'cyan'},
    {'icon': '📈', 'label': 'Median ROE', 'value': _fmt(avg_roe, '%'), 'sub': 'Return on Equity', 'tone': 'emerald'},
    {'icon': '💎', 'label': 'Median ROCE', 'value': _fmt(median_roce, '%'), 'sub': 'Capital Efficiency', 'tone': 'violet'},
    {'icon': '⚖️', 'label': 'Median Leverage', 'value': _fmt(median_de, '×', 2), 'sub': f'{debt_free_count} Debt-Free Leaders', 'tone': 'sky'},
    {'icon': '🏷️', 'label': 'Median P/E', 'value': _fmt(median_pe, '×', 1), 'sub': 'Universe Valuation Multiple', 'tone': 'slate'},
])

st.divider()

# ── Visual Analytics Grid ─────────────────────────────────────────────────────
col_pie, col_ranks = st.columns([1.1, 1])

with col_pie:
    st.subheader('Sector Market Representation (11 Sectors)')
    cos = get_companies()
    sector_summary = cos.groupby('broad_sector').agg(Count=('id', 'count')).reset_index()
    sector_summary.columns = ['Broad Sector', 'Enterprise Count']
    
    fig_pie = px.pie(
        sector_summary,
        values='Enterprise Count',
        names='Broad Sector',
        hole=0.48,
        color_discrete_sequence=px.colors.qualitative.Prism,
        template='plotly_dark'
    )
    fig_pie.update_traces(
        textposition='inside',
        textinfo='percent+label',
        marker=dict(line=dict(color='#0b0f19', width=2))
    )
    fig_pie.update_layout(
        height=380,
        showlegend=False,
        margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor='rgba(0,0,0,0)',
        transition=dict(duration=500, easing='cubic-in-out')
    )
    st.plotly_chart(fig_pie, use_container_width=True)

with col_ranks:
    st.subheader(f'Top 7 Compounders (Quality Score — FY{selected_yr})')
    top7 = df.nlargest(7, 'composite_quality_score')[
        ['company_id', 'company_name', 'broad_sector', 'return_on_equity_pct', 'return_on_capital_employed_pct', 'composite_quality_score']
    ].rename(columns={
        'company_id': 'Ticker',
        'company_name': 'Enterprise',
        'broad_sector': 'Sector',
        'return_on_equity_pct': 'ROE (%)',
        'return_on_capital_employed_pct': 'ROCE (%)',
        'composite_quality_score': 'Quality Score'
    })
    
    st.dataframe(
        top7.style.format({
            'ROE (%)': '{:.1f}%',
            'ROCE (%)': '{:.1f}%',
            'Quality Score': '{:.1f}/100'
        }),
        use_container_width=True,
        hide_index=True,
        height=360
    )

st.divider()

# ── Sector Fundamental Benchmark Bar Chart ────────────────────────────────────
st.subheader('📊 Sector-Wise Capital Efficiency (Median ROCE & ROE %)')
st.caption('Evaluates how effectively each industry converts invested capital and equity into operational profit.')

sec_kpi = df.groupby('broad_sector').agg(
    Median_ROCE=('return_on_capital_employed_pct', 'median'),
    Median_ROE=('return_on_equity_pct', 'median')
).dropna().reset_index()

sec_kpi = sec_kpi.sort_values('Median_ROCE', ascending=True)

fig_bar = go.Figure()
fig_bar.add_trace(go.Bar(
    y=sec_kpi['broad_sector'],
    x=sec_kpi['Median_ROCE'],
    name='Median ROCE (%)',
    orientation='h',
    marker_color='#06b6d4'
))
fig_bar.add_trace(go.Bar(
    y=sec_kpi['broad_sector'],
    x=sec_kpi['Median_ROE'],
    name='Median ROE (%)',
    orientation='h',
    marker_color='#10b981'
))

fig_bar.update_layout(
    barmode='group',
    template='plotly_dark',
    height=420,
    margin=dict(l=10, r=10, t=20, b=10),
    xaxis=dict(title='Percentage (%)', gridcolor='#1e293b'),
    yaxis=dict(gridcolor='#1e293b'),
    legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(15, 23, 42, 0.5)',
    transition=dict(duration=500, easing='cubic-in-out')
)
st.plotly_chart(fig_bar, use_container_width=True)
