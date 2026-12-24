"""Tests for fabsense.utils.metadata."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from fabsense.utils.metadata import (  # noqa: E402
    build_file_manifest,
    load_dataset_registry,
    save_metadata_json,
)
from fabsense.utils.paths import load_json  # noqa: E402


class TestMetadata(unittest.TestCase):
    def test_load_real_dataset_registry(self) -> None:
        import csv

        registry_path = PROJECT_ROOT / "research" / "dataset_registry.csv"
        with registry_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            assert reader.fieldnames is not None
            for row in reader:
                self.assertNotIn(None, row, f"Unquoted comma shifted columns in row: {row}")
                self.assertEqual(len(row), len(reader.fieldnames))

        entries = load_dataset_registry(registry_path)
        ids = [entry.dataset_id for entry in entries]
        self.assertEqual(ids, ["wm811k", "secom", "eto"])
        for entry in entries:
            self.assertEqual(entry.local_verification_status, "PENDING_UPLOAD")
            self.assertTrue(entry.official_source_url.startswith("http"))
            self.assertTrue(len(entry.expected_files) >= 1)

    def test_load_registry_missing_column_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_csv = Path(tmp) / "bad_registry.csv"
            bad_csv.write_text("dataset_id,display_name\nx,Example\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_dataset_registry(bad_csv)

    def test_build_file_manifest_empty_and_populated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "raw"
            data_dir.mkdir()
            (data_dir / ".gitkeep").write_text("", encoding="utf-8")

            empty_manifest = build_file_manifest(data_dir, dataset_id="secom")
            self.assertEqual(empty_manifest["status"], "EMPTY_PENDING_UPLOAD")
            self.assertEqual(empty_manifest["file_count"], 0)

            sample = data_dir / "sample.data"
            sample.write_bytes(b"1 2 3\n")
            manifest = build_file_manifest(data_dir, dataset_id="secom", include_hashes=True)
            self.assertEqual(manifest["status"], "FILES_PRESENT")
            self.assertEqual(manifest["file_count"], 1)
            self.assertEqual(manifest["total_size_bytes"], 6)
            self.assertEqual(len(manifest["files"][0]["sha256"]), 64)

            out_json = Path(tmp) / "manifest.json"
            save_metadata_json(manifest, out_json)
            loaded = load_json(out_json)
            self.assertEqual(loaded["dataset_id"], "secom")

    def test_build_file_manifest_missing_dir_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            build_file_manifest(Path("does_not_exist_dir_xyz"), dataset_id="wm811k")


if __name__ == "__main__":
    unittest.main()
