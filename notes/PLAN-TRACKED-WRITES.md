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

STEP 2, THE CASE ON THE RECORD (extract.py over both projects' transcripts, then the count of each form): not run.
The first project's record is about 239,000 commands, which the design's own count stopped at its 50-minute limit:
a heavy job, run after the CPU check or the operator's word.
