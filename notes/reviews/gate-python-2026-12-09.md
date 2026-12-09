# Review: land.py's gate on the project's Python, and a hand hold left alone (#102)

The plan notes/PLAN-GATE-PYTHON.md at f31c624 on builder-gate-python (over main 1ab848e), mishmeret-builder's message
#179 (2026-12-09 11:01), read once at its commit (R46). It names no design question for the architect (the field
exists), so this is the one read (R3). A small piece: one review.

## The case (R1)

It occurs, both halves, in girsa-operator's session 88098d67 (~/.claude/projects, the first project's main clone; read
only, gp/case.py and the elided commands).
- THE GATE'S PYTHON. At 2026-12-08 09:11:16Z (11:11 local; the plan's "about 11:15"), the command ran `python3
  tools/land.py commit girsa-operator code ...`. The gate went "exit 1: /opt/homebrew/opt/python@3.15/bin/python3.15:
  No module named pytest", "RED: the landing gate is red". At 09:11:27Z the same commit, run as `./venv/bin/python
  tools/land.py`, passed (2248 passed, 16 xfailed).
- THE HOLD. Both commands held main by hand first (`python3 .mishmeret/board.py hold --role girsa-operator --why
  "rc22's read-me commit, gated"`, 09:11:16 and 09:11:23). land.py took the hold again and said "main released".
  The role's `board.py release` after it then failed both times: "board: girsa-operator does not hold main". At
  09:11:27 land.py's own line carried the hand hint: "  main held by girsa-operator - release it after the landing:
  board.py release --role girsa-operator".
- Mishmeret's own landings: 9 Mishmeret transcripts hold "No module named pytest". Their gate lines (gp/mcase.py)
  are reports of this case (#102's text) or this check. No Mishmeret landing went red this way.

## The plan read

- R5, what exists. The field exists: `python`, OPTIONAL, "the project's Python, relative to the root" (config.py:47,
  :91). agents-lib.sh reads it as MM_PYTHON through config.shell() (config.py:438, agents-lib.sh:23). config.expand
  takes a `base` (config.py:383), and config.main_clone exists (config.py:389). The Board's `held()` (board.py:320)
  already says who holds main, so the plan's `holder()` is a call of it, nothing more. No second path.
- The gate's callers, all through run_pytest (land.py:143): run_gate (:160), which _gated (:313), the frozen gate
  (:621) and `land.py gate` (:818) call; and "the tests named" (:288). One change at :147 reaches each.
- From the main clone. All five first-project worktrees link `venv` to the main clone's (`readlink`: -builder,
  -verifier, -architect absolute; -ui, -web relative). So the main clone's Python is the one they run today, and a
  fresh worktree with none is covered. The frozen gate copies the main clone whole (`cp -c -R`, :610), venv
  included. The first project's config names `"python": "venv/bin/python"`, a link to Homebrew's python3.14.
- Mishmeret's own config names no `python`, so its gate keeps the caller's Python, as its briefs' command names it.
  No case on record (above): the reviewer's "not to start with" reaches a project that names its Python.
- The hold's procedures (R38). The first project's operator brief (roles/girsa-operator.md:95-96), its landing skill
  (.claude/skills/landing/SKILL.md:38-40) and operator-rulings (:17) hold main by hand, and each releases it by hand
  after. None relies on land.py's release, so a kept hold matches what they do. Their words are the first project's
  own (R62); the plan's item 4 changes Mishmeret's landing skill alone.
- R16, every `sys.executable` in mishmeret/*.py at 1ab848e:
  - demo.py (the demo's own runs).
  - draft_check_hook.py:36 (the project's draft check, under the hook's Python).
  - land.py:95 (the lane check) and :147 (the gate).
  - ref_hook.py:118 (writes a hook's command with the Python that wrote it).

## Findings

- **NOTE 1, which hold is kept.** The plan keeps the hold "when this role already holds it". But `hold()` lets the
  same role take a hold whose session's process is gone (board.py:380, `over`). Kept, such a hold stays after the
  landing, with no hand to release it.
  - If never fixed: after a gone session's hold, a landing leaves main held, and every later landing is refused
    until someone runs `board.py release`.
  - Taken overs on record: 0 of 65 holds on Mishmeret's Board, 0 of 1,405 on the first project's (holds with no
    session ended 2026-11-22). So a NOTE.
  - The build keeps this session's own hold (the event's session is `board._session()`'s, or the hold has none). It
    releases a taken-over one as today, with a test.
- **NOTE 2, the kept hold's why.** Re-running `hold` on this session's own hold can refuse nothing (board.py:365-383:
  same role, `_theirs` None). It only writes a new hold event with land.py's why, so after land.py exits the Board
  shows "a code commit in the main tree" for the role's own hold. If never fixed, other roles read the wrong reason
  for the hold. Skipping the call keeps the role's why; the builder's call.
- **The QUESTION (the lane check's Python): out.**
  - tools/check_lane.py imports the standard library and corpus_io, which its own comment says imports the
    standard library only (check_lane.py:71-79).
  - On the record, the lane check ran first (land.py:280, before :285) under python3.15, with no pytest, and passed:
    the gate then went red.
  - The sibling draft_check_hook.py:36 runs tools/check_draft.py (standard library and a local module) under the
    hook's Python. No transcript in the first project shows it failing on a missing module.
  - Neither has a case (R1). Both belong in "Not in this piece".

## The build's check, named now (R2, R50)

- The case, run on a copy of the first project's layout with the build pinned: `python3 tools/land.py gate` (Homebrew's,
  no pytest) gates under venv/bin/python and passes; a `python` named but missing is refused before the gate.
- `land.py gate --tree <a copy>` from another tree, and a landing from a worktree, on copies.
- A hand hold kept after a passing and a failing step, then released by hand; land.py's own hold released; a
  taken-over hold released (NOTE 1). Each on a scratch Board.
- The plan's mutation rows, each read by its failing test.

**Verdict: READY**, with NOTE 1 and NOTE 2 taken in the build (NOTE 1 with its test) and the QUESTION answered out.

## The build at its final commit (message #188: da8e858 on builder-gate-python), checked once

- The build over main 349b3d4. land.py +37 -4: `own_hold`, `project_python`, run_pytest's interpreter, `_held`'s kept
  hold and its own line. test_check.py +47, test_guard.py +49, 9 mutation rows. The landing skill, docs/REFERENCE.md's
  `python` row, the plan's As built and Rounds. Net code 33 lines.
- Read against V109.
  - NOTE 1 taken: `own_hold` is the hold's role and its session (`board._session()`'s, or none).
  - NOTE 2 taken: a kept hold is not taken again.
  - `holder()` is board.held(), as asked; nothing added to board.py.
  - `project_python()` reads the config through config.load(), which reads the file once per process (config.py:
    222-233); land.py loads it at import (:54). A landing's rebase cannot change it mid-run.
- The suite at da8e858, on a clone: 359 passed, rc 0.
- The builder's mutations, re-run with its own command (guard-measure's mutate.py; baseline passed): all 9 RED.
  - The E lines read: g1 the gate's Python; g2 refused for the worktree's own path; g3 did not raise; g4 KeyError
    `python`; h3 did not raise; h4 the hand hint printed; h5 land.py's line lost.
  - h1 and h2 are RED in test_land_keeps_a_hold_the_role_took_by_hand_and_says_its_own_line. h2, re-run on its own
    copy (mutate3.py), leaves "a gone session's" hold held after the step: NOTE 1's fault.
- THE CASE, first half (gb2/case.sh, case-d.sh): an APFS copy of the first project's main clone (`cp -c -R`, as its
  frozen gate copies it). Each run is `python3 tools/land.py gate` with the PATH's python3, Homebrew's 3.15 with no
  pytest, as on the record.
  - A, at its own pin 93798aa: rc 1, "python3.15: No module named pytest" - the record's red, reproduced.
  - B, the build named by MISHMERET_TREE: the gate ran under venv/bin/python (2250 passed). One red:
    tests/test_pipeline_logic.py::test_the_mishmeret_shim_runs_the_pinned_module_and_says_what_is_missing. Alone in
    the copy it passes with no MISHMERET_TREE and fails with the probe's, so the probe's variable caused it, not the
    build. (That test pops MISHMERET_TREE in one helper and still fails under it: the first project's own.)
  - C, the copy's config naming `venv/bin/no-such-python`: rc 2, refused before the gate, naming the path.
  - D, as a pin bump would run it: the copy's config pinned to da8e858, its shim pointed at a scratch checkout's
    `.pins/da8e858...` (MISHMERET_DIR), no MISHMERET_TREE. rc 0, "exit 0: 2251 passed, 16 xfailed". The red of the
    case is gone, from the Python that went red.
  - The live Boards' new rows in the window were other roles' (the operators', girsa-architect's), none this
    session's. The first project's main clone stayed clean.
- THE CASE, second half (gb2/hold.sh). R29 keeps this role from the hold's own entries: Mishmeret's lane check gives
  code commits and code landings, the only ones that hold, to the builder and the operator. So `_held` ran as land.py
  calls it, in its own process each time, as this session, on a scratch Board, with the hold and release by hand
  through the build's `board.py`:
  - a hand hold, then a passing step and a failing one: "main already held by mishmeret-verifier by hand - kept after
    'a probe landing': release it yourself when done". The hold and its why ("by hand: a probe") stand after both.
  - the role's release by hand: "main released", rc 0. This is the step that failed in the case.
  - no hold: "main held by mishmeret-verifier - land.py releases it", then "main released".
  - a gone session's hold (a row appended: another session, its pid not running): "taken over from session
    gone-000, whose process is gone - land.py releases it", then released.
  - The live board.jsonl kept its size.
- Not run here: `land.py gate --tree <a copy>` from another tree (its Python comes from the config's root, never from
  `--tree`: run_gate passes the tree alone), and a landing from a worktree with no venv, which the build's test makes
  with a real `git worktree add` (test_check.py:93). Rule 45: no guard change.
- R54: net code 33 lines. R5's helpers tried: board.held and board._session (used), config.expand, config.main_clone
  and config.load (used), check.run_to_log (unchanged). Each was found and used; nothing new duplicates them.

**Verdict on the build: VERIFIED, LANDED-READY.** No finding. Its landing is matched when reported.

## The landing (7fd9dc4..5586679) and the own pin move to 5586679 (message #193: 9cc78cd)

THE LANDING, matched. ed95d5b, c17889c and 5586679 are on main and carry the patch-ids of 3df33d5, 8db85b1 and da8e858
(9613641bdb68, 26f1025b8b52, 0a8a89370a73). `git diff da8e858 5586679` over mishmeret/, tests/, .claude/ and docs/ is
empty.

THE MOVE, `git diff da1e220 9cc78cd`: .claude/mishmeret.json's `mishmeret_commit`, 1ab848e -> 5586679, alone. It sits
on main da1e220.
- Between the pins, the code is V111's build alone. `git diff 1ab848e 5586679` over mishmeret/, tests/,
  .claude/skills, .claude/hooks and .claude/board gives land.py, the landing skill and the two test files. 349b3d4,
  the build's base, equals 1ab848e there. The guard is unchanged, so rule 45 has nothing to compare.
- The pin folder ~/work/mishmeret/.pins/5586679... is at 5586679, clean, and equal to `git archive 5586679`. The
  move's worktree is at 9cc78cd, clean.
- Loads: the moved config under 5586679's reader (rc 0, 4 roles). It names no `python`, so project_python() is
  sys.executable, as run_pytest ran before. `role_guard.py --tools` (rc 0).
- R50 (pin17/setup.sh, land.sh), on a scratch clone with the move on main. land.py itself changes in this move.
  - A worktree at da1e220 (pin 1ab848e) committed and landed a reviews file through 1ab848e's land.py (rc 0), and
    came out on pin 5586679.
  - A second file landed through 5586679's land.py (rc 0).
  - The live board.jsonl stayed 606,895 bytes.
- The stand-ins of a `git archive` of 9cc78cd, through the shim and the pin folder, on a scratch Board
  (pin17/hooks.sh):
  - board_hook gives "Now: 2026-12-09 11:42" at a prompt and the first tool call, nothing at the second.
  - The guard lets `git status` through and refuses `git push origin main` [push].
  - With rings.txt fresh, a routine SendMessage is refused [urgent-only], with MISHMERET_AS unset and `agents.sh`
    alike. It teaches `.claude/board/board.py send`, which run as taught gives rc 0, "message #2 ... kept on the
    Board". The URGENT pointer passes.
  - The corner says "your corner is not set".
- NOTE 1, as at V105 and V108: the Board's server runs the old pin until it is restarted after the landing, as #193
  plans.

**Verdict on the move: READY TO LAND.** Its landing (one config line) is matched when reported.

THE MOVE'S LANDING, matched (message #204). e10fdad is on main, its patch-id equal to 9cc78cd's (b1b8a16c2350), and
main's config pins 5586679.
- Mishmeret's Board server (`.claude/board/board_server.py` in ~/work/mishmeret, ps) started 11:52:01, after the
  move; at 11:50 it was still the one started 11:11:11. /api/board answers 200.
- The move's worktree and branch are gone (`git worktree list`, `git branch --list`).
