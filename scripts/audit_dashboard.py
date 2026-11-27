"""
audit_dashboard.py
Comprehensive diagnostic script to test all database queries and data flows for all 9 dashboard pages.
"""
import sqlite3
import pandas as pd
import numpy as np
import sys
import os

# Insert root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.dashboard.utils.db import (
    get_companies, get_ratios, get_pl, get_bs, get_cf,
    get_sectors, get_peers, get_valuation, get_latest_universe,
    get_pros_cons, get_peer_group_names, get_documents
)

print("=== 1. TESTING DB UTILS ===")
try:
    cos = get_companies()
    print(f"get_companies: OK ({len(cos)} rows)")
except Exception as e:
    print(f"get_companies FAILED: {e}")

try:
    first_ticker = cos['id'].iloc[0]
    ratios = get_ratios(first_ticker)
    print(f"get_ratios({first_ticker}): OK ({len(ratios)} rows, cols: {list(ratios.columns)[:5]}...)")
except Exception as e:
    print(f"get_ratios FAILED: {e}")

try:
    pl = get_pl(first_ticker)
    print(f"get_pl({first_ticker}): OK ({len(pl)} rows)")
except Exception as e:
    print(f"get_pl FAILED: {e}")

try:
    bs = get_bs(first_ticker)
    print(f"get_bs({first_ticker}): OK ({len(bs)} rows)")
except Exception as e:
    print(f"get_bs FAILED: {e}")

try:
    cf = get_cf(first_ticker)
    print(f"get_cf({first_ticker}): OK ({len(cf)} rows)")
except Exception as e:
    print(f"get_cf FAILED: {e}")

try:
    sec = get_sectors()
    print(f"get_sectors: OK ({len(sec)} rows, cols: {list(sec.columns)[:6]})")
except Exception as e:
    print(f"get_sectors FAILED: {e}")

try:
    groups = get_peer_group_names()
    print(f"get_peer_group_names: OK ({len(groups)} groups: {groups[:3]})")
    for g in groups:
        p_df = get_peers(g)
        if p_df.empty:
            print(f"  WARNING: get_peers('{g}') returned EMPTY!")
        else:
            # Check required columns
            cols = p_df.columns
            # print(f"  get_peers('{g}'): OK ({len(p_df)} rows, cols: {len(cols)})")
    print(f"All {len(groups)} peer groups tested.")
except Exception as e:
    print(f"get_peers FAILED: {e}")

try:
    val = get_valuation(first_ticker)
    print(f"get_valuation({first_ticker}): OK ({len(val)} rows)")
except Exception as e:
    print(f"get_valuation FAILED: {e}")

try:
    u = get_latest_universe()
    print(f"get_latest_universe: OK ({len(u)} rows)")
    print(f"  Null pe_ratio: {u['pe_ratio'].isna().sum()} / {len(u)}")
    print(f"  Null return_on_equity_pct: {u['return_on_equity_pct'].isna().sum()} / {len(u)}")
    print(f"  Null return_on_capital_employed_pct: {u['return_on_capital_employed_pct'].isna().sum()} / {len(u)}")
    print(f"  Null sales: {u['sales'].isna().sum()} / {len(u)}")
    print(f"  Null composite_quality_score: {u['composite_quality_score'].isna().sum()} / {len(u)}")
except Exception as e:
    print(f"get_latest_universe FAILED: {e}")

try:
    pc = get_pros_cons(first_ticker)
    print(f"get_pros_cons({first_ticker}): OK ({len(pc)} rows)")
except Exception as e:
    print(f"get_pros_cons FAILED: {e}")

try:
    docs = get_documents(first_ticker)
    print(f"get_documents({first_ticker}): OK ({len(docs)} rows)")
except Exception as e:
    print(f"get_documents FAILED: {e}")


print("\n=== 2. AUDITING EACH PAGE LOGIC ===")

# Page 01: Home
print("--- Checking 01_home.py ---")
try:
    conn = sqlite3.connect('data/nifty100.db')
    home_df = pd.read_sql("""
        SELECT fr.*, mc.pe_ratio, mc.pb_ratio, mc.market_cap_crore,
               pl.sales, pl.net_profit, s.broad_sector, s.sub_sector, c.company_name
        FROM financial_ratios fr
        JOIN (SELECT company_id, MAX(year) AS yr FROM financial_ratios GROUP BY company_id) l
          ON fr.company_id = l.company_id AND fr.year = l.yr
        LEFT JOIN market_cap mc
          ON fr.company_id = mc.company_id AND mc.year = CAST(SUBSTR(fr.year, 1, 4) AS INTEGER)
        LEFT JOIN profitandloss pl
          ON fr.company_id = pl.company_id AND pl.year = fr.year
        LEFT JOIN sectors s ON fr.company_id = s.company_id
        LEFT JOIN companies c ON fr.company_id = c.id
    """, conn)
    print(f"Home query: OK ({len(home_df)} rows)")
    print(f"Home pe_ratio nulls: {home_df['pe_ratio'].isna().sum()}, market_cap_crore nulls: {home_df['market_cap_crore'].isna().sum()}")
    print(f"Home sales nulls: {home_df['sales'].isna().sum()}")
except Exception as e:
    print(f"01_home query FAILED: {e}")

# Page 02: Profile
print("--- Checking 02_profile.py ---")
try:
    for t in cos['id'].head(10):
        c_ratios = get_ratios(t)
        c_val = pd.read_sql("""
            SELECT market_cap_crore, pe_ratio, pb_ratio, dividend_yield_pct, year
            FROM market_cap WHERE company_id = ? ORDER BY year DESC LIMIT 1
        """, conn, params=(t,))
        c_pc = pd.read_sql("SELECT pros, cons FROM prosandcons WHERE company_id = ?", conn, params=(t,))
        c_pl = get_pl(t)
        c_bs = get_bs(t)
        # Check if sales or net profit missing
        if c_pl.empty or 'sales' not in c_pl.columns:
            print(f"  WARNING: P&L empty for {t}")
except Exception as e:
    print(f"02_profile FAILED: {e}")

# Page 04: Peers
print("--- Checking 04_peers.py ---")
try:
    for g in groups:
        pdf = get_peers(g)
        # Check radar metrics: return_on_equity_pct, return_on_capital_employed_pct, operating_profit_margin_pct, net_profit_margin_pct
        for col in ['return_on_equity_pct', 'return_on_capital_employed_pct', 'operating_profit_margin_pct', 'net_profit_margin_pct']:
            if col not in pdf.columns:
                print(f"  ERROR: {col} missing in peer dataframe for group '{g}'! Available cols: {list(pdf.columns)}")
                break
except Exception as e:
    print(f"04_peers FAILED: {e}")

# Page 06: Sectors
print("--- Checking 06_sectors.py ---")
try:
    sec_df = pd.read_sql("""
        SELECT s.broad_sector, s.sub_sector, c.company_name, c.id,
               fr.return_on_equity_pct, fr.return_on_capital_employed_pct,
               fr.operating_profit_margin_pct, fr.net_profit_margin_pct,
               fr.debt_to_equity, fr.free_cash_flow_cr, fr.composite_quality_score,
               pl.sales, pl.net_profit,
               mc.market_cap_crore, mc.pe_ratio
        FROM sectors s
        JOIN companies c ON s.company_id = c.id
        JOIN financial_ratios fr ON s.company_id = fr.company_id
        JOIN (SELECT company_id, MAX(year) AS yr FROM financial_ratios GROUP BY company_id) l
          ON fr.company_id = l.company_id AND fr.year = l.yr
        LEFT JOIN profitandloss pl
          ON fr.company_id = pl.company_id AND pl.year = fr.year
        LEFT JOIN market_cap mc
          ON fr.company_id = mc.company_id AND mc.year = CAST(SUBSTR(fr.year, 1, 4) AS INTEGER)
    """, conn)
    print(f"Sectors query: OK ({len(sec_df)} rows). Missing sales: {sec_df['sales'].isna().sum()}, Missing mcap: {sec_df['market_cap_crore'].isna().sum()}")
except Exception as e:
    print(f"06_sectors FAILED: {e}")

# Page 07: Capital Allocation
print("--- Checking 07_capital.py ---")
try:
    cap_df = pd.read_sql("SELECT * FROM capital_allocation", conn)
    print(f"capital_allocation table: OK ({len(cap_df)} rows)")
except Exception as e:
    print(f"07_capital FAILED: {e}")

# Page 09: Machine Learning
print("--- Checking 09_machine_learning.py ---")
try:
    cl_df = pd.read_sql("SELECT * FROM cluster_labels", conn)
    print(f"cluster_labels: OK ({len(cl_df)} rows)")
    cf_df = pd.read_sql("SELECT * FROM cashflow_intelligence", conn)
    print(f"cashflow_intelligence: OK ({len(cf_df)} rows)")
    da_df = pd.read_sql("SELECT * FROM distress_alerts", conn)
    print(f"distress_alerts: OK ({len(da_df)} rows)")
except Exception as e:
    print(f"09_machine_learning FAILED: {e}")

print("=== AUDIT COMPLETE ===")
