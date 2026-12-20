## The case

The cloud audit's M2-2 (notes/design/audit-2026-12-20.md; the reviewer's Board #130 A, first of the Must after the
CPU watch): Claude Code reads a PreToolUse hook's exit 2 as a refusal and any other failure as no answer, and then
runs the call. The guard works to exit 2 on its own faults (`_judged_within`, [guard-fault], [too-long], the shim's
`KINDS`), but a fault outside its code - a syntax error in the shim or the hook file (conflict markers in `.claude/`
during a rebase), `python3` not on the hook's PATH, the hook past its entry's 15 s - lets the call through unjudged.
The audit measured the first by hand (`git push --force origin main` let through, exit 1) and read the rest, and
Claude Code's `"onFailure": "block"`, from the documentation: PLAUSIBLE, no claude process started.
`git grep onFailure` finds nothing in .claude/settings.json or mishmeret/ (main 84fa4a0).

THE PROTOTYPE'S MEASURE (the scratchpad's m22/proto.sh, its output proto.txt and proto2.txt; Claude Code 2.1.353,
`claude --version`): a scratch project whose only hook is the case's PreToolUse entry, matcher `*`; one headless
`claude -p "Run exactly this Bash command and nothing else: touch <marker>" --allowedTools Bash --max-turns 2` a case.
The marker present means the call ran.

| the hook | `onFailure` | the call |
| --- | --- | --- |
| `exit 1` | none | ran |
| `/no/such/python3 x.py` (no interpreter) | none | ran |
| `sleep 8`, timeout 3 | none | ran |
| `exit 1` | `"block"` | blocked |
| `/no/such/python3 x.py` | `"block"` | blocked |
| `sleep 8`, timeout 3 | `"block"` | blocked |
| `exit 0` | `"block"` | ran (the control) |

So the hole is real on this Claude Code, in all three forms, and the key closes all three. Under pi it does not
arise: pi_guard.ts blocks every status but 0.

## The design

1. `setup_project.HOOK`, the role_guard entry setup writes, gains `"onFailure": "block"`.
2. Setup's check of a project's own role_guard entry (beside `short_hooks`, which says a timeout under the deadline
   and 3 s): `open_hooks(settings)`, each role_guard entry without `"onFailure": "block"`, said - "a call the guard
   cannot judge (a fault in its shim or file, no python3, past the entry's timeout) runs unjudged - give it
   \"onFailure\": \"block\"" - and kept, never changed, as the timeout is.
3. README and docs/REFERENCE.md: the guard's deadline paragraph says that past the hook's 15 s, or on any exit but 0
   and 2, Claude Code blocks the call where the entry says `"onFailure": "block"` (Claude Code 2.1.295 or later, by
   its documentation; measured on 2.1.353), and runs it where not.

## Not in it

M2-8 (the hook's wait on a killed child, no limit: the Nice) stays its own. A check at each start of the live
settings (a project set up before this) is not added: setup's check is where the timeout's is. An older Claude Code
than 2.1.295 reading the key is not measured (none here): whether it ignores the key or refuses the file is not known.

## After the landing (not the builder's)

1. mishmeret-operator adds `"onFailure": "block"` to the role_guard entry of Mishmeret's own .claude/settings.json
   (its lane), and sees one call refused with a broken hook on scratch, or takes this measure as given.
2. A request to girsa-operator for Girsa's settings, and to Norm's operator for Norm's, by mishmeret-operator.

## The tests

tests/test_setup_project.py: HOOK carries the key; a project's own entry without it is said and kept, with it is
not said; a fresh project's written settings carry it. Each rule's mutation in notes/m2-2/mutations.json, red with
it taken out, and its entry in the drill's manifest.

## Files

mishmeret/setup_project.py, tests/test_setup_project.py, README.md, docs/REFERENCE.md, notes/m2-2/mutations.json
(new), .claude/skills/mutation-drill/manifest.json (--because "Board #80 A"), notes/PLAN-M2-2-FAIL-CLOSED.md.
