# land.py's release of main's hold, on the config it started with, and said when it fails

girsa-verifier's REQUEST (Mishmeret's Board message #5, from the first project's #3764 of 2026-11-30). Whether and
when was the reviewer's: Board #7, "do it first but first explain better, pins etc", explained in this role's session
(the log's M36).

## The case

A project runs `land.py` through its shim, from its pin: the worktree's shim reads the worktree's config, runs the
Mishmeret commit that config names (`mishmeret_commit`, checked out under `.pins/`), and sets `MISHMERET_CONFIG` to that
config's path. Mishmeret's own roles do too: its `.claude/mishmeret.json` pins 8f6ee49, and its `.claude/land.py` and
`.claude/board/board.py` are shims (mishmeret-verifier's LOW 1 - this plan's first text said Mishmeret's own roles
were out of the case; they are not, and the first project's #3794 met it for Mishmeret's own worktrees: "roles[0]:
unknown on_call").

A landing takes the Board's hold, rebases the branch on main, gates, merges and releases. When main has moved its pin
since the branch was made and brought a config key the branch's older pin does not know (the first project's case:
`guard.tools`), the rebase puts that newer config into the worktree. The release then ran as a new `board.py` process
(land.py:119-122 at main d00cbdf), which read the config afresh with the old reader - "unknown tools" - and exited 2.
`_held` (land.py:296-306) printed that output and never read its status: the landing reported done, main stayed held,
and every later landing of every role was refused until someone ran `board.py release --role ROLE` by hand. A release
can also fail for another reason (the Board's folder unwritable, the hold taken over), and that too was unsaid.

How often (mishmeret-verifier's count, read-only): the first project's board.jsonl names the case 5 times (#723, #737,
#3731, #3764, #3929, each girsa-verifier's landing from an older worktree), each met on a copy, never live: its Board
has 1,254 holds and 1,129 releases, and each of the 125 holds without their own release was followed by the same
role's next hold within 1,117 s. Mishmeret's Board has 7 and 7.

## The change

- D1. `board()` runs board.py's `main` in land.py's own process (`import board`, the house's way: board_hook,
  keepalive_due, the status line, board_server), its output captured as before, so the hold and the release read the
  config land.py read at its start: `config.load` reads a file once per process and path (config.py:219-232), and the
  path is the same `MISHMERET_CONFIG`. A rebase cannot change it. The import is inside the same `try` (LOW 2: board.py
  reads the config's Board part at its import, and a project may have the landing part without it). A fault in the
  Board's code, its import too, is returned as a status with its text, as a process's was - never raised.
- D2. `_held` reads the release's status, and its caller says what stands when only the release failed:
  - after a step that passed, a failed release is said - `MAIN IS STILL HELD by ROLE: the release failed (exit N) -
    every later landing is refused until board.py release --role ROLE is run` - and `Refused` is raised, so land.py
    exits 2, its sentence the caller's (NOTE 1, LOW 3):
    - a landing: "the branch is LANDED on main - do not land it again";
    - a main-tree code commit (land.py:273, the operator's; the hold is for its gate alone and the commit comes after):
      "the gate passed but the commit is NOT made, its names unstaged - commit again once main is free". CHOSEN: the
      commit is refused - the `Refused` meets the commit's own `except` path, which unstages its names (land.py
      :288-296). Main's code committed and left main held, unsaid; committing and then saying it would need a second
      path through that function for one case;
  - after a step that failed, the same line is said and the step's own error is the one raised.
- D3. The shipped skill mishmeret-landing: step 1 (the main-tree commit) and step 3 (the landing) each say it.

Weighed and not taken: the release through the project's own Board shim in the main tree (main's pin, main's config) -
it needs land.py to know the project's shim path, which it does not, and a main tree whose pin worktree is missing
would fail it the same way. D2 alone (the reviewer's #7 A) leaves main held in the case itself; D1 removes the case, D2
says the rest.

## The measure (a prototype of D1-D3 in the worktree; the brief's Python)

1. The two tests below on main's land.py (d00cbdf): both RED - the first on a `TypeError` (main's `_held` takes no
   `finished`), the second "DID NOT RAISE Refused". The case's own RED is m1's below, and main's body under the new
   signature's (mishmeret-verifier's check): `_held` returns, main still held, `ConfigError: ... unknown a_newer_key`.
   (Before the review's revision, without `finished`, test 1 on main's code was that same RED.)
2. On the prototype: both GREEN.
3. Eight mutations, each alone in a copy of the tree, each RED:
   - m1, `board()` a new process again (main's body): the case reproduced - `unknown a_newer_key`, now said and
     refused by D2;
   - m2, the release's status not read after a step that passed: both tests;
   - m3, the failure not said: both tests;
   - m4, a fault in the Board's code raised, not returned: the OSError escapes;
   - m5, the import outside the `try` (LOW 2): `ConfigError: ... has no board part` escapes;
   - m6, stderr not captured (NOTE 2): the Board's own refusal, "ex-builder does not hold main", is lost;
   - m7, the landing's sentence not given: "the branch is LANDED" missing;
   - m8, the main-tree commit's sentence not given: "the commit is NOT made" missing.
4. The suite: 248 collected, 248 passed (246 and the two new tests).

The case run end to end - an older worktree's landing through the shim, two pins, a newer config key and a scratch
Board (mishmeret-verifier's NOTE 3) - is not run here: making pins is the operator's (no role writes into `.pins/`); the
verifier runs it at the build's check.

## Files

- `mishmeret/land.py`: `board()` in process; `_held` with its caller's sentence, and its new `_release`; the two
  callers' sentences.
- `tests/test_guard.py`:
  - `test_land_releases_main_on_the_config_it_started_with_and_says_a_release_that_fails` - a placeholder project and
    Board: the step rewrites the config with a key the reader does not know, and the release frees main; the Board's
    own refusal through `board()`; a Board fault and a release that fails, said with the command and refused; after a
    red step, the step's error raised and the failure said; a project with no Board part refused the hold, said;
  - `test_a_release_that_fails_says_what_stands_a_landing_on_main_and_a_main_tree_commit_not_made` - a landing on main
    whose release fails, and the operator's main-tree commit whose release fails: not made, nothing staged.
- `mishmeret/skills/mishmeret-landing/SKILL.md`: steps 1 and 3.

## Its costs and what it does not cover

- It reaches a project - Mishmeret's own roles and the first project alike - at the pin its WORKTREE runs: a branch
  made before the pin bump that brings this runs the old land.py, and its landing over a newer config can still leave
  main held, unsaid. Mishmeret's own pin (8f6ee49) and the first project's move by their operators
  (mishmeret-operator, girsa-operator).
- A bare run of `mishmeret/land.py` with no `MISHMERET_CONFIG` and no `CLAUDE_PROJECT_DIR` found its hold's config from
  the main tree's folder; it now uses the config land.py itself read, from the folder it runs in - the one its own
  checks already used. Every run through a shim sets `MISHMERET_CONFIG`, so for them nothing moves.
- A main-tree commit whose release fails is not made (D2): the operator releases and commits again, its gate run again.
- The older landing tests replace `board()`, so they do not run D1; the new first test does, on a placeholder Board.
- Not measured: a stop's signal during the release (the signal test replaces `board()`); Linux and Windows (nothing
  here is platform-specific: an import and a captured output).

## The review (mishmeret-verifier, notes/reviews/land-release-2026-12-02.md, main b1924e3: READY ONCE REVISED)

It re-ran the measure on copies (main's code RED, the prototype GREEN, m1-m4 each RED as it wrote them from the plan,
247 passed) and read D1 as holding. ALL TAKEN: LOW 1 (Mishmeret's own roles pin too) in the case and the costs, and
the log; LOW 2 (the import inside the `try`) in D1, a test case and m5; LOW 3 (the main-tree commit) in D2, a test, the
skill's step 1 and m8; NOTE 1 (a landing's sentence) in D2, the skill's step 3 and m7; NOTE 2 (the Board's own
refusal through `board()`) a test case and m6; NOTE 3 (the case end to end) left to the build's check, above.

## The check (mishmeret-verifier, the same review file, main 046d089: VERIFIED, LANDED-READY at 4a6d6ee, NIT 1)

The suite 248 passed on a copy; main's land.py RED on both tests; m1-m8, as it wrote them from this plan, each RED,
and its own p5 and p9. THE CASE END TO END through the shim, two pins archived into a scratch checkout and a scratch
Board (an older worktree on OLD, main bumped to NEW with a key OLD does not know): OLD d00cbdf landed and left main
HELD; OLD 4a6d6ee landed and released; 4a6d6ee with m1 said MAIN IS STILL HELD and "the branch is LANDED on main - do
not land it again", rc 2; after a red gate, d00cbdf left main held and 4a6d6ee released it. NIT 1 (measure 1's RED on
main at the build is the TypeError) taken, above.
