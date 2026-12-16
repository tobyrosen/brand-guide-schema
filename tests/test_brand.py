"""Validate local guides and exercise the README code on the same inputs."""

import json
import subprocess
import unittest
from pathlib import Path
from unittest.mock import mock_open

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")
EXAMPLE = README.split("```python\n", 1)[1].split("\n```", 1)[0]


def read_guide(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


class BrandTests(unittest.TestCase):
    def setUp(self):
        self.guide = read_guide("brand.json")

    def validate(self, error_path=None):
        result = subprocess.run(
            [
                "check-jsonschema",
                "--no-cache",
                "--schemafile",
                "schema.json",
                "--output-format",
                "json",
                "-",
            ],
            cwd=ROOT,
            input=json.dumps(self.guide),
            capture_output=True,
            text=True,
        )
        expected_status = 0 if error_path is None else 1
        self.assertEqual(
            result.returncode, expected_status, result.stderr or result.stdout
        )
        errors = json.loads(result.stdout)["errors"]
        expected_paths = [] if error_path is None else [error_path]
        self.assertEqual([e["path"] for e in errors], expected_paths)

    def read_example(self):
        self.validate()
        # Run the documented snippet with an in-memory brand.json.
        namespace = {"open": mock_open(read_data=json.dumps(self.guide))}
        exec(EXAMPLE, namespace)
        self.assertEqual(
            namespace["primary_color"], self.guide["colors"]["primary"]["hex"]
        )
        self.assertEqual(namespace["voice_tone"], self.guide["voice"]["tone"])
        return namespace

    def test_full_guide(self):
        values = self.read_example()
        self.assertEqual(
            values["primary_usage"], self.guide["colors"]["primary"]["usage"]
        )
        self.assertEqual(values["voice_examples"], self.guide["voice"]["examples"])
        self.assertEqual(values["audience"], self.guide["audience"]["primary"])
        self.assertEqual(values["restrictions"], self.guide["restrictions"])

    def test_minimal_guide(self):
        self.guide = read_guide("examples/minimal.json")
        values = self.read_example()
        self.assertEqual(values["primary_usage"], "")
        self.assertEqual(values["voice_examples"], [])
        self.assertEqual(values["audience"], "")
        self.assertEqual(values["restrictions"], [])

    def test_missing_usage(self):
        del self.guide["colors"]["primary"]["usage"]
        self.assertEqual(self.read_example()["primary_usage"], "")

    def test_missing_examples(self):
        del self.guide["voice"]["examples"]
        self.assertEqual(self.read_example()["voice_examples"], [])

    def test_missing_audience(self):
        del self.guide["audience"]
        self.assertEqual(self.read_example()["audience"], "")

    def test_missing_restrictions(self):
        del self.guide["restrictions"]
        self.assertEqual(self.read_example()["restrictions"], [])

    def test_invalid_dates(self):
        for invalid in ("2025-02-29", "2026-13-01", "2026-1-01"):
            with self.subTest(date=invalid):
                self.guide["last_updated"] = invalid
                self.validate("$.last_updated")

    def test_missing_background(self):
        del self.guide["colors"]["background"]
        self.validate("$.colors")

    def test_empty_typography(self):
        self.guide["typography"] = {}
        self.validate("$.typography")
