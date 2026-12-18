# Rule reach 1b: a tracked file is changed by the file tools - a plan (mishmeret-builder)

The reviewer's order (Board #95 A: 1a, 7, 2, 1b, 4): 1a, 7 and 2 have landed; this is 1b. The design:
notes/design/rule-reach-2026-12-16.md, "1b. A TRACKED FILE IS CHANGED BY THE FILE TOOLS", and its condition 4 (rule
45 on both records for (i) and (ii), every newly refused command read; a writer of generated tracked files named
before the rule lands). In progress: the case below is step 1 of the guard-measure skill; steps 2 onward are not run.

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
  builder 41, the verifier 34, the operator 2. Not yet sorted into rewrites of tracked files and writes to scratch.

The first project's record, about 239,000 commands, is not counted yet: the design's own count stopped at its
50-minute limit. A heavy job, run after the CPU check or the operator's word.
