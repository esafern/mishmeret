# Plan: three small mends of the guard's questions to git

mishmeret-builder, 2026-12-28. mishmeret-verifier's LOWs of #2984 and #2992; what passes today is on the Board alone
until this is on main and every project's pin has moved.

## The case

1. notes/PLAN-GIT-UNANSWERED.md left two of the guard's questions to git as they were, the worktrees' list and the
   branch checked out, since their silence stops every role but the operator, "whose own the refs are". That reason is not so:
   `guard.refs` can give a ref to another role, and the first project's config does. It needs a git that hangs at one
   later question; none is on the record.
2. A loop over many trees starts a git for each: 353 for a loop over the pins, where the guard before
   notes/PLAN-TREES-AND-NAMES.md started 3. On a busy machine such a loop runs past the hook's 12 s and is refused, with
   nothing wrong in it. Three of the 8,070 commands of our roles in two days are such loops; each passed (#2992).
3. A test of notes/PLAN-GIT-UNANSWERED.md cuts every wait on git to 1 s, the real git's too, so a starved machine turns
   the gate red with nothing wrong. Main's gate went red on 2026-12-27 by a fault of this kind in another test.

## What to build

1. `_checked_out` and `_head` no longer catch the fault, as the three questions before them: main() refuses the call as
   [guard-fault], for the operator too. The ref hook, which asks the first, refuses by its own main().
2. `_linked`: where a folder is the top of a linked worktree, as each pin is, its repository is read from the files that
   git reads there itself, `.git`, `commondir` and the two HEADs. Anything else, a folder within one too, is asked of
   git as before, and so is everything where `GIT_DIR` is set.
3. The cut to 1 s stands in the one test whose git never answers.

## Not built, and why

- The repository of an ordinary clone read from its files too: a guarded tree is asked once a call, and the more of
  git's rules are written again here, the more there is to keep.
- The loop's words, the same folders, judged once for all: the pins are one repository, but a loop can hold others.

## Files

- `mishmeret/role_guard.py`, `tests/test_git_unanswered.py`, `notes/guard-lows/mutations.json`,
  `notes/PLAN-GIT-UNANSWERED.md` (the reason above), `.claude/skills/mutation-drill/manifest.json`.

## Measured

A loop over the 352 pins, through the guard's own entry, the median of three: 2.10 s and 353 starts of git on main at
ff8136a5, 0.40 s and 1 start here; one that writes in each, refused on both sides in the same words, 2.21 and 0.36 s.

## Its limits

- A worktree whose files name a repository that git itself would refuse (another owner's, by `safe.directory`) is named
  here where git would say none. The guard then judges it as that repository's, which refuses more and not less.
