import pandas as pd
from pathlib import Path

# -----------------------------
# 1. Define paths
# -----------------------------
project_root = Path(__file__).resolve().parents[1]
data_path = project_root / "data" / "toy_water_quality.csv"
results_dir = project_root / "results"
results_dir.mkdir(exist_ok=True)

# -----------------------------
# 2. Read data
# -----------------------------
df = pd.read_csv(data_path)

print("\n=== Basic preview ===")
print(df.head())

print("\n=== Shape: rows and columns ===")
print(df.shape)

print("\n=== Column names ===")
print(df.columns.tolist())

print("\n=== Data types before datetime conversion ===")
print(df.dtypes)

# -----------------------------
# 3. Convert date column
# -----------------------------
df["date"] = pd.to_datetime(df["date"])

print("\n=== Data types after datetime conversion ===")
print(df.dtypes)

# -----------------------------
# 4. Check missing values
# -----------------------------
missing_summary = df.isna().sum().reset_index()
missing_summary.columns = ["variable", "missing_count"]
missing_summary["missing_percent"] = (
    missing_summary["missing_count"] / len(df) * 100
).round(2)

print("\n=== Missing value summary ===")
print(missing_summary)

# -----------------------------
# 5. Summary statistics for numeric columns
# -----------------------------
numeric_cols = df.select_dtypes(include="number").columns
numeric_summary = df[numeric_cols].describe().T

print("\n=== Numeric summary ===")
print(numeric_summary)

print("\n=== Numeric columns included in summary ===")
print(numeric_cols.tolist())

# -----------------------------
# 6. Sample count by station
# -----------------------------
station_counts = df.groupby("station").size().reset_index(name="sample_count")

print("\n=== Sample count by station ===")
print(station_counts)

# -----------------------------
# 7. Date range by station
# -----------------------------
date_range = (
    df.groupby("station")["date"]
    .agg(["min", "max"])
    .reset_index()
)

print("\n=== Date range by station ===")
print(date_range)

# -----------------------------
# 8. Save inspection outputs
# -----------------------------
missing_summary.to_csv(results_dir / "missing_value_summary.csv", index=False)
numeric_summary.to_csv(results_dir / "numeric_summary.csv")
station_counts.to_csv(results_dir / "station_sample_counts.csv", index=False)
date_range.to_csv(results_dir / "station_date_range.csv", index=False)

print("\nInspection results saved to results/")