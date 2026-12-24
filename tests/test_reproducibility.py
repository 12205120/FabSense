"""Tests for fabsense.utils.reproducibility."""

from __future__ import annotations

import os
import random
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from fabsense.utils.paths import load_json  # noqa: E402
from fabsense.utils.reproducibility import (  # noqa: E402
    collect_environment_snapshot,
    save_run_manifest,
    set_global_seed,
)


class TestReproducibility(unittest.TestCase):
    def test_set_global_seed_is_repeatable(self) -> None:
        status = set_global_seed(123, deterministic=True, set_hash_seed=True)
        self.assertTrue(status["python_random"])
        self.assertEqual(os.environ["PYTHONHASHSEED"], "123")
        seq1 = [random.randint(0, 10_000) for _ in range(5)]

        set_global_seed(123)
        seq2 = [random.randint(0, 10_000) for _ in range(5)]
        self.assertEqual(seq1, seq2)

    def test_negative_seed_raises(self) -> None:
        with self.assertRaises(ValueError):
            set_global_seed(-5)

    def test_collect_environment_snapshot(self) -> None:
        snap = collect_environment_snapshot(tracked_packages=("nonexistent-pkg-xyz",))
        self.assertIn("python_version", snap)
        self.assertIn("platform", snap)
        self.assertIsNone(snap["packages"]["nonexistent-pkg-xyz"])

    def test_save_run_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            seed_status = set_global_seed(42)
            out = save_run_manifest(
                run_name="smoke check/01",
                config={"seed": 42},
                output_dir=tmp,
                seed_status=seed_status,
                extra={"note": "unit test"},
            )
            self.assertTrue(out.is_file())
            data = load_json(out)
            self.assertEqual(data["run_name"], "smoke check/01")
            self.assertEqual(data["config"]["seed"], 42)
            self.assertEqual(data["extra"]["note"], "unit test")
            self.assertIn("environment", data)

    def test_empty_run_name_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                save_run_manifest("   ", {}, tmp)


if __name__ == "__main__":
    unittest.main()
