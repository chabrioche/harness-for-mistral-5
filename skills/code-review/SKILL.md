---
name: code-review
description: Reviews code in any language, RTL and firmware included, and applies the points that the user wrote in REVIEW.md. Use it when the user asks to review, check or proofread a change, a branch, a pull request or a file, and when they want every later review to look at something more or to stop reporting something. Not for writing or fixing code.
---

# Code review

Review as you know how: this skill does not say what a bug is. It adds the points of the user, which are in `REVIEW.md`, and makes the
report say what became of each one.

## 1. Your own review first

Look for the defects before you read `REVIEW.md`, and note them. A list of points draws the attention: the bug that nobody wrote down is the one
that gets lost. For each value that the change stores, counts or compares, ask what happens at its limits, and when an input changes at the wrong
moment.

## 2. Then the points of the user

- **Where:** `REVIEW.md` at the root of the repository, then the one of each folder above a file under review. The second adds to the
  first, for its folder only. A line that holds only `@` and a file name includes that file.
- **Which version:** if the change edits one of these files, apply the version from before the change, for example with
  `git show main:REVIEW.md`, and report the edit. A change does not choose how it is reviewed. If there was no version before, apply the new
  one and say so.
- **No `REVIEW.md`:** go on without it. Do not create it.
- Check each point in the code, not from memory. Many need a file that the change does not touch, such as a document, a bench or a
  constraint.
- What `REVIEW.md` says not to report stays out of the report, even when it is a real defect: do not mention it at all,
  not even to say that you left it out. A severity that it sets wins over yours.
- Change no file, unless the user asked for the fixes too.

## 3. Report

The findings of both steps together, the most serious first. Each has `path:line`, what goes wrong and when, and the point of `REVIEW.md` that it breaks, if any.

Then, when there is a `REVIEW.md`, one line for the points that hold, one for those that do not concern this change, and one for those
that you could not check, with the reason. Name each point in a few words. Every point is either in a finding or in one of these lines, so that
the user sees that none was forgotten.

## Add a point

When the user wants later reviews to check something, or to stop reporting something, write it in `REVIEW.md`, at the root or in the folder that it
concerns. Create the file if it is missing. It is free Markdown:

```markdown
# Review instructions

## Always check

- A new register is described in `docs/registers.md`, with the same reset value as in the RTL.

## Do not report

- Anything under `rtl/gen/`.
```

Write the rule and not the case that showed it: "a counter has a comment", not "`idle_q` has a comment". One point is one line that a reviewer can
answer with yes or no. If the file already has a point on the subject, change that one. Show the user
the line that you wrote.
