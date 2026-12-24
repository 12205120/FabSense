# FabSense Limitations & Risks

This document explicitly records known limitations of the datasets, experimental methodology, and project scope **before** analysis begins.

## 1. Dataset-Specific Limitations

### WM-811K (`wm811k`)
- **Unlabeled majority:** Per the source paper, only a subset of the 811,457 wafer maps carry human failure-pattern labels (172,950 labeled); unlabeled samples cannot be assumed to be defect-free.
- **Lot-level correlation / leakage risk:** Multiple wafers originate from the same lot (`lotName`). Random wafer-level splits risk placing near-identical process signatures in both train and test sets.
- **Class imbalance & label noise:** Real-world wafer defect distributions are heavily skewed, and manual pattern annotations can be ambiguous for borderline or mixed-pattern wafers.
- **Variable spatial dimensions:** Wafer map arrays vary in grid size, requiring careful resizing or architecture choices that can distort thin features such as scratches.
- **Historical & single-source context:** Published in 2015 from legacy production data; defect distributions may not generalize directly to modern EUV / sub-7nm fabs.
- **Licensing / redistribution:** Hosted by MIR Lab for academic research use with citation; raw files should not be redistributed via Git.

### UCI SECOM (`secom`)
- **Small sample size & extreme imbalance:** Source documentation reports 1,567 total instances with only 104 failures (`1`) vs. 1,463 passes (`-1`). Small absolute failure counts lead to wide confidence intervals and high variance across CV folds.
- **High missingness & noisy sensors:** Many of the 590 numeric features contain missing or constant values due to sensor dropouts or unrecorded steps.
- **Anonymized features:** Sensor columns lack physical/process-step metadata, preventing direct root-cause or causal engineering conclusions.
- **No wafer-map linkage:** Instances cannot be tied to WM-811K wafer maps or specific defect shapes.
- **Temporal drift:** Measurements span a production timeline; random stratified splits may miss distribution shift over time, so chronological evaluation should also be examined.

### ETO Chip Explorer (`eto`)
- **Non-commercial license (`CC BY-NC 4.0`):** Use and adaptation must remain non-commercial with attribution.
- **Snapshot & coverage limits:** Represents a curated point-in-time view of semiconductor supply chain stages, inputs, and providers; rapid geopolitical, export-control, and capacity shifts can render snapshots outdated.
- **Entity headquarters vs. physical fabrication:** Associating a provider with its headquarters country does not always reflect where physical fabs, packaging plants, or raw-material refining occur.
- **Granularity limits:** Aggregate input/provider mappings do not provide firm-level real-time inventory, lead times, yield rates, or fab-specific disruption probabilities.

## 2. Cross-Dataset Limitations

- **No shared entity keys:** `wm811k`, `secom`, and `eto` come from different organizations, eras, and abstraction levels. They **must not** be joined row-by-row or used to claim causal propagation from supply chain concentration to specific wafer defects or sensor failures.
- **Separate validation regimes:** Each dataset requires its own metrics, splitting strategy, and error analysis.

## 3. Infrastructure & Methodological Limitations

- **Local Python version note:** The target runtime is Python 3.11. If local tools initially execute under another version (e.g., Python 3.14), package wheel availability and behavior may differ until Python 3.11 is configured.
- **Local vs. Colab drift:** Package versions may differ between the local Windows machine and Google Colab Linux runtimes. Always capture environment snapshots (`collect_environment_snapshot()` / `save_run_manifest()`) inside Colab runs.
- **No results yet:** All foundation files intentionally omit fabricated metrics, EDA findings, or conclusions until raw datasets are uploaded and analyzed.
