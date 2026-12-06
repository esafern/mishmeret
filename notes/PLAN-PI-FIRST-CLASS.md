# Plan: `pi` as a First-Class Swap for Claude Code

## The case

`notes/PLAN-PI-ROLE.md` (`7cbe089`) made a `runner: pi` role safe to edit, commit, and land under `role_guard.py`, and `link_skills.py --pi` wired shipped and project skills into `pi_line()`. Everything else in Mishmeret still assumes Claude Code:

1. **Three hooks never fire for `pi`:** `pi_guard.ts` only bridges `tool_call` (`PreToolUse` -> `role_guard.py`). It does not call `draft_check_hook.py` (`PostToolUse`), `board_hook.py` (`SessionStart`, `SessionEnd`, `PostToolUse`), or `finish_hook.py` (`Stop`).
2. **Liveness and pane control are hardcoded to `claude agents` and Claude Code's TUI:**
   - `agents-lib.sh` (`role_info`, `role_state`, `pane_of`) and `role_sessions.py` call `claude agents --json`, which always reports `absent - -` for a `pi` role. That breaks `agents.sh --watch` (on-call idle shutdown, "running elsewhere" checks), duplicate-start prevention, and `agents-morning.sh` (night run).
   - `agents.sh`'s `in_prompt()` scrapes tmux for Claude Code's prompt glyph (`❯\u00a0`) and dim ANSI suggestion (`\x1b[2m`), returning `?` on `pi`'s TUI and refusing to send `/clear`, `/exit`, or `/finish-and-exit`.
   - `agents.sh --next` types Claude Code's `/clear` and `/exit` rather than `pi`'s `/new` / `/quit` (or `ctx.shutdown()`).
   - `agents-morning.sh` runs `claude update` unconditionally.
3. **Slash commands and per-role models:** `pi` does not read `.claude/commands/` (`/finish`, `/finish-and-exit`), and `agents.sh`'s `pi_line()` parses `effort:` (`--thinking`) and `initialPrompt:` from `.claude/agents/<role>.md`, but ignores `model:`.
4. **Transcripts, usage accounting, context limits, and `--resume`:** `config.py` already has `RUNNERS = ("claude", "pi")` and a `transcripts` dict, but still requires `"claude"` to be present (`config.py:246`), and `config.transcripts()`, `role_usage.py`, and `role_sessions.py` only parse Claude Code's JSONL schema. `agents.sh --resume` always starts `pi` fresh.
5. **`UV_PROJECT_ENVIRONMENT`:** `pi` ignores `.claude/settings.json`'s `"env"` block, so standalone `pi` sessions (or panes without `direnv`) will create duplicate `.venv/` directories unless `agents.sh` and `pi_guard.ts` inject the relative venv name (`venv`).

## The change

### Phase A — Full Hook Parity & `uv` Env in `mishmeret/pi_guard.ts` (Extractable `createClaudeBridge` Shape)

Build Phase A around a clean, zero-dependency internal module shape (`createClaudeBridge(opts)`) so `mishmeret/pi_guard.ts` stays a ~15-line config adapter (reading `mishmeret.json` for relative `UV_PROJECT_ENVIRONMENT` and `state_dir`) and the generic bridge can be extracted straight into a standalone public Pi package (`pi-claude-bridge`) later with zero rewrite:

- **Default zero-config behavior:** reads `.claude/settings.json` (`hooks` + `env`) and `.claude/commands/*.md`; accepts programmatic overrides (`roleFlag`, `roleEnv`, `env`, `presenceDir`, `failClosed`, `commandsDir`, `hooks`).
- **Safety invariants:** fail-closed on `PreToolUse` (missing script, crash, or timeout blocks tool call); `spawnHook` injects relative `env` values only when unset; zero network calls or runtime npm dependencies beyond Node 22 built-ins and `@earendil-works/pi-coding-agent`.

Event & hook mapping (one implementation, zero duplicated Python logic):

1. **`UV_PROJECT_ENVIRONMENT` in `spawnHook`:** Read `"python"` from `MISHMERET_CONFIG`, `.mishmeret/config.json`, or `.claude/mishmeret.json` once at load time. When it is a relative venv path (e.g. `venv/bin/python`), inject `UV_PROJECT_ENVIRONMENT=venv` into `createBashTool`'s `spawnHook` whenever unset in `env`.
2. **`tool_result` -> `draft_check_hook.py` and `board_hook.py`:**
   - For `write` and `edit`, invoke `python3 <project>/.claude/hooks/draft_check_hook.py` with `{hook_event_name: "PostToolUse", tool_name, tool_input: {file_path}}`. Surface exit-2 failures or `additionalContext` back to the model.
   - Invoke `python3 <project>/.claude/hooks/board_hook.py` with `{hook_event_name: "PostToolUse", session_id, tool_name, tool_input}` so the Board records `editing` and surfaces `budget_notice`.
3. **`session_start` / `session_shutdown` -> `board_hook.py`:**
   - Emit `{hook_event_name: "SessionStart", session_id, agent_type: role, source: "pi"}` on `session_start`.
   - Emit `{hook_event_name: "SessionEnd", session_id, agent_type: role, transcript_path}` on `session_shutdown`.
4. **`agent_end` -> `finish_hook.py`:**
   - Extract the final assistant text and pass `{hook_event_name: "Stop", last_assistant_message}` to `python3 <project>/.claude/hooks/finish_hook.py`.
   - When `finish_hook.py` triggers a recycle/exit (or on closing sentence), call `ctx.shutdown()` cleanly rather than relying on tmux keystrokes.
5. **Slash commands from `.claude/commands/`:**
   - Register `/finish` and `/finish-and-exit` (or every `.md` in `<project>/.claude/commands/`) via `pi.registerCommand` at extension load time so night-run / watch / human commands work identically in `pi` and Claude Code.

### Phase B — Liveness, Watch & Night-Run Control (`pi_guard.ts`, `agents-lib.sh`, `agents.sh`, `agents-morning.sh`)

1. **Presence file written by `pi_guard.ts`:**
   - Write `<state_dir>/pi-sessions/<role>.json` containing `{role, pid: process.pid, session_id, state: "idle"|"busy", pane: process.env.TMUX_PANE || process.env.WEZTERM_PANE || "", transcript_path, updated}`.
   - Update `state` to `"busy"` on `turn_start`, `"idle"` on `turn_end`/`agent_end`, and remove the file on `session_shutdown`.
2. **Runner-aware `role_info()` in `mishmeret/agents-lib.sh`:**
   - When `is_pi "$1"`, read `<state_dir>/pi-sessions/$1.json`, verify `kill -0 "$pid"`, and return `"$state $sid $pid"` (or `"absent - -"` if stale/dead).
   - `pane_of()`, `agents.sh --watch`, duplicate-start checks, and `agents-morning.sh` immediately work for `pi` roles with no TUI scraping.
3. **Runner-aware `--next` and `agents-morning.sh`:**
   - In `agents.sh --next`, if `is_pi "$role"`, wait for `at_shell` (since `pi_guard.ts` handles shutdown via `ctx.shutdown()`) instead of scraping `❯\u00a0` via `in_prompt()` or typing `/clear` and `/exit`.
   - In `agents-morning.sh`, skip `claude update` if no Claude Code roles are configured (or gate it on `claude` being used by at least one role).

### Phase C — Multi-Runner Transcripts, Usage & `--resume` (`config.py`, `role_usage.py`, `role_sessions.py`, `agents.sh`)

1. **`mishmeret/config.py`:**
   - Relax `transcripts` validation (`config.py:246`) so `"claude"` is only required when at least one role uses `runner: "claude"` (allowing 100%-`pi` projects).
   - Add `config.transcripts(tree, runner="claude")` so callers can resolve either Claude Code's or `pi`'s session directory (`~/.pi/agent/sessions/<encoded-cwd>`).
2. **`mishmeret/role_usage.py`:**
   - Add a `pi` JSONL parser alongside Claude Code's `_parse()`, mapping `pi`'s `session`, `message` (token usage + model), `compaction`, `tool_result` errors, and `session_info` (name/role) into the same internal record shape.
   - `role_usage`, `role_week`, `last_call` (`context`), `said_closing`, `last_words`, `last_work_end`, and `request_means` then work across mixed Claude Code + `pi` teams transparently.
   - Optionally expose a status summary via `ctx.ui.setStatus(...)` in `pi_guard.ts` to replace `statusline.py`.
3. **`mishmeret/role_sessions.py` and `mishmeret/agents.sh --resume`:**
   - Detect each `pi` role's latest session file from `config.transcripts(root, "pi")` and check liveness via `<state_dir>/pi-sessions/<role>.json`.
   - In `agents.sh:start_role()`, support `--resume` for `pi` roles via `pi --session <path> ...`.

### Phase D — Per-Role Model Selection, CLI Script Gating & Rollout

1. **Per-role model/provider in `agents.sh` (`pi_line()`):**
   - Support optional `provider` and `model` fields on a role entry in `config.json` (or map `model:` frontmatter in `.claude/agents/<role>.md`) to `--provider <P> --model <M>` in `pi_line()`.
2. **Generic CLI script & secret-path gating in `mishmeret/role_guard.py` (unblocks zero-MCP operator roles):**
   - `guard.sensitive_paths`: list of paths (expanding `~`) that **no** agent role may access via `Read`, `Write`, `Edit`, `Grep`, `Glob`, or `Bash` command arguments (e.g. local credential files like `~/.claude.json` or `~/.config/<project>/*.json`).
   - `guard.scripts`: map of repo-relative script path -> list of allowed roles (e.g. `{"tools/spaceship_cli.py": ["girsa-operator", "girsa-demo-operator"]}`). Any other role invoking that script in `Bash` gets exit `2`.
   - Lets projects replace Claude-only MCP servers with tiny runner-agnostic CLI scripts without adding an MCP bridge to `pi` or widening token access.
3. **Role swap order (Girsa):**
   - **Swap-ready immediately after Phases A–B:** `girsa-builder`, `girsa-verifier`, `girsa-architect`, `girsa-ui-steward` (zero MCP dependencies; `girsa-ui-steward` already runs Playwright via `Bash`).
   - **Swap-ready after `guard.sensitive_paths` / `guard.scripts` + Girsa's `spaceship-cli-plan.md`:** `girsa-operator` and `girsa-demo-operator`.

## Files

- `mishmeret/pi_guard.ts` (hooks, `UV_PROJECT_ENVIRONMENT` per `notes/PLAN-UV-SUPPORT.md`, presence file, `/finish` commands, `ctx.shutdown()`, `ctx.ui.setStatus`)
- `mishmeret/role_guard.py` (`guard.sensitive_paths`, `guard.scripts`)
- `mishmeret/config.py` (relative `MM_UV_ENV`, multi-runner `transcripts()`)
- `mishmeret/agents-lib.sh`, `mishmeret/agents.sh`, `mishmeret/agents-morning.sh` (runner-aware `role_info`, `--next`, `--resume`, `pi_line` model flags, conditional `claude update`)
- `mishmeret/role_usage.py`, `mishmeret/role_sessions.py` (`pi` JSONL parser and session discovery)
- `tests/test_pi_role.py`, `tests/test_sessions.py`, `tests/test_config.py`, `tests/test_role_usage.py`, `tests/test_role_guard.py`
- `README.md` (update "A role run by pi" parity list)

## Tests

- `pi_guard.ts` under `pi` with fake provider (`tests/test_pi_role.py`):
  - `UV_PROJECT_ENVIRONMENT=venv` injected into bash when unset, preserved when set, omitted when project has no `python` field.
  - `draft_check_hook.py` fires on `write`/`edit` of `draft_*.txt`.
  - `board_hook.py` receives `SessionStart`, `PostToolUse` (`editing`), and `SessionEnd`.
  - `finish_hook.py` fires on `agent_end` with closing sentence.
  - `<state_dir>/pi-sessions/<role>.json` created on start, updated on turn, removed on shutdown.
- `role_guard.py`: `guard.sensitive_paths` denies `Read`/`Grep`/`Glob`/`Bash` across all roles; `guard.scripts` allows listed roles and refuses unlisted roles.
- `agents-lib.sh` / `agents.sh`: `role_info` reads `pi-sessions/<role>.json` and treats dead PIDs as `absent`; `--resume` passes `--session <path>` for `pi` roles.
- `role_usage.py` / `config.py`: `pi`-only config accepted; `pi` JSONL fixture yields accurate token totals, compactions, context size, and closing sentence.
