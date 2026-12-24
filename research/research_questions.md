# FabSense Research Questions

All questions below are **hypotheses / investigative targets** defined prior to data upload and modeling. No answers or findings are assumed or reported here.

| ID | Dataset(s) | Research Question | Planned Evaluation / Metric | Key Confounder / Risk |
|---|---|---|---|---|
| **RQ1** | `wm811k` | How does lot-grouped stratified splitting affect wafer defect pattern classification metrics compared to naive random wafer splitting? | Macro-F1, weighted-F1, balanced accuracy, per-class recall, confusion matrix | Correlated wafers within the same lot inflate naive random-split scores. |
| **RQ2** | `wm811k` | Which wafer defect classes (especially minority classes such as `Near-full`, `Donut`, or `Scratch`) remain hardest to separate under baseline models, and how does image-size variability interact with errors? | Per-class F1/recall, error breakdown by wafer map dimensions | Severe class imbalance and variable spatial resolution across products. |
| **RQ3** | `secom` | Under strict fold-isolated preprocessing (imputation, variance filtering, scaling, optional resampling), how reliably can simple tabular baselines distinguish failing (`1`) from passing (`-1`) process records? | PR-AUC (primary), ROC-AUC, macro-F1, balanced accuracy, MCC | Only 104 source-reported failures in 1,567 instances; high variance across CV folds. |
| **RQ4** | `secom` | How sensitive are baseline metrics and top-ranked features to missingness thresholds, imputation strategies, and chronological vs. stratified splitting? | Distribution of PR-AUC / MCC across folds and feature rank stability (e.g., Spearman correlation) | High missingness and possible concept drift over timestamps; anonymized feature names block causal attribution. |
| **RQ5** | `eto` | Which semiconductor supply chain stages and inputs exhibit the highest provider- and country-level concentration according to the ETO Chip Explorer relational dataset? | Provider count per input, country share summaries, Herfindahl–Hirschman Index (HHI) where market-share semantics apply, graph degree/betweenness | Static snapshot coverage; headquarters country may differ from physical fab/manufacturing location. |
| **RQ6** | Cross-domain (conceptual) | What conceptual risk indicators can be transparently organized alongside one another across wafer defect, process sensor, and supply chain layers *without* introducing invalid record-level linkage claims? | Qualitative alignment matrix + explicit non-linkability documentation | The three datasets come from different organizations, eras, and aggregation levels; no shared entity keys exist. |

## Verification Checklist Before Answering Any RQ

- [ ] Raw dataset uploaded manually from official source and verified via SHA-256 manifest.
- [ ] Local/Colab EDA confirms schema, counts, missingness, and anomalies directly from raw files.
- [ ] Preprocessing and feature selection isolated strictly inside cross-validation folds.
- [ ] Random seeds and package versions saved via `save_run_manifest`.
- [ ] All negative results, fold variance, and limitations reported transparently.
