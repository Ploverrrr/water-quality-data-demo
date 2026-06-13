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
analysis_df = df.dropna(subset=["nitrate_mg_l_clean"]).copy()

# -----------------------------
# 3. Calculate correlations
# -----------------------------
# Pearson emphasizes linear relationships.
# Spearman emphasizes monotonic relationships and is more robust to skewed
# distributions and extreme values.
correlation_records = []

for station, station_df in analysis_df.groupby("station"):
    correlation_records.append({
        "station": station,
        "pearson_flow_nitrate": station_df["flow_m3_s_clean"].corr(
            station_df["nitrate_mg_l_clean"],
            method="pearson"
        ),
        "spearman_flow_nitrate": station_df["flow_m3_s_clean"].corr(
            station_df["nitrate_mg_l_clean"],
            method="spearman"
        ),
        "pearson_rainfall_nitrate": station_df["rainfall_mm_clean"].corr(
            station_df["nitrate_mg_l_clean"],
            method="pearson"
        ),
        "spearman_rainfall_nitrate": station_df["rainfall_mm_clean"].corr(
            station_df["nitrate_mg_l_clean"],
            method="spearman"
        ),
        "sample_count": len(station_df)
    })

correlation_summary = pd.DataFrame(correlation_records).round(3)

correlation_summary.to_csv(
    results_dir / "flow_rainfall_nitrate_correlation_by_station.csv",
    index=False
)

print("\n=== Flow / rainfall vs nitrate correlation by station ===")
print(correlation_summary)

# -----------------------------
# 4. Plot flow vs nitrate scatter plot with trend line
# -----------------------------
plt.figure(figsize=(8, 6))

for station, station_df in analysis_df.groupby("station"):
    plt.scatter(
        station_df["flow_m3_s_clean"],
        station_df["nitrate_mg_l_clean"],
        alpha=0.7,
        label=station
    )

    # Simple linear trend line for visualization only; this does not imply causality.
    x = station_df["flow_m3_s_clean"]
    y = station_df["nitrate_mg_l_clean"]

    slope, intercept = np.polyfit(x, y, deg=1)
    x_line = np.linspace(x.min(), x.max(), 100)
    y_line = slope * x_line + intercept

    plt.plot(
        x_line,
        y_line,
        linewidth=1.5
    )

plt.xlabel("Flow (m³/s)")
plt.ylabel("Nitrate (mg/L)")
plt.title("Relationship between flow and nitrate by station")
plt.legend(title="Station")
plt.tight_layout()

flow_figure = figures_dir / "flow_vs_nitrate_by_station.png"
plt.savefig(flow_figure, dpi=300)
plt.close()

# -----------------------------
# 5. Plot rainfall vs nitrate scatter plot with trend line
# -----------------------------
plt.figure(figsize=(8, 6))

for station, station_df in analysis_df.groupby("station"):
    plt.scatter(
        station_df["rainfall_mm_clean"],
        station_df["nitrate_mg_l_clean"],
        alpha=0.7,
        label=station
    )

    # Simple linear trend line for visualization only; this does not imply causality.
    x = station_df["rainfall_mm_clean"]
    y = station_df["nitrate_mg_l_clean"]

    slope, intercept = np.polyfit(x, y, deg=1)
    x_line = np.linspace(x.min(), x.max(), 100)
    y_line = slope * x_line + intercept

    plt.plot(
        x_line,
        y_line,
        linewidth=1.5
    )

plt.xlabel("Rainfall (mm)")
plt.ylabel("Nitrate (mg/L)")
plt.title("Relationship between rainfall and nitrate by station")
plt.legend(title="Station")
plt.tight_layout()

rainfall_figure = figures_dir / "rainfall_vs_nitrate_by_station.png"
plt.savefig(rainfall_figure, dpi=300)
plt.close()

print("\nFigures saved:")
print(flow_figure)
print(rainfall_figure)
