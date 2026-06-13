import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# -----------------------------
# 1. Path setup
# -----------------------------
project_root = Path(__file__).resolve().parents[1]

input_path = project_root / "results" / "toy_water_quality_analysis_ready.csv"
figures_dir = project_root / "figures"
results_dir = project_root / "results"

figures_dir.mkdir(exist_ok=True)
results_dir.mkdir(exist_ok=True)

# -----------------------------
# 2. Read analysis-ready data
# -----------------------------
df = pd.read_csv(input_path)
df["date"] = pd.to_datetime(df["date"])

# -----------------------------
# 3. Sort by station and date
# -----------------------------
# Time-series data should be sorted before plotting to avoid misconnected lines.
df = df.sort_values(["station", "date"])

# -----------------------------
# 4. Plot nitrate time series
# -----------------------------
plt.figure(figsize=(10, 6))

for station, station_df in df.groupby("station"):
    plt.plot(
        station_df["date"],
        station_df["nitrate_mg_l_clean"],
        marker="o",
        linewidth=1.5,
        label=station
    )

plt.xlabel("Date")
plt.ylabel("Nitrate (mg/L)")
plt.title("Cleaned nitrate time series by monitoring station")
plt.legend(title="Station")
plt.xticks(rotation=45)
plt.tight_layout()

output_figure = figures_dir / "nitrate_timeseries_by_station.png"
plt.savefig(output_figure, dpi=300)
plt.close()

# -----------------------------
# 5. Calculate nitrate descriptive statistics by station
# -----------------------------
station_summary = (
    df.groupby("station")["nitrate_mg_l_clean"]
    .agg(["count", "mean", "median", "std", "min", "max"])
    .round(3)
    .reset_index()
)

station_summary.to_csv(
    results_dir / "nitrate_summary_by_station.csv",
    index=False
)

print("\n=== Nitrate summary by station ===")
print(station_summary)

print("\nFigure saved:")
print(output_figure)

print("\nTable saved:")
print(results_dir / "nitrate_summary_by_station.csv")
