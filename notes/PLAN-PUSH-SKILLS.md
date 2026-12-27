# Plan: the push skill says how a push is scanned, commit by commit, by one sha

mishmeret-builder, 2026-12-27, on the reviewer's "fold in the push skills" (#31) and Board #126 A, part 2 (when a push
needs the reviewer's word), which #168 A set to be planned again after the fence. Its design is answered
(notes/design/push-word-2026-12-20.md, conditions 1 to 6). REVISED on the verifier's READY ONCE REVISED (#2860): a
change to our lane check, in the first form, gave way to its one command, which reads more and needs no code.

## The case

A push publishes every commit in its range, for good. The shipped skill (mishmeret-push-and-pin, "The push") says who
may push and what git form is refused. It does not say that the range is scanned, or how.

1. A PROJECT WITH NO SHARED CORE IS TOLD OF NO SCAN. The scan is in the core's operator section alone, which only a
   project with the Board, landing, sessions and start_reads parts gets. A project without them has the skill and no
   more, whether its repository is public or not.
2. THE SCAN THE CORE NAMES MISSES A LINE THAT IS ADDED AND THEN TAKEN OUT. `--range A..B` of our lane check reads `git
   diff A..B`, the net difference. A line that one commit adds and a later one removes is not in it, and is published.
   Run on a scratch repository: the check passes it. The record of the projects that run Mishmeret holds the case; where
   is on the Board alone (#2859).
3. THE SKILL'S OWN FORM MOVES. It offers "a branch by name", or "the gated sha with `HEAD:refs/heads/...`"; HEAD and a
   branch are both read when the push runs, so a landing between the scan and the push rides along unscanned. The first
   project met it on 2026-10-09, and its own skill, operator-push, has pushed by the sha since.
4. TWO TEXTS DISAGREE ON THE WORD. Since 2026-12-23 the first project pushes its main to its private origin with no word,
   by its reviewer's standing decision and behind its own push check. Its skill has to say that the shared one is wrong.

Our own record: 80 pushes in origin/main's reflog and what is not pushed yet, 2,591 commits: no hit, by either scan.

## What to build

1. THE SKILL'S "THE PUSH": the word and the one thing that lifts it (the design's conditions 1 to 3, the hook's own form
   and the checks the class waits on among them), then five steps by one full sha: take it; list what goes; scan it; a
   hit goes to the reviewer; push it by the sha and read it back. A new branch and a tag go by the same steps.
2. THE SCAN IS ONE COMMAND, in step 3: `git log -p --remerge-diff --format=fuller` of the range into `grep`, with a file
   of names in the operator's scratchpad. It reads each commit's lines, message, paths and author, and what a merge
   itself adds. An empty file of names finds nothing and reads as clean, so the step says to look at the file first.
   The range is `origin/<main>..<sha>`, never `--not --remotes=origin`: a branch deleted at the remote is remembered
   here after a fetch, and hid its commits from the scan (the verifier's #2870, LOW 1).
3. The skill's description says the scan and the sha, in place of "a branch by name".
4. README, "Words used here", Operator: the word "given for each push or once for a class of them" (condition 4).
5. THE CORE'S OPERATOR SECTION POINTS AT THE SKILL for the push, and keeps no second text of it (condition 4, bought by
   #126 A). The operator writes it (the lanes), for the same landing.

6. THE PIN BUMP'S STEP 3 GETS ITS OTHER HALF (#432; the reviewer's Board #210 A): a value the new commit retires changes
   in the bump's own commit; step 6's `--tools` run, by the new pin, names it (run by the verifier).
7. A PUSH THAT THE SESSION'S OWN PERMISSION CHECK STOPS is the reviewer's to type, with the line for it (the operator's
   #2867: it happened on 2026-12-26, to a push approved and scanned).

## Not built

- The lane check's `--range` read commit by commit (the first form). Each of our commits passes the lane check on its own
  lines and message before it is made (`land.py commit`), and the push's scan is the skill's now. What is left to it at
  a push was a FAIL on 57 of 81 ranges with nothing in them, mostly for a rule newer than they are.
- The range listed again just before the push, as #31 asks. By a fixed sha it cannot change under the scan.
- A shipped script. One command does it, and each project's names are its own.
- A scan in the pre-push hook: a project adds one by `guard.push_check`.

## What it does not see

- What is inside a binary file; its path is read.
- An address nobody listed. In our repository the lane check reads any address, at each commit.
- A name joined to another word by letters, digits or an underscore (`-w`). Without `-w` a short name is a hit
  inside longer words.
- Anything, where git itself fails: the exit is grep's, 1. The step says to read git's own error.

## Measured

- The command on each planted shape: a line added then taken out, a message, a path, a folded path, an author, a file
  that is not UTF-8, a merge's own line: each a hit. A clean range: none.
- On our whole record, with the home folder, the login and the local roster as the names: no hit.
- WITHOUT `LC_ALL=C`, in a UTF-8 locale, macOS's grep passes over a line with a byte that is no text, and says no hit.
  Linux and Windows are not measured.

## Files

- mishmeret/skills/mishmeret-push-and-pin/SKILL.md
- mishmeret/briefs/operator.md (the operator's, for the same landing)
- README.md
- tests/test_shipped_skills.py
- notes/push-skills/mutations.json, and its row in .claude/skills/mutation-drill/manifest.json (Board #80 A)
- tests/conftest.py (CLAUDE_CONFIG_DIR kept out of the tests: the first landing from a Claude role's fence was red for it)
- notes/PLAN-PUSH-SKILLS.md, notes/LOG.md, notes/STATE-mishmeret-builder.md

## Tests

- The command is taken from the skill's own text and run on each shape above, and on a deleted branch still remembered,
  in a UTF-8 locale. Eight rows, each RED at its own shape.
- The names, options and lessons the skill uses: the tests that were there.

## After the landing

- The operator: what it brings.
- Girsa/girsa-operator: cut operator-push to its particulars (its hook, its words' prefix, its rewrite, going public).
- The normalizer's operator, by ours, since our Board does not reach it: the skill at its next pin move, and its brief's
  push line.
