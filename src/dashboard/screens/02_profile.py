"""
02_profile.py — Deep-Dive Enterprise Profile Screen.
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

import sqlite3
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.dashboard.utils.db import (
    get_companies, get_ratios, get_pl, get_bs, get_pros_cons
)
from src.dashboard.utils.ui import (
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
    title="Enterprise Fundamental Profile",
    subtitle="Nifty 100 Financial Analytics  •  10-Year Accounting History  •  Capital Structure & Insights",
    badge_text="Fundamental Deep-Dive",
    badge_class="badge-blue"
)

# ── Company Search & Selector ─────────────────────────────────────────────────
cos = get_companies()
options = sorted([f"{row['id']} — {row['company_name']}" for _, row in cos.iterrows()])
cur_tk = st.session_state.get('selected_ticker', 'RELIANCE')
def_idx = next((i for i, o in enumerate(options) if o.startswith(f"{cur_tk} —")), 0)

search_val = st.selectbox('🔍 Search Enterprise (Select by Ticker or Name)', options, index=def_idx)
if not search_val:
    st.info('Select a company to view its analytical profile.')
    st.stop()

selected_ticker = search_val.split(' — ')[0].strip()
co_row = cos[cos['id'] == selected_ticker]
if co_row.empty:
    st.error(f'⚠️ Ticker **{selected_ticker}** not found.')
    st.stop()

co = co_row.iloc[0]
ratios = get_ratios(selected_ticker)
pl = get_pl(selected_ticker)
bs = get_bs(selected_ticker)

# Fetch latest valuation
with sqlite3.connect(DB_PATH) as conn:
    val_df = pd.read_sql("""
        SELECT market_cap_crore, pe_ratio, pb_ratio, dividend_yield_pct, year
        FROM market_cap
        WHERE company_id=?
        ORDER BY year DESC LIMIT 1
    """, conn, params=(selected_ticker,))

val = val_df.iloc[0] if not val_df.empty else {}

# ── Company Header Card ───────────────────────────────────────────────────────
st.html(f"""
<div class="glass-panel" style="margin-bottom: 16px;">
    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
        <div>
            <h2 style="color: #ffffff; margin: 0; font-size: 1.55rem; font-weight: 800;">{co['company_name']} <span style="color: #22d3ee; font-size: 1.1rem;">({co['id']})</span></h2>
            <p style="color: #94a3b8; margin: 4px 0 0 0; font-size: 0.88rem;">
                <b>Broad Sector:</b> {co.get('broad_sector', 'N/A')} &nbsp;•&nbsp; 
                <b>Sub-Sector:</b> {co.get('sub_sector', 'N/A')} &nbsp;•&nbsp; 
                <b>Ticker:</b> {co['id']}
            </p>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <span class="badge-blue">₹{val.get('market_cap_crore', 0):,.0f} Cr MCap</span>
            <span class="badge-green">P/E: {val.get('pe_ratio', 0):.1f}×</span>
        </div>
    </div>
</div>
""")

# ── 5 Glowing KPI Cards ───────────────────────────────────────────────────────
def _v(df, col, fmt='.1f', suffix='%', prefix=''):
    if df.empty or col not in df.columns:
        return 'N/A'
    val_num = df.sort_values('year').iloc[-1].get(col)
    if val_num is None or pd.isna(val_num):
        return 'N/A'
    return f"{prefix}{float(val_num):{fmt}}{suffix}"

def _delta_pair(df, col):
    if df.empty or col not in df.columns or len(df) < 2:
        return None, True
    vals = df.sort_values('year')[col].dropna()
    if len(vals) < 2:
        return None, True
    delta = float(vals.iloc[-1]) - float(vals.iloc[-2])
    arrow = '▲' if delta >= 0 else '▼'
    return f"{arrow} {delta:+.1f}pp", (delta >= 0)

if not ratios.empty:
    d_roe, p_roe = _delta_pair(ratios, 'return_on_equity_pct')
    d_roce, p_roce = _delta_pair(ratios, 'return_on_capital_employed_pct')
    d_npm, p_npm = _delta_pair(ratios, 'net_profit_margin_pct')
    render_kpi_cards([
        {'icon': '📈', 'label': 'Return on Equity', 'value': _v(ratios, 'return_on_equity_pct'), 'delta': d_roe, 'delta_pos': p_roe, 'sub': 'YoY Equity Return', 'tone': 'cyan'},
        {'icon': '💎', 'label': 'Return on Capital', 'value': _v(ratios, 'return_on_capital_employed_pct'), 'delta': d_roce, 'delta_pos': p_roce, 'sub': 'ROCE Efficiency', 'tone': 'violet'},
        {'icon': '💰', 'label': 'Net Profit Margin', 'value': _v(ratios, 'net_profit_margin_pct'), 'delta': d_npm, 'delta_pos': p_npm, 'sub': 'Bottom-Line Margin', 'tone': 'emerald'},
        {'icon': '⚖️', 'label': 'Debt-to-Equity', 'value': _v(ratios, 'debt_to_equity', '.2f', '×'), 'sub': f"5Y Rev CAGR: {_v(ratios, 'revenue_cagr_5yr')}", 'tone': 'sky'},
        {'icon': '🪙', 'label': 'Free Cash Flow', 'value': _v(ratios, 'free_cash_flow_cr', '.0f', ' Cr', prefix='₹'), 'sub': 'Latest Fiscal Period', 'tone': 'slate'},
    ])

st.divider()

# ── Visual Analytics: Financial Trajectory Tabs ───────────────────────────────
tab_pl, tab_ratios, tab_bs = st.tabs(['📊 10-Year Revenue & Profits', '📈 ROE & ROCE Long-Term Trend', '🏛️ Balance Sheet Capitalization'])

with tab_pl:
    if not pl.empty:
        st.subheader('Revenue & Net Profit History (₹ Crore)')
        pl_plot = pl.sort_values('year').tail(10)
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=pl_plot['year'],
            y=pl_plot['sales'],
            name='Revenue / Sales',
            marker_color='#06b6d4'
        ))
        fig.add_trace(go.Bar(
            x=pl_plot['year'],
            y=pl_plot['net_profit'],
            name='Net Profit (PAT)',
            marker_color='#10b981'
        ))
        
        fig.update_layout(
            barmode='group',
            template='plotly_dark',
            height=340,
            margin=dict(l=10, r=10, t=20, b=10),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            xaxis=dict(gridcolor='#1e293b'),
            yaxis=dict(gridcolor='#1e293b', title='₹ Crore'),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
            transition=dict(duration=500, easing='cubic-in-out')
        )
        st.plotly_chart(fig, use_container_width=True)

with tab_ratios:
    if not ratios.empty:
        st.subheader('Return on Capital Employed vs Return on Equity (%)')
        r_plot = ratios.sort_values('year')
        
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(
            x=r_plot['year'],
            y=r_plot['return_on_capital_employed_pct'],
            name='ROCE (%)',
            mode='lines+markers',
            line=dict(color='#06b6d4', width=3),
            marker=dict(size=7)
        ))
        fig2.add_trace(go.Scatter(
            x=r_plot['year'],
            y=r_plot['return_on_equity_pct'],
            name='ROE (%)',
            mode='lines+markers',
            line=dict(color='#f59e0b', width=2.5, dash='dash'),
            marker=dict(size=6)
        ))
        
        fig2.update_layout(
            template='plotly_dark',
            height=340,
            margin=dict(l=10, r=10, t=20, b=10),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            xaxis=dict(gridcolor='#1e293b'),
            yaxis=dict(gridcolor='#1e293b', title='Percentage (%)'),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
            transition=dict(duration=500, easing='cubic-in-out')
        )
        st.plotly_chart(fig2, use_container_width=True)

with tab_bs:
    if not bs.empty:
        st.subheader('Total Assets vs Borrowings (₹ Crore)')
        bs_plot = bs.sort_values('year').tail(10)
        
        fig3 = go.Figure()
        fig3.add_trace(go.Bar(
            x=bs_plot['year'],
            y=bs_plot['total_assets'],
            name='Total Assets',
            marker_color='#3b82f6'
        ))
        fig3.add_trace(go.Bar(
            x=bs_plot['year'],
            y=bs_plot['borrowings'],
            name='Total Borrowings (Debt)',
            marker_color='#ef4444'
        ))
        
        fig3.update_layout(
            barmode='group',
            template='plotly_dark',
            height=340,
            margin=dict(l=10, r=10, t=20, b=10),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            xaxis=dict(gridcolor='#1e293b'),
            yaxis=dict(gridcolor='#1e293b', title='₹ Crore'),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
            transition=dict(duration=500, easing='cubic-in-out')
        )
        st.plotly_chart(fig3, use_container_width=True)

st.divider()

# ── Pros & Cons Badges ────────────────────────────────────────────────────────
st.subheader('💡 Algorithmic Fundamental Insights (Pros & Cons)')

pc = get_pros_cons(selected_ticker)
col_pros, col_cons = st.columns(2)

with col_pros:
    st.markdown("#### **✅ Fundamental Strengths (Pros)**")
    has_pros = False
    if not pc.empty:
        if 'type' in pc.columns:
            pros_df = pc[pc['type'].astype(str).str.upper() == 'PRO']
            for _, row in pros_df.iterrows():
                has_pros = True
                conf = row.get('confidence_pct', 80)
                st.html(f"""
                <div class="insight-card-pro">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 8px;">
                        <span style="color: #6ee7b7; font-size: 0.92rem; font-weight: 500;">✔ {row['text']}</span>
                        <span class="badge-green" style="font-size: 0.72rem; padding: 2px 8px; white-space: nowrap;">{conf}% Conf.</span>
                    </div>
                </div>
                """)
        elif 'pros' in pc.columns:
            for _, row in pc.iterrows():
                if row.get('pros') and str(row['pros']) != 'nan':
                    has_pros = True
                    st.html(f"""
                    <div class="insight-card-pro">
                        <span style="color: #6ee7b7; font-size: 0.92rem;">✔ {row['pros']}</span>
                    </div>
                    """)
    if not has_pros:
        st.info("Demonstrates consistent financial baseline metrics with no acute operational friction.")

with col_cons:
    st.markdown("#### **❌ Risks & Vigilance Areas (Cons)**")
    has_cons = False
    if not pc.empty:
        if 'type' in pc.columns:
            cons_df = pc[pc['type'].astype(str).str.upper() == 'CON']
            for _, row in cons_df.iterrows():
                has_cons = True
                conf = row.get('confidence_pct', 75)
                st.html(f"""
                <div class="insight-card-con">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 8px;">
                        <span style="color: #fca5a5; font-size: 0.92rem; font-weight: 500;">✖ {row['text']}</span>
                        <span class="badge-red" style="font-size: 0.72rem; padding: 2px 8px; white-space: nowrap;">{conf}% Conf.</span>
                    </div>
                </div>
                """)
        elif 'cons' in pc.columns:
            for _, row in pc.iterrows():
                if row.get('cons') and str(row['cons']) != 'nan':
                    has_cons = True
                    st.html(f"""
                    <div class="insight-card-con">
                        <span style="color: #fca5a5; font-size: 0.92rem;">✖ {row['cons']}</span>
                    </div>
                    """)
    if not has_cons:
        st.success("Clean balance sheet with no acute financial deterioration flags detected.")
