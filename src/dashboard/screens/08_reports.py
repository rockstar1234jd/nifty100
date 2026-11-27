"""
08_reports.py — Valuation & Institutional Reports Screen.
Matches the Aurora FinTech executive layout:
  - 5 Glowing Valuation KPI Cards (P/E, P/B, EV/EBITDA, Discount to 5Y Avg, Intrinsic Range)
  - Multi-Line Valuation Trend Chart with glowing area fill & terminal pill annotations
  - Dynamic Valuation Summary & 3-Format Report Export (Excel / CSV / PDF Tearsheet)
  - Cash-Flow Quality Radial Gauge + 5 Gradient Bars & Analyst Notes (Pros / Cons)
"""

import html
import io
import os
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.dashboard.utils.db import (
    get_companies,
    get_documents,
    get_pros_cons,
    get_ratios,
    get_valuation,
)
from src.dashboard.utils.ui import (
    apply_plotly_locomotive,
    inject_locomotive_ui,
    render_cashflow_quality_card,
    render_kpi_cards,
    render_locomotive_ticker,
    render_page_header,
    render_pros_cons_panel,
)
from src.reports.tearsheet import DB_PATH, generate_tearsheet_reportlab, get_company_data

if not st.session_state.get('_router_active'):
    inject_locomotive_ui()
    render_locomotive_ticker()

# ── Company Context (synced with global bar or standalone picker) ─────────────
cos = get_companies()
if cos.empty:
    st.warning('No companies available in database.')
    st.stop()

ticker_map = {r['id']: r for _, r in cos.iterrows()}
if not st.session_state.get('_router_active'):
    opts = sorted([f"{r['id']} — {r['company_name']}" for _, r in cos.iterrows()])
    def_i = next((i for i, o in enumerate(opts) if o.startswith('RELIANCE —')), 0)
    sel = st.selectbox('🔍 Select Enterprise', opts, index=def_i)
    ticker = sel.split(' — ')[0].strip()
else:
    ticker = st.session_state.get('selected_ticker', 'RELIANCE')
    if ticker not in ticker_map:
        ticker = cos['id'].iloc[0]

co_info = ticker_map[ticker]
company_name = co_info['company_name']
broad_sector = co_info.get('broad_sector') or 'Nifty 100'

# ── Page Header & Breadcrumb ──────────────────────────────────────────────────
render_page_header(
    title='Valuation & Reports',
    subtitle=f'Nifty 100 Financial Analytics  •  Performance  •  Valuation & Reports  •  Company: {ticker} ({company_name})',
    badge_text=f'{broad_sector}',
    badge_class='badge-blue',
)

# ── Load Valuation, Ratios, Cashflow Intelligence & Pros/Cons ─────────────────
val_df = get_valuation(ticker).sort_values('year')
ratios_df = get_ratios(ticker).sort_values('year')
pc_df = get_pros_cons(ticker)

with sqlite3.connect(DB_PATH) as conn:
    cf_intel_df = pd.read_sql(
        "SELECT * FROM cashflow_intelligence WHERE company_id=?",
        conn, params=(ticker,)
    )

# Helper numeric extractions
def _latest(df, col, default=0.0):
    if df.empty or col not in df.columns:
        return default
    s = pd.to_numeric(df[col], errors='coerce').dropna()
    return float(s.iloc[-1]) if not s.empty else default

def _mean_last_n(df, col, n=5, default=0.0):
    if df.empty or col not in df.columns:
        return default
    s = pd.to_numeric(df[col], errors='coerce').dropna().tail(n)
    return float(s.mean()) if not s.empty else default

pe_now = _latest(val_df, 'pe_ratio')
pb_now = _latest(val_df, 'pb_ratio')
ev_now = _latest(val_df, 'ev_ebitda')
mcap_now = _latest(val_df, 'market_cap_crore')

pe_5y = _mean_last_n(val_df, 'pe_ratio', 5, pe_now)
pb_5y = _mean_last_n(val_df, 'pb_ratio', 5, pb_now)
ev_5y = _mean_last_n(val_df, 'ev_ebitda', 5, ev_now)

def _pct_diff(cur, avg):
    if not avg or avg <= 0 or cur <= 0:
        return None
    return ((cur - avg) / avg) * 100.0

pe_diff = _pct_diff(pe_now, pe_5y)
pb_diff = _pct_diff(pb_now, pb_5y)
ev_diff = _pct_diff(ev_now, ev_5y)

# Estimate intrinsic value range from EPS × 5-Yr Avg P/E (±10%) when EPS > 0
eps_now = _latest(ratios_df, 'earnings_per_share', 0.0)
if eps_now > 0 and pe_5y > 0:
    mid_price = eps_now * pe_5y
    low_p = mid_price * 0.90
    high_p = mid_price * 1.12
    intrinsic_str = f'₹{low_p:,.0f} – ₹{high_p:,.0f}'
    intrinsic_sub = 'EPS × 5Y Historical Mean P/E (±10%)'
else:
    intrinsic_str = f'₹{mcap_now:,.0f} Cr' if mcap_now > 0 else 'N/A'
    intrinsic_sub = 'Latest Reported Market Cap'

# ── ROW 1: 5 Glowing Colored KPI Cards ────────────────────────────────────────
def _fmt_delta(d):
    if d is None:
        return None, True
    arrow = '▼' if d < 0 else '▲'
    return f'{arrow} {d:+.1f}%', (d <= 0)  # Lower multiple = discount (green)

d_pe_txt, d_pe_pos = _fmt_delta(pe_diff)
d_pb_txt, d_pb_pos = _fmt_delta(pb_diff)
d_ev_txt, d_ev_pos = _fmt_delta(ev_diff)

disc_txt = f'{pe_diff:+.1f}%' if pe_diff is not None else 'N/A'
disc_sub = 'Discount to 5Y Multiple' if (pe_diff is not None and pe_diff < 0) else 'Premium vs 5Y Multiple'

render_kpi_cards([
    {
        'icon': '💎', 'label': 'P/E (TTM)',
        'value': f'{pe_now:.1f}×' if pe_now > 0 else 'N/A',
        'delta': d_pe_txt, 'delta_pos': d_pe_pos,
        'sub': f'vs 5Y Avg ({pe_5y:.1f}×)' if pe_5y > 0 else 'Trailing Price/Earnings',
        'tone': 'cyan',
    },
    {
        'icon': '📊', 'label': 'P/B',
        'value': f'{pb_now:.1f}×' if pb_now > 0 else 'N/A',
        'delta': d_pb_txt, 'delta_pos': d_pb_pos,
        'sub': f'vs 5Y Avg ({pb_5y:.1f}×)' if pb_5y > 0 else 'Price to Book Value',
        'tone': 'violet',
    },
    {
        'icon': '📈', 'label': 'EV/EBITDA',
        'value': f'{ev_now:.1f}×' if ev_now > 0 else 'N/A',
        'delta': d_ev_txt, 'delta_pos': d_ev_pos,
        'sub': f'vs 5Y Avg ({ev_5y:.1f}×)' if ev_5y > 0 else 'Enterprise Value / EBITDA',
        'tone': 'emerald',
    },
    {
        'icon': '🏷️', 'label': 'Discount to 5Y Avg',
        'value': disc_txt,
        'sub': disc_sub,
        'tone': 'sky',
    },
    {
        'icon': '🎯', 'label': 'Intrinsic Value Range',
        'value': intrinsic_str,
        'sub': intrinsic_sub,
        'tone': 'slate',
    },
])

# ── ROW 2: Valuation Trend Chart (Left) | Valuation Summary + Export (Right) ──
col_trend, col_right = st.columns([1.55, 1.0], gap='medium')

with col_trend:
    st.html(
        '<div class="glass-panel" style="padding:14px 18px 4px 18px;margin-bottom:0;">'
        '<div class="glass-panel-title" style="margin-bottom:4px;">'
        '<span>📈 Valuation Trend (Last 5–6 Years)</span>'
        '<span style="font-size:0.76rem;color:#94a3b8;">Multiples Trajectory (×)</span>'
        '</div></div>'
    )
    if not val_df.empty:
        v_plot = val_df.tail(6).copy()
        v_plot['fy'] = v_plot['year'].astype(str).apply(lambda y: f'FY{y[-2:]}')

        fig_val = go.Figure()
        fig_val.add_trace(go.Scatter(
            x=v_plot['fy'], y=v_plot['pe_ratio'],
            name='P/E', mode='lines+markers',
            line=dict(color='#22d3ee', width=3),
            marker=dict(size=7, color='#22d3ee', line=dict(color='#040d17', width=1.5)),
            fill='tozeroy',
            fillcolor='rgba(34, 211, 238, 0.11)',
        ))
        if 'ev_ebitda' in v_plot.columns:
            fig_val.add_trace(go.Scatter(
                x=v_plot['fy'], y=v_plot['ev_ebitda'],
                name='EV/EBITDA', mode='lines+markers',
                line=dict(color='#34d399', width=2.5),
                marker=dict(size=6, color='#34d399'),
            ))
        if 'pb_ratio' in v_plot.columns:
            fig_val.add_trace(go.Scatter(
                x=v_plot['fy'], y=v_plot['pb_ratio'],
                name='P/B', mode='lines+markers',
                line=dict(color='#c084fc', width=2.5),
                marker=dict(size=6, color='#c084fc'),
            ))

        # Terminal callout annotations matching mockup
        last_fy = v_plot['fy'].iloc[-1]
        for col_n, lbl, bg_col in [
            ('pe_ratio', f'P/E: {pe_now:.1f}×', '#0891b2'),
            ('ev_ebitda', f'EV/EBITDA: {ev_now:.1f}×', '#059669'),
            ('pb_ratio', f'P/B: {pb_now:.1f}×', '#7c3aed'),
        ]:
            if col_n in v_plot.columns and pd.notna(v_plot[col_n].iloc[-1]):
                fig_val.add_annotation(
                    x=last_fy, y=float(v_plot[col_n].iloc[-1]),
                    text=f'<b>{lbl}</b>', showarrow=False,
                    xanchor='left', xshift=8,
                    bgcolor=bg_col, bordercolor='rgba(255,255,255,0.25)',
                    borderwidth=1, borderpad=3,
                    font=dict(size=10.5, color='#ffffff'),
                )

        apply_plotly_locomotive(fig_val, height=330)
        fig_val.update_layout(
            margin=dict(l=12, r=105, t=14, b=14),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
            yaxis=dict(title='Multiple (×)', gridcolor='rgba(148,163,184,0.08)'),
            hovermode='x unified',
        )
        st.plotly_chart(fig_val, use_container_width=True)
    else:
        st.info(f'Historical valuation multiples unavailable for {ticker}.')

with col_right:
    # Valuation Summary Glass Card
    if pe_diff is not None and pe_diff <= -5.0:
        badge_lbl, pill_cls = 'Undervalued', 'status-pill-green'
        headline = 'The stock appears <span style="color:#34d399;">undervalued.</span>'
        desc = (
            f'Trading at a {abs(pe_diff):.1f}% discount to its 5Y average P/E ({pe_5y:.1f}×), '
            f'with EV/EBITDA at {ev_now:.1f}× vs historical {ev_5y:.1f}×, supporting a constructive risk-reward profile.'
        )
    elif pe_diff is not None and pe_diff >= 12.0:
        badge_lbl, pill_cls = 'Premium Valuation', 'status-pill-amber'
        headline = 'The stock trades at a <span style="color:#fbbf24;">growth premium.</span>'
        desc = (
            f'Currently priced {pe_diff:.1f}% above its 5Y average P/E ({pe_5y:.1f}×), '
            f'reflecting elevated market expectations for earnings compounding and capital efficiency.'
        )
    else:
        badge_lbl, pill_cls = 'Fairly Valued', 'status-pill-green'
        headline = 'The stock appears <span style="color:#22d3ee;">fairly valued.</span>'
        desc = (
            f'Multiples align closely with 5-year historical bands (P/E {pe_now:.1f}× vs {pe_5y:.1f}× avg, '
            f'EV/EBITDA {ev_now:.1f}×), indicating balanced institutional pricing.'
        )

    st.html(
        '<div class="glass-panel" style="margin-bottom:14px;">'
        f'<div class="glass-panel-title"><span>⚖️ Valuation Summary</span>'
        f'<span class="{pill_cls}">{badge_lbl}</span></div>'
        f'<div style="font-size:1.12rem;font-weight:700;color:#ffffff;margin-bottom:8px;">{headline}</div>'
        f'<div style="font-size:0.86rem;color:#cbd5e1;line-height:1.5;">{html.escape(desc)}</div>'
        '</div>'
    )

    # Report Export Glass Card (Excel | CSV | PDF)
    st.html(
        '<div class="glass-panel" style="padding:14px 18px 8px 18px;margin-bottom:8px;">'
        '<div class="glass-panel-title" style="margin-bottom:4px;">'
        '<span>📤 Report Export</span>'
        '<span style="font-size:0.75rem;color:#94a3b8;">Instant Multi-Format</span>'
        '</div></div>'
    )

    # Build Excel, CSV & PDF payloads on demand
    excel_buf = io.BytesIO()
    with pd.ExcelWriter(excel_buf, engine='openpyxl') as writer:
        if not val_df.empty:
            val_df.to_excel(writer, sheet_name='Valuation', index=False)
        if not ratios_df.empty:
            ratios_df.to_excel(writer, sheet_name='Financial_Ratios', index=False)
        if not pc_df.empty:
            pc_df.to_excel(writer, sheet_name='Analyst_Notes', index=False)
    excel_bytes = excel_buf.getvalue()

    csv_df = ratios_df if not ratios_df.empty else val_df
    csv_bytes = csv_df.to_csv(index=False).encode('utf-8') if not csv_df.empty else b''

    pdf_path = Path(f'reports/tearsheets/{ticker}_tearsheet.pdf')
    if not pdf_path.exists():
        with sqlite3.connect(DB_PATH) as conn:
            c_data = get_company_data(conn, ticker)
            if c_data:
                pdf_path.parent.mkdir(parents=True, exist_ok=True)
                generate_tearsheet_reportlab(ticker, c_data, pdf_path)
    pdf_bytes = pdf_path.read_bytes() if pdf_path.exists() else b''

    b1, b2, b3 = st.columns(3)
    with b1:
        st.download_button(
            '📗 Excel',
            data=excel_bytes,
            file_name=f'{ticker}_Financial_Pack.xlsx',
            mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            use_container_width=True,
        )
    with b2:
        st.download_button(
            '📘 CSV',
            data=csv_bytes,
            file_name=f'{ticker}_Historical_Data.csv',
            mime='text/csv',
            use_container_width=True,
        )
    with b3:
        st.download_button(
            '📕 PDF',
            data=pdf_bytes,
            file_name=f'{ticker}_Executive_Tearsheet.pdf',
            mime='application/pdf',
            disabled=(len(pdf_bytes) == 0),
            use_container_width=True,
        )

# ── ROW 3: Cash-Flow Quality (Left) | Analyst Notes Pros/Cons (Right) ─────────
st.markdown('<div style="height:6px;"></div>', unsafe_allow_html=True)
col_cf, col_notes = st.columns([1.0, 1.25], gap='medium')

with col_cf:
    cfo_now = _latest(ratios_df, 'cash_from_operations_cr', 0.0)
    fcf_now = _latest(ratios_df, 'free_cash_flow_cr', 0.0)
    cfo_q = _latest(ratios_df, 'cfo_quality_score', 1.0)
    fcf_conv = _latest(ratios_df, 'fcf_conversion_pct', 35.0)
    ebit_now = _latest(ratios_df, 'ebit_cr', 1.0)

    # Convert real ratios onto intuitive 0-10 quality sub-scores
    s_cfo = min(9.8, max(2.5, 6.0 + (3.2 if cfo_now > 0 else -2.5) + min(1.0, cfo_q * 0.5)))
    s_fcf = min(9.6, max(2.0, 5.5 + (3.1 if fcf_now > 0 else -2.5)))
    s_cfo_pat = min(9.8, max(2.0, cfo_q * 5.6)) if cfo_q > 0 else 4.0
    fcf_ebit_ratio = (fcf_now / ebit_now) if ebit_now > 0 else 0.4
    s_fcf_ebit = min(9.5, max(2.0, 4.5 + fcf_ebit_ratio * 6.0))
    s_conv = min(9.8, max(2.5, 4.5 + (fcf_conv / 18.0))) if fcf_conv > 0 else 3.5

    overall_10 = round((s_cfo + s_fcf + s_cfo_pat + s_fcf_ebit + s_conv) / 5.0, 1)

    render_cashflow_quality_card(
        score_10=overall_10,
        sub_bars=[
            ('Operating Cash Flow', s_cfo),
            ('Free Cash Flow', s_fcf),
            ('CFO / Net Profit', s_cfo_pat),
            ('FCF / EBITDA', s_fcf_ebit),
            ('Cash Conversion', s_conv),
        ],
    )

with col_notes:
    pros_list, cons_list = [], []
    if not pc_df.empty:
        if 'type' in pc_df.columns:
            pros_list = pc_df[pc_df['type'].astype(str).str.upper() == 'PRO']['text'].dropna().tolist()
            cons_list = pc_df[pc_df['type'].astype(str).str.upper() == 'CON']['text'].dropna().tolist()
        else:
            if 'pros' in pc_df.columns:
                pros_list = [str(x) for x in pc_df['pros'].dropna().tolist() if str(x) != 'nan']
            if 'cons' in pc_df.columns:
                cons_list = [str(x) for x in pc_df['cons'].dropna().tolist() if str(x) != 'nan']

    render_pros_cons_panel(pros_list, cons_list)

# ── Historical BSE Regulatory Filings Drawer ──────────────────────────────────
with st.expander(f'📚 Regulatory Filings & BSE Annual Reports — {company_name}', expanded=False):
    docs = get_documents(ticker)
    if docs.empty:
        st.info(f'No BSE annual reports cataloged for {ticker}.')
    else:
        for _, row in docs.iterrows():
            c_yr, c_link, c_st = st.columns([1, 2.5, 1])
            url = row.get('Annual_Report', '')
            has_url = pd.notna(url) and str(url).strip() and str(url) != 'nan'
            c_yr.write(f"**Fiscal Year {row.get('Year', 'N/A')}**")
            if has_url:
                c_link.markdown(f"[📥 Open Verified BSE Filing]({url})")
                c_st.success('Available')
            else:
                c_link.write('—')
                c_st.caption('Unavailable')
