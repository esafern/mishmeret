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

NOT MEASURED: a start by launchd's own job; a logout or a restart; Linux; Windows; WezTerm showing the views.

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
7. `--resume`: as today's, in the background, for a session that is not running.

## What it does not do

- No project is moved, Mishmeret's own neither (the reviewer).
- `claude stop`, `claude rm` and `claude attach` typed by a role on another's session are not refused by the guard, as
  tmux's kill is. Asked of the reviewer before any project turns the key on; its own piece (rule 45's replay).
- A MISHMERET_<FIELD> override held by the daemon reaches every background session: "" cannot blank it (3.4). Said in
  REFERENCE.
- A fenced Claude Code role is not started, in a pane or here, till the fence's second half.

## Files

mishmeret/background.py, mishmeret/config.py, mishmeret/term.sh, mishmeret/agents.sh, mishmeret/agents-lib.sh,
mishmeret/agents-morning.sh, mishmeret/finish_hook.py, mishmeret/board_hook.py, tests/test_background.py,
tests/test_config.py, tests/test_term.py, notes/background/mutations.json,
.claude/skills/mutation-drill/manifest.json, docs/REFERENCE.md, README.md, notes/LOG.md,
notes/STATE-mishmeret-builder.md
