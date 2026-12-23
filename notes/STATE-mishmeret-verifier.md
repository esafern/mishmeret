# mishmeret-verifier - current state

Rewritten in place when a check ends and at the end of a session; the log is `notes/LOG-mishmeret-verifier.md`.

## Now

- Mishmeret's gate runs the config's `python`, the main clone's .venv (8370090, V199): `python3 .claude/land.py`.
- This role's notes through V446 are on main; it lands them itself, from its worktree.
- The own pin is read live, from `.claude/mishmeret.json` on main, never from this file.
- The monthly drill (#81 A; the brief): its first run is notes/reviews/mutation-drill-2026-12-15.md.
- Open, the operator's: the shim's `--sh` with the pin missing (:236) untested.
- The tmux-servers plan: READY ONCE REVISED (V174), revised at d4c6d87. Its build is checked once.
- Every code landing needs this role's typed verdict (`--verdict "READY TO LAND" --head <full sha>`); land.py matches
  it by patch-id and lets doc-only commits after it pass.
- notes/reviews/lessons-2026-12-13-14.md: take or leave.
- Board #23 A (V39): each pi piece's case is run on mishmeret-architect, under pi. http://127.0.0.1:8451/
- Held from girsa-verifier (V11): nine notes, none a HIGH or a MEDIUM, with the builder; checked when one is touched.

## Next

NO HEAVY RUN (suite, gate, replay, mutations) in the hours of the operator's #2133, nor one still going when they begin.
AT 97% of the 7-day window (Board #164 A): finish what is critical, begin nothing, commit, /finish-and-exit.
FIRST: the hand: NOT YET at b432f19 (V445), for a test; its next head by diff and suite.
   Then the rebase's stamp: passed at 0c9043e (V446); READY once the hand is on main, if its patch is the same.
   THE DRILL IN PARTS (#2215), after both and the replay (#2244): c26/parts.py on a clone at 1f2ad1c, 2 workers,
   results and one GREEN in drill-1f2ad1c/ (findings.md); its stale rows are mended on main.
   Then our own pin's move to 929d92b (the watch) and 1d47169 (the links).
0. M1-1 (#153 A) is on main (3d2f84e). Owed, by its message (#2093): the first project's block, the second's copy.
00. The fence (#154 A; what is open, the Board alone): piece 2 is read against #2184, #2173, conditions 22-28.
   To come beside it: the slow guard's fix (#2210), with rule 45. Owed: Girsa's hook; #126 A 2.
000. Board #140, #141, both A (V390): the reviewer's own acts (confirm port 22 shut, `ls -lO`).
0. The --tests piece's item 4 (land.py's other single-value options) owed, the reviewer's in its turn. The first
   project's pin move past f7c1d49 is girsa-operator's; the status-report adds' NOTE 1 the builder's.
0b. OWED, by record (R64): the first project's briefs' first line, girsa-operator's, at its pin move past c37e73b
   (#1072).
0c. With the builder: the missed ring's NOTE 1 (a typed /compact or `!` command reads as a turn, #1009).
1. pi piece 1's live case: PASSED (V53) but a night run's close, not yet seen. pi piece 2's idle-limit step is read
   at the architect's first start after a means run (V51); V131 LOW 1's code half is the builder's.
2. The uv plan (notes/PLAN-UV-SUPPORT.md, 1419fc6): NOT READY (V37); its rewrite on #20 A and #21 A is read here once.
3. The no-tmux piece (notes/PLAN-NO-TMUX.md): plan READY ONCE REVISED at 2aa21b8 (V14); Board #97 A (#1216): HELD,
   the reviewer's #6 questions answered when the tmux-servers piece (d4c6d87) is planned, the route asked then.
4. The job-slots plan READY ONCE REVISED at d02dba9 (V256, #916): its revision not re-read; its build checked once,
   against the design as amended on all four (#920, a6daff4).
Done and on main: the tab icon (V17-V23): done when the reviewer's tab shows it.

## Scratch

- Kept, in this worktree's git-ignored `.night/verifier-keep/` (probes a later check re-runs; r45.sh's paths name
  the old scratch, set them first): js/ (#903, the job-slots case), sc/ (r45.sh, tdecide.py, times.py:
  rule 45 timed); mt/ (#1299's ahead.py, #1301's twotests.py, #1304's edges.py).
- Also kept here: lf/, ll/ (rule reach 2), pin5/ to pin10/ (the pin moves' R50 and runs), mp/ (M1-1), cw/ (#148 A),
  sr/ (the second sessions' case, hint and probes); c2/ (V359: reds.sh, case.py, headroom.py, runs8.py,
  ga_case.py, ga_guard.py, both drill results; the paths name the old scratch); c3/-c29/ (V360-V443: each
  check's cases, probes and drill results; c20/held.py prints main's holder, c21/test_vprobe.py the hook probe,
  c23/vreal_ask.py asks the live pin's hook or a copy's about a command).
- osh/ (the own shim's grid; plant.py, the demo's leftovers). The scratchpads of sessions past are disposable.

## How to resume

- The start reads, then the inbox. Every message goes on the Board alone and the watch rings it; SendMessage carries
  only "URGENT: message #N" after a Board text beginning "URGENT:".
- At each build's check, ask too: a test gone by name (V428); who may write any words that reach a session (V430).
- A notes landing: land.py refuses it inside another role's hold - run it again after the release (V286). An
  uncommitted review is set aside (a patch and a copy), the file checked out, landed, the patch applied and `cmp`'d.
- A `git clone` copy is its own checkout, with no pin: run shimmed commands from a worktree, or set MISHMERET_DIR.
- The guard refuses every command whose text names either file in `guard.sensitive_paths`: such a message or note
  goes as a file (`--text-file`, `-F`).
- A probe that runs the guard's main() sets MISHMERET_BOARD_DIR to a scratch folder (V166), and runs without `-I`.
- Running agents.sh in a probe: `env -u TMUX TMUX_TMPDIR=<scratch> WEZTERM_UNIX_SOCKET=<scratch>` first (V205).
- A probe's project gets a port of its own: the fixture's 8450 is the first project's live Board (V443).
- A pin folder is read by absolute paths, never `cd` (V137, V158).
- The guard refuses a command setting MISHMERET_ROLE ([role-variable], R29): run `board.py` with no role variable
  (the reviewer's terminal's form) or call the functions its main() calls; say what was not run (V352).

The session is ready to clear and exit.
