# FabSense Setup Guide

This guide covers local Windows setup (foundation, utilities, environment checks, and unit tests) and the manual handoff workflow for **Google Colab**.

## 1. Prerequisites

- **Target Python version:** `Python 3.11.x` (64-bit)
- **Git:** Git for Windows (`git --version`)
- **Hardware:** Any CPU machine is sufficient for local development. GPU training is performed personally in Google Colab.

> **Note observed during initial inspection:** This workstation currently has **Python 3.14.2** installed (`py --list`) and the existing `.venv/` folder was created with Python 3.14.2. Because FabSense targets **Python 3.11** for full scientific/ML wheel compatibility, install Python 3.11 and recreate `.venv` as shown below (do not delete `.venv` until you are ready to replace it).

## 2. Install Python 3.11 (If Not Present)

Verify available Python versions:

```powershell
py --list
```

If `3.11` is not listed, install Python 3.11 from [https://www.python.org/downloads/release/python-3119/](https://www.python.org/downloads/release/python-3119/) (or via `winget install Python.Python.3.11`), ensuring **"Add python.exe to PATH"** is checked.

## 3. Recreate Virtual Environment & Install Dependencies

Run all commands from the `FabSense` project root:

```powershell
cd C:\Dell\semiconductors\FabSense

# Rename the existing Python 3.14 .venv backup (non-destructive)
Rename-Item -Path .venv -NewName .venv_py314_backup

# Create a fresh Python 3.11 virtual environment
py -3.11 -m venv .venv

# Activate it (PowerShell)
.\.venv\Scripts\Activate.ps1

# Upgrade pip and install project dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks script activation, run once for the current session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 4. Configure Local Environment Variables

```powershell
Copy-Item .env.example .env
```

Edit `.env` only if you need to override default relative paths or log levels. Never commit `.env` or API credentials.

## 5. Initialize Local Git Repository (Optional, Local Only)

```powershell
git init -b main
git status
```

Confirm that `.venv/`, `.env`, `data/raw/*` (except `.gitkeep`), `logs/*`, and model files are ignored before committing. Do **not** push raw datasets or secrets to GitHub.

## 6. Verify the Local Setup

```powershell
# 1. Check Python, installed packages, Git, GPU visibility, and folder layout
python scripts/check_environment.py

# Optional strict mode (fails on warnings too)
python scripts/check_environment.py --strict

# 2. Run unit tests
python -m unittest discover -s tests -v
# Or with pytest (after installing requirements.txt):
pytest -v
```

## 7. Google Colab Handoff (User-Managed)

You personally handle all Google Colab operations:

1. **Create a Drive folder** (default placeholder: `MyDrive/FabSense/`).
2. **Download datasets manually from official sources** (check license terms first):
   - **WM-811K:** [MIR Lab Datasets](http://mirlab.org/dataset/public/) → upload `LSWMD.pkl` to `MyDrive/FabSense/data/raw/wm811k/`.
   - **SECOM:** [UCI ML Repository (ID 179)](https://archive.ics.uci.edu/dataset/179/secom) → upload `secom.data` and `secom_labels.data` (and optional `secom.names`) to `MyDrive/FabSense/data/raw/secom/`.
   - **ETO Chip Explorer:** [georgetown-cset/eto-chip-explorer](https://github.com/georgetown-cset/eto-chip-explorer) (`data/` folder) → upload the CSV files (`stages.csv`, `inputs.csv`, `providers.csv`, `provision.csv`, `sequence.csv`) to `MyDrive/FabSense/data/raw/eto/`.
3. **Upload the project files** (`configs/`, `src/`, `research/dataset_registry.csv`, `requirements.txt`, `scripts/check_environment.py`) to `MyDrive/FabSense/` (or clone your private/public Git repo inside Colab).
4. **Upload and open `notebooks/00_colab_setup_check.ipynb`** in Google Colab.
5. **Select your runtime/GPU** in Colab (`Runtime → Change runtime type`).
6. Run `00_colab_setup_check.ipynb` first to verify Python version, GPU, Drive mount, configs, and raw dataset presence.
7. Proceed to the EDA starter templates (`01_wm811k_eda_template.ipynb`, `02_secom_eda_template.ipynb`, `03_eto_supply_chain_eda_template.ipynb`).

> **Note on PyTorch/CUDA in Colab:** Do not force arbitrary CUDA wheel URLs in `requirements.txt`. Colab ships pre-installed PyTorch matched to its GPU driver.
