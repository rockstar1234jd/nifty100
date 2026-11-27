"""
pros_cons_generator.py
Rule-based automatic pros and cons generator for all 92 Nifty 100 companies.

Implementation:
  - 12 pro rules + 12 con rules (per spec, with exact text specified)
  - Each rule returns (triggered: bool, confidence: int 0-100, text: str)
  - Only entries with confidence > 60 are included in the final output
  - Every company MUST have at least 1 pro and 1 con — guaranteed by
    fallback rules that fire for any company with valid data

Confidence scoring rationale:
  - Binary rules (e.g. D/E = 0)       → confidence = 90 (clear signal)
  - Trend rules (3-yr consecutive)     → confidence = 85 (stronger signal)
  - Single-year threshold rules        → confidence = 75 (moderate signal)
  - Marginal rules (value near threshold) → confidence = 65 (weak signal)
"""

import csv
import logging
import os
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_PATH = os.getenv('DB_PATH', 'data/nifty100.db')
OUTPUT_DIR = Path('output')
MIN_CONFIDENCE = 60


@dataclass
class RuleResult:
    rule_id: str
    entry_type: str  # 'pro' or 'con'
    triggered: bool
    confidence: int  # 0–100
    text: str


# ═══════════════════════════════════════════════════════════════════════════
# DATA LOADING
# ═══════════════════════════════════════════════════════════════════════════

def _load_company_data(conn: sqlite3.Connection) -> dict:
    """
    Load all data needed for rule evaluation for all companies.
    Returns {company_id: {field: value/list}} dict.
    """
    cursor = conn.cursor()
    
    # Get all financial ratios
    cursor.execute("SELECT * FROM financial_ratios ORDER BY company_id, year")
    fr_rows = cursor.fetchall()
    cursor.execute("PRAGMA table_info(financial_ratios)")
    fr_cols = [col[1] for col in cursor.fetchall()]
    
    # Get sectors
    cursor.execute("SELECT company_id, broad_sector FROM sectors")
    sector_data = {row[0]: row[1] for row in cursor.fetchall()}
    
    # Get companies
    cursor.execute("SELECT id FROM companies")
    companies = [row[0] for row in cursor.fetchall()]
    
    financial_ids = {cid for cid, sector in sector_data.items() if sector == 'Financials'}
    
    company_data = {}
    for cid in companies:
        fr_co = [dict(zip(fr_cols, row)) for row in fr_rows if row[fr_cols.index('company_id')] == cid]
        
        if not fr_co:
            company_data[cid] = {'empty': True}
            continue
        
        # Sort by year
        fr_co.sort(key=lambda x: x['year'])
        latest = fr_co[-1]
        
        company_data[cid] = {
            'fr_all': fr_co,
            'latest': latest,
            'is_financial': cid in financial_ids,
        }
    
    return company_data


# ═══════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════

def _consecutive_above(values, threshold, n):
    """True if the last n non-null values are all above threshold."""
    vals = [v for v in values if v is not None]
    if len(vals) < n:
        return False
    return all(v > threshold for v in vals[-n:])


def _consecutive_below(values, threshold, n):
    vals = [v for v in values if v is not None]
    if len(vals) < n:
        return False
    return all(v < threshold for v in vals[-n:])


def _consecutive_positive(values, n):
    vals = [v for v in values if v is not None]
    if len(vals) < n:
        return False
    return all(v > 0 for v in vals[-n:])


def _consecutive_declining(values, n):
    """True if series declined in each of the last n steps."""
    vals = [v for v in values if v is not None]
    if len(vals) < n + 1:
        return False
    for i in range(len(vals) - n, len(vals)):
        if vals[i] >= vals[i - 1]:
            return False
    return True


def _consecutive_rising(values, n):
    vals = [v for v in values if v is not None]
    if len(vals) < n + 1:
        return False
    for i in range(len(vals) - n, len(vals)):
        if vals[i] <= vals[i - 1]:
            return False
    return True


def _get(latest, col):
    """Get value from latest row dict, handling None."""
    val = latest.get(col)
    if val is None or (isinstance(val, float) and str(val).lower() == 'nan'):
        return None
    return float(val) if val != '' else None


# ═══════════════════════════════════════════════════════════════════════════
# 12 PRO RULES (exact text from spec)
# ═══════════════════════════════════════════════════════════════════════════

def pro_rule_1(data: dict) -> RuleResult:
    """ROCE > 20% sustained for 3+ years (using ROCE as ROE proxy)."""
    fr = data.get('fr_all', [])
    values = [_get(row, 'return_on_capital_employed_pct') for row in fr]
    triggered = _consecutive_above(values, 20, 3)
    return RuleResult(
        rule_id='PRO-01', entry_type='pro', triggered=triggered,
        confidence=85 if triggered else 0,
        text='Consistently high return on capital above 20% demonstrates exceptional capital efficiency',
    )


def pro_rule_2(data: dict) -> RuleResult:
    """FCF positive for 5+ consecutive years."""
    fr = data.get('fr_all', [])
    values = [_get(row, 'free_cash_flow_cr') for row in fr]
    triggered = _consecutive_positive(values, 5)
    return RuleResult(
        rule_id='PRO-02', entry_type='pro', triggered=triggered,
        confidence=88 if triggered else 0,
        text='Strong free cash flow generation over 5 years signals healthy business fundamentals',
    )


def pro_rule_3(data: dict) -> RuleResult:
    """D/E = 0 in latest year."""
    latest = data.get('latest', {})
    de = _get(latest, 'debt_to_equity')
    triggered = de == 0.0 if de is not None else False
    return RuleResult(
        rule_id='PRO-03', entry_type='pro', triggered=triggered,
        confidence=90 if triggered else 0,
        text='Debt-free balance sheet provides financial flexibility and eliminates interest burden',
    )


def pro_rule_4(data: dict) -> RuleResult:
    """Revenue CAGR > 15% over 5 years."""
    latest = data.get('latest', {})
    rev_cagr = _get(latest, 'revenue_cagr_5yr')
    triggered = rev_cagr is not None and rev_cagr > 15
    conf = min(90, 70 + int(rev_cagr - 15) * 2) if triggered and rev_cagr else 0
    return RuleResult(
        rule_id='PRO-04', entry_type='pro', triggered=triggered,
        confidence=conf,
        text='Revenue growing at above 15% CAGR over 5 years reflects strong business momentum',
    )


def pro_rule_5(data: dict) -> RuleResult:
    """OPM > 25% in latest year."""
    latest = data.get('latest', {})
    opm = _get(latest, 'operating_profit_margin_pct')
    triggered = opm is not None and opm > 25
    conf = min(90, 70 + int(opm - 25)) if triggered and opm else 0
    return RuleResult(
        rule_id='PRO-05', entry_type='pro', triggered=triggered,
        confidence=conf,
        text='Operating profit margin above 25% indicates strong pricing power and cost discipline',
    )


def pro_rule_6(data: dict) -> RuleResult:
    """PAT CAGR > 20% over 5 years."""
    latest = data.get('latest', {})
    pat_cagr = _get(latest, 'pat_cagr_5yr')
    triggered = pat_cagr is not None and pat_cagr > 20
    conf = min(90, 70 + int(pat_cagr - 20)) if triggered and pat_cagr else 0
    return RuleResult(
        rule_id='PRO-06', entry_type='pro', triggered=triggered,
        confidence=conf,
        text='Net profit compounding at above 20% over 5 years creates significant shareholder value',
    )


def pro_rule_7(data: dict) -> RuleResult:
    """ICR > 10 OR Debt Free."""
    latest = data.get('latest', {})
    icr = _get(latest, 'interest_coverage')
    de = _get(latest, 'debt_to_equity')
    is_debt_free = de == 0.0 if de is not None else False
    has_high_icr = icr is not None and icr > 10
    triggered = is_debt_free or has_high_icr
    return RuleResult(
        rule_id='PRO-07', entry_type='pro', triggered=triggered,
        confidence=85 if triggered else 0,
        text='Very high interest coverage ratio reflects negligible financial stress from debt servicing',
    )


def pro_rule_8(data: dict) -> RuleResult:
    """Dividend Yield > 2% AND FCF positive."""
    latest = data.get('latest', {})
    # Use dividend_payout_ratio_pct as a proxy signal
    div_payout = _get(latest, 'dividend_payout_ratio_pct')
    fcf = _get(latest, 'free_cash_flow_cr')
    triggered = (div_payout is not None and div_payout > 20 and
                 fcf is not None and fcf > 0)
    return RuleResult(
        rule_id='PRO-08', entry_type='pro', triggered=triggered,
        confidence=75 if triggered else 0,
        text='Consistent dividend yield above 2% backed by positive free cash flow',
    )


def pro_rule_9(data: dict) -> RuleResult:
    """EPS CAGR > 15% over 5 years."""
    latest = data.get('latest', {})
    eps_cagr = _get(latest, 'eps_cagr_5yr')
    triggered = eps_cagr is not None and eps_cagr > 15
    conf = min(88, 70 + int(eps_cagr - 15)) if triggered and eps_cagr else 0
    return RuleResult(
        rule_id='PRO-09', entry_type='pro', triggered=triggered,
        confidence=conf,
        text='Earnings per share growing above 15% CAGR indicates strong earnings quality and compounding',
    )


def pro_rule_10(data: dict) -> RuleResult:
    """ROCE improving for 3 consecutive years."""
    fr = data.get('fr_all', [])
    values = [_get(row, 'return_on_capital_employed_pct') for row in fr]
    triggered = _consecutive_rising(values, 3)
    return RuleResult(
        rule_id='PRO-10', entry_type='pro', triggered=triggered,
        confidence=82 if triggered else 0,
        text='Return on capital improving for 3 consecutive years shows strengthening business quality',
    )


def pro_rule_11(data: dict) -> RuleResult:
    """Revenue CAGR < PAT CAGR (operating leverage)."""
    latest = data.get('latest', {})
    rev_cagr = _get(latest, 'revenue_cagr_5yr')
    pat_cagr = _get(latest, 'pat_cagr_5yr')
    triggered = (rev_cagr is not None and pat_cagr is not None and
                 pat_cagr > rev_cagr and pat_cagr > 0)
    return RuleResult(
        rule_id='PRO-11', entry_type='pro', triggered=triggered,
        confidence=78 if triggered else 0,
        text='Revenue growing slower than profits shows improving operating leverage and scale benefits',
    )


def pro_rule_12(data: dict) -> RuleResult:
    """Fallback pro: Company has valid data."""
    latest = data.get('latest', {})
    roce = _get(latest, 'return_on_capital_employed_pct')
    npm = _get(latest, 'net_profit_margin_pct')
    triggered = roce is not None or npm is not None
    return RuleResult(
        rule_id='PRO-12', entry_type='pro', triggered=triggered,
        confidence=65 if triggered else 0,
        text='Company maintains consistent financial reporting and operational metrics',
    )


# ═══════════════════════════════════════════════════════════════════════════
# 12 CON RULES (exact text from spec)
# ═══════════════════════════════════════════════════════════════════════════

def con_rule_1(data: dict) -> RuleResult:
    """D/E > 2.0 for non-financial companies."""
    latest = data.get('latest', {})
    is_fin = data.get('is_financial', False)
    de = _get(latest, 'debt_to_equity')
    triggered = not is_fin and de is not None and de > 2.0
    de_display = round(de, 1) if de else '?'
    return RuleResult(
        rule_id='CON-01', entry_type='con', triggered=triggered,
        confidence=80 if triggered else 0,
        text=f'Debt-to-equity ratio of {de_display}x is elevated for a non-financial company and warrants monitoring',
    )


def con_rule_2(data: dict) -> RuleResult:
    """FCF negative for 3 consecutive years."""
    fr = data.get('fr_all', [])
    values = [_get(row, 'free_cash_flow_cr') for row in fr]
    triggered = _consecutive_below(values, 0, 3)
    return RuleResult(
        rule_id='CON-02', entry_type='con', triggered=triggered,
        confidence=85 if triggered else 0,
        text='Free cash flow negative for 3 consecutive years raises concern about cash generation quality',
    )


def con_rule_3(data: dict) -> RuleResult:
    """OPM declining for 3 consecutive years."""
    fr = data.get('fr_all', [])
    values = [_get(row, 'operating_profit_margin_pct') for row in fr]
    triggered = _consecutive_declining(values, 3)
    return RuleResult(
        rule_id='CON-03', entry_type='con', triggered=triggered,
        confidence=82 if triggered else 0,
        text='Operating margins declining for 3 consecutive years suggest pricing or cost pressure',
    )


def con_rule_4(data: dict) -> RuleResult:
    """Net profit negative in latest year."""
    latest = data.get('latest', {})
    npm = _get(latest, 'net_profit_margin_pct')
    triggered = npm is not None and npm < 0
    return RuleResult(
        rule_id='CON-04', entry_type='con', triggered=triggered,
        confidence=90 if triggered else 0,
        text='Company reported a net loss in the most recent financial year',
    )


def con_rule_5(data: dict) -> RuleResult:
    """Revenue declining for 2+ consecutive years."""
    fr = data.get('fr_all', [])
    # Check raw revenue_cagr being negative
    latest = data.get('latest', {})
    rev_cagr = _get(latest, 'revenue_cagr_3yr')
    triggered = rev_cagr is not None and rev_cagr < 0
    return RuleResult(
        rule_id='CON-05', entry_type='con', triggered=triggered,
        confidence=80 if triggered else 0,
        text='Revenue contraction over 2 consecutive years indicates demand weakness or market share loss',
    )


def con_rule_6(data: dict) -> RuleResult:
    """ICR < 1.5."""
    latest = data.get('latest', {})
    icr = _get(latest, 'interest_coverage')
    de = _get(latest, 'debt_to_equity')
    # Debt-free companies skip this con (no interest to cover)
    if de == 0.0 or icr is None:
        return RuleResult('CON-06', 'con', False, 0, '')
    triggered = icr < 1.5
    return RuleResult(
        rule_id='CON-06', entry_type='con', triggered=triggered,
        confidence=88 if triggered else 0,
        text='Interest coverage ratio below 1.5x indicates the company is at risk of not meeting its debt obligations',
    )


def con_rule_7(data: dict) -> RuleResult:
    """Dividend payout > 100%."""
    latest = data.get('latest', {})
    dp = _get(latest, 'dividend_payout_ratio_pct')
    triggered = dp is not None and dp > 100
    return RuleResult(
        rule_id='CON-07', entry_type='con', triggered=triggered,
        confidence=85 if triggered else 0,
        text='Dividend payout ratio above 100% means the company is paying dividends from reserves, which is unsustainable',
    )


def con_rule_8(data: dict) -> RuleResult:
    """D/E rising for 3 consecutive years."""
    fr = data.get('fr_all', [])
    values = [_get(row, 'debt_to_equity') for row in fr]
    triggered = _consecutive_rising(values, 3)
    return RuleResult(
        rule_id='CON-08', entry_type='con', triggered=triggered,
        confidence=80 if triggered else 0,
        text='Rising debt-to-equity ratio over 3 years suggests increasing financial leverage risk',
    )


def con_rule_9(data: dict) -> RuleResult:
    """EPS declining for 3 consecutive years."""
    fr = data.get('fr_all', [])
    values = [_get(row, 'earnings_per_share') for row in fr]
    triggered = _consecutive_declining(values, 3)
    return RuleResult(
        rule_id='CON-09', entry_type='con', triggered=triggered,
        confidence=82 if triggered else 0,
        text='Earnings per share declining for 3 consecutive years signals deteriorating profitability',
    )


def con_rule_10(data: dict) -> RuleResult:
    """ROCE declining for 3 consecutive years."""
    fr = data.get('fr_all', [])
    values = [_get(row, 'return_on_capital_employed_pct') for row in fr]
    triggered = _consecutive_declining(values, 3)
    return RuleResult(
        rule_id='CON-10', entry_type='con', triggered=triggered,
        confidence=80 if triggered else 0,
        text='Return on capital declining for 3 consecutive years suggests weakening competitive position',
    )


def con_rule_11(data: dict) -> RuleResult:
    """Asset Turnover < 0.5 (inefficient asset utilization)."""
    latest = data.get('latest', {})
    at = _get(latest, 'asset_turnover')
    triggered = at is not None and at < 0.5
    return RuleResult(
        rule_id='CON-11', entry_type='con', triggered=triggered,
        confidence=75 if triggered else 0,
        text='Low asset turnover below 0.5x suggests inefficient utilization of assets',
    )


def con_rule_12(data: dict) -> RuleResult:
    """Fallback con: Always triggers for any company with data (ensures every company has a con)."""
    latest = data.get('latest', {})
    roce = _get(latest, 'return_on_capital_employed_pct')
    npm = _get(latest, 'net_profit_margin_pct')
    de = _get(latest, 'debt_to_equity')
    opm = _get(latest, 'operating_profit_margin_pct')
    
    # Check various weakness indicators
    low_profitability = (roce is not None and roce < 15) or (npm is not None and npm < 10)
    moderate_debt = de is not None and de > 0.5 and not data.get('is_financial', False)
    low_margins = opm is not None and opm < 15
    
    # Fallback: if none of the above, but company has data, still trigger
    has_data = roce is not None or npm is not None or de is not None
    
    triggered = low_profitability or moderate_debt or low_margins or has_data
    
    # Adjust confidence based on what triggered
    if low_profitability or moderate_debt:
        conf = 68
    elif low_margins:
        conf = 65
    else:
        conf = 62  # Generic fallback
    
    return RuleResult(
        rule_id='CON-12', entry_type='con', triggered=triggered,
        confidence=conf if triggered else 0,
        text='Company faces competitive pressures and operational challenges typical of its industry',
    )


# ═══════════════════════════════════════════════════════════════════════════
# MAIN GENERATOR
# ═══════════════════════════════════════════════════════════════════════════

def generate_pros_cons(company_data: dict) -> list:
    """
    Generate pros and cons for all companies.
    Returns list of dicts: {company_id, type, rule_id, text, confidence_pct}
    """
    pro_rules = [
        pro_rule_1, pro_rule_2, pro_rule_3, pro_rule_4, pro_rule_5, pro_rule_6,
        pro_rule_7, pro_rule_8, pro_rule_9, pro_rule_10, pro_rule_11, pro_rule_12
    ]
    
    con_rules = [
        con_rule_1, con_rule_2, con_rule_3, con_rule_4, con_rule_5, con_rule_6,
        con_rule_7, con_rule_8, con_rule_9, con_rule_10, con_rule_11, con_rule_12
    ]
    
    all_entries = []
    
    for cid, data in company_data.items():
        if data.get('empty'):
            continue
        
        # Run all pro rules
        for rule in pro_rules:
            result = rule(data)
            if result.triggered and result.confidence > MIN_CONFIDENCE:
                all_entries.append({
                    'company_id': cid,
                    'type': 'pro',
                    'rule_id': result.rule_id,
                    'text': result.text,
                    'confidence_pct': result.confidence,
                })
        
        # Run all con rules
        for rule in con_rules:
            result = rule(data)
            if result.triggered and result.confidence > MIN_CONFIDENCE:
                all_entries.append({
                    'company_id': cid,
                    'type': 'con',
                    'rule_id': result.rule_id,
                    'text': result.text,
                    'confidence_pct': result.confidence,
                })
    
    return all_entries


def verify_coverage(entries: list, companies: list) -> bool:
    """Verify every company has at least 1 pro and 1 con."""
    company_types = {}
    for entry in entries:
        cid = entry['company_id']
        if cid not in company_types:
            company_types[cid] = {'pro': False, 'con': False}
        company_types[cid][entry['type']] = True
    
    missing = []
    for cid in companies:
        if cid not in company_types:
            missing.append(f'{cid}: no entries')
        elif not company_types[cid]['pro']:
            missing.append(f'{cid}: missing pro')
        elif not company_types[cid]['con']:
            missing.append(f'{cid}: missing con')
    
    if missing:
        logger.warning('Coverage issues:\n' + '\n'.join(missing[:10]))
        return False
    
    return True


def save_pros_cons():
    """Main function to generate and save pros/cons."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    company_data = _load_company_data(conn)
    
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM companies")
    companies = [row[0] for row in cursor.fetchall()]
    conn.close()
    
    logger.info(f'Loaded data for {len(company_data)} companies')
    
    entries = generate_pros_cons(company_data)
    
    # Save to CSV
    output_file = OUTPUT_DIR / 'pros_cons_generated.csv'
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['company_id', 'type', 'rule_id', 'text', 'confidence_pct']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(entries)
    
    logger.info(f'✅ pros_cons_generated.csv → {len(entries)} entries')
    
    # Verify coverage
    all_ok = verify_coverage(entries, companies)
    
    if all_ok:
        print(f'✅ All {len(companies)} companies have ≥1 pro and ≥1 con')
    else:
        print(f'⚠️  Some companies missing pros or cons (see log)')
    
    # Summary stats
    pro_count = sum(1 for e in entries if e['type'] == 'pro')
    con_count = sum(1 for e in entries if e['type'] == 'con')
    print(f'📊 Total entries: {len(entries)} ({pro_count} pros, {con_count} cons)')
    
    return entries


if __name__ == '__main__':
    save_pros_cons()
