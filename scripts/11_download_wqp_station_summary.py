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
# 2. WQP summary service query parameters
# -----------------------------
# Goal:
# Download a station/characteristic summary for nutrient-related monitoring
# records from Benton County, Arkansas over the most recent 5-year summary window.
#
# countycode = US:05:007
# US = United States
# 05 = Arkansas
# 007 = Benton County
#
# Note:
# This step downloads a summary table, not individual water-quality results.
# The summary helps identify stations and nutrient variables with enough data
# for a small public-data workflow example.
#
# Common WQP summaryYears values include 1, 5, and all.
# This demo uses 5 years to keep the downloaded snapshot small.

base_url = "https://www.waterqualitydata.us/data/summary/monitoringLocation/search"

params = {
    "countycode": "US:05:007",
    "characteristicType": "Nutrient",
    "mimeType": "csv",
    "zip": "no",
    "dataProfile": "periodOfRecord",
    "summaryYears": "5",
}

query_url = f"{base_url}?{urlencode(params)}"

raw_output_path = raw_dir / "wqp_benton_county_nutrient_station_summary_raw.csv"
processed_output_path = processed_dir / "wqp_benton_county_nutrient_station_summary_processed.csv"
preview_output_path = results_dir / "wqp_benton_county_station_summary_preview.csv"


# -----------------------------
# 3. Download data with curl
# -----------------------------
# Why use curl instead of requests?
# During development, requests encountered an SSL EOF issue on the local
# machine, while curl --http1.1 worked reliably. Calling curl from Python keeps
# the data retrieval command explicit and reproducible.
#
# --http1.1: avoid HTTP/2 or TLS compatibility issues in some environments
# -L: follow redirects
# --fail: fail on HTTP errors
# --retry 3: retry temporary network failures
# -o: write to the selected output file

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

print("\n=== WQP request URL ===")
print(query_url)

print("\n=== Downloading with curl ===")
subprocess.run(curl_command, check=True)


# -----------------------------
# 4. Read raw CSV with pandas
# -----------------------------
df = pd.read_csv(raw_output_path)

print("\n=== Raw data shape ===")
print(df.shape)

print("\n=== Column names ===")
print(df.columns.tolist())

print("\n=== Preview ===")
print(df.head())


# -----------------------------
# 5. Basic checks and light processing
# -----------------------------
# Retain stream monitoring locations when the expected column is present.
# If the column is absent, skip this filter to avoid failing on schema changes.

processed_df = df.copy()

if "ResolvedMonitoringLocationTypeName" in processed_df.columns:
    processed_df = processed_df[
        processed_df["ResolvedMonitoringLocationTypeName"] == "Stream"
    ].copy()

# Sort by ResultCount to make high-coverage station/characteristic combinations
# easy to inspect.
if "ResultCount" in processed_df.columns:
    processed_df = processed_df.sort_values("ResultCount", ascending=False)

processed_df.to_csv(processed_output_path, index=False)
processed_df.head(50).to_csv(preview_output_path, index=False)


# -----------------------------
# 6. Print candidate station/characteristic overview
# -----------------------------
print("\n=== Processed data shape ===")
print(processed_df.shape)

if {
    "MonitoringLocationIdentifier",
    "MonitoringLocationName",
    "CharacteristicName",
    "ResultCount",
    "ActivityCount",
    "YearSummarized",
}.issubset(processed_df.columns):

    candidate_summary = (
        processed_df[
            [
                "MonitoringLocationIdentifier",
                "MonitoringLocationName",
                "CharacteristicName",
                "YearSummarized",
                "ActivityCount",
                "ResultCount",
                "CountyName",
                "StateName",
                "MonitoringLocationLatitude",
                "MonitoringLocationLongitude",
            ]
        ]
        .head(20)
    )

    print("\n=== Top candidate station-characteristic records ===")
    print(candidate_summary.to_string(index=False))

else:
    print("\nExpected summary columns were not all found. Please inspect column names above.")


print("\nFiles saved:")
print(raw_output_path)
print(processed_output_path)
print(preview_output_path)
