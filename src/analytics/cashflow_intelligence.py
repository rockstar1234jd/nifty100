"""
cashflow_intelligence.py
Cash Flow Intelligence Module - Day 31

Analyzes cash flow patterns and generates:
1. CFO Quality Score (High Quality/Moderate/Accrual Risk)
2. CapEx Intensity classification  
3. Distress Signal detection (CFO < 0 AND CFF > 0)
4. Deleveraging flag

Outputs:
- cashflow_intelligence.xlsx: Full analysis for all companies
- distress_alerts.csv: Companies with CFO < 0 AND CFF > 0
"""

import csv
import logging
import os
import sqlite3
from pathlib import Path

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_PATH = os.getenv('DB_PATH', 'data/nifty100.db')
OUTPUT_DIR = Path('output')


def get_cashflow_data(conn: sqlite3.Connection) -> list:
    """
    Fetch all necessary cashflow and balance sheet data.
    Returns list of dicts with company_id, year, CFO, CFI, CFF, net_profit, etc.
    """
    cursor = conn.cursor()
    
    # Get cashflow data
    cursor.execute("""
        SELECT 
            cf.company_id,
            cf.year,
            cf.operating_activity as cash_from_operating_activity,
            cf.investing_activity as cash_from_investing_activity,
            cf.financing_activity as cash_from_financing_activity,
            pl.net_profit,
            bs.borrowings,
            fr.capex_cr,
            fr.free_cash_flow_cr,
            fr.cfo_quality_score,
            fr.cfo_quality_label,
            fr.capex_intensity_pct,
            fr.capex_intensity_label
        FROM cashflow cf
        LEFT JOIN profitandloss pl ON cf.company_id = pl.company_id AND cf.year = pl.year
        LEFT JOIN balancesheet bs ON cf.company_id = bs.company_id AND cf.year = bs.year
        LEFT JOIN financial_ratios fr ON cf.company_id = fr.company_id AND cf.year = fr.year
        ORDER BY cf.company_id, cf.year
    """)
    
    cols = [desc[0] for desc in cursor.description]
    rows = [dict(zip(cols, row)) for row in cursor.fetchall()]
    
    logger.info(f"Loaded {len(rows)} cashflow records")
    return rows


def analyze_distress_signals(data: list) -> list:
    """
    Detect companies with distress signals: CFO < 0 AND CFF > 0
    This indicates the company is burning cash and raising external financing.
    
    Returns list of distress records.
    """
    distress_records = []
    
    for row in data:
        cfo = row.get('cash_from_operating_activity')
        cff = row.get('cash_from_financing_activity')
        
        if cfo is None or cff is None:
            continue
        
        # Distress signal: negative operating cash flow + positive financing cash flow
        if cfo < 0 and cff > 0:
            distress_records.append({
                'company_id': row['company_id'],
                'year': row['year'],
                'cfo_cr': round(cfo, 2),
                'cff_cr': round(cff, 2),
                'net_profit_cr': round(row.get('net_profit', 0), 2) if row.get('net_profit') else None,
                'severity': 'HIGH' if (row.get('net_profit') or 0) < 0 else 'MODERATE',
                'note': 'Burning cash and raising external financing',
            })
    
    logger.info(f"Found {len(distress_records)} distress signals")
    return distress_records


def analyze_deleveraging(data: list) -> dict:
    """
    Identify companies deleveraging: CFF < 0 AND borrowings declining YoY.
    
    Returns dict: {company_id: [years]}
    """
    # Group by company
    company_data = {}
    for row in data:
        cid = row['company_id']
        if cid not in company_data:
            company_data[cid] = []
        company_data[cid].append(row)
    
    deleveraging_companies = {}
    
    for cid, rows in company_data.items():
        # Sort by year
        rows.sort(key=lambda x: x['year'])
        
        for i in range(1, len(rows)):
            prev_row = rows[i-1]
            curr_row = rows[i]
            
            cff = curr_row.get('cash_from_financing_activity')
            prev_borrowing = prev_row.get('borrowings')
            curr_borrowing = curr_row.get('borrowings')
            
            if cff is None or prev_borrowing is None or curr_borrowing is None:
                continue
            
            # Deleveraging: CFF < 0 AND borrowings declining
            if cff < 0 and curr_borrowing < prev_borrowing:
                if cid not in deleveraging_companies:
                    deleveraging_companies[cid] = []
                deleveraging_companies[cid].append(curr_row['year'])
    
    logger.info(f"Found {len(deleveraging_companies)} companies deleveraging")
    return deleveraging_companies


def generate_intelligence_report(data: list, deleveraging: dict) -> list:
    """
    Generate comprehensive cash flow intelligence report.
    One row per company (latest year).
    """
    # Group by company and get latest year
    company_latest = {}
    for row in data:
        cid = row['company_id']
        year = row['year']
        if cid not in company_latest or year > company_latest[cid]['year']:
            company_latest[cid] = row
    
    report_data = []
    
    for cid, row in company_latest.items():
        cfo = row.get('cash_from_operating_activity')
        cfi = row.get('cash_from_investing_activity')
        cff = row.get('cash_from_financing_activity')
        
        # Distress signal
        distress = 'YES' if (cfo is not None and cfo < 0 and 
                            cff is not None and cff > 0) else 'NO'
        
        # Deleveraging
        is_deleveraging = 'YES' if cid in deleveraging else 'NO'
        
        report_data.append({
            'company_id': cid,
            'year': row['year'],
            'cfo_cr': round(cfo, 2) if cfo is not None else None,
            'cfi_cr': round(cfi, 2) if cfi is not None else None,
            'cff_cr': round(cff, 2) if cff is not None else None,
            'net_profit_cr': round(row.get('net_profit', 0), 2) if row.get('net_profit') else None,
            'capex_cr': round(row.get('capex_cr', 0), 2) if row.get('capex_cr') else None,
            'fcf_cr': round(row.get('free_cash_flow_cr', 0), 2) if row.get('free_cash_flow_cr') else None,
            'cfo_quality_score': round(row.get('cfo_quality_score', 0), 2) if row.get('cfo_quality_score') else None,
            'cfo_quality_label': row.get('cfo_quality_label', 'N/A'),
            'capex_intensity_pct': round(row.get('capex_intensity_pct', 0), 2) if row.get('capex_intensity_pct') else None,
            'capex_intensity_label': row.get('capex_intensity_label', 'N/A'),
            'distress_signal': distress,
            'deleveraging': is_deleveraging,
            'borrowings_cr': round(row.get('borrowings', 0), 2) if row.get('borrowings') else None,
        })
    
    return report_data


def save_to_excel(report_data: list, output_path: Path):
    """Save intelligence report to Excel with formatting."""
    if not OPENPYXL_AVAILABLE:
        # Fallback to CSV
        logger.warning("openpyxl not available, saving as CSV instead")
        csv_path = output_path.with_suffix('.csv')
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            if report_data:
                writer = csv.DictWriter(f, fieldnames=report_data[0].keys())
                writer.writeheader()
                writer.writerows(report_data)
        logger.info(f"Saved to {csv_path}")
        return
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Cash Flow Intelligence"
    
    # Headers
    headers = list(report_data[0].keys()) if report_data else []
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.value = header.replace('_', ' ').title()
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Data rows
    for row_idx, row_data in enumerate(report_data, 2):
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.value = row_data[header]
            
            # Highlight distress signals
            if header == 'distress_signal' and row_data[header] == 'YES':
                cell.fill = PatternFill(start_color="FF6B6B", end_color="FF6B6B", fill_type="solid")
                cell.font = Font(bold=True, color="FFFFFF")
            
            # Highlight deleveraging
            if header == 'deleveraging' and row_data[header] == 'YES':
                cell.fill = PatternFill(start_color="4ECDC4", end_color="4ECDC4", fill_type="solid")
    
    # Adjust column widths
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(col)].width = 15
    
    wb.save(output_path)
    logger.info(f"Saved Excel report to {output_path}")


def save_distress_alerts(distress_records: list, output_path: Path):
    """Save distress alerts to CSV."""
    if not distress_records:
        logger.info("No distress signals to save")
        # Create empty file
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['company_id', 'year', 'cfo_cr', 'cff_cr', 'net_profit_cr', 'severity', 'note'])
        return
    
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['company_id', 'year', 'cfo_cr', 'cff_cr', 'net_profit_cr', 'severity', 'note']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(distress_records)
    
    logger.info(f"Saved {len(distress_records)} distress alerts to {output_path}")


def run_cashflow_intelligence():
    """Main function to run cash flow intelligence analysis."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    
    # Load data
    data = get_cashflow_data(conn)
    conn.close()
    
    if not data:
        logger.error("No cashflow data found")
        return
    
    # Analyze distress signals
    distress_records = analyze_distress_signals(data)
    
    # Analyze deleveraging
    deleveraging = analyze_deleveraging(data)
    
    # Generate intelligence report
    report_data = generate_intelligence_report(data, deleveraging)
    
    # Save outputs
    save_to_excel(report_data, OUTPUT_DIR / 'cashflow_intelligence.xlsx')
    save_distress_alerts(distress_records, OUTPUT_DIR / 'distress_alerts.csv')
    
    # Summary
    print(f"\n✅ Cash Flow Intelligence Analysis Complete")
    print(f"   Companies analyzed: {len(report_data)}")
    print(f"   Distress signals: {sum(1 for r in report_data if r['distress_signal'] == 'YES')}")
    print(f"   Deleveraging companies: {len(deleveraging)}")
    print(f"\n📁 Outputs:")
    print(f"   - output/cashflow_intelligence.xlsx")
    print(f"   - output/distress_alerts.csv")
    
    return report_data, distress_records


if __name__ == '__main__':
    run_cashflow_intelligence()
