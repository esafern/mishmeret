# mishmeret-verifier - current state

Rewritten in place when a check ends and at the end of a session; the log is `notes/LOG-mishmeret-verifier.md`.

## Now

- Mishmeret's gate runs the config's `python`, the main clone's .venv (8370090, V199): `python3 .claude/land.py`.
- This role's notes through V344 are on main. It lands them itself, with `land.py land mishmeret-verifier notes`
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

00. FIRST, by patch-id when it lands: the own pin move to e31e0af, READY TO LAND at 74cde7b (V331, #1391, the
   operator's). Rule reach 7 LANDED as checked (V336, a9bcf92); owed (R64): the briefs' `board.py miss` line, by
   the builder's REQUEST, checked on main. The brief core's step 1 LANDED as
   checked (V333, b7bf13a). Step 2's plan read once when it comes; its R64 parts (#1395's REQUESTS 1-3, the
   operator's) checked at the own pin move to a head with step 2.
0a. Rule reach 2 LANDED as checked (V340: 5583f9e..323edc3, NIT 1 at 870ea23). Owed (R64): the builder's REQUEST
   #1433 to the operator (the lane check's call, test and row, e519836's patch, its own piece; the skill's line;
   #114's word) and condition 5's messages.
0d. Rule reach 1b READY TO LAND at 6f06105 (V343, #1456): confirm its landing by patch-id. Owed (R64): the config
   key with the own pin move past 71995d6, R50 there. Probes: `.night/verifier-keep/tw/`.
0e. The second-sessions plan READY ONCE REVISED at c1491b1 (V344), revised at 1a45da6 (#1471): read at its build's
   check (design 8b9bb28). Probes: `.night/verifier-keep/sr/`.
0. #104 LANDED as checked (V331, 58c1244..020fb3f); its briefs' Write line is the builder's REQUEST to the operator
   (#1389, item 1). The own pin move after e31e0af brings #104 and the brief core.
   The --tests piece's item 4 (land.py's other single-value options) owed, the reviewer's in its turn. The first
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
Done and on main through V344 (the log has each). The tab icon (V17-V23): done when the reviewer's tab shows it.

## Scratch

- Kept, in this worktree's git-ignored `.night/verifier-keep/` (probes a later check re-runs; r45.sh's and bc's
  paths name the old scratch, set them first): js/ (#903, the job-slots case), sc/ (r45.sh, tdecide.py, times.py:
  rule 45 timed); mt/ (#1299's ahead.py, #1301's twotests.py, #1304's edges.py); bc/ (V325-V328's, the brief core's,
  and their fixture gonly2/, until the own pin move with step 2; run in `<scratchpad>/bc`, the clones rebuilt).
- This session's scratchpad: pin4/ (the pin move's copies), 1b/ and tw/ (rule reach 1b's extracts and clones),
  each deleted once its landing is confirmed. Rule reach 2's probes: `.night/verifier-keep/lf/`, for the lane
  check's call, its own piece.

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

The session is ready to clear and exit.
