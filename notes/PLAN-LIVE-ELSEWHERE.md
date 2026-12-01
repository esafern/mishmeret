# The watch types a finish only into the pane its role's session runs in

The reviewer, 2026-12-01 (the log's M32): "go", after the lane-range piece landed. This is the state's next piece. It
was found when the watch was installed; girsa-verifier's #3801 calls it harmless but its own piece.

## The case

When `board.py due` says a role is due its FINISH, the role is running: due() lists a finish only for a role
`claude agents` lists idle. The watch (agents.sh :236-262 at main e96085d) never asks where that session runs. It
calls `pane_for_role`, which finds the pane agents.sh tagged for the role or MAKES one (a split of the roles'
session, or a new session). Then it reads the prompt there and types the project's finish-and-exit command into an
empty one. So:
- NO PANE TAGGED FOR IT (the role runs in a terminal of its own, as every mishmeret-builder session has; on call,
  idle 7200): a pane is split. A shell reads as no prompt ("?"), so "its prompt is not empty - nothing typed" is said
  every minute, and the reason is wrong.
- ITS PANE BACK AT ITS SHELL, the session running elsewhere: the same line every minute, with no pane made.
- ITS PANE HOLDING ANOTHER CLAUDE CODE at an empty prompt (mishmeret-verifier's case b): the finish is typed into that
  other session.
- A PANE TAGGED FOR ANOTHER ROLE running the role's session: the tagged pane is read instead.

THIS IS A PREDICTION from live conditions; none of these has happened yet (mishmeret-verifier's NOTE 1). Both watch
logs hold 0 lines of a due finish: ~/work/mishmeret/.night/next.log has 55 lines since 11-30 23:52, and the first
project's has none of the watch's. But the conditions are live:
- `claude agents` lists this session (69619e2c) with Board start rows of limit 7200;
- its claude (pid 23015) has a parent that is no pane of the `mishmeret` session, and no pane is tagged
  mishmeret-builder.
So the first time this role sits 2 hours idle while the watch runs, the first case happens.

THE NIGHT RUN ALREADY HAS THIS RULE (agents-morning.sh:327, :399-401). It finds a role's pane by its process,
`pane_of` (agents-lib.sh:57; term.sh's `term_pane_of_pid`, tmux and WezTerm): the pane whose shell is the parent of
the role's live claude. With no pane it notifies once, "its tmux pane was not found - not finished" (the `.nopane`
mark). On the live record, read by mishmeret-verifier: verifier %5, operator %6, builder none.

THE MEASURE, on a prototype (the change below, in the worktree):
1. Main's code on the test's two first cases: both RED under the stub, where every pane shows an empty Claude Code
   prompt. "Outside its pane": `split-window -v -t %5` made %9, and the finish was typed there. "Its pane at its
   shell": the finish was typed into %2.
2. WHAT A REAL SHELL PANE SHOWS: the five panes of the first project's tmux session, each back at its shell after its
   role's session exited, read with in_prompt's own reader (read-only). All five read "?": no `❯` with a no-break
   space on screen. Claude Code clears its screen on exit and leaves "Resume this session with: ...". So on main's
   code a real shell pane gets no typing, only the pane made and the wrong line each minute.
   A placeholder session in a private tmux server did not get that far: it stopped at Claude Code's trust question
   for the scratch folder, and answering it would change the user's ~/.claude.json.
3. The prototype: all four cases GREEN over two passes - no `split-window` or `new-session`, nothing typed, one line,
   one notification. The cases where the role runs in its own pane ("idle its limit" and the rest) still get their
   finish, found by `pane_of`. Four mutations, each alone, each RED (mishmeret-verifier's NIT 1 on be87822: this said
   five):
   - the tag rule out: "in another role's pane" (typed into %1);
   - `pane_for_role` in place of `pane_of`: all four;
   - the notification out: all four;
   - the once-a-session mark out: all four.
   (The first prototype's three mutations were also red; that code is gone.)
   The suite: 243 passed (the brief's Python).

## The review (mishmeret-verifier, notes/reviews/live-elsewhere-2026-12-01.md: READY ONCE REVISED) and the answers

- MEDIUM 1, don't reinvent the wheel: the first prototype read the tagged pane and its screen, which misses an editor
  there and another session there. TAKEN AS PROPOSED: `pane_of`, with the tag rule kept, so a finish goes to a pane
  that both runs the live session and is tagged for the role; anything else is elsewhere. `pane_for_role find` and
  `at_shell` are gone from this branch. The test's live rows now carry a pid (the test's own process), and the tmux
  stub answers `#{pane_pid}` with that process's parent for the pane it runs in.
  ITS LIMIT: a claude under a wrapper that does not exec reads as elsewhere. Both of agents.sh's starts go through
  `env`, which execs.
- NOTE 1: the case now says it is a prediction from live conditions, with 0 lines on the record. TAKEN.
- NOTE 2: it is notified once a session, as the night run does for the same case (alert, the night run's notify).
  TAKEN.

THE BUILD'S CHECK (be87822: VERIFIED, LANDED-READY, its review's second part, main 6c89211). On the live record, the
branch's decision per role: Mishmeret's verifier %5 and operator %6 each in its own pane, the builder elsewhere; the
first project's five roles each in its tagged pane %0-%4; no false "elsewhere".
- LOW 1, a mutation that did not fail (the new mark's "-" guard out): no case reached "elsewhere" with no session
  read, and that path is real. due() reads `claude agents`, then pane_of's role_info reads it again. A session gone in
  between (ended, or the call failed: "absent - -") had no pane and was said AND notified "runs outside the pane".
  TAKEN: the finish branch reads the session once (role_info, then term_pane_of_pid on its pid: pane_of's rule on
  that one read). Found in no pane with no session read, it says "its session could not be read - nothing done", with
  no notification and no mark; the mark's "-" guard is gone. A role in its own pane whose session id is not read
  still gets its finish, as "its session lost at its finish" has it. The test's case "its session gone at its
  finish": the claude stub answers `[]` after due()'s read. RED with the line taken out (the mark written and the
  alert sent). The suite 244.
- NIT 1: the count. TAKEN.

## Files

- `mishmeret/agents.sh`, in the watch: a role due its finish is finished only in `pane_of`'s pane, and only if that
  pane is tagged for it. Otherwise no pane is made and nothing is typed. Once a session it says "due its finish (WHY),
  but it runs outside the pane agents.sh gave it - nothing typed; finish it where it runs" and sends a notification.
  The mark `<state_dir>/ROLE.elsewhere-said` holds the session id. Found in no pane with no session read, it says
  "its session could not be read - nothing done", with no notification and no mark (LOW 1). A start is unchanged:
  `pane_for_role`.
- `tests/test_sessions.py`, the watch test:
  - four cases, each over two passes: "outside its pane", "its pane at its shell", "another session in its pane", "in
    another role's pane";
  - its live rows carry a pid;
  - the tmux stub answers `#{pane_pid}` and records `split-window` and `new-session`; the osascript stub records each
    notification.
- notes/LOG.md, notes/STATE-mishmeret-builder.md.

## The choices

- D1. SAID AND NOTIFIED ONCE, as the night run's `.nopane`. No Board row: tell()'s row takes board.py's NOT_STARTED
  reasons, which are for a role not started, and none fits.
- D2. A START IS UNCHANGED. due() never lists a start for a running role, and start_role already refuses a role whose
  last session is live elsewhere.

Not covered:
- `bash agents.sh ROLE` (and the page's Start) for a role running elsewhere still makes a pane, then echoes "still
  running elsewhere" into it.
- The page's "Idle · finishes at" (finishes_at) is still shown for such a role. The notification is what says it
  will not be finished.

What it costs: one more `claude agents --json` (role_info) and one `ps` for each role due its finish, each pass, in
the watch alone.
