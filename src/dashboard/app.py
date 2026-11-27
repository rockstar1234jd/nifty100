"""
app.py
Main Streamlit router shell — N100 Financial Intelligence Platform.

Run from project root:
    streamlit run src/dashboard/app.py
"""

import os
import sys

# Make project root importable across all routed pages
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

import streamlit as st
from src.dashboard.utils.db import get_companies
from src.dashboard.utils.ui import (
    inject_locomotive_ui,
    render_locomotive_ticker,
    render_sidebar_brand,
)

# ── Page config (must be the FIRST Streamlit call) ───────────────────────────
st.set_page_config(
    page_title='N100 | Financial Intelligence Platform',
    page_icon='💎',
    layout='wide',
    initial_sidebar_state='expanded',
)

st.session_state['_router_active'] = True

# ── Aurora FinTech Design System & Sidebar Brand ─────────────────────────────
inject_locomotive_ui()
render_sidebar_brand()

# ── Global Top Utility Bar (Brand + Ticker Search / Selector) ────────────────
try:
    cos_df = get_companies()
    ticker_options = sorted([f"{r['id']} — {r['company_name']}" for _, r in cos_df.iterrows()])
    default_idx = next((i for i, opt in enumerate(ticker_options) if opt.startswith('RELIANCE —')), 0)
    if 'selected_ticker' not in st.session_state and ticker_options:
        st.session_state['selected_ticker'] = ticker_options[default_idx].split(' — ')[0]

    tb_left, tb_right = st.columns([2.2, 1.3])
    with tb_left:
        render_locomotive_ticker()
    with tb_right:
        current_tk = st.session_state.get('selected_ticker', 'RELIANCE')
        cur_idx = next((i for i, opt in enumerate(ticker_options) if opt.startswith(f"{current_tk} —")), default_idx)
        chosen = st.selectbox(
            'Select Company',
            ticker_options,
            index=cur_idx,
            label_visibility='collapsed',
            key='global_company_bar',
        )
        if chosen:
            st.session_state['selected_ticker'] = chosen.split(' — ')[0].strip()
except Exception:
    render_locomotive_ticker()

# ── Native Multi-Page Router (No Viva / Examiner Tour Screen) ────────────────
pg = st.navigation([
    st.Page('screens/01_home.py', title='Overview', icon='🏠', url_path='home', default=True),
    st.Page('screens/02_profile.py', title='Company Profile', icon='🏢', url_path='profile'),
    st.Page('screens/03_screener.py', title='Screener', icon='🔎', url_path='screener'),
    st.Page('screens/04_peers.py', title='Peer Comparison', icon='📊', url_path='peers'),
    st.Page('screens/05_trends.py', title='Trends Analysis', icon='📈', url_path='trends'),
    st.Page('screens/06_sectors.py', title='Sector Analysis', icon='🌐', url_path='sectors'),
    st.Page('screens/07_capital.py', title='Capital Allocation', icon='💰', url_path='capital'),
    st.Page('screens/08_reports.py', title='Valuation & Reports', icon='💎', url_path='reports'),
    st.Page('screens/09_machine_learning.py', title='ML & Forensics', icon='🤖', url_path='machine_learning'),
])
pg.run()
