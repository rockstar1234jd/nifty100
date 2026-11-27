"""
test_dashboard_pages.py
Quick test to verify all dashboard pages can load without errors.

Run with: python test_dashboard_pages.py
"""

import sys
import sqlite3
from pathlib import Path

def test_database():
    """Test database is accessible."""
    print("Testing database connection...")
    try:
        conn = sqlite3.connect('data/nifty100.db')
        cursor = conn.cursor()
        
        # Check critical tables
        tables = ['companies', 'financial_ratios', 'sectors']
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"  ✓ {table}: {count} rows")
        
        conn.close()
        return True
    except Exception as e:
        print(f"  ✗ Database error: {e}")
        return False

def test_imports():
    """Test all required imports."""
    print("\nTesting imports...")
    required = {
        'streamlit': 'streamlit',
        'plotly': 'plotly.express',
        'pandas': 'pandas',
        'openpyxl': 'openpyxl',
    }
    
    all_ok = True
    for name, module in required.items():
        try:
            __import__(module)
            print(f"  ✓ {name}")
        except ImportError:
            print(f"  ✗ {name} - NOT INSTALLED")
            all_ok = False
    
    return all_ok

def test_page_syntax():
    """Test all page files have valid Python syntax."""
    print("\nTesting page syntax...")
    pages_dir = Path('src/dashboard/screens')
    
    if not pages_dir.exists():
        print(f"  ✗ Pages directory not found: {pages_dir}")
        return False
    
    all_ok = True
    for page_file in sorted(pages_dir.glob('*.py')):
        try:
            with open(page_file, 'r', encoding='utf-8') as f:
                compile(f.read(), page_file.name, 'exec')
            print(f"  ✓ {page_file.name}")
        except SyntaxError as e:
            print(f"  ✗ {page_file.name}: Syntax error on line {e.lineno}")
            all_ok = False
    
    return all_ok

def main():
    print("="*70)
    print("🧪 Dashboard Health Check")
    print("="*70)
    print()
    
    results = {
        'Database': test_database(),
        'Imports': test_imports(),
        'Page Syntax': test_page_syntax(),
    }
    
    print("\n" + "="*70)
    print("📊 Results Summary")
    print("="*70)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name}: {status}")
    
    all_passed = all(results.values())
    
    print("\n" + "="*70)
    if all_passed:
        print("🎉 ALL TESTS PASSED - Dashboard should work!")
        print("="*70)
        print("\nTo launch dashboard, run:")
        print("  streamlit run src/dashboard/app.py")
        return 0
    else:
        print("⚠️  SOME TESTS FAILED - Fix issues before running dashboard")
        print("="*70)
        print("\nTo fix:")
        print("  1. Install missing packages: pip install streamlit plotly pandas openpyxl")
        print("  2. Ensure database exists: dir data\\nifty100.db")
        print("  3. Fix syntax errors in failing pages")
        return 1

if __name__ == '__main__':
    sys.exit(main())
