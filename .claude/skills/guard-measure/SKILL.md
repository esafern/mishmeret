---
name: guard-measure
description: Change Mishmeret's role guard and measure the change - the hole probed on placeholder paths first, its case counted on the record, each rule's test shown red with the rule taken out, and rule 45, the old guard against the new on every command any session ran - with the scripts beside this file; mishmeret-builder's procedure, read when a piece touches role_guard.py.
---

The reviewer, 2026-11-23, on mishmeret-builder's list of skills: "go ahead with the guard measure skill". The known
gaps' two pieces (notes/PLAN-KNOWN-GAPS.md, notes/PLAN-KNOWN-GAPS-SEVEN.md; the log's M14 and M15) measured the guard
this way. The first piece's scripts lived in a scratch folder that was cleared, and were written again for the
second. These are those scripts, made general, kept here.

**Why each step:** the guard decides what every role of every pinning project may run. A rule that refuses too much
stops real work; one that refuses too little is the hole it was meant to close. The tests show what the builder
thought of; the record shows what sessions actually type.

**The steps:**
1. THE HOLE, BEFORE ANY CHANGE: write each form as a case, `[role, cwd, command]`, in a JSON list. Run them on main's
   guard: `python3 probe.py <a copy of main> CASES`. `probe.py` judges on placeholder paths: the main tree
   `/work/book`, a worktree `/work/book-builder`, the guarded repository both. Each form named in the plan is let
   through or refused as written, and each sibling form is swept (SWEEP THE SIBLINGS), the forms taken from the manual
   of the program that reads them (the review skill's R65).
2. THE CASE ON THE RECORD: `python3 -I extract.py <scratch>/cmds-<project>.jsonl <transcript folder>...`, one file per
   project (its config decides). The folders are Claude Code's `~/.claude/projects/<the project's folder>` and pi's
   `~/.pi/agent/sessions/<folder>`, and for each role with a home of its own (the fence) one more, or its commands are
   missing and nothing says so: `<state_dir>/homes/<role>/projects/<folder>`, or `.../sessions/<folder>` for pi. Then a
   count of the form, written for it. The count goes in the plan's case: how many commands, how many of the form, and
   each one read when there are few (ASK WHY BEFORE DESIGNING FOR A GAP).
   None on the record is not a reason to wait: a command the guard lets through is never counted. Rank the gap by
   what it would allow. If it reaches main, a push, another role's authority, the reviewer's files or a secret, build
   it. Otherwise it goes on the list. Where one gap has many spellings, close the class or protect the thing itself
   (the ref hook, the landing token), not one spelling at a time. The rule against theoretical work is about data -
   no code for a record that cannot occur - not gaps in the guard (the reviewer, 2026-12-19).
   Once the push key, or the fence round a role, keeps a thing from that role
   (notes/design/protect-the-thing-2026-12-22.md), a new spelling by which it reaches the thing goes on the list, not
   into the guard. Until each is in place, a gap that reaches a push or main is still closed here, unless the reviewer
   leaves it to the fence (Board #154 A, #157 A).
3. THE BUILD AND ITS TESTS: each form of the plan as a refused case, each let-through form as a fine one, in
   tests/test_guard.py, on placeholder paths.
4. EACH RULE RED WITH IT TAKEN OUT (the mishmeret-mutations skill, which holds mutate.py): one `[name, old, new]` per
   rule in a JSON list, `old` the rule's own text, then `python3 -I mutate.py <the worktree> mishmeret/role_guard.py
   MUTATIONS <scratch> -- tests/test_guard.py -k "<the new tests>" -q -x`. It runs the selection
   unmutated first, and stops unless that passes. Then every line must read RED, which is
   pytest's exit 1 alone: `EXIT 2` (a broken file), `EXIT 5` (nothing collected) or `TIMEOUT` (past mutate.py's LIMIT,
   20 minutes) is not a rule's test failing. A GREEN is answered before the piece goes on: either
   the tests cannot see the rule, or the rule does nothing (THE MUTATION THAT DID NOT FAIL). Add the case that pins
   it, or delete the rule. A row may name its own file as a fourth element.
5. RULE 45, OLD AGAINST NEW ON THE WHOLE RECORD:
   - The old side: `git -C ~/work/mishmeret archive <main> mishmeret | tar -x -C <scratch>/old`.
   - The new side: `cp -c -R mishmeret <scratch>/new/` from the worktree. Never the worktree itself, and never a copy
     of the worktree whole: the guard refuses that, since a copy's .git would share the worktree's index.
   - For each project, for a non-operator role and for the operator, one process per side:
     `python3 -I decide.py <scratch>/old/mishmeret <its config> <its cmds> <role> <scratch>/r45-old-<side>.jsonl`, and
     the same for new. They are independent: run them in the background, together, through
     `python3 .claude/slots.py run --take <the processes at once, 4 at most> --wait 600 -- <command>`.
   - Both sides run the worktree's own scripts (`<worktree>/.claude/skills/guard-measure/decide.py`), never main's: a
     piece that adds a rule adds it to rules.py's RULES, and main's rules.py, lacking it, never asks it - the run says
     0 changed (#104's first run, mishmeret-builder's #1341).
   - And as the role that ran each command, `each` for ROLE (extract.py records each command's role, from its
     transcript's agentSetting): a fixed role judges an operator's command as a builder's, so a rule about who may
     run what shows its true cost only this way (notes/PLAN-PROTECTED-REFS.md).
   - `python3 -I compare.py <its cmds> <old> <new>`.
   - Read every changed decision. A newly refused command must be the plan's named cost or a refusal the plan
     intends. A newly let-through one must be a false refusal fixed. Anything else is a finding, and a fault is a
     defect.
   - The counts and each change, in placeholder words, go in the plan's head: "THE BUILD'S RUN OF RULE 45".
6. THE HANDOFF to the verifier names the scripts and the decision files, so it can reproduce the run on its own copy.

**The rules:**
- Every count is copied from the scripts' output on screen, never typed from memory (SAY WHICH ONE YOU CHECKED); a
  count of zero names what it searched (A SENTENCE OF ABSENCE IS A CLAIM).
- The transcripts are private and this repository is public. The extracts, decision files and comparisons stay in
  the session's scratch folder. Into the repository go only counts, roles, and placeholder forms of a command:
  `<main>`, `<a corpus root>`, `<URL>`.
- A check's own exit status decides the next step: each script's output goes to a file, its status is read with
  `echo "rc=$?"`, then the file is read.
- A long run works on a snapshot, never on the tree being edited (DO NOT MUTATE A TREE YOU ARE EDITING). `decide.py`
  memoizes git's answers within one run only.
- pi and other runners: `extract.py` reads pi's sessions too, and a pi role's commands are judged like any other -
  under `each`, as a session with no role's, since pi's sessions record none.
- ONE LIST OF RULES: `decide.py` and `probe.py` judge by `rules.py`'s RULES - every Bash rule `role_guard.check` runs,
  in its order. A test reads check()'s own calls and fails on a rule in neither RULES nor LEFT_OUT, so a new rule is
  placed before any measure runs. The time check is among them (Board #105 A): it carries the id check (1a), and a
  run judges each recorded command against the Boards as they stand at the run, not as they stood when it ran - the
  same for both sides, so a change to the id check shows. Its time half refuses on both sides alike a command leaving
  a minute as x [time-x] - on the extracts of 2026-12-17, 6 of Mishmeret's 30,730 recorded commands and 242 of the
  first project's 246,236 - and, on a run's own date, one holding that date with a later time [time-ahead]; those are
  judged by it alone, never by a rule after it: read a later rule's measure with them set aside.
- THE SCRIPTS' OWN CHECK IS DRILLED: self-check.json has its entry in the mutation drill's manifest (Board #107 A;
  mishmeret-verifier's LOW 2, #1286), so the monthly drill finds a row its line no longer matches.
- THE SCRIPTS' OWN CHECK: `python3 -I mutate.py <the worktree> .claude/skills/guard-measure/extract.py
  .claude/skills/guard-measure/self-check.json <scratch> -- tests/test_guard_measure.py -q` - each row takes one
  script's key line out; every line must read RED. A change to a script adds its row.
