"""Tests for fabsense.utils.validation."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from fabsense.utils.paths import load_json  # noqa: E402
from fabsense.utils.validation import (  # noqa: E402
    validate_dataframe_schema,
    validate_directory_exists,
    validate_label_values,
    validate_no_path_traversal,
    validate_required_files,
)


class _DummySeries:
    def __init__(self, values: list[object]) -> None:
        self._values = values

    def sum(self) -> int:
        return sum(1 for v in self._values if v)


class _DummyMissingFrame:
    def __init__(self, means: dict[str, float]) -> None:
        self._means = means

    def mean(self) -> dict[str, float]:
        return self._means


class _DummyDataFrame:
    def __init__(
        self,
        columns: list[str],
        row_count: int,
        missing_means: dict[str, float] | None = None,
        dup_flags: list[bool] | None = None,
    ) -> None:
        self.columns = columns
        self._row_count = row_count
        self._missing_means = missing_means or {col: 0.0 for col in columns}
        self._dup_flags = dup_flags or [False] * row_count

    def __len__(self) -> int:
        return self._row_count

    def isna(self) -> _DummyMissingFrame:
        return _DummyMissingFrame(self._missing_means)

    def duplicated(self) -> _DummySeries:
        return _DummySeries(self._dup_flags)


class TestValidation(unittest.TestCase):
    def test_validate_directory_exists(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ok = validate_directory_exists(tmp)
            self.assertTrue(ok.is_valid)
            bad = validate_directory_exists(Path(tmp) / "missing")
            self.assertFalse(bad.is_valid)

    def test_validate_required_files_and_save_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ok.csv").write_text("a,b\n1,2\n", encoding="utf-8")
            (root / "empty.csv").write_text("", encoding="utf-8")

            report = validate_required_files(
                root,
                ["ok.csv", "empty.csv", "missing.csv", "../escape.csv"],
                check_non_empty=True,
            )
            self.assertFalse(report.is_valid)
            self.assertEqual(len(report.errors), 3)

            out = root / "report.json"
            report.save_json(out)
            loaded = load_json(out)
            self.assertEqual(loaded["error_count"], 3)

    def test_validate_no_path_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(validate_no_path_traversal("sub/file.csv", tmp).is_valid)
            self.assertFalse(validate_no_path_traversal("../secret.env", tmp).is_valid)

    def test_validate_dataframe_schema(self) -> None:
        df = _DummyDataFrame(
            columns=["f1", "f2"],
            row_count=10,
            missing_means={"f1": 0.1, "f2": 0.8},
            dup_flags=[False] * 8 + [True, True],
        )
        report = validate_dataframe_schema(
            df,
            name="secom_sample",
            required_columns=["f1", "f3"],
            min_rows=5,
            max_missing_fraction=0.5,
            check_duplicates=True,
        )
        self.assertFalse(report.is_valid)
        self.assertEqual(len(report.errors), 1)
        self.assertEqual(len(report.warnings), 2)

    def test_validate_dataframe_schema_bad_threshold_raises(self) -> None:
        df = _DummyDataFrame(columns=["f1"], row_count=1)
        with self.assertRaises(ValueError):
            validate_dataframe_schema(df, max_missing_fraction=1.5)

    def test_validate_label_values(self) -> None:
        self.assertTrue(validate_label_values([-1, 1, -1], [-1, 1]).is_valid)
        bad = validate_label_values([-1, 2, None], [-1, 1])
        self.assertFalse(bad.is_valid)
        self.assertEqual(len(bad.errors), 2)
        allowed_null = validate_label_values([-1, float("nan")], [-1, 1], allow_null=True)
        self.assertTrue(allowed_null.is_valid)
        self.assertEqual(len(allowed_null.warnings), 1)


if __name__ == "__main__":
    unittest.main()
