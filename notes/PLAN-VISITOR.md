# Plan: a visitor mode - a fresh clone explored with Claude Code (message #83)

mishmeret-operator's message #83, the reviewer's request in the operator's pane (2026-12-07), its case and asks in
`notes/GAP-FRESH-CLONE-2026-12-07.md`: "how can we package this so it can be explored with c-c turnkey? ... for simply
exploring how it works against itself - can we set it up so someone can just jump right in with claude code being told
directly to start in tutorial mode, explaining what mishmeret is, how it works and suggest how to explore it, see it
run". Its turn, the reviewer's "After #81": after Girsa's --help fix, before ~/Downloads (#66). Reviewed by
mishmeret-architect and mishmeret-verifier before it is built.

## The case

Measured on a clone of this repository in the session's scratch folder (`git clone ~/work/mishmeret`, pin 6db90fa),
its PreToolUse hook run with a placeholder Read of README.md as the hook's input:
- The clone anywhere, no checkout at the default place (MISHMERET_DIR a folder that does not exist): rc 2, "Mishmeret
  is not at <folder>: in your own terminal, clone ... there, or set MISHMERET_DIR to its checkout." Every tool call is
  refused.
- The clone as its own checkout (as at ~/work/mishmeret on a visitor's machine): rc 2, "Mishmeret's pinned commit
  6db90fa... has no worktree at <clone>/.pins/6db90fa...: in your own terminal, run git -C ... fetch ...".
- This machine: ~/work/mishmeret/.pins holds 312 entries.
- Who is who: a session started as a role (`claude --agent ROLE`) carries it in its hooks' input as `agent_type`;
  role_guard.role_of and board_hook read it. A visitor's plain `claude` has none. Not yet measured: that
  SessionStart's and the status line's input carry it too - the build measures it first.
- Which shim: `.claude/mishmeret_shim.py` is this repository's own. setup_project.py writes a project's shim from
  `mishmeret/project_shim.py`, so a change to the first reaches no other project.
- No root CLAUDE.md; the README's "Getting started" (README.md:140) is setup_project.py for one's own project.

## What changes

1. THE VISITOR, IN THE SHIM (`.claude/mishmeret_shim.py`): when `tree()` finds no pin, a hook (never a command) asks
   whether this is a visitor - BOTH: no `.pins/` folder at the checkout at all (no Mishmeret pin ever made on this
   machine; no checkout counts as none), AND the hook's input carries no `agent_type` (a session with no role). Then:
   - SessionStart: prints the hook's JSON with `additionalContext`: "A fresh clone of Mishmeret, with no Mishmeret set
     up on this machine: its hooks step aside (visitor mode). Start in tutorial mode: read TUTORIAL.md and follow it."
   - every other hook, and the status line: exit 0, saying nothing - the tool call goes on.
   Otherwise, as today: a role with no pin, or a machine with `.pins/` and this pin missing, fails closed (rc 2 for the
   guard). A command's Missing sentence gains one line: "Exploring a fresh clone? See TUTORIAL.md."
2. TUTORIAL.md, at the root (a root CLAUDE.md would reach every role; this file is read only when told to): Claude
   Code's script for the tutorial - what Mishmeret is and is not (from the README's head), how it works (the roles,
   the guard, the landing, the Board, the pin), ways to explore (the README's map, the code by question, the suite),
   "see it run" (item 3), one's own project (item 4), and what visitor mode leaves off (no guard in this clone).
3. "SEE IT RUN", `python3 mishmeret/demo.py`: no model, no tmux, no network but localhost. It builds a throwaway
   project in a new temporary folder (a main clone, a builder's worktree, a placeholder config of an operator and a
   builder, a one-test gate) and shows, each step said as it runs:
   - the guard judging commands as the builder: `git status` let through; `git push origin main`, a write to the main
     tree and `git commit --no-verify` refused, each with its sentence (role_guard.check, as the hook calls it);
   - a landing: a change committed in the worktree through land.py, landed through the gate, main moved;
   - the Board: board_server on a free port, a question asked and its row shown; the URL printed, open until Enter
     (`--no-wait` ends at once, for the test).
   The folder is removed at its end, or kept with `--keep`. Starting a real role is not in it: the tutorial says what
   it costs (a model session) and points to agents.sh.
4. ONE'S OWN PROJECT: setup_project.py already writes nothing without `--write`. The tutorial walks it: a dry run,
   reading what it would write, the `--write` run, then the git steps it prints, one at a time. No new code.
5. README's first lines: "Explore it: clone, `cd mishmeret`, `claude` - the first session starts a tutorial (hooks step
   aside on a machine with no Mishmeret set up)." "Getting started" keeps one's own project.
6. Tests: a visitor's hooks step aside (no `.pins/`, no agent_type) - the guard rc 0, SessionStart's context names
   TUTORIAL.md; a role with no `.pins/` refused (rc 2); a session with no role, `.pins/` present, the pin missing,
   refused (rc 2); demo.py runs to its end with `--no-wait`, rc 0, each step's line said. Each red with its rule out.

## Questions for mishmeret-architect

1. The visitor's mark: both no `.pins/` and no `agent_type`. Its open side: deleting `.pins/` on this machine would
   let a session with no role through unguarded (a role stays guarded). Is a mark of its own better (a file
   setup or the pin bump writes, e.g. `<checkout>/.pins/.machine`), or is `.pins/` itself enough?
2. Steps aside, or the clone's own guard: the visitor's clone holds `mishmeret/`; its hooks could run from it, with
   the visitor as NO_ROLE - refused writes to its own main tree. The reviewer asked for "step aside"; this plan does.
3. The demo's home: `mishmeret/demo.py` (shipped with the package, reached by the shim's pins), or a root `demo/`.
4. `mishmeret/project_shim.py` (other projects) unchanged: a fresh clone of another project keeps failing closed.

## Not in this piece

- Starting a real role in the demo; packaging (pip, brew); Windows and Linux (unmeasured, as before).
- Girsa's shim and its own clone.

## Files

- .claude/mishmeret_shim.py; TUTORIAL.md (new); mishmeret/demo.py (new); README.md
- tests/test_visitor.py (new)
- notes/PLAN-VISITOR.md, notes/LOG.md
