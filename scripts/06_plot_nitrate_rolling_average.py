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

# -----------------------------
# 2. Read data
# -----------------------------
df = pd.read_csv(input_path)
df["date"] = pd.to_datetime(df["date"])

# Sort by station and date so the rolling average follows the correct time order.
df = df.sort_values(["station", "date"])

# -----------------------------
# 3. Calculate rolling average
# -----------------------------
# This uses a 3-point rolling average. Because the toy data are sampled
# weekly, this is approximately a 3-week rolling average.
df["nitrate_3week_rolling_mean"] = (
    df.groupby("station")["nitrate_mg_l_clean"]
    .transform(lambda x: x.rolling(window=3, min_periods=2).mean())
)

# -----------------------------
# 4. Save table with rolling average
# -----------------------------
output_table = results_dir / "nitrate_with_rolling_average.csv"
df.to_csv(output_table, index=False)

# -----------------------------
# 5. Plot cleaned nitrate observations and rolling average
# -----------------------------
plt.figure(figsize=(10, 6))

for station, station_df in df.groupby("station"):
    plt.plot(
        station_df["date"],
        station_df["nitrate_mg_l_clean"],
        marker="o",
        linewidth=1,
        alpha=0.4,
        label=f"{station} raw clean"
    )

    plt.plot(
        station_df["date"],
        station_df["nitrate_3week_rolling_mean"],
        linewidth=2,
        label=f"{station} 3-week rolling mean"
    )

plt.xlabel("Date")
plt.ylabel("Nitrate (mg/L)")
plt.title("Nitrate time series with 3-week rolling average")
plt.legend(fontsize=8)
plt.xticks(rotation=45)
plt.tight_layout()

output_figure = figures_dir / "nitrate_rolling_average_by_station.png"
plt.savefig(output_figure, dpi=300)
plt.close()

print("\nRolling average table saved:")
print(output_table)

print("\nFigure saved:")
print(output_figure)

print("\nPreview:")
print(
    df[
        [
            "date",
            "station",
            "nitrate_mg_l_clean",
            "nitrate_3week_rolling_mean"
        ]
    ].head(12)
)
