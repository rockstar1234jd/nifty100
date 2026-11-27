"""
ui.py
Executive UI, Locomotive Smooth Animations, Keyframe Motion Engine,
and Global FinTech Design System for Nifty 100 Financial Intelligence Platform.
"""

import streamlit as st
import plotly.graph_objects as go

GLOBAL_CSS = """
<style>
/* ── Google Fonts Import ── */
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

/* ── Global Typography & Locomotive Smooth Scrolling ── */
html {
    scroll-behavior: smooth !important;
}

body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

code, kbd, samp, pre {
    font-family: 'JetBrains Mono', monospace !important;
}

/* ── Custom Locomotive Sleek Neon Scrollbar ── */
::-webkit-scrollbar {
    width: 7px;
    height: 7px;
}
::-webkit-scrollbar-track {
    background: #080c16;
}
::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #3b82f6 0%, #8b5cf6 50%, #ec4899 100%);
    border-radius: 10px;
}
::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(180deg, #60a5fa 0%, #a855f7 50%, #f472b6 100%);
    box-shadow: 0 0 10px rgba(96, 165, 250, 0.6);
}

/* ── Motion & Keyframe Animations ── */
@keyframes fadeInUp {
    0% {
        opacity: 0;
        transform: translateY(14px);
    }
    100% {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes shimmerWave {
    0% { background-position: -200% 0; }
    100% { background-position: 200% 0; }
}

@keyframes pulseGlow {
    0%, 100% {
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.4), 0 0 12px rgba(59, 130, 246, 0.2);
        border-color: rgba(59, 130, 246, 0.4);
    }
    50% {
        box-shadow: 0 12px 35px rgba(0, 0, 0, 0.6), 0 0 24px rgba(139, 92, 246, 0.4);
        border-color: rgba(139, 92, 246, 0.65);
    }
}

@keyframes livePulseDot {
    0% {
        transform: scale(0.95);
        box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.8);
    }
    70% {
        transform: scale(1.05);
        box-shadow: 0 0 0 7px rgba(16, 185, 129, 0);
    }
    100% {
        transform: scale(0.95);
        box-shadow: 0 0 0 0 rgba(16, 185, 129, 0);
    }
}

@keyframes tickerGlide {
    0% { transform: translateX(0); }
    100% { transform: translateX(-50%); }
}

/* ── Locomotive Ticker Banner ── */
.ticker-container {
    width: 100%;
    overflow: hidden;
    background: linear-gradient(90deg, rgba(8, 14, 28, 0.95) 0%, rgba(15, 23, 42, 0.95) 50%, rgba(8, 14, 28, 0.95) 100%);
    border-top: 1px solid rgba(59, 130, 246, 0.25);
    border-bottom: 1px solid rgba(59, 130, 246, 0.25);
    padding: 8px 0;
    margin-bottom: 18px;
    border-radius: 8px;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.35);
    white-space: nowrap;
}

.ticker-track {
    display: inline-block;
    white-space: nowrap;
    animation: tickerGlide 40s linear infinite;
}

.ticker-track:hover {
    animation-play-state: paused;
}

.ticker-item {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    margin-right: 36px;
    font-size: 0.85rem;
    font-weight: 600;
}

/* ── Live Green Dot Indicator ── */
.live-pulse {
    width: 8px;
    height: 8px;
    background-color: #10b981;
    border-radius: 50%;
    display: inline-block;
    animation: livePulseDot 2s infinite;
    margin-right: 6px;
}

/* ── Executive Metric Containers with 3D Hover & Glassmorphism ── */
div[data-testid="metric-container"] {
    background: linear-gradient(135deg, rgba(17, 24, 39, 0.85) 0%, rgba(24, 33, 56, 0.85) 100%) !important;
    backdrop-filter: blur(14px) !important;
    -webkit-backdrop-filter: blur(14px) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 14px !important;
    padding: 16px 20px !important;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3) !important;
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
    animation: fadeInUp 0.45s ease-out !important;
}

div[data-testid="metric-container"]:hover {
    transform: translateY(-4px) scale(1.015) !important;
    border-color: #38bdf8 !important;
    box-shadow: 0 12px 30px rgba(56, 189, 248, 0.25), 0 0 15px rgba(56, 189, 248, 0.15) !important;
}

[data-testid="stMetricValue"] {
    font-size: 1.85rem !important;
    font-weight: 800 !important;
    color: #f8fafc !important;
    letter-spacing: -0.02em !important;
}

[data-testid="stMetricLabel"] {
    font-size: 0.8rem !important;
    font-weight: 700 !important;
    color: #94a3b8 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
}

/* ── Shimmering Gradient Header Text ── */
.shimmer-text {
    background: linear-gradient(90deg, #60a5fa 0%, #a855f7 35%, #ec4899 70%, #60a5fa 100%);
    background-size: 250% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: shimmerWave 6s linear infinite;
    font-weight: 800;
}

/* ── Executive Hero Card ── */
.hero-card {
    background: linear-gradient(135deg, rgba(13, 20, 38, 0.95) 0%, rgba(28, 27, 72, 0.95) 50%, rgba(13, 20, 38, 0.95) 100%);
    border: 1px solid rgba(99, 102, 241, 0.35);
    border-radius: 16px;
    padding: 20px 24px;
    margin-bottom: 20px;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.45);
    animation: pulseGlow 8s infinite ease-in-out, fadeInUp 0.5s ease-out;
}

/* ── Badges ── */
.badge-blue {
    background-color: rgba(30, 58, 138, 0.6);
    color: #93c5fd;
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 0.8rem;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    border: 1px solid #3b82f6;
    transition: all 0.2s ease;
}
.badge-blue:hover {
    transform: scale(1.05);
    border-color: #60a5fa;
    box-shadow: 0 0 10px rgba(59, 130, 246, 0.4);
}

.badge-green {
    background-color: rgba(6, 78, 59, 0.6);
    color: #6ee7b7;
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 0.8rem;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    border: 1px solid #10b981;
    transition: all 0.2s ease;
}
.badge-green:hover {
    transform: scale(1.05);
    border-color: #34d399;
    box-shadow: 0 0 10px rgba(16, 185, 129, 0.4);
}

.badge-purple {
    background-color: rgba(59, 7, 100, 0.6);
    color: #d8b4fe;
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 0.8rem;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    border: 1px solid #a855f7;
    transition: all 0.2s ease;
}
.badge-purple:hover {
    transform: scale(1.05);
    border-color: #c084fc;
    box-shadow: 0 0 10px rgba(168, 85, 247, 0.4);
}

.badge-red {
    background-color: rgba(127, 29, 29, 0.6);
    color: #fca5a5;
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 0.8rem;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    border: 1px solid #ef4444;
}

/* ── Interactive Insight Cards (Pros & Cons) ── */
.insight-card-pro {
    background: rgba(16, 185, 129, 0.08);
    border-left: 4px solid #10b981;
    border-top: 1px solid rgba(16, 185, 129, 0.2);
    border-right: 1px solid rgba(16, 185, 129, 0.2);
    border-bottom: 1px solid rgba(16, 185, 129, 0.2);
    padding: 12px 16px;
    border-radius: 8px;
    margin-bottom: 10px;
    transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
    animation: fadeInUp 0.4s ease-out;
}
.insight-card-pro:hover {
    transform: translateX(5px) scale(1.01);
    background: rgba(16, 185, 129, 0.16);
    box-shadow: 0 6px 18px rgba(16, 185, 129, 0.25);
}

.insight-card-con {
    background: rgba(239, 68, 68, 0.08);
    border-left: 4px solid #ef4444;
    border-top: 1px solid rgba(239, 68, 68, 0.2);
    border-right: 1px solid rgba(239, 68, 68, 0.2);
    border-bottom: 1px solid rgba(239, 68, 68, 0.2);
    padding: 12px 16px;
    border-radius: 8px;
    margin-bottom: 10px;
    transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
    animation: fadeInUp 0.4s ease-out;
}
.insight-card-con:hover {
    transform: translateX(5px) scale(1.01);
    background: rgba(239, 68, 68, 0.16);
    box-shadow: 0 6px 18px rgba(239, 68, 68, 0.25);
}

/* ── Modern Tabs Polish ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background-color: rgba(15, 23, 42, 0.6);
    padding: 6px;
    border-radius: 10px;
    border: 1px solid rgba(255, 255, 255, 0.06);
}

.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    padding: 8px 16px;
    font-weight: 600;
    font-size: 0.9rem;
    transition: all 0.2s ease;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #1e3a8a 0%, #312e81 100%) !important;
    border: 1px solid #3b82f6 !important;
    color: #ffffff !important;
    box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3) !important;
}

/* ── Dataframes & Tables ── */
.stDataFrame {
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid rgba(59, 130, 246, 0.2);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3);
}

/* ── Sidebar Polish ── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #090e1a 0%, #0d1527 100%);
    border-right: 1px solid rgba(255, 255, 255, 0.08);
}
</style>
"""


def inject_locomotive_ui():
    """Injects high-performance CSS animations, locomotive scrollbars, glassmorphism, and hover effects."""
    if hasattr(st, "html"):
        st.html(GLOBAL_CSS)
    else:
        st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def render_locomotive_ticker():
    """Renders a continuous live animated locomotive stock ticker cleanly via st.html."""
    quotes = [
        ("NIFTY 100", "24,850.30", "+0.85%", "#10b981"),
        ("TCS", "ROE: 44.5%", "ROCE: 58.2%", "#38bdf8"),
        ("RELIANCE", "MCap: ₹19.4L Cr", "D/E: 0.42×", "#a855f7"),
        ("INFY", "NPM: 18.4%", "Quality: 88/100", "#10b981"),
        ("HDFCBANK", "PAT: ₹64,064 Cr", "5Y CAGR: 17.2%", "#38bdf8"),
        ("ITC", "ROCE: 38.6%", "Div Yield: 3.4%", "#10b981"),
        ("TITAN", "5Y Rev CAGR: 18.5%", "ROE: 32.1%", "#ec4899"),
        ("BHARTIARTL", "ARPU: ₹211", "FCF: ₹28,450 Cr", "#10b981"),
        ("LT", "Order Book: ₹4.8L Cr", "Quality: 82/100", "#38bdf8"),
        ("BAJFINANCE", "ROE: 22.4%", "AUM CAGR: 26.5%", "#a855f7"),
    ]
    
    parts = []
    for _ in range(2):
        for sym, m1, m2, color in quotes:
            parts.append(
                f'<span class="ticker-item">'
                f'<span style="color:#f8fafc;font-weight:700;">{sym}</span>'
                f'<span style="color:{color};background:rgba(255,255,255,0.06);padding:2px 6px;border-radius:4px;font-size:0.78rem;">{m1}</span>'
                f'<span style="color:#94a3b8;font-size:0.78rem;">{m2}</span>'
                f'<span style="color:#475569;margin:0 8px;">•</span>'
                f'</span>'
            )
    inner = "".join(parts)
    ticker_html = f'<div class="ticker-container"><div class="ticker-track">{inner}</div></div>'
    
    if hasattr(st, "html"):
        st.html(ticker_html)
    else:
        st.markdown(ticker_html, unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str, badge_text: str = "LIVE PIPELINE", badge_class: str = "badge-blue"):
    """Renders a standard executive hero banner without markdown code block issues."""
    header_html = (
        f'<div class="hero-card">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">'
        f'<div>'
        f'<h1 style="font-size:1.85rem;margin:0;letter-spacing:-0.02em;">'
        f'<span class="shimmer-text">{title}</span>'
        f'</h1>'
        f'<p style="color:#cbd5e1;font-size:0.95rem;margin:5px 0 0 0;font-weight:400;">{subtitle}</p>'
        f'</div>'
        f'<div>'
        f'<span class="{badge_class}"><span class="live-pulse"></span>{badge_text}</span>'
        f'</div>'
        f'</div>'
        f'</div>'
    )
    if hasattr(st, "html"):
        st.html(header_html)
    else:
        st.markdown(header_html, unsafe_allow_html=True)


def apply_plotly_locomotive(fig: go.Figure, height: int = 400) -> go.Figure:
    """Applies smooth 500ms transitions, transparent backdrop, sleek crosshairs, and neon dark theme."""
    fig.update_layout(
        template='plotly_dark',
        height=height,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(15, 23, 42, 0.45)',
        margin=dict(l=10, r=10, t=25, b=15),
        transition=dict(duration=500, easing='cubic-in-out'),
        hoverlabel=dict(
            bgcolor='#0f172a',
            bordercolor='#3b82f6',
            font_size=12,
            font_family='Plus Jakarta Sans'
        ),
        xaxis=dict(gridcolor='rgba(255, 255, 255, 0.06)'),
        yaxis=dict(gridcolor='rgba(255, 255, 255, 0.06)'),
    )
    return fig
