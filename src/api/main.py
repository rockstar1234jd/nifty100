"""
main.py
FastAPI application for Nifty 100 Financial Intelligence Platform.

Provides REST API access to all analytics, screener, and company data.
"""

import os
import sqlite3
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, List

try:
    from fastapi import FastAPI, HTTPException, Query
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import JSONResponse
    from pydantic import BaseModel
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False
    print("⚠️  FastAPI not installed. Install with: pip install fastapi uvicorn")
    print("   This is a placeholder API documentation.")

DB_PATH = os.getenv('DB_PATH', 'data/nifty100.db')

# Pydantic models (even if FastAPI not available, for documentation)
class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str
    database: dict

class CompanyInfo(BaseModel):
    id: str
    name: str
    sector: Optional[str]
    sub_sector: Optional[str]

class FinancialRatio(BaseModel):
    company_id: str
    year: str
    roce: Optional[float]
    npm: Optional[float]
    de: Optional[float]
    revenue_cagr_5yr: Optional[float]
    quality_score: Optional[float]


if FASTAPI_AVAILABLE:
    # Create FastAPI app
    app = FastAPI(
        title="Nifty 100 Financial Intelligence API",
        description="REST API for financial analytics, screening, and company data",
        version="1.0.0"
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Request logging middleware
    @app.middleware("http")
    async def log_requests(request, call_next):
        start_time = time.time()
        response = await call_next(request)
        duration = time.time() - start_time
        print(f"{request.method} {request.url.path} - {response.status_code} - {duration:.3f}s")
        return response
    
    # Helper function to get DB connection
    def get_db():
        return sqlite3.connect(DB_PATH)
    
    # ═══════════════════════════════════════════════════════════════════
    # ENDPOINTS
    # ═══════════════════════════════════════════════════════════════════
    
    @app.get("/", tags=["Root"])
    def read_root():
        """API root endpoint."""
        return {
            "message": "Nifty 100 Financial Intelligence API",
            "version": "1.0.0",
            "docs": "/docs",
            "endpoints": {
                "health": "/api/v1/health",
                "companies": "/api/v1/companies",
                "screener": "/api/v1/screener",
                "sectors": "/api/v1/sectors",
                "statistics": "/api/v1/portfolio/stats"
            }
        }
    
    @app.get("/api/v1/health", response_model=HealthResponse, tags=["Health"])
    def health_check():
        """
        Health check endpoint.
        Returns API status, database row counts, and system info.
        """
        conn = get_db()
        cursor = conn.cursor()
        
        # Get row counts
        tables = ['companies', 'financial_ratios', 'profitandloss', 'balancesheet', 'cashflow']
        row_counts = {}
        for table in tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                row_counts[table] = cursor.fetchone()[0]
            except:
                row_counts[table] = 0
        
        conn.close()
        
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "version": "1.0.0",
            "database": {
                "path": DB_PATH,
                "tables": row_counts
            }
        }
    
    @app.get("/api/v1/companies", tags=["Companies"])
    def list_companies(
        sector: Optional[str] = Query(None, description="Filter by sector"),
        search: Optional[str] = Query(None, description="Search by company name")
    ):
        """
        List all companies with optional filtering.
        """
        conn = get_db()
        cursor = conn.cursor()
        
        query = """
            SELECT c.id, c.company_name, s.broad_sector, s.sub_sector
            FROM companies c
            LEFT JOIN sectors s ON c.id = s.company_id
            WHERE 1=1
        """
        params = []
        
        if sector:
            query += " AND s.broad_sector = ?"
            params.append(sector)
        
        if search:
            query += " AND c.company_name LIKE ?"
            params.append(f"%{search}%")
        
        query += " ORDER BY c.company_name"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return {
            "count": len(rows),
            "companies": [
                {
                    "id": row[0],
                    "name": row[1],
                    "sector": row[2],
                    "sub_sector": row[3]
                }
                for row in rows
            ]
        }
    
    @app.get("/api/v1/companies/{ticker}", tags=["Companies"])
    def get_company(ticker: str):
        """
        Get detailed information for a specific company.
        """
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT c.id, c.company_name, s.broad_sector, s.sub_sector, c.about_company
            FROM companies c
            LEFT JOIN sectors s ON c.id = s.company_id
            WHERE c.id = ?
        """, (ticker,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            raise HTTPException(status_code=404, detail=f"Company {ticker} not found")
        
        return {
            "id": row[0],
            "name": row[1],
            "sector": row[2],
            "sub_sector": row[3],
            "description": row[4]
        }
    
    @app.get("/api/v1/companies/{ticker}/ratios", tags=["Companies"])
    def get_company_ratios(
        ticker: str,
        from_year: Optional[str] = Query(None),
        to_year: Optional[str] = Query(None)
    ):
        """
        Get financial ratios for a company.
        """
        conn = get_db()
        cursor = conn.cursor()
        
        query = """
            SELECT year, return_on_capital_employed_pct, net_profit_margin_pct,
                   debt_to_equity, revenue_cagr_5yr, composite_quality_score
            FROM financial_ratios
            WHERE company_id = ?
        """
        params = [ticker]
        
        if from_year:
            query += " AND year >= ?"
            params.append(from_year)
        
        if to_year:
            query += " AND year <= ?"
            params.append(to_year)
        
        query += " ORDER BY year"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        if not rows:
            raise HTTPException(status_code=404, detail=f"No ratio data found for {ticker}")
        
        return {
            "company_id": ticker,
            "count": len(rows),
            "ratios": [
                {
                    "year": row[0],
                    "roce": row[1],
                    "npm": row[2],
                    "de": row[3],
                    "revenue_cagr_5yr": row[4],
                    "quality_score": row[5]
                }
                for row in rows
            ]
        }
    
    @app.get("/api/v1/screener", tags=["Screener"])
    def screen_companies(
        min_roce: Optional[float] = Query(None),
        max_de: Optional[float] = Query(None),
        min_revenue_cagr: Optional[float] = Query(None),
        min_quality_score: Optional[float] = Query(None)
    ):
        """
        Screen companies based on financial criteria.
        """
        conn = get_db()
        cursor = conn.cursor()
        
        query = """
            SELECT fr.company_id, c.company_name, fr.return_on_capital_employed_pct,
                   fr.debt_to_equity, fr.revenue_cagr_5yr, fr.composite_quality_score
            FROM financial_ratios fr
            JOIN companies c ON fr.company_id = c.id
            WHERE fr.year = (SELECT MAX(year) FROM financial_ratios WHERE company_id = fr.company_id)
        """
        params = []
        
        if min_roce is not None:
            query += " AND fr.return_on_capital_employed_pct >= ?"
            params.append(min_roce)
        
        if max_de is not None:
            query += " AND fr.debt_to_equity <= ?"
            params.append(max_de)
        
        if min_revenue_cagr is not None:
            query += " AND fr.revenue_cagr_5yr >= ?"
            params.append(min_revenue_cagr)
        
        if min_quality_score is not None:
            query += " AND fr.composite_quality_score >= ?"
            params.append(min_quality_score)
        
        query += " ORDER BY fr.composite_quality_score DESC"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return {
            "count": len(rows),
            "filters": {
                "min_roce": min_roce,
                "max_de": max_de,
                "min_revenue_cagr": min_revenue_cagr,
                "min_quality_score": min_quality_score
            },
            "results": [
                {
                    "company_id": row[0],
                    "name": row[1],
                    "roce": row[2],
                    "de": row[3],
                    "revenue_cagr_5yr": row[4],
                    "quality_score": row[5]
                }
                for row in rows
            ]
        }
    
    @app.get("/api/v1/sectors", tags=["Sectors"])
    def list_sectors():
        """
        List all sectors with company counts.
        """
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT broad_sector, COUNT(*) as count
            FROM sectors
            WHERE broad_sector IS NOT NULL
            GROUP BY broad_sector
            ORDER BY count DESC
        """)
        
        rows = cursor.fetchall()
        conn.close()
        
        return {
            "count": len(rows),
            "sectors": [
                {"sector": row[0], "companies": row[1]}
                for row in rows
            ]
        }
    
    @app.get("/api/v1/portfolio/stats", tags=["Portfolio"])
    def get_portfolio_stats():
        """
        Get portfolio-level statistics (percentiles, mean, std).
        """
        from pathlib import Path
        import csv
        
        stats_file = Path('output/portfolio_stats.csv')
        if not stats_file.exists():
            raise HTTPException(status_code=404, detail="Portfolio stats not generated. Run src/analytics/portfolio_stats.py first.")
        
        with open(stats_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            stats = list(reader)
        
        return {
            "count": len(stats),
            "statistics": stats
        }

else:
    # Placeholder if FastAPI not available
    print("\n" + "="*70)
    print("FastAPI Implementation Ready")
    print("="*70)
    print("\nTo install FastAPI and run the API:")
    print("  pip install fastapi uvicorn")
    print("  uvicorn src.api.main:app --reload")
    print("\nAPI will be available at:")
    print("  http://localhost:8000")
    print("  http://localhost:8000/docs  (Interactive API documentation)")
    print("\nEndpoints:")
    print("  GET /api/v1/health")
    print("  GET /api/v1/companies")
    print("  GET /api/v1/companies/{ticker}")
    print("  GET /api/v1/companies/{ticker}/ratios")
    print("  GET /api/v1/screener")
    print("  GET /api/v1/sectors")
    print("  GET /api/v1/portfolio/stats")
    print("="*70 + "\n")
