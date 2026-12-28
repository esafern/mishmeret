# Plan: a git that gives the guard no answer is not a no

mishmeret-builder, 2026-12-27. The operator's #2981, from the audit session; what passes today is on the Board alone
until this is on main and every project's pin has moved.

## The case

The guard asks git which repository a folder is in. A git that did not answer in its time, or could not be started, was
read as "no repository here", and what is judged by that answer went on. Before the piece of
notes/PLAN-TREES-AND-NAMES.md git was asked again and again, so the hook's own limit ended such a call first, refused.
That piece keeps the answer for one judgment, so git is asked once and the limit is not reached: a
regression of that piece. It was found by the audit's probe. No case of it on the record was looked for: a git stuck for 10 s is rare.

## What to build

The three questions whose silence was read as a no - a folder's repository, a repository's refs, whether a file is
tracked - no longer catch the fault. It reaches the hook's main(), which refuses the call as [guard-fault] and names it.
git's own no, by its exit status, is read as before: a clone and the first command in it go on in one line.

## Not built, and why

- A git that answers with an error, read as no repository: as notes/PLAN-AUDIT-LOWS.md gives it. A folder that is not
  there yet and a git that fails have the same exit status.
- The other two questions, the worktrees' list and the branch checked out: their silence is refused already for every
  role but the operator. (The reason first given, that the refs are the operator's own, was not so: `guard.refs` can
  give one to another role. Built in notes/PLAN-GUARD-LOWS.md.)
- A shorter wait than 10 s: the hook's limit is 12.

## Files

- `mishmeret/role_guard.py`, `tests/test_git_unanswered.py`, `notes/git-unanswered/mutations.json`,
  `.claude/skills/mutation-drill/manifest.json`.

## What it costs

Where git answers, nothing: the same questions, asked as often. A machine without git has every write by a file tool
refused; a project run with Mishmeret has git.

## Measured

The audit's probe, on copies, with a git that sleeps 30 s: the guard before the regression refuses, main lets through,
this build refuses, for a git command and for a file tool, with one guarded tree and with three.
