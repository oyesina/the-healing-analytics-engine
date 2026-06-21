# Healing Analytics Engine 🚀

Harness the power of self-healing data infrastructure. This repository delivers an intelligent analytics engine developed in the Antigravity IDE and backed by Google Cloud serverless architecture. It features automated anomaly detection, real-time risk analysis, and programmatic workflows designed to ensure peak operational health.

---

## 📊 Anomaly Detection Pipeline

This project implements an end-to-end machine learning pipeline that simulates traffic, cleans and normalizes data, and uses an **Isolation Forest** model to detect system anomalies.

### Pipeline Workflow
1. **Simulation**: Generates `traffic_raw.csv` with 10,000 rows, inserting random nulls, mixed timestamp formats, and deliberate network/traffic outliers.
2. **Preprocessing & Cleaning**:
   - Standardizes messy timestamps into ISO-8601 UTC.
   - Cleans missing numerical values via linear interpolation and median imputation.
3. **Model Training**: Employs an Isolation Forest algorithm targeting the top **5% most extreme traffic anomalies** (contamination = 0.05).
4. **Export & Visualization**:
   - Generates an analytical summary report in `anomaly_report.md`.
   - Produces a high-resolution cluster visualization: `anomaly_clusters.png`.

---

## 📈 Visualizing the Anomaly Clusters

The pipeline generates the following visualization demonstrating how normal traffic compares to flagged anomalies across HTTP request volume and response times:

![Traffic Anomaly Detection Clusters](anomaly_clusters.png)

---

## ⚙️ Quick Start Guide

### Prerequisites
- Python `>=3.13`
- [uv](https://github.com/astral-sh/uv) (recommended) or `pip`

### Installation

Clone the repository and install the dependencies:
```bash
git clone https://github.com/oyesina/the-healing-analytics-engine.git
cd the-healing-analytics-engine
```

If using **uv** (recommended):
```bash
uv sync
```

Or using **pip** within a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r pyproject.toml
```

### Running the Pipeline

To run the pipeline and generate the latest reports/plots:
```bash
# If using uv
uv run main.py

# If using standard python
python main.py
```

---

## 📂 Output Artifacts
- **`traffic_raw.csv`**: The raw, messy simulated dataset.
- **`anomaly_report.md`**: Text summary with statistical comparison between normal and anomalous traffic.
- **`anomaly_clusters.png`**: High-quality scatter plot showing identified anomalies in red.
