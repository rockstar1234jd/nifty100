"""
launch_dashboard.py
Smart launcher for the Streamlit dashboard with dependency checking and auto-venv detection.

Run with: python launch_dashboard.py
"""

import os
import sys
import subprocess
from pathlib import Path

def check_dependency(module_name, package_name=None):
    """Check if a module is installed."""
    if package_name is None:
        package_name = module_name
    
    try:
        __import__(module_name)
        return True, None
    except ImportError:
        return False, f"pip install {package_name}"

def main():
    print("="*70)
    print("🚀 Nifty 100 Financial Intelligence — Smart Dashboard Launcher")
    print("="*70)
    print()
    
    # Auto-switch to .venv if available and not currently active
    venv_py = Path('.venv/Scripts/python.exe')
    if venv_py.exists() and sys.executable.lower() != str(venv_py.resolve()).lower():
        print(f"🔄 Detected project virtual environment (.venv). Handing off execution...")
        result = subprocess.run([str(venv_py.resolve()), str(Path(__file__).resolve())] + sys.argv[1:])
        sys.exit(result.returncode)

    # Check Python version
    py_version = sys.version_info
    print(f"✓ Python Interpreter: {py_version.major}.{py_version.minor}.{py_version.micro} ({sys.executable})")
    
    if py_version.major < 3 or (py_version.major == 3 and py_version.minor < 8):
        print("❌ ERROR: Python 3.8+ required")
        sys.exit(1)
    
    # Check critical dependencies
    dependencies = [
        ('streamlit', 'streamlit'),
        ('plotly', 'plotly'),
        ('pandas', 'pandas'),
        ('reportlab', 'reportlab'),
        ('sklearn', 'scikit-learn'),
    ]
    
    missing = []
    print("\n📦 Checking platform dependencies...")
    for module, package in dependencies:
        installed, install_cmd = check_dependency(module, package)
        if installed:
            print(f"  ✓ {module}")
        else:
            print(f"  ✗ {module} - MISSING")
            missing.append(install_cmd)
    
    if missing:
        print("\n❌ Missing dependencies detected!")
        print("Installing missing packages...")
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install'] + [cmd.split()[-1] for cmd in missing], check=True)
            print("✓ Installation complete!")
        except Exception as e:
            print(f"❌ Auto-install failed: {e}. Please run pip install -r requirements.txt")
            sys.exit(1)
            
    # Check database
    print("\n📊 Verifying SQLite data warehouse...")
    db_path = Path('data/nifty100.db')
    if db_path.exists():
        size_mb = db_path.stat().st_size / (1024 * 1024)
        print(f"  ✓ Database verified: {db_path} ({size_mb:.1f} MB)")
    else:
        print(f"  ❌ Database missing at {db_path}. Please run ETL pipeline first.")
        sys.exit(1)
        
    print("\n🎨 Launching Streamlit Executive Dashboard...")
    print("  URL: http://localhost:8501")
    print("="*70)
    
    cmd = [
        sys.executable, '-m', 'streamlit', 'run',
        'src/dashboard/app.py',
        '--browser.gatherUsageStats=false'
    ]
    
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped gracefully.")


if __name__ == '__main__':
    main()
