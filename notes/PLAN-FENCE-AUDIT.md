# Plan: the fence's five small changes, from the full audit

mishmeret-builder, 2026-12-31. The first of the three fixes of Board #232 A. NOT BUILT: Board #233 asks whether the
build is made outside the fence (Board #199). The findings and how each was shown are in a private file on this
machine, which the operator's #3084 names; this repository is public, so this plan, its log, its reviews, its tests
and its mutations say what is built and never how the fence was passed.

## The case

The full audit of 2026-12-30 confirmed, one step at a time and on scratch files, that a role which acts against its
owner has ways to write outside its fence. No recorded command does so, and no role is known to have tried. The reviewer
decided that it blocks 1.0, whose scope promises that the fence works for every kind of role (Board #232).

## What to build

1. FILES WRITTEN WHERE A ROLE CAN WRITE TOO. One helper in board.py opens them: a temporary file is always a new one,
   a lock is never a link. `record_session`, `record_usage` and `budget_notice` use it, for five opens in all. A
   leftover of the same name is taken away first, so a crash in mid-write stops no later one, as now. A lock that is
   refused is an OSError, which board_hook.py and statusline.py take already.
2. THE HAND'S COPY OF A PLAN, AND THE GATE'S RECORD OF WHAT RAN, in the state folder in place of scratch: hand.py's
   `land`, land.py's `run_pytest`. A role's own land.py inside a fence cannot write in the state folder, and a project
   may have none: there the record stays where it is. A fenced role's gate moves no main by itself.
3. IN THE FENCE, `<board_dir>/sessions` and `<state_dir>/closing/<role>` are open by what is in them, no longer by the
   folders' own entries, as the temp folder is already. A start makes `sessions`, which a role could then not make (it
   makes `closing/<role>` already). `prune_sessions` takes nothing away where the folder is a link.
4. THE HAND ASKS GIT WHETHER ITS OBJECTS ARE SOUND before it merges and before it makes a pin: `git fsck`. An unsound
   one refuses both, with git's words.
5. THE HAND REFUSES A DOOR WITH NO ROLE anything that it would do. `--check`, which opens such a door, asks for what
   the hand never does, and gets its answer as now.

README's Limits get one paragraph, in general words: what the fence leaves open (a push over HTTPS until the push key
stands, `ps`, the sockets of the temp area, the verifier's session outside it, and the start line that setup prints,
which makes none).

## What was measured

`git fsck` as the audit names it, on the main clone (26,246 objects): 1.3 and 1.6 s, and EXIT 8, for a `.DS_Store` that
the Finder left in `refs/`. Read plainly, it would refuse every landing of ours. The first project's repository (105,709
objects) has one too: exit 8, 26.8 s. Git gives its findings as bits: 8 is the refs' alone; on a scratch repository an
unsound object gave 3, a missing one 2, the stray file 8, a sound repository 0. So the hand leaves out
the bit 8 and refuses any other. The option that skips the refs is not used: older gits do not know it.

A code landing asks twice, once for the merge and once for the pin: about 3 s of the 300 that land.py waits for the hand
(HAND_REPLY). Ours is the only project with a hand. The first project's would add about a minute to each landing, within
the 300 s; that is said in REFERENCE.md, for the day it takes one.

## Not in it

- The audit's finding on one answer that serves two landings: the reviewer decides it (Board #232).
- What the audit left for maintenance, the readers of a damaged file among them.
- What each change leaves, and what was not run: in a private file, which the REQUEST to the verifier names.

## Files

- mishmeret/board.py: the helper, its five uses, `prune_sessions`.
- mishmeret/fence.py: the two folders in `profile`, `sessions` made in `start`.
- mishmeret/hand.py: `land`, `pin`, `run`, and the question to git.
- mishmeret/land.py: `run_pytest`.
- README.md (Limits), docs/REFERENCE.md (the fence, the hand).
- tests/test_fence.py, tests/test_hand.py; notes/fence/mutations-audit.json and its row in the mutation drill's manifest
  (Board #80 A).

## Its tests

One row for each change at the least, each shown red with its rule taken out:
- 1 and 2: the file that must stay as it is, read after the program outside has written.
- 3: rows in CLOSED for the two folders' own entries; the rows in OPEN for the files in them stay as they are, and the
  first session's file of a new Board is written inside; the prune with a link in the folder's place.
- 4: a landing and a pin over an unsound object, refused and main unmoved; the same with the object put back, made; and
  made with a stray file in `refs/`.
- 5: a door with no role, refused, and nothing written; `--check` still answers.

The rows of 3 run only outside a fence. The rest runs in either.

## What a project brings at its pin move

Nothing in its config or settings. A fence is written again at each start of its role, so 3 holds from the next start
on. A hand takes the new pin by itself.