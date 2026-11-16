"""An installed directory is not evidence of skill use by the agent."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verification"))
from opencode_eval import check_skill_use


class SkillEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        folder = self.root / "gigachat-sdk-chat"
        folder.mkdir()
        (folder / "SKILL.md").write_text("skill instructions")

    def event(self, tool, args, output=""):
        return {
            "part": {
                "tool": tool,
                "state": {"status": "completed", "input": args, "output": output},
            }
        }

    def test_directory_alone_is_not_evidence(self):
        with self.assertRaises(ValueError):
            check_skill_use([], self.root, ["gigachat-sdk-chat"])

    def test_old_global_skill_is_rejected(self):
        event = self.event(
            "skill",
            {"id": "gigachat-sdk-chat"},
            "Base directory for this skill: /old/global/gigachat-sdk-chat",
        )
        with self.assertRaises(ValueError):
            check_skill_use([event], self.root, ["gigachat-sdk-chat"])

    def test_body_without_relevant_reference_is_rejected(self):
        event = self.event(
            "skill",
            {"id": "gigachat-sdk-chat"},
            "Base directory for this skill: " + str(self.root / "gigachat-sdk-chat"),
        )
        with self.assertRaises(ValueError):
            check_skill_use([event], self.root, ["gigachat-sdk-chat"])

    def test_body_and_reference_from_selected_source_are_accepted(self):
        events = [
            self.event(
                "skill",
                {"id": "gigachat-sdk-chat"},
                "Base directory for this skill: "
                + str(self.root / "gigachat-sdk-chat"),
            ),
            self.event(
                "read",
                {"path": str(self.root / "gigachat-sdk-chat/references/chat.md")},
            ),
        ]
        result = check_skill_use(events, self.root, ["gigachat-sdk-chat"])
        self.assertIn("gigachat-sdk-chat", result["loaded"])


if __name__ == "__main__":
    unittest.main()
