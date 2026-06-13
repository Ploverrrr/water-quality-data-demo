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

# Retain only records with valid temperature and dissolved oxygen values.
analysis_df = df.dropna(
    subset=["temperature_c_clean", "dissolved_oxygen_mg_l_clean"]
).copy()

# -----------------------------
# 3. Calculate temperature and dissolved oxygen correlations
# -----------------------------
correlation_records = []

for station, station_df in analysis_df.groupby("station"):
    x = station_df["temperature_c_clean"]
    y = station_df["dissolved_oxygen_mg_l_clean"]

    slope, intercept = np.polyfit(x, y, deg=1)

    correlation_records.append({
        "station": station,
        "pearson_temp_do": x.corr(y, method="pearson"),
        "spearman_temp_do": x.corr(y, method="spearman"),
        "slope_mg_l_do_per_c": slope,
        "intercept": intercept,
        "sample_count": len(station_df)
    })

correlation_summary = pd.DataFrame(correlation_records).round(3)

correlation_summary.to_csv(
    results_dir / "temperature_do_correlation_by_station.csv",
    index=False
)

print("\n=== Temperature vs dissolved oxygen correlation by station ===")
print(correlation_summary)

# -----------------------------
# 4. Plot scatter plot with trend line
# -----------------------------
plt.figure(figsize=(8, 6))

for station, station_df in analysis_df.groupby("station"):
    x = station_df["temperature_c_clean"]
    y = station_df["dissolved_oxygen_mg_l_clean"]

    plt.scatter(
        x,
        y,
        alpha=0.7,
        label=station
    )

    # Simple linear trend line for exploratory visualization only.
    slope, intercept = np.polyfit(x, y, deg=1)
    x_line = np.linspace(x.min(), x.max(), 100)
    y_line = slope * x_line + intercept

    plt.plot(
        x_line,
        y_line,
        linewidth=1.5
    )

plt.xlabel("Temperature (°C)")
plt.ylabel("Dissolved oxygen (mg/L)")
plt.title("Relationship between temperature and dissolved oxygen")
plt.legend(title="Station")
plt.tight_layout()

output_figure = figures_dir / "temperature_vs_dissolved_oxygen_by_station.png"
plt.savefig(output_figure, dpi=300)
plt.close()

print("\nFigure saved:")
print(output_figure)
