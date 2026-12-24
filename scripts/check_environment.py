"""Check local FabSense environment readiness.

Runnable from the project root without installing third-party packages:
    python scripts/check_environment.py
    python scripts/check_environment.py --strict
    python scripts/check_environment.py --json
"""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

TARGET_PYTHON = (3, 11)

EXPECTED_DIRECTORIES = (
    "app",
    "configs",
    "data/raw/wm811k",
    "data/raw/secom",
    "data/raw/eto",
    "data/interim",
    "data/processed",
    "docs",
    "logs",
    "notebooks",
    "reports/data_quality",
    "reports/figures",
    "research",
    "scripts",
    "src/fabsense/utils",
    "tests",
)

EXPECTED_FILES = (
    "requirements.txt",
    ".gitignore",
    ".env.example",
    "README.md",
    "configs/data_config.yaml",
    "configs/experiment_config.yaml",
    "research/dataset_registry.csv",
)


def _locate_project_root() -> Path:
    script_dir = Path(__file__).resolve().parent
    candidate = script_dir.parent
    if (candidate / "requirements.txt").exists() and (candidate / "src").exists():
        return candidate
    cwd = Path.cwd().resolve()
    if (cwd / "requirements.txt").exists() and (cwd / "src").exists():
        return cwd
    raise FileNotFoundError(
        "Unable to locate FabSense project root. Run this script from the project root."
    )


def _parse_requirement_names(requirements_path: Path) -> list[str]:
    names: list[str] = []
    if not requirements_path.is_file():
        return names
    pattern = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)")
    for raw_line in requirements_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith("-"):
            continue
        match = pattern.match(line)
        if match:
            names.append(match.group(1))
    return names


def check_python() -> dict[str, Any]:
    version_info = sys.version_info
    detected = f"{version_info.major}.{version_info.minor}.{version_info.micro}"
    is_target = (version_info.major, version_info.minor) == TARGET_PYTHON
    in_venv = sys.prefix != sys.base_prefix
    status = "PASS" if is_target else "WARN"
    detail = (
        f"Python {detected} matches target {TARGET_PYTHON[0]}.{TARGET_PYTHON[1]}."
        if is_target
        else (
            f"Python {detected} detected; project target is "
            f"{TARGET_PYTHON[0]}.{TARGET_PYTHON[1]}.x."
        )
    )
    if not in_venv:
        detail += " (Not currently inside a virtual environment.)"
    return {
        "check": "python",
        "status": status,
        "version": detected,
        "executable": sys.executable,
        "in_venv": in_venv,
        "target": f"{TARGET_PYTHON[0]}.{TARGET_PYTHON[1]}",
        "message": detail,
    }


def check_packages(project_root: Path) -> dict[str, Any]:
    req_path = project_root / "requirements.txt"
    required = _parse_requirement_names(req_path)
    installed: dict[str, str] = {}
    missing: list[str] = []

    for pkg in required:
        try:
            installed[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            missing.append(pkg)

    status = "PASS" if (required and not missing) else ("WARN" if missing else "FAIL")
    return {
        "check": "packages",
        "status": status,
        "requirements_file": "requirements.txt",
        "total_listed": len(required),
        "installed_count": len(installed),
        "missing": missing,
        "installed": installed,
        "message": (
            f"All {len(required)} packages from requirements.txt are installed."
            if not missing and required
            else (
                f"{len(missing)} of {len(required)} package(s) not installed yet. "
                "Run: python -m pip install -r requirements.txt"
            )
        ),
    }


def check_git(project_root: Path) -> dict[str, Any]:
    git_bin = shutil.which("git")
    if not git_bin:
        return {
            "check": "git",
            "status": "FAIL",
            "available": False,
            "is_repo": False,
            "version": None,
            "commit": None,
            "message": "Git binary not found on PATH.",
        }

    try:
        ver_proc = subprocess.run(
            [git_bin, "--version"],
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
        version = ver_proc.stdout.strip() if ver_proc.returncode == 0 else None

        repo_proc = subprocess.run(
            [git_bin, "rev-parse", "--is-inside-work-tree"],
            cwd=project_root,
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
        is_repo = repo_proc.returncode == 0 and repo_proc.stdout.strip() == "true"

        commit = None
        if is_repo:
            head_proc = subprocess.run(
                [git_bin, "rev-parse", "--short", "HEAD"],
                cwd=project_root,
                capture_output=True,
                text=True,
                check=False,
                timeout=5,
            )
            if head_proc.returncode == 0:
                commit = head_proc.stdout.strip()
    except (subprocess.TimeoutExpired, OSError) as exc:
        return {
            "check": "git",
            "status": "WARN",
            "available": True,
            "is_repo": False,
            "version": None,
            "commit": None,
            "message": f"Git check encountered an error: {exc}",
        }

    if not is_repo:
        return {
            "check": "git",
            "status": "WARN",
            "available": True,
            "is_repo": False,
            "version": version,
            "commit": None,
            "message": f"{version} found, but Git is not initialized in project root.",
        }

    return {
        "check": "git",
        "status": "PASS",
        "available": True,
        "is_repo": True,
        "version": version,
        "commit": commit,
        "message": f"{version} ready (HEAD: {commit or 'no commits yet'}).",
    }


def check_gpu() -> dict[str, Any]:
    nvidia_smi = shutil.which("nvidia-smi")
    gpus: list[str] = []
    smi_status = "UNAVAILABLE"

    if nvidia_smi:
        try:
            proc = subprocess.run(
                [
                    nvidia_smi,
                    "--query-gpu=name,driver_version,memory.total",
                    "--format=csv,noheader",
                ],
                capture_output=True,
                text=True,
                check=False,
                timeout=10,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                gpus = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
                smi_status = "VISIBLE"
            else:
                smi_status = "NO_DEVICE_OR_ERROR"
        except (subprocess.TimeoutExpired, OSError):
            smi_status = "ERROR"

    torch_cuda: bool | None = None
    try:
        import importlib

        torch = importlib.import_module("torch")
        torch_cuda = bool(torch.cuda.is_available())
    except ImportError:
        torch_cuda = None

    if gpus:
        msg = (
            f"Detected {len(gpus)} NVIDIA GPU(s) via nvidia-smi: {'; '.join(gpus)}. "
            "(Training is planned for Google Colab.)"
        )
        status = "PASS"
    else:
        msg = (
            "No NVIDIA GPU visible via nvidia-smi (normal on CPU-only machines; "
            "GPU training will run in Google Colab)."
        )
        status = "INFO"

    if torch_cuda is not None:
        msg += f" PyTorch CUDA available: {torch_cuda}."

    return {
        "check": "gpu",
        "status": status,
        "nvidia_smi_status": smi_status,
        "gpus": gpus,
        "torch_cuda_available": torch_cuda,
        "message": msg,
    }


def check_structure(project_root: Path) -> dict[str, Any]:
    missing_dirs = [d for d in EXPECTED_DIRECTORIES if not (project_root / d).is_dir()]
    missing_files = [f for f in EXPECTED_FILES if not (project_root / f).is_file()]
    env_exists = (project_root / ".env").is_file()

    status = "PASS" if (not missing_dirs and not missing_files) else "FAIL"
    msg_parts: list[str] = []
    if not missing_dirs and not missing_files:
        msg_parts.append("All expected directories and foundation files are present.")
    else:
        if missing_dirs:
            msg_parts.append(f"Missing directories: {missing_dirs}.")
        if missing_files:
            msg_parts.append(f"Missing files: {missing_files}.")
    if not env_exists:
        msg_parts.append("Optional '.env' file not created yet (copy from .env.example).")

    return {
        "check": "project_structure",
        "status": status,
        "missing_directories": missing_dirs,
        "missing_files": missing_files,
        "env_file_present": env_exists,
        "message": " ".join(msg_parts),
    }


def run_checks(project_root: Path) -> list[dict[str, Any]]:
    return [
        check_python(),
        check_packages(project_root),
        check_git(project_root),
        check_gpu(),
        check_structure(project_root),
    ]


def _format_human_report(project_root: Path, results: list[dict[str, Any]]) -> str:
    lines = [
        "FabSense Environment Check",
        f"Project root: {project_root.name}",
        "=" * 60,
    ]
    for item in results:
        label = item["status"].ljust(4)
        name = item["check"].ljust(18)
        lines.append(f"[{label}] {name} {item['message']}")
        if item["check"] == "packages" and item["missing"]:
            lines.append(f"       Missing: {', '.join(item['missing'])}")
    lines.append("=" * 60)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check local FabSense environment setup.")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit results as structured JSON.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit non-zero on WARN as well as FAIL.",
    )
    args = parser.parse_args(argv)

    try:
        project_root = _locate_project_root()
    except FileNotFoundError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1

    results = run_checks(project_root)

    if args.json:
        print(json.dumps({"project": project_root.name, "checks": results}, indent=2))
    else:
        print(_format_human_report(project_root, results))

    has_fail = any(item["status"] == "FAIL" for item in results)
    has_warn = any(item["status"] == "WARN" for item in results)
    if has_fail or (args.strict and has_warn):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
