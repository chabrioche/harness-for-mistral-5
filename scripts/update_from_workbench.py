"""Brings the harness tested in Harness Workbench to this repository, on a new branch. It never pushes.

Run: python3 scripts/update_from_workbench.py
"""

import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKBENCH = "https://github.com/chabrioche/harness-workbench.git"
FOLDER = "inputs/harness"
# Keeps an empty folder in git: it says nothing to an agent.
KEEPER = ".gitkeep"
# Only formats that nothing else has, so that an alert is worth reading.
SECRETS = re.compile(
    rb"\bsk-(?:ant|proj|svcacct|admin)-[\w-]{20,}|\bgh[pousr]_[A-Za-z0-9]{36}|\bgithub_pat_\w{60}|\bglpat-[\w-]{20}"
    rb"|\b(?:AKIA|ASIA)[A-Z0-9]{16}\b|\bAIza[\w-]{35}|\bxox[abprs]-[A-Za-z0-9-]{20}|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----")


class Problem(Exception):
    """What the user can fix. Its message is shown as it is."""


def git(folder, *command, text=True):
    done = subprocess.run(["git", *command], cwd=folder, stdin=subprocess.DEVNULL, capture_output=True)
    if done.returncode:
        raise Problem(f"git {command[0]} failed in {folder}: {done.stderr.decode(errors='replace').strip()}")
    return done.stdout.decode() if text else done.stdout


def tree(repository, ref, folder=""):
    """The files of a folder at this version, as {path: (mode, hash of the content)}."""
    files = {}
    for line in git(repository, "ls-tree", "-r", "-z", "--full-tree", f"{ref}:{folder}").split("\0"):
        if line:
            fields, path = line.split("\t", 1)
            mode, _, content = fields.split()
            files[path] = mode, content
    return files


def every_version(workbench, branch):
    """Each content that a file of the harness has had in the workbench, as (path, hash)."""
    log = git(workbench, "-c", "core.quotepath=off", "log", "-m", "--format=", "--raw", "--no-abbrev", "--no-renames",
              f"--relative={FOLDER}", branch, "--", FOLDER)
    lines = (line.split("\t", 1) for line in log.splitlines() if line.startswith(":"))
    return {(path, fields.split()[3]) for fields, path in lines}


def write(path, mode, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    if mode == "120000":
        path.symlink_to(content.decode())
    else:
        path.write_bytes(content)
        path.chmod(0o755 if mode == "100755" else 0o644)


def update(source, branch):
    if git(ROOT, "status", "--porcelain"):
        raise Problem("This repository has changes that are not committed. Commit them or put them aside first.")
    git(ROOT, "fetch", "--quiet", "origin", "main")
    with tempfile.TemporaryDirectory() as folder:
        workbench = Path(folder) / "workbench.git"
        git(folder, "clone", "--quiet", "--bare", "--", source, str(workbench))
        commit = git(workbench, "rev-parse", "--short=7", f"refs/heads/{branch}").strip()
        new = tree(workbench, commit, FOLDER)
        roots = {path.split("/")[0] for path in new}
        # Only what the harness contains: the README, the plugin and the tests belong to this repository.
        old = {path: file for path, file in tree(ROOT, "origin/main").items()
               if path.split("/")[0] in roots and os.path.basename(path) != KEEPER}
        if old == new:
            print(f"Nothing to do: main already has the harness of the workbench, at its commit {commit}.")
            return 0

        known = every_version(workbench, branch)
        if changed := [path for path, (_, content) in old.items() if (path, content) not in known]:
            raise Problem("These files were changed here, and not in the workbench:\n"
                          + "".join(f"  {path}\n" for path in changed)
                          + "Bring these changes to the workbench and test them there, then try again.")
        contents = {path: git(workbench, "cat-file", "blob", content, text=False) for path, (_, content) in new.items()}
        if secrets := [f"  {path}, line {content.count(bytes([10]), 0, found.start()) + 1}"
                       for path, content in contents.items() for found in SECRETS.finditer(content)]:
            raise Problem("This looks like a secret. Remove it from the workbench, and revoke it:\n" + "\n".join(secrets))

    name = f"harness-{commit}"
    if git(ROOT, "branch", "--list", name):
        raise Problem(f"The branch {name} is already there. Push it, or delete it to start again.")
    git(ROOT, "switch", "--quiet", "--no-track", "--create", name, "origin/main")
    # Everything goes first, so that a folder can become a link, and the reverse.
    if old:
        git(ROOT, "rm", "--quiet", "--", *old)
    for path, (mode, _) in new.items():
        write(ROOT / path, mode, contents[path])
    git(ROOT, "add", "--force", "--", *new)
    git(ROOT, "commit", "--quiet", "-m", f"Update the harness\n\nFrom Harness Workbench, at its commit {commit}.")
    print(git(ROOT, "show", "--stat", "--format=%s%n", "HEAD"), flush=True)

    tests = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests/repository"], cwd=ROOT)
    if tests.returncode:
        print(f"\nThe tests fail: do not push the branch {name}.", file=sys.stderr)
        return 1
    print(f"\nThe branch {name} is ready, and nothing was pushed. Read the changes with `git show`, then:\n"
          f"  git push -u origin {name}\n"
          "Open a pull request. Once it is merged, the projects that use the plugin update themselves.")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Bring the harness tested in Harness Workbench here, on a new branch.")
    parser.add_argument("--workbench", default=WORKBENCH, help="its address or its folder (default: %(default)s)")
    parser.add_argument("--branch", default="main", help="its branch (default: %(default)s)")
    options = parser.parse_args()
    try:
        return update(options.workbench, options.branch)
    except Problem as problem:
        print(f"Error: {problem}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
