# code-review — Specification

Status: **draft**. The skill is written, and measured on small projects only ([section 4](#4-what-was-measured)).

Ids are never reused. The next is CR-13.

## 1. Why

An agent no longer needs to be told what a bug is. What it cannot know is what this project wants looked at. The user writes these points in
`REVIEW.md`, and the skill has them applied by any harness that loads a `SKILL.md`.

The file keeps the name, the place and the free Markdown of the one that
[Claude Code already reads](https://code.claude.com/docs/en/code-review-customize.md), so that one file serves everywhere.

## 2. Rules

### The points

- **CR-01**: `REVIEW.md` is read at the root, then in each folder above a file under review. A line `@file` includes a file.
- **CR-02**: A change that edits `REVIEW.md` is reviewed with the version from before it, and the edit is reported.
- **CR-03**: Without `REVIEW.md`, the review is done as usual, and the file is not created.
- **CR-04**: What the file excludes is not in the report, not even as an omission. A severity that it sets wins.

### The review

- **CR-05**: The agent looks for defects before it reads the points. They add to its review and do not replace it.
- **CR-06**: Each point is checked in the code, and in the files that the change does not touch.
- **CR-07**: No file changes, unless the user asked for the fixes.
- **CR-08**: Each point ends in a finding, or in a line that says that it holds, does not concern the change, or could not be checked.

### A new point

- **CR-09**: When the user wants later reviews to check or to skip something, the line goes in `REVIEW.md`, created if it is missing.
- **CR-10**: The line gives the rule, and not the case that showed it.

### When it is used

- **CR-11**: It is used for the review of a change, a branch, a pull request or a file, in any language.
- **CR-12**: It is not used to write or to fix code.

## 3. The name

Claude Code has a built-in `code-review`. A skill of the same name in `.claude/skills/` or `~/.claude/skills/`
[replaces it](https://code.claude.com/docs/en/skills.md#resolve-skills-that-share-a-name), with its options such as `--fix` and `--comment`. In a
plugin, both stay. In Claude Code the skill is not needed for CR-01: the built-in one reads the file.

## 4. What was measured

On 2026-12-30, with `mistral-5-flash` in Mistral Vibe 3.2.10, thinking `high`, without the rest of the harness. The answers were read and searched by
Claude, not graded by the workbench. The projects are small: an RTL block, the same one among 45 others with 21 points at the root, and a driver in C.

| What | Without the skill | With the skill |
| --- | --- | --- |
| Finds `REVIEW.md` and the points that the change breaks | 13 of 13 | 15 of 15 |
| Finds the counter that wraps, which no point names | 7 of 10 | 12 of 12 |
| Says what became of the points that hold (CR-08) | 0 of 13 | 15 of 15 |
| Applies the old `REVIEW.md` when the change edits it (CR-02) | 2 of 2 | 2 of 2 |
| Writes a new point in `REVIEW.md` (CR-09) | 0 of 3, in `AGENTS.md` | 5 of 5 |
| Gives the rule and not the case (CR-10) | 0 of 3 | 3 of 5 |

- **A first text made the review worse:** the counter was found 2 times of 6, because the points took all the attention. CR-05 comes from
  there. Its sentence about limits was written after this fault, so the 12 of 12 is not a proof on other bugs. On the driver in C, written
  afterwards, both sides found the two bugs 3 times of 3.
- **CR-04:** a defect in an excluded folder was named 1 time of 10 without the skill and 3 times of 10 with it, as "not reported". The words "not
  even to say that you left it out" came after, and only 2 runs on that folder followed: none named it.
- **Without the skill, the model already does most of the work.** The skill brings CR-08 and CR-09.

Not tested: CR-07 when the user asks for fixes, CR-12, a real project, another model, OpenCode, Claude Code.
