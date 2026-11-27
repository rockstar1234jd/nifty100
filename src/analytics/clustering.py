"""
clustering.py
KMeans clustering to identify 5 company archetypes.

Features used:
- ROCE (%)
- D/E ratio
- Revenue CAGR 5yr (%)
- FCF CAGR 5yr (%)  
- OPM (%)

StandardScaler normalization, sector-median imputation for missing values.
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
REPORTS_DIR = Path('reports')

try:
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler
    import numpy as np
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    logger.warning("scikit-learn not installed. Clustering will use simplified logic.")


def get_clustering_data(conn: sqlite3.Connection) -> tuple:
    """
    Fetch latest year data for all companies with required features.
    Returns (company_ids, features_array, feature_names, sectors)
    """
    cursor = conn.cursor()
    
    # Get latest year financial ratios
    cursor.execute("""
        SELECT 
            fr.company_id,
            fr.return_on_capital_employed_pct as roce,
            fr.debt_to_equity as de,
            fr.revenue_cagr_5yr,
            fr.operating_profit_margin_pct as opm,
            fr.free_cash_flow_cr,
            s.broad_sector
        FROM financial_ratios fr
        LEFT JOIN sectors s ON fr.company_id = s.company_id
        WHERE fr.year = (SELECT MAX(year) FROM financial_ratios WHERE company_id = fr.company_id)
        ORDER BY fr.company_id
    """)
    
    rows = cursor.fetchall()
    
    company_ids = []
    features = []
    sectors = []
    
    for row in rows:
        company_id, roce, de, rev_cagr, opm, fcf, sector = row
        
        company_ids.append(company_id)
        features.append([
            roce if roce is not None else None,
            de if de is not None else None,
            rev_cagr if rev_cagr is not None else None,
            opm if opm is not None else None,
            fcf if fcf is not None else None,
        ])
        sectors.append(sector)
    
    feature_names = ['ROCE', 'D/E', 'Rev_CAGR_5yr', 'OPM', 'FCF']
    
    return company_ids, features, feature_names, sectors


def impute_missing_values(features: list, sectors: list, feature_names: list) -> list:
    """
    Impute missing values using sector medians.
    Falls back to overall median if sector has no data.
    """
    # Convert to numpy-like structure
    n_companies = len(features)
    n_features = len(feature_names)
    
    # Calculate sector medians
    sector_medians = defaultdict(lambda: [[] for _ in range(n_features)])
    
    for i, (feat_row, sector) in enumerate(zip(features, sectors)):
        for j, val in enumerate(feat_row):
            if val is not None:
                sector_medians[sector][j].append(val)
    
    # Compute medians
    sector_median_values = {}
    for sector, feat_lists in sector_medians.items():
        medians = []
        for feat_list in feat_lists:
            if feat_list:
                medians.append(sorted(feat_list)[len(feat_list)//2])  # Simple median
            else:
                medians.append(None)
        sector_median_values[sector] = medians
    
    # Overall medians as fallback
    overall_medians = []
    for j in range(n_features):
        all_vals = [features[i][j] for i in range(n_companies) if features[i][j] is not None]
        if all_vals:
            overall_medians.append(sorted(all_vals)[len(all_vals)//2])
        else:
            overall_medians.append(0.0)
    
    # Impute
    imputed_features = []
    for i, (feat_row, sector) in enumerate(zip(features, sectors)):
        imputed_row = []
        for j, val in enumerate(feat_row):
            if val is not None:
                imputed_row.append(float(val))
            else:
                # Try sector median
                if sector in sector_median_values and sector_median_values[sector][j] is not None:
                    imputed_row.append(float(sector_median_values[sector][j]))
                else:
                    imputed_row.append(float(overall_medians[j]))
        imputed_features.append(imputed_row)
    
    return imputed_features


def simple_standardize(features: list) -> list:
    """Simple standardization: (x - mean) / std"""
    n_features = len(features[0])
    n_samples = len(features)
    
    # Calculate means and stds
    means = []
    stds = []
    for j in range(n_features):
        vals = [features[i][j] for i in range(n_samples)]
        mean = sum(vals) / len(vals)
        variance = sum((x - mean)**2 for x in vals) / len(vals)
        std = variance ** 0.5
        means.append(mean)
        stds.append(std if std > 0 else 1.0)
    
    # Standardize
    standardized = []
    for i in range(n_samples):
        std_row = [(features[i][j] - means[j]) / stds[j] for j in range(n_features)]
        standardized.append(std_row)
    
    return standardized


def simple_kmeans(features: list, n_clusters: int = 5, random_state: int = 42) -> list:
    """
    Simple KMeans implementation for when sklearn is not available.
    """
    import random
    random.seed(random_state)
    
    n_samples = len(features)
    n_features = len(features[0])
    
    # Random initialization
    centroids = random.sample(features, n_clusters)
    
    # Iterate
    for iteration in range(100):
        # Assign clusters
        labels = []
        for feat in features:
            distances = []
            for centroid in centroids:
                dist = sum((feat[j] - centroid[j])**2 for j in range(n_features)) ** 0.5
                distances.append(dist)
            labels.append(distances.index(min(distances)))
        
        # Update centroids
        new_centroids = []
        for k in range(n_clusters):
            cluster_points = [features[i] for i in range(n_samples) if labels[i] == k]
            if cluster_points:
                centroid = [sum(p[j] for p in cluster_points) / len(cluster_points) for j in range(n_features)]
                new_centroids.append(centroid)
            else:
                new_centroids.append(centroids[k])  # Keep old centroid
        
        # Check convergence
        converged = True
        for k in range(n_clusters):
            for j in range(n_features):
                if abs(new_centroids[k][j] - centroids[k][j]) > 0.001:
                    converged = False
                    break
            if not converged:
                break
        
        centroids = new_centroids
        
        if converged:
            break
    
    # Calculate distances from centroids
    distances = []
    for i, feat in enumerate(features):
        centroid = centroids[labels[i]]
        dist = sum((feat[j] - centroid[j])**2 for j in range(n_features)) ** 0.5
        distances.append(dist)
    
    return labels, centroids, distances


def assign_cluster_names(labels: list, features: list, feature_names: list, company_ids: list) -> dict:
    """
    Assign descriptive names to clusters based on centroid characteristics.
    """
    n_clusters = max(labels) + 1
    
    # Calculate cluster profiles
    profiles = []
    for k in range(n_clusters):
        cluster_features = [features[i] for i in range(len(features)) if labels[i] == k]
        cluster_size = len(cluster_features)
        
        if cluster_size == 0:
            profiles.append(None)
            continue
        
        # Calculate means
        n_feat = len(feature_names)
        means = [sum(cf[j] for cf in cluster_features) / cluster_size for j in range(n_feat)]
        
        profiles.append({
            'size': cluster_size,
            'ROCE': means[0],
            'D/E': means[1],
            'Rev_CAGR': means[2],
            'OPM': means[3],
            'FCF': means[4],
        })
    
    # Assign names based on characteristics
    cluster_names = []
    for k, profile in enumerate(profiles):
        if profile is None:
            cluster_names.append(f"Cluster {k}")
            continue
        
        # Name based on dominant characteristics
        if profile['ROCE'] > 20 and profile['D/E'] < 0.5 and profile['OPM'] > 20:
            name = "Quality Leaders"
        elif profile['Rev_CAGR'] > 15 and profile['D/E'] < 1.0:
            name = "Growth Champions"
        elif profile['D/E'] > 2.0 or profile['ROCE'] < 10:
            name = "Value/Turnaround"
        elif profile['FCF'] > 5000 and profile['D/E'] < 1.0:
            name = "Cash Generators"
        else:
            name = "Steady Performers"
        
        # Ensure unique names
        base_name = name
        counter = 1
        while name in cluster_names:
            name = f"{base_name} {counter}"
            counter += 1
        
        cluster_names.append(name)
    
    return {k: cluster_names[k] for k in range(n_clusters)}


def run_clustering():
    """Main clustering function."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    
    # Load data
    company_ids, features, feature_names, sectors = get_clustering_data(conn)
    conn.close()
    
    logger.info(f"Loaded data for {len(company_ids)} companies")
    
    # Impute missing values
    features_imputed = impute_missing_values(features, sectors, feature_names)
    
    # Standardize
    features_scaled = simple_standardize(features_imputed)
    
    # Clustering
    if SKLEARN_AVAILABLE:
        from sklearn.cluster import KMeans
        kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
        labels = kmeans.fit_predict(features_scaled)
        centroids = kmeans.cluster_centers_
        distances = [min([sum((features_scaled[i][j] - centroids[k][j])**2 for j in range(len(feature_names)))**0.5 
                         for k in range(5)]) for i in range(len(features_scaled))]
    else:
        labels, centroids, distances = simple_kmeans(features_scaled, n_clusters=5, random_state=42)
    
    # Assign names
    cluster_names_dict = assign_cluster_names(labels, features_imputed, feature_names, company_ids)
    
    # Save results
    output_file = OUTPUT_DIR / 'cluster_labels.csv'
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['company_id', 'cluster_id', 'cluster_name', 'distance_from_centroid']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for i, company_id in enumerate(company_ids):
            writer.writerow({
                'company_id': company_id,
                'cluster_id': labels[i],
                'cluster_name': cluster_names_dict[labels[i]],
                'distance_from_centroid': round(distances[i], 3),
            })
    
    logger.info(f"Saved cluster labels to {output_file}")
    
    # Print summary
    print(f"\n✅ Clustering Analysis Complete")
    print(f"   Companies clustered: {len(company_ids)}")
    print(f"   Number of clusters: 5")
    print(f"\n📊 Cluster Distribution:")
    
    for k in range(5):
        count = sum(1 for l in labels if l == k)
        print(f"   {cluster_names_dict[k]}: {count} companies")
    
    print(f"\n📁 Output: output/cluster_labels.csv")
    
    return labels, cluster_names_dict


if __name__ == '__main__':
    run_clustering()
