"""Shared utilities for FabSense (paths, metadata, logging, reproducibility, validation)."""

from fabsense.utils.logging_utils import get_logger, setup_logger
from fabsense.utils.metadata import (
    DatasetMetadata,
    FileRecord,
    build_file_manifest,
    get_dataset_config,
    load_dataset_registry,
    save_metadata_json,
)
from fabsense.utils.paths import (
    compute_sha256,
    ensure_directory,
    get_project_root,
    human_readable_size,
    list_files,
    load_json,
    load_yaml,
    resolve_project_path,
    save_json,
    save_yaml,
)
from fabsense.utils.reproducibility import (
    collect_environment_snapshot,
    get_git_commit_hash,
    save_run_manifest,
    set_global_seed,
)
from fabsense.utils.validation import (
    ValidationIssue,
    ValidationReport,
    validate_dataframe_schema,
    validate_directory_exists,
    validate_label_values,
    validate_no_path_traversal,
    validate_required_files,
)

__all__ = [
    "DatasetMetadata",
    "FileRecord",
    "ValidationIssue",
    "ValidationReport",
    "build_file_manifest",
    "collect_environment_snapshot",
    "compute_sha256",
    "ensure_directory",
    "get_dataset_config",
    "get_git_commit_hash",
    "get_logger",
    "get_project_root",
    "human_readable_size",
    "list_files",
    "load_dataset_registry",
    "load_json",
    "load_yaml",
    "resolve_project_path",
    "save_json",
    "save_metadata_json",
    "save_run_manifest",
    "save_yaml",
    "set_global_seed",
    "setup_logger",
    "validate_dataframe_schema",
    "validate_directory_exists",
    "validate_label_values",
    "validate_no_path_traversal",
    "validate_required_files",
]
