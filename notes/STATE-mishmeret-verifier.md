# mishmeret-verifier - current state

Rewritten in place when a check ends and at the end of a session; the log is `notes/LOG-mishmeret-verifier.md`.

## Now

- Mishmeret's gate runs the config's `python`, the main clone's .venv (8370090, V199): `python3 .claude/land.py`.
- This role's notes through V308 are on main, but for notes/reviews/guard-timeout-2026-12-17.md (#104's plan,
  V305): untracked in the worktree until the architect's Q1-2 answer (#1285) is folded in after it (R57). It lands
  them itself, with `land.py land mishmeret-verifier notes` from its worktree `~/work/mishmeret-verifier`.
- Landed as checked, ESCAPES rows written (the log has each): the missed ring (3229050, V267); the check wrapper's
  hole (7f8e6c8, V271); the names check (V278); the brief hook (V284); R64 (a4501a2, V269 - no row, not a fault);
  guard-measure's time check (89dc4ff, V308: the stale self-check row's).
- Own pin f7c1d49 (bd4a3af, V290): the second close (one close per pane) on c37e73b's R64, the brief hook, the hold
  fix (land.py refuses a notes move inside another's hold), `--waiting-on N` and `--for ROLE-N`.
- The drill's results: notes/reviews/mutation-drill/ (V221-V222). Board #80 A: the drill is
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

0. The operator's round 18ee5b8 (LOW 1's words) READY TO LAND (V308, #1299): its landing confirmed by patch-id.
   Its LOW 1 (round) and NIT 1, and LOW 2 on beabc29 (the self-check in no drill), the operator's: suggested as one
   piece, checked here once. #103's plan READY ONCE REVISED at bad6649 (V304, #1288; the architect's 9bb1698 folded in,
   V306; revised 9a53978, #1296) and #104's at 8bfe275 (V305, #1291; revised 538a823, #1295). #103's build re-runs
   keep's sc/ (lost.py, nlcount.py, count.py, probes), with a body refused only by its folder; #104's, keep's gt/
   (writetime.py, dlprobe.py); each on fresh extracts (guard-measure's extract.py), rule 45 whole, timed. Rule reach 7's
   plan READY ONCE REVISED (V301), revised at 06de41a (#1275): its build checked once against the review, the
   architect's 3913771 and 0e0c5ab; keep's mr/probe_miss.py re-run. The first project's pin move past f7c1d49 is
   girsa-operator's; the status-report adds' NOTE 1 the builder's.
0b. OWED, by record (R64): the first project's briefs' first line, girsa-operator's, at its pin move past c37e73b
   (#1072). Mishmeret's three owed brief parts are in a87a658 (V285).
0c. With the builder: NOTE 3 (the guard past the hook's 15 s, #1032, #1035) - Board #96 A: measured first, after B,
   its own piece (#1213), checked here once; the missed ring's NOTE 1 (a typed /compact or `!` command reads as a
   turn, #1009).
1. pi piece 1's live case: PASSED (V53) but a night run's close, not yet seen. pi piece 2's idle-limit step is read
   at the architect's first start after a means run (V51); V131 LOW 1's code half is the builder's.
2. The uv plan (notes/PLAN-UV-SUPPORT.md, 1419fc6): NOT READY (V37); its rewrite on #20 A and #21 A is read here once.
3. The no-tmux piece (notes/PLAN-NO-TMUX.md): plan READY ONCE REVISED at 2aa21b8 (V14); Board #97 A (#1216): HELD,
   the reviewer's #6 questions answered when the tmux-servers piece (d4c6d87) is planned, the route asked then.
4. The job-slots plan READY ONCE REVISED at d02dba9 (V256, #916): its revision not re-read; its build checked once,
   against the design as amended on all four (#920, a6daff4). The drill's full run waits on the operator's word (#685).
Done and on main through V307 (the log has each). The tab icon (V17-V23) is done when the reviewer's tab shows it.

## Scratch

- Kept, in this worktree's git-ignored `.night/verifier-keep/` (each a probe a later check re-runs; sc/time45.sh
  names the old scratch's paths): note3/ (NOTE 3's probes, now #104's, until its build), js/ (#903, the job-slots
  case), sc/ (#103's), gt/ (#104's), mr/ (7's), each until its build. The drill's round is run again from main.
- Deleted at the 2026-12-17 evening finish (V307), each its own command: the scratchpad whole - ia/ (the private
  extracts), ib/, md/, sc/, gt/, mr/ (copies, outputs), then the rest (680K of outputs).

## How to resume

- The start reads, then the inbox. Every message goes on the Board alone and the watch rings it; SendMessage carries
  only "URGENT: message #N" after a Board text beginning "URGENT:".
- A notes landing: land.py refuses it inside another role's hold - run it again after the release (own pin past
  5f8c0e4; held.py retired, V286). An
  uncommitted review is set aside (a patch and a copy), the file checked out, landed, the patch applied and `cmp`'d.
- A `git clone` copy is its own checkout, with no pin: run shimmed commands from a worktree, or set MISHMERET_DIR.
- The guard refuses every command whose text names either file in `guard.sensitive_paths`: such a message or note
  goes as a file (`--text-file`, `-F`).
- A probe that runs the guard's main() sets MISHMERET_BOARD_DIR to a scratch folder (V166), and runs without `-I`.
- Running agents.sh in a probe: `env -u TMUX TMUX_TMPDIR=<scratch> WEZTERM_UNIX_SOCKET=<scratch>` first (V205).
- A pin folder is read by absolute paths, never `cd` (V137, V158).

The session is ready to clear and exit.
