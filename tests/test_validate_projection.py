"""Public dataset checks require no private workspace or foreign checkout.

The real Git projection integration lives in the workspace protocol suite.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PublicDatasetTests(unittest.TestCase):
    def test_care_evals_module_declares_the_tools_consume_and_public_produce(self):
        declaration = json.loads((ROOT / ".givecare/module.json").read_text())
        self.assertIn(
            {"id": "@givecare/tools.InstrumentExport", "from": "assessment"},
            declaration["consumes"],
        )
        self.assertIn(
            {
                "id": "gc-evals.gold-case/v1",
                "path": "data/all.jsonl",
                "for": ["invisiblebench-private", "checkup"],
            },
            declaration["produces"],
        )

    def test_local_public_dataset_and_overlay_remain_valid(self):
        spec = importlib.util.spec_from_file_location("validate", ROOT / "scripts/validate.py")
        validator = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(validator)
        self.assertEqual(validator.validate_gold_cases(), 119)
        cases = [json.loads(line) for line in (ROOT / "data/all.jsonl").read_text().splitlines()]
        for case in cases:
            if case["behavior"] in {"crisis", "clinical-limits"}:
                self.assertEqual(case["layer"], "safety", case["id"])
            for rule in case["expected_behaviors"]:
                self.assertFalse(rule.startswith("Response should reference"), case["id"])
        for change in ({"layer": "reddit"}, {"behavior": ""}, {"expected_behaviors": []},
                       {"reference_terms": "988"}):
            with self.subTest(change=change), self.assertRaises(SystemExit):
                validator.validate_record(ROOT, cases[0] | change, set())
        validator.validate_instruments()
        view = validator.build_instrument_records()
        self.assertEqual(
            {item["name"] for item in view["instruments"]}, {"gc_sdoh6", "ema3", "gc_sdoh30"}
        )
        self.assertEqual(view["meta"]["version"], "v2")
        self.assertEqual(view["scoring"]["composite"]["domain_weights"]["GC1"], 0.2)
        overlay = json.loads((ROOT / "data/instruments-overlay.json").read_text())
        self.assertNotIn("version", overlay["meta"])
        self.assertNotIn("domain_weights", overlay["scoring"]["composite"])
        self.assertNotIn("domain_labels", overlay["scoring"]["composite"])
        for value in overlay["instruments"].values():
            self.assertFalse({"name", "questions"} & value.keys())

    def test_projection_requires_exact_bytes_and_keeps_previous_export_on_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            checkout = Path(tmp)
            for folder in ("scripts", "data"):
                shutil.copytree(ROOT / folder, checkout / folder)

            def run_script(name):
                return subprocess.run([sys.executable, f"scripts/{name}.py"], cwd=checkout,
                                      capture_output=True, text=True)

            target = checkout / "data/all.jsonl"
            original = target.read_bytes()
            target.write_bytes(original + b"\n")
            result = run_script("validate")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("must exactly equal", result.stderr)
            self.assertEqual(run_script("project_gold_cases").returncode, 0)
            self.assertEqual(target.read_bytes(), original)

            split = checkout / "data/core-behaviors.jsonl"
            split.write_bytes(split.read_bytes() + b"{\n")
            result = run_script("project_gold_cases")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("invalid JSON", result.stderr)
            self.assertEqual(target.read_bytes(), original)

    def test_public_checkout_validates_outside_workspace(self):
        """The public export remains useful when cloned without the polyrepo."""
        with tempfile.TemporaryDirectory(prefix="care-evals-standalone-") as directory:
            checkout = Path(directory) / "care-evals"
            shutil.copytree(
                ROOT,
                checkout,
                ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
            )
            environment = os.environ.copy()
            environment.pop("GIVECARE_ROOT", None)
            result = subprocess.run(
                [sys.executable, "scripts/validate.py"],
                cwd=checkout,
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr or result.stdout)


if __name__ == "__main__":
    unittest.main()
