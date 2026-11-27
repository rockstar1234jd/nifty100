"""
portfolio_stats.py
Generate portfolio-level statistics with percentiles.

Calculates P10, P25, P50 (median), P75, P90, Mean, Std for key metrics.
"""

import csv
import logging
import os
import sqlite3
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_PATH = os.getenv('DB_PATH', 'data/nifty100.db')
OUTPUT_DIR = Path('output')


def percentile(data: list, p: float) -> float:
    """Calculate percentile p (0-100) of sorted data."""
    if not data:
        return None
    sorted_data = sorted(data)
    k = (len(sorted_data) - 1) * p / 100
    f = int(k)
    c = f + 1
    if c >= len(sorted_data):
        return sorted_data[-1]
    d0 = sorted_data[f] * (c - k)
    d1 = sorted_data[c] * (k - f)
    return d0 + d1


def calculate_stats(values: list) -> dict:
    """Calculate statistical summary."""
    if not values:
        return {
            'p10': None, 'p25': None, 'p50': None, 'p75': None, 'p90': None,
            'mean': None, 'std': None, 'count': 0
        }
    
    valid_values = [v for v in values if v is not None]
    if not valid_values:
        return {
            'p10': None, 'p25': None, 'p50': None, 'p75': None, 'p90': None,
            'mean': None, 'std': None, 'count': 0
        }
    
    mean = sum(valid_values) / len(valid_values)
    variance = sum((x - mean)**2 for x in valid_values) / len(valid_values)
    std = variance ** 0.5
    
    return {
        'p10': round(percentile(valid_values, 10), 2),
        'p25': round(percentile(valid_values, 25), 2),
        'p50': round(percentile(valid_values, 50), 2),
        'p75': round(percentile(valid_values, 75), 2),
        'p90': round(percentile(valid_values, 90), 2),
        'mean': round(mean, 2),
        'std': round(std, 2),
        'count': len(valid_values)
    }


def generate_portfolio_stats():
    """Generate portfolio statistics for all key metrics."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Get latest year data
    cursor.execute("""
        SELECT 
            return_on_capital_employed_pct,
            net_profit_margin_pct,
            operating_profit_margin_pct,
            debt_to_equity,
            revenue_cagr_5yr,
            pat_cagr_5yr,
            free_cash_flow_cr,
            composite_quality_score
        FROM financial_ratios
        WHERE year = (SELECT MAX(year) FROM financial_ratios WHERE company_id = financial_ratios.company_id)
    """)
    
    rows = cursor.fetchall()
    conn.close()
    
    # Extract metric columns
    metrics = {
        'ROCE (%)': [r[0] for r in rows],
        'NPM (%)': [r[1] for r in rows],
        'OPM (%)': [r[2] for r in rows],
        'D/E': [r[3] for r in rows],
        'Rev CAGR 5yr (%)': [r[4] for r in rows],
        'PAT CAGR 5yr (%)': [r[5] for r in rows],
        'FCF (Cr)': [r[6] for r in rows],
        'Quality Score': [r[7] for r in rows],
    }
    
    # Calculate stats for each metric
    stats_data = []
    for metric_name, values in metrics.items():
        stats = calculate_stats(values)
        stats['metric'] = metric_name
        stats_data.append(stats)
    
    # Save to CSV
    output_file = OUTPUT_DIR / 'portfolio_stats.csv'
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['metric', 'p10', 'p25', 'p50', 'p75', 'p90', 'mean', 'std', 'count']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(stats_data)
    
    logger.info(f"Saved portfolio statistics to {output_file}")
    
    # Print summary
    print(f"\n✅ Portfolio Statistics Complete")
    print(f"   Metrics analyzed: {len(metrics)}")
    print(f"   Companies: {stats_data[0]['count']}")
    print(f"\n📊 Sample Statistics (ROCE):")
    roce_stats = stats_data[0]
    print(f"   P10: {roce_stats['p10']}%")
    print(f"   P50 (Median): {roce_stats['p50']}%")
    print(f"   P90: {roce_stats['p90']}%")
    print(f"   Mean: {roce_stats['mean']}%")
    print(f"\n📁 Output: output/portfolio_stats.csv")
    
    return stats_data


if __name__ == '__main__':
    generate_portfolio_stats()
