"""
ui.py
Aurora Glass FinTech Design System, Locomotive Smooth Motion Engine,
and Custom HTML/SVG Institutional Components for Nifty 100 Platform.
"""

import html
import streamlit as st
import plotly.graph_objects as go

AURORA_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

/* ── Global Canvas, Aurora Waves & Smooth Scroll ── */
html {
    scroll-behavior: smooth !important;
}

.stApp {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    background-color: #040d17 !important;
    background-image:
        radial-gradient(ellipse 55% 45% at 6% 94%, rgba(16, 185, 129, 0.16) 0%, transparent 65%),
        radial-gradient(ellipse 45% 40% at 94% 6%, rgba(34, 211, 238, 0.14) 0%, transparent 60%),
        radial-gradient(ellipse 50% 35% at 50% 100%, rgba(14, 165, 233, 0.08) 0%, transparent 70%) !important;
    background-attachment: fixed !important;
    color: #f1f5f9 !important;
}

body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

code, kbd, samp, pre {
    font-family: 'JetBrains Mono', monospace !important;
}

/* ── Reduce excessive top whitespace in Streamlit main container ── */
.block-container {
    padding-top: 1.2rem !important;
    padding-bottom: 2rem !important;
    max-width: 1520px !important;
}

/* ── Sleek Neon Scrollbar ── */
::-webkit-scrollbar { width: 7px; height: 7px; }
::-webkit-scrollbar-track { background: #040b14; }
::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #14b8a6 0%, #06b6d4 50%, #3b82f6 100%);
    border-radius: 10px;
}
::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(180deg, #2dd4bf 0%, #22d3ee 100%);
    box-shadow: 0 0 10px rgba(34, 211, 238, 0.55);
}

/* ── Keyframe Motion Library ── */
@keyframes fadeInUp {
    0% { opacity: 0; transform: translateY(12px); }
    100% { opacity: 1; transform: translateY(0); }
}

@keyframes tickerGlide {
    0% { transform: translateX(0); }
    100% { transform: translateX(-50%); }
}

@keyframes pulseLive {
    0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(45, 212, 191, 0.75); }
    70% { transform: scale(1.08); box-shadow: 0 0 0 7px rgba(45, 212, 191, 0); }
    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(45, 212, 191, 0); }
}

/* ── Sidebar Styling matching Aurora FinTech Mockup ── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #061321 0%, #040c16 100%) !important;
    border-right: 1px solid rgba(45, 212, 191, 0.14) !important;
}

section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {
    border-radius: 10px !important;
    margin: 2px 8px !important;
    padding: 8px 12px !important;
    transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1) !important;
    color: #94a3b8 !important;
    font-weight: 500 !important;
}

section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover {
    background: rgba(34, 211, 238, 0.08) !important;
    color: #e2e8f0 !important;
    transform: translateX(3px);
}

section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {
    background: linear-gradient(90deg, rgba(20, 184, 166, 0.25) 0%, rgba(6, 182, 212, 0.05) 100%) !important;
    border-left: 3px solid #2dd4bf !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    box-shadow: 0 4px 16px rgba(20, 184, 166, 0.14) !important;
}

/* ── Native Streamlit Metric Fallback Polish ── */
div[data-testid="metric-container"] {
    background: linear-gradient(155deg, rgba(10, 25, 44, 0.88) 0%, rgba(7, 19, 34, 0.92) 100%) !important;
    backdrop-filter: blur(14px) !important;
    border: 1px solid rgba(45, 212, 191, 0.22) !important;
    border-radius: 14px !important;
    padding: 15px 18px !important;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35) !important;
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
    animation: fadeInUp 0.45s ease-out !important;
}
div[data-testid="metric-container"]:hover {
    transform: translateY(-4px) scale(1.012) !important;
    border-color: #22d3ee !important;
    box-shadow: 0 12px 28px rgba(34, 211, 238, 0.22) !important;
}
[data-testid="stMetricValue"] {
    font-size: 1.75rem !important;
    font-weight: 800 !important;
    color: #f8fafc !important;
}
[data-testid="stMetricLabel"] {
    font-size: 0.78rem !important;
    font-weight: 700 !important;
    color: #94a3b8 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
}

/* ── Top Ticker Marquee ── */
.ticker-container {
    width: 100%;
    overflow: hidden;
    background: rgba(6, 18, 32, 0.88);
    border: 1px solid rgba(45, 212, 191, 0.18);
    padding: 6px 0;
    margin-bottom: 14px;
    border-radius: 10px;
    white-space: nowrap;
}
.ticker-track {
    display: inline-block;
    white-space: nowrap;
    animation: tickerGlide 42s linear infinite;
}
.ticker-track:hover { animation-play-state: paused; }
.ticker-item {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    margin-right: 30px;
    font-size: 0.8rem;
    font-weight: 600;
}

/* ── Section Page Title with Cyan Left Accent Bar ── */
.aurora-page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    padding: 4px 0 14px 16px;
    border-left: 4px solid #22d3ee;
    margin-bottom: 16px;
    animation: fadeInUp 0.4s ease-out;
}
.aurora-page-title {
    font-size: 1.9rem;
    font-weight: 800;
    color: #f8fafc;
    margin: 0;
    letter-spacing: -0.02em;
    line-height: 1.15;
}
.aurora-breadcrumb {
    font-size: 0.88rem;
    color: #94a3b8;
    margin: 4px 0 0 0;
}

/* ── Aurora Colored KPI Cards Grid ── */
.kpi-grid-5 {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 18px;
}
.kpi-grid-4 {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 18px;
}
@media (max-width: 1100px) {
    .kpi-grid-5, .kpi-grid-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
.kpi-glass {
    border-radius: 14px;
    padding: 15px 16px;
    backdrop-filter: blur(14px);
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    animation: fadeInUp 0.45s ease-out;
    position: relative;
    overflow: hidden;
}
.kpi-glass:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.45);
}
.kpi-cyan {
    background: linear-gradient(160deg, rgba(10, 28, 46, 0.92) 0%, rgba(8, 51, 68, 0.55) 100%);
    border: 1px solid rgba(34, 211, 238, 0.35);
}
.kpi-cyan:hover { border-color: #22d3ee; box-shadow: 0 10px 26px rgba(34, 211, 238, 0.22); }
.kpi-violet {
    background: linear-gradient(160deg, rgba(15, 23, 46, 0.92) 0%, rgba(49, 46, 129, 0.45) 100%);
    border: 1px solid rgba(139, 92, 246, 0.35);
}
.kpi-violet:hover { border-color: #a78bfa; box-shadow: 0 10px 26px rgba(139, 92, 246, 0.22); }
.kpi-emerald {
    background: linear-gradient(160deg, rgba(8, 28, 36, 0.92) 0%, rgba(6, 78, 59, 0.50) 100%);
    border: 1px solid rgba(16, 185, 129, 0.35);
}
.kpi-emerald:hover { border-color: #34d399; box-shadow: 0 10px 26px rgba(16, 185, 129, 0.22); }
.kpi-sky {
    background: linear-gradient(160deg, rgba(10, 25, 44, 0.92) 0%, rgba(12, 74, 110, 0.45) 100%);
    border: 1px solid rgba(56, 189, 248, 0.32);
}
.kpi-sky:hover { border-color: #38bdf8; box-shadow: 0 10px 26px rgba(56, 189, 248, 0.22); }
.kpi-slate {
    background: linear-gradient(160deg, rgba(12, 26, 42, 0.92) 0%, rgba(19, 46, 66, 0.65) 100%);
    border: 1px solid rgba(100, 116, 139, 0.38);
}
.kpi-slate:hover { border-color: #94a3b8; }

.kpi-top-lbl {
    font-size: 0.82rem;
    font-weight: 600;
    color: #cbd5e1;
    display: flex;
    align-items: center;
    gap: 6px;
    margin-bottom: 8px;
}
.kpi-main-row {
    display: flex;
    align-items: baseline;
    gap: 8px;
    flex-wrap: wrap;
}
.kpi-val {
    font-size: 1.75rem;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.02em;
    line-height: 1.1;
}
.kpi-pill-pos {
    background: rgba(16, 185, 129, 0.2);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.45);
    padding: 2px 7px;
    border-radius: 6px;
    font-size: 0.74rem;
    font-weight: 700;
}
.kpi-pill-neg {
    background: rgba(239, 68, 68, 0.18);
    color: #f87171;
    border: 1px solid rgba(239, 68, 68, 0.4);
    padding: 2px 7px;
    border-radius: 6px;
    font-size: 0.74rem;
    font-weight: 700;
}
.kpi-sub {
    font-size: 0.76rem;
    color: #94a3b8;
    margin-top: 5px;
}

/* ── Glass Panel Cards ── */
.glass-panel {
    background: linear-gradient(165deg, rgba(10, 24, 42, 0.88) 0%, rgba(6, 17, 30, 0.94) 100%);
    border: 1px solid rgba(56, 189, 248, 0.22);
    border-radius: 16px;
    padding: 18px 20px;
    margin-bottom: 14px;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.38);
    animation: fadeInUp 0.5s ease-out;
}
.glass-panel-title {
    font-size: 1.05rem;
    font-weight: 700;
    color: #f8fafc;
    margin: 0 0 12px 0;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

/* ── Live Dot & Badges ── */
.live-pulse {
    width: 8px;
    height: 8px;
    background-color: #2dd4bf;
    border-radius: 50%;
    display: inline-block;
    animation: pulseLive 2s infinite;
    margin-right: 6px;
}
.status-pill-green {
    background: rgba(16, 185, 129, 0.18);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.45);
    padding: 3px 12px;
    border-radius: 9999px;
    font-size: 0.78rem;
    font-weight: 700;
}
.status-pill-amber {
    background: rgba(245, 158, 11, 0.18);
    color: #fbbf24;
    border: 1px solid rgba(245, 158, 11, 0.45);
    padding: 3px 12px;
    border-radius: 9999px;
    font-size: 0.78rem;
    font-weight: 700;
}
.status-pill-red {
    background: rgba(239, 68, 68, 0.18);
    color: #f87171;
    border: 1px solid rgba(239, 68, 68, 0.45);
    padding: 3px 12px;
    border-radius: 9999px;
    font-size: 0.78rem;
    font-weight: 700;
}
.badge-blue {
    background: rgba(14, 116, 144, 0.35);
    color: #67e8f9;
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 0.78rem;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    border: 1px solid rgba(34, 211, 238, 0.4);
}
.badge-green {
    background: rgba(6, 78, 59, 0.5);
    color: #6ee7b7;
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 0.78rem;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    border: 1px solid rgba(16, 185, 129, 0.45);
}
.badge-purple {
    background: rgba(76, 29, 149, 0.45);
    color: #ddd6fe;
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 0.78rem;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    border: 1px solid rgba(167, 139, 250, 0.45);
}
.badge-red {
    background: rgba(127, 29, 29, 0.5);
    color: #fca5a5;
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 0.78rem;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    border: 1px solid rgba(239, 68, 68, 0.45);
}

/* ── Pros & Cons Glass Cards ── */
.insight-card-pro {
    background: rgba(16, 185, 129, 0.08);
    border: 1px solid rgba(16, 185, 129, 0.28);
    border-left: 4px solid #10b981;
    padding: 11px 14px;
    border-radius: 10px;
    margin-bottom: 9px;
    transition: all 0.25s ease;
}
.insight-card-pro:hover {
    transform: translateX(4px);
    background: rgba(16, 185, 129, 0.14);
}
.insight-card-con {
    background: rgba(239, 68, 68, 0.08);
    border: 1px solid rgba(239, 68, 68, 0.28);
    border-left: 4px solid #ef4444;
    padding: 11px 14px;
    border-radius: 10px;
    margin-bottom: 9px;
    transition: all 0.25s ease;
}
.insight-card-con:hover {
    transform: translateX(4px);
    background: rgba(239, 68, 68, 0.14);
}

/* ── Modern Tabs & Tables ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background-color: rgba(8, 22, 38, 0.72);
    padding: 6px;
    border-radius: 12px;
    border: 1px solid rgba(45, 212, 191, 0.18);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    padding: 8px 16px;
    font-weight: 600;
    font-size: 0.88rem;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(90deg, rgba(20, 184, 166, 0.35) 0%, rgba(14, 165, 233, 0.28) 100%) !important;
    border: 1px solid #2dd4bf !important;
    color: #ffffff !important;
}
.stDataFrame {
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(45, 212, 191, 0.2);
}

/* ── Download Buttons Polish (matching Excel / CSV / PDF look) ── */
div[data-testid="stDownloadButton"] > button {
    border-radius: 10px !important;
    border: 1px solid rgba(45, 212, 191, 0.35) !important;
    background: linear-gradient(145deg, rgba(12, 34, 54, 0.9) 0%, rgba(8, 22, 38, 0.95) 100%) !important;
    color: #f8fafc !important;
    font-weight: 600 !important;
    transition: all 0.25s ease !important;
}
div[data-testid="stDownloadButton"] > button:hover {
    border-color: #22d3ee !important;
    transform: translateY(-2px);
    box-shadow: 0 6px 18px rgba(34, 211, 238, 0.25) !important;
}
</style>
"""


def inject_locomotive_ui():
    """Injects the Aurora Glass FinTech CSS design system."""
    if hasattr(st, "html"):
        st.html(AURORA_CSS)
    else:
        st.markdown(AURORA_CSS, unsafe_allow_html=True)


def render_sidebar_brand():
    """Renders the N100 FinTech brand lockup at the top of the sidebar."""
    brand_html = (
        '<div style="padding:10px 8px 14px 8px;border-bottom:1px solid rgba(45,212,191,0.16);margin-bottom:8px;">'
        '<div style="display:flex;align-items:center;gap:10px;">'
        '<span style="font-size:1.45rem;font-weight:900;background:linear-gradient(90deg,#2dd4bf,#22d3ee);'
        '-webkit-background-clip:text;-webkit-text-fill-color:transparent;letter-spacing:-0.03em;">N100</span>'
        '<div style="border-left:1px solid rgba(148,163,184,0.3);padding-left:10px;">'
        '<div style="font-size:0.86rem;font-weight:700;color:#f8fafc;line-height:1.15;">Financial Intelligence</div>'
        '<div style="font-size:0.70rem;color:#94a3b8;">Nifty 100 Analytics Suite</div>'
        '</div>'
        '</div>'
        '</div>'
    )
    with st.sidebar:
        st.html(brand_html)


def render_locomotive_ticker():
    """Renders the sleek horizontal live-gliding Nifty 100 marquee ticker."""
    quotes = [
        ("NIFTY 100", "24,850.30", "+0.85%", "#34d399"),
        ("RELIANCE", "P/E: 24.9×", "MCap: ₹19.4L Cr", "#22d3ee"),
        ("TCS", "ROE: 50.9%", "ROCE: 60.2%", "#34d399"),
        ("HDFCBANK", "PAT: ₹64,064 Cr", "Quality: 78/100", "#38bdf8"),
        ("INFY", "NPM: 18.4%", "Quality: 88/100", "#34d399"),
        ("ITC", "ROCE: 38.6%", "Div Yield: 3.4%", "#2dd4bf"),
        ("LT", "Quality: 95/100", "ROCE: 118.5%", "#34d399"),
        ("BEL", "ROCE: 36.2%", "Debt-Free", "#a78bfa"),
        ("COALINDIA", "Quality: 91/100", "ROE: 45.2%", "#34d399"),
    ]
    parts = []
    for _ in range(2):
        for sym, m1, m2, color in quotes:
            parts.append(
                f'<span class="ticker-item">'
                f'<span style="color:#f8fafc;font-weight:700;">{sym}</span>'
                f'<span style="color:{color};background:rgba(255,255,255,0.06);padding:2px 7px;border-radius:5px;font-size:0.74rem;">{m1}</span>'
                f'<span style="color:#94a3b8;font-size:0.74rem;">{m2}</span>'
                f'<span style="color:#334155;margin:0 6px;">•</span>'
                f'</span>'
            )
    inner = "".join(parts)
    st.html(f'<div class="ticker-container"><div class="ticker-track">{inner}</div></div>')


def render_page_header(title: str, subtitle: str, badge_text: str = "LIVE DATA", badge_class: str = "badge-blue"):
    """Renders the crisp Aurora breadcrumb page header with left cyan accent bar."""
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle)
    safe_badge = html.escape(badge_text)
    header_html = (
        f'<div class="aurora-page-header">'
        f'<div>'
        f'<h1 class="aurora-page-title">{safe_title}</h1>'
        f'<p class="aurora-breadcrumb">{safe_sub}</p>'
        f'</div>'
        f'<div><span class="{badge_class}"><span class="live-pulse"></span>{safe_badge}</span></div>'
        f'</div>'
    )
    st.html(header_html)


def render_kpi_cards(cards: list[dict]):
    """
    Renders a responsive 4- or 5-column row of glowing colored FinTech KPI cards.
    Each card dict supports:
      label, value, sub, tone ('cyan'|'violet'|'emerald'|'sky'|'slate'),
      delta (optional str), delta_pos (bool, optional), icon (optional str)
    """
    grid_cls = "kpi-grid-5" if len(cards) >= 5 else "kpi-grid-4"
    tiles = []
    for c in cards:
        tone = c.get("tone", "cyan")
        icon = html.escape(str(c.get("icon", "")))
        lbl = html.escape(str(c.get("label", "")))
        val = html.escape(str(c.get("value", "N/A")))
        sub = html.escape(str(c.get("sub", "")))
        delta = c.get("delta")
        delta_html = ""
        if delta:
            d_cls = "kpi-pill-pos" if c.get("delta_pos", True) else "kpi-pill-neg"
            delta_html = f'<span class="{d_cls}">{html.escape(str(delta))}</span>'
        sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
        tiles.append(
            f'<div class="kpi-glass kpi-{tone}">'
            f'<div class="kpi-top-lbl"><span>{icon}</span><span>{lbl}</span></div>'
            f'<div class="kpi-main-row"><span class="kpi-val">{val}</span>{delta_html}</div>'
            f'{sub_html}'
            f'</div>'
        )
    st.html(f'<div class="{grid_cls}">{"".join(tiles)}</div>')


def render_cashflow_quality_card(score_10: float, sub_bars: list[tuple[str, float]]):
    """
    Renders the radial Cash-Flow Quality gauge ring (0-10) + 5 neon gradient progress bars,
    matching the lower-left card in the reference design.
    """
    pct = max(0.0, min(100.0, (score_10 / 10.0) * 100.0))
    radius = 48
    circ = 2 * 3.14159 * radius
    dash_offset = circ * (1.0 - pct / 100.0)

    bars_html = []
    for lbl, val in sub_bars:
        v_clamped = max(0.0, min(10.0, float(val)))
        w_pct = v_clamped * 10.0
        bars_html.append(
            f'<div style="display:flex;align-items:center;gap:10px;margin-bottom:9px;">'
            f'<div style="width:128px;font-size:0.80rem;color:#cbd5e1;white-space:nowrap;">{html.escape(lbl)}</div>'
            f'<div style="flex:1;height:9px;background:rgba(15,23,42,0.9);border-radius:999px;overflow:hidden;border:1px solid rgba(56,189,248,0.18);">'
            f'<div style="width:{w_pct:.1f}%;height:100%;background:linear-gradient(90deg,#10b981 0%,#22d3ee 100%);border-radius:999px;"></div>'
            f'</div>'
            f'<div style="width:42px;text-align:right;font-size:0.80rem;font-weight:700;color:#f8fafc;">{v_clamped:.1f}/10</div>'
            f'</div>'
        )

    card_html = (
        '<div class="glass-panel" style="height:100%;">'
        '<div class="glass-panel-title"><span>🪙 Cash-Flow Quality</span>'
        '<span style="font-size:0.75rem;color:#94a3b8;">Forensic Conversion</span></div>'
        '<div style="display:flex;align-items:center;gap:22px;flex-wrap:wrap;">'
        '<div style="position:relative;width:126px;height:126px;flex-shrink:0;">'
        '<svg width="126" height="126" viewBox="0 0 126 126">'
        '<defs><linearGradient id="cfRingGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
        '<stop offset="0%" stop-color="#22d3ee"/><stop offset="100%" stop-color="#10b981"/>'
        '</linearGradient></defs>'
        '<circle cx="63" cy="63" r="48" fill="none" stroke="rgba(148,163,184,0.16)" stroke-width="11"/>'
        f'<circle cx="63" cy="63" r="48" fill="none" stroke="url(#cfRingGrad)" stroke-width="11" '
        f'stroke-linecap="round" stroke-dasharray="{circ:.2f}" stroke-dashoffset="{dash_offset:.2f}" '
        f'transform="rotate(-90 63 63)"/>'
        '</svg>'
        f'<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;">'
        f'<div style="font-size:1.35rem;font-weight:800;color:#ffffff;line-height:1.1;">{score_10:.1f}/10</div>'
        f'<div style="font-size:0.68rem;color:#94a3b8;text-align:center;line-height:1.1;margin-top:2px;">Cash-Flow<br/>Quality</div>'
        '</div>'
        '</div>'
        f'<div style="flex:1;min-width:210px;">{"".join(bars_html)}</div>'
        '</div>'
        '</div>'
    )
    st.html(card_html)


def render_pros_cons_panel(pros: list[str], cons: list[str]):
    """
    Renders the side-by-side Analyst Notes (Pros / Cons) glass panel
    matching the lower-right card in the reference design.
    """
    pro_items = "".join(
        f'<div style="display:flex;gap:8px;align-items:flex-start;margin-bottom:7px;font-size:0.82rem;color:#d1fae5;line-height:1.35;">'
        f'<span style="color:#34d399;font-weight:800;">✔</span><span>{html.escape(p)}</span></div>'
        for p in pros[:4]
    ) or '<div style="font-size:0.82rem;color:#94a3b8;">Consistent baseline financial metrics observed.</div>'

    con_items = "".join(
        f'<div style="display:flex;gap:8px;align-items:flex-start;margin-bottom:7px;font-size:0.82rem;color:#fee2e2;line-height:1.35;">'
        f'<span style="color:#f87171;font-weight:800;">✖</span><span>{html.escape(c)}</span></div>'
        for c in cons[:4]
    ) or '<div style="font-size:0.82rem;color:#94a3b8;">No acute balance sheet deterioration flags triggered.</div>'

    panel_html = (
        '<div class="glass-panel" style="height:100%;">'
        '<div class="glass-panel-title"><span>📋 Analyst Notes (Pros / Cons)</span>'
        '<span style="font-size:0.75rem;color:#94a3b8;">Algorithmic Audit</span></div>'
        '<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">'
        '<div style="background:linear-gradient(160deg,rgba(6,78,59,0.38),rgba(4,47,46,0.22));'
        'border:1px solid rgba(16,185,129,0.35);border-radius:12px;padding:12px;">'
        '<div style="font-size:0.88rem;font-weight:700;color:#34d399;margin-bottom:9px;display:flex;align-items:center;gap:6px;">'
        '<span>👍</span><span>Pros</span></div>'
        f'{pro_items}'
        '</div>'
        '<div style="background:linear-gradient(160deg,rgba(127,29,29,0.34),rgba(69,10,10,0.22));'
        'border:1px solid rgba(239,68,68,0.35);border-radius:12px;padding:12px;">'
        '<div style="font-size:0.88rem;font-weight:700;color:#f87171;margin-bottom:9px;display:flex;align-items:center;gap:6px;">'
        '<span>👎</span><span>Cons</span></div>'
        f'{con_items}'
        '</div>'
        '</div>'
        '</div>'
    )
    st.html(panel_html)


def apply_plotly_locomotive(fig: go.Figure, height: int = 380) -> go.Figure:
    """Applies transparent Aurora FinTech dark theme with 500ms smooth chart transitions."""
    fig.update_layout(
        template='plotly_dark',
        height=height,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(6, 18, 32, 0.55)',
        margin=dict(l=12, r=16, t=26, b=14),
        transition=dict(duration=500, easing='cubic-in-out'),
        hoverlabel=dict(
            bgcolor='#071422',
            bordercolor='#22d3ee',
            font_size=12,
            font_family='Plus Jakarta Sans'
        ),
        xaxis=dict(gridcolor='rgba(148, 163, 184, 0.08)'),
        yaxis=dict(gridcolor='rgba(148, 163, 184, 0.08)'),
    )
    return fig
