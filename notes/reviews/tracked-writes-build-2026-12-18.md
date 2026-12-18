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
