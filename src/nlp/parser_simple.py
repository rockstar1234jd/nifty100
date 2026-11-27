"""
Simple parser without pandas dependency for Day 29
"""
import csv
import re
import sqlite3
from pathlib import Path

DB_PATH = 'data/nifty100.db'
OUTPUT_DIR = Path('output')

# Regex pattern from spec
CAGR_PATTERN = re.compile(r'(\d+)\s*Years?:?\s*([\d.]+)%', re.IGNORECASE)

FIELD_MAP = {
    'compounded_sales_growth': 'revenue_cagr',
    'compounded_profit_growth': 'pat_cagr',
    'stock_price_cagr': 'price_cagr',
    'roe': 'roe_cagr',
}

def parse_text_field(text, company_id, metric_type):
    """Parse text field and extract CAGR values."""
    if not text:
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
            print(f'Parse error for {company_id}/{metric_type}: {text} — {exc}')
    
    return rows

def run_parser():
    """Main parser function."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # Get all analysis data
    cursor.execute("SELECT * FROM analysis")
    rows = cursor.fetchall()
    
    # Get column names
    cursor.execute("PRAGMA table_info(analysis)")
    columns = [col[1] for col in cursor.fetchall()]
    
    parsed_rows = []
    failure_rows = []
    
    for row in rows:
        row_dict = dict(zip(columns, row))
        cid = row_dict.get('company_id', '')
        
        for source_col, metric_type in FIELD_MAP.items():
            text = row_dict.get(source_col)
            if not text:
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
    
    # Write parsed data
    if parsed_rows:
        with open(OUTPUT_DIR / 'analysis_parsed.csv', 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['company_id', 'metric_type', 'period_years', 'value_pct']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(parsed_rows)
        print(f'✅ analysis_parsed.csv: {len(parsed_rows)} rows')
    
    # Write failures
    if failure_rows:
        with open(OUTPUT_DIR / 'parse_failures.csv', 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['company_id', 'source_column', 'raw_text', 'reason']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(failure_rows)
        print(f'✅ parse_failures.csv: {len(failure_rows)} rows')
    
    conn.close()
    
    if not parsed_rows and not failure_rows:
        print('⚠️  No data found in analysis table')
    
    return parsed_rows

if __name__ == '__main__':
    run_parser()