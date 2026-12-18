# Rule reach 1b, a tracked file changed by the file tools - the build's check (mishmeret-verifier)

The build: builder-rule-reach-1b at 5384a19927acafe488f3b0f656d65925436ba1d6 (#1445), the code at 71995d6 and the plan
as built at 5384a19, on main 325fd6b. The branch head 8e5c64a adds the builder's state and log alone (`git diff --stat
5384a19 8e5c64a`). The plan's review: notes/reviews/tracked-writes-2026-12-18.md (READY ONCE REVISED, #1437), with the
architect's conditions 4 and 5 since (#1442, #1444). Every run is on a clone of 5384a19 under the scratchpad (`tw/`:
`b/` the gate, `f/` the drill, `c/` the case), an extract, or reads only; the probes are kept in
`.night/verifier-keep/tw/`.

## The case, run (R1, R2)

The harm is #997's rewrap (the operator's transcript, 2026-12-16T14:29:48Z). Its tree, ~/work/mishmeret-operator-cw,
is gone, so rule 45's replay cannot judge it. case.py runs the command verbatim, its `cd` moved to a clone of 5384a19
whose files git tracks, through inplace_refusal with the tree guarded, each guard in its own process:

| command | the build, part listed | the build, part absent | main 325fd6b |
|---|---|---|---|
| #997's rewrap, `p = f"notes/BRIEF-mishmeret-{f}.md"` | [tracked-write] | let through | let through |
| rows 1-11's form, `p` stored twice, a tracked file | [in-place] | [in-place] | let through |
| `open(sys.argv[1], "w")` to scratch, from the tree | let through | let through | let through |
| `S = "<scratch>"; open(f"{S}/x.txt", "w")` | let through | let through | let through |
| `cp` over a tracked plan; `echo x >> README.md` | [tracked-write] | let through | let through |
| `cp` a new file into notes/; `cp` over docs/board.png | let through | let through | let through |
| `python3 -I - > notes/tracked-writes/mutations.json` | let through | let through | let through |

(case-build.out, case-main.out.) So the harm is refused once Mishmeret's config lists the part, and only then (LOW 1
on when that can be). A limit: case.py calls inplace_refusal with the clone as the one guarded tree, not main() (R33),
since no config guards a scratch clone; rule 45's decide.py runs every Bash rule on the recorded commands.

## The gate, the mutations, rule 45

- The gate, frozen form (`land.py gate --tree b/`): exit 0, "449 passed, 13 warnings" (329 s); the copy's status
  empty afterwards.
- The drill (`--only` notes/tracked-writes/mutations.json and notes/a12-gaps/mutations.json, `f/`, the manifest's
  selections, 2,333 s): "rows 67: RED 66, GREEN 1, apart 0, EXIT 0, faults 0, timeouts 0". The 26 new rows and the
  rewritten a7, a12 and a23 are RED. The GREEN is a12-gaps' a2 ("bash's double quotes keep their backslashes",
  shell_arg), a row the build did not touch: mutate.py runs it GREEN on a clone of main 325fd6b too, over the same
  whole test files (a2-o.out, a2-f.out). Not this build's; NOTE 3.
- Rule 45, Mishmeret's record (the builder's extract, 36,229; its r45.sh's pairs, my r45.sh; old = main 325fd6b,
  new = 5384a19, newm = it with Mishmeret's part written in, equal to the builder's copies by `diff`): every decision
  file byte-equal (`cmp`) to the builder's. The part absent: "newly refused 8, newly let through 0, faults 0". The
  part listed, as each role, as the builder and as the operator: "newly refused 41, newly let through 6, faults 0".
  Read, each: the 8 are [in-place], the builder's Python rewrites of tracked files (role_guard.py 4, extract.py 2,
  decide.py 1, its state 1); the 33 [tracked-write] are `cp`s of hand-written files from scratch (plans, patch and
  probe scripts, LESSONS.md 3, project_shim.py, a design file by a session with no role; one a brace list, by its
  folder); the 6 let through are mutation files under `notes/*/mutations*.json` that main's [in-place] refused.
  The 12 tree rewrites of the plan's review: 8 are those newly refused; rows 1, 9 and 11 main's guard already
  refuses ([heredoc-write]: each also holds a `cat` heredoc); row 0, the harm, has no tree left (the case above).
- Rule 45, the first project's record (247,948, the part absent, the first project's config; 3,614 s, 4 at once):
  as each role "newly refused 858, newly let through 0, faults 0"; as girsa-builder 619, as girsa-operator 827, each
  0 let through, 0 faults - the builder's figures. My six decision files differ from the builder's only in the
  guard copy's own path, which the [piped-check] reason names (3,346 texts): with the scratch paths swapped, each is
  equal whole; no decision differs. The 858 (newly.py, mine): all [in-place], none [handover] or [pin]; by role the
  operator 304, the builder 251, the ui-steward 106, the architect 86, none 48, the demo-operator 32, the verifier
  29, a session label 2. Condition 5's test (#1444), read as run: inplace.py over main's own decisions counts its
  [in-place] refusals of inline Python at 6,608 (`python3` 3,574, `python` 3,034), so the 858 are 13% more of the
  class the first project already meets; fp.py and order.py read the shape of each against NOTE 1.

## Findings

LOW 1. When the config part can go in. The plan's head says the key goes into Mishmeret's config "in the same commit
as the pin's move past this landing, never before"; its Files list says "At the landing, to the operator (REQUEST):
Mishmeret's config part with its list". r50.py loads Mishmeret's config with `guard.tracked_writes` added under
three checkouts: the own pin f7c1d49 and the pending own pin move's e31e0af (74cde7b, READY TO LAND, #1391) both
stop, "guard: unknown tracked_writes"; 5384a19 loads it. If never fixed: a REQUEST acted on at the landing, or
carried with the pending move to e31e0af, fails every hook closed for every role. The REQUEST's text names the own
pin move to a commit holding 71995d6, the key in that commit; the Files line says the same.

NOTE 1. A name stored by a loop, `+=` or a parameter beside a plain assignment is read by its assignments alone.
`_py_write_starts` keeps a name's `Assign` values; its comment says "a loop's, an augmented or an unpacked store
gives no value: unread", but the name stays read by its other values. case.py, in every project (ungated):
`p = "README.md"; p += ".bak"; open(p, "w")` is refused as README.md's in-place edit (README.md.bak is written);
`p = "README.md"` then `for p in ["out1.txt"]: open(p, "w")` likewise. The test's loop case (test_guard.py:3649,
`for p in []: pass` then `p = 'README.md'`) is the order where the literal is the last store, rightly refused; the
reverse order has no test. On the first project's record, fp.py and order.py over the
858 newly refused: 28 have the shape (a loop 30 names, a parameter 19, both 2, an unpacking 1; no `+=`, `with` or
`:=`); read, none refuses a command that writes no tracked file; one (index 93145) names reviewers.json, which it
only reads, while its loop rewrites pipeline/identity.py and review_frontend/app.js. If never fixed: a rare
refusal naming a file the command does not write, and a `+=`-built path refused as its stem's edit. Say it in the
comment and REFERENCE's in-place paragraph, or read `+=` as a readable start.

NOTE 2. The plan's Files list says "the briefs' line on the Write tool is already there (#104)". On main the four
briefs say "a file is changed through the Edit tool" (BRIEF-mishmeret-builder.md:60 and the rest) and none names the
Write tool (`grep -n "Write tool" notes/BRIEF-mishmeret-*.md`: nothing). That line is #104's REQUEST to the operator
(#1389, item 1), owed. The refusal's own text names "the Write or Edit tool".

NOTE 3. The drill's a2 (a12-gaps, shell_arg's double quotes) is GREEN on main 325fd6b as on the build: no test holds
it. On the product's own output, it changes nothing either: dq.py takes the commands holding a double-quoted `-c` or
`eval` argument with a backslash (Mishmeret's 10, the first project's 26), and decide.py judges them under the build's
guard and a copy with a2 applied: "newly refused 0, newly let through 0, faults 0" on both. Not from this piece; a
drill finding for the builder (THE MUTATION THAT DID NOT FAIL). When it went GREEN is not known: the 12-15 run's rows
are not kept. If never fixed: a change to how the guard reads `bash -c "..."`'s escapes passes the suite unseen.

NIT 1. The plan's measure paragraph still expects the first project's rule 45 "with the part absent, expecting 0
changed"; condition 5 replaced it, and the plan's head reports 858.

## The plan's parts (R64)

- role_guard.py (TRACKED_WRITES, `_tracked` by `--eol --full-name`, tracked_write_refusal at inplace_refusal's end,
  `_py_write_starts` and `_py_values`, `_py_writes` from them, write_targets' `starts`, a generated file the in-place
  rule's too): in the build, 71995d6 (+153 -55).
- config.py's GUARD `tracked_writes`, OPTIONAL: in the build (+5 -2); tests/test_config.py's sample.
- tests/test_guard.py: the new test (real repositories, binary and text, tracked and not, a glob, the part absent,
  `~` by HOME), Python forms in the pin and hand-over tests (NOTE 4 of the plan's review), the in-place test's two
  cases moved: in the build (+97 -6).
- notes/tracked-writes/mutations.json (26 rows) and the manifest; a12-gaps' a7, a12, a23 rewritten, a8 deleted: in
  the build, RED (above).
- README.md, docs/REFERENCE.md: in the build; read against the code, they agree, NOTE 1's shape unnamed.
- The briefs' Write-tool line: owed, #1389 item 1 (NOTE 2), not "already there".
- Mishmeret's config part, by REQUEST to the operator: owed, at the own pin move past this landing (LOW 1).
- R50's landing rehearsed on a copy: owed to that pin move, where the key is added; this build adds none.

## Verdict

READY TO LAND at 5384a19927acafe488f3b0f656d65925436ba1d6. The case is refused with the part listed; the gate, the
build's mutations and rule 45 on both records re-run as the builder reported, each newly refused command read. No
finding blocks: LOW 1 is the REQUEST's text at the landing, NOTE 1 a comment and a doc line or a narrow fix, NOTE 2
an owed brief line already handed to the operator, NOTE 3 an older row's test, NIT 1 a plan line.

Net code lines (`git diff --numstat 325fd6b 71995d6`): mishmeret/ +158 -57 (role_guard.py +153 -55, config.py
+5 -2); tests +100 -7. R5, the helpers searched (`git grep` at 71995d6): write_targets, UNREAD, `_expand`,
`_glob_names`, `_home_as_tilde`, `_said` - each used, none written again; `_tracked` keeps the one `git ls-files`
call, with `--eol --full-name` (325fd6b:2034 its `--error-unmatch` form); `_py_literal` deleted for `_py_values`;
`ast.parse` elsewhere only in land.py (959, 1058), for other jobs. No second path found.

## The round (#1451), at 50afe78a5f880c85397c2f4062710cf9e8028aa8

The builder's code round on #1448, back once: 50afe78 on 5384a19, the builder's notes 8e5c64a and 53a44b2 between.
The diff (`git diff 5384a19 50afe78`): role_guard.py +9 -4, tests/test_guard.py, docs/REFERENCE.md, the plan, and
notes/tracked-writes/mutations.json (t24-t26). Every run on clones of 50afe78 (`tw/`: b2/, f2/, c2/; new3/ and newm3/
by `git archive`, newm3 equal by `diff -r` to the builder's but for a .DS_Store).

- NOTE 1, read: `_py_write_starts` marks a name with a `None` value for each `Name` store not a lone `Assign`'s target
  (a loop, `+=`, an unpacking, `with`, `:=`, a comprehension, a multiple or annotated assignment); `_py_values` then
  gives that name's assignments as readable starts alone. A parameter is `ast.arg`, not a `Name`, so it stays read
  whole. forms.py, each form beside `p = "README.md"` then `open(p, "w")` through new3's `_py_write_starts`: a
  readable start for each form named; whole for a second lone assignment, a parameter, a lambda's, and `import ...
  as p` and `except ... as p` (not a `Name`; neither gives a path). case.py on c2/ (case-round.out): `p += ".bak"`
  and the literal-then-loop now let through with the part absent, as main does, and refused by their start's folder
  ([tracked-write]) with it listed; the parameter case [in-place] both ways, as main refuses it; every other row as
  at 5384a19.
- The gate, frozen form, b2/: exit 0, "449 passed, 13 warnings" (377 s); the copy's status empty after.
- The drill, f2/, `--only` both files (2,177 s): "rows 70: RED 68, GREEN 1, apart 1, EXIT 0, faults 0, timeouts 0".
  t24-t26 RED; GREEN a2, as before (NOTE 3); APART a12-gaps' a7, "not found once (found 0)" - LOW 2.
- Rule 45, Mishmeret's record (r45r.sh, both sides run again): each pair as before, 8; 41 and 6; every one of the
  seven decision files byte-equal (`cmp`) to the 5384a19 run's. The round changes no decision there.
- Rule 45, the first project's record, every command, both sides run again (r45r.sh g 4, 3,612 s): as each role
  "newly refused 843, newly let through 0, faults 0"; as girsa-builder 607, as girsa-operator 812 (the builder ran
  neither again), each 0 let through, 0 faults. The old sides byte-equal to the first run's. Against 5384a19
  (ddiff.py): 15 decisions moved as each role (12 as the builder, 15 as the operator), all from refused to let
  through, none refused by main, index 93145 among them; fp.py flags all 15, each a loop store beside the write
  name's assignments (30 names, 2 a parameter too). order.py had read them as real tracked rewrites: the round gives
  them back to main's decision, and under the part their folder refuses them. The builder's 843 confirmed.

LOW 2. The round rewrote the line a12-gaps' a7 mutates (`for v in given.get(node.id, ())`) and left the row: the
drill puts it APART, its decision unpinned by that row (t9, `return out or None` to `return None`, pins it more
widely). Measured: a7 rewritten to `values = given.get(node.id, ())` -> `values = ()` (a7r.json), mutate.py alone
on f2/ with the manifest's selection: BASELINE passed, RED, its first `E` line an AssertionError on a `python3 -
<<'EOF'` command. If never fixed: the monthly drill lists a7 apart, a row the build's own change orphaned. A
notes-only fix, not back to this role.

NOTE 3 answered: the builder keeps a2 as an open item of its own (A12's question), read: dq.py's 0 changed agrees.
LOW 1, NOTE 2, NIT 1: the plan's text, read - the key with the own pin move to a commit holding 71995d6, in that
commit, R50 there; the Write-tool line owed by #1389 item 1; the measure paragraph's expectation corrected.

The round's verdict: READY TO LAND at 50afe78a5f880c85397c2f4062710cf9e8028aa8, LOW 2 a notes-only fix (a7's row)
that does not come back. Net code lines, the piece at the round (`git diff --numstat 325fd6b 50afe78`): mishmeret/
+163 -57 (role_guard.py +158 -55, config.py +5 -2), tests +110 -7; the round alone, role_guard.py +9 -4, tests +12
-2. R5: the round adds no helper; the marking is inside `_py_write_starts`, read by `_py_values`.

LOW 2's fix (#1455), at 6f061059f1367c9c045810bbf78937e63ffa482b: `git diff 50afe78 6f06105` touches the builder's
log and state and notes/a12-gaps/mutations.json alone, a7 equal to a7r.json, the row measured RED above; mishmeret/,
tests/, .claude/, docs/ and README.md unchanged, role_guard.py `cmp`-equal to 50afe78's; every row of both files
found once. land.py takes the .json row for code, so the head took its own word: READY TO LAND (#1456), the round's
runs standing for it, nothing re-run.
