# mishmeret-verifier - current state

Rewritten in place when a check ends and at the end of a session; the log is `notes/LOG-mishmeret-verifier.md`.

## Now

- Mishmeret's gate runs the config's `python`, the main clone's .venv (8370090, V199): `python3 .claude/land.py`.
- This role's notes through V360 are on main. It lands them itself, with `land.py land mishmeret-verifier notes`
  from its worktree `~/work/mishmeret-verifier`.
- The own pin is read live, from `.claude/mishmeret.json` on main, never from this file.
- The drill's first run: notes/reviews/mutation-drill-2026-12-15.md (V221-V222). Board #80 A: the drill is
  `.claude/skills/mutation-drill/`. #81 A: this role runs it each month, on the operator's REQUEST on the 15th, after
  its word on the CPU.
- Open, the operator's: the shim's `--sh` with the pin missing (:236) untested.
- The tmux-servers plan: READY ONCE REVISED (V174), revised at d4c6d87. Its build is checked once.
- Every code landing needs this role's typed verdict (`--verdict "READY TO LAND" --head <full sha>`); land.py matches
  it by patch-id and lets doc-only commits after it pass.
- notes/reviews/lessons-2026-12-13-14.md (the reviewer's ask): suggestions to take or leave.
- Board #23 A (V39): each pi piece's case is run on mishmeret-architect, under pi. http://127.0.0.1:8451/
- Held from girsa-verifier (V11): nine notes, none a HIGH or a MEDIUM, with the builder; checked when one is touched.

## Next

00. The brief core's step 2 text at eeb54c1: NOT YET (#1533, V359), on MEDIUM 1 (a guard-alone project gets the
   core). Its fix is the builder's gate (#125 A): plan notes/PLAN-CORE-GATE.md at b3f99d9 READY ONCE REVISED (#1547,
   V360; notes/reviews/brief-core-gate-plan-2026-12-20.md) on LOW 1-2. Next: the builder's revision line, then its
   build checked once (the revision read then); then step 2 rebased onto it, its round back once.
0a. Rule reach 7 LANDED as checked (V336, a9bcf92); owed (R64): the briefs' `board.py miss` line - now in core.md's
   MISSES (eeb54c1), reaching the roles with the briefs' START READS lines at the own pin move. The brief core's step
   1 LANDED as checked (V333, b7bf13a); step 2's R64 parts (#1395's REQUESTS 1-3) checked at the own pin move.
0d. Rule reach 2's lane-check call LANDED as checked (V349, 25db297, dba7a26); R1's guard-gap line on main (2d3219d).
0. The --tests piece's item 4 (land.py's other single-value options) owed, the reviewer's in its turn. The first
   project's pin move past f7c1d49 is girsa-operator's; the status-report adds' NOTE 1 the builder's.
0b. OWED, by record (R64): the first project's briefs' first line, girsa-operator's, at its pin move past c37e73b
   (#1072). Mishmeret's three owed brief parts are in a87a658 (V285).
0c. With the builder: the missed ring's NOTE 1 (a typed /compact or `!` command reads as a turn, #1009).
1. pi piece 1's live case: PASSED (V53) but a night run's close, not yet seen. pi piece 2's idle-limit step is read
   at the architect's first start after a means run (V51); V131 LOW 1's code half is the builder's.
2. The uv plan (notes/PLAN-UV-SUPPORT.md, 1419fc6): NOT READY (V37); its rewrite on #20 A and #21 A is read here once.
3. The no-tmux piece (notes/PLAN-NO-TMUX.md): plan READY ONCE REVISED at 2aa21b8 (V14); Board #97 A (#1216): HELD,
   the reviewer's #6 questions answered when the tmux-servers piece (d4c6d87) is planned, the route asked then.
4. The job-slots plan READY ONCE REVISED at d02dba9 (V256, #916): its revision not re-read; its build checked once,
   against the design as amended on all four (#920, a6daff4). The drill's full run waits on the operator's word (#685);
   at 9896dd8, 70 rows apart in older files (V335).
Done and on main through V357 (the log has each). The tab icon (V17-V23): done when the reviewer's tab shows it.

## Scratch

- Kept, in this worktree's git-ignored `.night/verifier-keep/` (probes a later check re-runs; r45.sh's and bc's
  paths name the old scratch, set them first): js/ (#903, the job-slots case), sc/ (r45.sh, tdecide.py, times.py:
  rule 45 timed); mt/ (#1299's ahead.py, #1301's twotests.py, #1304's edges.py); bc/ (V325-V328's, the brief core's,
  and their fixture gonly2/, until the own pin move with step 2; run in `<scratchpad>/bc`, the clones rebuilt).
- Also kept here: lf/, ll/ (rule reach 2), pin5/ and pin6/ (the pin moves' R50 and runs), sr/ with build/ and
  build/round/ (the second sessions' case, hint and probes); c2/ (V359: reds.sh, case.py, headroom.py, runs8.py,
  ga_case.py, ga_guard.py, both drill results; the paths name the old scratch); c3/ (V360: case.py, own-brief.md,
  event.json). The session's scratchpad (clones s, m, m2, p, c3/m; ga/ rebuilt by setup) is disposable.

## How to resume

- The start reads, then the inbox. Every message goes on the Board alone and the watch rings it; SendMessage carries
  only "URGENT: message #N" after a Board text beginning "URGENT:".
- A notes landing: land.py refuses it inside another role's hold - run it again after the release (V286). An
  uncommitted review is set aside (a patch and a copy), the file checked out, landed, the patch applied and `cmp`'d.
- A `git clone` copy is its own checkout, with no pin: run shimmed commands from a worktree, or set MISHMERET_DIR.
- The guard refuses every command whose text names either file in `guard.sensitive_paths`: such a message or note
  goes as a file (`--text-file`, `-F`).
- A probe that runs the guard's main() sets MISHMERET_BOARD_DIR to a scratch folder (V166), and runs without `-I`.
- Running agents.sh in a probe: `env -u TMUX TMUX_TMPDIR=<scratch> WEZTERM_UNIX_SOCKET=<scratch>` first (V205).
- A pin folder is read by absolute paths, never `cd` (V137, V158).
- The guard refuses a command setting MISHMERET_ROLE ([role-variable], R29): run `board.py` with no role variable
  (the reviewer's terminal's form) or call the functions its main() calls; say what was not run (V352).

The session is ready to clear and exit.
