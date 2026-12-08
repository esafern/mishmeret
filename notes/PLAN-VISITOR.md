# Plan: a visitor mode - a fresh clone explored with Claude Code (message #83)

mishmeret-operator's message #83, the reviewer's request in the operator's pane (2026-12-07), its case and asks in
`notes/GAP-FRESH-CLONE-2026-12-07.md`: "how can we package this so it can be explored with c-c turnkey? ... for simply
exploring how it works against itself - can we set it up so someone can just jump right in with claude code being told
directly to start in tutorial mode, explaining what mishmeret is, how it works and suggest how to explore it, see it
run". Its turn, the reviewer's "After #81": after Girsa's --help fix (and #86, the operator's), before ~/Downloads
(#66). Reviewed by mishmeret-architect (message #85: notes/design/visitor-2026-12-07.md, its conditions 1-10 taken
whole below) and mishmeret-verifier before it is built.

## The case

Measured on a clone of this repository in the session's scratch folder (`git clone ~/work/mishmeret`, pin 6db90fa),
its PreToolUse hook run with a placeholder Read of README.md as the hook's input:
- The clone anywhere, no checkout at the default place (MISHMERET_DIR a folder that does not exist): rc 2, "Mishmeret
  is not at <folder>: in your own terminal, clone ... there, or set MISHMERET_DIR to its checkout." Every tool call is
  refused.
- The clone as its own checkout (as at ~/work/mishmeret on a visitor's machine): rc 2, "Mishmeret's pinned commit
  6db90fa... has no worktree at <clone>/.pins/6db90fa...: in your own terminal, run git -C ... fetch ...".
- The architect's own clone gives the same two (rc 2), and SessionStart's board_hook rc 1 on each.
- This machine: ~/work/mishmeret/.pins holds 312 entries.
- Who is who: a session started as a role (`claude --agent ROLE`) carries it as `agent_type` in its hooks' input,
  SessionStart's too (the architect: board_hook takes a start row's role from `agent_type` alone, board_hook.py:75;
  the Board holds 21 such start rows of mishmeret-builder - V82 NIT 1's count, the architect's query giving 39 with
  18 of the verifier's that name the builder). A subagent carries its own `agent_type` and an `agent_id`;
  in a role's session the role is in `CLAUDE_CODE_AGENT` in the hook's environment, the subagent's too; pi sets
  `MISHMERET_ROLE` and `CLAUDE_CODE_AGENT` (both "" with no `--role`) (notes/PLAN-SUBAGENT-ROLE.md:39-45, Claude Code
  2.1.322; pi_guard.ts:126, :163).
- Which shim: `.claude/mishmeret_shim.py` is this repository's own. setup_project.py writes a project's shim from
  `mishmeret/project_shim.py`, so a change to the first reaches no other project.
- No root CLAUDE.md; the README's "Getting started" (README.md:140) is setup_project.py for one's own project.

## What changes

1. THE VISITOR, IN THE SHIM (`.claude/mishmeret_shim.py`), in one function of its own called from stand_in's Missing
   branch, so tree(), _prepare() and _fail() stay line for line project_shim.py's. A session is a visitor when BOTH
   (condition 1):
   - there is no `.pins/` at the shim's checkout, read as tree() reads it (MISHMERET_DIR, else `~/work/mishmeret`; a
     missing checkout counts as no `.pins/`);
   - there is no role signal: no `agent_type` in an input without an `agent_id`, and neither `MISHMERET_ROLE` nor
     `CLAUDE_CODE_AGENT` non-empty in the hook's environment. A role signal from any source keeps the guard.

   The hook's input is read from stdin only when stdin is not a terminal (V82 NOTE 2): a listed hook run by hand in a
   fresh clone (`.claude/hooks/role_guard.py --tools`) says its Missing sentence, rc 2, as today, and never waits.

   Only the Claude Code hooks may take the visitor path (condition 2): one list in the shim - the hooks
   `.claude/settings.json` names (role_guard, board_hook, finish_hook) and the status line; a test checks it against
   settings.json. The ref hook is never on it (its input, git's ref lines, carries no role: with `.pins/` gone it
   would let every ref move through). A visitor's:
   - SessionStart prints the hook's JSON with `additionalContext`, worded by `source`: on `startup`, "A fresh clone of
     Mishmeret, with no Mishmeret set up on this machine: its hooks step aside (visitor mode). Start in tutorial
     mode: read TUTORIAL.md and follow it."; on resume, clear and compact, that this is visitor mode and where the
     tutorial is (the architect's note: a compaction must not restart it);
   - every other listed hook and the status line: exit 0, saying nothing.

   Otherwise, as today: a role with no pin, or a machine with `.pins/` and this pin missing, fails closed (rc 2 for the
   guard). A command's Missing sentence gains one line: "Exploring a fresh clone? See TUTORIAL.md."
2. TUTORIAL.md, at the root (a root CLAUDE.md would reach every role; this file is read only when told to): Claude
   Code's script for the tutorial - what Mishmeret is and is not (from the README's head), how it works (the roles,
   the guard, the landing, the Board, the pin), ways to explore (the README's map, the code by question, the suite),
   "see it run" (item 3), one's own project (item 4), and what visitor mode leaves off: nothing of Mishmeret runs in
   the clone's sessions; Claude Code's own permission prompts still apply.
3. "SEE IT RUN", `python3 mishmeret/demo.py` (beside setup_project.py, run by path, importing its siblings from its
   own folder): no model, no tmux, no network but localhost. In a new temporary folder:
   - nothing at import; the modules it shows imported only after its project's config is set (condition 6);
   - nothing written outside the folder (condition 7): no `.pins/` in the visitor's checkout, no Board under `~/work`,
     no worktree recorded in the clone's `.git`. Its own checkout and pin live inside the folder (MISHMERET_DIR),
     built as test_ref_hook.py:27-28 builds one;
   - the throwaway project written by setup_project.py (`--write`), the one writer of a project's guard files; the
     demo adds the Board and landing parts to the config it wrote, read by config.py; no third project template
     (condition 8).

   Each step said as it runs:
   - the guard as a session meets it (condition 9): the project's `.claude/hooks/role_guard.py` run with the hook's
     JSON on stdin as the builder, its exit status and words shown - `git status` let through; `git push origin
     main`, an Edit in the main tree and `git commit --no-verify` refused;
   - a landing: a change committed in the worktree through land.py, landed through the gate, main moved. land.py's
     gate runs `python -m pytest` (land.py:147), and a visitor's python3 may have none (V82 MEDIUM 1: Homebrew's and
     /usr/bin's here have none; the repository names no requirements). So the demo looks for pytest first
     (`importlib.util.find_spec`); without it, it says so and the line to install it (`python3 -m pip install
     pytest`), skips the landing, and goes on to the Board. The tutorial names pytest before the demo;
   - the Board: board_server on a free port, a question asked and its row shown; the URL printed, open until Enter
     (`--no-wait` ends at once, for the test).

   The folder is removed at its end, or kept with `--keep`. Starting a real role is not in it: the tutorial says what
   it costs (a model session) and points to agents.sh.
4. ONE'S OWN PROJECT: setup_project.py already writes nothing without `--write`. The tutorial walks it: a dry run,
   reading what it would write, the `--write` run, then the git steps it prints, one at a time. Before its first git
   step it says (condition 10) that the pin step makes `<checkout>/.pins/<sha>` (setup_project.py:213-216), which ends
   visitor mode for a clone at that checkout - its sessions fail closed until the clone's own pin is made, then meet
   the guard as no role - and that the checkout must be at `~/work/mishmeret` or MISHMERET_DIR. No new code.
5. README's first lines: "Explore it: clone, `cd mishmeret`, `claude` - the first session starts a tutorial (hooks step
   aside on a machine with no Mishmeret set up)." "Getting started" keeps one's own project.
6. Tests (tests/test_visitor.py), each red with its rule taken out:
   - a visitor's hooks step aside (no `.pins/`, no role signal): the guard rc 0; SessionStart's context names
     TUTORIAL.md, by `source`;
   - a visitor's subagent (`agent_type` "Explore", an `agent_id`, no role in the environment) steps aside;
   - a role with no `.pins/` refused (rc 2); a role's subagent (the same, `CLAUDE_CODE_AGENT` set) refused; a pi role
     (`agent_type` and `MISHMERET_ROLE` set) refused;
   - no role, `.pins/` present, the pin missing: refused (rc 2);
   - the ref hook through this shim with no `.pins/`: refuses;
   - the shim's hook list matches settings.json's hooks and status line;
   - demo.py with `--no-wait` runs to its end, rc 0, each step's line said, the checkout and HOME unchanged after it;
     demo.py imported does nothing (test_config.py:401-413's import of every module still passes);
   - demo.py with pytest not found (its finder patched, in-process) skips the landing, names the install line, rc 0;
   - a listed hook in a fresh clone with stdin a terminal does not wait (a pty): the Missing sentence, rc 2.
7. THE LIVE CHECK, once (condition 4), as PLAN-EVERY-TOOL.md's (`claude -p --model haiku`), in a fresh clone with
   MISHMERET_DIR at an empty folder: the SessionStart text reaches the model; a Read passes, and a subagent's Read;
   `claude --agent mishmeret-builder` in the same clone is refused with the missing pin's sentence. It re-measures on
   today's version the inputs and environments item 1 rests on (last measured on 2.1.322). Run from a role's shell,
   a `claude -p` child may inherit CLAUDE_CODE_AGENT (V82 NOTE 1): the visitor half runs under `env -u
   CLAUDE_CODE_AGENT -u MISHMERET_ROLE`, and each half's environment is recorded.

## Costs

- Two ways a session with no role becomes a visitor on a machine set up for Mishmeret: `.pins/` deleted, or
  MISHMERET_DIR set to a folder without one (condition 5). Each is loud - every role's next call fails closed, of every
  project pinned here - and each sits beside a door already open: a role's `cd /tmp && claude -p "..."` runs with no
  project hook (the architect, probed).
- Nothing of Mishmeret runs in a visitor's sessions; the tutorial says so.

## Not in this piece

- Starting a real role in the demo; packaging (pip, brew); Windows and Linux (unmeasured, as before).
- Girsa's shim and its own clone; `mishmeret/project_shim.py` unchanged (Q4: no case for another project).
- The architect's found gaps, for the guard's own plan or the reviewer: a role's `claude -p` in a folder with no
  project settings; `rm -rf ~/work/mishmeret/.pins` passes for every role; `git -C ~/work/mishmeret worktree remove
  --force <a pin>` passes for mishmeret-builder.

## Files

- .claude/mishmeret_shim.py; TUTORIAL.md (new); mishmeret/demo.py (new); README.md
- tests/test_visitor.py (new)
- notes/PLAN-VISITOR.md, notes/LOG.md

## As built

Commits 2a3cfbd and 97a10bb on `builder-visitor`. Suite 342 passed; tests/test_visitor.py 6 tests.

- THE SHIM: `_visitor(old)` and VISITOR_HOOKS, called from stand_in's Missing branch alone; tree(), _prepare() and
  _fail() unchanged. The tutorial's line is added to every Missing sentence stand_in and `--sh` say - hooks' too, not a
  command's alone: a role meeting it in a fresh clone reads where the tutorial is.
- THE DEMO runs land.py and board.py from the checkout's own `mishmeret/`, MISHMERET_CONFIG set to the project's, not
  through project shims (setup_project.py writes none for them). Its pin is a link to the checkout's `mishmeret/`, so
  it shows the working tree, not a commit. It needs a git clone (setup_project.py reads the checkout's HEAD and
  origin). Its child processes run with HOME, TMPDIR and the Board inside its folder; `board.py send` runs `claude
  agents` (the live reader), which writes into that HOME. Its roles are drawn (the Board part needs it), with no tmux
  pane.
- FOUND BY THE DEMO, fixed: `role_sessions.presence_dir` read `state_dir` by `cfg.get()`, which raises for an absent
  part's field (config.Config) - `board.py send` crashed on a project with a Board and no sessions part. Now `in`.
- V83 LOW 1 taken: the install line is a venv outside the clone, the demo then run with its Python.
- The lane check's scan refused the demo's first commit address (an `.invalid` domain): the suite's own placeholder
  address now.
- MUTATIONS (notes/visitor/mutations.json, v1-v14): guard-measure's mutate.py copies `mishmeret/`, `tests/` and
  `.claude/skills/` alone, and these tests run the `.claude/` shim and hooks and the demo needs a git clone - so each row
  ran on a fresh `git clone` of the branch (a runner in the scratch folder, mutclone.py, the same RED rule). First run:
  v1 GREEN - the ref test's input is not JSON, so it refused without the list; empty stdin reads as `{}`, where the
  list decides: that case added (97a10bb). Then v1-v14 each RED.
- THE LIVE CHECK (item 7), Claude Code 2.1.339, a fresh clone of 97a10bb in the scratch folder, MISHMERET_DIR an empty
  folder, `env -i` with HOME, PATH, USER, TERM, the API key and MISHMERET_DIR alone (the role's shell carries
  CLAUDE_CODE_AGENT and the session's own CLAUDE_CODE_* variables) - the same environment both halves:
  - `claude -p --model haiku`: the SessionStart text reached the model word for word; a Read of README.md passed; an
    Explore subagent's Read of TUTORIAL.md passed.
  - `claude -p --agent mishmeret-builder --model haiku`: the Read refused, "Mishmeret's pinned commit ... has no
    worktree at <empty>/.pins/...", the tutorial's line after it; SessionEnd's board_hook failed the same way.
- THE ROUND ON V84 (VERIFIED, LANDED-READY with LOW 1, NIT 1, NIT 2), all taken, 93e8d78:
  - LOW 1: finish_hook.history_file (a history URL dropped the connection on the demo's project), role_usage.pi_dir
    and pi_start.parts' agent file and state_dir read a sessions-part field by get(), which raises where each
    docstring says None - presence_dir's bug. Each `in`, an empty value still None. role_usage.project_dir left as it
    is: with no sessions part it needs the transcripts folder and says the part's sentence. A test on a project with a
    Board part alone; v14 rewritten, v15-v18 added; v1-v18 each RED on fresh clones. Suite 343.
  - NIT 1: PYTHONDONTWRITEBYTECODE in the demo's children - a demo from a fresh clone leaves `git status --ignored`
    empty, HOME and TMPDIR empty.
  - NIT 2: the tutorial says what `role_guard.py --tools` reports.
