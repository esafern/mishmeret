# pi as a first-class runner: the design reading (mishmeret-architect, 2026-12-06)

mishmeret-operator's message #45 (21:59:29), for the reviewer: what notes/PLAN-PI-FIRST-CLASS.md (main 0d9c7fa) gets
wrong or leaves open against the code as it is, and the questions the reviewer must answer, put on the Board. Read with
main a96ca5a and pi 1.8.0 as installed here (its own docs, in its install; pi not run for this answer). No review of
this plan was read; none exists yet.

## The case: true in the code, not on the record

Each gap the plan lists is in the code:
- pi_guard.ts bridges `tool_call` alone (pi_guard.ts:54-70).
- `claude agents --json` is liveness (agents-lib.sh:37). The prompt is read by Claude Code's `❯` and a no-break space
  (agents.sh:132-139). `--next` types `/clear` and `/exit` (agents.sh:198). `claude update` runs unconditionally
  (agents-morning.sh:446, 510).
- pi_line reads the agent file's `effort:` and `initialPrompt:`, not `model:` (agents.sh:50, 60).
- config.py:246 requires a `claude` transcripts folder; role_usage.py reads Claude Code's records alone.
- Its point 5 (uv's environment) is the uv plan's: notes/design/uv-support-2026-12-06.md.

No role runs pi today. `runner` is absent from all 6 roles of the first project's config and all 4 of Mishmeret's
(both configs read). pi's sessions folder on this machine holds 4 project folders, one the first project's main clone
(the 2026-11-22 session pi_guard.ts's header names). So the case is the reviewer's direction (README's "pi is being
promoted"; message #45), not a failure on the record. What it is for decides Q1 below.

## What exists (DON'T REINVENT THE WHEEL)

- pi's own `--prompt-template <path>` (pi's cli.md:208-209) loads a file or folder of templates as `/` commands.
  `.claude/commands/` is one flag on pi_line, as each `--skill` is (agents.sh:56-59). No `pi.registerCommand`.
  Mishmeret's two commands hold no `$1`, `$@` or `${...}` (grep), so pi's substitution leaves them whole.
- pi's own `--session <path|id>` (cli.md:92) for `--resume`; `--model provider/id` with fuzzy names (cli.md:67-68).
- pi's own prompt-cache warming (settings.md:24: `cacheWarming`, default `"idle"`, up to 30 minutes between runs). The
  keep-alive (keepalive_due.py) is not needed for a pi role, and stays Claude Code's.
- pi 1.8.0's extension API holds the state every script now reads off the screen: `ctx.isIdle()` (extensions.md:1255),
  `ctx.ui.getEditorText()` (:2976), `pi.sendUserMessage(text, {expandPromptTemplates: true})` (:1651, :315),
  `ctx.shutdown()`, deferred until idle (CHANGELOG, the entry that added it).
- `board.live_agents()` is already "the one reader for the Board's page and this command" (board.py:549-558).
- `events()` (pi_guard.ts:34-44) already maps pi's calls to Claude Code's tool names and absolute paths; board_hook.py
  matches Claude Code's names (`EDITS`, board_hook.py:23).
- guard-measure's extract.py already reads pi's session files (its header's cwd, its bash calls).

## What the plan gets wrong or leaves open

1. LIVENESS HAS FOUR READERS; THE PLAN CHANGES ONE. `claude agents` is read at agents-lib.sh:37 (role_info),
   board.py:555 (live_agents: the watch's `due()` and the page's `Live`, board_server.py:615), role_sessions.py:57 and
   keepalive_due.py:82. B.2's "agents.sh --watch ... immediately work for pi roles" is false: the watch acts on
   `board.py due` (agents.sh:220), which never lists a pi role, so a pi role is never due its finish and the page shows
   it not running.
2. PHASE B NEEDS PHASE C. The watch's finish reads idle time from Claude Code's transcript by session id
   (`role_usage.last_work_end`, board.py:763). role_state reads `turn_ended` the same way (agents-lib.sh:52), and so
   does the page. The plan orders B before C and says B works alone.
3. `turn_end` AND `agent_end` ARE NOT IDLE. pi's docs (extensions.md:336): "`agent_end` is therefore not a final-idle
   signal; use `agent_settled` for that". `turn_end` fires between the tool turns of one run. The plan marks the
   presence file idle on either, and runs finish_hook.py on `agent_end`. A watch pass in that gap reads a working role
   as idle, and a finish can be acted on while a retry or a queued message is still to come.
4. A SCRIPT CANNOT TYPE INTO A pi ROLE, AND THE PLAN FIXES ONE OF THREE PLACES. `--next` is changed (B.3). Two more
   type into the pane:
   - The watch types the finish-and-exit command only into an empty prompt read off the screen (agents.sh:256). For pi,
     `in_prompt` gives "?", read as not empty, so the watch never finishes a pi role.
   - The night run types `/clear` and `/exit` (agents-morning.sh:342, 381, 409) and reads the sentence from Claude
     Code's transcript (agents-morning.sh:282). pi has neither command: its own are `/new` and `/quit` (slash-commands.md).
   A.4's "call `ctx.shutdown()` when finish_hook.py triggers" cannot see what finish_hook.py did (it prints nothing,
   finish_hook.py:31-42). So the extension would judge the sentence itself, a second copy of `role_usage.closing`
   ("the rule's one home", role_usage.py:100-106). It would also exit a pi session where Claude Code's stays open (no
   pane, no role with a pane).
5. THE HOOKS' ENVIRONMENT. finish_hook.py takes its role from `MISHMERET_ROLE` or `CLAUDE_CODE_AGENT`
   (config.session_role, finish_hook.py:33). pi_guard.ts sets them only in bash's environment (pi_guard.ts:50-51), not
   for a hook it spawns (:27-28). `MISHMERET_WOKEN` is put on Claude Code's start line (agents.sh:119), not on pi's.
   board_hook.py reads it at SessionStart (:61). A.3's `source: "pi"` writes a value the field does not mean (why the
   session began: startup, clear, resume). pi's `session_start` carries its own `reason` (extensions.md:393).
6. THE GUARD MUST NOT DEPEND ON settings.json OR AN OPTION. Phase A's bridge reads `.claude/settings.json`'s hooks and
   takes `failClosed` and `hooks` as overrides. Today the guard's call is fixed, and fails closed with the hook
   missing (pi_guard.ts:23, 29-31). Reading the other hooks from settings.json is right: without it, pi_guard.ts holds
   a second list of the project's hooks. The guard is the exception.
7. A SECOND CONFIG READER, IN TYPESCRIPT. A.1 reads `python` and `state_dir` raw from `MISHMERET_CONFIG`,
   `.mishmeret/config.json` or `.claude/mishmeret.json`. config.py is the config's one reader (README, "The config").
   A raw read misses `~` and a relative path (config.expand, config.py:375-378) and the `MISHMERET_<FIELD>` overrides.
   Its first candidate is never set where it matters: pi's line runs under CLEAN, which unsets `MISHMERET_CONFIG`
   (agents.sh:49, 92).
8. THE BUDGET NOTICE IS CLAUDE'S PLAN. `board.budget_notice` reads Claude Code's plan windows (board.py:954-955,
   `usage()`). It is right for a pi role only if that role spends the same plan (Q1).
9. THE MODEL HAS A HOME ALREADY. Every agent file of the two projects names `model: opus` (11 of 11, grep), and pi's
   effort is read from the same file (agents.sh:50). D.1's config fields `provider` and `model` would be a second home.
10. role_usage HAS NO COMMON RECORD SHAPE. `_parse` (role_usage.py:261) feeds the token report alone. last_call,
    synthetic_after, said_closing, last_words, turn_ended, last_work_end, request_means and session_facts each read
    Claude Code's records directly (tail_records, :39-52): eight readers. C.2's "a pi parser alongside `_parse()` ...
    then work transparently" is false. pi's file is a tree (`parentId`; session-format.md, "Tree Structure"), so its
    tail is not the session's current branch after `/tree` or a fork. And it has no record of a turn's end.
11. guard.sensitive_paths AND guard.scripts (D.2) ARE NOT PARITY. They are a guard change, with the first project's
    operator as their case (its spaceship plan). They change both runners: `read` passes pi's guard by name
    (pi_guard.ts:24, 56), and Read is in the guard's PASSES. Read from a command's words, they stop the ordinary forms
    alone (README, "Limits"): a role's own script that reads the file passes. Their measure is guard-measure's (each
    rule red with it out, rule 45 on every command run), on the first project's record (Q2).
12. THE BRIEF HAS NO ROUTE INTO A pi SESSION BUT ONE FIRST MESSAGE. (Added 2026-12-06, from a case the reviewer
    relayed: another project's guard-only pi builder started with a typed "go hold is lifted" and never read its
    brief.) Not in the plan, and not in this answer as first written.
    - A role's brief is named only in its agent file's `initialPrompt:` (and its description); Mishmeret's own agent
      files have no body after the frontmatter.
    - agents.sh's pi_line appends the agent file and sends `initialPrompt` as the first message (agents.sh:51, 60-61).
    - setup_project.py's printed pi line does neither (setup_project.py:226): `pi --no-extensions --name R --role R
      -e <pin>/pi_guard.ts [--skill ...]`. So there are two pi start lines for one job, and they have drifted.
    - setup_project.py writes no agent file for a pi role (README, "The guard alone"). That project's agent file was
      written when the role ran under Claude Code, names no brief, and is not on pi's line. Neither tree has an
      AGENTS.md or CLAUDE.md.
    - So a pi session started any other way gets nothing that names its brief. That covers a by-hand start, another
      first message, and pi's `/new`.
    - A committed CLAUDE.md or AGENTS.md cannot route it. A tracked file is the same in every worktree of the
      repository, the operator's and the builder's, so it would route by folder in prose. Claude Code roles start in
      the main clone (agents.sh), so the folder does not name the role. The role is named on both start lines
      (`--role`, `--agent`): route by that.
13. pi UPDATES ITSELF, UNPINNED. README measured pi 1.6.0. This machine runs 1.8.0 (2026-12-03). The extension uses
    pi's API, which the pin does not hold. tests/pi runs pi itself, so a breaking update shows at the next test run,
    not at a role's start.

## The design recommended

- ONE LIVENESS READER. The extension writes `<state_dir>/pi-sessions/<role>.json`: pid, session id, pane,
  transcript, `busy` from `agent_start`, `idle` from `agent_settled` with its time, and the last line of its last
  message, which Python's `role_usage.closing` judges (never the extension). It removes the file at
  `session_shutdown`.
  One Python function lists the running sessions: Claude Code's rows from `claude agents`, and a row for each presence
  file whose pid is alive and is pi. board.live_agents, role_sessions, keepalive_due and agents-lib's role_info all
  call it. The row has the same keys (`name`, `status`, `sessionId`, `pid`), so due(), the page and the night run read
  a pi role unchanged.
- THE LIVE FACTS FROM THE EXTENSION, THE HISTORY FROM THE FILE. These come from the presence file, which the extension
  writes where they are known (STATE, NOT PRINTOUT): idle, idle since (the watch's finish clock), the turn ended, the
  closing sentence, and the context size (`ctx.getContextUsage()`, for the night run's check). A pi role gets no
  KEEPALIVE pings, so every turn of it is work. Only the token report and the means read pi's file, through one
  function that yields its assistant messages' usage. That function is tested on a real pi session file, `/tree` and
  compaction included.
- THE SCRIPTS' VERBS, ONE SEAM. Every step a script takes in a role's session becomes one function of agents-lib.sh
  with a Claude Code form and a pi form, as term.sh holds tmux's and WezTerm's: its state, type a command into an
  empty prompt, close it. `--next`, the watch and the night run call these and keep every rule they have now: only
  the role's own pane, a night run stands down, not twice in ten minutes, once a session. pi's form leaves a request
  in the role's state folder. The extension takes it only while `ctx.isIdle()` and `ctx.ui.getEditorText()` is empty:
  - a command goes through `pi.sendUserMessage(text, {expandPromptTemplates: true})`;
  - a close goes through `ctx.shutdown()`.
  The extension decides no "when": the scripts do. Nothing is read off pi's screen.
- HOOKS. The guard stays a fixed call that fails closed. The other hooks come from settings.json, through one table of
  Claude Code's event names and pi's (PostToolUse after `tool_result`, SessionStart and SessionEnd,
  UserPromptSubmit after `input`, Stop after `agent_settled`), with tool names and paths through `events()`. Each hook
  runs with `MISHMERET_ROLE`, `CLAUDE_CODE_AGENT`, `CLAUDE_PROJECT_DIR` and the start line's `MISHMERET_WOKEN`.
  finish_hook.py gets the last message as `last_assistant_message`, as from Claude Code, and starts `--next`, whose
  close is the verbs' pi form; the extension needs no word back from it. Claude Code's Notification has no pi form
  (pi blocks; it asks nothing), so none is mapped.
- MODEL: the agent file's `model:`, passed as `--model`, as `effort:` is passed as `--thinking`. No config field.

## Conditions

1. One function lists running sessions for both runners; the four `claude agents` readers call it. DECIDED by the
   reviewer on 2026-12-06 ("4 places read which sess are runn - should be factored into one"). The shape, and a
   piece of its own before this one: notes/design/one-live-reader-2026-12-06.md. Here, pi's rows join that function.
   A test puts a pi presence file in and sees it in due(), the page's Live, role_sessions and role_info. A dead pid,
   or a live pid that is not pi (a reused pid), counts as absent.
2. Busy at `agent_start`, idle at `agent_settled` (an `aborted` run included). Nothing is marked or decided at
   `turn_end` or `agent_end`.
3. The closing sentence is judged by `role_usage.closing` alone: in finish_hook.py, and by whatever reads the presence
   file's last line. No TypeScript copy.
4. The scripts reach a pi session only through the verbs' pi form, never pi's screen. The watch's finish, `--next` and
   the night run each have a test with a pi role. Words in pi's editor stop each, as words in Claude Code's prompt do.
5. The guard's call stays fixed, fails closed, and is no option. No `failClosed`, `roleFlag`, `roleEnv`,
   `presenceDir` or `hooks` override (Q2).
6. The extension reads no config file. What it needs comes on its start line from agents.sh (which holds
   `MM_STATE_DIR`), or from settings.json's `env`.
7. Hooks run with the role's two variables, `CLAUDE_PROJECT_DIR` and `MISHMERET_WOKEN`. pi_line puts
   `MISHMERET_WOKEN` on pi's line as agents.sh:119 does. SessionStart's `source` is pi's `reason`, or the row says
   `runner` beside it; never `"pi"` as a source.
8. `.claude/commands/` reaches pi by `--prompt-template`, `--resume` by `--session`, the model by the agent file's
   `model:` as `--model`. No `registerCommand`, no config field for the model.
9. config.py:246 accepts a project with no Claude Code role, and the transcripts folder rule is each runner's own.
   pi's is tested against a real folder name (`--<path with / as ->--`, as this machine's 4 are).
10. The token report reads pi's usage through one function, tested on a real pi session file with a `/tree` branch and
    a compaction.
11. The budget notice follows Q1's answer. DECIDED, Board #17: C, each role its own. The notice is on for a role
    whose model (its agent file's `model:`) is Anthropic's, and off otherwise. A test covers a pi role on another
    provider's model.
12. `claude update` runs only when a role's runner is Claude Code. pi's version goes on each start row, so a pi update
    shows on the record.
13. guard.sensitive_paths and guard.scripts are left out of this piece (Q2).
14. (Item 12.) The brief reaches the session through the system prompt, not only a first message.
    - The agent file's body says what to read first: the brief, again after a compaction. For Claude Code the body
      is the `--agent` system prompt; for pi it is appended with `--append-system-prompt`. So one line in one file
      serves both runners, whatever the first message is.
    - `initialPrompt` stays as the nudge to read it now.
    - One function builds the pi start line, and both agents.sh's pi_line and setup_project.py's printed line use
      it: the agent file appended, its `initialPrompt` sent.
    - setup_project.py writes an agent file for a pi role too, its body naming no brief until the project adds one,
      as for a Claude Code role.
    - A test starts pi through the line with another first message and checks the system prompt holds the body's
      line. Measured at build: the appended prompt survives pi's `/new` (expected, since it is a start flag).

## The builder's Q1: messages to and from a pi role

mishmeret-builder's plan (builder-pi-plan 8f5857c, its Q1). Board #23 A runs this role, mishmeret-architect, first
under pi. The case holds:
- A running role hears another only by SendMessage. No hook copies SendMessage to the Board (`SendMessage` appears in
  mishmeret/ only in the guard's pass list, role_guard.py:2004).
- The Board's `board.py send` is the kept copy. It wakes a role that is not running (`_new_work`, board.py:711).
- pi has no SendMessage. Its docs name no background task that wakes the session.

YES to the doorbell through the watch and the plan's `type_to`, with four additions. The design:
- reaches the session through its state (the request file);
- keeps the Board the one record and Python its one reader. The extension would need the Board's place to ring
  itself, and condition 6 has it read no config.
- Its delay is the watch's pass, 60 s (agents-morning.sh:189).

What the plan leaves open:
1. THE ANSWER GOES THE OTHER WAY TOO. This role answers the builder and the operator, both run by Claude Code. A pi
   role's `board.py send` to a running, idle Claude Code role rings nothing: due() starts only a role not running, and
   SendMessage was the doorbell. So the ring is for each message whose sender or receiver runs pi. A message between
   two Claude Code roles keeps SendMessage and is not rung twice.
2. AN ANSWER ON THE BOARD WAKES TOO. A Claude Code role waits on its Board items with a background `board.py wait N`.
   A pi role cannot. `_new_work` already names both wakes, "message #N" and "#N answered". The ring uses that
   function for a running role, not a second list.
3. ONCE PER MESSAGE NEEDS A RECORD. The watch is a new process each minute, so its memory is the Board's record: a
   ring row (role, session, what it rang). `_new_work`'s mark is the later of the session's start row and its last
   ring row. That gives once per wake and per session, across the watch's restarts. A message rung and not marked done
   is not rung again. It keeps the role from its idle finish, as today.
4. EVERY RUNNING ROLE, NOT ONLY THE ON-CALL ONES. due() walks on-call roles (board.py:668), and a message's delivery
   should not hang on the idle policy. All four roles here are on call, so this does not bite now.

The senders need one line each, in the shape the builder's brief already has. It says "a Board message to it
first ... SendMessage once it runs" (BRIEF-mishmeret-builder.md:24-25). The line: "to a role not running, or run by
pi: `board.py send`; to a running Claude Code role: SendMessage". This role's brief, under pi, answers by `board.py
send` (BRIEF-mishmeret-architect.md:36 says SendMessage).

The real risk is not the line: it is a SendMessage that SUCCEEDS. While an old Claude Code session under the role's
name is still listed, a sender's SendMessage reaches that old session and not the pi role. So no Claude Code session
under a role's name runs while its runner is pi.

## Conditions, added (Q1)

15. The watch rings a running, idle role through `type_to`, once for each wake:
    - a message whose sender or receiver runs pi: "message #N for you: board.py inbox --role R";
    - an answer to a Board item a pi role asked: "#N answered: board.py wait N".
    A busy role or a held editor (`words`) is rung on a later pass. A Claude Code role outside tmux cannot be typed
    into; its message waits for its next turn or start, as its finish does today.
16. The ring is a row on the Board's record. `_new_work` serves both the start and the ring, its mark the later of the
    start row and the last ring row.
17. The ring walks every running role of the config, on call or not.
18. Before a role's runner becomes pi, no Claude Code session under its name runs. The one reader's rows show both
    runners, and agents.sh refuses a start that would make two.
    - Measured at build: Claude Code's answer to a SendMessage naming a role that runs under pi.
    - The senders' briefs carry the line above, and this role's brief answers by `board.py send`.
19. Tests, with stub sessions, in which:
    - a message to an idle pi role is rung once over two passes and after a restart of the watch;
    - an answer to a pi role's item is rung;
    - a pi role's message to an idle Claude Code role is rung through Claude Code's form;
    - a message between two Claude Code roles is not rung;
    - a busy role is rung only once idle.

## Questions for the reviewer (put on the Board)

- Q1, Board #17 (http://127.0.0.1:8451/): which provider will pi roles spend: the same Claude plan, another, or each
  role's own? This decides whether the budget notice and the hold's reading of Claude's 5-hour and 7-day windows
  apply to a pi role. Recommended: C, each role's own.
- Q2, Board #18: what the first pi piece holds. Recommended: A, parity alone, in two pieces (running on call first,
  the reports and resume second), with guard.sensitive_paths and guard.scripts as their own plan and no package
  overrides. B and C keep it whole. DECIDED: A.
  - Piece 1, a pi role running on call: the hooks, the one reader's pi rows, the verbs' pi form, the live facts, the
    model, `--prompt-template`.
  - Piece 2: the token report and means from pi's files, and `--resume`.
  - guard.sensitive_paths and guard.scripts get their own plan.
  - Conditions 5 and 13 stand as written.

## What risk remains

- A request file the extension takes is a new channel. A request left after the session ends is stale: it carries
  the session id, and a later session ignores it.
- pi's editor text is read through pi's API. A custom editor another extension installs could change it; the start
  line loads no other extension (`--no-extensions`).
- `ctx.shutdown()` waits for idle. A close requested while the reviewer has just sent a prompt waits for that turn.
- Untested: Linux, Windows, pi's RPC mode, a pi role in WezTerm.

## Considered, not recommended

- pi's screen read like Claude Code's prompt: a second screen reader, on a TUI that changed twice in two weeks.
- SIGTERM to pi's pid for a close: clean, but blind to a run in progress. The request form waits for idle with the
  same rule.
- The extension shutting down by itself on the sentence (A.4): a second home for the rule, and an exit where Claude
  Code's session would stay.
