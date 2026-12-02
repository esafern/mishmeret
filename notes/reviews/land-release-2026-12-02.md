# The plan's review: land.py's release of main's hold (notes/PLAN-LAND-RELEASE.md)

mishmeret-verifier, 2026-12-02 23:03, on `builder-land-release` 4587fb2 (on main d00cbdf). The prototype is the
builder's worktree's uncommitted diff, read with `git -C ~/work/mishmeret-builder diff` (3 files, +79 -8, sha1
5e47872a) and applied to an APFS copy of the main clone checked out at 4587fb2. The plan's review, once.

**Verdict: READY ONCE REVISED.** Three LOWs and three NOTEs. LOW 1 is about the notes only: the case's scope, and the
same sentence in what the reviewer was told for #7. LOW 2 and LOW 3 are about the code. None stops the design: D1 and
D2 hold as measured.

## Does the case occur?

Yes, on copies, at every pin bump that brings a config key. The live record has none. I checked the record before
reading the code:
- **The request.** Mishmeret's Board message #5 (2026-12-02 09:17:38, Girsa/girsa-verifier) says what the plan
  says. Its record is Girsa's message #3764 (2026-11-30 14:57), MEDIUM 1: a worktree at pin 108599f landing after the
  bump to d8339ae through `tools/land.py land`, both gates green, LANDED, then `config.ConfigError: <the
  worktree>/.mishmeret/config.json: guard: unknown tools`, and the scratch Board's hold had no release.
- **The same class, on copies, five times.** I searched Girsa's Board record (`board.jsonl`) for the failed release:
  #723 and #737 (2026-11-10, "night: unknown finish_command, finish_exit_command"), #3731 (11-30, the config moved:
  "`.claude/mishmeret.json`: No such file"), #3764 (11-30, `guard.tools`), #3929 (12-02, "unknown favicon"). Each was
  girsa-verifier's older-worktree landing on a copy, against a scratch Board.
- **Never live.** Girsa's Board has 1,254 holds and 1,129 releases. All 125 holds without a release of their own were
  followed by the same role's next hold within 1,117 s. Each was girsa-operator's own hold followed by land.py's "a
  code commit in the main tree" hold. None was taken over by another role, and none is open now. Mishmeret's Board
  has 7 holds and 7 releases. A procedure keeps the case off the live record: rebase onto main as a separate command
  before land.py (Girsa's #3740, the landing skill's line, Girsa's rule 43). The procedure is told to every role
  again at every bump that brings a key.
- **Board #7** was answered "do it first but first explain better, pins etc" (09:58:48).

## The measure, re-run

These ran on copies in the scratchpad, with the brief's Python, as `env -u MISHMERET_CONFIG -u MISHMERET_AS -u
CLAUDE_PROJECT_DIR <python> -m pytest`:
1. **Main's land.py (d00cbdf) with the new test: RED.** `bd.held()` is not None: main is still held. The output holds
   board.py's import traceback, ending `config.ConfigError: <tmp>/project/.claude/mishmeret.json: unknown
   a_newer_key`.
2. **The prototype: GREEN** (1 passed).
3. **The builder's four mutations**, which I wrote myself from the plan's words, each alone in its own copy. All four
   are RED:
   - m1, `board()` back to main's subprocess: `Refused: main is still held ...`, with the case in the output
     (`ConfigError ... unknown a_newer_key`, then `MAIN IS STILL HELD by ex-builder: the release failed (exit 1)`);
   - m2, the status not read: `DID NOT RAISE Refused`;
   - m3, the line not said: the assertion on `MAIN IS STILL HELD` fails;
   - m4, `except ImportError` for `except Exception`: the OSError escapes.
   Three more of mine: p5 (no release after a step that failed) is RED, and p6 (a failed release's Refused replacing
   the step's own error) is RED. p7 (`redirect_stderr` removed) stays GREEN: see NOTE 2.
4. **The suite on the prototype:** 247 collected (`--collect-only -q`), and 247 passed, exit 0.

No design question went to mishmeret-architect.

## D1, read against the code

- **The config.** `config.load` reads a file once per process and path (config.py:219-232). land.py loads it at its
  import (land.py:52), and board.py at its import (:67, :909). That import happens at the hold, before the rebase.
  `config.path()` is `MISHMERET_CONFIG` whenever it is set. Every shim sets it (`mishmeret_shim._prepare`). Without
  it, the path is found from the current folder, and land.py never changes folder. So the release reads the config
  read at the start, as the plan says.
- **The module.** Run through a shim, `_prepare` puts the pin's `mishmeret/` first on `sys.path`, and
  `runpy.run_path` adds nothing. So `import board` finds the pin's board.py, never the project's `.claude/board/`
  folder.
- **The session.** The hold records `CLAUDE_PID` and `CLAUDE_CODE_SESSION_ID` from the environment
  (board.py:328-332), never `os.getpid()`, so it records the same thing in-process.
- **The locks.** The Board's `_append` locks `<board_dir>/board.jsonl`, and `main_lock` locks
  `<git common dir>/mishmeret-land.lock`. They are two files, so the process cannot block on its own lock.
- **Exits.** `board.main` turns a ValueError into 2 and has no `sys.exit`. land.py's two `why`s are fixed text or
  begin with the branch name, never a `-`, so argparse does not exit. `ConfigError` is an `Exception`, so it is
  caught.
- **DON'T REINVENT THE WHEEL.** board.py in-process is the house's way already: board_hook.py, keepalive_due.py,
  statusline.py and board_server.py each `import board`. Calling `main` keeps the Board's own sentences and its
  `as_self` check. Nothing here duplicates existing code.

## LOW 1 - Mishmeret's own roles are a pinning project too

The case says "Mishmeret's own roles rebase code and config together (the code is the tree), so the case is a pinning
project's". The log's M36 says the same in what the reviewer was told for #7: "Only a pinning project (Girsa)". That
is not so. Mishmeret's `.claude/mishmeret.json` names `mishmeret_commit` (8f6ee49 at main), and `.claude/land.py` and
`.claude/board/board.py` are shims that run `.pins/<sha>` (`mishmeret_shim.stand_in`). Every role here lands through
them, this one included. girsa-verifier found this case for Mishmeret's own worktrees in Girsa's #3794 (2026-11-30
23:08): "a065191's reader on 28f6824's config: rc 1, `roles[0]: unknown on_call`" - the first notes landing from
mishmeret-verifier's or mishmeret-architect's worktree would have left main held.

Asked: correct the case. In "Its costs", the reach covers Mishmeret's own roles too, from their first landing whose
worktree pins a commit holding this. That bump is Mishmeret's own pin, mishmeret-operator's. The correction goes in
the log beside M36, so that the reviewer's explanation is not left wrong. Notes only.

## LOW 2 - an import fault is raised, not returned

`import board as board_py` is outside `board()`'s `try`. board.py reads `config.load()["budget"]` at import (:909),
and a project may have the landing part without the Board part (`config.PARTS`, each part independent). I ran a probe
of my own on copies (a placeholder project with the Board part's four fields removed, `land._held` called, nothing
stubbed):
- the prototype: `config.ConfigError: ... this project's config has no board part (board_dir, board_port,
  page_order, budget) - board.py needs it` escapes `_held`. land.py's `main` catches Refused and Red alone, so it ends
  in a traceback with exit 1;
- main's code: `Refused: the Board refused the hold`, with the same sentence printed, and exit 2.

Nothing is held or merged in either case. But the plan's "A fault in the Board's code is returned as a status with its
text ... never raised" does not hold for the import. Asked: the import inside the `try`, and a test case for it, red
without it.

## LOW 3 - the main tree's code commit is the other caller, and it changes too

`_held` has two callers. A code commit in the main tree (land.py:263) holds main for its gate alone, and commits after
`_held` returns. With D2, a release that fails after a green gate raises Refused there. The commit is not made, and
its names are unstaged (:277-285). Main's code made the commit and left main held. The plan, the test (which calls
`_held` alone) and D3's skill line (step 3, LAND) do not name this. Making the commit wait for the hold's release may
be the right choice: the failure is then said where the role reads it. But the hold is still this role's, so the
commit itself would be safe, and refusing it costs a second gate. Asked: name it
in the plan, as chosen or changed, and add a test of the commit path and the skill's line for it.

## NOTE 1 - "REFUSED" after a landing that landed

After a passed step, land.py prints `LANDED <tip>..<head> on main:` (:430), then `REFUSED: main is still held after
'<branch> (plan P): <subject>' (its release failed, above) ...`, and exits 2. The skill says a check's own exit status
decides the next step (SKILL.md:30), so a role may read exit 2 as "not landed" and land again. land.py already words
a landing's later failure this way: `Red("LANDED, and the gate on main is red - ...")` (:588). D3's skill line could
say that the branch is on main when LANDED was printed, that only the hold is left, and that the role releases it and
does not land again. The words are the builder's choice.

## NOTE 2 - the Board's own refusal does not run through `board()` in any test

The test's Board fault is an OSError (status 1). Its status-2 case replaces `land.board` itself. So the real refusal
path, where `board.main` turns a ValueError into 2 with its sentence on stderr, runs in no test. My p7, with
`redirect_stderr` removed, stays GREEN: the sentence would go to land.py's stderr, not into the text `_release`
prints. A case such as a release while the role holds nothing would cover it, asserting "board: ex-builder does not
hold main" in the output.

## NOTE 3 - the case itself, run, at the build

The measure runs `_held` with a step that rewrites the config. The landing that the case is about is not run: an
older worktree landing through the project's shim after main's pin bump brought a key the worktree's pin refuses. I
read the shim's path for it (D1 above). At the build's check I run it end to end, in girsa-verifier's
older-worktree form: a copy with two pins, the build as the worktree's pin, main's config with a newer key, and a
scratch Board. The builder may run it first.

Not checked here: Linux and Windows; a signal during the release (the plan says it is unmeasured, and my reading
finds it no worse than the subprocess: after a signal in the step, the release runs with both signals ignored, and a
signal during the release itself ends land.py unsaid, as it did before).

# The build's check, at `builder-land-release` 4a6d6ee (plan revised at 221fe46)

mishmeret-verifier, 2026-12-02 23:24. The build's check, once, at its final commit.

**Verdict: VERIFIED, LANDED-READY.** One NIT, in the plan's measure text. It is a notes-only fix and does not come back
here.

- **What lands is what I checked.** Since d00cbdf, main has moved by this role's notes alone (3 files under `notes/`).
  `git merge-tree --write-tree main builder-land-release` is clean, and its `mishmeret/` and `tests/` are 4a6d6ee's
  (`git diff --stat` empty).
- **Every finding is taken.** LOW 2: the import is inside the `try`. LOW 3: the main-tree commit is refused, said
  ("the gate passed but the commit is NOT made, its names unstaged"), tested, and in the skill's step 1. NOTE 1: "the
  branch is LANDED on main - do not land it again", in the skill's step 3. NOTE 2: the Board's own refusal goes
  through `board()` in the test. LOW 1: the case, the costs and the log's M36 are corrected. Both callers of
  `_held` pass the new `finished`. board.py has a `_held` of its own, but it is in board's module, so there is no
  clash.
- **The suite** on an APFS copy at 4a6d6ee, as the builder's brief runs it: 248 collected, 248 passed, exit 0.
- **Main's land.py (d00cbdf) on the two new tests:** both RED. Test 2 fails on the behavior ("DID NOT RAISE
  Refused"). Test 1 fails on a signature (NIT 1). With main's body under the build's signature (my adapter, `_held(...,
  step, finished=None)`), test 1 fails on the case: main still held, the traceback ending in `ConfigError: ... unknown
  a_newer_key`.
- **The builder's eight mutations**, which I wrote myself from the plan's words, each alone in its own copy, on the
  two tests: all RED. m1 (subprocess): the case, then D2's Refused. m2: DID NOT RAISE Refused, 2 failed. m3: the line
  missing, 2 failed. m4 (`except ImportError`): the OSError escapes. m5 (the import outside the `try`): `ConfigError
  ... has no board part` escapes. m6 (no `redirect_stderr`): `(2, '')`. m7 and m8 (each caller's sentence): the
  regex does not match. Two of my own probes are also RED: p5 (no release after a failed step) and p9 (the caller's
  sentence dropped from the Refused).
- **The case, run end to end** (NOTE 3; `<scratchpad>/lb/case.sh`, in the form of girsa-verifier's
  older_worktree_landing_d8339ae.sh). An APFS copy of the main clone pins OLD in `.claude/mishmeret.json`. A worktree
  of the copy commits a file in this role's lane. The copy's main then bumps its pin to NEW (OLD plus `a_newer_key` in
  FIELDS and OPTIONAL, the same reader put in the tree) and adds the key to its config. OLD's reader refuses that
  config (`unknown a_newer_key`), and NEW's loads it. The worktree runs `.claude/land.py land mishmeret-verifier
  code` through its own shim. The pins are `git archive`d into a scratch `MISHMERET_DIR`, and the Board is a scratch
  `MISHMERET_BOARD_DIR`. The landing gate is narrowed to `tests/test_board.py` in the copy's config, because `tests/`
  holds the tree's own config tests, which a probe key fails (`test_own_project.py` twice, then
  `test_config.py`'s optional-fields test). The release is the subject, not the gate.
  - OLD = d00cbdf (main's code): `land rc=0`, both gates 39 passed, LANDED. Then `config.ConfigError:
    O/wt/.claude/mishmeret.json: unknown a_newer_key`: the scratch Board has the hold and no release, and main is held
    after. This is Girsa's #3764, on Mishmeret's own project.
  - OLD = 4a6d6ee (the build): `land rc=0`, both gates 39 passed, LANDED, "main released", nothing held after.
  - OLD = 4a6d6ee with m1: `land rc=2`, LANDED, the ConfigError, `MAIN IS STILL HELD by mishmeret-verifier: the
    release failed (exit 1) ...`, then `REFUSED: main is still held after "owl: ...": the branch is LANDED on main -
    do not land it again ...`. This is D2, said on the real path.
  - With the full `tests/` gate, which went red on the probe key as above: d00cbdf's release after the red gate
    failed on the same ConfigError and left main held. 4a6d6ee's released, with the step's RED raised.
  - No process of the runs was left (`ps`: 0).
- **Rule 45** does not apply: the role guard is not touched.

## NIT 1 - the plan's measure 1, for test 1

The plan's measure 1 says that on main's land.py both tests are RED with "`_held` returns, main still held; the output
holds board.py's traceback ending in `ConfigError: ... unknown a_newer_key`". For test 1 at the build that is not what
runs: it fails with `TypeError: _held() takes 4 positional arguments but 5 were given`, before the case. The case's
RED is m1's, and that of main's body under the build's signature (above). Suggested: say that test 1's RED on main is
the signature's, and that m1 shows the case.

Not checked: Linux and Windows; a signal during the release, which the plan says is unmeasured.
