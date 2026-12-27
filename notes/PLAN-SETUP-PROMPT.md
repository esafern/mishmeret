# Plan: a role of a project made by the setup is sent to its brief at its start

mishmeret-builder, 2026-12-27. One small piece, #1203, its turn set by the operator (#2951). The verifier: READY TO LAND
(#2957), its two LOWs and two of its three NITs taken before the landing.

## The case

`agents.sh` types no opening prompt, by the reviewer's word of 2026-10-25: the agent file's `initialPrompt` sends the
brief's line. `pi_start.py` takes a pi role's first message from the same key. `setup_project.py` writes agent files
without it, so each role that it sets up starts and sits idle until someone types.

On the record: one project was set up this way, and its operator reported it twice on 2026-12-17 (#1203, and again that
afternoon). It has since added the line to its two agent files by hand. Mishmeret's four files and six of the first
project's seven carry it, written by hand too. Every later project would meet it.

THE LINE IN THE TEMPLATE IS NOT ENOUGH. A first run writes no brief: the config has no Board or landing part yet, so the
core is not the project's (PLAN-CORE-GATE.md) and no template is written. A prompt would then send the role to a file
that is not there. A later run writes the template but keeps the agent file, as it keeps every file of the project's.

## What to build

1. Where the role's brief is there, or its template is written in the same run, the agent file written carries
   `initialPrompt`, in the words that Mishmeret's own four use. The brief's path is `start_reads.briefs` for that role.
   A pi role's printed start line then ends with it, through `pi_start.line` as it stands.
2. Each agent file with no `initialPrompt`, written now or kept, is named at the run's end with the line to add, in a dry
   run too: the roles given, and every role of the config that the project keeps, since the check of a pin move gives the
   operator alone. The setup changes no kept file.

## Not built, and why

- The line added to a kept agent file by the setup: "never replaces a project's file" is its promise, and a project may
  leave the prompt out on purpose, as one role of the first project's does.
- A prompt typed by `agents.sh` when the file has none: the reviewer took that out.
- A brief written for a project without the core's parts: PLAN-CORE-GATE.md decided it.

## What it costs

The printed lines: one paragraph and a line for each such role, at each run until the line is added.

## Files

- `mishmeret/setup_project.py`, `tests/test_setup_project.py`, `docs/REFERENCE.md` (the setup's section).
- `notes/setup-prompt/mutations.json`, 9 rows, each RED where its rule is checked; its row in the drill's manifest
  (Board #80 A).

## Its limits

- A brief on disk but not committed is taken as there; a role's worktree made from the commit would lack it.
- An empty prompt, `initialPrompt: ""`, counts as one: a project that wants none can say so, and is not told again.
- Not run: a live session of a project so made. That Claude Code sends `initialPrompt` is seen in Mishmeret's own roles.
