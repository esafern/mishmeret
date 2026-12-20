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

THE VERIFIER'S MEASURE (#1621; notes/reviews/m2-2-fail-closed-plan-2026-12-21.md): the seven cases again, the same;
and four of its own - a hook file with conflict markers runs the call without the key and is blocked with it; an
unknown key ("onFoo") on the entry is ignored; and `"onFailure": "block"` on the MATCHER entry, beside "matcher",
with `exit 1`, RAN the call: the key works only in the command's own entry. ON THE RECORD: one real failure, Girsa's
girsa-builder on 2026-12-17, the hook timed out at 15,016 ms and the call ran - before #104's deadline (334ce73); none
since in any transcript on this machine. The prototype and its outputs are kept in notes/m2-2/ (NOTE 2).

## The design

1. `setup_project.HOOK`, the role_guard entry setup writes, gains `"onFailure": "block"` in its COMMAND's entry,
   `HOOK["hooks"][0]` beside its `timeout` - never on the matcher entry, where it does nothing (the verifier's LOW 1).
2. Setup's check of a project's own role_guard entry: ONE READER of its command entries (NIT 1) - `short_hooks`
   becomes `weak_hooks(settings)`, each role_guard command entry with what it lacks: a timeout under the deadline and
   3 s, and `onFailure` other than `"block"` in that same entry (absent, another value, or the key only on the matcher
   entry: each said). Said - "a call the guard cannot judge (a fault in its shim or file, no python3, past the entry's
   timeout) runs unjudged - give its command entry \"onFailure\": \"block\"" - and kept, never changed, as the
   timeout is. It prints at `files()`, which the push-and-pin skill's step 8 runs at every pin bump without --write.
3. README and docs/REFERENCE.md: the guard's deadline paragraph says that past the hook's 15 s, or on any exit but 0
   and 2, Claude Code blocks the call where the command entry says `"onFailure": "block"` (Claude Code 2.1.295 or
   later, by its documentation; measured on 2.1.353), and runs it where not. ITS COST (the verifier's NOTE 1): with
   the key, a fault in `.claude/mishmeret_shim.py` or `.claude/hooks/role_guard.py` - conflict markers left by a
   stopped rebase (land.py leaves one in the role's worktree) - blocks every tool in that tree, Edit and `git rebase
   --abort` included; the session shows each call blocked with the hook's error, and the reviewer mends it from a
   terminal. Rare: 5 commits on main touch the two files, the last 2026-12-13.

## Not in it

M2-8 (the hook's wait on a killed child, no limit: the Nice) stays its own. A check at each start of the live
settings (a project set up before this) is not added: setup's check is where the timeout's is. An older Claude Code
than 2.1.295 reading the key is not measured (none here): whether it ignores the key or refuses the file is not known.

## After the landing (not the builder's)

1. mishmeret-operator adds `"onFailure": "block"` to the role_guard entry of Mishmeret's own .claude/settings.json
   (its lane), and sees one call refused with a broken hook on scratch, or takes this measure as given.
2. Girsa's: a request to girsa-operator on Girsa's Board, by mishmeret-operator. Norm's (no `projects` entry: no
   channel from here - the operator's log): mishmeret-operator writes the request for the reviewer to relay (the
   verifier's LOW 2). Both entries today: timeout 15, no onFailure.

## The tests

tests/test_setup_project.py: HOOK's command entry carries the key; a project's own entry is said for the key absent,
for `"onFailure": "allow"`, and for the key on the matcher entry only, and not said with it in the command entry; a
PreToolUse entry of another hook lacking it is not said; the project's entry is kept as written; a fresh project's
written settings carry it in the command entry. The mutations, notes/m2-2/mutations.json, red each with its rule
taken out - the review's m1-m5: HOOK without the key; the key moved to the matcher entry; the role_guard condition
dropped; setup adding the key to a project's entry; any `onFailure` value taken as closed - and its entry in the
drill's manifest.

## Files

mishmeret/setup_project.py, tests/test_setup_project.py, README.md, docs/REFERENCE.md, notes/m2-2/mutations.json
(new), notes/m2-2/proto.sh, proto.txt, proto2.txt (new: the prototype, NOTE 2),
.claude/skills/mutation-drill/manifest.json (--because "Board #80 A"), notes/PLAN-M2-2-FAIL-CLOSED.md.
