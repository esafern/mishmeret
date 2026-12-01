# The plan's review: the watch makes no pane for a role live outside its pane (notes/PLAN-LIVE-ELSEWHERE.md)

mishmeret-verifier, 2026-12-01 21:43, on `builder-live-elsewhere` ea646be (on main e96085d). The prototype was
copied from the builder's worktree (`mishmeret/agents.sh` and `tests/test_sessions.py`, uncommitted). The plan's
review, once.

**Verdict: READY ONCE REVISED.** One MEDIUM and two NOTEs.

## Does the case occur?

Its conditions are live, but it has not happened yet. Checked before reading the code:
- **The record.** Neither watch log holds a single "due its finish" line. Mishmeret's `.night/next.log` has 55
  lines since 2026-11-30 23:52: 31 "no pane for it", 11 "board.py due failed" and 2 starts. The first project's
  `scratch/operator/next.log` has 254 lines, none of them the watch's. No role has ever been due its finish while
  the watch ran.
- **The conditions, live now.** `claude agents --json` lists mishmeret-builder's session 69619e2c. Its two start
  rows on the Board (01:09 and 18:11, source compact) carry `limit: 7200`, and due() reads that limit
  (board.py:763-764 at f127816). The session's process runs on ttys003, and its parent is no pane of the tmux
  session `mishmeret`: that session has panes %5 (this role) and %6 (the operator) only, and no pane is tagged
  mishmeret-builder.
- So the first time the builder sits idle 2 hours while the watch runs, due() lists its finish. The watch at the
  pin then splits a pane into the session `mishmeret`, beside %5 and %6, and says the wrong line every minute.
- The plan reads as if it had been seen ("says it again every minute"). It should say that the case is a
  prediction from these live conditions, with 0 lines on the record (NOTE 1).

## The measure, re-run

- **Measure 1**, the prototype's test on main's code (copy `onmain`): 2 failed, 13 passed, the two new cases.
- **Measure 2**, read-only. The five girsa panes %0-%4, each `zsh`, read with in_prompt's own reader on
  `capture-pane -p -e`: all five "?".
- **Measure 3**, the prototype (copy `proto`, ea646be with both files): 15 passed. Each mutation alone:
  - `|| at_shell` out: RED, "its pane at its shell";
  - the once mark out: RED, both cases;
  - `find` out: RED, "outside its pane".
- **The suite** on the prototype: 241 passed (the brief's Python).

No design question went to mishmeret-architect.

## MEDIUM 1 - the pane the session runs in is already found by its process (DON'T REINVENT THE WHEEL)

The prototype's sign that a role runs elsewhere is its tagged pane missing, or that pane at its shell. A helper
that answers the question exactly already exists:
- `pane_of ROLE` (agents-lib.sh:57) gives the pane whose shell is the parent of the role's live claude process,
  through `term_pane_of_pid` (term.sh:104, tmux and WezTerm).
- The night run uses it for this same case. agents-morning.sh:327 finds the pane that way. At :399-401, when there
  is none, it notifies once ("its tmux pane was not found - not finished", mark `.nopane`) and goes on.

I ran its commands on the live record, read-only:
- mishmeret-verifier: pid 67105, parent 67012, pane %5;
- mishmeret-operator: pid 56554, parent 56483, pane %6;
- mishmeret-builder: pid 23015, parent 77151, no pane.

The tag and screen test misses two cases that `pane_of` covers:
- **Not covered in the plan: a tagged pane running something else (an editor).** `pane_of` gives no pane, so the
  role is "elsewhere" and that line is said once, not "its prompt is not empty" every minute.
- **Not named in the plan: a tagged pane holding another Claude Code at an empty prompt** (for example, a session
  started by hand in a girsa pane now at `zsh`, while its role runs in a terminal of its own). On main, and with
  the prototype, the finish is typed into that session, and it lands and exits. The watch never asks where the
  role's session runs. In the test's "idle its limit" case, the live row has no pid at all, and the finish is
  still typed into the tagged pane %2 (`sent == ["-t %2 /done-and-out Enter"]`).

Take `pane_of`, and keep the tag rule: type only into a pane that both runs the role's live session and is tagged
for it. Anything else is "elsewhere". `pane_for_role ... find` and the `at_shell` test are then not needed in this
branch. The cost is the same `claude agents --json` call per pass, plus a `ps` and a `list-panes`. One limit: a
claude started under a wrapper that does not exec (its parent not the pane's shell) would read as elsewhere. Both
of agents.sh's own starts go through `env`, which execs claude, and both live roles above match.

## NOTE 1 - the case is a prediction

The case section should say that no role has been due its finish on the record (0 lines in both logs), and that the
case is expected from the conditions above. The reviewer's "go" stands. This is about wording only.

## NOTE 2 - D1 and the night run

The night run tells the reviewer once, by a notification, when a role's pane is not found (agents-morning.sh:400).
D1 says the watch's line goes to next.log alone. With the page's "Idle · finishes at" still shown for such a role
(the plan's own "not covered"), nothing the reviewer reads says that the role will not be finished. Either take the
night run's way, or write in D1 why the two differ.

# The build's check, at `builder-live-elsewhere` be87822 (plan revised at c137f40)

mishmeret-verifier, 2026-12-01 21:57. The build's check, once, at its final commit.

**Verdict: VERIFIED, LANDED-READY.** One LOW and one NIT, for the builder to take or leave. A code round on LOW 1
comes back here once.

- **The review's findings**, all taken. MEDIUM 1: `pane_of` plus the tag rule, as proposed (agents.sh:240-256). NOTE
  1: the case is now a prediction, with 0 lines on the record. NOTE 2: said and notified once.
- **The suite**, on a `git archive` copy of be87822, with the brief's Python: 243 passed.
- **The builder's four mutations**, each alone, in the watch test (`-k test_the_watch_starts_an_on_call_role`, 17
  cases), all RED:
  - the tag rule out: "in another role's pane";
  - `pane_for_role` for `pane_of`: all four new cases;
  - the alert out: all four;
  - the once mark out: all four.
- **Two of mine.** The old `finish-typed` "-" guard taken out: RED, "its session lost at its finish". The new branch
  still reaches it, because that case's stub keeps the pid on its later reads. The new `elsewhere-said` "-" guard
  taken out: GREEN (LOW 1).
- **The case, run on the live record.** The build's own `pane_of` and `term_tag_of` were loaded from the copy and run
  read-only, giving the finish branch's decision for each role:
  - Mishmeret: verifier %5 and operator %6, each its own pane. The builder (pid 23015): no pane, so elsewhere,
    which is the case.
  - The first project (session `girsa`): all five roles in their tagged panes (%0-%4), with no false "elsewhere".
  - So 7 live sessions started by agents.sh are each found by their process.

## LOW 1 - a session that cannot be read is told to the reviewer as running elsewhere (THE MUTATION THAT DID NOT FAIL)

The new branch's `[ "$sid" != "-" ]` guard can be taken out and the test stays green: no case reaches the branch with
a session that cannot be read. That reach is real.

due() reads `claude agents` once, and the branch reads it again through `pane_of`'s `role_info`. When the role's row
is gone at that second read (its session just ended, or the call failed: `role_info` reads either as "absent - -"),
`pane_of` gives no pane. The branch then says, and notifies, "runs outside the pane agents.sh gave it ... finish it
where it runs".

Measured: in a copy whose "its session lost at its finish" stub answers `[]` after its first read, the role's pane %2
is tagged for it. The log is "ex-operator: the watch: due its finish (idle 10 min), but it runs outside the pane
agents.sh gave it - nothing typed; finish it where it runs", nothing typed. Main's code typed the finish into %2 there.

Typing nothing is the safer outcome. The line and the notification give the wrong reason, the kind of mistake this
piece removes. Suggested: with no session read (`role_info`'s pid "-"), say "its session could not be read - nothing
done" to next.log, with no alert and no mark, and test it with that stub. The "-" guard on the mark is then no longer
needed.

## NIT 1 - the plan's count

notes/PLAN-LIVE-ELSEWHERE.md's measure 3 says "Five mutations, each alone, each RED" and lists four.

# The round on LOW 1 and NIT 1, at `builder-live-elsewhere` 7470a25 (code a4a28cb)

mishmeret-verifier, 2026-12-01 22:07. The one round back.

**Verdict: VERIFIED, LANDED-READY.** No findings.

- **LOW 1, taken.** The finish branch reads the session once (`read -r _ sid pid < <(role_info ...)`), then
  `term_pane_of_pid` on that pid. Found in no tagged pane with no session read, it says "its session could not be
  read - nothing done", with no alert and no mark. The mark's "-" guard is gone, since no "-" reaches the mark. The
  builder's one change from the suggestion is sound: "could not be read" applies only after no tagged pane is found,
  so a role in its own pane with a pid but no session id still goes on to the finish-typed path and its "-" rule.
- **NIT 1, taken**: measure 3 says four.
- **The suite**, on a `git archive` copy of 7470a25: 244 passed.
- **The mutations**, each alone, in the watch test (18 cases), all RED:
  - the could-not-be-read line out: "its session gone at its finish", the alert sent;
  - the tag rule out: "in another role's pane";
  - `pane_for_role` for the pid's pane: all five;
  - the alert out: the four elsewhere cases;
  - the once mark out: the four;
  - the old finish-typed "-" guard out: "its session lost at its finish".
- **The case, on the live record**: the round's own lines, run read-only on both projects.
  - mishmeret-builder is elsewhere. The verifier (%5), the operator (%6) and the first project's five (%0-%4) each
    go on to the finish in their own pane.
  - mishmeret-architect, not running, reads "could not be read" (due() lists no finish for it).
