import os
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def simulate_data(filepath):
    np.random.seed(42)
    n_rows = 10000
    
    # Base datetime index
    base_dates = pd.date_range(start="2026-06-01", periods=n_rows, freq="min")
    
    # Generate clean/normal values
    http_requests = np.random.normal(loc=500, scale=100, size=n_rows).astype(float)
    response_time_ms = np.random.normal(loc=150, scale=30, size=n_rows).astype(float)
    error_rate = np.random.beta(a=1, b=20, size=n_rows) * 100
    
    # Inject nulls (~2% of rows)
    requests_null_idx = np.random.choice(n_rows, size=200, replace=False)
    http_requests[requests_null_idx] = np.nan
    
    rt_null_idx = np.random.choice(n_rows, size=200, replace=False)
    response_time_ms[rt_null_idx] = np.nan
    
    # Inject deliberate numerical outliers
    outlier_idx = np.random.choice(n_rows, size=200, replace=False)
    # Spikes in http_requests and response_time
    http_requests[outlier_idx[:100]] = np.random.uniform(1500, 3000, size=100)
    response_time_ms[outlier_idx[:100]] = np.random.uniform(1000, 5000, size=100)
    # Large error rates
    error_rate[outlier_idx[100:]] = np.random.uniform(50, 100, size=100)
    
    # Create timestamps list with messy formatting
    timestamps = []
    for i, dt in enumerate(base_dates):
        r = np.random.random()
        if r < 0.01:
            timestamps.append(np.nan)
        elif r < 0.05:
            timestamps.append(dt.strftime("%d/%m/%Y %H:%M:%S"))
        elif r < 0.10:
            timestamps.append(dt.strftime("%Y.%m.%d %H:%M:%S"))
        elif r < 0.12:
            timestamps.append("INVALID_TIMESTAMP")
        else:
            timestamps.append(dt.isoformat())
            
    df = pd.DataFrame({
        "timestamp": timestamps,
        "http_requests": http_requests,
        "response_time_ms": response_time_ms,
        "error_rate": error_rate
    })
    
    df.to_csv(filepath, index=False)
    print(f"Simulated messy dataset with {n_rows} rows saved to {filepath}")

def clean_data(df):
    print("Cleaning dataset...")
    # Enforce datetime formatting, coercing bad/messy values
    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce', utc=True)
    
    # Drop rows without valid timestamps
    df = df.dropna(subset=['timestamp']).copy()
    
    # Handle missing values in numerical columns
    df['http_requests'] = df['http_requests'].interpolate(method='linear')
    df['response_time_ms'] = df['response_time_ms'].interpolate(method='linear')
    df['error_rate'] = df['error_rate'].fillna(df['error_rate'].median())
    
    # Ensure remaining NaNs (boundaries) are filled
    df['http_requests'] = df['http_requests'].fillna(df['http_requests'].median())
    df['response_time_ms'] = df['response_time_ms'].fillna(df['response_time_ms'].median())
    
    return df

def train_isolation_forest(df):
    print("Training Isolation Forest...")
    features = ['http_requests', 'response_time_ms', 'error_rate']
    X = df[features]
    
    # Train Isolation Forest targeting top 5% anomalies
    model = IsolationForest(contamination=0.05, random_state=42)
    df['anomaly_label'] = model.fit_predict(X)
    df['is_anomaly'] = (df['anomaly_label'] == -1).astype(int)
    
    return df, model

def generate_report_and_visualization(df, report_path, image_path):
    print("Generating report and visualization...")
    total_records = len(df)
    anomaly_count = df['is_anomaly'].sum()
    normal_count = total_records - anomaly_count
    
    stats = df.groupby('is_anomaly')[['http_requests', 'response_time_ms', 'error_rate']].mean()
    
    report_content = f"""# Anomaly Detection Report

## Overview
This report summarizes the performance and findings of the Isolation Forest anomaly detection model.
The model was configured to target the top 5% most extreme traffic anomalies.

## Summary Statistics
- **Total records parsed & cleaned**: {total_records:,}
- **Normal records**: {normal_count:,} ({normal_count/total_records*100:.2f}%)
- **Flagged anomalies**: {anomaly_count:,} ({anomaly_count/total_records*100:.2f}%)

## Comparison of Averages
| Metric | Normal Traffic | Flagged Anomalies |
| --- | --- | --- |
| Average HTTP Requests | {stats.loc[0, 'http_requests']:.2f} | {stats.loc[1, 'http_requests']:.2f} |
| Average Response Time (ms) | {stats.loc[0, 'response_time_ms']:.2f} | {stats.loc[1, 'response_time_ms']:.2f} |
| Average Error Rate (%) | {stats.loc[0, 'error_rate']:.2f} | {stats.loc[1, 'error_rate']:.2f} |

## Model Details
- **Algorithm**: Isolation Forest
- **Contamination**: 5%
- **Feature Set**: HTTP Requests, Response Time (ms), Error Rate (%)
"""
    
    with open(report_path, 'w') as f:
        f.write(report_content)
        
    print(f"Anomaly report saved to {report_path}")
    
    # Plotting
    plt.figure(figsize=(10, 6))
    
    normal_df = df[df['is_anomaly'] == 0]
    plt.scatter(normal_df['http_requests'], normal_df['response_time_ms'], 
                c='#3498db', label='Normal', alpha=0.6, edgecolors='none', s=15)
    
    anomaly_df = df[df['is_anomaly'] == 1]
    plt.scatter(anomaly_df['http_requests'], anomaly_df['response_time_ms'], 
                c='#e74c3c', label='Anomaly', alpha=0.9, edgecolors='black', s=35)
    
    plt.title('Traffic Anomaly Detection Clusters (Isolation Forest)', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('HTTP Requests / sec', fontsize=12)
    plt.ylabel('Response Time (ms)', fontsize=12)
    plt.legend(loc='upper right')
    plt.grid(True, linestyle='--', alpha=0.5)
    
    plt.tight_layout()
    plt.savefig(image_path, dpi=300)
    plt.close()
    print(f"Anomaly visualization saved to {image_path}")

def main():
    raw_csv_path = "traffic_raw.csv"
    report_path = "anomaly_report.md"
    image_path = "anomaly_clusters.png"
    
    if not os.path.exists(raw_csv_path):
        simulate_data(raw_csv_path)
    else:
        print(f"Found existing raw data file: {raw_csv_path}")
        
    df_raw = pd.read_csv(raw_csv_path)
    df_cleaned = clean_data(df_raw)
    df_analyzed, model = train_isolation_forest(df_cleaned)
    generate_report_and_visualization(df_analyzed, report_path, image_path)
    print("Pipeline run completed successfully!")

if __name__ == "__main__":
    main()
