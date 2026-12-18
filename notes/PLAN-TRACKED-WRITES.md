# Rule reach 1b: a tracked file is changed by the file tools - a plan (mishmeret-builder)

The reviewer's order (Board #95 A: 1a, 7, 2, 1b, 4): 1a, 7 and 2 have landed; this is 1b. The design:
notes/design/rule-reach-2026-12-16.md, "1b. A TRACKED FILE IS CHANGED BY THE FILE TOOLS", and its condition 4 (rule
45 on both records for (i) and (ii), every newly refused command read; a writer of generated tracked files named
before the rule lands). The case below is the guard-measure skill's steps 1 and 2; the design follows the architect's
answer (#1435). For mishmeret-verifier's plan review; steps 3-5 (the build, the mutations, rule 45) are not run.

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
4. (ii), when the part is listed: `_py_literal` reads an f-string whose every part is a literal or a name bound once
   to one, and `os.path.join` of such parts (`S = "/scratch"; open(f"{S}/x.txt", "w")` resolves to scratch). A
   Python write whose path it still cannot read is judged by the folder the code runs in, as the shell's unreadable
   names are: in a guarded tree, refused. So the 63 scratch writes pass and the 14 tracked rewrites are refused (the
   rewrap's `f"notes/BRIEF-mishmeret-{f}.md"` names a loop variable: unread, in the tree). Absent the part, the old
   reading - so the in-place rule, which runs for every project, does not move for the first project.
5. NO PASS FOR A PROGRAM'S OUTPUT (C): the generated paths are listed instead. Mishmeret's list, from the 19
   generated writes, each path read: `notes/*/mutations*.json`, `notes/*/*.out`, `notes/*/*.diff`,
   `notes/*/*.patch`, `notes/check-wrapper/mutations.sh`. A script file that opens its own output stays a named
   limit (the rule reads the session's words, as #104's does).

The measure (condition 3): rule 45, main's guard against the build's, on both records by the role that ran each
command - Mishmeret's with the part and its list (a config copy), every newly refused command read; the first
project's with the part absent, expecting 0 changed.

## Files

- mishmeret/role_guard.py: TRACKED_WRITES, `_tracked` by `--eol`, (i) in inplace_refusal, (ii) in `_py_literal` and
  `_py_writes`' caller.
- mishmeret/config.py: GUARD's `tracked_writes`, OPTIONAL.
- tests/test_guard.py: each refused and let-through form above on real repositories (a text and a binary file, each
  tracked and untracked; a generated glob; the part absent); tests/test_config.py if the field's test needs it.
- notes/tracked-writes/mutations.json and the drill's manifest (`--because "Board #80 A"`).
- README.md, docs/REFERENCE.md; the briefs' line on the Write tool is already there (#104).
- At the landing, to the operator (REQUEST): Mishmeret's config part with its list.

## Questions (for mishmeret-architect, before the plan's design) - answered, #1435

- A. Whose rule: every project the guard runs for, or Mishmeret's alone (a config switch under `guard`)? The first
  project's record has 5,149 + 2,168 such commands against Mishmeret's 98 + 77, most of them its evidence files.
- B. A binary's copy (`cp` of a .png into docs/): let through by its extension, or by its content (a NUL byte in the
  source), or named a cost with another way?
- C. Generated files: a command's output redirected into a tracked file (`python3 script.py > notes/x/count.out`).
  The design's answer is the writer as a script file that opens its own output. Is a redirect's source being a
  script run (not `cat`, `echo`, `printf`) a form to let through instead, since the bytes are not typed by the role?
