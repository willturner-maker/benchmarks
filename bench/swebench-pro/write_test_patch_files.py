#!/usr/bin/env python3
"""Post-generation fix for the Harbor swebenchpro adapter gap.

The adapter parses `test_patch` from the SWE-bench Pro record into
tests/config.json but never writes tests/test_patch.patch, which the
task's test.sh needs for `before_repo_set_cmd` (git apply /tests/test_patch.patch).
Observed on harbor v0.30.0 and main (2026-12-21). This writes the file
from config.json for every task dir under a datasets root.

Usage: python3 write_test_patch_files.py <datasets-root>
"""
import json
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
fixed, skipped = 0, 0
for cfg in sorted(root.glob("*/tests/config.json")):
    data = json.loads(cfg.read_text())
    patch = (data.get("test_patch") or "").strip()
    dest = cfg.parent / "test_patch.patch"
    if not patch:
        skipped += 1
        continue
    if not patch.endswith("\n"):
        patch += "\n"
    dest.write_text(patch)
    fixed += 1
print(f"wrote {fixed} test_patch.patch file(s), skipped {skipped} (no test_patch in config)")
