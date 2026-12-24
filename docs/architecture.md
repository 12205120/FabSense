# FabSense Architecture

## 1. Purpose & Boundary

FabSense is structured as a modular, configuration-driven research repository covering three distinct semiconductor domains:

1. **Wafer Map Defect Pattern Analysis (`wm811k`)**
2. **Process Sensor Fault & Yield Prediction (`secom`)**
3. **Semiconductor Supply Chain Structural Analysis (`eto`)**

The repository strictly separates **local foundation engineering** from **Google Colab compute execution**.

```mermaid
flowchart LR
    subgraph Local["Local Machine (CPU / Dev)"]
        CFG["configs/*.yaml"]
        SRC["src/fabsense/utils/"]
        TST["tests/"]
        SCR["scripts/check_environment.py"]
        DOC["docs/ & research/"]
    end

    subgraph Colab["Google Colab (User-Managed GPU)"]
        DRV["Google Drive\n(raw/interim/processed datasets)"]
        NB["notebooks/00..03_*.ipynb"]
        MOD["EDA, Validation & Future Model Training"]
        OUT["reports/ & run manifests"]
    end

    CFG --> SRC
    SRC --> TST
    SRC --> SCR
    CFG --> NB
    SRC --> NB
    DRV --> NB
    NB --> MOD
    MOD --> OUT
```

## 2. Data Lifecycle

All datasets follow a strict one-way promotion flow outside Git:

```text
data/raw/<dataset>/       Immutable original downloads (never edited in place)
        │
        ▼  (schema checks, file manifest, SHA-256 verification)
data/interim/<dataset>/   Cleaned intermediate tables / parsed artifacts
        │
        ▼  (fold-safe transforms, split indices, feature matrices)
data/processed/<dataset>/ Analysis- and training-ready inputs
        │
        ▼
reports/data_quality/     Validation JSON reports & audits
reports/figures/          Generated figures
logs/run_manifests/       Seed, config & package snapshots
```

Raw, interim, processed data, logs, generated figures, and model artifacts are excluded by `.gitignore`.

## 3. Package Layout (`src/fabsense/`)

| Subpackage / Module | Status | Responsibility |
|---|---|---|
| `utils/paths.py` | Implemented | Root detection, safe `pathlib` resolution, YAML/JSON I/O, SHA-256 hashing |
| `utils/metadata.py` | Implemented | `DatasetMetadata` model, CSV registry loader, YAML config lookup, file manifests |
| `utils/logging_utils.py` | Implemented | Idempotent console and rotating file logger configuration |
| `utils/reproducibility.py` | Implemented | Cross-library seeding, Git commit lookup, environment snapshot, run manifests |
| `utils/validation.py` | Implemented | Filesystem, path-traversal, DataFrame schema, and label domain validation |
| `data/` | Placeholder | Future dataset-specific loaders (WM-811K, SECOM, ETO) |
| `preprocessing/` | Placeholder | Future fold-safe imputers, scalers, wafer map normalizers |
| `analysis/` | Placeholder | Future EDA summaries, error analysis, and evaluation helpers |
| `supply_chain/` | Placeholder | Future ETO graph construction and concentration metrics |

## 4. Configuration-Driven Design

- **`configs/data_config.yaml`** stores relative dataset directories, expected filenames, official citations/URLs/licenses, and validation hints.
- **`configs/experiment_config.yaml`** stores random seeds, determinism settings, logging format, local vs. Colab runtime profiles, and planned experiment metadata.
- **`.env.example`** provides safe environment variable override keys (e.g., `FABSENSE_PROJECT_ROOT`, `FABSENSE_COLAB_DRIVE_ROOT`) without storing credentials.

## 5. Key Engineering Guardrails

- **No hardcoded absolute paths:** All paths resolve relative to the detected project root via `pathlib`.
- **Leakage prevention by design:** `configs/experiment_config.yaml` encodes lot-level grouping for WM-811K and in-fold fitting for SECOM preprocessing.
- **Graceful optional dependencies:** Utility modules and `scripts/check_environment.py` avoid forcing heavy DL installs locally; PyTorch/TensorFlow are detected dynamically if present (e.g., in Google Colab).
- **Evidence integrity:** Source-reported dataset figures are kept separate from locally verified manifests (`PENDING_UPLOAD`).
