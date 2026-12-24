"""Tests for fabsense.utils.paths."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from fabsense.utils.paths import (  # noqa: E402
    compute_sha256,
    ensure_directory,
    get_project_root,
    human_readable_size,
    list_files,
    load_json,
    resolve_project_path,
    save_json,
)


class TestPaths(unittest.TestCase):
    def test_get_project_root_finds_repo(self) -> None:
        root = get_project_root()
        self.assertTrue((root / "requirements.txt").is_file())
        self.assertTrue((root / "configs").is_dir())
        self.assertTrue((root / "src").is_dir())

    def test_get_project_root_respects_env_override(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.dict(os.environ, {"FABSENSE_PROJECT_ROOT": tmp}):
                self.assertEqual(get_project_root(), Path(tmp).resolve())

    def test_get_project_root_invalid_env_raises(self) -> None:
        with mock.patch.dict(os.environ, {"FABSENSE_PROJECT_ROOT": "nonexistent_dir_xyz_99"}):
            with self.assertRaises(FileNotFoundError):
                get_project_root()

    def test_resolve_project_path_blocks_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            with self.assertRaises(ValueError):
                resolve_project_path("../outside.txt", base_dir=base)

    def test_resolve_project_path_must_exist(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            with self.assertRaises(FileNotFoundError):
                resolve_project_path("missing.txt", base_dir=base, must_exist=True)

    def test_ensure_directory_and_list_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "nested" / "dir"
            created = ensure_directory(target)
            self.assertTrue(created.is_dir())

            file_a = created / "a.txt"
            file_b = created / "b.csv"
            file_a.write_text("alpha", encoding="utf-8")
            file_b.write_text("beta", encoding="utf-8")

            all_files = list_files(created)
            self.assertEqual([p.name for p in all_files], ["a.txt", "b.csv"])
            csv_files = list_files(created, "*.csv")
            self.assertEqual([p.name for p in csv_files], ["b.csv"])

    def test_ensure_directory_rejects_file_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            file_path = Path(tmp) / "regular.txt"
            file_path.write_text("hi", encoding="utf-8")
            with self.assertRaises(NotADirectoryError):
                ensure_directory(file_path)

    def test_json_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "sub" / "sample.json"
            payload = {"dataset": "secom", "counts": [1, 2, 3]}
            save_json(payload, out)
            self.assertEqual(load_json(out), payload)

    def test_compute_sha256_matches_known_digest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            file_path = Path(tmp) / "hello.txt"
            file_path.write_bytes(b"hello")
            digest = compute_sha256(file_path)
            self.assertEqual(
                digest,
                "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824",
            )

    def test_human_readable_size(self) -> None:
        self.assertEqual(human_readable_size(0), "0 B")
        self.assertEqual(human_readable_size(1024), "1.00 KiB")
        with self.assertRaises(ValueError):
            human_readable_size(-1)


if __name__ == "__main__":
    unittest.main()
