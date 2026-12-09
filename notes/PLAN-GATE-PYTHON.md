# land.py's gate on the project's Python, and a hand hold left alone (#102)

## The case

mishmeret-operator's #102 (2026-12-08), the reviewer's words in its pane: "how can we prevent it from using sys python
to start with? the guards are fall-backs - best to not do this to start." Its turn: after the watch faults (#105, #109).
Read by the operator in girsa-operator's record (2026-12-08 09:11:16Z, 11:11 local - V109's reading):

1. THE GATE'S PYTHON. `python3 tools/land.py commit girsa-operator code ...` ran the landing gate as
   `<homebrew python3.15> -m pytest`: "No module named pytest", exit 1, "RED: the landing gate is red". The same
   session's other commits ran `./venv/bin/python tools/land.py` and passed. `run_pytest` (land.py:147) runs
   `sys.executable -m pytest`, so the gate's Python is whichever started land.py. Mishmeret's briefs say "a Python
   with pytest" for that reason; a guard against a bare `python3` would be a fall-back, and the reviewer asked for
   the source.
2. THE HOLD'S HINT. Re-run with the venv after the role had held main by hand: land.py's output said "main held by
   girsa-operator - release it after the landing: board.py release --role girsa-operator" (the hold command's own
   hint for a hand caller, printed by land.py as its own), then "main released"; the role's `board.py release`
   then failed, "girsa-operator does not hold main", exit 2. land.py took a hold the role already held, and released
   it - the role's hand hold with it.

## What changes

1. THE GATE'S PYTHON (land.py, `run_pytest`): `[project_python(), "-m", "pytest", ...]`, where `project_python()` is
   the config's existing OPTIONAL `python` ("the project's Python, relative to the root", read today by agents-lib.sh
   as MM_PYTHON) - taken from the MAIN CLONE, as ringing() reads the state folder (config.main_clone), since a
   worktree may lack the venv (the first project's link theirs to the main clone's; a fresh worktree has none), and
   the frozen gate runs in a copy. No `python` in the config: `sys.executable`, today's behavior (Mishmeret's own
   config names none). A `python` named but missing: refused before the gate, naming the path - never a silent fall
   back to sys.executable, which is the fault.
   - No new field. The first project's config already names `"python": "venv/bin/python"`.
   - The lane check (land.py:95, `sys.executable` running the project's lane check) stays: #102 names the gate,
     and the lane check is the project's own script; whether any project's needs more than the standard library is
     not measured. Named, not changed (V109: out).
   - check.py runs no Python of its own (no sys.executable in mishmeret/check.py); its checks are the command a role
     gives it. Nothing there.
2. PLAN-UV-SUPPORT.md item 3 (its `_frozen_gate` under the worktree's sys.executable) meets this at `project_python()`:
   both gates already run through run_pytest, so that item's environment folder becomes what `project_python()`
   returns once uv lands - one place picks the gate's interpreter. That plan is NOT READY (93b5829); its review reads
   this as given.
3. THE HOLD (land.py, `_held`): before taking the hold, land.py reads who holds main (`holder()`, beside `board()`,
   in this process as board() runs). When this role already holds it, land.py still runs `hold` (the Board's own
   checks: another session's hold refused as today) but releases nothing on any exit: the hold stays the role's,
   as it was. Its line says so: "main already held by <role> - kept after this <why>; release it yourself when
   done". Else as today, and its line is land.py's own: the hold command's output without its hand-caller hint
   (" - release it after the landing: ..."), with " - land.py releases it after the gate". A taken-over hold's words
   ("taken over from session ...") are kept.
4. Words: the mishmeret-landing skill's step on the hold (a hand hold before land.py is kept); README/docs where the
   gate's Python is described.

## Tests

- run_pytest's command: the config's `python` from the main clone (a worktree run), sys.executable with none, and a
  refusal naming a missing one (tests/test_check.py, beside the one-function test).
- _held: a hand hold kept after a passing step and after a failing one; a fresh hold released; the printed line
  without the hand-caller hint (tests/test_guard.py, beside the real Board's `_held` test).
- Each rule red with it taken out (mutate.py rows in notes/gate-python/mutations.json).

## Not in this piece

- The lane check's Python (V109: out - check_lane.py is standard library only by its own comment, and it ran under
  python3.15 and passed in the case) and its sibling, draft_check_hook.py's run of tools/check_draft.py: neither has
  a case. land.py's hint naming `tools/board/board.py` in the first project (V107 R1: no case on record).

## As built

As written, with V109's two notes:
- NOTE 1: the hold kept is this session's own (`own_hold`: its role, and its session is board._session()'s or it has
  none). A hold whose session is another's, its process gone, is taken over and released as before; another
  role's is refused by the Board, as before.
- NOTE 2: a kept hold is not taken again, so its why stays the role's. The holder is read with board.held(), as V109
  said; nothing added to board.py.
- The tests' placeholder config names `python` (sys.executable), so every land test now runs project_python(); the
  "none named" case takes the field out of its config.
- tests/test_guard.py's release test frees the hold its failing release leaves, since that hold is now this
  session's own and kept.
- Each rule red with it taken out: notes/gate-python/mutations.json, 9 rows, all RED (g4 was GREEN first: the
  placeholder's own `python` hid it; the case was fixed).

## Rounds

- V109 (notes/reviews/gate-python-2026-12-09.md, main 0ef3ffc), on f31c624: READY; NOTES 1-2 taken in the build; the
  QUESTION answered out. The case's time: 09:11Z (11:11 local).

## Files

- mishmeret/land.py, tests/test_check.py, tests/test_guard.py, notes/gate-python/mutations.json
- mishmeret/skills/mishmeret-landing/SKILL.md, docs/REFERENCE.md (where the gate is described)
- notes/PLAN-GATE-PYTHON.md, notes/LOG.md, notes/STATE-mishmeret-builder.md
