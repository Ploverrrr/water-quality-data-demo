import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# -----------------------------
# 1. Path setup
# -----------------------------
project_root = Path(__file__).resolve().parents[1]

input_path = project_root / "results" / "toy_water_quality_analysis_ready.csv"
figures_dir = project_root / "figures"
results_dir = project_root / "results"

# -----------------------------
# 2. Read data
# -----------------------------
df = pd.read_csv(input_path)
df["date"] = pd.to_datetime(df["date"])

# Retain only records with valid cleaned nitrate values.
plot_df = df.dropna(subset=["nitrate_mg_l_clean"]).copy()

# Use a fixed station order for consistent plotting.
station_order = ["Upstream", "Midstream", "Downstream"]
plot_data = [
    plot_df.loc[plot_df["station"] == station, "nitrate_mg_l_clean"]
    for station in station_order
]

# -----------------------------
# 3. Plot boxplot with jittered points
# -----------------------------
plt.figure(figsize=(8, 6))

plt.boxplot(
    plot_data,
    tick_labels=station_order,
    showmeans=True
)

np.random.seed(42)

# Add jittered points so individual observations remain visible.
# This is more transparent than a boxplot alone because it shows sample
# counts and the observed distribution.
for i, station in enumerate(station_order, start=1):
    y = plot_df.loc[plot_df["station"] == station, "nitrate_mg_l_clean"]
    x = np.random.normal(loc=i, scale=0.04, size=len(y))
    plt.scatter(x, y, alpha=0.6, s=25)

plt.xlabel("Monitoring station")
plt.ylabel("Nitrate (mg/L)")
plt.title("Station comparison of cleaned nitrate concentrations")
plt.tight_layout()

output_figure = figures_dir / "nitrate_station_comparison_boxplot.png"
plt.savefig(output_figure, dpi=300)
plt.close()

# -----------------------------
# 4. Save station summary table
# -----------------------------
station_summary = (
    plot_df.groupby("station")["nitrate_mg_l_clean"]
    .agg(
        sample_count="count",
        mean="mean",
        median="median",
        std="std",
        min="min",
        max="max"
    )
    .round(3)
    .reindex(station_order)
    .reset_index()
)

station_summary.to_csv(
    results_dir / "nitrate_station_comparison_summary.csv",
    index=False
)

print("\n=== Station comparison summary ===")
print(station_summary)

print("\nFigure saved:")
print(output_figure)
