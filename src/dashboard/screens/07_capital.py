"""
07_capital.py — Corporate Capital Allocation Behavior & Treemap Intelligence Screen.
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from pathlib import Path
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.dashboard.utils.db import get_companies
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
    title="Corporate Capital Allocation Regimes",
    subtitle="Nifty 100 Financial Analytics  •  Behavioral Cash Flow Taxonomy  •  Strategic Regime Shifts",
    badge_text="Capital Taxonomy",
    badge_class="badge-purple"
)

# ── Load Capital Allocation Data ──────────────────────────────────────────────
with sqlite3.connect(DB_PATH) as conn:
    try:
        cap_df = pd.read_sql("SELECT * FROM capital_allocation", conn)
    except Exception:
        cap_df = pd.read_csv('output/capital_allocation.csv')
        
    try:
        changes_df = pd.read_sql("SELECT * FROM pattern_changes", conn)
    except Exception:
        changes_df = pd.read_csv('output/pattern_changes.csv')

companies = get_companies()

# Get latest pattern per company
latest_cap = cap_df.sort_values(['company_id', 'year'], ascending=[True, False]).groupby('company_id').first().reset_index()
latest_cap = latest_cap.merge(companies[['id', 'company_name', 'broad_sector']], left_on='company_id', right_on='id', how='left')

# ── Summary KPI Strip ─────────────────────────────────────────────────────────
unique_patterns = latest_cap['pattern_label'].nunique()
growth_count = (latest_cap['pattern_label'].str.contains('Growth', case=False, na=False)).sum()
mature_count = (latest_cap['pattern_label'].str.contains('Mature|Dividend|Cow', case=False, na=False)).sum()
shifts_count = len(changes_df)

render_kpi_cards([
    {'icon': '🧬', 'label': 'Allocation Archetypes', 'value': f'{unique_patterns} Regimes', 'sub': 'Active Behavioral Patterns', 'tone': 'cyan'},
    {'icon': '🚀', 'label': 'Growth Reinvestors', 'value': f'{growth_count} Cos', 'sub': 'Aggressive Capex Deployment', 'tone': 'emerald'},
    {'icon': '👑', 'label': 'Mature / Dividend', 'value': f'{mature_count} Cos', 'sub': 'Shareholder Cash Return', 'tone': 'violet'},
    {'icon': '🔄', 'label': 'Historical Regime Shifts', 'value': f'{shifts_count} Shifts', 'sub': 'Logged Longitudinal Pivots', 'tone': 'sky'},
])

st.divider()

# ── Treemap Visualization ─────────────────────────────────────────────────────
st.subheader('🗂️ Capital Allocation Hierarchy Treemap')
st.caption('Area corresponds to corporate density | Grouped by Allocation Pattern & Broad Sector')

treemap_data = latest_cap.copy()
treemap_data['weight'] = 1

fig_tree = px.treemap(
    treemap_data,
    path=['pattern_label', 'broad_sector', 'company_name'],
    values='weight',
    color='pattern_label',
    color_discrete_sequence=px.colors.qualitative.Prism,
    template='plotly_dark',
    height=550
)
fig_tree.update_traces(
    textposition='middle center',
    marker=dict(line=dict(width=1.5, color='#0f172a'))
)
fig_tree.update_layout(
    margin=dict(l=10, r=10, t=20, b=10),
    paper_bgcolor='rgba(0,0,0,0)'
)
st.plotly_chart(fig_tree, use_container_width=True)

st.divider()

# ── Dual Tabs: Regime Definitions vs Historical Shifts ────────────────────────
tab_regimes, tab_migration = st.tabs(['📋 Regime Taxonomy & Company Roster', '🔄 Historical Allocation Migrations'])

with tab_regimes:
    st.subheader('Enterprise Breakdown by Capital Regime')
    
    selected_regime = st.selectbox(
        'Select Regime to Inspect Roster',
        ['All Regimes'] + sorted(latest_cap['pattern_label'].dropna().unique().tolist())
    )
    
    roster_view = latest_cap.copy()
    if selected_regime != 'All Regimes':
        roster_view = roster_view[roster_view['pattern_label'] == selected_regime]
        
    st.dataframe(
        roster_view[['company_id', 'company_name', 'broad_sector', 'pattern_label', 'cfo_sign', 'cfi_sign', 'cff_sign']]
        .rename(columns={
            'company_id': 'Ticker',
            'company_name': 'Enterprise',
            'broad_sector': 'Broad Sector',
            'pattern_label': 'Capital Allocation Regime',
            'cfo_sign': 'CFO Sign',
            'cfi_sign': 'CFI Sign',
            'cff_sign': 'CFF Sign'
        }),
        use_container_width=True,
        hide_index=True,
        height=320
    )

with tab_migration:
    st.subheader('Strategic Shifts in Corporate Capital Deployment')
    st.markdown("""
    **Analytical Context:** When a corporation shifts its capital allocation regime (e.g. from *Growth Reinvestor* to *Deleveraging*), 
    it indicates a pivotal strategic inflection point—such as completing a major capex cycle or prioritizing debt retirement.
    """)
    
    if not changes_df.empty:
        changes_view = changes_df.merge(companies[['id', 'company_name']], left_on='company_id', right_on='id', how='left')
        
        st.dataframe(
            changes_view[['company_name', 'company_id', 'from_year', 'to_year', 'from_pattern', 'to_pattern']]
            .rename(columns={
                'company_name': 'Enterprise',
                'company_id': 'Ticker',
                'from_year': 'Prior Period',
                'to_year': 'Shifted Period',
                'from_pattern': 'Prior Regime',
                'to_pattern': 'Newly Adopted Regime'
            })
            .sort_values('Shifted Period', ascending=False)
            .head(30),
            use_container_width=True,
            hide_index=True,
            height=340
        )
