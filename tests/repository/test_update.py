"""Tests of scripts/update_from_workbench.py, with real git repositories and no network."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = "scripts/update_from_workbench.py"
HARNESS = {"AGENTS.md": "one\n", "skills/a/SKILL.md": "a\n", "agents/b.md": "b\n"}
# Plays the part of the tests of this repository.
CHECK = """import pathlib, unittest
class Check(unittest.TestCase):
    def test_rules(self):
        self.assertNotIn("bad", pathlib.Path("AGENTS.md").read_text())
"""
ENVIRONMENT = {**{name: value for name, value in os.environ.items() if not name.startswith("GIT_")},
               "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
               **{f"GIT_{who}_{what}": value for who in ("AUTHOR", "COMMITTER")
                  for what, value in (("NAME", "A"), ("EMAIL", "a@example.com"))}}


def git(folder, *command):
    return subprocess.run(["git", *command], cwd=folder, env=ENVIRONMENT, check=True, capture_output=True,
                          text=True).stdout


def commit(root, files, removed=()):
    for name in removed:
        (root / name).unlink()
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)
    git(root, "add", "-A")
    git(root, "commit", "-qm", "x")


class Update(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name).resolve()
        self.bench, self.origin, self.clone = root / "bench", root / "origin", root / "clone"
        for repository, place in ((self.bench, "inputs/harness/"), (self.origin, "")):
            links = repository / place / ".opencode"
            links.mkdir(parents=True)
            (links / "agents").symlink_to("../agents")
            git(repository, "init", "-q", "-b", "main")
            commit(repository, {place + name: text for name, text in HARNESS.items()})
        (self.origin / "scripts").mkdir()
        shutil.copy(ROOT / SCRIPT, self.origin / SCRIPT)
        commit(self.origin, {"README.md": "mine\n", "agents/.gitkeep": "", "tests/repository/test_check.py": CHECK})
        git(root, "clone", "-q", str(self.origin), str(self.clone))

    def change_bench(self, files=None, removed=()):
        """Changes the harness in the workbench."""
        commit(self.bench, {f"inputs/harness/{name}": text for name, text in (files or {"AGENTS.md": "two\n"}).items()},
               [f"inputs/harness/{name}" for name in removed])

    def run_script(self, *options):
        done = subprocess.run([sys.executable, SCRIPT, "--workbench", str(self.bench), *options], cwd=self.clone,
                              env=ENVIRONMENT, capture_output=True, text=True)
        return done.returncode, done.stdout + done.stderr

    def assertUntouched(self):
        self.assertEqual(git(self.clone, "branch", "--format=%(refname:short)").split(), ["main"])
        self.assertEqual(git(self.clone, "status", "--porcelain"), "")

    def test_prepares_a_branch_and_pushes_nothing(self):
        self.change_bench({"AGENTS.md": "two\n", "agents/c.md": "c\n"}, removed=["agents/b.md"])
        before = git(self.origin, "for-each-ref")
        code, shown = self.run_script()
        self.assertEqual(code, 0, shown)
        self.assertEqual(git(self.origin, "for-each-ref"), before)
        self.assertEqual(git(self.clone, "show", "--name-status", "--format=", "--no-renames").splitlines(),
                         ["M\tAGENTS.md", "D\tagents/b.md", "A\tagents/c.md"])
        self.assertEqual((self.clone / ".opencode/agents").readlink(), Path("../agents"))
        self.assertEqual(git(self.clone, "status", "--porcelain"), "")
        name = git(self.clone, "branch", "--show-current").strip()
        self.assertEqual(name, "harness-" + git(self.bench, "rev-parse", "--short=7", "HEAD").strip())
        self.assertIn(f"git push -u origin {name}", shown)
        self.assertIn("already there", self.run_script()[1])

    def test_starts_from_the_published_version(self):
        self.change_bench()
        commit(self.origin, {"README.md": "newer\n"})
        self.assertEqual(self.run_script()[0], 0)
        self.assertEqual((self.clone / "README.md").read_text(), "newer\n")

    def test_takes_another_branch_when_asked(self):
        git(self.bench, "switch", "-qc", "trial")
        self.change_bench()
        self.assertIn("Nothing to do", self.run_script()[1])
        self.assertUntouched()
        self.assertEqual(self.run_script("--branch", "trial")[0], 0)

    def test_accepts_several_versions_at_once(self):
        for text in ("two\n", "three\n"):
            self.change_bench({"AGENTS.md": text})
        self.assertEqual(self.run_script()[0], 0)

    def test_never_overwrites_a_change_made_here(self):
        self.change_bench()
        commit(self.origin, {"AGENTS.md": "changed here\n", "skills/new/SKILL.md": "new\n"})
        code, shown = self.run_script()
        self.assertEqual(code, 2)
        self.assertIn("  AGENTS.md\n  skills/new/SKILL.md\n", shown)
        self.assertNotIn("agents/", shown)
        self.assertUntouched()

    def test_refuses_a_secret_without_showing_it(self):
        secret = "ghp_" + "a1B2" * 9
        self.change_bench({"AGENTS.md": f"two\n{secret}\n"})
        code, shown = self.run_script()
        self.assertEqual(code, 2)
        self.assertIn("AGENTS.md, line 2", shown)
        self.assertNotIn(secret, shown)
        self.assertUntouched()

    def test_keeps_the_work_in_progress(self):
        self.change_bench()
        (self.clone / "README.md").write_text("draft\n")
        self.assertEqual(self.run_script()[0], 2)
        self.assertEqual((self.clone / "README.md").read_text(), "draft\n")

    def test_does_not_say_to_push_when_the_tests_fail(self):
        self.change_bench({"AGENTS.md": "bad\n"})
        code, shown = self.run_script()
        self.assertEqual(code, 1)
        self.assertIn("The tests fail", shown)
        self.assertNotIn("git push", shown)


if __name__ == "__main__":
    unittest.main()
