"""File, directory, configuration, and hashing utilities built on pathlib."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:  # pragma: no cover - optional until requirements.txt is installed
    yaml = None  # type: ignore[assignment]

PROJECT_MARKERS = ("requirements.txt", "configs", "src")


def get_project_root(start_path: Path | str | None = None) -> Path:
    """Locate the FabSense project root without hardcoding absolute paths.

    Checks ``FABSENSE_PROJECT_ROOT`` first, then walks upward from ``start_path``
    (or this module's location) until expected project markers are found.
    """
    env_root = os.environ.get("FABSENSE_PROJECT_ROOT")
    if env_root:
        candidate = Path(env_root).expanduser().resolve()
        if not candidate.exists():
            raise FileNotFoundError(
                f"FABSENSE_PROJECT_ROOT points to a non-existent path: {candidate}"
            )
        return candidate

    current = (
        Path(start_path).expanduser().resolve()
        if start_path is not None
        else Path(__file__).resolve()
    )
    if current.is_file():
        current = current.parent

    for parent in (current, *current.parents):
        if all((parent / marker).exists() for marker in PROJECT_MARKERS):
            return parent

    raise FileNotFoundError(
        "Could not locate FabSense project root. Ensure you are inside the "
        f"repository containing markers {PROJECT_MARKERS} or set FABSENSE_PROJECT_ROOT."
    )


def resolve_project_path(
    relative_or_abs_path: str | Path,
    base_dir: Path | None = None,
    *,
    must_exist: bool = False,
    allow_outside_base: bool = False,
) -> Path:
    """Resolve a path relative to ``base_dir`` (default: project root).

    Prevents accidental path traversal outside ``base_dir`` unless explicitly allowed.
    """
    root = (base_dir or get_project_root()).resolve()
    target = Path(relative_or_abs_path).expanduser()
    resolved = target.resolve() if target.is_absolute() else (root / target).resolve()

    if not allow_outside_base:
        try:
            resolved.relative_to(root)
        except ValueError as exc:
            raise ValueError(
                f"Resolved path '{resolved}' escapes base directory '{root}'."
            ) from exc

    if must_exist and not resolved.exists():
        raise FileNotFoundError(f"Required path does not exist: {resolved}")

    return resolved


def ensure_directory(path: str | Path) -> Path:
    """Create a directory (and any missing parents) if it does not already exist."""
    dir_path = Path(path).expanduser().resolve()
    if dir_path.exists() and not dir_path.is_dir():
        raise NotADirectoryError(f"Expected directory but found file: {dir_path}")
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def list_files(
    directory: str | Path,
    pattern: str = "*",
    *,
    recursive: bool = False,
) -> list[Path]:
    """Return sorted file paths inside ``directory`` matching ``pattern``."""
    dir_path = Path(directory).expanduser().resolve()
    if not dir_path.exists():
        raise FileNotFoundError(f"Directory does not exist: {dir_path}")
    if not dir_path.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {dir_path}")

    iterator = dir_path.rglob(pattern) if recursive else dir_path.glob(pattern)
    return sorted(p for p in iterator if p.is_file())


def load_yaml(path: str | Path) -> dict[str, Any]:
    """Load a YAML file into a dictionary with clear error reporting."""
    if yaml is None:
        raise ImportError(
            "PyYAML is required to load YAML files. Install dependencies with "
            "'python -m pip install -r requirements.txt'."
        )

    file_path = Path(path).expanduser().resolve()
    if not file_path.is_file():
        raise FileNotFoundError(f"YAML file not found: {file_path}")

    try:
        with file_path.open("r", encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
    except yaml.YAMLError as exc:
        raise ValueError(f"Invalid YAML syntax in {file_path}: {exc}") from exc

    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError(
            f"Expected YAML mapping at root of {file_path}, got {type(data).__name__}."
        )
    return data


def save_yaml(data: dict[str, Any], path: str | Path) -> Path:
    """Write a dictionary to a YAML file, creating parent directories if needed."""
    if yaml is None:
        raise ImportError(
            "PyYAML is required to save YAML files. Install dependencies with "
            "'python -m pip install -r requirements.txt'."
        )

    file_path = Path(path).expanduser().resolve()
    ensure_directory(file_path.parent)
    with file_path.open("w", encoding="utf-8") as handle:
        yaml.safe_dump(data, handle, sort_keys=False, allow_unicode=True)
    return file_path


def load_json(path: str | Path) -> Any:
    """Load JSON content from disk."""
    file_path = Path(path).expanduser().resolve()
    if not file_path.is_file():
        raise FileNotFoundError(f"JSON file not found: {file_path}")
    try:
        with file_path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON syntax in {file_path}: {exc}") from exc


def save_json(data: Any, path: str | Path, *, indent: int = 2) -> Path:
    """Write JSON-serializable data to disk, creating parent directories if needed."""
    file_path = Path(path).expanduser().resolve()
    ensure_directory(file_path.parent)
    with file_path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=indent, ensure_ascii=False, default=str)
        handle.write("\n")
    return file_path


def compute_sha256(path: str | Path, chunk_size: int = 1024 * 1024) -> str:
    """Compute the SHA-256 hex digest of a file using streaming reads."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be a positive integer.")
    file_path = Path(path).expanduser().resolve()
    if not file_path.is_file():
        raise FileNotFoundError(f"File not found for hashing: {file_path}")

    digest = hashlib.sha256()
    with file_path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def human_readable_size(num_bytes: int) -> str:
    """Convert a byte count into a readable binary-unit string."""
    if num_bytes < 0:
        raise ValueError("num_bytes cannot be negative.")
    units = ("B", "KiB", "MiB", "GiB", "TiB")
    size = float(num_bytes)
    for unit in units:
        if size < 1024.0 or unit == units[-1]:
            return f"{size:.0f} B" if unit == "B" else f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{num_bytes} B"
