"""
05_trends.py — Multi-Metric Longitudinal Trends Analysis Screen.
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from src.dashboard.utils.db import get_companies, get_ratios
from src.dashboard.utils.ui import inject_locomotive_ui, render_locomotive_ticker, render_page_header

# ── Inject Locomotive Styles & Live Ticker (when run standalone) ──────────────
if not st.session_state.get('_router_active'):
    inject_locomotive_ui()
    render_locomotive_ticker()

# ── Page Header ───────────────────────────────────────────────────────────────
render_page_header(
    title="Multi-Metric Longitudinal Trends Analysis",
    subtitle="Nifty 100 Financial Analytics  •  10-Year Historical Trajectory  •  YoY Velocity Modeling",
    badge_text="10-Year History",
    badge_class="badge-blue"
)

# ── Company Selector ──────────────────────────────────────────────────────────
cos = get_companies()
options = sorted([f"{row['id']} — {row['company_name']}" for _, row in cos.iterrows()])
cur_tk = st.session_state.get('selected_ticker', 'RELIANCE')
def_idx = next((i for i, o in enumerate(options) if o.startswith(f"{cur_tk} —")), 0)

selected = st.selectbox('🔍 Select Enterprise for Trend Analysis', options, index=def_idx)
if not selected:
    st.info('Please select a company to view trends.')
    st.stop()

ticker = selected.split(' — ')[0].strip()

# ── Metric Selector (Max 3) ───────────────────────────────────────────────────
AVAILABLE_METRICS = {
    'return_on_capital_employed_pct': 'ROCE (%)',
    'return_on_equity_pct': 'ROE (%)',
    'net_profit_margin_pct': 'Net Margin (%)',
    'operating_profit_margin_pct': 'Operating Margin (%)',
    'debt_to_equity': 'Debt-to-Equity (×)',
    'interest_coverage': 'Interest Coverage (×)',
    'revenue_cagr_5yr': '5Y Revenue CAGR (%)',
    'free_cash_flow_cr': 'Free Cash Flow (₹ Cr)',
    'composite_quality_score': 'Quality Score (0-100)'
}

col_s1, col_s2 = st.columns([2.5, 1])
with col_s1:
    selected_metrics = st.multiselect(
        '📊 Select Up to 3 Key Metrics for Comparative Tracking',
        options=list(AVAILABLE_METRICS.values()),
        default=['ROCE (%)', 'ROE (%)'],
        max_selections=3
    )
with col_s2:
    norm_mode = st.checkbox('⚡ Normalize to Base 100 Index', value=False, help='Scales all metrics to 100 at the starting year to compare relative growth rates on a single axis.')

if not selected_metrics:
    st.warning('Please select at least one metric to visualize.')
    st.stop()

metric_cols = [k for k, v in AVAILABLE_METRICS.items() if v in selected_metrics]

# ── Load Ratio Data ───────────────────────────────────────────────────────────
ratios = get_ratios(ticker)
if ratios.empty:
    st.warning(f'No historical data available for {ticker}')
    st.stop()

ratios = ratios.sort_values('year').tail(10)

# ── Visual Trend Chart ────────────────────────────────────────────────────────
st.subheader(f'Trajectory: {ticker} (Last {len(ratios)} Fiscal Periods)')

fig = go.Figure()
palette = ['#06b6d4', '#10b981', '#f59e0b', '#ec4899', '#8b5cf6']

for idx, col in enumerate(metric_cols):
    label = AVAILABLE_METRICS[col]
    if col not in ratios.columns:
        continue
    
    vals = ratios[col].fillna(0).values
    
    if norm_mode and len(vals) > 0 and vals[0] != 0:
        base = vals[0]
        y_vals = [(v / base) * 100.0 for v in vals]
        y_axis_name = "Index (Base Year = 100)"
    else:
        y_vals = vals
        y_axis_name = "Raw Metric Value"
        
    fig.add_trace(go.Scatter(
        x=ratios['year'],
        y=y_vals,
        name=label,
        mode='lines+markers',
        line=dict(color=palette[idx % len(palette)], width=3),
        marker=dict(size=7)
    ))

fig.update_layout(
    template='plotly_dark',
    height=420,
    margin=dict(l=10, r=10, t=20, b=10),
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(15, 23, 42, 0.5)',
    xaxis=dict(title='Fiscal Period', gridcolor='#1e293b'),
    yaxis=dict(title=y_axis_name, gridcolor='#1e293b'),
    legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
    hovermode='x unified',
    transition=dict(duration=500, easing='cubic-in-out')
)
st.plotly_chart(fig, use_container_width=True)

st.divider()

# ── Year-Over-Year Velocity & Delta Table ──────────────────────────────────────
st.subheader('📊 Year-over-Year (YoY) Velocity Table')

yoy_rows = []
years = ratios['year'].values

for col in metric_cols:
    label = AVAILABLE_METRICS[col]
    if col not in ratios.columns:
        continue
    vals = ratios[col].values
    
    for i in range(1, len(vals)):
        v_prev = vals[i-1]
        v_curr = vals[i]
        
        if pd.notna(v_curr) and pd.notna(v_prev):
            diff = v_curr - v_prev
            pct = ((diff / abs(v_prev)) * 100.0) if v_prev != 0 else 0.0
            yoy_rows.append({
                'Metric': label,
                'Period Transition': f"{years[i-1]} → {years[i]}",
                'Baseline Value': round(v_prev, 2),
                'Subsequent Value': round(v_curr, 2),
                'Absolute Delta': round(diff, 2),
                'Relative Shift (%)': f"{pct:+.1f}%"
            })

if yoy_rows:
    yoy_df = pd.DataFrame(yoy_rows)
    st.dataframe(yoy_df, use_container_width=True, hide_index=True, height=320)
else:
    st.info('Insufficient longitudinal points for YoY comparison.')
