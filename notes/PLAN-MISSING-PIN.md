# Plan: a project's clone on a machine with no pin can still be read (M1-1, Board #153 A)

mishmeret-operator's #2012 is its brief; the audit's M1, Should 1 (notes/design/audit-2026-12-20.md).

## The case

A project's hooks run Mishmeret from a pinned commit's worktree. In a clone on a machine where that worktree was never
made - a cloud session, a new computer - the project's shim, written from mishmeret/project_shim.py, refuses every tool
call, reads too. Mishmeret's own shim has let reads through since Board #52 A; the projects' never got the rule.

- ON THE RECORD: the reviewer's report of 2026-12-22 (#2012), a cloud session on the first project, no role, a task
  that only reads: 11 of 11 calls refused. The audit's round of 2026-12-20 measured the second project's shim: a Read
  of its own README.md, rc 2; each of its cloud sessions had to be given the pins first.
- REPRODUCED (scratch, 2026-12-23): the shipped shim and the first project's own, each in a placeholder clone, with the
  checkout missing and with the checkout there and no pin: Read, Grep, Glob and ToolSearch, rc 2 in all 16.

## The design

1. ONE BLOCK in mishmeret/project_shim.py, above `stand_in`: `READS`, `_inside`, `_reads_pass`, `_without_guard`. The
   rule is Mishmeret's own shim's: with no guard to run, Read, Grep, Glob and ToolSearch pass, only inside this clone,
   and only while no `guard.sensitive_paths` entry lies inside it. Every other tool is refused. It cannot be a module
   of Mishmeret's: where it is needed there is no Mishmeret.
2. ONE CALL, `_without_guard(old, module, e)`, in `stand_in` under its `except Missing`. Both ways a pin is missing
   raise Missing, so both are covered. It acts for the module role_guard alone: the ref hook, whose input is git's,
   still refuses.
3. A FAULT REFUSES: input that is no JSON, an argument of the wrong kind, an unreadable config. Inside `except Missing`
   an uncaught one would exit 1, which Claude Code lets through.
4. THE MESSAGE, for a machine that is not the reviewer's: what still passes and that a session which only reads can go
   on, then how to set the machine up "from a terminal on this machine", not "in your own terminal".
5. A SHIM THAT DIFFERS (the first project's: its retired variable names) takes the block by three steps, said in the
   block's own comment and in the landing's message: `import glob`, the block, the call. The prototype adds it so.
   A shim that is the shipped one is copied over.

NOT HERE
- No visitor mode for a project: a clone of one with no pin stays guarded, as the audit advised.
- Mishmeret's own shim is not changed: the operator's lane, and it has the rule. FOUND in it: a Read whose `file_path`
  is no string exits 1, so it passes; only a read can reach that line, and the tool then refuses it itself.
- setup_project.py is not changed: it keeps a shim that differs and says so, and writes no agents.sh until the shim is
  the shipped one, as today; one already there stays.

COST, NAMED: a session with a role whose pin is missing can read its clone. Nothing it could not read with the guard: a
test holds the rule to the guard one way, as for Mishmeret's own.

## The prototype

On scratch, about 60 lines; 15 calls through the guard's hook, old and new, in both shims and both cases:
- Read, Grep and Glob inside the clone, and ToolSearch: rc 2 before, 0 after.
- Read of a file outside, Grep and Glob climbing out by `..`, Bash, Write, Edit, WebFetch, Task: rc 2, before and
  after.
- `file_path` a number, `tool_input` a string, input that is no JSON: rc 2, before and after. The ref hook: rc 2.

No rule 45: role_guard.py does not change, and where the pin is there the new code is not reached.

## Files

- mishmeret/project_shim.py
- tests/test_project_shim.py: each call above in both cases, on the shipped shim and on one that differs, made in the
  test by the three steps
- tests/test_visitor.py: its one-way test run on both shims
- notes/missing-pin/mutations.json, .claude/skills/mutation-drill/manifest.json
- docs/REFERENCE.md, How a project uses it: its "A missing pin" is true of Mishmeret's own clone alone today

## Question for the verifier

A session with a role passes too: is one that lost its pin better stopped whole, so that the fault is seen? I let it
read: the first Bash or Write says it, and Mishmeret's own shim does the same.
