# mishmeret-verifier - current state

Rewritten in place when a check ends and at the end of a session; the log is `notes/LOG-mishmeret-verifier.md`.

## Now

- Mishmeret's gate runs the config's `python`, the main clone's .venv (8370090, V199): `python3 .claude/land.py`.
- This role's notes through V288 are on main. It lands them itself, with `land.py land mishmeret-verifier notes` from
  its worktree `~/work/mishmeret-verifier`, on its own branch.
- Landed as checked, ESCAPES rows written (the log has each): the missed ring (3229050, V267); the check wrapper's
  hole (7f8e6c8, V271); the names check (V278); the brief hook (V284); R64 (a4501a2, V269 - no row, not a fault).
- Own pin c37e73b (5df8d57, V286): it carries R64, the brief hook (briefs handed back at a compaction), the hold fix
  (land.py waits on the hold itself), `--waiting-on N` and `--for ROLE-N`.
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

0. The own pin move c37e73b -> f7c1d49 (#1193): READY TO LAND at 0612347 (V289, #1194, typed). Its landing, when
   the operator reports it: `git patch-id --stable` over the landed range against 2629cc5..0612347's; the new main
   pins f7c1d49. The second close's NIT 1 and NOTE 1 are in the builder's state. The first project's pin move past
   f7c1d49 is girsa-operator's.
0b. OWED, by record (R64): the first project's briefs' first line, girsa-operator's, at its pin move past c37e73b
   (#1072). Mishmeret's three owed brief parts are in a87a658 (V285).
0c. With the builder, its pieces if taken: NOTE 3 (main's guard past the hook's 15 s on long commands, #1032, #1035);
   the missed ring's NOTE 1 (a typed /compact or `!` command reads as a turn, #1009).
1. pi piece 1's live case: PASSED (V53) but a night run's close, not yet seen. pi piece 2's idle-limit step is read
   at the architect's first start after a means run (V51); V131 LOW 1's code half is the builder's.
2. The uv plan (notes/PLAN-UV-SUPPORT.md, 1419fc6): NOT READY (V37); its rewrite on #20 A and #21 A is read here once.
3. The no-tmux piece (notes/PLAN-NO-TMUX.md): plan READY ONCE REVISED at 2aa21b8 (V14); the reviewer did not
   approve it at 62d8d6d (Board #6: refine first). **Waiting on the reviewer:** the route, once asked again.
4. The job-slots plan READY ONCE REVISED at d02dba9 (V256, #916): its revision not re-read; its build checked once,
   against the design as amended on all four (#920, a6daff4). The drill's full run waits on the operator's word (#685).
Done and on main through V288 (the log has each). The tab icon (V17-V23) is done when the reviewer's tab shows it.

## Scratch

- /private/tmp is emptied by the 12-17 restart (#1184). Kept, in this worktree's git-ignored
  `.night/verifier-keep/`: note3/ (alone.sh, hookrun.py, prof.py, live.py - NOTE 3's probes, until the builder takes
  it) and js/ (#903, the job-slots case's probes). The drill's round (rd/, #685) is not kept: its results are in
  notes/reviews/mutation-drill/, and a round is run again from main. Deleted at the 12-17 finish: the earlier
  sessions' rd/, js/ (copied first, `diff -rq` equal) and cw/. This session's scratchpad holds pin3/ (#1193's
  runs: r50.sh, c/, w/, k/, g/), disposable once the move lands. No private file kept.

## How to resume

- The start reads, then the inbox. Every message goes on the Board alone and the watch rings it; SendMessage carries
  only "URGENT: message #N" after a Board text beginning "URGENT:".
- A notes landing: land.py waits on another role's hold itself (own pin past 5f8c0e4; held.py retired, V286). An
  uncommitted review is set aside (a patch and a copy), the file checked out, landed, the patch applied and `cmp`'d.
- A `git clone` copy is its own checkout, with no pin: run shimmed commands from a worktree, or set MISHMERET_DIR.
- The guard refuses every command whose text names either file in `guard.sensitive_paths`: such a message or note
  goes as a file (`--text-file`, `-F`).
- A probe that runs the guard's main() sets MISHMERET_BOARD_DIR to a scratch folder (V166), and runs without `-I`.
- Running agents.sh in a probe: `env -u TMUX TMUX_TMPDIR=<scratch> WEZTERM_UNIX_SOCKET=<scratch>` first (V205).
- A pin folder is read by absolute paths, never `cd` (V137, V158).

The session is ready to clear and exit.
