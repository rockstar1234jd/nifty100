"""
09_machine_learning.py — Machine Learning & Forensic Intelligence Screen.

Demonstrates:
  ✅ Unsupervised K-Means Clustering (k=5) with StandardScaler
  ✅ Multi-dimensional feature space visualization (ROCE, D/E, CAGR, OPM)
  ✅ Forensic Earnings Quality (CFO vs Net Profit Accrual Analysis)
  ✅ Financial Distress Early-Warning Alert Engine
  ✅ Single-Company Archetype & Forensics Inspector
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
    title="Machine Learning & Forensic Intelligence",
    subtitle="Nifty 100 Financial Analytics  •  Unsupervised K-Means Archetypes  •  Accrual & Distress Forensics",
    badge_text="K-Means (k=5) + Forensics",
    badge_class="badge-purple"
)

# ── Data Loading Helper ───────────────────────────────────────────────────────
@st.cache_data(ttl=600)
def load_ml_data():
    with sqlite3.connect(DB_PATH) as conn:
        # Load cluster labels
        try:
            clusters_df = pd.read_sql("SELECT * FROM cluster_labels", conn)
        except Exception:
            clusters_df = pd.read_csv('output/cluster_labels.csv')
            
        # Load cashflow intelligence
        try:
            cf_df = pd.read_sql("SELECT * FROM cashflow_intelligence", conn)
        except Exception:
            cf_df = pd.read_csv('output/cashflow_intelligence.csv')
            
        # Load distress alerts
        try:
            distress_df = pd.read_sql("SELECT * FROM distress_alerts", conn)
        except Exception:
            distress_df = pd.read_csv('output/distress_alerts.csv')
            
        # Load latest financial ratios
        ratios_df = pd.read_sql("""
            SELECT fr.company_id, fr.year, fr.return_on_capital_employed_pct as roce,
                   fr.return_on_equity_pct as roe, fr.debt_to_equity as de,
                   fr.revenue_cagr_5yr, fr.operating_profit_margin_pct as opm,
                   fr.free_cash_flow_cr, fr.composite_quality_score,
                   mc.market_cap_crore, mc.pe_ratio,
                   s.broad_sector, s.sub_sector, c.company_name
            FROM financial_ratios fr
            JOIN (
                SELECT company_id, MAX(year) as max_yr FROM financial_ratios GROUP BY company_id
            ) l ON fr.company_id = l.company_id AND fr.year = l.max_yr
            LEFT JOIN market_cap mc ON fr.company_id = mc.company_id AND mc.year = CAST(SUBSTR(fr.year, 1, 4) AS INTEGER)
            LEFT JOIN sectors s ON fr.company_id = s.company_id
            LEFT JOIN companies c ON fr.company_id = c.id
        """, conn)

    # Merge clusters with ratios
    merged = ratios_df.merge(clusters_df[['company_id', 'cluster_id', 'cluster_name', 'distance_from_centroid']], on='company_id', how='left')
    merged = merged.merge(cf_df[['company_id', 'cfo_quality_label', 'capex_intensity_label', 'distress_signal', 'deleveraging', 'cfo_cr']], on='company_id', how='left')
    
    return merged, distress_df

merged_df, distress_df = load_ml_data()

# ── Summary KPI Tiles ─────────────────────────────────────────────────────────
unique_clusters = merged_df['cluster_name'].nunique()
avg_distance = merged_df['distance_from_centroid'].mean()
high_distress_count = (merged_df['distress_signal'] == 'YES').sum()
accrual_risks = (merged_df['cfo_quality_label'] == 'Accrual Risk').sum()

render_kpi_cards([
    {'icon': '🧬', 'label': 'ML Archetypes', 'value': f'{unique_clusters} Clusters', 'sub': 'K-Means Feature Cohorts', 'tone': 'cyan'},
    {'icon': '📐', 'label': 'Mean Centroid Dist.', 'value': f'{avg_distance:.2f}', 'sub': 'Euclidean Dispersion', 'tone': 'violet'},
    {'icon': '⚠️', 'label': 'Distress Alerts', 'value': f'{high_distress_count} Cos', 'sub': 'Negative CFO + Debt Inflow', 'tone': 'emerald'},
    {'icon': '🚩', 'label': 'Accrual Outliers', 'value': f'{accrual_risks} Cos', 'sub': 'Low Cash Profit Conversion', 'tone': 'sky'},
])

st.divider()

# ── Interactive Tabs ─────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    '🌐 1. KMeans Clustering Archetypes',
    '🔬 2. Forensic Earnings Quality (CFO vs PAT)',
    '🚨 3. Financial Distress Early-Warning',
    '🔍 4. Single-Company ML Inspector'
])

# ── TAB 1: KMeans Clustering ─────────────────────────────────────────────────
with tab1:
    st.subheader('Unsupervised KMeans Company Archetypes')
    st.caption('Companies clustered into 5 distinct behavioural archetypes using normalized features: ROCE, D/E, 5-yr Revenue CAGR, OPM, and FCF.')
    
    col_viz, col_desc = st.columns([2.2, 1])
    
    with col_viz:
        # Scatter plot: ROCE vs Revenue CAGR colored by cluster
        fig_cluster = px.scatter(
            merged_df,
            x='roce',
            y='revenue_cagr_5yr',
            color='cluster_name',
            size='market_cap_crore',
            hover_name='company_name',
            hover_data={
                'company_id': True,
                'roce': ':.1f',
                'revenue_cagr_5yr': ':.1f',
                'de': ':.2f',
                'distance_from_centroid': ':.2f',
                'cluster_name': True,
                'market_cap_crore': False
            },
            template='plotly_dark',
            labels={
                'roce': 'Return on Capital Employed (ROCE %)',
                'revenue_cagr_5yr': '5-Year Revenue CAGR (%)',
                'cluster_name': 'Archetype'
            },
            color_discrete_sequence=px.colors.qualitative.Bold,
            height=500
        )
        fig_cluster.update_layout(
            margin=dict(l=10, r=10, t=20, b=10),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
            xaxis=dict(gridcolor='#1e293b'),
            yaxis=dict(gridcolor='#1e293b'),
            transition=dict(duration=500, easing='cubic-in-out')
        )
        st.plotly_chart(fig_cluster, use_container_width=True)
        
    with col_desc:
        st.markdown("""
        #### **Cluster Characteristics**
        - **Quality Leaders**: Superior ROCE (>30%), sustained revenue growth, conservative leverage (D/E < 0.2×). High free cash flow conversion.
        - **Steady Performers**: Mature cash cows with steady ROE (15–25%), stable margins, and moderate reinvestment rates.
        - **Value / Turnaround**: Lower profitability, higher leverage, restructuring balance sheets, or cyclical asset bases.
        - **Capital Intensive**: High capex reinvestment, lower asset turnover, debt financing for capacity creation.
        """)
        
        # Cluster distribution breakdown
        cluster_summary = merged_df.groupby('cluster_name').agg(
            Count=('company_id', 'count'),
            Avg_ROCE=('roce', 'mean'),
            Median_DE=('de', 'median'),
            Avg_CAGR=('revenue_cagr_5yr', 'mean')
        ).reset_index()
        
        st.dataframe(
            cluster_summary.style.format({
                'Avg_ROCE': '{:.1f}%',
                'Median_DE': '{:.2f}×',
                'Avg_CAGR': '{:.1f}%'
            }),
            use_container_width=True,
            hide_index=True
        )

    # Distance from centroid distribution
    st.markdown('#### **Archetype Core vs Perimeter Distance**')
    st.caption('Companies closest to centroid distance (0.0–0.5) represent pure archetype textbook examples; higher distances represent hybrid or outlier profiles.')
    
    top_cores = merged_df.nsmallest(8, 'distance_from_centroid')[['company_name', 'cluster_name', 'distance_from_centroid', 'roce', 'de']]
    top_outliers = merged_df.nlargest(8, 'distance_from_centroid')[['company_name', 'cluster_name', 'distance_from_centroid', 'roce', 'de']]
    
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        st.write('**Textbook Archetype Representatives (Closest to Centroid)**')
        st.dataframe(top_cores.style.format({'distance_from_centroid': '{:.3f}', 'roce': '{:.1f}%', 'de': '{:.2f}×'}), hide_index=True, use_container_width=True)
    with col_c2:
        st.write('**Hybrid & Outlier Companies (Furthest from Centroid)**')
        st.dataframe(top_outliers.style.format({'distance_from_centroid': '{:.3f}', 'roce': '{:.1f}%', 'de': '{:.2f}×'}), hide_index=True, use_container_width=True)

# ── TAB 2: Forensic Earnings Quality ──────────────────────────────────────────
with tab2:
    st.subheader('Forensic Cash Flow Quality & Accrual Risk Detection')
    st.markdown("""
    **Financial Philosophy:** Operating cash flow (CFO) is harder to manipulate than accounting Net Profit (PAT). 
    When reported Net Profit consistently outpaces CFO, a company faces **Accrual Risk** (paper profits without cash backing).
    """)
    
    col_cf1, col_cf2 = st.columns([1.8, 1.2])
    with col_cf1:
        # Load CFO vs Net Profit
        with sqlite3.connect(DB_PATH) as conn:
            cf_pl = pd.read_sql("""
                SELECT c.company_name, s.broad_sector, cf.company_id, cf.cfo_cr, pl.net_profit as pat_cr
                FROM cashflow_intelligence cf
                JOIN (
                    SELECT company_id, MAX(year) as max_yr FROM cashflow_intelligence GROUP BY company_id
                ) l ON cf.company_id = l.company_id AND cf.year = l.max_yr
                LEFT JOIN profitandloss pl ON cf.company_id = pl.company_id AND pl.year = cf.year
                LEFT JOIN sectors s ON cf.company_id = s.company_id
                LEFT JOIN companies c ON cf.company_id = c.id
                WHERE cf.cfo_cr IS NOT NULL AND pl.net_profit IS NOT NULL
            """, conn)
            
        fig_cf = px.scatter(
            cf_pl,
            x='pat_cr',
            y='cfo_cr',
            color='broad_sector',
            hover_name='company_name',
            hover_data={'company_id': True, 'pat_cr': ':.0f', 'cfo_cr': ':.0f'},
            template='plotly_dark',
            labels={'pat_cr': 'Reported Net Profit (₹ Cr)', 'cfo_cr': 'Operating Cash Flow (CFO ₹ Cr)'},
            height=450
        )
        # Add 45-degree line (CFO = Net Profit)
        max_val = max(cf_pl['pat_cr'].max(), cf_pl['cfo_cr'].max())
        min_val = min(cf_pl['pat_cr'].min(), cf_pl['cfo_cr'].min())
        fig_cf.add_trace(go.Scatter(
            x=[min_val, max_val],
            y=[min_val, max_val],
            mode='lines',
            line=dict(color='#94a3b8', dash='dash'),
            name='CFO = PAT (Parity)'
        ))
        fig_cf.update_layout(
            margin=dict(l=10, r=10, t=20, b=10),
            transition=dict(duration=500, easing='cubic-in-out')
        )
        st.plotly_chart(fig_cf, use_container_width=True)
        
    with col_cf2:
        st.write('**Forensic Classification Breakdown**')
        quality_counts = merged_df['cfo_quality_label'].value_counts().reset_index()
        quality_counts.columns = ['Quality Class', 'Count']
        
        fig_qpie = px.pie(
            quality_counts,
            names='Quality Class',
            values='Count',
            hole=0.45,
            color='Quality Class',
            color_discrete_map={'Cash-Backed': '#10b981', 'Accrual Risk': '#ef4444', 'N/A': '#64748b'},
            template='plotly_dark',
            height=280
        )
        fig_qpie.update_layout(margin=dict(l=10, r=10, t=10, b=10), showlegend=True)
        st.plotly_chart(fig_qpie, use_container_width=True)
        
        st.caption('**Cash-Backed:** Companies where cash generation meets or exceeds reported earnings.')
        st.caption('**Accrual Risk:** High non-cash earnings or aggressive revenue recognition.')

# ── TAB 3: Distress Early Warning ─────────────────────────────────────────────
with tab3:
    st.subheader('Distress Early-Warning Matrix')
    st.markdown("""
    **Detection Rule:** A company is flagged with an early-warning signal when it experiences **Operating Cash Burn (CFO < 0)** 
    while simultaneously raising external debt or equity financing (**CFF > 0**).
    """)
    
    col_d1, col_d2 = st.columns([1.5, 1])
    with col_d1:
        st.write(f'**Active Alerts in Database: {len(distress_df)} Historical Instances**')
        # Display formatted alerts
        display_distress = distress_df.copy()
        display_distress = display_distress.merge(get_companies()[['id', 'company_name']], left_on='company_id', right_on='id', how='left')
        
        st.dataframe(
            display_distress[['company_name', 'year', 'cfo_cr', 'cff_cr', 'net_profit_cr', 'severity', 'note']]
            .rename(columns={
                'company_name': 'Company',
                'year': 'Fiscal Year',
                'cfo_cr': 'CFO (₹ Cr)',
                'cff_cr': 'CFF (₹ Cr)',
                'net_profit_cr': 'PAT (₹ Cr)',
                'severity': 'Severity',
                'note': 'Diagnostic Note'
            })
            .sort_values('Fiscal Year', ascending=False)
            .head(25),
            use_container_width=True,
            hide_index=True,
            height=380
        )
        
    with col_d2:
        st.write('**Severity Distribution**')
        severity_counts = distress_df['severity'].value_counts().reset_index()
        severity_counts.columns = ['Severity', 'Count']
        
        fig_sev = px.bar(
            severity_counts,
            x='Severity',
            y='Count',
            color='Severity',
            color_discrete_map={'HIGH': '#ef4444', 'MODERATE': '#f59e0b', 'LOW': '#3b82f6'},
            template='plotly_dark',
            height=300
        )
        fig_sev.update_layout(margin=dict(l=10, r=10, t=10, b=10), showlegend=False)
        st.plotly_chart(fig_sev, use_container_width=True)
        
        st.info("""
        **Analytical Note on Financial Institutions:**
        Banks & NBFCs naturally operate with negative CFO due to loan disbursements treated as operational outflows. 
        Our engine automatically bypasses standard non-banking leverage penalties for financial entities.
        """)

# ── TAB 4: Single Company Inspector ───────────────────────────────────────────
with tab4:
    st.subheader('Deep-Dive Company Archetype & Forensic Inspector')
    
    cos = get_companies()
    co_opts = [f"{row['id']} — {row['company_name']}" for _, row in cos.iterrows()]
    co_opts.sort()
    
    sel_co = st.selectbox('Select Company to Inspect', co_opts)
    if sel_co:
        t_id = sel_co.split(' — ')[0].strip()
        co_data = merged_df[merged_df['company_id'] == t_id]
        
        if not co_data.empty:
            co = co_data.iloc[0]
            
            c_m1, c_m2, c_m3, c_m4 = st.columns(4)
            c_m1.metric('Assigned Archetype', str(co['cluster_name']))
            c_m2.metric('Centroid Distance', f"{co['distance_from_centroid']:.3f}")
            c_m3.metric('Earnings Quality', str(co['cfo_quality_label']))
            c_m4.metric('Deleveraging Status', str(co['deleveraging']))
            
            st.divider()
            
            ci_1, ci_2 = st.columns(2)
            with ci_1:
                st.markdown(f"### **Diagnostic Radar: {co['company_name']}**")
                # Radar metrics relative to universe 50th percentile
                metrics = ['ROCE', 'OPM', 'Revenue CAGR', 'Score']
                val_roce = min(max(co['roce'] or 0, 0), 60) / 60 * 100
                val_opm = min(max(co['opm'] or 0, 0), 40) / 40 * 100
                val_cagr = min(max(co['revenue_cagr_5yr'] or 0, 0), 30) / 30 * 100
                val_score = co['composite_quality_score'] or 50
                
                fig_rad = go.Figure()
                fig_rad.add_trace(go.Scatterpolar(
                    r=[val_roce, val_opm, val_cagr, val_score, val_roce],
                    theta=['ROCE', 'Operating Margin', '5-Yr CAGR', 'Quality Score', 'ROCE'],
                    fill='toself',
                    name=co['company_id'],
                    line_color='#06b6d4',
                    fillcolor='rgba(6, 182, 212, 0.3)'
                ))
                fig_rad.update_layout(
                    polar=dict(
                        radialaxis=dict(visible=True, range=[0, 100], color='#64748b', gridcolor='#1e293b')
                    ),
                    paper_bgcolor='#0b0f19',
                    font_color='white',
                    height=320,
                    margin=dict(l=20, r=20, t=20, b=20),
                    transition=dict(duration=500, easing='cubic-in-out')
                )
                st.plotly_chart(fig_rad, use_container_width=True)
                
            with ci_2:
                st.markdown("### **Forensic Audit Checklist**")
                st.markdown(f"""
                - **Sector:** {co.get('broad_sector', 'N/A')}
                - **Sub-Sector:** {co.get('sub_sector', 'N/A')}
                - **5-Year Capex Intensity:** {co.get('capex_intensity_label', 'Moderate')}
                - **Distress Early Warning:** `{'FLAGGED ⚠️' if co.get('distress_signal') == 'YES' else 'SAFE ✅'}`
                - **Leverage (D/E):** `{co.get('de', 0):.2f}×`
                - **Reported FCF:** `₹{co.get('free_cash_flow_cr', 0):,.0f} Cr`
                - **Composite Quality Rank:** `{co.get('composite_quality_score', 0):.0f}/100`
                """)
                
                if co.get('distress_signal') == 'YES':
                    st.error("⚠️ Company exhibits negative operating cash flows while tapping external capital financing.")
                else:
                    st.success("✅ Clean cash flow profile with no structural insolvency flags detected.")
