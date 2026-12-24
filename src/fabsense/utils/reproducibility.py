"""Reproducibility helpers: seeding, environment snapshots, and run manifests."""

from __future__ import annotations

import importlib
import importlib.metadata
import os
import platform
import random
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fabsense.utils.paths import get_project_root, save_json


def set_global_seed(
    seed: int = 42,
    *,
    deterministic: bool = True,
    set_hash_seed: bool = True,
) -> dict[str, Any]:
    """Set random seeds across Python and any installed scientific/DL libraries.

    Gracefully skips optional packages (NumPy, PyTorch, TensorFlow) when absent.
    """
    if not isinstance(seed, int) or seed < 0:
        raise ValueError(f"seed must be a non-negative integer, got {seed!r}.")

    status: dict[str, Any] = {
        "seed": seed,
        "deterministic": deterministic,
        "python_random": True,
        "python_hash_seed_set": False,
        "numpy": False,
        "torch": False,
        "tensorflow": False,
    }

    random.seed(seed)
    if set_hash_seed:
        os.environ["PYTHONHASHSEED"] = str(seed)
        status["python_hash_seed_set"] = True

    try:
        numpy = importlib.import_module("numpy")
        numpy.random.seed(seed)
        status["numpy"] = True
    except ImportError:
        pass

    try:
        torch = importlib.import_module("torch")
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
        if deterministic:
            torch.backends.cudnn.deterministic = True
            torch.backends.cudnn.benchmark = False
            try:
                torch.use_deterministic_algorithms(True, warn_only=True)
            except (RuntimeError, AttributeError):
                pass
        status["torch"] = True
    except ImportError:
        pass

    try:
        tf = importlib.import_module("tensorflow")
        tf.random.set_seed(seed)
        status["tensorflow"] = True
    except ImportError:
        pass

    return status


def get_git_commit_hash(repo_dir: str | Path | None = None) -> str | None:
    """Return the current Git HEAD commit SHA, or None if unavailable."""
    cwd = Path(repo_dir).expanduser().resolve() if repo_dir else get_project_root()
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return None
    if result.returncode != 0:
        return None
    commit = result.stdout.strip()
    return commit or None


def collect_environment_snapshot(
    tracked_packages: tuple[str, ...] = (
        "numpy",
        "pandas",
        "scipy",
        "scikit-learn",
        "imbalanced-learn",
        "matplotlib",
        "seaborn",
        "PyYAML",
        "python-dotenv",
        "pytest",
        "torch",
    ),
) -> dict[str, Any]:
    """Capture runtime details and installed package versions for reproducibility."""
    packages: dict[str, str | None] = {}
    for pkg in tracked_packages:
        try:
            packages[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            packages[pkg] = None

    return {
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": sys.version.split()[0],
        "python_implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "git_commit": get_git_commit_hash(),
        "packages": packages,
    }


def save_run_manifest(
    run_name: str,
    config: dict[str, Any],
    output_dir: str | Path,
    *,
    seed_status: dict[str, Any] | None = None,
    extra: dict[str, Any] | None = None,
) -> Path:
    """Write a JSON run manifest containing config, seed status, and env snapshot."""
    if not run_name or not run_name.strip():
        raise ValueError("run_name must be a non-empty string.")
    safe_name = "".join(
        ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in run_name.strip()
    )
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    manifest: dict[str, Any] = {
        "run_name": run_name.strip(),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "config": config,
        "seed_status": seed_status,
        "environment": collect_environment_snapshot(),
        "extra": extra or {},
    }
    output_path = Path(output_dir).expanduser().resolve() / f"{timestamp}_{safe_name}.json"
    return save_json(manifest, output_path)
