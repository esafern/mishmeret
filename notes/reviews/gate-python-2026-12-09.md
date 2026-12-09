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
