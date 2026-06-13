import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


# -----------------------------
# 1. Path setup
# -----------------------------
project_root = Path(__file__).resolve().parents[1]

input_path = (
    project_root
    / "data"
    / "processed"
    / "wqp_usgs_07191160_nutrient_results_wide_daily.csv"
)

results_dir = project_root / "results"
figures_dir = project_root / "figures"

results_dir.mkdir(exist_ok=True)
figures_dir.mkdir(exist_ok=True)


# -----------------------------
# 2. Read processed daily wide table
# -----------------------------
df = pd.read_csv(input_path)
df["date"] = pd.to_datetime(df["date"])
df["year"] = df["date"].dt.year


# -----------------------------
# 3. Annual summaries
# -----------------------------
annual_summary = (
    df.groupby("year")
    .agg(
        nitrate_n_count=("nitrate_n_mg_l", "count"),
        nitrate_n_mean=("nitrate_n_mg_l", "mean"),
        nitrate_n_median=("nitrate_n_mg_l", "median"),
        nitrate_n_min=("nitrate_n_mg_l", "min"),
        nitrate_n_max=("nitrate_n_mg_l", "max"),
        orthophosphate_p_count=("orthophosphate_p_mg_l", "count"),
        orthophosphate_p_mean=("orthophosphate_p_mg_l", "mean"),
        orthophosphate_p_median=("orthophosphate_p_mg_l", "median"),
        orthophosphate_p_min=("orthophosphate_p_mg_l", "min"),
        orthophosphate_p_max=("orthophosphate_p_mg_l", "max"),
    )
    .reset_index()
    .round(4)
)

annual_summary.to_csv(
    results_dir / "wqp_annual_nutrient_trend_summary.csv",
    index=False
)

print("\n=== Annual nutrient trend summary ===")
print(annual_summary.to_string(index=False))


# -----------------------------
# 4. Plot annual median nitrate-N
# -----------------------------
plt.figure(figsize=(10, 6))

plt.plot(
    annual_summary["year"],
    annual_summary["nitrate_n_median"],
    marker="o",
    linewidth=2,
    label="Annual median nitrate-N"
)

plt.xlabel("Year")
plt.ylabel("Nitrate-N median (mg/L as N)")
plt.title("Annual median nitrate-N at USGS-07191160")
plt.tight_layout()

nitrate_median_figure = figures_dir / "wqp_annual_median_nitrate_n.png"
plt.savefig(nitrate_median_figure, dpi=300)
plt.close()


# -----------------------------
# 5. Plot annual median orthophosphate-P
# -----------------------------
plt.figure(figsize=(10, 6))

plt.plot(
    annual_summary["year"],
    annual_summary["orthophosphate_p_median"],
    marker="o",
    linewidth=2,
    label="Annual median orthophosphate-P"
)

plt.xlabel("Year")
plt.ylabel("Orthophosphate-P median (mg/L as P)")
plt.title("Annual median orthophosphate-P at USGS-07191160")
plt.tight_layout()

ortho_median_figure = figures_dir / "wqp_annual_median_orthophosphate_p.png"
plt.savefig(ortho_median_figure, dpi=300)
plt.close()


# -----------------------------
# 6. Plot annual sample counts
# -----------------------------
plt.figure(figsize=(10, 6))

plt.plot(
    annual_summary["year"],
    annual_summary["nitrate_n_count"],
    marker="o",
    linewidth=2,
    label="Nitrate-N count"
)

plt.plot(
    annual_summary["year"],
    annual_summary["orthophosphate_p_count"],
    marker="o",
    linewidth=2,
    label="Orthophosphate-P count"
)

plt.xlabel("Year")
plt.ylabel("Valid daily record count")
plt.title("Annual sample counts for nitrate-N and orthophosphate-P")
plt.legend()
plt.tight_layout()

count_figure = figures_dir / "wqp_annual_nitrate_orthophosphate_sample_counts.png"
plt.savefig(count_figure, dpi=300)
plt.close()


print("\nFigures saved:")
print(nitrate_median_figure)
print(ortho_median_figure)
print(count_figure)
