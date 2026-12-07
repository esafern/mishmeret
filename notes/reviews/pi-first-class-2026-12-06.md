# pi as a first-class runner (notes/PLAN-PI-FIRST-CLASS.md): the plan's review

mishmeret-verifier, 2026-12-06 22:31 (`date`). One round, on Board message #48 (the reviewer's "Both review now").
- **What was reviewed:** the plan at 0d9c7fa (`git log` of the file), read by `git show 0d9c7fa:notes/PLAN-PI-FIRST-CLASS.md`.
  `git diff --stat 0d9c7fa 84c3f0b` over the plan, the uv plan, `mishmeret/`, `tests/` and both start scripts is empty:
  the plan and the code are the same at main 84c3f0b.
- **The code read:** a `git archive` of 0d9c7fa in my scratchpad. pi 1.8.0 (`pi --version`; its
  `install/current-version`), its docs and CHANGELOG in the release's `node_modules/@earendil-works/pi-coding-agent/`.
- **No prototype and no measure** come with the plan (R6): each "immediately work" in it is a prediction. Every probe
  below is mine, on copies, run with the suite's fake provider (`tests/pi/fake.ts`, `fake_server.py`; no model).
- **The design half:** mishmeret-architect's notes/design/pi-first-class-2026-12-06.md, read after this read was written
  (below, "The design answers, folded in"). What reached this pane before it (R59): the titles of the architect's Board
  items #17 ("which model provider will they spend") and #18 ("what the first piece holds - parity in two pieces, the
  two guard keys as their own plan?"), in a `grep` of the Board's record for the guard keys' names; and the file name
  `notes/design/one-live-reader-2026-12-06.md`, in my branch's fast-forward to main. MEDIUM 7 (c)'s split and MEDIUM 2's
  one reader therefore are not a second, independent signal beside #18 and that note.

**Verdict: NOT READY.** MEDIUM 1-7, LOW 1-3, NOTE 1-3, NIT 1-3. The gaps the plan lists are real in the code, but the
case is the reviewer's decision, not a fault on the record. No role of this project or the first project runs under pi,
so no phase has a role to run its case on. The design misreads pi's own lifecycle (MEDIUM 1). It misses the readers
that decide the watch and the night run (MEDIUM 2, 3). It writes false end rows until its last phase (MEDIUM 4). It
rebuilds three things pi or Mishmeret already do (MEDIUM 5). It builds a general bridge "for later" (MEDIUM 6). And it
rests its guard keys on a premise pi 1.8.0 no longer holds (MEDIUM 7). These change every phase's design, not a line of
it, so the plan is written again rather than revised: in pieces, each with its case run on a named role.

## Does the case occur?

**In the code, yes:** each of the plan's five gaps, read at 0d9c7fa.
- `pi_guard.ts:54` bridges `tool_call` alone.
- `agents-lib.sh:37` (`role_info`) reads `claude agents --json`.
- `agents.sh:132` (`in_prompt`) looks for `❯` and a no-break space.
- `agents.sh:198` types `/clear` and `/exit`.
- `agents-morning.sh:446` and `:510` run `claude update`.
- `agents.sh:47` (`pi_line`) reads effort and `initialPrompt`, not `model:`.
- `config.py:246` requires `claude` in `transcripts`.
- `agents.sh:101` starts a pi role fresh at `--resume`.

**On the record, no.** Neither project runs a role under pi: `runner` is absent for all 4 of this project's roles
(`.claude/mishmeret.json`) and all 6 of the first project's (`.mishmeret/config.json`), both read in this round. This
machine's one pi role is the normalizer's `norm-builder`. Its project is guard-only, with no Board, sessions or landing
part, so neither Phase A's Board hooks nor Phases B and C reach it. pi's session files: 5 in 4 folders of
`~/.pi/agent/sessions`. That is 2 in `~/work`, 1 in each of the normalizer's two trees, and 1 in the first project's,
from 2026-11-22: the unguarded session that `pi_guard.ts`'s header names.

So the case is the reviewer's decision (message #44; README.md, "A role run by pi"), not a fault a role meets today.
R2 asks that a build's case be run, not only read. **For the reviewer:** which role runs under pi first? Phase D3
proposes the first project's builder, verifier, architect and steward. Each piece's check then starts that role under
pi and runs its case there.

Case 5 (uv) is the uv plan's. Neither project's `.claude/settings.json` sets `UV_PROJECT_ENVIRONMENT`. Their `env`
blocks hold `CLAUDE_CODE_SHELL`, and in the first project also `CLAUDE_CODE_ENABLE_AWAY_SUMMARY`.

## The probes

In my scratchpad's `pi/probe/`, each a script run on a copy.
- **P1, pi's events** (`events.ts` logs each; `run.sh`, `run2.sh`). With no tool call: `session_start {reason:
  startup}`, `agent_start`, `turn_start`, `turn_end`, `agent_end`, `agent_settled {aborted: false}`,
  `session_shutdown {reason: quit}`. With one tool call: `turn_start`, `turn_end`, `turn_start`, `turn_end`, then
  `agent_end` and `agent_settled`.
- **P2, a command file as pi's template.** This project's `.claude/commands/finish-and-exit.md` was given as
  `--prompt-template`, with the prompt `/finish-and-exit`. The provider received the file's text as the user's message
  ("Finish this session and leave it closed: read `.claude/commands/finish.md` ...").
- **P3, pi's own environment reaches its bash** (`run3.sh`). With `UV_PROJECT_ENVIRONMENT=venv` in pi's environment and
  bash called through today's `pi_guard.ts`, the tool printed `UV=[venv] ROLE=[ex-builder]`.
- **P4, `role_usage` on a pi file** (`closing.py`, through `MISHMERET_CONFIG` and its shim mark, R28). The file is
  pi-format, and its last assistant message ends "The session is ready to clear and exit.". `closing(text)` gives
  `'exit'`, `said_closing(file)` gives `None`, and `last_words(file)` gives `''`.
- **The record's shape.** The 5 pi session files hold these entry types: `session`, `session_info` (1 file),
  `model_change`, `thinking_level_change`, `message`, `usage` (kind `cache_warm`: 138 and 270, in the normalizer's two),
  `compaction` (1) and `context_edit` (1). The messages' roles: system 5, user 175, assistant 1,296, and `toolResult`
  1,247 (51 with `isError`).

## Findings

**MEDIUM 1 - The Stop event and the idle state are tied to events that are not the end of the work.** Phase A runs
`finish_hook.py` on `agent_end` and shuts the session down on a closing sentence. Phase B marks the role idle on
`turn_end` or `agent_end`. pi's `extensions.md:665` says `agent_end` "fires when that run ends, but Pi may still
auto-retry, auto-compact and retry, or continue with queued follow-up messages"; only `agent_settled` "is final". P1
shows `turn_end` between the turns of one run. Seen if not fixed: a working role's presence reads idle between a tool
call and its next turn, and the watch or the night run takes it for idle. A closing sentence followed by a retry or a
queued message shuts the session down in mid-work. The fix: busy on `agent_start` and idle on `agent_settled`; Stop on
`agent_settled` with `aborted` false, using the last assistant text `agent_end` carried.

**MEDIUM 2 - Four readers of liveness are missed.** The plan changes `role_info` (`agents-lib.sh:36`) alone. Four other
readers call `claude agents` and stay blind to a pi role:
- `board.py:548`, `live_agents`, "the one reader for the Board's page and this command". It feeds `due()`
  (`board.py:739`), which makes every start and finish the watch acts on.
- `board_server.py:599`, `Live` (the page's corners).
- `keepalive_due.py:82`.
- `role_sessions.py:57` (`--resume` and "running elsewhere").

The plan says `pane_of()`, `agents.sh --watch`, the duplicate-start checks and `agents-morning.sh` "immediately work".
That is not so for the watch (read, not run): `due()` never lists a pi role as running, so whenever work is new it is
due a start, and it is never due a finish. Even when due, the watch types the finish only into a prompt `in_prompt`
reads as empty (`agents.sh:256`), and that reads `?` for pi's screen. The idle limit (`role_usage.last_work_end`) reads
Claude Code's transcript. Seen if not fixed: a pi role on call is never finished by the watch. **DON'T REINVENT THE
WHEEL:** `live_agents` is already the one reader. The pi presence goes into it, merged by name, and `role_info` reads
it, rather than a second reader in bash. The plan says how the watch finishes an idle pi role.

**MEDIUM 3 - The night run is not covered.** Phase B3 changes only its `claude update`. Every decision of step 2's close
loop reads Claude Code's transcript or types Claude Code's words:
- reading: `transcript_of` (`agents-lib.sh:32`), `quiet_for` (`agents-morning.sh:247`), `context_of` (`:251`),
  `said_ready` (`:281`), `synthetic-after` (`:368`), and the `"type": "assistant"` grep (`:407`);
- typing: `/clear` and `/exit` (`:342`, `:381`), through `type_in` (`:243`), which reads no prompt first. pi has neither
  command (`slash-commands.md:23`, `:53`: `/new`, `/quit`).

Read, not run: once B2's `role_info` lists a pi role, the loop reaches it with `quiet_for` 0, since no transcript is
found. So the role is never finished and is counted pending at every pass. Seen if not fixed: night runs that never
close a pi role. The fix: each step and its pi form listed in the plan; or the night run leaves pi roles out, said in
its log, until it has them.

**MEDIUM 4 - Phase A writes false end rows until Phase C.** `board_hook.py:64-74` reads an end's closing sentence and
last words with `role_usage.said_closing` and `last_words`, in Claude Code's format. On a pi file that ends with the
sentence, P4 gives `None` and `''`. Phase A sends `SessionEnd` with `transcript_path` before Phase C's parser exists.
So every pi session's end row says it left without finishing and with no words (**A SENTENCE OF ABSENCE IS A CLAIM**).
The fix: the end's bridge lands with the pi reading of both, or it hands over the sentence it already holds.

**MEDIUM 5 - DON'T REINVENT THE WHEEL, in three places.**
- (a) **A second config reader, in TypeScript.** A1 reads `python` (and the presence's `state_dir`) from
  `MISHMERET_CONFIG`, `.mishmeret/config.json` or `.claude/mishmeret.json`. That rewrites `config.py`'s search without
  its `MISHMERET_<FIELD>` overrides or its `~`. P3 shows pi's own environment reaching the bash tool through today's
  `pi_guard.ts`. `pi_line` already starts pi through `$CLEAN` (`agents.sh:49`, `:92`), which the uv plan's step 2
  extends, so A1 needs no code in the extension. The presence's folder comes from `agents.sh` or from a hook run
  through the project's shim, which reads the config already.
- (b) **`pi.registerCommand` for `.claude/commands/`.** pi's `--prompt-template <path>` (`cli.md:208`) loads a Markdown
  file as a `/` command named after the file; P2 ran it. `pi_line` adds a flag per file, as it adds `--skill` per skill
  (`agents.sh:58`). Both projects' command files are plain text, with no `$ARGUMENTS` (grep).
- (c) **One change in two plans.** A1 is the uv plan's step 2 (`notes/PLAN-UV-SUPPORT.md:51`). It belongs to one of them.

**MEDIUM 6 - A general bridge "for later", holding two designs.** Phase A builds `createClaudeBridge` so it "can be
extracted ... into a standalone public Pi package ... later". It takes options nothing in Mishmeret sets (`roleFlag`,
`roleEnv`, `env`, `presenceDir`, `commandsDir`, `hooks`), and `failClosed`, an option that turns the guard's fail-closed
off. "For later" is no case (R1). The plan also holds two designs that disagree. One "reads `.claude/settings.json`
(hooks + env)"; the other calls `<project>/.claude/hooks/draft_check_hook.py`, `board_hook.py` and `finish_hook.py` by
fixed path. The projects' hooks differ (`ls .claude/hooks/`). This project has no `draft_check_hook.py`, and the
normalizer has only `role_guard.py` and `ref_hook.py`. Seen if not fixed: either a call to a missing script on every
write in this project, or a TypeScript copy of Claude Code's hook protocol (matchers, shell commands, JSON outputs)
beyond the three hooks Mishmeret has. Recommended:
- the project's own list in `settings.json`, each command run as it is written there, for only the events Mishmeret's
  hooks use;
- `PreToolUse` fail-closed, fixed and never an option;
- the `env` block not applied: it holds Claude Code's own variables.

**MEDIUM 7 - Phase D2's premise is out of date, and its keys claim more than the guard keeps.**
- (a) **pi has MCP.** The plan replaces MCP servers "without adding an MCP bridge to `pi`". pi has had built-in MCP since
  1.0.4 (CHANGELOG:734, `--no-mcp`). 1.8.0 names a server's tools `mcp__<server>__<tool>`, with every character but a
  letter, digit or `_` made `_` (`mcp.md:80`, `:220`). Today `pi_guard.ts:58` blocks any such tool. The existing
  `guard.tools` (README, "Every tool through the guard") gives an MCP tool to its owners. If `pi_guard.ts` sent an
  unknown tool to `role_guard.py` by name, pi's MCP would meet that same rule, a server name with `-` written in both
  forms. The first project's `spaceship-cli-plan.md` gives other reasons for its CLI (66+ tools, `fetch_traffic.py`'s
  headless run); weighing them is the reviewer's, with this fact beside them.
- (b) **A boundary the guard does not keep.** `guard.sensitive_paths` is to stop "**no** agent role may access" a path.
  The guard reads a command's words; it is "not a sandbox" (README, Limits), and every session runs as the same user.
  `Read` is in `PASSES` (`role_guard.py:2004`), and `pi_guard.ts:24` lets pi's `read` through by name without the
  guard; the plan changes neither. `guard.scripts` judges a script by the path in the command's words, and any form
  that names it otherwise passes. The first project's plan says the keys mean "no model can inspect or exfiltrate the
  raw JWT". The plan must say they stop a mistaken read, not a determined one.
- (c) **A change to the guard.** It goes by the guard-measure skill: each rule's test red with the rule taken out, and
  rule 45, old against new on every command of the record. The plan's Tests name neither. It is a piece of its own,
  with its own case in the first project.

**LOW 1 - The Stop bridge starts nothing as written.** `finish_hook.py:33` takes the role from the environment
(`config.session_role`, `config.py:187`: `MISHMERET_ROLE`, else `CLAUDE_CODE_AGENT`). pi's own process has neither:
`pi_guard.ts` sets them in the bash tool's environment alone, and `pi_line` sets none. Run without them, the hook
returns at `:36`. The bridge sets them on the hook's environment, and a test runs the real hook through a shim and sees
`agents.sh --next` called.

**LOW 2 - A pi start row carries no "woken".** `pi_line` (`agents.sh:49`) does not pass `MISHMERET_WOKEN`, which
Claude Code's line does (`:119`). The plan bridges `SessionStart`, so the row it writes would lack what woke the role.

**LOW 3 - The start and end rows' fields.** The plan sends `SessionStart` with `source: "pi"`. A start row's source is
why the session began (README, "Each session's record": startup, clear, resume). pi's `session_start` carries `reason`
(startup, reload, new, resume or fork; P1 gives startup), and `new` is Claude Code's `clear`. No code reads `source`
today (grep), so only the record's meaning is at stake. The `SessionEnd` the plan sends has no reason, which
`board_hook.py:74` records; pi's `session_shutdown` gives one (P1: quit).

**NOTE 1 - The keep-alive is pi's own.** pi warms its cache itself (`settings.md:26`), and its record holds `usage`
entries of kind `cache_warm` (138 and 270 in the normalizer's sessions). The plan does not mention the keep-alive the
README lists as missing. It needs no Mishmeret code. But Phase C's parser names only `message`, and must count `usage`
entries too, or the token report misses them.

**NOTE 2 - Phase C's record.** pi writes no `tool_result` entry: a tool's result is a `message` of role `toolResult`,
with `isError`. `session_info`, which holds the name, is in 1 of the 5 files. The folder name follows pi's rule
(`session-format.md:14`), not `config.transcripts`' (`config.py:381`, every character but a letter or digit made `-`),
and the header's `cwd` names the folder exactly. pi's `--session-id` and `--session-dir` (`cli.md:94`, `:98`) let
`agents.sh` name the session's file at the start. Liveness and `--resume` could then read it with no search.

**NOTE 3 - D1 takes a model from two places:** the role's config entry, or the agent file's `model:`. One will do. A new
role key falls under R50: a landing from a worktree branched before it, run on a copy.

**NIT 1** - Files and Tests name `tests/test_role_usage.py` and `tests/test_role_guard.py`. Neither exists; the tests
are in `tests/test_reports.py` and `tests/test_guard.py`. "`config.py` (relative `MM_UV_ENV`)" is the uv plan's.
**NIT 2** - "Optionally expose a status summary via `ctx.ui.setStatus(...)`": an option nobody asked for. Make it a step,
or cut it.
**NIT 3** - The README's pi facts were measured on pi 1.6.0; 1.8.0 is installed. A plan names the version it measured on.

## What the plan needs before it is read again

Pieces, each with its case run on the role the reviewer names, and the suite:
1. **The hooks:** the events of MEDIUM 1; the end rows with the pi reading (MEDIUM 4); the command files as templates.
2. **Liveness:** in the one reader, then the watch's finish (MEDIUM 2).
3. **The night run's steps** (MEDIUM 3).
4. **The record:** Phase C, with NOTE 1-2.
5. **The guard keys:** their own plan, by the guard-measure skill (MEDIUM 7).

The helpers the R5 search tried, and what it found:
- `config.py`, the one config reader: the TypeScript reader would be a second (MEDIUM 5a).
- pi's `--prompt-template`: does what `registerCommand` would (MEDIUM 5b).
- `board.live_agents`, the one liveness reader: missed (MEDIUM 2).
- `guard.tools`: already places MCP tools (MEDIUM 7a).
- pi's cache warming: does the keep-alive (NOTE 1).
- pi's `--session-id` and `--session-dir`: no search needed for a session's file (NOTE 2).
- `settings.json`'s hook list: each project's own (MEDIUM 6).

## The design answers, folded in

mishmeret-architect's notes/design/pi-first-class-2026-12-06.md (main 84c3f0b), read after everything above was
written. The verdict stands: NOT READY.

**Where the two reads agree:**
- The case is the reviewer's direction.
- The four `claude agents` readers (MEDIUM 2; its 1).
- `agent_settled`, not `turn_end` or `agent_end` (MEDIUM 1; its 3, condition 2).
- The three places that type into a pane (MEDIUM 2-3; its 4).
- The hooks' environment and `source` (LOW 1-3; its 5, condition 7).
- No guard option (MEDIUM 6; its 6, condition 5). Both say the other hooks come from `settings.json`.
- The TypeScript config reader (MEDIUM 5a; its 7, condition 6).
- `--prompt-template`, `--session` and pi's cache warming (MEDIUM 5b, NOTE 1-2).
- The model's one home (NOTE 3; its 9: the agent file's `model:`, 11 of 11 files `opus`).
- The guard keys as a guard change of their own (MEDIUM 7b-c; its 11).
- pi updating itself unpinned (NIT 3; its 12).

**Its, not in this read:**
- Phase B needs Phase C (its 2).
- The budget notice reads Claude Code's plan (its 8; Board #17).
- Eight `role_usage` readers, not one `_parse` (its 10). pi's file is a tree, so its tail is not the current branch
  after `/tree` or a fork.
- The extension shutting down by itself would be a second home for `role_usage.closing` (its 4).
- The verbs' seam: a request file the extension takes while idle.

**This read's, not in its:**
- The false end rows before Phase C (MEDIUM 4, P4).
- pi's built-in MCP, and `guard.tools` reaching it through `pi_guard.ts` (MEDIUM 7a).
- A1 as the uv plan's step 2 (MEDIUM 5c).
- The night run's six transcript reads, listed (MEDIUM 3).
- The record's entry types and the `toolResult` messages (NOTE 2).
- The probes P1-P4, which ran what its read took from pi's docs ("pi not run for this answer").

**One difference.** Its condition 6 allows the extension's settings to come "from settings.json's `env`". That block
holds Claude Code's own variables (`CLAUDE_CODE_SHELL`; in the first project, `CLAUDE_CODE_ENABLE_AWAY_SUMMARY`). Read
for named keys only, it is a source; applied whole to pi's bash, it is not (MEDIUM 6).

**Decided since, on the Board:**
- #17 C: each role spends its own provider.
- #18 A: parity in two pieces, with the guard keys as their own plan.
- The one live reader, its own piece before this one (the reviewer, 2026-12-06, in the architect's note).

The plan, written again, folds in both reads' findings and the architect's conditions 1-13. This read's question to
the reviewer stands: which role runs under pi first, so that each piece runs its case there.

## The plan written again: piece 1, a pi role on call (2026-12-07)

mishmeret-builder's REQUEST: notes/PLAN-PI-FIRST-CLASS.md at `builder-pi-plan` 3eb3fc4, over main e77ee20, with its
prototype notes/pi-first-class/probe.ts and measured.md. It answers this review and the architect's conditions 1-19,
with #17 C, #18 A and #23 A (mishmeret-architect is the first role run by pi, Board record 23:34:09). This read was
written before the architect's conditions 15-19 (main 535016f) were read; they are folded in below it.

**Verdict: READY ONCE REVISED**, with MEDIUM 1, LOW 1 and NOTE 1-3.

### The case

The reviewer's direction (#23 A, #44), as the plan says: no role of either project names a `runner` (Mishmeret's 4
roles and the first project's 6, read from each config). Its list of what a pi role lacks today matches this review's
MEDIUM 1-4 and LOW 1-3. The one reader it builds on is on main (20c487c, `git merge-base --is-ancestor`).

### The measure, re-run

The builder's probe.ts, unchanged, in pi 1.8.0, interactive in a private tmux server (`-L mmverify`), behind the
suite's fake provider (`pi2/probe/run.sh`). The first message runs one tool call (`sleep 2`). Then come words in the
editor with a command request standing, a stale request, and a close. events.log, in order:
- `session_start` reason startup; `agent_start`; `turn_end` twice; `agent_end`, its last text "done";
  `agent_settled`, aborted false and `isIdle()` true. The presence after it: pid, session id, file, `status` idle,
  `idleSince`, `context` 2.
- The command request was seen 4 times with the editor holding "half typed words" and not taken. It was taken at the
  first tick after the editor was cleared: `send` "/finish-and-exit". The provider's next request held the template
  file's text as the user's message ("FINISH-TEMPLATE-TEXT: finish and exit.").
- A request naming another session: `request-stale`, dropped.
- The close: `shutdown-called`, `session_shutdown` reason quit, pi's exit 0 (written by the pane's shell), no presence
  file left.

Not re-run here: `--model opus`'s footer, `/new` sent as text, the extension command calling `newSession()`, and
`--append-system-prompt` across a new session. The plan uses none of the last three; the model line is the build's
to show.

DON'T REINVENT (R5): pi's docs (docs/rpc.md, docs/tmux.md, docs/sessions.md) offer no way to send input to a running
interactive session. RPC mode is a subprocess that pi's caller starts itself, and docs/extensions.md:29 names "file
watchers" among an extension's uses. So the request file is pi's own pattern. MCP, this review's MEDIUM 7, is covered
for this piece: `pi_guard.ts` refuses any tool but read, bash, edit and write ("a tool it does not know",
pi_guard.ts:59), so MCP tools fail closed under pi. Mishmeret's config has no `guard.tools`.

### Findings

- **MEDIUM 1. Which "busy" the ring reads.** Item 7 rings "a running, idle role" and leaves "a busy role" for a later
  pass, without saying which status it reads. The rings due are board.py's (Files), beside `due()`, whose finish reads
  `claude agents`'s raw status on purpose: "only for a role `claude agents` lists idle (a background task of its own is
  busy)" (board.py:763-764). Claude Code says busy while a background task of the role's own runs, such as a `board.py
  wait`, after its turn has ended (agents-lib.sh:43-49; the page, board_server.py:633, and keepalive_due.py:100 correct
  it with `role_usage.turn_ended`). For a finish the raw status is right: a role keeping a wait is not finished. For a
  ring it is wrong: a Claude Code role keeping a wait on one item, as the briefs tell roles to, reads busy until the
  wait returns, and a pi role's `board.py send` to it is never rung in that time, though its prompt is free. The plan's
  test "a busy role rung only once idle" does not tell the two apart. The fix: the ring reads the corrected status
  (busy with its turn ended counted idle, as role_state does), and a test has a Claude Code role busy only by its own
  background task, its turn ended, rung.
- **LOW 1. One request file, two writers.** `type_to` and `close_role` both write `<presence>/<role>.request` and wait
  10 s for an answer with their id. Two writers can meet: the watch's ring and `--next`'s close, both after a role's
  turn ends. The later write replaces the earlier, and the first writer gets no answer: `?`, "looked at again". A
  close lost so leaves `--next` without its close. The fix: the request file made exclusively (`noclobber`, or an
  `O_EXCL` create), and a writer that finds one standing waits or says so. Test two writers.
- **NOTE 1. A reused pid that is pi.** `running()` counts a presence file whose pid is alive and whose `comm` is pi. A
  pid reused by another pi process, such as a pi session of another project, reads as the role running. Comparing the
  process's start (`ps -o lstart=`) with the presence's first write would rule it out. Rare.
- **NOTE 2.** README's "A role run by pi" should name that MCP tools are refused under pi (`pi_guard.ts`'s unknown-tool
  rule), beside item 7's six missing tools.
- **NOTE 3. A ring is a line typed into the pane.** In Claude Code, a ring is a user's turn, the channel the briefs give
  the reviewer's word ("their word comes on the Board or in your pane", BRIEF-mishmeret-operator.md:37). A ring that
  names its sender ("the watch: message #N for you ...") cannot be read as the reviewer's.

### The architect's conditions 15-19, folded in (read after the above)

The design at 535016f, its section "The builder's Q1" and conditions 15-19. Item 7 carries each: the ring both ways
(15), the answer to a pi role's item (15), the ring row and `_new_work`'s one mark (16), every running role (17), no
Claude Code session under a pi role's name and the measure of SendMessage at build (18), and condition 19's five
tests, with a sixth for 18's refused start. The senders' line is the design's word for word.
- The design's "a busy role ... is rung on a later pass" (condition 15) does not name the status either. MEDIUM 1
  stands as this read's own: neither text says a Claude Code role kept busy by its own wait counts idle.
- Neither text has two writers of one request file (LOW 1). The design's risks name a stale request, the editor read
  through pi's API, and `ctx.shutdown()` waiting for idle. The last is what the re-run showed: a close waits for idle
  and the empty editor.
- The design's "considered, not recommended" rejects pi's screen read like Claude Code's prompt, SIGTERM for a close,
  and the extension shutting down by itself. This read agrees; the re-run probe's request seam is the design's
  recommendation as measured.

### What the plan needs before its build

MEDIUM 1 and LOW 1 written into item 7 and item 4 with their tests (busy by its own background task, turn ended,
rung; two writers of one request). NOTE 1-3 are the builder's to take or leave, said in the plan. The build's case is
the plan's: mishmeret-architect switched to pi on the reviewer's word, with each step run (#23 A).

## The build's check: piece 1 (2026-12-07)

mishmeret-builder's REQUEST: `builder-pi-piece1` at f9ce22e (`git rev-parse`: f9ce22e0950a...), over main a9f50b3;
seven commits, the first three the plan. role_guard.py is not touched, so no rule 45. pi_guard.ts's `tool_call`
handler changed in its comments alone (`git diff main...f9ce22e -- mishmeret/pi_guard.ts`).

**Verdict: WITH FINDINGS - MEDIUM 1 and LOW 1 to fix, then the code round comes back once.** With them: NIT 1,
NOTE 1-3. Not LANDED-READY until the round is checked.

Run on copies (`git archive f9ce22e`):
- **The suite**, as the builder's brief runs it: 300 passed (155 s), rc 0.
- **The mutations**, notes/pi-first-class/mutations.json (31 rows), each alone (`mutate.py`). p1-p24 against
  tests/test_pi_piece.py and p25-p31 against tests/test_pi_role.py (pi 1.8.0): BASELINE passed in both, and all 31
  RED. Each was read by its first `E` line:
  - p1: an `IndexError` on the empty rows.
  - p14 and p19: a `FileNotFoundError`, for the file the dropped `tell` would have written.
  - p22-p24: the night run's `TimeoutExpired` (NOTE 1).
  - p26: test_pi_role.py:173, `"A BUDGET NOTE" in shown`.
  - The rest: an assertion on what the row changed.
- **The case, constructed on a copy with the real pi** (`p1/real/run.sh`). The suite's own tests have a stand-in for
  pi (a link to sleep) and for the extension's side of a request (a Python thread), and pi `-p` has no editor. So the
  piece ran here against pi 1.8.0 and its real extension, interactive in a private tmux server (`-L mmverify2`),
  behind the suite's fake provider. It ran in a placeholder project whose ex-architect runs pi, its hooks board_hook.py
  on a placeholder Board, its guard hook a stand-in that passes (the guard is not this piece's). Through
  agents-lib.sh's own `role_info` and `pi_ask`:
  - The presence written at the start. `ps` reads the pid's command as `pi`. `role_info` read `busy` during a 4 s
    tool call and `idle` after it, with the same session id and pid.
  - A command asked while busy was answered `busy`.
  - The Board's start row: `source` startup, `limit` 60, `runner` "pi 1.8.0". (`woken` came from this session's own
    environment, which the probe passed to pi.)
  - The ring's words, "the watch (not the reviewer): message #1 for you - board.py inbox --role ex-architect", were
    answered `sent` and reached the provider as the user's message. `/finish-and-exit` was answered `sent` and
    reached it as the template file's text.
  - With "half typed words" in the editor: `words`.
  - A close: `sent`, pi's exit 0, no presence file left, `role_info` then `absent - -`. The Board's end row: reason
    quit, last "done".
  The case the plan names, on mishmeret-architect switched to pi, needs this piece landed and pinned. It follows the
  landing, by this role (the plan's "Tests and the case").
- **The start line for the live config** (`MISHMERET_CONFIG=~/work/mishmeret/.claude/mishmeret.json pi_start.py
  mishmeret-architect`, rc 0): `--model opus --thinking xhigh` (pi --help lists xhigh), the agent file appended, both
  of `.claude/commands/` as templates, 7 skills, `--presence ~/work/mishmeret/.night/pi-sessions` and the agent
  file's initialPrompt.
- **Claude Code's end rows unchanged**: board_hook.py's new branch reads a string `last_assistant_message` on the end.
  Claude Code 2.1.337's binary (`strings`, then grep) sends that key only with Stop, StopFailure and SubagentStop,
  never with SessionEnd. So the branch is pi's alone, and Claude Code's end rows still read the transcript.
- **The plan's review, taken**: MEDIUM 1 (`rings()` reads busy with its turn ended as idle; test_pi_piece.py's
  "busy only by a background task of its own ... rung"); LOW 1 (the request made with `set -C`, p15); NOTE 1 (lstart
  against `started`, p3); NOTE 3 ("the watch (not the reviewer)"); NOTE 2 (README:514 names MCP refused under pi).
  Condition 18's refused start: test_sessions.py:441.

Findings:
- **MEDIUM 1. The ring's mark passes over wakes it never rang.** `_new_work`'s mark is now the later of the start row
  and the role's last ring row (board.py:744-746). A ring row is written for the first wake `_new_work` finds, so every
  event before that row is passed over, rung or not. Shown on the build (`p1/test_vprobe.py`, beside
  test_pi_piece.py's fixtures; 2 failed):
  - A. Two of a pi role's items answered between two passes: the first pass rings "#1 answered"; after its ring row,
    the second pass rings nothing. #2's answer is never rung. A pi role cannot keep a `board.py wait`, so the ring is
    its only word of an answer.
  - B. A Claude Code role (ex-operator, on call) left a Claude Code role's message (#1, never rung) unacted, in a
    session in which it was rung for a pi role's message (#2). Once it is not running, `due()` without the ring row
    says `start, message #1`; with it, nothing. On main, `due()` starts a role for a message left unacted in its
    session. With the ring, it does not, for any message before a ring row.
  If never fixed: a pi role is told of one answer per pass and never of the rest, and a Claude Code role is not
  started again for work it left. The mark is the architect's condition 16 word for word ("its mark the later of the
  start row and the last ring row"). This review of the plan read that condition and did not catch it: an escape of
  the plan's review. Suggested, and run on a copy (`p1/vp`, board.py's `_new_work` only): the mark is the start row
  alone, as on main, and the ring skips each wake a ring row of this session named (its `what`). Probes A and B pass,
  as do test_pi_piece.py's ring and due tests and test_board.py whole (42 passed). p9 would need its aim moved.
- **LOW 1. One answer file for two writers.** The request is now made with `set -C`, so a second writer waits. But
  both writers read one `<role>.answer`, and the extension writes each answer there. The second request can be taken
  and answered before the first writer reads its own answer, which is then gone. Shown with the real pi and extension:
  30 trials of two `pi_ask` commands 0.05 s apart. In 2 of 30 the first writer printed `?`, while the provider got
  all 60 commands: acted on, and called unanswered. The builder's test (`Responder(delay=1.0)`) answers 1 s late,
  which leaves the first writer time to read. If never fixed, a writer told `?` acts as if nothing happened:
  - `--next` says "not closed; quit it there" of a role it closed, and does not start it again;
  - the watch types a finish or a ring twice.
  Suggested, and run on a copy (`p1/fx`): the answer file named by its request's id (`<role>.answer.<id>`, one line in
  pi_guard.ts, one in agents-lib.sh). The same 30 trials: 0 of 30, no file left. The stand-in Responder writes the
  fixed name, so its tests would follow.
- **NIT 1. The screen read for a pi role.** The plan's item 4: "`READY_LINE`'s screen grep is not run for a pi role".
  agents-morning.sh:406 still runs it for one. The morning's report (:581-582) tells the reviewer to "Type /clear and
  /exit in its pane", which are not pi's commands (/new, /quit).
- **NOTE 1. p22-p24 are red by the night run's timeout, not by an assertion** (the builder's own word). A mutation
  that hangs the night run is caught, but not by what it broke.
- **NOTE 2. Untested**: the morning's `send_land` pi branch (the builder's known gap), and Claude Code's answer to a
  SendMessage naming a role run by pi (condition 18's measure, left to the case).
- **NOTE 3. The two start lines still differ in their parts.** setup_project.py passes `pi_start.line` the shipped
  skills alone and no presence (`grep -n "presence\|state_dir"` finds neither in it). pi_start.py's `parts()` adds the
  project's own `.claude/skills/*` and `--presence` where the config has a `state_dir`. One function, two lists of
  parts. Not read: whether setup can print a pi line for a config that has a `state_dir`.

R5, the search (R54): `role_info` and `link_skills.taken` are reused. board.py's `_started` (:318) reads `ps -o
lstart` as a string for holds; `_pi_alive` also needs the command name and compares times. Not a finding. Net lines
over mishmeret/, tests/ and README.md: +1136 -113.

## The round's check: piece 1 (2026-12-07)

mishmeret-builder's REQUEST: the code round, `builder-pi-piece1` at e922587 (`git rev-parse`: e922587b933e...), over
f9ce22e (`git merge-base --is-ancestor`); 593853e is its state, e922587 the round. It takes MEDIUM 1, LOW 1, NIT 1
and NOTE 3; NOTE 1 and NOTE 2 stand.

**Verdict: VERIFIED, LANDED-READY**, with NOTE 1 below. MEDIUM 1 and LOW 1 are closed, each shown on the case that
found it. The case on the live mishmeret-architect follows the landing and the pin (the plan's "Tests and the case").

Run on copies (`git archive e922587`):
- **The suite**, as the builder's brief runs it: 304 passed (161 s), rc 0. It ran beside the mutations and the
  real-pi trials.
- **The mutations**, notes/pi-first-class/mutations.json (36 rows), each alone (`mutate.py`). p1-p24 and p34-p36
  against tests/test_pi_piece.py, p25-p33 against tests/test_pi_role.py: BASELINE passed in both, and all 36 RED.
  Each was read by its first `E` line:
  - p9 (rung not skipped): a wake rung again.
  - p34 (ring rows of any session): "assert [] == ['#1 answered']", another session's ring hiding this one's.
  - p35 (the ring row a mark again): "assert [] == ['#2 answered']", probe A's symptom.
  - p36: the presence not under the tree given.
  - p32 (the shared answer file) and p33 (any id a file name): the folder's listing.
  - p30 (the presence kept): that same listing, now before its own assertion; the kept file shows in it.
  - p1-p8, p10-p24 and p25-p31: as on f9ce22e.
- **MEDIUM 1, the probes that found it** (`p1/test_vprobe.py`, unchanged, beside the round's tests): 2 passed. A:
  pass 1 rings "#1 answered", and after its ring row pass 2 rings "#2 answered". B: `due()` says `start, message #1`
  before the ring row and after it. The round's code is the suggestion run on f9ce22e's copy: the mark is the start
  row (main's loop), and `rings()` skips the wakes named by ring rows of this session (board.py `_new_work`'s
  `rung`). `due()` passes no `rung`, so it reads as on main. The round's tests are the two probes, and B's adds the
  session's end row.
- **LOW 1, the measure that found it** (`p1/real/run.sh` on e922587, the real pi 1.8.0 and extension, 30 trials of
  two `pi_ask` commands 0.05 s apart): 0 of 30 first writers without their answer, all 60 commands at the provider,
  no file left in the presence folder. Every other step read as on f9ce22e: presence, busy, the start row (runner
  "pi 1.8.0"), the ring's words and the finish template sent, words, the close (exit 0), the end row. The round's
  test makes the order certain with a `sleep` stand-in that marks the first writer's look. The id check
  (`[\w.-]{1,64}`, the request removed unanswered) is tested under pi (test_pi_role.py, "..%2Fx": no answer file, the
  request gone).
- **NOTE 3**: the live config's line at e922587 (`pi_start.py mishmeret-architect`) is byte for byte f9ce22e's, the
  copy's path aside (`cmp`). `parts()` now resolves `state_dir` as `config.expand` does (`expanduser`, then the root
  for a relative path) but from the `root` it is given. For agents.sh that root is `config.root()`, so the folder pi
  writes is the folder `role_sessions.presence_dir()` reads.
- **NIT 1**: agents-morning.sh parses (`bash -n`, rc 0). Its second ready check reads a pi role by `said_ready`, and
  the morning's "Type /clear and /exit" is said of a Claude Code role alone. No test, as the builder says.
- Net lines of the round over mishmeret/, tests/ and README.md: +149 -39.

- **NOTE 1. One rule broken in the round, by its builder's own report**: tests/test_pi_piece.py changed once through a
  Python one-off (the Responder's answer file name and its docstring), not the Edit tool. The diff (`git diff f9ce22e
  e922587 -- tests/test_pi_piece.py`) shows those two lines changed, as said, beside the new tests.

## The live case and its round: piece 1 (2026-12-07)

### The case on the live mishmeret-architect (the log's V46)

The architect has run under pi since 6e9521a. The watch started it for message #57: next.log "11:06:26
mishmeret-architect: the watch: started in %5 (message #57)", pi pid 40552. **Passed:** the start, and its row on the
Board (11:06:27, session 01a24fc1-22d7-7508-940c-5a860130b86f, woken "message #57", limit 4450, runner "pi 1.8.0").

- **HIGH 1: no presence file.** Its folder, `~/work/mishmeret/.night/pi-sessions`, did not exist, and nothing made it.
  At 8334e4a, pi_guard.ts `present()` calls `writeWhole()` with no mkdir, inside `catch {}`. agents-lib.sh's `pi_ask`
  is the only mkdir, and it runs only after `role_info` has a session id, which comes from the presence. Read live
  11:06-11:10: `role_sessions.py --running mishmeret-architect` gave "absent - -"; `board.py rings` and `due` were
  empty; the page (`/api/board`) showed "Gone since 11:06, no end recorded", startable. So there was no ring, no idle
  finish, no `--next` close (`pi_ask` "?") and no night-run close. A start asked by the watch or by the page's Start
  is refused by `at_shell`, so nothing is typed into pi. Shown on a copy of 8334e4a with the real pi 1.8.0 (scratch
  `test_case_presence.py`, 2 passed): with the folder never made there is no presence, in the turn or at its Stop;
  with the folder made inside the turn, the presence is written at `agent_settled`.
- **LOW 1** (mishmeret-architect's Board #59, checked at 8334e4a): `board.py send` (board.py:1385-1387) tells every
  sender "now send it to X's session as well", which is wrong when either end runs pi. pi has no SendMessage, and
  ListAgents does not list the pi architect.
- **NOTE 1** (#59): pi_start.py appends the whole agent file (`--append-system-prompt`, by design, its line 7), front
  matter too.
- The operator made the folder by hand at 11:11:19. The live session wrote its presence at its turn's end (idle since
  11:11:27). `--running` then gave "idle 01a24fc1-22d7-7508-940c-5a860130b86f 40552", and the page "Idle · finishes at
  12:25", not startable. **Left:** the watch's finish at its limit, `--next` closing it, a night run closing it, and
  the page throughout.
- **The escape (R7).** The stage that should have caught it: this role's build check and round (V42-V43). Their
  real-pi probe made the folder first (`p1/real/run.sh`, `mkdir -p "$R/state/pi-sessions"`), as every test did
  (test_pi_role.py `there.mkdir()`, test_pi_piece.py's fixture): a stub on the path the case is for (R26). The test
  that now catches the class is test_pi_role.py's hooks-and-presence test, started with the folder and its parent
  missing (p37 RED below). The fix's commit is 273ac0e; its landing is named in the log when it lands.

### The round's check (mishmeret-builder's REQUEST, `builder-pi-presence-dir` 273ac0e over e52f470)

- The suite on a copy (`git archive 273ac0e`; the builder's brief's line): rc 0, 305 passed.
- The new mutations run alone (guard-measure's `mutate.py`, `tests/test_pi_role.py tests/test_pi_piece.py`): baseline
  passed. p37 (the mkdir taken out) RED, "FileNotFoundError". p38 (`pi = set()`) RED, "now send it to ex-architect's
  session as well". The old text of each of the 38 rows occurs once in the tree.
- **HIGH 1, the case on a copy** (the same probe, the real pi 1.8.0, the folder and its parent missing and never made):
  the presence is written from the start (status busy, in its turn), is idle at its Stop, and is removed at its end
  (2 passed). The mkdir runs before each write, in `present()`, which `session_start` calls first. The request and
  answer files go in the same folder, made by then. Node's own `mkdirSync`: nothing reinvented (R5).
- **LOW 1**: when either end is in `pi_roles()`, the reply says "<role> run by pi: send nothing more - the watch rings
  it into <to>'s session when idle, or starts <to> by it". Between two Claude Code roles it is unchanged. The new test
  covers Claude Code to Claude Code, Claude Code to pi, and pi to Claude Code (p38 RED). The README and the usage say so.
- **NIT 1**: "or starts <to> by it" holds only for a receiver on call: `due()` reads `on_call()` alone. All four of
  Mishmeret's roles are on call today; none of Girsa's are.
- **NOTE 2**: the cross-project branch (`"/"` in `--to`) still tells a pi sender "now send it to X's session as
  well". There is no case on the record: Girsa's Board holds 8 messages from Mishmeret's roles (6 from
  mishmeret-operator, 2 from mishmeret-builder), none from a pi role.
- **NOTE 3**: a presence write that fails for another cause (permissions, a file at the folder's path) is still
  silent (`catch {}`). The architect's #59 asked for it to be said in the session. No such cause is on the record.
- NOTE 1 of the case, left as built, is the builder's to take or leave.
- Since e52f470, main has moved by this role's notes alone (`git diff --stat e52f470 main`: its log and state). The
  landing rebases it.

**Verdict: VERIFIED, LANDED-READY**, with NIT 1 and NOTE 2-3. The live case's steps left go on, since the folder now
exists on the live project.

## The live case's end: the watch's finish and `--next` (2026-12-07)

Read only, by this role's watcher (each 30 s: the presence, the watch's next.log, the Board's session rows).

- The watch rang the architect for #63 at 12:31:11 (its ring row). Its last turn ran from 12:48:07 to 12:48:26 (the
  presence's busy, then idleSince); next.log's 12:48:21 line is the operator's ring, not the architect's.
- 14:03:18, next.log: "mishmeret-architect: the watch: its finish typed (idle 74 min)". The limit on its start row is
  4,450 s, and 12:48:26 to 14:03:18 is 74 min 52 s, so the finish came on the watch's first pass past the limit.
- 14:05:10: the architect's own finish wrote its landing row from the pi session (01a24fc1).
- 14:05:28, next.log: "mishmeret-architect: cleared and exited - not started again (its sentence asked for that)".
  The Board's end row: reason "quit", said "exit". The presence file is gone, and the folder holds nothing (no request
  or answer left).
- The page (`/api/board`, 14:07): the architect shown "landed", "Finished 14:05", from that landing row.
  `role_sessions.py --runner mishmeret-architect` (#29 A's build, read-only) gives "absent".

**The live case passes** on every step but one: a night run closing a live pi session. That needs the architect
running at a night run, which did not occur today; it is tested behind stubs (test_the_night_run_closes_a_pi_role_
through_its_extension). The pin move to b7dd451 (V49, READY TO LAND after the case) may land.
