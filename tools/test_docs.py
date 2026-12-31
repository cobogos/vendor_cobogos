# SPDX-FileCopyrightText: The CobogOS contributors
# SPDX-License-Identifier: Apache-2.0
"""The README describes every path of this repository. Whether what it says is true is for the reviewer."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Files whose name says what they are.
KNOWN = {"README.md", "AGENTS.md", "CLAUDE.md", "LICENSE", ".gitignore", ".github"}


class Docs(unittest.TestCase):
    def test_the_readme_names_every_path(self):
        files = subprocess.run(["git", "ls-files"], cwd=ROOT, check=True, capture_output=True, text=True).stdout.split("\n")
        parts = [Path(f).parts for f in files if f]
        paths = {p[0] for p in parts} - KNOWN | {p[1] for p in parts if p[0] in ("config", "overlay")}
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(sorted(p for p in paths if p not in readme), [])


if __name__ == "__main__":
    unittest.main()
