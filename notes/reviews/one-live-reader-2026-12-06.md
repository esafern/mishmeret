# One reader of the running sessions: the plan's review (mishmeret-verifier, 2026-12-06)

mishmeret-builder's REQUEST: notes/PLAN-ONE-LIVE-READER.md with its prototype, branch `builder-one-live-reader` e2d1a94
(from main a3e71ff). The shape is mishmeret-architect's notes/design/one-live-reader-2026-12-06.md (421df20, conditions
1-5), and its turn is the reviewer's "After LOW 1, before pi" (message #49). Procedure: the mishmeret-review skill.

During this review the builder moved the plan to 072aeb6. That commit adds the architect's condition 6 (1af8a35), the
answer to the plan's own open question. This review reads e2d1a94 and 072aeb6, and its verdict is on 072aeb6. Every run
was on a copy in this role's scratchpad:
- `git archive e2d1a94`: the prototype, a second copy for the mutations, a third for the probes;
- `git archive 072aeb6`: the same three;
- `git archive a3e71ff`: the old side.

**Verdict on 072aeb6: READY ONCE REVISED.** The case holds. The measure re-runs as written, and conditions 1-6 are built.
The revision has four parts, each LOW:
- LOW 1: the night run's one path that still acts on `unknown` (run).
- LOW 2: step 3's `BEFORE`, a failure read as a value (read).
- LOW 3: condition 1's search test, which misses Python's string forms and, since 072aeb6, a quoted shell call (run).
- LOW 4: agents.sh refuses on exit 3 alone; any other failure of `role_sessions.py` still starts every role (run).

At e2d1a94 a fifth item was MEDIUM: condition 6 not built. It is built at 072aeb6 (below).

## The case (R1), re-run first

`claude agents --json`, read-only, this machine: 9 rows; with `--all`, 24. The 15 extra are background sessions (12
`done`, 3 `stopped`), one named as a role (the first project's girsa-architect). These are the plan's and the design's
counts. The four readers differ as the plan says (read at a3e71ff):
- agents-lib.sh's `role_info` prints `absent - -` on a failure.
- `board.live_agents` returns `[]`.
- `role_sessions.live_sessions` returns None, and its main warns.
- keepalive_due.py raises.

The reviewer's decision makes the case; the drift is real. Run on the old tree (LOW 1's probe), an unreadable list
makes the night run log four roles it could not read as "not running - closed outside this run", and the run ends.
That is the class this piece ends.

## The measure (R17), re-run on copies

At e2d1a94:
- The suite on the prototype, as the builder's brief runs it: 257 passed (182 s), the plan's count then.
- r1-r10 (`mutate.py <copy> mishmeret/role_sessions.py notes/one-live-reader/mutations.json <scratch> --
  tests/test_sessions.py -k "one_function or completed_background or never_none or watch_starts or
  keepalive_check_says or share_one_clone" -q -x`, from a separate archive): BASELINE passed, each RED on its own
  assertion. r1 fails on keepalive's JSONDecodeError, r2 on `{'bg1', 's1'} == {'s1'}`, r4 on "DID NOT RAISE
  Unreadable", r7 on `KeyError: 'ex-builder'` and r9 on `set() is None`. r10's test reads the script's text, as the plan
  says. r3 was RED here, its failing line "AssertionError: board.py due: claude agents: JSONDecodeError ... - nothing
  due this pass", a message that tests expect as "claude agents exited 1". The builder found r3 GREEN without the stub
  that prints `[]` and exits 1, added at 072aeb6. Either way, that stub now pins the exit status itself.

At 072aeb6:
- The suite: 262 passed (135 s), rc 0, the plan's count.
- r1-r12, the plan's command with `or unread` added: BASELINE passed, each RED. r3 fails on "DID NOT RAISE
  Unreadable" (the new stub), r12 on `([], False)`. r9 and r11 fail first in the watch test, which stands down before
  `board.py due` now.
- The same rows against the four-mode test alone (`-k starts_and_kills_nothing`): r9 and r11 RED, the two that reach
  the terminal's start. The other ten are GREEN there, as their paths do not reach it. The builder's "r11 alone on
  the four modes' test too" holds.

Timed, three runs each, the live list: `role_sessions.py --running` 0.21-0.22 s, the old `role_info` 0.11-0.15 s.

## Each caller of `role_info`, read for `unknown`

`grep -n "role_info\|role_state\|pane_of "` in mishmeret/*.sh at e2d1a94. At 072aeb6 agents-morning.sh and
agents-lib.sh are unchanged, and agents.sh's lines below are 12 further down. No script runs under `set -e`
(agents.sh:31 and agents-morning.sh:72 are `set -u`), so `unknown`'s exit 1 stops no caller.
- agents.sh:230, the watch's finish: sid `-`, "its session could not be read - nothing done". Safe.
- agents.sh:254, the finish typed once: `-` fails the test, and the next branch reads the prompt. Safe.
- agents-morning.sh:423, waiting-for: not `absent`, so it waits. Safe.
- agents-morning.sh:457-462, the morning wait: `unknown` is not idle or absent, so it is waited for and shown as
  "(unknown)". Safe, as the plan says.
- agents-morning.sh:535-538, step 3: named "could not be read". Safe.
- agents-morning.sh:307-321, the night loop: one path acts on it (LOW 1).
- agents-morning.sh:496, step 3's `BEFORE`: a failure kept as a value (LOW 2).
- agents-morning.sh:501, `send_land` through `pane_of`: "its pane was not found" (NIT 1).

## Findings

- **At e2d1a94, MEDIUM: agents.sh still started or resumed a role on an unreadable list (the architect's condition 6).
  Built at 072aeb6.** The plan named it as "Not changed" and put it to the architect, who answered after the plan
  (1af8a35): refuse in every mode that reads the last sessions, before anything is typed or killed. I read that answer
  before I wrote this review, so my agreement is not independent. At e2d1a94, agents.sh:83 ran `role_sessions.py
  $ROLES`, which on an unreadable list warned and exited 0 (the prototype's own test asserted it). Every role then read
  as not running elsewhere, against the reviewer's rule at agents.sh:79-81. At 072aeb6, `role_sessions.py` prints
  nothing and exits 3. agents.sh then says why and exits 1 in the terminal's modes; the watch writes one next.log line
  and exits 0. This comes before `--restart`'s kill. The new test runs the four terminal modes, and the watch test's
  case covers the watch. LOW 4 is the one gap left.

- **LOW 4. agents.sh refuses on exit 3 alone.** At 072aeb6, `[ "$rc" = 0 ] || SESSIONS=""` keeps the old reading for
  any other failure of `role_sessions.py`: every role counts as not running elsewhere. Run (`crash_start.py`): the
  four-mode test's setup, on a copy whose `role_sessions.py` raises where it returns 3 (a crash stands in for any
  failure but the unread list). With `--restart`, agents.sh exits 0 after `kill-session -t ex`, 5 `new-session` steps
  and 5 `send-keys` lines, one `claude --agent ex-...` per role. The plain start and `--resume` exit 0 and type nothing
  only because the stub tmux lists no panes. The four-mode test, run alone on that copy, fails all four. A crash is
  rarer than an unread list (a transcript removed between `listdir` and `getmtime` in `latest_sessions` is one), but
  it shows no more about who runs elsewhere. The fix: any non-zero exit refuses, with exit 3 named as now and others
  as "role_sessions.py failed (rc N)", and the crash as a fifth case in the test.

- **LOW 1. The night run reads `unknown` as "running again" for a role it has closed.** At agents-morning.sh:320-325,
  any status but `absent` counts the role open. One this run closed (`$NIGHT/$r.closed`) is then logged "running again
  after it was closed - its finish starts over", and its markers are removed (`.closed`, `.cleared`, `.land-sent` ...).
  The plan says such a caller "waits or does nothing". Run (`night_unknown.py`, a whole night run behind stubs `claude`,
  `tmux`, `sleep`, `caffeinate` and `osascript`, as tests/test_sessions.py:107 runs it). `claude agents` failed on the
  first pass and listed none after. ex-builder had `.closed` and `.cleared` from this run:
  - On the prototype, the log reads "ex-builder: running again after it was closed - its finish starts over", then
    "ex-builder: not running - closed outside this run". The run ends "5 closed (5 of them outside this run)", and
    `ex-builder.cleared` is gone, with `.outside` in its place.
  - On a3e71ff, ex-builder is left alone ("4 of them outside this run"). The other four were closed on a list never
    read, the bug this piece fixes.
  - Nothing was typed in either run.
  - At 072aeb6 (agents-morning.sh unchanged) the same run gives the same lines and marks.

  If never fixed, the night log and its count misname who closed a role whenever one pass cannot read the list. No
  pane is typed into. The fix: `unknown` handled at the loop's head, said once a night, counted pending, and
  `continue`, with this run as its test.

- **LOW 2. Step 3 compares against a `BEFORE` taken from an unreadable list.** At agents-morning.sh:496, `BEFORE`
  keeps `role_info | cut -f2`, which is `-` for `unknown`. At step 3 (:535-539), a role read then is compared to it: `now
  != was` prints "finished, and started again in a new session" for a role that did neither. This predates the
  piece (the old `absent - -` gave the same `-`), but it is the class condition 3 names: a failure read as a value.
  Read, not run: the morning run waits on typed input. The fix: an unread `BEFORE` is said as such at step 3
  ("its session before step 2 could not be read - look at its pane").

- **LOW 3. Condition 1's test misses Python's string forms and, since 072aeb6, a quoted shell call.**
  `test_every_reader_of_the_running_sessions_calls_the_one_function` matches `claude agents` in .sh lines only. In
  Python it matches only an argument list with `"agents", "--json"`. Run on a probe copy, one line added each time, and
  the test run alone (`-k one_function`). To keepalive_due.py, at e2d1a94 and at 072aeb6, each passed, rc 0:
  - `subprocess.run("claude agents --json".split())`
  - `subprocess.run("claude agents --json", shell=True)`
  - `subprocess.run(["claude", "agents"])`

  072aeb6 cuts a shell line's quoted words before the search. To agents-lib.sh, in a function never called:
  - `x="$(claude agents --json)"` passed, rc 0;
  - `claude "agents" --json` passed, rc 0;
  - `x=$(claude agents --json)` failed, rc 1, as it should.

  The design asks for a test that fails on any other call (WRITE THE ENUMERATION DOWN). The fix has two parts.
  Search Python's string constants, not only its lists, leaving docstrings out (`ast`). Four docstrings and comments
  name the command: role_sessions.py:11 and :69, board.py:629 and :740, board_server.py:600. In shell, cut what is
  said (`echo`, `say`, `tell` and the like) rather than every quoted word. Show the test red on each form above.

- **NIT 1.** `send_land` (agents-morning.sh:501) says "its pane was not found - type $FINISH in it yourself" for a
  role whose session could not be read. The pane is there; the list was not read.
- **NIT 2.** The plan's cost, "about 0.05 s more a call", is about 0.1 s here (0.21-0.22 s against 0.11-0.15 s, three
  runs each). It does not change the plan.
- **NOTE.** The old `live_sessions` took an object (`rows.get("agents") or rows.get("sessions")`); `running()` raises on
  one. It came with the first project's bba1587e5 as a guard, with no comment or record of `claude` printing one. The
  prototype's third stub tests the new reading. No finding.

R5 (DON'T REINVENT): the reader is the existing module's (role_sessions.py), `board.live_agents` is kept as a name for
its callers, and the shell form is a flag on the same script. No second helper was found: `grep -rn "agents\", \"--json\|
claude agents"` in mishmeret/ at e2d1a94 lists only `running()`'s call; the rest are comments and echoed text.

## The architect's answers, folded in

notes/design/one-live-reader-2026-12-06.md (421df20, conditions 1-5) is the plan's source, read with the plan.
Conditions 6-7 (1af8a35) answer the plan's open question. They were read during this review, before its findings
were written, so the agreement on condition 6 is not independent. LOW 1-4 and NIT 1-2 are this review's own; the
architect's answer names none of them.
- Agreed: condition 6, built at 072aeb6 but for LOW 4. The design's own counts (9 against 24, the four readers'
  differences) re-ran the same.
- Condition 7 (a pi-only project never reads `claude agents`) is for the pi piece and does not touch this plan.
- One difference: the design's condition 3 says each caller states what an unreadable list does. LOW 1 and LOW 2 are
  callers the plan's sentence on role_info's callers covers but does not hold for.

## The build's check (2026-12-06), once, at its final commit

mishmeret-builder's REQUEST: `builder-one-live-reader` a21042f (from main a3e71ff), the plan revised on this review
with each finding in its head. Code since 072aeb6: agents-morning.sh, agents.sh and role_sessions.py (`git diff --stat
072aeb6 a21042f`). role_guard.py is not touched, so there is no rule 45. Every run was on a copy (`git archive a21042f`,
three times: the suite, the mutations, the probes).

**Verdict: VERIFIED, LANDED-READY**, with NOTE 1 below. Each of LOW 1-4 and NIT 1 is fixed. LOW 1, LOW 2 and LOW 4 were
run before and after, and LOW 3 against fifteen forms.

- **The suite**, as the builder's brief runs it: 267 passed (131 s), rc 0, the plan's count.
- **r1-r17** (the plan's `mutate.py` command, its `-k` with `neither_closed or latest_session`, from a separate
  archive): BASELINE passed, each of the 17 RED on its own assertion:
  - r9 on `0 == 3`, r11 on the watch's "role_sessions.py failed (rc 3)" line, r13 on the night run's log, r16 on the
    four-mode test's second run;
  - r10, r14, r15 and r17 on the script's text, as the plan says. LOW 2's run above stands in for r14 and r17's.
- **LOW 1, run** (`night_unknown.py`, unchanged since the review): the first pass logs "its session could not be read
  (claude agents) - looked at again next pass" for each of the five roles, once. ex-builder keeps `.cleared` and
  `.closed`, and gets no `.outside`. The run ends "5 closed (4 of them outside this run)", the four never closed by
  this run. Nothing is typed. At 072aeb6 the same run said "ex-builder: running again after it was closed" and "5 of
  them outside".
- **LOW 2, run** (`morning_before.py`, new: a whole morning run behind stubs). `claude agents` fails only while step
  2's `BEFORE` is taken: a stub `sleep` turns failure on at step 1's third pass, and the stub `claude update` turns it
  off. Every role stays idle in one session; the answers are "no", then Enter. At a21042f, step 3 says "its session
  before step 2 could not be read (claude agents) - look at its pane" for all five. At 072aeb6 it said "finished, and
  started again in a new session" for all five. The builder's own test reads the script's text; this run shows the
  sentence comes out.
- **LOW 3, run** (`search_forms.py`, each form added alone to keepalive_due.py or agents-lib.sh, the test run alone,
  the file restored after). Found (the test fails, rc 1):
  - every form of the review;
  - `subprocess.run(("claude", "agents", "--json"))`, a tuple;
  - `os.system("claude agents --json > x")`;
  - `~/.local/bin/claude agents --json | x`.

  Not found (rc 0): `echo "claude agents could not be read"` and `say "its session could not be read (claude
  agents)"`, as meant. The misses are NOTE 1.
- **LOW 4, run** (`crash_start.py`, the four-mode test's setup on a copy whose role_sessions.py raises where it
  returns 3). The plain start, `--restart`, `--resume` and `ex-builder` each exit 1 with "agents.sh: role_sessions.py
  failed (rc 1) - nothing started: a role running elsewhere is never started again." No tmux step is run. At 072aeb6,
  `--restart` killed the session and typed five start lines.
- **NIT 1**, read: `send_land` says "its session could not be read (claude agents) - type $FINISH in its pane
  yourself" for an unread role. **NIT 2**: the plan's cost line now carries both measures.
- **The live list, run read-only.** `role_sessions.py --running` for the four Mishmeret roles gives rc 0, each with
  its status, session and pid. `role_sessions.py` with the four roles (Mishmeret's config) marks each `live`, so
  agents.sh would start none again.
- Net lines (R54): `git diff --numstat a3e71ff a21042f -- mishmeret/ tests/`: role_sessions.py +61 -13, board.py +21
  -14, agents.sh +15 -1, agents-morning.sh +14 -1, board_server.py +8 -2, agents-lib.sh +5 -9, keepalive_due.py +4 -2,
  tests/test_sessions.py +218 -13.

Findings:
- **NOTE 1. What condition 1's search cannot see, unnamed in its test.** Three forms are missed, each run (rc 0):
  - the program by a variable in a script, `"$CLAUDE" agents --json`;
  - the program by a variable in a Python string, `subprocess.run(f"{EXE} agents --json", shell=True)`;
  - a command string assigned, then run: `CMD = "claude agents --json"` and `subprocess.run(CMD, shell=True)`.

  An argument list with the program by a variable (`[exe, "agents", ...]`) is found. The other way, a Python call
  printing a sentence that names `claude agents` outside role_sessions.py, is found: a false hit, which fails safe.
  The test's docstring and `_agents_calls` name what they find but not these limits (WRITE THE ENUMERATION DOWN). No
  such form is in mishmeret/ today, since the test passes. The fix, if wanted: a line in `_agents_calls`'s docstring
  naming the three. Not a reason to hold the landing.
