# Plan: a role run by pi, first class - piece 1, a pi role on call

Written again (the first plan, 0d9c7fa, is in git) on mishmeret-verifier's review (notes/reviews/pi-first-class-2026-12-06.md,
a3e71ff: NOT READY, MEDIUM 1-7, LOW 1-3, NOTE 1-3, NIT 1-3) and mishmeret-architect's design
(notes/design/pi-first-class-2026-12-06.md, conditions 1-14; 15-19 its answer to this plan's Q1, item 7). The reviewer's answers: #17 C (each role spends its own
provider), #18 A (parity in two pieces: on call first, the reports and resume second; guard.sensitive_paths and
guard.scripts a plan of their own), #23 A (mishmeret-architect is the first role run by pi; each piece's check runs
its case on it under pi - a real start, the Board, the watch's start and finish, the night run). Measured on pi 1.8.0.

THE REVIEW OF THIS PLAN (mishmeret-verifier, 96218dc: READY ONCE REVISED, MEDIUM 1, LOW 1, NOTE 1-3), each taken:
MEDIUM 1 (the ring reads the corrected idle status) in item 7; LOW 1 (one request at a time, created exclusively) in
item 4; NOTE 1 (a reused pid ruled out by its start time) in item 3; NOTE 2 (MCP refused under pi) in item 6; NOTE 3
(a ring names its sender) in item 7. Each with its test (Files).

## The case

The reviewer's direction (README, "A role run by pi"; message #44), not a fault on the record: no role of this project
or the first project runs under pi today (`runner` absent from all 4 and all 6 roles). The case is run on
mishmeret-architect: on call (`roles[].on_call`), started by the watch for a question, finished by its idle limit, closed
by the night run. Switched to `runner: pi` today, it would:
- run no hook but the guard: no start or end row, no `editing`, no budget notice, no Stop - so no `--next` (pi_guard.ts
  bridges `tool_call` alone);
- never be seen running: the one reader (`role_sessions.running()`, landed 20c487c) reads `claude agents` alone, so
  the watch's `due()` would start it again each pass while new work stands, and never finish it; the page shows it gone;
- be typed into as Claude Code: `--next` and the night run type `/clear` and `/exit` (pi's own are `/new`, `/quit`), and
  the watch types its finish only into a prompt it reads by Claude Code's `❯` (`?` on pi's screen: never typed);
- never be read by the night run: `quiet_for`, `context_of`, `said_ready`, `synthetic-after` and the assistant grep read
  Claude Code's transcript; for a pi role each finds none (`quiet_for` 0: never idle; counted pending each pass);
- start without its brief unless the first message names it, on one of two start lines that have drifted apart
  (agents.sh's and setup_project.py's; condition 14);
- run pi's default model, not its agent file's `model: opus`.

THE PROVIDER (#17 C, condition 11): on this machine pi has one, Anthropic through OAuth (`~/.pi/agent/auth.json`: one
entry, `anthropic`, type `oauth`). `--model opus` resolves to `claude-opus-5-5`, its footer "(sub)" (measured below):
the architect under pi spends the same Claude plan, so the budget notice stays on for it.

## The measure (a prototype extension, pi 1.8.0 interactive in a private tmux server, the suite's fake provider)

- PRESENCE: written at `session_start` (pid = pi's own, `ps` comm `pi`; session id; session file), busy at
  `agent_start`, idle at `agent_settled` (`aborted` false, `ctx.isIdle()` true there). `turn_end` fired twice inside one
  run with a tool call (MEDIUM 1 confirmed). `agent_end`'s messages carry the last assistant text.
- THE REQUEST SEAM: a 500 ms timer started at `session_start`, holding that event's ctx, reads a request file.
  Words in the editor (typed, not sent) held a request for 3 ticks; once cleared it was taken at the next. A close
  requested during a 4 s tool call was seen `isIdle()` false for 6 ticks and done 0.5 s after `agent_settled`.
- A COMMAND: `pi.sendUserMessage("/finish-and-exit", {expandPromptTemplates: true})`, with `--prompt-template
  .claude/commands/finish-and-exit.md` on the line: the provider received the file's text as the user's message.
- `/new` sent the same way is NOT pi's `/new`: it reached the model as text. (An extension command calling
  `ctx.newSession()` did work: `session_shutdown` reason new, `session_start` reason new with a new id and file, the old
  timer cleared, the request taken once.) This piece needs neither: a clear is a close and a start (below).
- A CLOSE: `ctx.shutdown()` - `session_shutdown` reason quit, the presence file removed, pi exited rc 0, the pane at its
  shell.
- A STALE REQUEST (naming an older session's id) was dropped.
- `--append-system-prompt <text>` was in the system message before and after a new session (condition 14).
- `--model opus`: "(anthropic) claude-opus-5-5 • medium", "$0.000 (sub)". All 4 of this project's agent files say
  `model: opus`.
Not yet measured, measured at build: the hook payloads through the real hooks; the budget notice in a tool result;
pi's version read by the extension; the presence under `/tree` and a fork (piece 2's).

## The change

1. ONE START LINE (condition 14). `mishmeret/pi_start.py ROLE` prints the line; agents.sh's `pi_line` and
   setup_project.py's printed pi line both call it. The line: `pi --no-extensions --name R --role R -e <pin>/pi_guard.ts`,
   `--model` from the agent file's `model:` and `--thinking` from its `effort:`, `--append-system-prompt <agent file>`,
   `--prompt-template` for each `.claude/commands/*.md`, the skills as today, `--presence <state_dir>/pi-sessions` where
   the config has the sessions part, and the agent file's `initialPrompt` as the first message. `MISHMERET_WOKEN` goes
   on pi's line as on Claude Code's (LOW 2). setup_project.py writes an agent file for a pi role too. The agent file's
   body names the brief ("read <brief> in full first, and again after a compaction"); the role's agent file is its
   owner's to write (here mishmeret-operator's, `.claude/`): this piece ships the reading, not the line.
2. THE HOOKS (conditions 2, 3, 5, 7; MEDIUM 1, 4, 6; LOW 1-3). pi_guard.ts keeps the guard's call fixed, fail-closed, no
   option. The other hooks come from the project's `.claude/settings.json`, each command run as written there with
   `sh -c`, for these events only: PostToolUse after `tool_result` (tool names and paths through `events()`),
   UserPromptSubmit after `input`, SessionStart after `session_start` (`source`: pi's reason, `new` read as `clear`;
   the row also names `runner: "pi <version>"`, condition 12), SessionEnd at `session_shutdown` (its `reason`, and
   `last_assistant_message`), Stop after `agent_settled` with `aborted` false (`last_assistant_message` from
   `agent_end`). Each hook runs with `MISHMERET_ROLE`, `CLAUDE_CODE_AGENT`, `CLAUDE_PROJECT_DIR`, `MISHMERET_WOKEN` and
   pi's own environment (the pane's `TMUX_PANE`). A hook's `additionalContext` (the budget notice) is added to the tool
   result the model reads. board_hook.py's end reads `last_assistant_message` when given - `role_usage.closing` on it,
   its tail as the last words - and the transcript otherwise (MEDIUM 4: no false end row). The closing sentence is
   judged by `role_usage.closing` alone (condition 3); the extension judges nothing.
3. THE PRESENCE AND THE ONE READER (condition 1; MEDIUM 2). The extension writes `<presence>/<role>.json` (a temporary
   file, then renamed): pid, sessionId, session file, `status` busy|idle, `idleSince`, the last message's last line,
   `context` (`ctx.getContextUsage()`); it removes the file at `session_shutdown`. `role_sessions.running()` adds a row
   for each file whose pid is alive and is pi (`ps -o comm=`), started before the file was first written (`ps -o
   lstart=` against the presence's `started`, the review's NOTE 1: another project's pi on a reused pid); a dead pid
   or a reused one is absent:
   `{name, sessionId, pid, status, kind: "pi"}`. Its readers - `due()`, the page, role_info, role_sessions' resume
   check - read a pi role unchanged; keepalive_due.py's `kind != "interactive"` already leaves it out (pi warms its own
   cache, NOTE 1). `role_usage.last_work_end` and `turn_ended` read a pi session's presence when it has no Claude Code
   transcript (the watch's idle clock, role_state). A presence file that cannot be read raises Unreadable, as
   `claude agents` failing does: never "absent".
4. THE VERBS (condition 4; MEDIUM 2-3). agents-lib.sh gets two functions, each with a Claude Code form and a pi form:
   `type_to ROLE PANE TEXT` and `close_role ROLE PANE`. Claude Code's forms are today's (`in_prompt`, then
   `term_send`; `/clear`, gap, `/exit`). pi's form writes `<presence>/<role>.request` (its session id, a request id,
   `command TEXT` or `close`) and waits up to 10 s for `<role>.answer` with that id: `sent`, `words` (the editor holds
   text), `busy`, or no answer (`?`). The extension takes a request only when idle and the editor is empty, answers
   once, and never holds one: the scripts decide "when", as they do today, and a pass that finds `words` or `busy` says
   so and looks again. A close is `ctx.shutdown()`. ONE REQUEST AT A TIME (the review's LOW 1: the watch's ring and
   `--next`'s close may meet, and a second writer would replace the first, whose close is then lost): the request file
   is created exclusively (`set -C`, noclobber); a writer that finds one standing waits for its answer (10 s at most)
   and then says so and stops - never replaces it. The extension removes the request as it answers.
   - `--next`: `close_role`, then wait for the shell, then the one start (a clear is a close and a start; pi's `/new`
     cannot be reached from a script, measured). Its rules stay: only the role's own pane, a night run stands down, not
     twice in ten minutes.
   - the watch's finish: `type_to` with the config's finish-and-exit command, once a session, as today.
   - the night run: its six reads take the presence for a pi role (`quiet_for` from `idleSince`, `context_of` from
     `context`, `said_ready` by `role_usage.closing` of the last line, no `synthetic-after` - pi writes no such notice -
     and "only a /clear" read as no message yet); its typing goes through the two verbs; `READY_LINE`'s screen grep is
     not run for a pi role (the last line stands in for it).
5. `claude update` only when a role's runner is Claude Code (condition 12).
6. README's "A role run by pi": what a pi role has now and what it lacks (below), measured on pi 1.8.0 (NIT 3); that
   an MCP tool is refused under pi (pi_guard.ts's unknown-tool rule; the review's NOTE 2).

7. THE RING (Q1, put to mishmeret-architect; its answer, conditions 15-19, main 535016f). pi has no SendMessage,
   ListAgents, Monitor, Skill tool, AskUserQuestion or WebFetch (the architect's agent file lists all six), and cannot
   keep a background `board.py wait N`. A running role hears another only by SendMessage; the Board's `board.py send`
   is the kept copy, and wakes only a role that is not running (`_new_work`). So:
   - IDLE IS THE CORRECTED STATUS (the review's MEDIUM 1): Claude Code says busy while a role's own background task
     runs (a `board.py wait`) after its turn has ended; the page, keepalive_due.py and role_state correct that with
     `role_usage.turn_ended`, and the ring reads it the same way - else a Claude Code role keeping a wait is never rung
     for a pi role's message though its prompt is free. (due()'s finish keeps the raw status, as board.py:763-764
     chose.) Each ring is typed after `type_to`'s own check of the prompt or editor, so a role that is truly working is
     not rung.
   - THE RING NAMES ITS SENDER (the review's NOTE 3): a ring is a user's turn in a Claude Code pane, the channel the
     reviewer's word comes by (BRIEF-mishmeret-operator.md:37), so each begins "the watch (not the reviewer): ...".
   - the watch rings a running, idle role through `type_to`, once for each wake: a message whose sender or receiver
     runs pi, "message #N for you: board.py inbox --role R"; an answer to a Board item a pi role asked, "#N answered:
     board.py wait N" (condition 15). A message between two Claude Code roles keeps SendMessage and is not rung. A
     busy role, or `words` in its editor, is rung on a later pass; a Claude Code role outside tmux cannot be typed
     into, and its message waits for its next turn or start, as its finish does today.
   - the ring is a row on the Board's record (role, session, what it rang); `_new_work` serves the start and the ring,
     its mark the later of the session's start row and its last ring row - once per wake and per session, across the
     watch's restarts. (AS BUILT, on mishmeret-verifier's MEDIUM 1 on f9ce22e: a mark at the last ring row passed over
     every wake before it that was never rung; the mark is the start row alone, and the ring skips each wake a ring
     row of the session names.) A message rung and not marked done is not rung again, and still holds the role from its idle
     finish, as today (condition 16).
   - it walks every running role of the config, on call or not (condition 17).
   - before a role's runner becomes pi, no Claude Code session under its name runs: the one reader's rows show both
     runners, and agents.sh refuses a start that would make two (condition 18). Measured at build: Claude Code's
     answer to a SendMessage naming a role run by pi.
   - the senders' line, in each brief: "to a role not running, or run by pi: `board.py send`; to a running Claude Code
     role: SendMessage"; the architect's brief, under pi, answers by `board.py send`. Each brief is its role's; they
     land with this piece on the reviewer's word (`--because`), or by their owners.

## Not in this piece

- PIECE 2 (#18 A): the token report and the means from pi's session files (one function, tested on a real file with
  `/tree` and a compaction; NOTE 1-2, condition 10), config.py:246's `claude` requirement (condition 9), `--resume` by
  `--session` (condition 8's second half). Until then a pi role is absent from the token report and `--resume` starts
  it fresh.
- guard.sensitive_paths and guard.scripts: their own plan (#18 A; MEDIUM 7, condition 13).
- uv's environment: the uv plan's (MEDIUM 5c).
- `ctx.ui.setStatus`: cut (NIT 2).

## Files

- `mishmeret/pi_guard.ts` (hooks from settings.json, presence, requests); `mishmeret/pi_start.py` (new: the one start
  line); `mishmeret/agents.sh` (pi_line, `--next`, the watch's finish); `mishmeret/agents-lib.sh` (`type_to`,
  `close_role`); `mishmeret/agents-morning.sh` (the night run's reads and typing, `claude update`);
  `mishmeret/role_sessions.py` (pi rows); `mishmeret/role_usage.py` (`last_work_end`, `turn_ended`);
  `mishmeret/board_hook.py` (the end's sentence); `mishmeret/setup_project.py` (the line, a pi role's agent file);
  `mishmeret/board.py` (the ring row, `_new_work`'s mark, the rings due); the four briefs (the senders' line).
- `tests/test_pi_role.py` (pi itself, fake provider: each hook through a recording shim, the presence, each request
  and answer, the start line); `tests/test_sessions.py` (pi rows in due(), the page's Live, role_info, the resume
  check; a dead pid and a reused one absent; `--next`, the watch and the night run with a pi role behind stubs; the
  ring, condition 19: a message to an idle pi role rung once over two passes and after a restart of the watch, an
  answer to a pi role's item rung, a pi role's message to an idle Claude Code role rung through Claude Code's form, a
  message between two Claude Code roles not rung, a busy role rung only once idle; a Claude Code role busy only by its
  own background task, its turn ended, rung (MEDIUM 1); two writers of one request, the second waiting and never
  replacing the first (LOW 1); a live pid whose process started after the presence was written, absent (NOTE 1); a
  start refused while a Claude Code session under the role's name runs);
  `tests/test_board.py` (the end row from `last_assistant_message`); `tests/test_setup.py`.
- AS BUILT: the stub tests above are in `tests/test_pi_piece.py`, not test_sessions.py and test_board.py (one
  project, one stand-in pi process and one stand-in extension for all of them); the end row's test is there too.
  test_sessions.py keeps the start line and the condition-18 refusal; test_setup_project.py the printed line. Under
  pi itself (test_pi_role.py) the requests answered are stale and busy: pi's `-p` has no editor, so sent and words are
  the measure's (notes/pi-first-class/measured.md). `close_role` was built as agents-lib.sh's `pi_ask`, with
  agents.sh's `type_to` and the night run's `ask_in` and `close_in` on it. The morning's step 2 (`send_land`,
  `update_claude`) has no test, for either runner, as before this piece.
- THE CODE ROUND on mishmeret-verifier's check of f9ce22e (notes/reviews/pi-first-class-2026-12-06.md): MEDIUM 1, the
  ring's mark (item 7's AS BUILT); LOW 1, each answer in `<role>.answer.<id>`, its own writer's (an id that is no
  plain word is dropped unanswered); NIT 1, a pi role's readiness read from its presence at the night run's second
  ready check too, and the morning's "Type /clear and /exit" said only of Claude Code; NOTE 3, setup_project.py's
  pi line from pi_start.parts (the project's own skills and --presence), a relative state_dir taken from the tree
  given. NIT 1 has no test; NOTE 3's setup side is checked by its source text, its parts() by a test.
- THE CASE'S ROUND on mishmeret-verifier's live case (the log's V46): HIGH 1, the extension makes its presence folder
  (every test had made it first, so a project's first pi start wrote no presence); its test starts with the folder
  and its parent missing. LOW 1, `board.py send` tells a sender to use SendMessage as well only when neither end runs pi;
  the ring carries the rest. NOTE 1 (the agent file's front matter in pi's system prompt) left as built: pi reads the
  file whole, and stripping it needs a copy or the body on the start line.
- `README.md` ("A role run by pi").

## Tests and the case

Each rule's test shown red with the rule taken out (`notes/pi-first-class/mutations.json`). Then the case, by
mishmeret-verifier on mishmeret-architect switched to pi (`"runner": "pi"` in `.claude/mishmeret.json`, the operator's,
on the reviewer's word): a real start by the watch for a Board message; its start row; its idle limit and the watch's
finish; `--next` closing it; a night run closing it; the page's corner throughout.

## Costs

- A timer in every pi session, every 500 ms: one `stat` of the request file when none stands.
- A pi role's verb waits up to 10 s in the scripts.
- Two runners' forms in three scripts, and a test with a pi role for each.
- pi updates itself, unpinned (the design's item 13; the review's NIT 3): pi_guard.ts uses its extension API, and a
  breaking update shows at the next suite run (tests/test_pi_role.py runs pi), not at a role's start.
- A pi role lacks SendMessage and the other tools item 7 names; a message reaches it within the watch's pass (60 s),
  not at once. Its token report and `--resume` wait for piece 2.
- Untested: Linux, Windows, a pi role in WezTerm.
