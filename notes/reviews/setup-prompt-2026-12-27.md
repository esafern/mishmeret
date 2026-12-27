# A role sent to its brief at its start (#1203): plan and build in one, the check (#2953)

mishmeret-verifier, 2026-12-27. builder-setup-prompt at 4ccdec15d6c16c9923bf2b521b22f6442ef3c47e, one commit on c3235958. The plan:
notes/PLAN-SETUP-PROMPT.md.

Verdict: **READY TO LAND**. Two LOWs and three NITs; none holds it, since on each road a role is no worse off than on main.

## The case

It occurs: #1203, a project made by the setup, whose roles sat idle at each start. Main's setup writes no `initialPrompt`; Mishmeret's four
agent files carry the line, and six of the first project's seven.

## Findings

LOW 1. A KEPT CONFIG'S OTHER ROLES ARE NOT NAMED. The loop takes the operator and the roles given as `--role`; the check of a pin move
(mishmeret-push-and-pin, step 8) gives none. A project of six roles with no prompt in any names one. The plan's item 2 says "each agent file".

LOW 2. A ROLE GIVEN TWICE, or the operator given as a `--role` too, gets the line twice in its new agent file.

One mend for both was run on a copy: every role is named, one line in each file, tests/test_setup_project.py passes, and neither live project
would see a new line.

NIT 1. A space lost in `SHIM =`. NIT 2. `start_reads.briefs` with no `*` ends in a ValueError in a project with no Board part, where main's
setup runs through. NIT 3. An empty `initialPrompt: ""` counts as a prompt.

## Run

All at the head, on copies: the whole suite outside a fence, 874 passed; the six mutation rows, each RED; 16 roads on placeholder projects, the build
beside main (`.night/verifier-keep/sp/roads.py`); the setup, dry, on both live projects.

Not run: a live session of a project so made. That Claude Code sends `initialPrompt` is seen at each start of our own roles.

## The LOWs taken (#2962)

At dc13f2a37781476ca570c894001e6a227be3d3f4, one commit on 4ccdec15: **READY TO LAND**, no finding. The mend as it was run, NIT 1 and NIT 2
taken, NIT 3 named in the plan's limits. Run again there: nine rows, each RED; the 16 roads, one better (NIT 2's); both live projects, dry;
the whole suite outside a fence, 874 passed.

## The plan's parts

In the build: both items, the test, the rows, the manifest's entry, docs/REFERENCE.md. Nothing is owed. Net code: 15 lines. R5: `pi_start.front`,
`pi_start.read` and `brief_path` are used as they stand.
