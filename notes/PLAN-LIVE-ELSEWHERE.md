# The watch makes no pane for a role live outside its pane, and says so once

The reviewer, 2026-12-01 (the log's M32): "go", after the lane-range piece landed. This is the state's next piece. It
was found when the watch was installed; girsa-verifier's #3801 calls it harmless but its own piece.

## The case

When `board.py due` says a role is due its FINISH, the role is running: due() lists a finish only for a role
`claude agents` lists idle. The watch (agents.sh :236-262 at main e96085d) then calls `pane_for_role`, which finds the
pane agents.sh tagged for the role, or MAKES one: a split of the roles' session, or a new session. Either way the
watch then reads the prompt in that pane. Two cases go wrong:
- NO PANE TAGGED FOR IT. The role runs in a terminal of its own, as every mishmeret-builder session has (on call, idle
  7200). The watch splits a new pane, finds a shell there, says "its prompt is not empty - nothing typed", and says
  it again every minute until the role's turn or finish.
- ITS PANE BACK AT ITS SHELL, the session running elsewhere. No pane is made, but the same wrong line repeats each
  minute.
The line also gives the wrong reason: the prompt is not "not empty", it is a shell.

THE MEASURE, on a prototype (the change below, in the worktree):
1. The test's two new cases on main's code: both RED. "Outside its pane": `split-window -v -t %5` made %9, and the
   finish was typed into it. "Its pane at its shell": the finish was typed into %2. Under the test's stub every
   pane shows an empty Claude Code prompt.
2. WHAT A REAL SHELL PANE SHOWS: the five panes of the first project's tmux session, each back at its shell after its
   role's session exited, read with in_prompt's own reader (read-only). All five read "?": no `❯` with a no-break
   space on screen. Claude Code clears its screen on exit and leaves "Resume this session with: ...". So on main's
   code a real shell pane gets no typing, only the pane made and the wrong line each minute.
   A placeholder session in a private tmux server did not get that far: it stopped at Claude Code's trust question
   for the scratch folder, and answering it would change the user's ~/.claude.json.
3. The prototype: both cases GREEN over two passes - no `split-window` or `new-session`, nothing typed, one line.
   Three mutations, each alone, each RED:
   - `|| at_shell` taken out: "its pane at its shell" (the finish typed into %2);
   - the once-a-session mark taken out: both cases (two lines);
   - `find` taken out: "outside its pane" (a pane made).
   The suite: 241 passed (the brief's Python).

## Files

- `mishmeret/agents.sh`:
  - `pane_for_role ROLE find` finds the tagged pane and makes none (returns 1).
  - In the watch, before the pane is made: a role due its finish whose tagged pane is missing or at its shell is
    left alone. One line, "due its finish (WHY), but it runs outside the pane agents.sh gave it - nothing typed;
    finish it where it runs", is said once a session: the mark `<state_dir>/ROLE.elsewhere-said` holds its session
    id. As with `finish-typed`, "-" (no session read) is never the same session.
- `tests/test_sessions.py`: the watch test's cases "outside its pane" and "its pane at its shell", each over two
  passes. The tmux stub records `split-window` and `new-session`.
- notes/LOG.md, notes/STATE-mishmeret-builder.md.

## The choices

- D1. SAID ONCE, IN next.log ALONE. No notification and no Board row: the role is running where the reviewer
  started it, and its own window is where it would be finished. tell()'s Board row takes board.py's NOT_STARTED
  reasons, which are for a role not started; none fits.
- D2. A START IS UNCHANGED. due() never lists a start for a running role, and start_role already refuses a role whose
  last session is live elsewhere.

Not covered:
- `bash agents.sh ROLE` (and the page's Start) for a role running elsewhere still makes a pane, then echoes "still
  running elsewhere" into it.
- The page's "Idle · finishes at" (finishes_at) is still shown for such a role, though the watch will not finish it.
- A tagged pane running something other than a shell or Claude Code (an editor) is read as before: "its prompt is
  not empty" each minute.

What it costs: one `role_info` call (`claude agents --json`) for such a role each pass, in the watch alone.
