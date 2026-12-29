from __future__ import annotations

import shutil
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from scripts.install_skills import main


class InstallerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.project = root / "project"
        self.home = root / "home"
        self.project.mkdir()
        self.home.mkdir()
        self.source = Path(__file__).resolve().parents[1] / "skills"

    def run_installer(self, *args: str) -> tuple[int, str]:
        output = StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            status = main(["--project", str(self.project), *args], source=self.source, home=self.home)
        return status, output.getvalue()

    def test_plan_creates_nothing(self) -> None:
        self.assertEqual(self.run_installer("prompt-improver-saburo")[0], 0)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_apply_copies_all_references_and_openai_metadata(self) -> None:
        names = ("prompt-improver-saburo", "engineering-delivery-shiro")
        self.assertEqual(self.run_installer("--apply", *names)[0], 0)
        for name in names:
            src = self.source / name
            dst = self.project / ".agents/skills" / name
            expected = {p.relative_to(src): p.read_bytes() for p in src.rglob("*") if p.is_file()}
            self.assertEqual(expected, {p.relative_to(dst): p.read_bytes()
                                        for p in dst.rglob("*") if p.is_file()})

    def test_all_cursor_only_and_idempotent(self) -> None:
        status, _ = self.run_installer("--layout", "cursor", "--all", "--apply")
        self.assertEqual(status, 0)
        self.assertFalse((self.project / ".agents").exists())
        status, output = self.run_installer("--layout", "cursor", "--all", "--apply")
        self.assertEqual(status, 0)
        self.assertEqual(output.count("SKIP "), 5)

    def test_different_destination_blocks_all_and_preserves_data(self) -> None:
        dst = self.project / ".agents/skills/prompt-optimizer"
        dst.mkdir(parents=True)
        (dst / "SKILL.md").write_text("custom", encoding="utf-8")
        self.assertEqual(self.run_installer("--apply", "prompt-optimizer", "engineering-delivery-shiro")[0], 1)
        self.assertEqual((dst / "SKILL.md").read_text(), "custom")
        self.assertFalse((dst.parent / "engineering-delivery-shiro").exists())

    def test_alternate_project_layout_blocks_duplicate(self) -> None:
        dst = self.project / ".cursor/skills/prompt-optimizer"
        shutil.copytree(self.source / "prompt-optimizer", dst)
        self.assertEqual(self.run_installer("--apply", "prompt-optimizer")[0], 1)
        self.assertFalse((self.project / ".agents").exists())

    def test_existing_user_skill_blocks_project_duplicate(self) -> None:
        dst = self.home / ".agents/skills/prompt-optimizer"
        shutil.copytree(self.source / "prompt-optimizer", dst)
        self.assertEqual(self.run_installer("--apply", "prompt-optimizer")[0], 1)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_manual_rule_blocks_equivalent_skill(self) -> None:
        rule = self.project / ".cursor/rules/tensaku-jiro.mdc"
        rule.parent.mkdir(parents=True)
        rule.write_text("custom rule", encoding="utf-8")
        self.assertEqual(self.run_installer("--apply", "japanese-text-editor")[0], 1)
        self.assertEqual(rule.read_text(), "custom rule")
        self.assertFalse((self.project / ".agents").exists())

    def test_legacy_shiro_name_blocks_duplicate(self) -> None:
        legacy = self.project / ".cursor/skills/engineering-delivery-saburo"
        legacy.mkdir(parents=True)
        self.assertEqual(self.run_installer("--apply", "engineering-delivery-shiro")[0], 1)
        self.assertFalse((self.project / ".agents").exists())

    def test_linked_target_is_blocked(self) -> None:
        outside = Path(self.temp.name) / "outside"
        outside.mkdir()
        try:
            (self.project / ".agents").symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest("symlinks unavailable")
        self.assertEqual(self.run_installer("--apply", "prompt-optimizer")[0], 1)
        self.assertEqual(list(outside.iterdir()), [])

    def test_source_contains_local_credentials_name_stops_without_writes(self) -> None:
        src = Path(self.temp.name) / "sources"
        shutil.copytree(self.source / "prompt-optimizer", src / "prompt-optimizer")
        (src / "prompt-optimizer/.env").write_text("fictional fixture", encoding="utf-8")
        self.source = src
        status, output = self.run_installer("--apply", "prompt-optimizer")
        self.assertEqual(status, 1)
        self.assertIn("credential-like path", output)
        self.assertNotIn("fictional fixture", output)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_source_link_stops_before_copying(self) -> None:
        src = Path(self.temp.name) / "sources"
        shutil.copytree(self.source / "prompt-optimizer", src / "prompt-optimizer")
        outside = Path(self.temp.name) / "private-fixture"
        outside.write_text("fictional fixture", encoding="utf-8")
        try:
            (src / "prompt-optimizer/link.md").symlink_to(outside)
        except OSError:
            self.skipTest("symlinks unavailable")
        self.source = src
        self.assertEqual(self.run_installer("--apply", "prompt-optimizer")[0], 1)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_unknown_name_rejected_without_writes(self) -> None:
        self.assertEqual(self.run_installer("--apply", "../not-a-skill")[0], 1)
        self.assertEqual(list(self.project.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
