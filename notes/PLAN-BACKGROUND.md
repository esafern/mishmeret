# Roles in Claude Code's background sessions, with no terminal needed (Board #6)

The reviewer, Board #6, 2026-12-24: "implement the feature now, do not move mish itself to work w/o tmux. give me a
report on the board about this. answer all the qs asked in my prev answer". The report and the answers: Q&A #10.
It takes the place of PLAN-NO-TMUX.md on the branch `builder-no-tmux` (2aa21b8..62d8d6d, reviewed READY ONCE REVISED;
the architect's notes/design/no-tmux-2026-12-02.md), whose measures stand but for what is named here.

## The case

A terminal is what the session scripts need, not what the roles need: they talk by the Board. What it costs:
- under WezTerm the watch can start no role: no script opens a window (term.sh, term_new);
- a role outside its pane is told of and never finished (agents.sh, "runs outside the pane agents.sh gave it");
- one hung `tmux send-keys` stopped every start and ring of the watch for 16 h 26 min (#251);
- a tmux server that ends takes every role with it (2026-10-11 17:51, the reason for `--resume`).

## What changed since the old plan

A SCRIPT TYPES INTO A RUNNING BACKGROUND SESSION, AND NEED NOT STOP IT. `claude attach ID` on a pseudo-terminal of the
script's own (Python's `pty`, the standard library) shows the prompt and takes the line. So the old plan's stop and
resume, its mark that kept that stop off the record (G3), and most of what could make a copy (G6) are gone.

Gone from the code since: the keep-alive (G7), and `--all` in the session readers (G2; role_sessions.running, one reader).

## Measured, 2026-12-24, Claude Code 2.1.358, macOS, a placeholder role on Haiku

1. TYPED: a line typed into an idle running session, Enter half a second later, the attach ended by TERM: a
   UserPromptSubmit, the same session, no SessionEnd. 2.5 s. Two sessions at once, both sent. A slash command runs.
2. THE PROMPT READ: after the last "❯" and no-break space stand the words left there, and a return at once when there
   are none: the rule in_prompt has for a pane. Words typed and left were read by a later attach. About 1 s.
3. THE AGENT FILE'S initialPrompt is sent by a start with no prompt.
4. THE ARCHITECT'S 2.3 (a): a detached process from the Stop hook outlived its session's `claude stop` and started the
   next, listed gone after 0.1 s. (b): at SessionEnd the transcript held the closing sentence.
5. A BACKGROUND TASK (20 s) OUTLIVED ITS SESSION'S STOP and wrote its file. While it ran the session read `busy`.
6. TWO VIEWS: a viewer at 90 columns stayed attached while a script's visit at 200 came and went; its screen was drawn
   again at the script's width meanwhile. So a visit is made when something is due, never each second.
7. AN ATTACH ENDS when its session is stopped.
8. AN ATTACH ENDED WITHOUT READING WHAT IT STILL WRITES never ends: my first two probes hung there. The visit drains it,
   TERM then KILL, each with a limit.

9. A RESUME of a session that was in the background, given any options, makes a copy; given none it wakes with its own,
   under the same id. One that ran in a pane, given its options, keeps its id.
10. THE BUILD'S TRIAL, two placeholder roles, the hooks of this branch: a start by name; `bash agents.sh` on a private
   tmux server, both views drawn; a closing sentence, its session stopped and a fresh one started, its view going on to
   it; the window's server killed, both roles still running. By `agents.sh --watch` under `env -i` with the plist's PATH
   and no TERM: a start on a message, its ring, and a finish idle past the limit, `said: exit`, nothing started.

NOT MEASURED: a start by launchd's own job (tried in the next round, below); a logout or a restart; Linux; Windows;
WezTerm showing the views.

## The design

A PLACE. The scripts hand a pane's id from step to step. A background role's is `bg.<role>`, and term.sh's functions, the
one home of each step's forms, have a third form for it. So the flows (--next, --watch, a start by name, the night run)
do not branch, as the architect's 1.2 asks; `terminal` keeps its two values (1.1).

1. CONFIG: an OPTIONAL `"background": true`. Absent, nothing changes. With it every role with a pane that is run by
   Claude Code runs in the background; a pi role keeps its pane. `--shell` gives MM_BACKGROUND, their names.
2. `mishmeret/background.py`: `screen ROLE` and `type ROLE TEXT` (the visit), `start ROLE ...`, `stop ROLE`,
   `view ROLE`. The session is the running one of the role's name whose kind is `background`, by role_sessions.
3. term.sh for `bg.<role>`: its tag is the role; its command is a shell's name when nothing of that name runs, as a pane
   back at its shell; a capture is the visit's screen; typing is the visit. `/exit` is `claude stop`, since Claude
   Code's own does not end a background session, and `/clear` is nothing: the next start is a fresh session.
4. A START (start_role): never while a session of the name runs or the list is unread (pi's condition 18, for both). The
   environment: `env -u` of term.sh's TERM_DROP and the terminals' pane variables, and the same names as "" in the
   settings' `env`, with MISHMERET_WOKEN and MISHMERET_DOOR as given. Not CLAUDE_CODE_AGENT there: Claude Code sets it.
5. THE FINISH: finish_hook finds the place by the session's own `kind` (3.3), not by the key or a pane variable: a
   background session's TMUX_PANE may be its daemon's starter's. A second session (`<role>-2`) is closed by hand, as now.
   --next then acts as in a pane: the pause, one close by its token, words standing in the prompt stand it down. For a
   background place the prompt is read once, at the end (measure 6), and the session to stop must be the one that said
   the sentence. board_hook takes the close file away at a prompt of that session.
6. THE WINDOW: `bash agents.sh` makes the panes it makes today, in tmux or WezTerm. A background role's pane runs
   `background.py view ROLE`, which attaches to the role's session, waits when there is none, and attaches again to the
   next. Closing the window stops no role. `--restart` stops the background roles too, as it ends every pane's.
7. `--resume`: as today's, in the background, for a session that is not running; one that was in the background before is
   given no options (measure 9). A copy that Claude Code makes all the same is stopped, and said.
8. A BUG FOUND ON THE WAY, on main, fixed here: `--restart` read the running sessions before its kill, so each role that
   had been running was taken as "still running elsewhere" and not started (a probe on a stub). The list is read again
   after the kill, ten seconds at most.

## The plan's review, folded in (mishmeret-verifier's #2347: READY ONCE REVISED)

- MEDIUM 1: what a start says goes to the caller's output and next.log (said_at), never into a session. A role's place is
  `bg.<role>` for pane_for_role and place_of; its view's pane is known only to the window's own loops, which type the
  view's line there and nothing else. term_pane_of_pid is not asked for a background session.
- MEDIUM 2: board_hook goes by the session id in the file, no list read; --next stops only a session that role_state calls
  idle, its prompt read before and its close file after; the night run the same, with no close file.
- MEDIUM 3: the night run and the morning ask said_ready for a background role; a capture serves in_prompt alone.
- MEDIUM 4: --restart stops the background roles outside `term_has`, each waited for. MEDIUM 5: measure 10; launchd's
  own job is still to do before any project turns the key on.
- LOW 1: tcflush before each attach. LOW 2: ten seconds.
- NOTES 1 to 3: in REFERENCE's costs and its not-measured list; NOTE 1 is in the question to the reviewer too. NOTE 4: a row
  with no pid is not absent, so nothing starts beside it; the next pass looks again. NOTE 5: the skill is in the Files.

## The build's check (mishmeret-verifier's #2362: READY TO LAND at 98bab482), and its next round

Six LOWs, none blocking while no project has the key; each is due before the first turns it on:
1. the watch rings a role in the pass that started it, for the same message (the start row is not written yet);
2. in_prompt reads a redraw's cursor moves as words: take every ESC[ sequence away, with 1 and not before it;
3. --restart says nothing of a role whose stop was not heeded;
4. words typed between the look and the ring are sent with it: the visit that types looks at the prompt itself;
5. the morning says "sent to" when nothing was typed;
6. three decisions no test sees: a window that still stands, a role on call left to its work, typing that failed.
NOTES: "never typed over" is the watch's and --next's, not the night run's; a resumed session keeps its first start's
MISHMERET_WOKEN; the status line is drawn with nobody attached, in a turn.

BUILT on `builder-background-2`, one round. 2 and 4 are one change: `background.py type` reads the prompt in the visit
that types, by a reader that leaves out a redraw's cursor moves, and exits 3 when words stand there; so a ring is one
attach, not two, and the night run and the morning no longer type over words either. The night run says it once and
leaves the role open, looks again each pass, and waits for a role that it could type to at last. 1: the watch's pass
keeps the names it started. 3: one line, by name. 6: a test for each.

LAUNCHD'S OWN JOB, TRIED 2026-12-24 with two placeholder roles on Haiku: `--install-watch`, its label a placeholder's
and its file in a scratch home. Four passes, a minute apart: a start for message 1; a ring for message 2 alone; a look
with nothing due; at one minute idle the finish typed, its sentence read, the session stopped. watch.err stayed empty.
Then `--remove-watch`, no job and no session left. launchd gave the job no TERM and no LANG.

## What it does not do

- No project is moved, Mishmeret's own neither (the reviewer).
- `claude stop`, `claude rm` and `claude attach` typed by a role on another's session are not refused by the guard, as
  tmux's kill is. Asked of the reviewer before any project turns the key on; its own piece (rule 45's replay).
- A MISHMERET_<FIELD> override held by the daemon reaches every background session: "" cannot blank it (3.4). Said in
  REFERENCE.
- A fenced Claude Code role is not started, in a pane or here, till the fence's second half.

## Files

mishmeret/background.py, mishmeret/config.py, mishmeret/term.sh, mishmeret/agents.sh, mishmeret/agents-lib.sh,
mishmeret/agents-morning.sh, mishmeret/finish_hook.py, mishmeret/board_hook.py, mishmeret/role_sessions.py,
mishmeret/skills/mishmeret-sessions/SKILL.md, tests/test_background.py, tests/test_config.py, tests/test_term.py,
tests/test_sessions.py, notes/background/mutations.json,
.claude/skills/mutation-drill/manifest.json, .claude/skills/mutation-drill/overrides.json,
docs/REFERENCE.md, README.md, notes/LOG.md,
notes/STATE-mishmeret-builder.md
