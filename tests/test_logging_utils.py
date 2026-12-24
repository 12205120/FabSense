"""Tests for fabsense.utils.logging_utils."""

from __future__ import annotations

import logging
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from fabsense.utils.logging_utils import get_logger, setup_logger  # noqa: E402


class TestLoggingUtils(unittest.TestCase):
    def test_setup_logger_writes_file_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            logger_name = "fabsense.test_idempotent"
            logger1 = setup_logger(
                logger_name,
                level="INFO",
                log_dir=tmp,
                log_filename="unit.log",
                console=False,
                reset_handlers=True,
            )
            handler_count = len(logger1.handlers)
            logger2 = setup_logger(
                logger_name,
                level="INFO",
                log_dir=tmp,
                log_filename="unit.log",
                console=False,
                reset_handlers=False,
            )
            self.assertIs(logger1, logger2)
            self.assertEqual(len(logger2.handlers), handler_count)

            logger1.info("hello log")
            for h in list(logger1.handlers):
                h.flush()
                h.close()
                logger1.removeHandler(h)

            log_text = (Path(tmp) / "unit.log").read_text(encoding="utf-8")
            self.assertIn("hello log", log_text)
            self.assertIn("INFO", log_text)

    def test_invalid_level_raises(self) -> None:
        with self.assertRaises(ValueError):
            setup_logger("fabsense.test_bad_level", level="NOT_A_LEVEL", console=False)

    def test_get_logger_namespaces(self) -> None:
        logger = get_logger("validation")
        self.assertIsInstance(logger, logging.Logger)
        self.assertEqual(logger.name, "fabsense.validation")
        root_ns = get_logger("fabsense")
        self.assertEqual(root_ns.name, "fabsense")


if __name__ == "__main__":
    unittest.main()
