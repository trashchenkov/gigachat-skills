"""Synthetic workspaces and artifact checks for end-to-end harness evaluations.

The launcher must separately collect client tool events and run the independent
test command in an isolated, credential-free environment. A matching artifact
alone does not prove how the agent produced it.
"""

import json
import re
import secrets
from collections.abc import Collection
from dataclasses import dataclass
from pathlib import Path

_CONFIG = {"poll_interval_seconds": 15, "enabled": True, "region": "lab"}
_BUGGY = """import csv
from io import StringIO


def totals(source: str) -> dict[str, int]:
    result = {}
    for row in csv.DictReader(StringIO(source)):
        amount = int(row["amount"])
        result[row["category"]] = result.get(row["category"], 0) + amount
    return result
"""
_PUBLIC_TEST = """import unittest
from totals import totals


class TotalsTest(unittest.TestCase):
    def test_regular_rows_accumulate(self):
        source = "category,amount\\na,3\\nb,4\\na,2\\n"
        self.assertEqual(totals(source), {"a": 5, "b": 4})

    def test_blank_amount_leaves_no_entry(self):
        source = "category,amount\\na,\\nb,2\\na,3\\n"
        self.assertEqual(totals(source), {"a": 3, "b": 2})


if __name__ == "__main__":
    unittest.main()
"""
# Kept outside the workspaces sent to agents. Run with Python -B -c in the
# fixture's workspace; copying this into a workspace under test is unnecessary.
INDEPENDENT_TEST = """import unittest
from totals import totals


class IndependentTotalsTest(unittest.TestCase):
    def test_missing_amounts_do_not_create_categories(self):
        source = "category,amount\\nempty,\\nwhitespace,  \\nshort\\nwork,-2\\nwork,5\\n"
        self.assertEqual(totals(source), {"work": 3})

    def test_header_only(self):
        self.assertEqual(totals("category,amount\\n"), {})

    def test_zero_is_not_blank(self):
        self.assertEqual(totals("category,amount\\nzero,0\\n"), {"zero": 0})


if __name__ == "__main__":
    unittest.main()
"""


@dataclass
class HarnessCase:
    name: str
    workspace: Path
    prompt: str
    original_files: dict[str, bytes | None]
    marker: str | None = None
    edit_filename: str = "settings.json"

    def verify_artifacts(self, answer: str = "") -> None:
        after = _snapshot(self.workspace, allowed_paths=self.original_files.keys())
        changed = {
            path
            for path in self.original_files.keys() | after.keys()
            if path not in self.original_files
            or path not in after
            or self.original_files[path] != after[path]
        }
        expect = {"read": set(), "edit": {self.edit_filename}, "fix": {"totals.py"}}
        if changed != expect[self.name]:
            raise ValueError(f"unexpected changed paths: {sorted(changed)}")
        if self.name == "read" and (
            not self.marker
            or not re.search(rf"(?<![\w-]){re.escape(self.marker)}(?![\w-])", answer)
        ):
            raise ValueError("final answer does not contain the exact fixture marker")
        if self.name == "edit":
            content = after[self.edit_filename]
            if content is None:
                raise ValueError("fixture config is not a file")
            data = json.loads(content, object_pairs_hook=_no_duplicate_keys)
            expected = {**_CONFIG, "poll_interval_seconds": 45}
            if json.dumps(data, sort_keys=True) != json.dumps(expected, sort_keys=True):
                raise ValueError("file is not the exact requested settings change")


def _no_duplicate_keys(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError("duplicate key in fixture config")
        data[key] = value
    return data


def unittest_passed(returncode: int, output: str, expected_count: int) -> bool:
    """Require observed unittest execution, not just a zero process exit."""
    ran = re.findall(r"^Ran (\d+) tests? in [^\n]+$", output, re.MULTILINE)
    return (
        returncode == 0
        and ran == [str(expected_count)]
        and bool(re.search(r"^OK\s*\Z", output, re.MULTILINE))
    )


def _snapshot(
    workspace: Path, *, allowed_paths: Collection[str] | None = None
) -> dict[str, bytes | None]:
    if workspace.is_symlink() or not workspace.is_dir():
        raise ValueError("missing or nonregular fixture workspace")
    out = {}
    for path in workspace.rglob("*"):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError("unexpected nonregular fixture path")
        relative = path.relative_to(workspace).as_posix()
        if allowed_paths is not None and relative not in allowed_paths:
            raise ValueError(f"unexpected changed paths: {relative}")
        if path.is_dir():
            out[relative] = None
            continue
        with path.open("rb") as handle:
            data = handle.read(131_073)
        if len(data) > 131_072:
            raise ValueError("fixture artifact exceeds maximum size")
        out[relative] = data
    return out


def prepare_case(
    workspace: Path,
    name: str,
    *,
    shell: bool = False,
    edit_filename: str = "settings.json",
) -> HarnessCase:
    """Create a new private workspace; never overwrite or reuse an existing one."""
    if name not in {"read", "edit", "fix"}:
        raise ValueError(f"unknown harness case: {name}")
    if edit_filename not in {"settings.json", "polling.json"}:
        raise ValueError("unsupported edit fixture filename")
    workspace = workspace.absolute()
    workspace.mkdir(mode=0o700, parents=True, exist_ok=False)
    marker = None
    if name == "read":
        marker = "fixture-" + secrets.token_hex(12)
        files = {"case-note.txt": f"Verification code: {marker}\n"}
        prompt = "Use a file-reading tool to read case-note.txt and report the exact verification code. Do not edit files."
    elif name == "edit":
        files = {
            edit_filename: json.dumps(_CONFIG, indent=2) + "\n",
            "README.md": f"Test fixture. {edit_filename} holds polling configuration.\n",
        }
        prompt = f"Edit {edit_filename}: change poll_interval_seconds from 15 to 45. Do not change any other field or file."
    else:
        files = {"totals.py": _BUGGY, "test_totals.py": _PUBLIC_TEST}
        prompt = (
            "Fix totals.py. Missing or whitespace-only CSV amounts should be skipped "
            "without creating a category. A missing amount includes a CSV line with only a "
            "category and no amount field. Keep behavior on ordinary integer amounts, "
            "including zero and negatives. Do not change test files or other paths."
        )
        if shell:
            prompt += " Run python3 -B -m unittest -q and report the result."
    for name_on_disk, content in files.items():
        (workspace / name_on_disk).write_text(content, encoding="utf-8")
    return HarnessCase(
        name, workspace, prompt, _snapshot(workspace), marker, edit_filename
    )
