"""
pattern_changes.py
Analyze capital allocation pattern changes year-over-year.

Identifies companies that changed their capital allocation strategy
between consecutive years, which can signal strategic shifts or
financial stress.
"""

import csv
import logging
import os
import sqlite3
from collections import defaultdict
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_PATH = os.getenv('DB_PATH', 'data/nifty100.db')
OUTPUT_DIR = Path('output')


def get_pattern_data(conn: sqlite3.Connection) -> dict:
    """
    Load capital allocation patterns for all companies and years.
    Returns {company_id: {year: pattern}}
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT company_id, year, capital_allocation_pattern
        FROM financial_ratios
        WHERE capital_allocation_pattern IS NOT NULL
        ORDER BY company_id, year
    """)
    
    company_patterns = defaultdict(dict)
    for company_id, year, pattern in cursor.fetchall():
        company_patterns[company_id][year] = pattern
    
    return company_patterns


def analyze_pattern_changes(company_patterns: dict) -> list:
    """
    Identify companies that changed patterns year-over-year.
    
    Returns list of change records with:
    - company_id
    - from_year, to_year
    - from_pattern, to_pattern
    - change_type (upgrade/downgrade/shift)
    """
    changes = []
    
    # Pattern hierarchy for upgrade/downgrade classification
    positive_patterns = {'Reinvestor', 'Deleveraging', 'Dividend King'}
    neutral_patterns = {'Stable/Unknown'}
    concern_patterns = {'Growth Investor', 'Debt Funded Growth', 'M&A Active'}
    
    for company_id, year_patterns in company_patterns.items():
        # Sort years
        years = sorted(year_patterns.keys())
        
        for i in range(1, len(years)):
            prev_year = years[i-1]
            curr_year = years[i]
            
            prev_pattern = year_patterns[prev_year]
            curr_pattern = year_patterns[curr_year]
            
            # Skip if no change
            if prev_pattern == curr_pattern:
                continue
            
            # Classify change type
            change_type = 'Shift'
            
            # Upgrade: concern → neutral or positive
            if prev_pattern in concern_patterns and (
                curr_pattern in neutral_patterns or curr_pattern in positive_patterns
            ):
                change_type = 'Improvement'
            
            # Downgrade: positive/neutral → concern
            elif (prev_pattern in positive_patterns or prev_pattern in neutral_patterns) and (
                curr_pattern in concern_patterns
            ):
                change_type = 'Concern'
            
            # Positive shift: neutral → positive
            elif prev_pattern in neutral_patterns and curr_pattern in positive_patterns:
                change_type = 'Improvement'
            
            # Negative shift: positive → neutral
            elif prev_pattern in positive_patterns and curr_pattern in neutral_patterns:
                change_type = 'Mild Concern'
            
            changes.append({
                'company_id': company_id,
                'from_year': prev_year,
                'to_year': curr_year,
                'from_pattern': prev_pattern,
                'to_pattern': curr_pattern,
                'change_type': change_type,
            })
    
    return changes


def get_latest_year_distribution(company_patterns: dict) -> dict:
    """
    Get distribution of patterns in the latest year.
    Returns {pattern: count}
    """
    latest_patterns = {}
    
    for company_id, year_patterns in company_patterns.items():
        if year_patterns:
            latest_year = max(year_patterns.keys())
            latest_patterns[company_id] = year_patterns[latest_year]
    
    # Count distribution
    distribution = defaultdict(int)
    for pattern in latest_patterns.values():
        distribution[pattern] += 1
    
    return dict(distribution)


def run_pattern_change_analysis():
    """Main function to analyze pattern changes."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    
    # Load data
    company_patterns = get_pattern_data(conn)
    conn.close()
    
    logger.info(f"Loaded patterns for {len(company_patterns)} companies")
    
    # Analyze changes
    changes = analyze_pattern_changes(company_patterns)
    
    # Save pattern changes
    output_file = OUTPUT_DIR / 'pattern_changes.csv'
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['company_id', 'from_year', 'to_year', 'from_pattern', 'to_pattern', 'change_type']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(changes)
    
    logger.info(f"Saved {len(changes)} pattern changes to {output_file}")
    
    # Get latest year distribution
    distribution = get_latest_year_distribution(company_patterns)
    
    # Save distribution summary
    dist_file = OUTPUT_DIR / 'pattern_distribution_latest.csv'
    with open(dist_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Pattern', 'Count', 'Percentage'])
        
        total = sum(distribution.values())
        for pattern, count in sorted(distribution.items(), key=lambda x: x[1], reverse=True):
            pct = round(100 * count / total, 1) if total > 0 else 0
            writer.writerow([pattern, count, f'{pct}%'])
    
    logger.info(f"Saved distribution summary to {dist_file}")
    
    # Print summary
    print(f"\n✅ Pattern Change Analysis Complete")
    print(f"   Total companies analyzed: {len(company_patterns)}")
    print(f"   Pattern changes detected: {len(changes)}")
    print(f"\n📊 Latest Year Pattern Distribution:")
    for pattern, count in sorted(distribution.items(), key=lambda x: x[1], reverse=True):
        pct = round(100 * count / total, 1) if total > 0 else 0
        print(f"   {pattern}: {count} ({pct}%)")
    
    # Change type breakdown
    change_types = defaultdict(int)
    for change in changes:
        change_types[change['change_type']] += 1
    
    print(f"\n📈 Change Types:")
    for change_type, count in sorted(change_types.items(), key=lambda x: x[1], reverse=True):
        print(f"   {change_type}: {count}")
    
    print(f"\n📁 Outputs:")
    print(f"   - output/pattern_changes.csv")
    print(f"   - output/pattern_distribution_latest.csv")
    
    return changes, distribution


if __name__ == '__main__':
    run_pattern_change_analysis()
