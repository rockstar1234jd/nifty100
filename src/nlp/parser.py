"""
parser.py
Parses pre-computed growth metric text from analysis.xlsx.

The source data looks like:
    compounded_sales_growth  = "10 Years: 21%"
    compounded_profit_growth = "5 Years: 6%"
    stock_price_cagr         = "10 Years: 15%"
    roe                      = "10 Years: 17%"

Regex pattern (per spec):
    r'(\d+)\s*Years?:?\s*([\d.]+)%'
    Group 1 → period in years (e.g. 10)
    Group 2 → value in percent (e.g. 21.0)

One text cell may contain multiple entries separated by newlines or commas:
    "10 Years: 21% \n 5 Years: 18% \n 3 Years: 12%"
All entries are extracted and stored as separate rows.
"""

from __future__ import annotations

import logging
import os
import re
import sqlite3
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

DB_PATH = os.getenv('DB_PATH', 'data/nifty100.db')
OUTPUT_DIR = Path('output')

# ── Regex pattern from spec ───────────────────────────────────────────────────
CAGR_PATTERN = re.compile(r'(\d+)\s*Years?:?\s*([\d.]+)%', re.IGNORECASE)

# Map source column → metric_type label used in output CSV
FIELD_MAP = {
    'compounded_sales_growth': 'revenue_cagr',
    'compounded_profit_growth': 'pat_cagr',
    'stock_price_cagr': 'price_cagr',
    'roe': 'roe_cagr',
}


def parse_text_field(text: str, company_id: str, metric_type: str) -> list[dict]:
    """
    Extract all (period, value) pairs from a single text cell.

    Args:
        text        : Raw text string, e.g. "10 Years: 21%"
        company_id  : NSE ticker for the company.
        metric_type : e.g. 'revenue_cagr'

    Returns:
        List of dicts with keys: company_id, metric_type, period_years, value_pct
    """
    if not text or pd.isna(text):
        return []

    matches = CAGR_PATTERN.findall(str(text))
    rows = []
    for period_str, value_str in matches:
        try:
            rows.append({
                'company_id': company_id,
                'metric_type': metric_type,
                'period_years': int(period_str),
                'value_pct': round(float(value_str), 2),
            })
        except (ValueError, TypeError) as exc:
            logger.warning('Parse error for %s/%s: %s — %s',
                         company_id, metric_type, text, exc)

    return rows


def run_parser() -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Parse all analysis.xlsx text fields for all companies.

    Returns:
        (parsed_df, failures_df)
        parsed_df   : Structured rows with (company_id, metric_type, period_years, value_pct)
        failures_df : Rows where the regex matched nothing
    """
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql('SELECT * FROM analysis', conn)

    parsed_rows: list[dict] = []
    failure_rows: list[dict] = []

    for _, row in df.iterrows():
        cid = row.get('company_id', '')

        for source_col, metric_type in FIELD_MAP.items():
            text = row.get(source_col)
            if not text or (isinstance(text, float) and pd.isna(text)):
                continue

            extracted = parse_text_field(str(text), cid, metric_type)
            if extracted:
                parsed_rows.extend(extracted)
            else:
                failure_rows.append({
                    'company_id': cid,
                    'source_column': source_col,
                    'raw_text': str(text),
                    'reason': 'No regex match found',
                })

    parsed_df = pd.DataFrame(parsed_rows)
    failures_df = pd.DataFrame(failure_rows)

    logger.info('Parser complete: %d parsed rows | %d failures',
                len(parsed_df), len(failures_df))
    return parsed_df, failures_df


def cross_validate(parsed_df: pd.DataFrame) -> pd.DataFrame:
    """
    Cross-validate parsed CAGR values against the Ratio Engine values
    stored in financial_ratios. Flag divergence > 5 percentage points.

    Only revenue_cagr can be compared (other metrics may not have a
    direct Ratio Engine equivalent with matching period).

    Returns:
        DataFrame of diverging records for analyst review.
    """
    if parsed_df.empty:
        return pd.DataFrame()

    with sqlite3.connect(DB_PATH) as conn:
        fr = pd.read_sql("""
            SELECT company_id, year, revenue_cagr_5yr, pat_cagr_5yr
            FROM financial_ratios
            WHERE year = (SELECT MAX(year) FROM financial_ratios)
        """, conn)

    divergences: list[dict] = []

    # Compare parsed 5-year revenue CAGR vs Ratio Engine revenue_cagr_5yr
    rev_parsed = parsed_df[
        (parsed_df['metric_type'] == 'revenue_cagr') &
        (parsed_df['period_years'] == 5)
    ]

    for _, row in rev_parsed.iterrows():
        cid = row['company_id']
        parsed = row['value_pct']
        engine_row = fr[fr['company_id'] == cid]
        if engine_row.empty:
            continue
        engine_val = engine_row.iloc[0]['revenue_cagr_5yr']
        if engine_val is None or pd.isna(engine_val):
            continue
        diff = abs(parsed - engine_val)
        if diff > 5:
            divergences.append({
                'company_id': cid,
                'metric': 'revenue_cagr_5yr',
                'parsed_value': parsed,
                'engine_value': round(engine_val, 2),
                'divergence_pp': round(diff, 2),
                'flag': 'REVIEW' if diff > 10 else 'CHECK',
            })

    div_df = pd.DataFrame(divergences)
    if not div_df.empty:
        logger.warning('%d CAGR cross-validation divergences found (>5pp)',
                       len(div_df))
    return div_df


def save_parser_outputs() -> pd.DataFrame:
    """Run parser, save CSVs, return parsed DataFrame."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    parsed_df, failures_df = run_parser()

    parsed_df.to_csv(OUTPUT_DIR / 'analysis_parsed.csv', index=False)
    logger.info('analysis_parsed.csv → %d rows', len(parsed_df))

    failures_df.to_csv(OUTPUT_DIR / 'parse_failures.csv', index=False)
    logger.info('parse_failures.csv  → %d rows', len(failures_df))

    div_df = cross_validate(parsed_df)
    if not div_df.empty:
        div_df.to_csv(OUTPUT_DIR / 'cagr_cross_validation.csv', index=False)
        print(f'⚠️  {len(div_df)} CAGR cross-validation divergences → output/cagr_cross_validation.csv')

    print(f'✅ analysis_parsed.csv:  {len(parsed_df)} rows')
    print(f'✅ parse_failures.csv:   {len(failures_df)} rows')
    return parsed_df


if __name__ == '__main__':
    save_parser_outputs()
