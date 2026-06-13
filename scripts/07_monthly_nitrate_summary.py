import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# -----------------------------
# 1. Path setup
# -----------------------------
project_root = Path(__file__).resolve().parents[1]

input_path = project_root / "results" / "toy_water_quality_analysis_ready.csv"
results_dir = project_root / "results"
figures_dir = project_root / "figures"

# -----------------------------
# 2. Read data
# -----------------------------
df = pd.read_csv(input_path)
df["date"] = pd.to_datetime(df["date"])

# -----------------------------
# 3. Summarize nitrate by station and month
# -----------------------------
# pd.Grouper groups records by the date column.
# freq="ME" means month end, which creates monthly summaries.
monthly_summary = (
    df.groupby(
        [
            "station",
            pd.Grouper(key="date", freq="ME")
        ]
    )["nitrate_mg_l_clean"]
    .agg(
        sample_count="count",
        mean_nitrate="mean",
        median_nitrate="median",
        min_nitrate="min",
        max_nitrate="max"
    )
    .round(3)
    .reset_index()
)

monthly_summary.to_csv(
    results_dir / "monthly_nitrate_summary_by_station.csv",
    index=False
)

print("\n=== Monthly nitrate summary by station ===")
print(monthly_summary)

# -----------------------------
# 4. Plot monthly mean time series
# -----------------------------
plt.figure(figsize=(10, 6))

for station, station_df in monthly_summary.groupby("station"):
    plt.plot(
        station_df["date"],
        station_df["mean_nitrate"],
        marker="o",
        linewidth=2,
        label=station
    )

plt.xlabel("Month")
plt.ylabel("Monthly mean nitrate (mg/L)")
plt.title("Monthly mean nitrate by monitoring station")
plt.legend(title="Station")
plt.xticks(rotation=45)
plt.tight_layout()

output_figure = figures_dir / "monthly_mean_nitrate_by_station.png"
plt.savefig(output_figure, dpi=300)
plt.close()

print("\nFigure saved:")
print(output_figure)
