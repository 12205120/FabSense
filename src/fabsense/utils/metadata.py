"""Dataset metadata modeling, registry loading, and file manifest generation."""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fabsense.utils.paths import (
    compute_sha256,
    get_project_root,
    human_readable_size,
    load_yaml,
    resolve_project_path,
    save_json,
)

REGISTRY_REQUIRED_COLUMNS = (
    "dataset_id",
    "display_name",
    "domain",
    "modality",
    "official_source_url",
    "license",
    "local_raw_path",
    "local_verification_status",
)


@dataclass(frozen=True)
class FileRecord:
    """Verified local file metadata entry."""

    relative_path: str
    size_bytes: int
    size_readable: str
    sha256: str


@dataclass(frozen=True)
class DatasetMetadata:
    """Structured metadata describing a FabSense dataset without invented stats."""

    dataset_id: str
    display_name: str
    domain: str
    modality: str
    official_source_url: str
    license: str
    local_raw_path: str
    local_verification_status: str
    doi: str = ""
    citation: str = ""
    expected_files: tuple[str, ...] = field(default_factory=tuple)
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Serialize metadata dataclass to a plain dictionary."""
        return asdict(self)


def load_dataset_registry(registry_path: str | Path | None = None) -> list[DatasetMetadata]:
    """Load dataset entries from ``research/dataset_registry.csv``."""
    target = (
        Path(registry_path).expanduser().resolve()
        if registry_path is not None
        else resolve_project_path("research/dataset_registry.csv", must_exist=True)
    )
    if not target.is_file():
        raise FileNotFoundError(f"Dataset registry CSV not found: {target}")

    with target.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"Dataset registry CSV has no header row: {target}")
        missing = [col for col in REGISTRY_REQUIRED_COLUMNS if col not in reader.fieldnames]
        if missing:
            raise ValueError(
                f"Dataset registry CSV is missing required columns {missing}: {target}"
            )

        entries: list[DatasetMetadata] = []
        for row in reader:
            raw_expected = (row.get("expected_files") or "").strip()
            expected = tuple(item.strip() for item in raw_expected.split(";") if item.strip())
            entries.append(
                DatasetMetadata(
                    dataset_id=(row.get("dataset_id") or "").strip(),
                    display_name=(row.get("display_name") or "").strip(),
                    domain=(row.get("domain") or "").strip(),
                    modality=(row.get("modality") or "").strip(),
                    official_source_url=(row.get("official_source_url") or "").strip(),
                    license=(row.get("license") or "").strip(),
                    local_raw_path=(row.get("local_raw_path") or "").strip(),
                    local_verification_status=(
                        row.get("local_verification_status") or "PENDING_UPLOAD"
                    ).strip(),
                    doi=(row.get("doi") or "").strip(),
                    citation=(row.get("citation") or "").strip(),
                    expected_files=expected,
                    notes=(row.get("notes") or "").strip(),
                )
            )
    return entries


def get_dataset_config(
    dataset_id: str,
    config_path: str | Path | None = None,
) -> dict[str, Any]:
    """Retrieve a dataset configuration block from ``configs/data_config.yaml``."""
    target = (
        Path(config_path).expanduser().resolve()
        if config_path is not None
        else resolve_project_path("configs/data_config.yaml", must_exist=True)
    )
    config = load_yaml(target)
    datasets = config.get("datasets", {})
    if dataset_id not in datasets:
        available = ", ".join(sorted(datasets.keys())) or "<none>"
        raise KeyError(
            f"Unknown dataset_id '{dataset_id}'. Available datasets: {available}"
        )
    return dict(datasets[dataset_id])


def build_file_manifest(
    directory: str | Path,
    *,
    dataset_id: str,
    include_hashes: bool = True,
    exclude_names: tuple[str, ...] = (".gitkeep",),
) -> dict[str, Any]:
    """Build a manifest of actual files present inside a dataset directory.

    Records only observed filesystem facts (file names, sizes, optional SHA-256).
    """
    dir_path = Path(directory).expanduser().resolve()
    if not dir_path.exists():
        raise FileNotFoundError(f"Dataset directory does not exist: {dir_path}")
    if not dir_path.is_dir():
        raise NotADirectoryError(f"Expected directory, got file: {dir_path}")

    records: list[FileRecord] = []
    total_bytes = 0
    for item in sorted(p for p in dir_path.rglob("*") if p.is_file()):
        if item.name in exclude_names:
            continue
        size = item.stat().st_size
        total_bytes += size
        digest = compute_sha256(item) if include_hashes else ""
        records.append(
            FileRecord(
                relative_path=item.relative_to(dir_path).as_posix(),
                size_bytes=size,
                size_readable=human_readable_size(size),
                sha256=digest,
            )
        )

    try:
        rel_dir = dir_path.relative_to(get_project_root()).as_posix()
    except ValueError:
        rel_dir = dir_path.name

    return {
        "dataset_id": dataset_id,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "directory_label": rel_dir,
        "file_count": len(records),
        "total_size_bytes": total_bytes,
        "total_size_readable": human_readable_size(total_bytes),
        "status": "FILES_PRESENT" if records else "EMPTY_PENDING_UPLOAD",
        "files": [asdict(record) for record in records],
    }


def save_metadata_json(metadata: dict[str, Any], output_path: str | Path) -> Path:
    """Persist a dataset metadata or manifest dictionary as JSON."""
    return save_json(metadata, output_path)
