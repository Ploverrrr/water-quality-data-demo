import subprocess
from pathlib import Path
from urllib.parse import urlencode

import pandas as pd


# -----------------------------
# 1. Path setup
# -----------------------------
project_root = Path(__file__).resolve().parents[1]

raw_dir = project_root / "data" / "raw"
processed_dir = project_root / "data" / "processed"
results_dir = project_root / "results"

raw_dir.mkdir(parents=True, exist_ok=True)
processed_dir.mkdir(parents=True, exist_ok=True)
results_dir.mkdir(exist_ok=True)


# -----------------------------
# 2. WQP Result/search query parameters
# -----------------------------
# Goal:
# Download nutrient result data for monitoring station USGS-07191160.
#
# Note:
# - This step downloads individual water-quality result records, not a summary.
# - The WQP API accepts repeated characteristicName parameters.
# - A list of parameter tuples keeps those repeated values separate in urlencode.
#
# Station:
# USGS-07191160 = Spavinaw Creek near Maysville, AR

base_url = "https://www.waterqualitydata.us/data/Result/search"

params = [
    ("siteid", "USGS-07191160"),
    ("characteristicName", "Nitrate"),
    ("characteristicName", "Orthophosphate"),
    ("characteristicName", "Ammonia and ammonium"),
    ("mimeType", "csv"),
    ("zip", "no"),
]

query_url = f"{base_url}?{urlencode(params)}"

raw_output_path = raw_dir / "wqp_usgs_07191160_nutrient_results_raw.csv"
preview_output_path = results_dir / "wqp_usgs_07191160_nutrient_results_preview.csv"
column_summary_output_path = results_dir / "wqp_result_column_summary.csv"


# -----------------------------
# 3. Download data with curl
# -----------------------------
curl_command = [
    "curl",
    "--http1.1",
    "-L",
    "--fail",
    "--retry",
    "3",
    "--connect-timeout",
    "30",
    "-o",
    str(raw_output_path),
    query_url,
]

print("\n=== WQP Result request URL ===")
print(query_url)

print("\n=== Downloading WQP result data with curl ===")
subprocess.run(curl_command, check=True)


# -----------------------------
# 4. Read raw result data
# -----------------------------
df = pd.read_csv(raw_output_path, low_memory=False)

print("\n=== Raw result data shape ===")
print(df.shape)

print("\n=== Column names ===")
print(df.columns.tolist())

print("\n=== Preview ===")
print(df.head())


# -----------------------------
# 5. Save preview and column summary
# -----------------------------
df.head(50).to_csv(preview_output_path, index=False)

column_summary = pd.DataFrame({
    "column_name": df.columns,
    "dtype": [df[col].dtype for col in df.columns],
    "missing_count": [df[col].isna().sum() for col in df.columns],
    "missing_percent": [(df[col].isna().sum() / len(df) * 100).round(2) for col in df.columns],
})

column_summary.to_csv(column_summary_output_path, index=False)


# -----------------------------
# 6. Print key field overview
# -----------------------------
key_columns = [
    "MonitoringLocationIdentifier",
    "MonitoringLocationName",
    "ActivityStartDate",
    "CharacteristicName",
    "ResultMeasureValue",
    "ResultMeasure/MeasureUnitCode",
    "ResultStatusIdentifier",
    "ResultSampleFractionText",
    "ResultDetectionConditionText",
]

available_key_columns = [col for col in key_columns if col in df.columns]

print("\n=== Key columns preview ===")
print(df[available_key_columns].head(20).to_string(index=False))

print("\n=== Characteristic counts ===")
if "CharacteristicName" in df.columns:
    print(df["CharacteristicName"].value_counts())

print("\n=== Unit counts ===")
if "ResultMeasure/MeasureUnitCode" in df.columns:
    print(df["ResultMeasure/MeasureUnitCode"].value_counts(dropna=False))

print("\nFiles saved:")
print(raw_output_path)
print(preview_output_path)
print(column_summary_output_path)
