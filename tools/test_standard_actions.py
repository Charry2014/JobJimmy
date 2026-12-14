"""Keep the agent command card in step with the scripts it documents."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CARD = ROOT / "Documentation" / "Agent-Reference" / "Standard-Actions.md"
JOBFLOW = ROOT / "CV" / "Scripts" / "jobflow.py"


class StandardActionsCard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.card = CARD.read_text(encoding="utf-8")
        cls.source = JOBFLOW.read_text(encoding="utf-8")

    def test_every_jobflow_command_is_on_the_card(self):
        commands = re.findall(r'commands\.add_parser\("([a-z-]+)"', self.source)
        self.assertGreaterEqual(len(commands), 8)
        for name in commands:
            self.assertIn(f"jobflow.py {name}", self.card, f"jobflow command '{name}' missing from the card")

    def test_every_jobflow_option_is_on_the_card(self):
        options = set(re.findall(r'add_argument\("(--[a-z-]+)"', self.source))
        self.assertIn("--accept-layout", options)
        for option in options:
            self.assertIn(option, self.card, f"jobflow option {option} missing from the card")

    def test_scripts_named_on_the_card_exist(self):
        for script in set(re.findall(r"(?:CV/Scripts|tools)/[a-z_]+\.py", self.card)):
            self.assertTrue((ROOT / script).is_file(), f"{script} named on the card does not exist")

    def test_card_is_referenced_by_the_entry_points(self):
        for path in ("AGENTS.md", ".kilo/rules/project.md", ".kilo/skills/tailor-cv/SKILL.md",
                     ".kilo/skills/write-cover-letter/SKILL.md", ".kilo/skills/create-application/SKILL.md",
                     ".kilo/skills/prepare-send-files/SKILL.md"):
            self.assertIn("Standard-Actions.md", (ROOT / path).read_text(encoding="utf-8"), path)


if __name__ == "__main__":
    unittest.main()
