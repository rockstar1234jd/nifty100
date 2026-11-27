"""
04_peers.py — Peer Group Benchmarking & Radar Comparison Screen.
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from src.dashboard.utils.db import get_peers, get_peer_group_names
from src.dashboard.utils.ui import (
    inject_locomotive_ui,
    render_kpi_cards,
    render_locomotive_ticker,
    render_page_header,
)

# ── Inject Locomotive Styles & Live Ticker (when run standalone) ──────────────
if not st.session_state.get('_router_active'):
    inject_locomotive_ui()
    render_locomotive_ticker()

# ── Page Header ───────────────────────────────────────────────────────────────
render_page_header(
    title="Peer Group Benchmarking & Radar Intelligence",
    subtitle="Nifty 100 Financial Analytics  •  Multi-Dimensional Comparative Analytics vs Industry Medians",
    badge_text="Radar Analytics",
    badge_class="badge-purple"
)

# ── Peer group selector ───────────────────────────────────────────────────────
peer_groups = get_peer_group_names()

if not peer_groups:
    st.warning('No peer groups found in database.')
    st.stop()

col_pg1, col_pg2 = st.columns([1.5, 2])
with col_pg1:
    selected_group = st.selectbox('📊 Select Industry Peer Cohort', peer_groups)

peers_df = get_peers(selected_group)
if peers_df.empty:
    st.warning(f'No companies found in cohort: {selected_group}')
    st.stop()

with col_pg2:
    selected_company = st.selectbox(
        '🏢 Benchmark Focus Enterprise',
        peers_df['company_name'].tolist()
    )

company_row = peers_df[peers_df['company_name'] == selected_company].iloc[0]
co_code = company_row.get('company_id', company_row.get('id', selected_company))

# ── Summary KPI Row for Cohort ────────────────────────────────────────────────
st.subheader(f'📌 Cohort Profile: {selected_group} ({len(peers_df)} Enterprises)')

render_kpi_cards([
    {'icon': '🏢', 'label': 'Cohort Size', 'value': f'{len(peers_df)} Cos', 'sub': selected_group, 'tone': 'cyan'},
    {'icon': '📈', 'label': 'Cohort Mean ROE', 'value': f"{peers_df['return_on_equity_pct'].mean():.1f}%", 'sub': 'Equity Efficiency', 'tone': 'emerald'},
    {'icon': '💎', 'label': 'Cohort Mean ROCE', 'value': f"{peers_df['return_on_capital_employed_pct'].mean():.1f}%", 'sub': 'Capital Efficiency', 'tone': 'violet'},
    {'icon': '⚖️', 'label': 'Cohort Median D/E', 'value': f"{peers_df['debt_to_equity'].median():.2f}×", 'sub': 'Peer Leverage Baseline', 'tone': 'sky'},
])

st.divider()

# ── Radar Comparison & Bar Benchmarking ───────────────────────────────────────
col_radar, col_bars = st.columns([1.2, 1])

# Radar metrics with normalized 0-100 scaling
RADAR_DIMS = [
    ('return_on_capital_employed_pct', 'ROCE (Efficiency)', 50.0),
    ('return_on_equity_pct', 'ROE (Equity Return)', 40.0),
    ('net_profit_margin_pct', 'Net Margin', 30.0),
    ('interest_coverage', 'Solvency (ICR)', 25.0),
]

def norm_score(val, max_scale):
    if pd.isna(val) or val is None:
        return 0.0
    return min(max(float(val), 0.0), max_scale) / max_scale * 100.0

co_scores = []
peer_scores = []
categories = []

for col, label, max_s in RADAR_DIMS:
    categories.append(label)
    co_scores.append(norm_score(company_row.get(col), max_s))
    peer_scores.append(norm_score(peers_df[col].mean(), max_s))

# Add inverted D/E (lower is better -> higher score)
categories.append('Balance Sheet Strength (Low Debt)')
co_de = company_row.get('debt_to_equity', 1.0)
peer_de = peers_df['debt_to_equity'].mean()
co_scores.append(max(0.0, 100.0 - (co_de * 40.0)))
peer_scores.append(max(0.0, 100.0 - (peer_de * 40.0)))

# Close radar loop
cat_closed = categories + [categories[0]]
co_closed = co_scores + [co_scores[0]]
peer_closed = peer_scores + [peer_scores[0]]

with col_radar:
    st.subheader(f'📡 Spider Radar: {co_code} vs Cohort Average')
    
    fig_radar = go.Figure()
    fig_radar.add_trace(go.Scatterpolar(
        r=co_closed,
        theta=cat_closed,
        fill='toself',
        name=co_code,
        line_color='#06b6d4',
        fillcolor='rgba(6, 182, 212, 0.3)',
        marker=dict(size=6)
    ))
    fig_radar.add_trace(go.Scatterpolar(
        r=peer_closed,
        theta=cat_closed,
        fill='toself',
        name='Cohort Benchmark',
        line_color='#f59e0b',
        fillcolor='rgba(245, 158, 11, 0.15)',
        line=dict(dash='dot')
    ))
    
    fig_radar.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], color='#64748b', gridcolor='#1e293b'),
            angularaxis=dict(color='#cbd5e1', gridcolor='#1e293b')
        ),
        template='plotly_dark',
        height=380,
        margin=dict(l=30, r=30, t=20, b=20),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        paper_bgcolor='rgba(0,0,0,0)',
        transition=dict(duration=500, easing='cubic-in-out')
    )
    st.plotly_chart(fig_radar, use_container_width=True)

with col_bars:
    st.subheader('📊 Delta Against Peer Mean')
    
    metrics_to_compare = [
        ('ROCE (%)', company_row.get('return_on_capital_employed_pct'), peers_df['return_on_capital_employed_pct'].mean()),
        ('ROE (%)', company_row.get('return_on_equity_pct'), peers_df['return_on_equity_pct'].mean()),
        ('Net Margin (%)', company_row.get('net_profit_margin_pct'), peers_df['net_profit_margin_pct'].mean()),
        ('Debt/Equity (×)', company_row.get('debt_to_equity'), peers_df['debt_to_equity'].mean()),
    ]
    
    bar_m = []
    bar_co = []
    bar_peer = []
    for m_label, c_val, p_val in metrics_to_compare:
        bar_m.append(m_label)
        bar_co.append(round(c_val, 2) if pd.notna(c_val) else 0)
        bar_peer.append(round(p_val, 2) if pd.notna(p_val) else 0)
        
    fig_comp = go.Figure()
    fig_comp.add_trace(go.Bar(name=co_code, x=bar_m, y=bar_co, marker_color='#06b6d4'))
    fig_comp.add_trace(go.Bar(name='Peer Mean', x=bar_m, y=bar_peer, marker_color='#475569'))
    
    fig_comp.update_layout(
        barmode='group',
        template='plotly_dark',
        height=380,
        margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(15, 23, 42, 0.5)',
        xaxis=dict(gridcolor='#1e293b'),
        yaxis=dict(gridcolor='#1e293b'),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        transition=dict(duration=500, easing='cubic-in-out')
    )
    st.plotly_chart(fig_comp, use_container_width=True)

st.divider()

# ── Detailed Cohort Comparison Table ──────────────────────────────────────────
st.subheader('📋 Cohort Financial Scorecard')

display_cols = [
    'company_id', 'company_name', 'return_on_equity_pct',
    'return_on_capital_employed_pct', 'net_profit_margin_pct',
    'debt_to_equity', 'interest_coverage'
]
avail_cols = [c for c in display_cols if c in peers_df.columns]

cohort_display = peers_df[avail_cols].copy().rename(columns={
    'company_id': 'Ticker',
    'company_name': 'Enterprise',
    'return_on_equity_pct': 'ROE (%)',
    'return_on_capital_employed_pct': 'ROCE (%)',
    'net_profit_margin_pct': 'NPM (%)',
    'debt_to_equity': 'D/E (×)',
    'interest_coverage': 'Interest Coverage (×)'
})

st.dataframe(
    cohort_display.style.format({
        'ROE (%)': '{:.1f}%',
        'ROCE (%)': '{:.1f}%',
        'NPM (%)': '{:.1f}%',
        'D/E (×)': '{:.2f}×',
        'Interest Coverage (×)': '{:.1f}×'
    }),
    use_container_width=True,
    hide_index=True,
    height=280
)
