"""Reusable filesystem and tabular data validation utilities."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable, Sequence

from fabsense.utils.paths import save_json


@dataclass(frozen=True)
class ValidationIssue:
    """A single validation finding."""

    severity: str  # "ERROR" | "WARNING"
    check: str
    message: str


@dataclass
class ValidationReport:
    """Aggregated validation results with JSON export support."""

    target: str
    issues: list[ValidationIssue] = field(default_factory=list)

    @property
    def errors(self) -> list[ValidationIssue]:
        """Return only ERROR-level findings."""
        return [issue for issue in self.issues if issue.severity == "ERROR"]

    @property
    def warnings(self) -> list[ValidationIssue]:
        """Return only WARNING-level findings."""
        return [issue for issue in self.issues if issue.severity == "WARNING"]

    @property
    def is_valid(self) -> bool:
        """True when no ERROR-level issues exist."""
        return len(self.errors) == 0

    def add_error(self, check: str, message: str) -> None:
        self.issues.append(ValidationIssue(severity="ERROR", check=check, message=message))

    def add_warning(self, check: str, message: str) -> None:
        self.issues.append(ValidationIssue(severity="WARNING", check=check, message=message))

    def merge(self, other: ValidationReport) -> None:
        """Append all issues from another report into this report."""
        self.issues.extend(other.issues)

    def to_dict(self) -> dict[str, Any]:
        """Serialize report summary and issues to a JSON-friendly dictionary."""
        return {
            "target": self.target,
            "is_valid": self.is_valid,
            "error_count": len(self.errors),
            "warning_count": len(self.warnings),
            "issues": [asdict(issue) for issue in self.issues],
        }

    def save_json(self, output_path: str | Path) -> Path:
        """Save report as a JSON file."""
        return save_json(self.to_dict(), output_path)


def validate_directory_exists(directory: str | Path) -> ValidationReport:
    """Verify that a directory exists and is actually a directory."""
    target = Path(directory).expanduser().resolve()
    report = ValidationReport(target=target.name)
    if not target.exists():
        report.add_error("directory_exists", f"Directory does not exist: {target}")
    elif not target.is_dir():
        report.add_error("directory_exists", f"Path exists but is not a directory: {target}")
    return report


def validate_required_files(
    directory: str | Path,
    required_files: Sequence[str],
    *,
    check_non_empty: bool = True,
) -> ValidationReport:
    """Validate that required filenames exist inside ``directory`` and are non-empty."""
    dir_path = Path(directory).expanduser().resolve()
    report = validate_directory_exists(dir_path)
    if not report.is_valid:
        return report

    for filename in required_files:
        candidate = (dir_path / filename).resolve()
        try:
            candidate.relative_to(dir_path)
        except ValueError:
            report.add_error(
                "path_safety",
                f"Required filename escapes target directory: {filename!r}",
            )
            continue

        if not candidate.exists():
            report.add_error("required_file", f"Missing required file: {filename}")
        elif not candidate.is_file():
            report.add_error("required_file", f"Expected file but found directory: {filename}")
        elif check_non_empty and candidate.stat().st_size == 0:
            report.add_error("file_non_empty", f"Required file is empty (0 bytes): {filename}")

    return report


def validate_no_path_traversal(relative_path: str | Path, base_dir: str | Path) -> ValidationReport:
    """Ensure ``relative_path`` resolves inside ``base_dir``."""
    base = Path(base_dir).expanduser().resolve()
    candidate = Path(relative_path)
    resolved = candidate.resolve() if candidate.is_absolute() else (base / candidate).resolve()
    report = ValidationReport(target=str(relative_path))
    try:
        resolved.relative_to(base)
    except ValueError:
        report.add_error(
            "path_traversal",
            f"Path '{relative_path}' resolves outside allowed directory '{base}'.",
        )
    return report


def validate_dataframe_schema(
    df: Any,
    *,
    name: str = "dataframe",
    required_columns: Sequence[str] = (),
    min_rows: int = 1,
    max_missing_fraction: float | None = None,
    check_duplicates: bool = False,
) -> ValidationReport:
    """Validate basic structural invariants on a pandas-like DataFrame.

    Works via duck typing (``columns``, ``__len__``, ``isna``, ``duplicated``) so
    this module remains importable even when pandas is not installed.
    """
    report = ValidationReport(target=name)

    if not hasattr(df, "columns") or not hasattr(df, "__len__"):
        report.add_error(
            "dataframe_type",
            f"Object for '{name}' does not look like a DataFrame (missing columns/len).",
        )
        return report

    row_count = len(df)
    if row_count < min_rows:
        report.add_error(
            "min_rows",
            f"Row count {row_count} is below required minimum {min_rows}.",
        )

    columns = set(df.columns)
    missing_cols = [col for col in required_columns if col not in columns]
    if missing_cols:
        report.add_error(
            "required_columns",
            f"Missing required columns: {missing_cols}",
        )

    if max_missing_fraction is not None:
        if not 0.0 <= max_missing_fraction <= 1.0:
            raise ValueError("max_missing_fraction must be between 0.0 and 1.0.")
        if row_count > 0 and hasattr(df, "isna"):
            missing_ratios = df.isna().mean()
            for col in df.columns:
                ratio = float(missing_ratios[col])
                if ratio > max_missing_fraction:
                    report.add_warning(
                        "missing_fraction",
                        f"Column '{col}' missing ratio {ratio:.2%} exceeds threshold "
                        f"{max_missing_fraction:.2%}.",
                    )

    if check_duplicates and hasattr(df, "duplicated"):
        dup_count = int(df.duplicated().sum())
        if dup_count > 0:
            report.add_warning(
                "duplicate_rows",
                f"Detected {dup_count} duplicate row(s).",
            )

    return report


def validate_label_values(
    values: Iterable[Any],
    allowed_values: Sequence[Any],
    *,
    name: str = "labels",
    allow_null: bool = False,
) -> ValidationReport:
    """Validate that observed label values belong to ``allowed_values``."""
    report = ValidationReport(target=name)
    allowed_set = set(allowed_values)
    unexpected: set[Any] = set()
    null_count = 0

    for val in values:
        if val is None or (isinstance(val, float) and val != val):
            null_count += 1
            continue
        if val not in allowed_set:
            unexpected.add(val)

    if null_count > 0 and not allow_null:
        report.add_error(
            "label_nulls",
            f"Found {null_count} null/NaN value(s) in '{name}'.",
        )
    elif null_count > 0:
        report.add_warning(
            "label_nulls",
            f"Found {null_count} null/NaN value(s) in '{name}' (allowed by config).",
        )

    if unexpected:
        unexpected_sorted = sorted((repr(v) for v in unexpected))
        report.add_error(
            "label_domain",
            f"Unexpected label values in '{name}': {unexpected_sorted}",
        )

    return report
