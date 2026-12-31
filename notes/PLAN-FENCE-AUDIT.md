# Plan: the fence's five small changes, from the full audit

mishmeret-builder, 2026-12-31. The first of the three fixes of Board #232 A, built outside the fence (Board #233 A).
Reviewed: READY ONCE REVISED (#3090; notes/reviews/fence-audit-plan-2026-12-31.md), revised here. BUILT
on `builder-fence-audit`. The findings and how each was shown are in private files on this machine, which #3084 and
#3090 name; this repository is public, so this plan, its log, its reviews, its tests and its mutations say what is built
and never how the fence was passed.

## The case

The full audit of 2026-12-30 confirmed, one step at a time and on scratch files, that a role which acts against its
owner has ways to write outside its fence. No recorded command does so, and no role is known to have tried. The reviewer
decided that it blocks 1.0, whose scope promises that the fence works for every kind of role (Board #232).

## What to build

1. FILES WRITTEN WHERE A ROLE CAN WRITE TOO, five opens in board.py: `record_session` two, `budget_notice` two,
   `record_usage` one. The three temporary files are made by `tempfile.mkstemp`, always new, as fence.py's
   `no_first_questions` does, with a prefix that keeps the names the fence opens (`usage.json.`). The two locks are
   opened by one function: no link followed, nothing waited for, nothing cut short (slots.py's `_open` is nearly it).
   `budget_notice` takes its own OSError and says nothing, as `cpu_notice` does, so a refused lock costs the budget's
   line alone and not the time's and the CPU's.
2. THE HAND'S COPY OF A PLAN, AND THE GATE'S RECORD OF WHAT RAN, in the state folder in place of scratch: hand.py's
   `land`, land.py's `run_pytest`; the folder is made where it is missing. The record stays where it is in two cases,
   told by `fence.inside()` and by the config, never by a write that failed: a role's own land.py inside a fence,
   which cannot write there and whose gate moves no main by itself, and a project with no `state_dir`. More places of
   this kind were found at the review: past the words of #232, so asked, and Board #234 A puts the two small ones here:
   the ref hook's try of git (`symbolic_ref_seen`) and setup's read of a config before it is written (`refused`). Each
   makes its folder in the repository's own `.git`, which every such project has and no fence opens.
3. IN THE FENCE, `<board_dir>/sessions` and `<state_dir>/closing/<role>` are open by what is in them, no longer by the
   folders' own entries, as the temp folder is already. A start makes both, and refuses one that is a link, as
   `make_home` does for the home's own. `prune_sessions` takes nothing away where the folder is a link.
4. THE HAND ASKS GIT WHETHER ITS OBJECTS ARE SOUND: `git fsck --no-dangling --no-progress <sha>`, in `land` before the
   verdict and the lane check are read and again before the merge, and in `pin`. An unsound one refuses, with git's
   words. The commit is named: with none, git also reads every worktree's branches, logs and index, and calls the
   repository unsound while another role commits (the review's MEDIUM 1, run). A fault is asked about once more, since
   git's own tidying can look like one, and no answer in 80 s is a refusal like any other (the build's check, #3098).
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

With the commit named (the verifier's runs): 1.6 s here and 31.6 s on the first project's, exit 8 on both; the same
unsound objects found; beside other roles that commit and add, none of 592 answers wrong, where the form with no commit
gave 18 of 294 and 44 of 278.

A code landing asks three times, twice for the merge and once for the pin: about 5 s of the 300 that land.py waits for
the hand (HAND_REPLY). Ours is the only project with a hand. The first project's would add about a minute and a half to
each landing, within the 300 s; that is said in REFERENCE.md, for the day it takes one.

## Not in it

- The audit's finding on one answer that serves two landings: the reviewer decides it (Board #232).
- What the audit left for maintenance, the readers of a damaged file among them.
- What each change leaves, the review's LOW 5 among it, and what was not run: in the private files.

## Files

- mishmeret/board.py: the locks' function, the five opens, `prune_sessions`.
- mishmeret/fence.py: the two folders in `profile`, made and looked at in `start`.
- mishmeret/hand.py: `land`, `pin`, `run`, and the question to git.
- mishmeret/land.py: `run_pytest`.
- mishmeret/ref_hook.py: `symbolic_ref_seen`; mishmeret/setup_project.py: `refused` (Board #234 A).
- README.md (Limits), docs/REFERENCE.md (the fence, the hand; and that a `sessions` folder taken away while a fenced
  session runs costs that session its hook's lines until its next start).
- tests/test_fence.py, tests/test_hand.py; notes/fence/mutations-audit.json and its row in the mutation drill's manifest
  (Board #80 A).

## Its tests

One row for each change at the least, each shown red with its rule taken out:
- 1: the file that must stay as it is, read after the program outside has written; a lock that would be waited for is
  refused at once; and with the budget's lock refused, the hook still says the time.
- 2: where each file was made, in the state folder; inside a fence and with no `state_dir`, as today; a missing state
  folder is made.
- 3: rows in CLOSED for the two folders' own entries; the rows in OPEN for the files in them stay as they are, and the
  first session's file of a new Board is written inside; no start with a link in either folder's place, nor a prune.
- 4: a landing and a pin over an unsound object, refused and main unmoved; the same with the object put back, made; made
  with a stray file in `refs/`; and made while another worktree's branch names a commit that is not there.
- 5: a door with no role, refused, and nothing written; `--check` still answers.

The rows of 3 run only outside a fence. The rest runs in either.

## What a project brings at its pin move

Nothing in its config or settings. A fence is written again at each start of its role, so 3 holds from the next start
on. A hand takes the new pin by itself.