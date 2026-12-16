"""Validate local guides and exercise the README code on the same inputs."""

import json
import re
import runpy
import shutil
import subprocess
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import mock_open

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")
EXAMPLE = README.split("```python\n", 1)[1].split("\n```", 1)[0]
EXAMPLE_PATH = ROOT / "examples" / "read_brand.py"


def read_guide(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


SCHEMA = read_guide("schema.json")
TYPES = {
    "object": dict,
    "array": list,
    "string": str,
    "integer": int,
    "boolean": bool,
}


def error_paths(value, schema, path="$"):
    """Apply the keywords used by schema.json in the dependency-free CI job."""
    unsupported = schema.keys() - {
        "$schema",
        "$id",
        "title",
        "description",
        "type",
        "enum",
        "pattern",
        "format",
        "required",
        "properties",
        "additionalProperties",
        "minProperties",
        "items",
        "minItems",
    }
    if unsupported or schema.get("format") not in (None, "date"):
        raise ValueError(f"Unsupported schema rule at {path}: {schema}")

    expected = TYPES[schema["type"]]
    # JSON integers include integral floats, but never booleans.
    if expected is int and isinstance(value, float) and value.is_integer():
        value = int(value)
    if type(value) is not expected:
        yield path
        return

    if "enum" in schema and value not in schema["enum"]:
        yield path
    if isinstance(value, str):
        if "pattern" in schema and not re.search(schema["pattern"], value):
            yield path
        if schema.get("format") == "date":
            try:
                canonical = date.fromisoformat(value).isoformat()
            except ValueError:
                canonical = None
            if value != canonical:
                yield path
    elif isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            yield path
        for index, item in enumerate(value):
            yield from error_paths(item, schema["items"], f"{path}[{index}]")
    elif isinstance(value, dict):
        if len(value) < schema.get("minProperties", 0):
            yield path
        for key in schema.get("required", []):
            if key not in value:
                yield path
        properties = schema.get("properties", {})
        extra = schema.get("additionalProperties", True)
        if extra is False and value.keys() - properties.keys():
            yield path
        for key, item in value.items():
            rule = properties.get(key, extra)
            if isinstance(rule, dict):
                yield from error_paths(item, rule, f"{path}.{key}")


class BrandTests(unittest.TestCase):
    def setUp(self):
        self.guide = read_guide("brand.json")

    def validate(self, error_path=None):
        expected_paths = [] if error_path is None else [error_path]
        self.assertEqual(list(error_paths(self.guide, SCHEMA)), expected_paths)

        # Supplemental CI installs the pinned CLI and checks the same cases.
        if shutil.which("check-jsonschema"):
            self.validate_with_cli(expected_paths)

    def validate_with_cli(self, expected_paths):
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
            check=False,  # Invalid guides must exit with status 1.
            cwd=ROOT,
            input=json.dumps(self.guide),
            capture_output=True,
            text=True,
        )
        expected_status = 1 if expected_paths else 0
        self.assertEqual(
            result.returncode, expected_status, result.stderr or result.stdout
        )
        errors = json.loads(result.stdout)["errors"]
        self.assertEqual([e["path"] for e in errors], expected_paths)

    def read_example(self):
        self.validate()
        self.assertEqual(EXAMPLE, EXAMPLE_PATH.read_text(encoding="utf-8").rstrip())
        namespace = runpy.run_path(
            str(EXAMPLE_PATH),
            init_globals={"open": mock_open(read_data=json.dumps(self.guide))},
        )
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
