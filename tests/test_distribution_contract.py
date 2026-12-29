from pathlib import Path
import re
import unittest

from scripts.validate_skills import _frontmatter


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


class DistributionContractTests(unittest.TestCase):
    def test_portable_frontmatter_no_cursor_only_fields(self):
        for file in SKILLS.glob("*/SKILL.md"):
            with self.subTest(file=file.name):
                meta, _ = _frontmatter(file.read_text(encoding="utf-8"))
                self.assertIsNotNone(meta)
                self.assertFalse(set(meta) & {"paths", "globs", "disable-model-invocation", "icon", "color"})

    def test_relative_skill_links_resolve_inside_skill(self):
        for file in SKILLS.glob("*/SKILL.md"):
            for link in re.findall(r"\]\((references/[^)#\s]+)(?:#[^)]*)?\)", file.read_text(encoding="utf-8")):
                with self.subTest(file=file.parent.name, link=link):
                    target = (file.parent / link).resolve()
                    self.assertTrue(target.is_relative_to(file.parent.resolve()))
                    self.assertTrue(target.is_file())

    def test_manual_rule_remains_manual_and_body_matches(self):
        rule = ROOT / "cursor/rules/tensaku-jiro.mdc"
        editor = SKILLS / "japanese-text-editor/SKILL.md"
        rule_fields, rule_body = _frontmatter(rule.read_text(encoding="utf-8"))
        _, editor_body = _frontmatter(editor.read_text(encoding="utf-8"))
        self.assertEqual(rule_fields, {"alwaysApply": "false"})
        heading = "## 入力と編集範囲"
        self.assertEqual(rule_body.split(heading, 1)[1].split("<!--", 1)[0].strip(),
                         editor_body.split(heading, 1)[1].strip())


if __name__ == "__main__":
    unittest.main()
