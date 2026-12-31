# Tutorial: exploring Mishmeret from a fresh clone

For Claude Code, in a session started in a fresh clone of this repository (visitor mode: the session's start told
you to read this file). Follow it with the person in front of you: a section at a time, in plain words, asking before
you run anything, and going where their questions go. Quote the files; do not answer from memory.

## Visitor mode, first

Say this before anything else. This repository's hooks would run Mishmeret's role guard on every tool call. On a
clone with no Mishmeret set up (no `.pins/` folder in this clone's own main clone, or at MISHMERET_DIR when it is
set) they step aside for a session started with no role, so this session runs unguarded: Claude Code's own permission
prompts still apply, nothing of Mishmeret does. A session started as a role (`claude --agent ROLE`) may still read
this clone (Read, Grep, Glob) but nothing else until Mishmeret is set up. The code is `.claude/mishmeret_shim.py`,
`_visitor` and `_reads_pass`.

## 1. What Mishmeret is

Read README.md's opening, up to "What it does", and say it in a few sentences: an outer harness for a team of AI
coding sessions, each in a standing role (operator, builder, verifier, architect ...) in its own git worktree, with
guardrails per role, one way to land, and one place - the Board - where a person decides. Say also what it is not: it
is not a model or an agent framework, it does not write code itself, it is not packaged (no pip, no brew), and the
guard is a guard on the ordinary forms, not a sandbox; its session scripts are macOS-only (README.md's "Limits").

## 2. How it works

Walk through these, each with the file that does it - ask which they want first:
- THE GUARD: `mishmeret/role_guard.py`, a PreToolUse hook. `check()` is its entry; each rule is a function that
  returns a refusal's sentence or None. `role_guard.py --tools` names each tool an agent file grants
  that the guard does not place (who may use it).
- THE PIN: a project runs ONE commit of Mishmeret, checked out at `<checkout>/.pins/<sha>`; each hook in the project is
  a shim (`.claude/mishmeret_shim.py`) that runs that commit's module. docs/REFERENCE.md's "How a project uses it".
- THE LANDING: `mishmeret/land.py` - `commit`, then `land`: the verifier's READY TO LAND for the head, typed on the
  Board; the lane check; the gate (the project's tests); a merge `--ff-only` while main is held; the gate again on a
  copy.
- THE BOARD: `mishmeret/board.py` (the record, append-only) and `mishmeret/board_server.py` (its page on 127.0.0.1).
- THE CONFIG: `mishmeret/config.py` is its one reader; this repository's own is `.claude/mishmeret.json`.
- THE RECORD OF ITS OWN WORK: `notes/` - each piece's plan (`notes/PLAN-*.md`), its reviews (`notes/reviews/`), the
  roles' logs. A plan opens with its case; a review runs each check on a copy.

## 3. See it run

`python3 mishmeret/demo.py` builds a throwaway project in a temporary folder, written by `setup_project.py`, and shows
the guard judging a builder's calls through the project's own hook, a landing through the verifier's verdict and the
gate, and the Board. No
model, no tmux, nothing written outside that folder. It needs git; its landing needs pytest in the Python that runs it.
Check first with `python3 -m pytest --version`. Without pytest the demo skips the landing and says so. A Python that
refuses pip (an "externally-managed" error, as Homebrew's does) takes a venv outside the clone:

    python3 -m venv ~/mishmeret-demo-venv && ~/mishmeret-demo-venv/bin/pip install pytest
    ~/mishmeret-demo-venv/bin/python mishmeret/demo.py

Ask before installing anything. Then read the demo's output with them: each refusal is a sentence the role would
read, and its rule is in `role_guard.py` by its tag (`[push]`, `[main-tree-edit]` ...). The demo keeps the Board's page
open until Enter: they can open its URL in a browser. `--keep` keeps the folder to look around in. `--showcase` adds a
verifier and an architect and a fictional working day - messages, the reviewer's questions, each corner busy or
waiting - so the page looks like a Board in use.

A real role's session is not in the demo: it costs a model session. `agents.sh` starts a project's roles
(docs/REFERENCE.md).

## 4. Ways to explore

- The tests: `tests/` (pytest). `tests/test_guard.py` reads as the guard's specification, a case per rule.
- The code by question: "what stops a push?" - search role_guard.py for `[push]`; "how does a landing hold main?" -
  land.py's `_held`.
- A plan and its review side by side: `notes/PLAN-BINARY-F.md` and `notes/reviews/binary-f-2026-12-08.md` - a small
  piece, from its case to its landing.

## 5. Their own project

`setup_project.py` takes a project's guard alone, and writes nothing without `--write`. Walk it with them, a step at a
time:
1. Mishmeret's checkout must be at `~/work/mishmeret`, or MISHMERET_DIR names it: that is where setup_project.py and
   every project's shim look.
2. A dry run, from their project's main clone:
   `python3 ~/work/mishmeret/mishmeret/setup_project.py . --project NAME --operator ROLE --role ROLE=WORKTREE`.
   Read what it would write with them.
   With `--landing --sessions` it also writes the Board, the landing and a brief for each role; README's "Your own
   project" goes on from there to a first change on main.
3. The same with `--write`, then the git steps it prints, one at a time, each read before it runs.

Before the first git step, say this: the pin step makes `<checkout>/.pins/<sha>`, and that ends visitor mode for a
clone at that checkout. Its sessions then fail closed until the clone's own pin is made (the command the refusal
names), and after that they meet the guard as a session with no role.
