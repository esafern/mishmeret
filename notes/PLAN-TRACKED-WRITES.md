# Rule reach 1b: a tracked file is changed by the file tools - a plan (mishmeret-builder)

The reviewer's order (Board #95 A: 1a, 7, 2, 1b, 4): 1a, 7 and 2 have landed; this is 1b. The design:
notes/design/rule-reach-2026-12-16.md, "1b. A TRACKED FILE IS CHANGED BY THE FILE TOOLS", and its condition 4 (rule
45 on both records for (i) and (ii), every newly refused command read; a writer of generated tracked files named
before the rule lands). The case below is the guard-measure skill's steps 1 and 2; the design follows the architect's
answer (#1435). For mishmeret-verifier's plan review; steps 3-5 (the build, the mutations, rule 45) are not run.

THE BUILD'S RUN OF RULE 45 (guard-measure's decide.py and compare.py from main at 325fd6b; old = main at 325fd6b,
new = the build; Mishmeret's part written into a scratch copy of the new guard, as the config cannot carry a key the
old config.py refuses; scripts and decision files in the session's scratch, 1b/r45.sh):

- Mishmeret's record, 36,229 commands, each as the role that ran it:
  - The part absent: 8 newly refused, 0 newly let through, 0 faults. All 8 [in-place], the reader alone: my own
    `p = "X"; s = open(p).read(); ...; open(p, "w").write(...)` rewrites of tracked files (role_guard.py 4,
    guard-measure's extract.py 2 and decide.py 1, my state 1) - the in-place rule's own class.
  - The part listed: 41 newly refused, 6 newly let through, 0 faults; as the builder and as the operator, the same
    41 and 6. The 41: those 8, and 33 [tracked-write] - (i)'s 98 less the 41 heredocs, the 5 binaries and the 19
    generated files: each a `cp` of a hand-written file from scratch into a tree (plans, patch and probe scripts,
    LESSONS.md, mishmeret/project_shim.py, the architect's design file), one of them a brace list judged by its
    folder. The 6 let through: mutation files under `notes/*/mutations*.json` rewritten by inline Python, now a
    generated file's any writer, as C intends.
  - A LIMIT of the replay: a file is judged as git tracks it today. Some of the 33 were a new file's first copy,
    tracked only after - let through at the time: plainly LESSONS.md's three (`test ! -e LESSONS.md && cp ...`) and
    the architect's (`test -e X && echo EXISTS || cp ...`); a plan's first copy likely too. The count is an upper
    bound.
- The first project's record, 247,948 commands, the part absent (its config does not list it): as each role, 858
  newly refused, 0 newly let through, 0 faults; as girsa-builder 619, as girsa-operator 827. Every one [in-place],
  the reader alone; none [handover] or [pin]. Each is inline Python reading a tracked file and writing it back,
  `p = ...; s = open(p).read(); ...; open(p, "w").write(...)`, its `p` naming more than one file in turn, which the
  old reader left unread: PROJECT-STATUS-OPEN.md 277, design-study/ 247 (the roles' states and README), pipeline/
  123, tests/ 65, review_frontend/ 58. By role: the operator 304, the builder 251, the ui-steward 106, the architect
  86, the demo operator 32, the verifier 29, no role 48, a session label extract.py took for a role 2.
  - CONDITION 5'S TEST (practice, or the rules' own class?): the old guard already refuses 6,608 inline Python writes
    on this record by the same rule, `p` bound once (the builder 2,837, the operator 1,664, no role 797, ...). The 858
    are that write with `p` re-bound - 13% more of the class the in-place rule already refuses in every project, not a
    practice of its own; the reading stays ungated. The first project meets it at its pin move: 858 refusals' worth
    of rewrites go through the Edit tool, as the 6,608 already must.

THE ROUND ON THE VERIFIER'S #1448 (READY TO LAND at 5384a19; LOW 1, NOTES 1-3, NIT 1, none blocking):

- NOTE 1, fixed: a name also stored by a loop, `+=` or an unpacking is read by its assignments as readable starts
  alone, never whole - `p = "README.md"; p += ".bak"; open(p, "w")` was refused as README.md's edit. So the in-place
  rule (every project) lets it through, as main did; under the part its start's folder judges it.
  - A first fix marked a function's parameter too; rule 45 on the first project then showed 35 newly LET THROUGH -
    `def edit(p, pairs): ...open(p, "w")` beside a top-level `p = FILE`, real rewrites main refuses. A parameter is
    its function's own: unmarked, and a test pins it (t26).
  - Rule 45 on the final code: Mishmeret's record unchanged (8; 41 and 6, the same decisions). The first project's,
    as each role, the commands whose decision differed among the three runs (893) judged again by main and the final
    guard: 843 newly refused, 0 let through, 0 faults - the 858 less 15, each a loop or `+=` shape, record index
    93145 (reviewers.json, only read) among them. As girsa-builder and girsa-operator not run again (619 and 827
    before the fix).
  - Tests: three mixed shapes, let through with the part absent and judged by their folder under it; the parameter
    case refused. Rows t24-t26; the file's 29 rows all RED.
- NOTE 3, NOT fixed in this round: a12-gaps' a2 (bash's double quotes unescaped in shell_arg) stays GREEN. Probed: the
  outer command's own reader reads through the double quotes (`\"README.md\"` and `READ\\ME.md` both resolve there
  with a2's line taken out), so for the write rules the unescape changes no decision; whether another rule reading
  `bash -c` needs it is an older piece's question (A12). An open item, the drill's.
- LOW 1, NOTE 2, NIT 1: the plan's text (Files: the key with the own pin's move, never before; the briefs' Write-tool
  line owed by #1389 item 1; the measure paragraph).

R50 (the verifier's NOTE 5; the review skill's: a config key added): main's config.py at 325fd6b loading a config with
the part stops - "guard: unknown tracked_writes" - and the build's loads it. Hooks and land.py run from the commit
the config pins, so the key goes into Mishmeret's config in the same commit as the pin's move past this landing,
never before: before, every hook fails closed. A worktree branched before carries its own config and pin, and meets
the key with the new pin at its rebase. Not run: a whole landing rehearsed on a copy.

## The case

STEP 1, THE HOLE ON MAIN'S GUARD (325fd6b, guard-measure's probe.py; placeholder paths, a builder in its worktree and
the operator in the main tree; 21 cases):

- Refused today, by #104's [heredoc-write]: `cat > FILE <<'EOF'` and `cat >> FILE <<'EOF'`, into a tree or scratch.
- Let through: `echo x > notes/PLAN-X.md`, `printf ... >> README.md`, `tee FILE`, `tee -a FILE`, `cp SRC FILE`,
  `cp -f SRC FILE`; Python's `open(...)` for writing by a literal, by a name bound once, by an f-string in a loop,
  by `os.path.join(...)`, and by a loop over `glob.glob(...)` (the operator's rewrap form).
- Not seen by the probe: whether a file is tracked. The in-place rule asks `git ls-files --error-unmatch`
  (mishmeret/role_guard.py:2034), and the probe reads no git, so `sed -i '' ... README.md` reads "let through"
  there. Tracked files are judged on the record (step 2) and in the tests, on real git repositories.
- Scratch writes stay let through: `echo x > /scratch/x.txt`, `cp FILE /scratch/...`, `git diff > /scratch/d.patch`,
  Python's write under a name bound to a scratch folder.

STEP 2, THE CASE ON THE RECORD. Mishmeret's: extract.py over its Claude Code folders (main, builder, verifier) and
its pi folder, 149 transcripts, 36,229 distinct commands. Counted by the architect's tracked.py
(notes/design/scripts-2026-12-16.md, run unchanged with main's guard at 325fd6b; tracked = `git ls-files` now):

- (i) A tracked file replaced or appended by a redirect, `tee` or `cp`: 98 commands (the design's count, 72, two days
  older) - the builder 89, the operator 4, the verifier 3, no role 2. Each of the 98 sorted by its form:
  - 41 heredoc writes, `cat >> notes/PLAN-X.md <<'EOF'`: refused already by #104's [heredoc-write].
  - 33 `cp` of a text file from scratch: plans, patch and probe scripts, mutation files. The way around is the rule:
    the Write tool.
  - 19 generated files, each a command's output kept in the tree: mutation files written by inline Python
    (`python3 -I - > notes/help/mutations.json`, 5 files), a script's output kept in notes (`count.py > count.out`,
    `roles.py > roles.out`), a kept diff (`notes/known-gaps/held-9-10-15.diff`), `cat > mutations.json` from a pipe,
    and a mutation script written by the shell. Condition 4's writers: each runs as a script file that opens its own
    output (the rule does not read a script file's body), or writes to scratch for the Write tool.
  - 5 binaries by `cp`: `docs/board.png` (the operator, 4) and `mishmeret/favicon.png` (the builder). The file tools
    cannot write an image: the rule must let a binary's copy through, or name another way.
- (ii) Inline Python writing by a name the in-place rule cannot read, in a project tree: 77 (the design's 57) - the
  builder 41, the verifier 34, the operator 2. Sorted by the paths each names (a first sort, by pattern, each tree
  case read): 63 write to scratch (the verifier 34, the builder 28, the operator 1) and must stay let through; 14
  rewrite a tracked file in a tree - the builder 13, each `python3 - <<'EOF'` then `p = "notes/X.md"; s =
  open(p).read(); ...` written back (plans, the log, the state, role_guard.py, guard-measure's scripts), and the
  operator's rewrap of the four briefs (`p = f"notes/BRIEF-mishmeret-{f}.md"` in a loop). Which of the 14 main's
  guard refuses already, by a name bound once, rule 45 shows.

The first project's record: extract.py over its Claude Code folder and its pi folder, 1,503 transcripts, 247,948
distinct commands; tracked.py with main's guard and its config, 965 s (one process; the CPU 93% idle before it):

- (i) 5,149 commands - the verifier 2,587, the builder 1,436, the operator 336, the ui-steward 323, the architect
  306, the demo operator 60, no role 101.
- (ii) 2,168 - the operator 701, the builder 623, the architect 236, the ui-steward 156, the verifier 110, the demo
  operator 46, no role 288.
- The 400 samples tracked.py keeps of (i) - the first 400 in the record's order, not a random draw - sorted as
  above: 200 generated, 153 `cp` of text, 45 heredocs, 1 `tee`, 1 `echo`. 361 of the 400 are under
  `design-study/`, most of them a role's measurement or check output kept as a tracked file (the verifier's
  `design-study/step5-verification/...`). There the writes are the project's way of keeping its evidence, not a slip:
  the rule would refuse them by the thousand.

THE HARM ON THE RECORD (the architect's #1435): the operator's #997 (2026-12-16 16:53, to the architect), among its
slips: "tracked files changed by a script, not the Edit tool (the briefs' rewrap, 16:29; restored)". The other writes
counted above were not read for harm: they are the habit's size, not its damage.

## Design (on the architect's answers, #1435, notes/design/tracked-writes-2026-12-18.md)

1. ONE PART, OFF WHEN ABSENT (A; condition 1): `guard.tracked_writes`, OPTIONAL, `{"generated": [globs]}`, each glob
   a path from the repository's top. Read in role_guard.py where HANDOVER is read (`TRACKED_WRITES`, None when
   absent). Absent, the guard judges as today, (i) and (ii) both: the first project and Norm do not list it.
   config.py's GUARD gains the key and its OPTIONAL entry. Mishmeret's `.claude/mishmeret.json` gains the part at
   the landing - the operator's file, by REQUEST with its text.
2. ONE READER OF TRACKED AND BINARY (B; condition 2): `_tracked(path)` reads `git ls-files --eol -- NAME` (the one
   call it makes today, with `--eol`): None for a file git does not track, "binary" for `i/-text`, else "text". The
   in-place rule keeps treating any tracked file as tracked; (i) refuses a text file alone, so `cp board.png
   docs/board.png` passes.
3. (i) [tracked-write], in inplace_refusal's loop, when the part is listed: write_targets' CONTENT (a redirect,
   `tee`, `cp`, `install`, `rsync`, `truncate`, `dd of=`, `curl -o`, `wget -O`) on an existing file in a guarded
   tree that git tracks as text, unless its path from the top matches a `generated` glob. A name it cannot read is
   judged by its readable start's folder, as EDITS' are. Its text: "`PROG` writes PATH, a text file git tracks in a
   guarded tree - change it through the Write or Edit tool; a generated file is listed in guard.tracked_writes".
   A new file is not tracked, so creating one by `cp` or `>` passes.
4. (ii), when the part is listed - REVISED on the verifier's MEDIUM 1 (#1437), its measured reading (alt.py, in
   ~/work/mishmeret-verifier/.night/verifier-keep/tw/). The first design (f-strings of literals and names bound once,
   the rest judged by the folder the code runs in) resolved 2 of the 77 and refused 75, the scratch writes with them:
   the probe habit `open(sys.argv[2], "w")` run from a tree. The reading built instead: each write path read as every
   value its name is given (a name stored more than once: each assignment; a loop variable: unread); an f-string,
   `+`, `%` or `os.path.join` read to its readable start; `$NAME` expanded as `_expand` does. A complete path is
   judged as the in-place rule judges one (a tracked text file in a guarded tree: refused, unless generated); a
   readable start by its folder (in a guarded tree: refused, as inplace_refusal's UNREAD branch); no readable start
   at all (`sys.argv[N]`, `os.environ[...]`, a call's value) let through as today - a named limit. On the 77: 12
   refused, exactly the tree rewrites (the builder 11, the operator's rewrap 1, `f"notes/BRIEF-mishmeret-{f}.md"`
   read to `notes/BRIEF-mishmeret-`), 65 let through. The architect's (ii) predicted the same split; the reading is
   the verifier's, measured, and goes to the architect with this revision.
   - AS BUILT, on the architect's condition 5 (#1443, after #1441; notes/design/tracked-writes-2026-12-18.md, "Since:
     the builder's #1440"): ONE READER, MANY RULES. The reading is `_py_write_starts`; its whole paths are
     `_py_writes`' (the old literal reader, `_py_literal`, deleted), every project's, so the in-place rule, [handover]
     and [pin] judge each value a name is given, an f-string, `+`, `/` or `os.path.join` of literals, ungated. The
     part gates 1b's policy alone: CONTENT of a tracked text file, and a readable start judged by its folder
     (write_targets' `starts`, asked by tracked_write_refusal alone, CONTENT ending `$unread`). So a whole Python
     path is [in-place]'s; a readable start is [tracked-write]'s. My first build kept the reading under the part
     (#1440); the architect objected, and the verifier's NOTE 4 is answered by tests of a Python write into a
     hand-over folder and into a pin. Two cases an older test pinned as let through are refused now, in every
     project: `open(os.path.join('notes', 'STATE.md'), 'w')`, and a name bound twice ending on a tracked file.
5. NO PASS FOR A PROGRAM'S OUTPUT (C): the generated paths are listed instead, matched by the guard's own
   `_glob_names` (role_guard.py, whose `*` stops at `/`; not fnmatch). Mishmeret's list, from the 19 generated
   writes, each path read: `notes/*/mutations*.json`, `notes/*/*.out`, `notes/*/*.diff`,
   `notes/check-wrapper/mutations.sh` (the verifier's count by `_glob_names`: 48, 2, 1, 1). `*.patch` dropped: no
   (i) write on the record names one (NOTE 2). Narrower than the class - `notes/check-wrapper/guard-mutations.json`
   and `notes/review-skill/mutations.sh` stay out, by C. A script file that opens its own output stays a named limit
   (the rule reads the session's words, as #104's does).

COUNTS CORRECTED (the verifier's NOTE 1): (ii)'s tree rewrites are 12 (the builder 11, the operator 1) and its
scratch writes 65 - my first sort put two scratch writes, a `p` stored twice with scratch values, among the 14.
(ii)'s first-project line also holds 8 under a session label extract.py took for a role (its seven roles sum to
2,160). (i)'s unread half was uncounted (tracked.py skips unread paths): 3 more, each my `cp` (a brace list of new
files, `$S/build/` with S set in an earlier command, `$2` in a heredoc's body - NOTE 3); the build's rule 45 reads
them.

The measure (condition 3): rule 45, main's guard against the build's, on both records by the role that ran each
command - Mishmeret's with the part and its list (a copy of the guard with it written in), every newly refused
command read; the first project's with the part absent, every change listed and read (condition 5 put the reader in
every project, so 0 was no longer the expectation - the verifier's NIT 1, #1448). And R50 (NOTE 5): a landing from
a worktree branched before the config key, on a copy.

## Files

- mishmeret/role_guard.py: TRACKED_WRITES; `_tracked` by `--eol --full-name`; tracked_write_refusal, called at the
  end of inplace_refusal (no new rule in check(), so guard-measure's RULES list stays whole); `_py_write_starts`
  and `_py_values`, `_py_writes` from them; write_targets' `starts`; a `generated` file takes the in-place rule's
  writers too.
- mishmeret/config.py: GUARD's `tracked_writes`, OPTIONAL.
- tests/test_guard.py: test_a_tracked_text_file_is_changed_by_the_file_tools_under_the_part (real repositories: a
  text and a binary file, tracked and not; a generated glob; the part absent; `~` by HOME); Python forms added to the
  pin and hand-over tests; the in-place test's two cases moved. tests/test_config.py: the sample's part.
- notes/tracked-writes/mutations.json, 26 rows, all RED, and the drill's manifest (`--because "Board #80 A"`).
  notes/a12-gaps/mutations.json: a7, a12, a23 rewritten to the new code (RED); a8 ("a name bound twice read as
  once") deleted - condition 5 reads a name bound twice on purpose, and t18 pins every value read.
- README.md, docs/REFERENCE.md. The briefs' line on the Write tool is NOT there yet: on main the four briefs name
  the Edit tool alone; that line is #1389's item 1, the operator's, owed (the verifier's NOTE 2, #1448).
- To the operator (REQUEST), after the landing: Mishmeret's own pin moved to a commit holding 71995d6, and the config
  part with its list IN THAT SAME COMMIT, never before - the own pin f7c1d49 and the pending move's e31e0af both
  refuse the key ("guard: unknown tracked_writes"), so the key ahead of the pin fails every hook closed (the
  verifier's LOW 1, #1448). R50's landing rehearsal is owed at that move, on a copy.

## Questions (for mishmeret-architect, before the plan's design) - answered, #1435

- A. Whose rule: every project the guard runs for, or Mishmeret's alone (a config switch under `guard`)? The first
  project's record has 5,149 + 2,168 such commands against Mishmeret's 98 + 77, most of them its evidence files.
- B. A binary's copy (`cp` of a .png into docs/): let through by its extension, or by its content (a NUL byte in the
  source), or named a cost with another way?
- C. Generated files: a command's output redirected into a tracked file (`python3 script.py > notes/x/count.out`).
  The design's answer is the writer as a script file that opens its own output. Is a redirect's source being a
  script run (not `cat`, `echo`, `printf`) a form to let through instead, since the bytes are not typed by the role?
