"""Regresiones de dominio, persistencia y punto de entrada."""

from datetime import date
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from studylog.model import Session, parse_day, summarize
from studylog.storage import load_sessions, save_sessions


class ModelTests(unittest.TestCase):
    def test_summary_orders_topics_by_duration_then_alphabetically(self):
        day = date(2026, 12, 13)
        sessions = [
            Session("Datos", 20, day),
            Session(" Python ", 30, day),
            Session("Datos", 10, day),
            Session("IA", 60, day),
        ]
        self.assertEqual(list(summarize(sessions).items()),
                         [("IA", 60), ("Datos", 30), ("Python", 30)])

    def test_rejects_invalid_dates_without_accepting_other_iso_notation(self):
        for invalid_day in ("20261213", "2026-02-29", "2026-W50-7", "2026-12-13\n"):
            with self.subTest(invalid_day=invalid_day), self.assertRaises(ValueError):
                parse_day(invalid_day)
        self.assertEqual(parse_day("2024-02-29"), date(2024, 2, 29))

    def test_rejects_invalid_duration_and_empty_or_control_character_topic(self):
        day = date(2026, 12, 13)
        for topic, minutes in [("Python", True), ("Python", 0), ("Python", 1441),
                               ("\n ", 20), ("Bucle\nanidado", 15), ("a" * 81, 1)]:
            with self.subTest(topic=topic, minutes=minutes), self.assertRaises(ValueError):
                Session(topic, minutes, day)


class StoreTests(unittest.TestCase):
    def test_roundtrip_preserves_accents_and_empty_store_is_read_only(self):
        with tempfile.TemporaryDirectory() as directory:
            store_path = Path(directory) / "sessions.json"
            self.assertEqual(load_sessions(store_path), [])
            self.assertFalse(store_path.exists())
            sessions = [Session("Visión", 30, date(2026, 12, 13))]
            save_sessions(store_path, sessions)
            self.assertEqual(load_sessions(store_path), sessions)
            self.assertIn("Visión", store_path.read_text(encoding="utf-8"))

    def test_failed_replace_preserves_original_and_removes_temporary_file(self):
        with tempfile.TemporaryDirectory() as directory:
            store_path = Path(directory) / "sessions.json"
            original = [Session("Python", 30, date(2026, 12, 13))]
            save_sessions(store_path, original)
            with patch.object(Path, "replace", side_effect=OSError("cannot replace")):
                with self.assertRaises(OSError):
                    save_sessions(store_path, [])
            self.assertEqual(load_sessions(store_path), original)
            self.assertEqual(set(store_path.parent.iterdir()), {store_path})


class CliTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.store_path = Path(directory.name) / "sessions.json"

    def run_cli(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "studylog", "--store", str(self.store_path), *arguments],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True, text=True, timeout=10,
        )

    def test_cli_add_list_summary_in_separate_processes(self):
        for topic, duration, day in [("Python", "30", "2026-12-13"),
                                      ("IA", "40", "2026-12-12"),
                                      ("Python", "20", "2026-12-14")]:
            result = self.run_cli("add", topic, duration, "--date", day)
            self.assertEqual(result.returncode, 0, result.stderr)
        result = self.run_cli("list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[0], "2026-12-12 | IA | 40 min")
        result = self.run_cli("summary")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(),
                         ["Python: 50 min", "IA: 40 min", "Total: 90 min (3 sesiones)"])

    def test_cli_corrupt_store_is_never_overwritten(self):
        broken_data = b'{"a": 1}'
        self.store_path.write_bytes(broken_data)
        result = self.run_cli("add", "Python", "30", "--date", "2026-12-13")
        self.assertEqual(result.returncode, 1)
        self.assertIn("archivo de sesiones no es válido", result.stderr)
        self.assertEqual(self.store_path.read_bytes(), broken_data)

    def test_cli_rejects_invalid_duration_without_creating_file(self):
        result = self.run_cli("add", "Python", "0")
        self.assertEqual(result.returncode, 1)
        self.assertIn("entre 1 y 1440", result.stderr)
        self.assertFalse(self.store_path.exists())
