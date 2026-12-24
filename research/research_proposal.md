# FabSense Research Proposal

**Status:** Proposal / Foundation Stage (no experiments executed, no results claimed)

## 1. Title

**FabSense: Reproducible Analysis of Wafer Defect Patterns, Process Sensor Yield Risk, and Semiconductor Supply Chain Concentration**

## 2. Motivation

Semiconductor manufacturing reliability spans three distinct operational layers:

1. **Inline/end-of-line wafer inspection:** Spatial defect patterns on wafer maps (e.g., center, edge-ring, scratch) indicate specific process anomalies.
2. **Fab process telemetry:** High-dimensional sensor measurements exhibit missing values, collinearity, and rare pass/fail events that challenge classical classifiers.
3. **Macro supply chain structure:** Production depends on concentrated networks of design tools, materials, equipment providers, and countries.

Public datasets exist for each layer, yet analyses frequently suffer from data leakage (e.g., splitting correlated wafers across train and test), inappropriate accuracy metrics on imbalanced data, poor reproducibility, or overstated cross-dataset claims. FabSense establishes a disciplined, reproducible foundation for studying each layer rigorously and honestly documenting where they *cannot* be linked.

## 3. Objectives

1. Build a reproducible, path-safe Python foundation supporting local verification and user-managed Google Colab execution.
2. Establish documented data quality audits (missingness, duplicates, schema checks, SHA-256 manifests) before modeling.
3. Formulate leakage-resistant baseline evaluation protocols for WM-811K and SECOM.
4. Construct transparent structural concentration metrics for the ETO Chip Explorer supply chain graph.
5. Maintain explicit traceability between source-reported metadata, locally verified observations, and experimental limitations.

## 4. Datasets (Official Public Sources)

| ID | Dataset | Domain | Official Source | License | Local Status |
|---|---|---|---|---|---|
| `wm811k` | WM-811K (LSWMD) | Wafer defect pattern recognition | Wu, Jang & Chen (2015); MIR Lab | Academic research use w/ citation | `PENDING_UPLOAD` |
| `secom` | UCI SECOM | Process sensor yield prediction | McCann & Johnston (2008); UCI ID 179 | CC BY 4.0 | `PENDING_UPLOAD` |
| `eto` | ETO Chip Explorer | Semiconductor supply chain structure | Georgetown CSET / ETO | CC BY-NC 4.0 | `PENDING_UPLOAD` |

*No datasets are bundled in Git. Exact local statistics will be recorded only after manual upload and validation.*

## 5. Planned Methodology (Deferred to Google Colab)

- **Phase 1 — Data Audit & Validation (Colab EDA Templates):**
  - Generate SHA-256 manifests and schema validation JSON reports.
  - Inspect WM-811K label coverage, lot structure, and image resolution variance.
  - Inspect SECOM missingness per feature, constant/zero-variance sensors, timestamp monotonicity, and pass/fail balance.
  - Inspect ETO CSV schemas, primary/foreign key integrity, missing country/provider annotations, and version date.
- **Phase 2 — Leakage-Safe Baselines (Future Work):**
  - **WM-811K:** Compare naive random split vs. lot-grouped stratified split to quantify leakage risk; evaluate per-class recall and macro-F1.
  - **SECOM:** Fit imputation, scaling, variance filtering, and any resampling strictly inside CV folds; report PR-AUC, ROC-AUC, macro-F1, balanced accuracy, and MCC.
  - **ETO:** Compute provider counts, country-level concentration indices (e.g., HHI where appropriate and justified), and graph centrality across stages/inputs.
- **Phase 3 — Synthesis & Limitations:**
  - Summarize findings separately per layer without falsely claiming record-level joins across unrelated fabs/snapshots.

## 6. Compute & Reproducibility Plan

- **Local machine:** Code quality, configuration, documentation, metadata checks, and unit tests.
- **Google Colab (user-managed):** Dataset storage on Drive, EDA notebooks, GPU selection, and future model training.
- **Tracking:** Random seeds, Git commit SHA, package version snapshots, and JSON run manifests saved via `fabsense.utils.reproducibility`.

## 7. Primary References

1. Wu, M.-J., Jang, J.-S. R., & Chen, J.-L. (2015). *Wafer Map Failure Pattern Recognition and Similarity Ranking for Large-Scale Data Sets.* IEEE Transactions on Semiconductor Manufacturing, 28(1), 1–12. DOI: [10.1109/TSM.2014.2364237](https://doi.org/10.1109/TSM.2014.2364237).
2. McCann, M., & Johnston, A. (2008). *SECOM* [Dataset]. UCI Machine Learning Repository. DOI: [10.24432/C54305](https://doi.org/10.24432/C54305).
3. Center for Security and Emerging Technology (CSET), Emerging Technology Observatory. *Chip Explorer Dataset Documentation.* [https://eto.tech/dataset-docs/chipexplorer/index.html](https://eto.tech/dataset-docs/chipexplorer/index.html).
