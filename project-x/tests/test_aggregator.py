"""Tests for Project X aggregator helpers (no managed-repo writes)."""

from __future__ import annotations

import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "aggregator"))

import aggregate  # noqa: E402


class TestAggregator(unittest.TestCase):
    def test_file_record_hash_and_fraction(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = pathlib.Path(td) / "STATE.md"
            p.write_text("# State\n22/28 rows done\n", encoding="utf-8")
            rec = aggregate.file_record(p)
            self.assertEqual(rec["heuristic_first_fraction"], {"done": 22, "total": 28})
            self.assertEqual(len(rec["sha256"]), 64)

    def test_s2_probe_shape(self) -> None:
        probe = aggregate.s2_probe()
        self.assertIn("model_routes", probe)
        self.assertIn("qualified_versions", probe)
        # installed 2.4.5 must NOT be silently qualified
        if probe.get("opencode_installed_version") == "opencode v2.4.5":
            self.assertNotIn("opencode v2.4.5", probe.get("qualified_versions", []))

    def test_registry_parses(self) -> None:
        import tomllib

        data = tomllib.loads((ROOT / "registry" / "erp-projects.toml").read_text(encoding="utf-8"))
        self.assertEqual(len(data["projects"]), 1)
        self.assertEqual(len(data["projects"][0]["board_files"]), 4)


if __name__ == "__main__":
    unittest.main()
