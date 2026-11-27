"""
06_sectors.py — Industry Sector Deep-Dive & Macro Bubble Analysis Screen.
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

import sqlite3
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.dashboard.utils.db import get_sectors
from src.dashboard.utils.ui import inject_locomotive_ui, render_locomotive_ticker, render_page_header

DB_PATH = os.getenv('DB_PATH', 'data/nifty100.db')

# ── Inject Locomotive Styles & Live Ticker (when run standalone) ──────────────
if not st.session_state.get('_router_active'):
    inject_locomotive_ui()
    render_locomotive_ticker()

# ── Page Header ───────────────────────────────────────────────────────────────
render_page_header(
    title="Industry Sector Deep-Dive & Macro Bubble Analysis",
    subtitle="Nifty 100 Financial Analytics  •  Capital Concentration  •  Market Capitalization Geometry",
    badge_text="Macro Dynamics",
    badge_class="badge-blue"
)

# ── Load Sector Universe ──────────────────────────────────────────────────────
sectors_df = get_sectors()

if sectors_df.empty:
    st.warning('No sector data available.')
    st.stop()

# ── Sector Filter ─────────────────────────────────────────────────────────────
available_sectors = sorted(sectors_df['broad_sector'].dropna().unique().tolist())
selected_sector = st.selectbox('📊 Filter by Broad Sector Vertical', ['All 11 Sectors'] + available_sectors)

if selected_sector != 'All 11 Sectors':
    display_df = sectors_df[sectors_df['broad_sector'] == selected_sector].copy()
else:
    display_df = sectors_df.copy()

# Load latest sales for bubble X-axis
@st.cache_data(ttl=600)
def get_latest_sales():
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql("""
            SELECT pl.company_id, pl.sales as revenue_cr, pl.net_profit as pat_cr, c.company_name
            FROM profitandloss pl
            JOIN (
                SELECT company_id, MAX(year) as max_yr FROM profitandloss GROUP BY company_id
            ) l ON pl.company_id = l.company_id AND pl.year = l.max_yr
            LEFT JOIN companies c ON pl.company_id = c.id
        """, conn)

sales_df = get_latest_sales()
bubble_df = display_df.merge(sales_df, on='company_id', how='left')

# ── Bubble Chart Visualization ────────────────────────────────────────────────
st.subheader('💹 Revenue vs ROE Capital Concentration Bubble Chart')
st.caption('Bubble Size = Market Cap (₹ Cr) | Y-Axis = Return on Equity (ROE %) | X-Axis = Revenue (₹ Cr)')

# Filter clean data for bubble
plot_bubbles = bubble_df.dropna(subset=['revenue_cr', 'return_on_equity_pct', 'market_cap_crore']).copy()
plot_bubbles['display_name'] = plot_bubbles['company_name'].fillna(plot_bubbles['company_id'])

# Clip extreme outlier ROE for clean visualization while keeping raw in tooltip
plot_bubbles['plot_roe'] = plot_bubbles['return_on_equity_pct'].clip(-20, 100)

fig_bubble = px.scatter(
    plot_bubbles,
    x='revenue_cr',
    y='plot_roe',
    size='market_cap_crore',
    color='broad_sector' if selected_sector == 'All 11 Sectors' else 'sub_sector',
    hover_name='display_name',
    hover_data={
        'company_id': True,
        'revenue_cr': ':.0f',
        'return_on_equity_pct': ':.1f',
        'return_on_capital_employed_pct': ':.1f',
        'market_cap_crore': ':.0f',
        'plot_roe': False
    },
    labels={
        'revenue_cr': 'Reported Revenue (₹ Crore)',
        'plot_roe': 'ROE (%) [Clipped -20% to 100%]',
        'market_cap_crore': 'Market Cap (₹ Cr)',
        'broad_sector': 'Broad Sector',
        'sub_sector': 'Sub-Sector'
    },
    template='plotly_dark',
    height=520
)

fig_bubble.update_traces(
    marker=dict(line=dict(width=1, color='#ffffff'), opacity=0.85)
)
fig_bubble.update_layout(
    margin=dict(l=10, r=10, t=20, b=10),
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(15, 23, 42, 0.5)',
    xaxis=dict(gridcolor='#1e293b'),
    yaxis=dict(gridcolor='#1e293b'),
    legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
    transition=dict(duration=500, easing='cubic-in-out')
)
st.plotly_chart(fig_bubble, use_container_width=True)

st.divider()

# ── Sector Medians Comparison ─────────────────────────────────────────────────
if selected_sector == 'All 11 Sectors':
    st.subheader('📊 Sector Comparative Performance Heatstrip')
    
    sec_agg = sectors_df.groupby('broad_sector').agg(
        Enterprise_Count=('company_id', 'count'),
        Median_ROE=('return_on_equity_pct', 'median'),
        Median_ROCE=('return_on_capital_employed_pct', 'median'),
        Median_Margin=('net_profit_margin_pct', 'median'),
        Median_DE=('debt_to_equity', 'median'),
        Median_MCap=('market_cap_crore', 'median')
    ).reset_index().rename(columns={
        'broad_sector': 'Broad Sector',
        'Enterprise_Count': 'Enterprises',
        'Median_ROE': 'Median ROE (%)',
        'Median_ROCE': 'Median ROCE (%)',
        'Median_Margin': 'Median NPM (%)',
        'Median_DE': 'Median D/E (×)',
        'Median_MCap': 'Median MCap (₹ Cr)'
    }).sort_values('Median ROCE (%)', ascending=False)
    
    st.dataframe(
        sec_agg.style.format({
            'Median ROE (%)': '{:.1f}%',
            'Median ROCE (%)': '{:.1f}%',
            'Median NPM (%)': '{:.1f}%',
            'Median D/E (×)': '{:.2f}×',
            'Median MCap (₹ Cr)': '₹{:,.0f}'
        }),
        use_container_width=True,
        hide_index=True
    )
else:
    st.subheader(f'📋 Enterprise Roster — {selected_sector}')
    
    roster = bubble_df[[
        'company_id', 'company_name', 'sub_sector',
        'return_on_equity_pct', 'return_on_capital_employed_pct',
        'revenue_cr', 'market_cap_crore'
    ]].copy().rename(columns={
        'company_id': 'Ticker',
        'company_name': 'Enterprise',
        'sub_sector': 'Sub-Sector',
        'return_on_equity_pct': 'ROE (%)',
        'return_on_capital_employed_pct': 'ROCE (%)',
        'revenue_cr': 'Revenue (₹ Cr)',
        'market_cap_crore': 'MCap (₹ Cr)'
    }).sort_values('MCap (₹ Cr)', ascending=False)
    
    st.dataframe(
        roster.style.format({
            'ROE (%)': '{:.1f}%',
            'ROCE (%)': '{:.1f}%',
            'Revenue (₹ Cr)': '₹{:,.0f}',
            'MCap (₹ Cr)': '₹{:,.0f}'
        }),
        use_container_width=True,
        hide_index=True,
        height=350
    )
