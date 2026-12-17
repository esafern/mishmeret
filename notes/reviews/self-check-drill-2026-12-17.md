# Review: guard-measure's self-check in the monthly drill (`operator-measure-drill` f20fca4), 2026-12-17

mishmeret-operator's REQUEST #1300, on Board #107 A and this role's LOW 2 on beabc29 (#1286: the self-check is in no
drill), with #1299's LOW 1 and NIT 1 folded in. Branch `operator-measure-drill`, head
f20fca4486bf9f751b45ca9343a6a8bb14691a56, one commit on main ea67017. Five files: the drill's manifest.json and
SKILL.md, tests/test_mutation_drill.py, guard-measure's rules.py and SKILL.md. Checked once at its head, on copies in
`<scratch>/dr/` (each a `git clone -s` at the head): `gate/`, `frozen/` (the drill's), `mut/` (the mutations) and
`stale/` (the case).

The round before it, 18ee5b8 (#1299), LANDED as checked: a5bc907 on main has its patch-id (`git patch-id --stable`:
ae98a56a).

## The case

At ea67017 the manifest test enumerates `notes/*mutations*` alone, and the manifest has no entry for
`.claude/skills/guard-measure/self-check.json`, the one tracked mutations file outside notes/ (LOW 2's sweep). A row
of it was stale from 6bcddce to beabc29 and no check saw it (notes/reviews/ESCAPES.md, the row of 2026-12-17). The
case occurs.

## The change, read

- The manifest's new entry names a selection, tests/test_guard_measure.py, for each of the six targets the rows name
  (each row names its own file, so `"default": null`); the test holds that: a row with no target reads as None and
  fails it. drill.py runs the rows as any JSON entry's (`rows_of`, `planned`); its `-q -x` is added to the selection.
- The test lists `.claude/skills/*/self-check.json` beside `notes/*mutations*` in its one `git ls-files`. At the head
  that lists 46 files; every tracked file named `*mutations*` or `*self-check*` (`git ls-tree -r`) is among them.
- A stale row in the drill: one whose `old` is not found once is listed APART ("not found once (found N)"), shown
  in the report and in the comparison with the last run, and does not fail the run (drill.py's `bad`).
- LOW 1 (#1299): the false clause is gone; rules.py and SKILL.md name [time-ahead] beside [time-x]. NIT 1: the
  counts carry "the extracts of 2026-12-17".
- No new line over 120 in the five files (each file's count the same at ea67017 and the head).

## The checks

THE SUITE: `land.py gate --tree <scratch>/dr/gate` gave "exit 0: 421 passed, 3 warnings in 323.26s", rc 0.

THE MUTATIONS, each on `mut/`, the manifest test alone
(`tests/test_mutation_drill.py::test_the_manifest_names_every_stored_mutations_file`):
- unmutated: 1 passed.
- The manifest's entry taken out: RED, at the enumeration's assertion, naming the file:
  `AssertionError: {'.claude/skills/guard-measure/self-check.json'}`.
- The test's new pathspec taken out as well: green (1 passed), so the pathspec is what sees the missing entry.

THE DRILL, as the operator ran it (`drill.py <frozen> <runs> <scratch> --workers 3 --only
.claude/skills/guard-measure/self-check.json`, by the config's python): "main f20fca448 ... rows 21: RED 21, GREEN
0, apart 0, EXIT 0, faults 0, timeouts 0", rc 0 - the operator's line.

THE CASE, RUN (`stale/`): RULES's last line rewrapped, the way 6bcddce moved the text the row "rules: every rule the
hook runs" names, and committed in the copy (6771b3e); the drill run again into the same runs folder: "rows 21: RED
20, GREEN 0, apart 1, EXIT 0, faults 0, timeouts 0", the row listed "APART ... rules: every rule the hook runs | not
found once (found 0)", and under "since 2026-12-17 (f20fca448)": "RED -> APART ... rules: every rule the hook runs";
rc 0. The drill now sees the escape's row. See LOW 1 for what its SKILL then says to do with it.

THE OPERATOR'S FOUND (land.py commit keeps the last `--tests`): true. land.py's `main()`, its `commit()` stubbed, on
`commit mishmeret-verifier code -F m.txt x.py --tests tests/test_a.py --tests tests/test_b.py`, handed `commit()`
"tests/test_b.py" and returned 0. On the record (twotests.py, Claude Code's transcripts): one such command, the
operator's own commit of this head; the first project's two hits are land.py's usage line quoted, not commands.
It is the builder's (land.py); the operator sends it.

## The parts (R64)

No plan: the parts are LOW 2 on beabc29 and #1299's LOW 1 and NIT 1. Each is in the build: LOW 2 in manifest.json,
tests/test_mutation_drill.py and both SKILL.md files; LOW 1 and NIT 1 in rules.py and guard-measure's SKILL.md
(rules.py's syntax tree equal at ea67017 and the head, `ast.dump`). #1299's NIT 2 was the message's alone.

## Findings

- LOW 1. The drill's SKILL.md:24, step 5: "A row not found once is re-pointed or retired in overrides.json". For a
  stored record's row (`notes/*mutations*`, a piece's run as it was) that is right. self-check.json is not a record:
  guard-measure's SKILL runs it at each change to a script, and mutate.py fails that run on a row not found once
  (`if count != 1:`, mutate.py:56). Re-pointed in the drill's overrides.json, the stale row reads RED in the drill
  while self-check.json keeps the stale text, the state from 6bcddce to beabc29. The case run above is that row. If
  it is never fixed, the drill's runner, following step 5, quiets the drill and leaves the escape's condition in
  place until someone runs the self-check by hand. The fix, one sentence in step 5: a self-check.json row not found
  once is a finding to the file's owner, fixed in self-check.json itself, never in overrides.json. A doc-only commit
  after this head.
- NIT 1. rules.py:10, "(3 and 118 of them were ahead when written ...)": their base is not the extracts' 30,730 and
  246,236 named on the line before. They are my ahead.py's, over Claude Code's transcripts alone: 29,994 and 245,898
  distinct command-cwd pairs (#1299). At the next touch of rules.py: "of 29,994 and 245,898 commands in Claude Code's
  transcripts".
- NOTE 1. The SKILL's "every skill's `self-check.json`" (SKILL.md:32) is wider than the test's pathspec,
  `.claude/skills/*/self-check.json`. The shipped skills are tracked in mishmeret/skills/; under .claude/skills/ they
  are untracked links. A self-check.json added to a shipped skill would not be listed. None exists today
  (`git ls-tree -r` at the head: one self-check.json), so nothing to build now. Whoever adds one adds its pattern.

## The verdict

READY TO LAND, with LOW 1, NIT 1 and NOTE 1, none of which blocks it: the drill runs the self-check (21 RED) and
sees a stale row (the case run), and the test holds the manifest to it (RED with the entry out). Net code lines: the
test +2 (4 added, 2 removed); manifest.json +13, data; rules.py 0 (its syntax tree unchanged); the SKILLs words. The
search of R5 tried the manifest test's own enumeration (extended by one pathspec, not a second test), drill.py's
JSON-entry path (`rows_of`, `planned`: used as it is, no code added), and mutate.py's found-once rule (the drill's
APART, already there). None is reinvented.
