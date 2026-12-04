# Plan: `uv` Support in Mishmeret (Claude Code + `pi`)

## The case

Projects managed by Mishmeret that use `uv` (such as Girsa, with `pyproject.toml`, `uv.lock`, and a repo-local `venv/`) hit three harness gaps today:

1. **`role_guard.py` has zero awareness of `uv`:** `uv run pytest | tail` bypasses `piped_check_refusal` / `check_status_refusal`, mutating `uv` commands (`uv sync`, `uv add`, `uv lock`, bare `uv run`) bypass main-tree / foreign-repo / worktree write guards, and `uvx` / `uv run --with` bypass `uv.lock`.
2. **`UV_PROJECT_ENVIRONMENT` does not reach Claude Code or `pi`:** `.envrc` is ignored by non-interactive subshells and `pi` ignores `.claude/settings.json`'s `"env"` block, so worktrees without a manual `.venv -> venv` symlink silently create duplicate `.venv/` directories.
3. **`land.py` does not gate lockfile drift or warn on stale `venv/`s:** `_frozen_gate` runs with the worktree's `sys.executable`, so a dependency landing can pass while leaving `uv.lock` out of date or leaving `main`'s and other worktrees' `venv/` stale.

Mishmeret itself stays stdlib-only (no `pyproject.toml` or `uv.lock` needed).

## The change

### 1. Guard `uv` in `mishmeret/role_guard.py` (covers both Claude Code and `pi`)

Because `mishmeret/pi_guard.ts` forwards every `bash`, `write`, and `edit` call to `python3 <project>/.claude/hooks/role_guard.py`, both runners inherit these rules automatically.

1. **Add `uv` and `uvx` to `NAMES` (`mishmeret/role_guard.py:86`)** so quoted or escaped invocations (`\uv`, `"uv"`) are unmasked in command position just like `git`.
2. **Unwrap `uv run` in `_check_in()` (`mishmeret/role_guard.py:1671–1684`):**
   - When `prog == "uv"` and the first non-flag subcommand is `"run"`, skip `uv run`'s own flags (including valued flags such as `--python`, `--directory`, `--with`, `--project`, `--env-file`) and inspect the wrapped program as `words[0]`.
   - Ensures `uv run pytest ... | tail -5` and `uv run pytest ...; git commit` are caught by `piped_check_refusal` and `check_status_refusal`.
3. **Add `uv_refusal(role, command, cwd, ...)` and call it in `check()` (`mishmeret/role_guard.py:1945`):**
   - **Block across agent roles:** `uvx`, `uv tool run`, `uv tool install`, and `uv run --with ...` (prevents fetching and executing unreviewed PyPI packages outside `uv.lock`).
   - **Block in main tree, pins, foreign repos, and other roles' worktrees:** `uv add`, `uv remove`, `uv lock`, `uv sync`, `uv pip`, and bare `uv run` unless both `--frozen` and `--no-sync` are passed (or `--offline --no-sync`).
   - **Allow everywhere:** read-only `uv` commands (`uv --version`, `uv lock --check`, `uv tree`, `uv pip list`).
   - **Allow in own worktree:** roles with write access running `uv add`, `uv remove`, `uv lock`, or `uv sync` inside their own worktree.

### 2. Propagate relative `UV_PROJECT_ENVIRONMENT` to both Claude Code and `pi`

1. **Export relative venv folder in `mishmeret/config.py` (`shell()`, lines 415–430):**
   Derive a relative environment directory from the raw `"python"` config field (e.g., `"venv/bin/python"` -> `"venv"`, `"venv/Scripts/python.exe"` -> `"venv"`, empty when `"python"` is absent or absolute):
   ```python
   raw_py = cfg.get("python", "")
   uv_env = (
       raw_py.split("/", 1)[0]
       if raw_py and not os.path.isabs(raw_py) and ("/bin/" in raw_py or "/Scripts/" in raw_py)
       else ""
   )
   pairs.append(("MM_UV_ENV", uv_env))
   ```
   **Critical constraint:** Always pass the **relative** name (`venv`), never `MM_PYTHON`'s expanded absolute path. An absolute path would point every worktree back at the main clone's `venv/`, breaking worktree isolation.

2. **Inject it in `mishmeret/agents.sh` (`CLEAN`, line 81):**
   ```bash
   CLEAN="env -u MISHMERET_CONFIG -u MISHMERET_CONFIG_BY_SHIM${MM_UV_ENV:+ UV_PROJECT_ENVIRONMENT=$MM_UV_ENV}"
   ```
   Both `pi_line()` (`agents.sh:46`) and `start_role()`'s `claude` commands (`agents.sh:95, 102`) prefix with `$CLEAN`.

3. **Required fallback in `mishmeret/pi_guard.ts` (for standalone `pi` sessions):**
   Because `pi` ignores `.claude/settings.json`'s `"env"` block, read the relative venv name from `MISHMERET_CONFIG` / `.mishmeret/config.json` / `.claude/mishmeret.json` once at extension load time and inject `UV_PROJECT_ENVIRONMENT` inside `createBashTool(PROJECT, { spawnHook })` whenever unset in `env`:
   ```ts
   import { readFileSync } from "node:fs";
   import { spawnSync } from "node:child_process";
   import { isAbsolute, join, resolve } from "node:path";
   import { createBashTool } from "@earendil-works/pi-coding-agent";
   ```
   ```ts
   function uvEnv(project: string): string {
     const candidates = [
       process.env.MISHMERET_CONFIG,
       join(project, ".mishmeret", "config.json"),
       join(project, ".claude", "mishmeret.json"),
     ].filter(Boolean) as string[];
     for (const cfgPath of candidates) {
       try {
         const py = JSON.parse(readFileSync(cfgPath, "utf-8"))?.python;
         if (typeof py === "string" && py && !isAbsolute(py) && (py.includes("/bin/") || py.includes("/Scripts/"))) {
           return py.split("/")[0];
         }
         return "";
       } catch {
         // Try next config path
       }
     }
     return "";
   }
   ```
   ```ts
   const UV_ENV = uvEnv(PROJECT);
   const bash = createBashTool(PROJECT, {
     spawnHook: ({ command, cwd, env }: any) => ({
       command,
       cwd,
       env: {
         ...env,
         ...(UV_ENV && !env?.UV_PROJECT_ENVIRONMENT ? { UV_PROJECT_ENVIRONMENT: UV_ENV } : {}),
         MISHMERET_ROLE: role(),
         CLAUDE_CODE_AGENT: role(),
       },
     }),
   });
   ```
   *(Coordinate with `notes/PLAN-PI-FIRST-CLASS.md` Phase A if bundling `pi_guard.ts` hook parity into the same branch to avoid double-pinning.)*

### 3. Add lockfile gate and stale-`venv` notice in `mishmeret/land.py`

1. **Before `git merge --ff-only` in `_landing()` (`mishmeret/land.py:447`):**
   If `pyproject.toml` or `uv.lock` is in `git diff --name-only tip HEAD` and `shutil.which("uv")` is present, run `uv lock --check` in `where.top` and refuse with an actionable error on non-zero exit.
2. **After landing (`mishmeret/land.py:463`, right after the `the servers load:` line):**
   If `{"pyproject.toml", "uv.lock"} & changed`, print:
   `  dependencies changed: run \`uv sync --locked\` in main and active worktrees`

## Files

- `mishmeret/role_guard.py` (`NAMES`, `_check_in()`, `uv_refusal()`, `check()`)
- `mishmeret/config.py` (`shell()` -> `MM_UV_ENV`)
- `mishmeret/agents.sh` (`CLEAN`)
- `mishmeret/pi_guard.ts` (`uvEnv()` + `spawnHook`)
- `mishmeret/land.py` (`_landing()` lockfile gate + post-land notice)
- `tests/` (unit tests below)

## Tests & Release

1. Add tests covering:
   - `uv run pytest | tail` refused by `piped_check_refusal` and `check_status_refusal`
   - `uv sync`, `uv add`, `uv lock`, and bare `uv run` refused in main tree, pins, foreign repos, and other roles' worktrees; `uv run --frozen --no-sync` and `uv lock --check` allowed
   - `uvx`, `uv tool run`, and `uv run --with` refused
   - `config.py --shell` emitting relative `MM_UV_ENV=venv` when `"python"` is relative and `MM_UV_ENV=''` when absent
   - `land.py` refusing drifted `pyproject.toml` / `uv.lock` and printing the `uv sync --locked` notice on landing
2. Run `pytest tests/ -q`, land to `main`, record `NEW_SHA`, create `.pins/$NEW_SHA`, and self-bump `"mishmeret_commit"` in `.claude/mishmeret.json`.
