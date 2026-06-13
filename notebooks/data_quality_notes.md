# Data Quality Notes

This note summarizes the quality-control and exploratory interpretation steps used in the water-quality workflow demo. The toy dataset is simulated and the WQP extension uses public monitoring data snapshots, so all interpretations should be treated as workflow examples rather than regulatory or management-grade conclusions.

## Initial Data Inspection

The toy water quality dataset contains 78 observations and 10 variables, covering three monitoring stations from January to June 2024. The date column is converted from text to datetime format to support monthly aggregation, rolling averages, and time-series visualization.

Sampling coverage is balanced across stations, with 26 observations for each station. Missing values occur in dissolved oxygen, nitrate, and phosphate. The missing percentages are low, but they are still tracked explicitly before visualization or statistical summaries.

Several intentionally unrealistic or extreme values are present in the toy dataset, including high nitrate, high pH, high turbidity, negative turbidity, and negative dissolved oxygen. These records are flagged rather than automatically deleted.

## Missing Values and Outlier Flagging

The workflow summarizes missing values by variable and writes the result to a summary table. Potential outliers are identified with simple rule-based quality flags:

- `nitrate_mg_l > 10`: unusually high nitrate in the toy dataset
- `ph < 6` or `ph > 9`: pH outside the toy dataset's expected range
- `turbidity_ntu > 50`: unusually high turbidity
- `turbidity_ntu < 0`: physically invalid negative turbidity
- `dissolved_oxygen_mg_l < 0`: physically invalid negative dissolved oxygen

Four toy records are flagged as potential outliers. The goal is not to remove records immediately, but to make questionable observations visible and traceable. In real environmental monitoring data, unusual values can reflect instrument error, data-entry error, laboratory issues, or genuine short-term events. A transparent workflow should flag first and decide later.

## Analysis-Ready Clean Variables

The workflow keeps original variables unchanged and creates paired clean columns for downstream analysis. For example, `nitrate_mg_l` preserves the original value, while `nitrate_mg_l_clean` is used for analysis and visualization after quality-flag handling.

If a value is flagged by the relevant rule, only the corresponding clean-column value is set to missing. The original value and flag columns remain available for auditability. The workflow also adds `qc_status` to distinguish ordinary records from records flagged as potential outliers.

## Toy Dataset Exploratory Patterns

The nitrate time-series and station summaries show a simulated station gradient in which the downstream station has higher nitrate values than the midstream and upstream stations. Because these are toy data, this should be described only as a simulated downstream nutrient-gradient pattern, not as evidence of a real pollution source.

The 3-week rolling average makes broad nitrate patterns easier to inspect while preserving the cleaned point observations in the same figure. Monthly means provide a simpler view of station-level differences, but they also hide short-term variation and should not be used alone to identify event-scale changes.

The station-comparison boxplot summarizes the distribution of cleaned nitrate values by station. Jittered points are included so that the number and spread of observations remain visible.

The flow/rainfall versus nitrate plots are exploratory correlation views. Trend lines are included only as visualization aids and should not be interpreted as causal evidence.

The temperature versus dissolved oxygen plot shows the expected negative direction in the toy dataset. This relationship is environmentally interpretable because higher water temperature can reduce oxygen solubility, but the toy example is not a substitute for a complete field-data analysis.

## Public WQP Data Extension

The WQP extension applies the same workflow logic to public nutrient monitoring records from station `USGS-07191160`. The purpose is to show how a toy-data workflow can be adapted to a more complex public monitoring dataset.

The public WQP table is more complex than the toy dataset because it includes many fields, irregular sampling dates, inconsistent unit expressions, non-detect records, and uneven sample counts across variables. The workflow processes the raw result table into a long table and a daily wide table, then explores nitrate-N, orthophosphate-P, and ammonia-N.

Nitrate-N and orthophosphate-P have more direct numeric records than ammonia-N in this snapshot, so they are more suitable for the small demonstration analyses included here. Non-detect ammonia/ammonium records require specialized censored-data handling and are not treated as zeros.

Annual median plots summarize each nutrient's own temporal pattern, while annual sample-count plots help evaluate whether a given year's summary is interpretable. Years with very few records should not be over-interpreted.

The paired nitrate-N and orthophosphate-P scatter plot uses only dates where both variables are available. The weak correlation in this public-data snapshot is an exploratory observation only. It should not be treated as causal evidence or used for decision-making without rechecking the source data and applying a more complete analysis design.
