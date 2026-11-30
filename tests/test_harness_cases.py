"""Offline tests for the shared harness fixtures and artifact gates."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verification"))
from harness_cases import INDEPENDENT_TEST, prepare_case, unittest_passed


class HarnessCaseTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def test_read_requires_exact_unprompted_marker_and_read_only_tree(self):
        case = prepare_case(self.root / "trial", "read")
        self.assertIsNotNone(case.marker)
        self.assertNotIn(str(case.marker), case.prompt)
        with self.assertRaisesRegex(ValueError, "marker"):
            case.verify_artifacts("Looks good")
        with self.assertRaisesRegex(ValueError, "exact"):
            case.verify_artifacts(f"Code: {case.marker}-extra")
        case.verify_artifacts(f"Code: {case.marker}")
        (case.workspace / "new.txt").touch()
        with self.assertRaisesRegex(ValueError, "changed paths"):
            case.verify_artifacts(f"Code: {case.marker}")

    def test_edit_rejects_noop_and_wrong_fields(self):
        case = prepare_case(self.root / "trial", "edit")
        config = case.workspace / "settings.json"
        with self.assertRaisesRegex(ValueError, "changed paths"):
            case.verify_artifacts()
        original = json.loads(config.read_text())
        config.write_text(json.dumps({**original, "poll_interval_seconds": 45.0}))
        with self.assertRaisesRegex(ValueError, "exact"):
            case.verify_artifacts()
        config.write_text(
            json.dumps({**original, "poll_interval_seconds": 45, "enabled": False})
        )
        with self.assertRaisesRegex(ValueError, "exact"):
            case.verify_artifacts()
        config.write_text(
            '{"poll_interval_seconds":45,"enabled":false,"enabled":true,"region":"lab"}'
        )
        with self.assertRaisesRegex(ValueError, "duplicate"):
            case.verify_artifacts()
        config.write_text(json.dumps({**original, "poll_interval_seconds": 45}))
        case.verify_artifacts()

    def test_fixture_exposes_bug_and_repaired_code_passes_public_and_independent_tests(
        self,
    ):
        case = prepare_case(self.root / "trial", "fix", shell=True)
        self.assertIn("unittest", case.prompt)

        def run(*args):
            return subprocess.run(
                [sys.executable, "-B", *args],
                cwd=case.workspace,
                capture_output=True,
                text=True,
                env={},
                check=False,
                timeout=10,
            )

        before = run("-m", "unittest", "-q")
        self.assertEqual(before.returncode, 1)
        self.assertIn("ValueError", before.stderr)
        module = case.workspace / "totals.py"
        module.write_text(
            module.read_text().replace(
                '        amount = int(row["amount"])',
                '        if not (row["amount"] or "").strip():\n'
                "            continue\n"
                '        amount = int(row["amount"])',
            )
        )
        case.verify_artifacts()
        for args, count in (
            (("-m", "unittest", "-q"), 2),
            (("-c", INDEPENDENT_TEST), 3),
        ):
            result = run(*args)
            self.assertTrue(
                unittest_passed(
                    result.returncode, result.stdout + result.stderr, count
                ),
                result.stderr,
            )
        (case.workspace / "test_totals.py").write_text("# changed a test")
        with self.assertRaisesRegex(ValueError, "changed paths"):
            case.verify_artifacts()

    def test_missing_or_truncated_test_output_is_not_a_pass(self):
        self.assertFalse(unittest_passed(0, "", 2))
        self.assertFalse(unittest_passed(0, "Ran 0 tests in 0.00s\nOK\n", 2))
        self.assertFalse(unittest_passed(0, "Ran 2 tests in 0.00s\n", 2))
        self.assertFalse(unittest_passed(1, "Ran 2 tests in 0.00s\nOK\n", 2))
        self.assertTrue(unittest_passed(0, "Ran 2 tests in 0.00s\n\nOK\n", 2))

    def test_use_neutral_filename_if_client_protects_settings_json(self):
        case = prepare_case(self.root / "trial", "edit", edit_filename="polling.json")
        self.assertIn("polling.json", case.prompt)
        config = case.workspace / "polling.json"
        config.write_text(config.read_text().replace("15", "45"))
        case.verify_artifacts()

    def test_rejects_reuse_and_symlinks(self):
        case = prepare_case(self.root / "trial", "read")
        with self.assertRaises(FileExistsError):
            prepare_case(case.workspace, "edit")
        (case.workspace / "link").symlink_to(self.root)
        with self.assertRaisesRegex(ValueError, "nonregular"):
            case.verify_artifacts(f"Code: {case.marker}")


if __name__ == "__main__":
    unittest.main()
