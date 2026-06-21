# Anomaly Detection Report

## Overview
This report summarizes the performance and findings of the Isolation Forest anomaly detection model.
The model was configured to target the top 5% most extreme traffic anomalies.

## Summary Statistics
- **Total records parsed & cleaned**: 8,790
- **Normal records**: 8,350 (94.99%)
- **Flagged anomalies**: 440 (5.01%)

## Comparison of Averages
| Metric | Normal Traffic | Flagged Anomalies |
| --- | --- | --- |
| Average HTTP Requests | 501.11 | 864.33 |
| Average Response Time (ms) | 151.12 | 756.41 |
| Average Error Rate (%) | 4.52 | 23.26 |

## Model Details
- **Algorithm**: Isolation Forest
- **Contamination**: 5%
- **Feature Set**: HTTP Requests, Response Time (ms), Error Rate (%)
