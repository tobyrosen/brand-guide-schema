"""Catch local paths if the configuration templates are regenerated."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PublicConfigTests(unittest.TestCase):
    def test_no_home_paths_in_config_comments(self):
        for name in (".pre-commit-config.yaml", "typos.toml"):
            lines = (ROOT / name).read_text(encoding="utf-8").splitlines()
            for n, line in enumerate(lines, 1):
                if line.lstrip().startswith("#") and any(
                    part in line for part in ("~/", "/Users/", "/home/")
                ):
                    self.fail(f"{name}:{n}: home directory in comment")
