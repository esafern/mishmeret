# A second close closed its successor, its plan (#1116; the operator's #1110, #1111): READY ONCE REVISED

notes/PLAN-SECOND-CLOSE.md at e4682d7ae46e on builder-second-close (one commit on main 8136afd, the plan alone, `git
diff --numstat`), read at its commit (`git show e4682d7:notes/PLAN-SECOND-CLOSE.md`, R46). The architect's answer
(#1123, 22:58:15) reached the Board before this read was written and was not read until after it (R59): every finding
below is this role's own. Every run is in `<scratch>/sc/`.

## The case, re-run (R1)

- The order: the operator's #1110/#1111 (Girsa's #1109), after the brief hook, in the operator's order.
- overlap.py (each role's "pausing 120 s before its close" lines in next.log; a second pause begun within 122 s of
  the one before it), over the first project's scratch/operator/next.log and Mishmeret's .night/next.log: "1360 lines,
  18 pauses, 3 overlapping" and "1602 lines, 30 pauses, 1 overlapping" - the plan's counts (its 1,596 for Mishmeret,
  a log that grew since). The four pairs, read line by line: girsa-verifier 12-16 04:35 (the first close stood down on
  words, 04:37:33); girsa-operator 21:45:51/21:47:48 ("started again in %0" at 21:48:10, then "not back at its shell a
  minute after /exit" at 21:51:14); girsa-builder 22:39:59/22:41:54 ("started again in %1" at 22:42:19, then
  "finished again within ten minutes" at 22:44:13); mishmeret-verifier 12-14 19:16 (words, 19:16:21). Each second
  pause came after a ring inside the first. Two successors closed, as the plan says.
- The code, at main: finish_hook.py's Popen of `agents.sh --next ROLE PANE [exit]` passes no session; agents.sh's
  `--next` checks the pane's @role tag, and its pause reads only the prompt; pi's close answers "busy". As the plan
  says.

## The design read

- Items 1-2 (one file, a token; the newest close pauses its full 120 s; nothing killed) answer the case: the ring
  stands the first close down (item 3), the second Stop starts the one close.
- Item 3: a UserPromptSubmit for this session, or a SessionStart for the role, removes the file. The close's own
  /clear fires a SessionStart (clear) for the role and removes it - harmless while `--next` reads the file before
  /clear and not after; the build must keep it so (no read before /exit).
- Item 4 follows from 1-3. Item 5 is the architect's.

## Findings

LOW 1. THE FILE IS KEYED BY ROLE; A ROLE RUNS MORE THAN ONE SESSION. In the first project a role's second sessions
(girsa-builder-2, -4; girsa-verifier-2, -4) finish with a closing sentence too: finish_hook.py takes the role from
`config.session_role()` - the base role - and starts `--next ROLE <its own pane>`, which stands down at the pane
check. second.py: 31 such lines in the first project's next.log ("pane %N was not given to it by agents.sh - nothing
typed", each under the base role's name), 0 in Mishmeret's. Under the plan, finish_hook.py writes
`<state_dir>/<role>.closing` before it starts `--next`, so a second session's finish replaces the main session's
token, and the main session's close stands down ("a later close ... took it over"), while the second session's
`--next` stands down at the pane check: neither closes. Item 3's SessionStart "for the role" does the same when a
second session starts. On the record, none of the 31 fell inside a pause of the role's main session (second.py, "0
inside a pause of the role's"): constructed, not seen. If never fixed: a second session finishing or starting within
a main session's 120-s pause leaves the main session unclosed, at its closing sentence. The revision says how a
second session is kept out - the file written only after the pane check `--next` makes (the pane's @role is the
role), or keyed by the session's address (role_sessions.address) - and a test of a second session's finish inside a
main session's pause.

NOTE 1. "The file is the state folder's, and outside every repository": both state folders are inside their
project's tree, git-ignored - Mishmeret's `.night` (`git check-ignore -v`: .gitignore:8) and the first project's
`scratch/operator` (.gitignore:52). The plan should say so; finish_hook.py already writes there (`keep`).

NOTE 2. The measure (the girsa-builder sequence replayed, RED on main) is the build's first step, said in the plan.
The case is counted on the record and re-run here; the replay is a test, checked at the build.

## The architect's answer (#1123, 22:58:15; notes/design/second-close-2026-12-16.md, 3f753de)

Read after the read above was written (R59).

- Item 5: A, ring as now - one reader decides; B would hold rings on a file whose writer may die; A's worst case
  loses a context, not a message. AGREED.
- The file's home, with two conditions. (1) KEYED BY THE PANE, NOT THE ROLE: the same hole as LOW 1, found apart (a
  second session's closing sentence writes the role's file and the base close stands down; a second session's start
  does the same), with its test - a base session and its second session in two panes, both closing, each close on its
  own pane, a start in one pane leaving the other's close standing. AGREED: it is LOW 1's fix; take it. (2) Written
  whole (a temporary file renamed over), with uuid4().hex as the token. AGREED.
- The architect read the plan's counts and did not run them; this role's overlap.py ran them (above).

## The verdict

READY ONCE REVISED: LOW 1 (the architect's condition 1 its fix), NOTE 1-2; the architect's item 5 A and condition 2
to take whole. The case occurs (two successors closed on 12-16, both in the first project); the
design answers it. The revision is read once; the build is checked once, at its final commit.

## The revision at 5226a36886b6 (#1131): READY

One commit on e4682d7, the plan alone (`git diff --numstat`: notes/PLAN-SECOND-CLOSE.md +25 -18), read at its commit
(`git show 5226a36:notes/PLAN-SECOND-CLOSE.md`).

- LOW 1: TAKEN. `<state_dir>/closing/<pane>` (plan:43-46); board_hook removes its pane's file at UserPromptSubmit when
  it names this session, and at SessionStart; another pane's close stands (:59-62); the two-pane test (:98-99) and
  test_board's "another pane's file stays" (:100-101).
- The architect's condition 2: taken (:50-52, rename in the same folder, uuid4().hex). Item 5 A: taken (:69-73).
- Under pi: "pi_guard.ts already runs both events through the same hook" - main's pi_guard.ts:215 (SessionStart) and
  :224 (UserPromptSubmit), `git grep`.
- The close's own /clear: `--next` reads "each second of its pause, before /clear, and pi's close request" (:53) -
  no read after /clear, so the SessionStart its own /clear fires harms nothing. Holds.
- NOTE 1: NOT TAKEN. "outside every repository" stands (:78). Carried to the build: its README or REFERENCE line says
  the state folder's place as it is (inside the tree, git-ignored).
- NOTE 3 (new). "The file is removed when the close ends" (:55) does not say by which close. Built as a removal at
  every end (an EXIT trap), a close standing down on another's token removes the newer close's file, and that close
  then stands down on "the file gone" (:95): neither closes - the case itself. The plan's girsa-builder test (:96, one
  /clear and one start) is RED under that reading, so the build is held; the build says it: removed only by the close
  whose token it holds.

THE VERDICT: READY - NOTE 1 (carried to the build), NOTE 3. The build is checked once, at its final commit.

## The plan's head at b4fd60bbd3f7 (#1136): READY

The builder's second revision (#1136) went out before #1139 reached it: 51a335a, 8ee6aae, b4fd60b on 5226a36
(`git log`; notes/PLAN-SECOND-CLOSE.md alone, +13 -6). NOTE 1 taken (the state folder inside the tree, git-ignored,
both named); the close's own /clear said in item 1 (no read after /clear). NOTE 3 came after it and is the build's.

The architect's #1135 (after the plan's READY, on 5226a36): `<state_dir>/closing/` is a new folder - finish_hook
makes it before its first write, a failed write is said in next.log, and no test makes the folder first (a fixture
that does hides a writer that never makes it). AGREED: read at the build (R49), with NOTE 3.

THE VERDICT: READY at b4fd60b (#1139's word, its head moved); NOTE 3 and #1135's folder for the build.

The architect's #1146 (notes/design/second-close-2026-12-16.md, "## Since: who removes the file", b296f9b): NOTE 3's
fix still reads, then unlinks - a newer close renaming its line in between is removed all the same (a check-then-
write race in this role's own suggestion, not run for it before it was sent, R37). CONDITION 3: the close never
removes the file; its removers are board_hook (a prompt naming its session, a start in its pane) and the next close's
rename. AGREED, and it replaces NOTE 3's fix. Read for each end: Claude Code's close types /clear, whose SessionStart
removes it; pi's close quits and starts, whose SessionStart runs through main's pi_guard.ts:215; an `exit`, or a
close standing down, leaves it, and under A no reader acts on it but a close holding its token. At the build: the
girsa-builder test, and a close standing down leaving the newer close's file as it was.

The plan at 429a86f290b9 (#1152; 033d81d, 429a86f on b4fd60b, the plan alone, +16 -4): condition 3 in item 1 and
Files ("removes it never"), and "## For the build" - condition 3 with its two tests, the writer making its folder
(#1135), the folder's place in README or REFERENCE. Each is a point agreed above; no new verdict (a notes-only change
taking them). The build is read against this section.

## The build at 77d59c41c6ec (#1171): READY TO LAND

builder-second-close at 77d59c4 (`git rev-parse`), on main c37e73b8: the code is e9ee5a5's (77d59c4 a state commit
after it, `git diff --stat`). Every run on a `clone -s` at 77d59c4 (`<scratch>/sc/copy`), or at c37e73b with the
build's two test files (`sc/onmain`).

- THE CODE, read (R46, `git diff c37e73b8 77d59c4`). finish_hook.py: after the pane check, `begin_close` writes
  "<sid> <token>" (uuid4) to a `.part` file and `os.replace`s it over `closing/<pane>`, the folder made first; a
  failure is said in next.log by `_logged` and no close is started; the Popen carries MM_CLOSE_TOKEN. agents.sh:
  `own_close` (no token: as before; else the file's last word is its token) before each second's prompt read and once
  after the pause, before the pi close or /clear; `stood_down` says and exits; nothing removes the file (condition 3).
  board_hook.py: `stand_down_close` at UserPromptSubmit (the file naming this session) and SessionStart (any), the
  pane from config.TERMINALS as finish_hook reads it, a subagent's event left; faults leave the file. Both sides take
  the folder from `config.expand` of state_dir, as agents.sh's MM_STATE_DIR. Under pi: Stop runs at agent_settled
  (pi_guard.ts:247) and every event carries the one `session_id` (:165), so a pi prompt removes its Stop's file.
- R64, every part of the plan in the build: the file per pane, whole, its token; the folder made by the writer and a
  failed write said (#1135); the reads in the pause and before /clear, none after; condition 3; board_hook's two
  events; the tests named in Files and "For the build" (the Stop hook's file and token, with `assert not
  closing.exists()` before it; the stand-downs on another token and the file gone, in the pause and at the last read;
  the girsa-builder sequence, which holds the girsa-operator one too, as the build says; the two-pane case; the board
  test); 15 rows and their manifest entry; README and REFERENCE, the folder's place in both.
- THE GATE: `land.py gate --tree <copy>`, rc 0, "411 passed, 4 warnings in 587.64s" (the builder's 411).
- THE MEASURE, RE-RUN: on main's code with the build's tests, `-k ring_inside_a_finish_pause` - "4 failed, 1 passed"
  (the second session's own pane passes on main too). The girsa-builder case's next.log: two "pausing", "cleared,
  exited and started again in %3", then "told you: cleared, but its pane is not back at its shell a minute after
  /exit" - the second close typed /clear and /exit into the session the first had started (girsa-operator's ending,
  the run's timing). On the build: "7 passed" with the Stop hook's and board_hook's tests; the girsa-builder case's
  next.log: "pausing", "a later close, or a turn of its own after its closing sentence, took it over - nothing
  typed", "pausing", "cleared, exited and started again in %3"; one /clear, one /exit, one start typed; the file left
  holding the second close's line.
- THE MUTATIONS: drill.py from the copy, `--only notes/second-close/mutations.json --workers 1` (the CPU at 17.92% and
  25.40% idle): "rows 15: RED 15, GREEN 0, apart 0, EXIT 0, faults 0, timeouts 0", rc 0. Each first `E` line read on
  its own rule: s1 the token missing from the close's environment; s2, s3 no file to read; s4 two equal tokens; s5
  no next.log line; s6 "../x" taken; s7 "6" seconds slept where 3; s8 a last-second ring typed through; s9 two closes
  typing ("not back at its shell"); s10 no-token closes typing nothing; s11 nothing typed (the first close's removal
  stood the second down); s12, s13 the board test's "the close stands"; s14, s15 the close typing through a ring or
  a start. None red by the test's own parse (NOTE 1).
- R55 probes (`sc/dots.py`): a pane named "." or ".." passes `close_file`, names a folder, and `begin_close` fails -
  said, no close - leaving its `.part` file (NIT 1).

NIT 1. close_file's `[\w%.-]+` admits "." and "..", which name the closing folder and the state folder; the
replace onto a folder fails, and its `.part` file is left in closing/ (dots.py: "..<token>.part", "...<token>.part").
Seen if never fixed: nothing - tmux's pane is "%N", WezTerm's "N". If touched: refuse names of dots alone, and unlink
the part file when the replace fails.

NOTE 1. On main's code the girsa-builder case went red by an IndexError in `_closes` (tests/test_sessions.py:1480),
not by its assertion: the two closes' stub `send-keys` lines interleaved in typed.txt ("send-keys -t %3
/clearsend-keys -t %3 cd ..."), and `split("send-keys ")[1]` found no second part on the line left over. The red is
the case (next.log shows it), and no row went red that way; the measure would read cleaner with one write per stub
line. Nothing asked.

R54: net lines - finish_hook.py +49, board_hook.py +26, agents.sh +16, tests +167 (test_sessions +134, test_board
+33), README and REFERENCE +10, rows 17 and the manifest's entry 11. R5, helpers tried: config.expand and
config.TERMINALS (used, as finish_hook already reads them), finish_hook.close_file (one path, shared by board_hook),
agents.sh's `say` (used; `_logged` is the first Python writer of next.log, `git grep "next\.log"` over mishmeret/*.py),
os.replace for the whole write; no second path found.

THE VERDICT: READY TO LAND - NIT 1, NOTE 1, neither blocking. The case is run: on main's code the second close
typed into its successor; on the build it stands down and one close acts.

## The landing (#1187)

LANDED 1d3f95a1..f7c1d497: the code, tests, docs, plan and rows over the landed range and over c37e73b8..77d59c4 give
one `git patch-id --stable`, cec96f994f68 (10 files, +437 -3, both); f7c1d49 is on main (`merge-base --is-ancestor`).
Checked, no escape, no ESCAPES row. NIT 1 and NOTE 1 stay open, in the builder's state.

## Scratch

`<scratch>/sc/` (emptied by the 12-17 restart): overlap.py, second.py and their outputs; copy/ (77d59c4: gate.out, drill/, runs/), onmain/
(c37e73b with the build's tests; measure-main.out), measure-build.out, one.out, bt/, dots.py and dots/.
