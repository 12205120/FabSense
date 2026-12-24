# FabSense

**Semiconductor Manufacturing Yield, Wafer Defect Pattern & Supply Chain Risk Research Foundation**

FabSense is a modular research workspace designed to organize three complementary semiconductor data streams under a single reproducible codebase:

1. **Wafer Map Defect Pattern Analysis (`wm811k`)** — Spatial defect classification and lot-level generalization on industrial wafer maps.
2. **Process Sensor Fault & Yield Prediction (`secom`)** — Tabular anomaly/failure prediction under extreme class imbalance and high sensor missingness.
3. **Global Semiconductor Supply Chain Analysis (`eto`)** — Structural concentration and bottleneck mapping across stages, inputs, providers, and countries.

> **Scope of this repository:** Local project foundation only. No large datasets are bundled or automatically downloaded, and no model training is run locally. Heavy compute, dataset uploads, GPU selection, and model training are intended to be executed personally in **Google Colab** using the starter notebooks in `notebooks/`.

---

## Workflow Split: Local vs Google Colab

| Responsibility | Local Machine | Google Colab |
|---|---|---|
| Project scaffolding, configs, docs | Yes | Synced / uploaded |
| Reusable Python utilities (`src/fabsense/`) | Yes | Imported via `PYTHONPATH` or Drive |
| Unit tests (`tests/`) | Yes | Optional smoke check |
| Environment & config checks | Yes | Yes (`00_colab_setup_check.ipynb`) |
| Large raw dataset storage (`WM-811K`, `SECOM`, `ETO`) | External / ignored by Git | Uploaded to Drive by user |
| GPU selection & model training | No | Yes (user-managed) |

---

## Project Structure

```text
FabSense/
├── app/                         # Placeholder for future demo/dashboard code
├── configs/
│   ├── data_config.yaml         # Relative dataset paths, schemas, official sources
│   └── experiment_config.yaml   # Seeds, determinism, split/eval/logging settings
├── data/                        # Ignored by Git (raw/interim/processed kept local or in Drive)
│   ├── raw/
│   │   ├── wm811k/
│   │   ├── secom/
│   │   └── eto/
│   ├── interim/
│   └── processed/
├── docs/
│   ├── architecture.md          # System architecture & data flow
│   └── setup.md                 # Local Python 3.11 & Colab handoff guide
├── logs/                        # Runtime logs (ignored by Git)
├── notebooks/                   # Google Colab starter notebook templates
│   ├── 00_colab_setup_check.ipynb
│   ├── 01_wm811k_eda_template.ipynb
│   ├── 02_secom_eda_template.ipynb
│   └── 03_eto_supply_chain_eda_template.ipynb
├── reports/
│   ├── data_quality/            # Validation reports (ignored by Git)
│   └── figures/                 # Generated plots (ignored by Git)
├── research/
│   ├── dataset_registry.csv     # Verified source metadata & local verification status
│   ├── limitations.md           # Known dataset, methodological & scope limitations
│   ├── literature_review.md     # Reserved for literature review notes
│   ├── research_proposal.md     # Project research proposal
│   └── research_questions.md    # Testable research questions & evaluation plan
├── scripts/
│   └── check_environment.py     # Checks Python, packages, Git, GPU, dirs & .env
├── src/fabsense/
│   ├── analysis/                # Future EDA/analysis modules
│   ├── data/                    # Future dataset loaders
│   ├── preprocessing/           # Future preprocessing pipelines
│   ├── supply_chain/            # Future supply chain graph modules
│   └── utils/                   # Core local utilities
│       ├── logging_utils.py
│       ├── metadata.py
│       ├── paths.py
│       ├── reproducibility.py
│       └── validation.py
├── tests/                       # Unit tests for utility modules
├── .env.example                 # Safe environment variable template
├── .gitignore
├── README.md
└── requirements.txt
```

---

## Official Datasets & Citations

No dataset files are committed to Git. Download only from official sources and respect each license:

- **WM-811K (LSWMD)** — Wu, M.-J., Jang, J.-S. R., & Chen, J.-L. (2015). *Wafer Map Failure Pattern Recognition and Similarity Ranking for Large-Scale Data Sets.* IEEE Transactions on Semiconductor Manufacturing, 28(1), 1–12. DOI: [10.1109/TSM.2014.2364237](https://doi.org/10.1109/TSM.2014.2364237). Source: [MIR Lab Datasets](http://mirlab.org/dataset/public/).
- **SECOM** — McCann, M., & Johnston, A. (2008). *SECOM* [Dataset]. UCI Machine Learning Repository (ID 179). DOI: [10.24432/C54305](https://doi.org/10.24432/C54305). URL: [https://archive.ics.uci.edu/dataset/179/secom](https://archive.ics.uci.edu/dataset/179/secom). License: CC BY 4.0.
- **ETO Chip Explorer** — Center for Security and Emerging Technology (CSET), Emerging Technology Observatory. Docs: [https://eto.tech/dataset-docs/chipexplorer/index.html](https://eto.tech/dataset-docs/chipexplorer/index.html). Repo: [georgetown-cset/eto-chip-explorer](https://github.com/georgetown-cset/eto-chip-explorer). License: CC BY-NC 4.0.

See [research/dataset_registry.csv](research/dataset_registry.csv) and [research/limitations.md](research/limitations.md) for full details and important caveats (including non-linkability across the three datasets and CC BY-NC 4.0 terms for ETO).

---

## Quickstart (Local Windows Setup)

Target runtime: **Python 3.11**. All commands should be executed from the `FabSense/` project root.

```powershell
# 1. Create and activate a Python 3.11 virtual environment
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install local dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 3. Copy safe environment template (edit only if overriding defaults)
Copy-Item .env.example .env

# 4. Run environment check
python scripts/check_environment.py

# 5. Run unit tests
python -m unittest discover -s tests -v
# (or with pytest once installed: pytest -v)
```

For full instructions, including switching from another Python version and Google Colab handoff, see [docs/setup.md](docs/setup.md).

---

## Design Principles

- **Path safety:** All paths are relative and resolved via `pathlib` from the detected project root.
- **No fabricated results:** Published dataset metadata is explicitly separated from local verification (`PENDING_UPLOAD`).
- **Reproducibility first:** Seed control, environment snapshots, and run manifests are built in before modeling begins.
- **Zero accidental data leaks:** Raw data, model weights, logs, and secrets are excluded by `.gitignore`.
