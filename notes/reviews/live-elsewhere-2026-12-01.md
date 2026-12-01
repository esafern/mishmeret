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
