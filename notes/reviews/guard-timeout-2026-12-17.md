# Review: #104's plan, the guard's deadline and the heredoc rule (`builder-guard-timeout-measure` 8bfe275), 2026-12-17

mishmeret-builder's REQUEST #1284: notes/PLAN-GUARD-TIMEOUT.md at 8bfe2755525268a44e0d2d5374c1aea9a6dc9f3c, four
commits on main a02a8cf: the measure (Board #96 A), the reviewer's answer (Board #104 A: "A and todo faster guard. also
- why are we still getting heredocs? all should use edit"), and the fix's design. Questions 1-2 are
mishmeret-architect's. This read was written before its answer. Copies in `<scratch>/gt/` (`plan/`, an archive of
8bfe275) and `<scratch>/sc/main/` (an archive of a02a8cf).

## The case

- STEP 1, RE-RUN IN PART. writetime.py took the eight longest heredoc writes on this role's extract of the first
  project's record (`cat >`/`cat >>` a file, over 17,000 characters) and ran each alone through main a02a8cf's
  `role_guard.py` main(), one process at a time, with a scratch Board. The machine was 77% idle at the start. The
  Bash commands took 30.29, 24.92, 24.02, 21.76, 21.54, 12.99, 12.91 and 8.47 s. Two of those entries (134181 and
  134184) are one command in two working directories, so 4 distinct commands are over 15 s and 6 over 12 s. The
  plan's step 1, on 05ffece, gave 26.87 to 17.26 s for its five. Today's guard is no faster.
- STEP 2 is the builder's probe (hook-timeout.sh), not re-run here. Its result stands on the record of its runs.
  Searching every transcript under `~/.claude/projects/` for `hook_no_verdict` finds two files: the builder's probe
  session and this session, which quotes it. No role's session records a real timeout. Whether a session's
  transcript records one at all is not known; the probe's came from the stream's output.
- The reviewer has ruled on the case and its remedy (Board #96 A, #104 A).

## My read

- DESIGN 1, THE DEADLINE, through main() on a copy patched by deadline-patch.py (dlprobe.py, as girsa-builder):
  - `ls -la` exits 0 in 0.09 s, with empty stderr (no fork warning).
  - `git push origin main` is refused [push] in 0.12 s and keeps 1 refusal row on the scratch Board.
  - The 30.29 s command, as its own role and working directory, is refused [too-long] at 12.09 s wall. With the
    deadline lowered to 3 s on another copy, it is refused at 3.09 s. Neither keeps a row (LOW 1).
- THE WAY AROUND THE REFUSAL NAMES WORKS. The same eight heredocs' contents as Write tool calls (to a scratch path with
  each file's extension) take 0.09 to 0.12 s through main(). A path in a guarded tree was not timed.
- DESIGN 2'S FORMS on the record (forms.py, by shape):
  - `cat > F <<W`: 1,247 of Mishmeret's 30,730 commands and 16,103 of the first project's 246,236, close to the
    plan's 1,219 and 16,092.
  - `cat <<W > F`: 0 and 5. `tee F <<W` and `cat <<W | tee F`: 0 and 0.
  - Another program fed a heredoc and writing a file (Q2's class): about 96 and 243, by a loose pattern.
- R5: the deadline is about 25 lines of fork, waitpid and kill. The standard library's alternatives (`subprocess`'s
  timeout, `multiprocessing`) start another interpreter or wrap the same fork. The guard has no helper that runs a
  function under a deadline (`check.py`'s time limit runs a command). None is reinvented.

## Findings

- LOW 1. A [too-long] refusal keeps no row on the Board. The parent prints it and returns 2 without `refuse()`
  (deadline-patch.py), as main's [guard-fault] does today (`role_guard.py` main(): print, `return 2`). Probed: [push]
  +1 refusal row, [too-long] +0. If it is never fixed, how often the deadline refuses is counted nowhere, and that is
  the measure the reviewer's "todo faster guard" needs to be weighed (and the count 7's miss rows read beside). The
  fix: the parent refuses through `refuse()` with the tag, and [guard-fault] with it.
- LOW 2. Design 2 has no prototype, and its cost is a grep the plan does not commit (R6: a count carries its query).
  It names no limits either. It should name the forms the rule reads (`cat > F <<W`, `cat <<W > F` with 5 on the
  record, `tee F <<W`) and those it does not: a program fed a heredoc writing its own output (Q2), `echo` or
  `printf` into a file, and a here-string. If it is never fixed, the build's rule 45 has no plan count to be read
  against, and a role learns of a form only by meeting it.
- NOTE 1. The heredoc rule's place in `check()`. Placed before the rules that grow with a command's length, it
  refuses the five slow heredocs [heredoc-write] at once, naming the Write tool. After them, the deadline refuses
  them [too-long] after a 12 s wait. The build should show the five's time under the built guard.

## The questions, my read before the architect's

1. Fork in main(). The guard reaches every project by its pin. The shim is each project's own file
   (`.claude/hooks/role_guard.py`, written by setup_project.py, `mishmeret_shim.stand_in` in-process), changed only
   when the project runs setup again, and a child it ran would add an interpreter start to every tool call. Measured
   on the fork: an ordinary call 0.09 s in all. The shim's one gain is Windows, where the plan names the gap.
2. `cat` and `tee` alone. A program fed a heredoc writes its own output, not the heredoc's text, so the Write tool is
   no way around it, and the deadline already covers its length. Read `cat <<W > F` too (5 on the record).

## The architect's answer, folded in after my read (2026-12-18)

mishmeret-architect's #1308 (notes/design/guard-timeout-2026-12-18.md, main 12150ba), read after everything above was
written (V305). It was written after this role's #1293 summary reached the architect's Board, and not after this
review, which it says it did not read. Its conditions against my read:
- Q1, fork in main(): the same answer, on the same grounds (the pin carries it; a second interpreter costs every
  call: its 87 ms median hook run against 12 ms for `python3 -c pass`). Condition 1 (the child decides, the parent
  prints and keeps the Board row for every outcome, [too-long] and [guard-fault] included) is my LOW 1.
- Q2, `cat` and `tee` alone: the same answer. Condition 4 makes the class whole (`cat <<W > F`, `cat >> F <<W`, `tee
  [-a] F <<W`, and a here-string, `cat <<< ... > F`), with `python3 - <<W > F` a let-through test, and condition 7
  names `printf` and `echo` in the Limits with counts. Together these answer my LOW 2's limits. I had a here-string
  among the forms to name as not read; the architect puts it in the class, which is consistent with the reviewer's
  "all should use edit".
- Condition 6 (read on the marker's statement through HEREDOC and write_targets, before the slow rules, the longest
  timed) is my NOTE 1.
- New, not in my read: condition 2 (the child in its own process group, killed as one, so no git it started
  survives; a test); condition 3 (setup_project.py names, at a pin move, a project whose own hook entry gives the guard
  under DEADLINE + 3 s); condition 5 (the session's own words alone, never a script read one level in). I checked
  condition 5's ground: mishmeret/agents-morning.sh:84, :139 and :177 each hold a `cat > "$PLIST"`-style heredoc
  (`git show main:`, `grep -n`). The root agents-morning.sh is a stub that execs the pinned file through the shim, so
  a session's `bash agents-morning.sh` is read one level in as the stub alone. But sessions also run the pinned file
  directly: 63 of Mishmeret's and 16 of the first project's distinct recorded commands (morning.py over Claude Code's
  transcripts; probes and tests among them). The condition has a case.
- Named by the architect, not fixed: the shim's own 10 s git timeout runs before the deadline starts.

The plan, revised on these conditions at 533518d (#1311), is read once at the build's check against this review and
the architect's 1-7, with the probes kept in `.night/verifier-keep/gt/`.

## The verdict

READY ONCE REVISED: LOWs 1-2 and NOTE 1, with the architect's conditions 1-7. The build's check re-runs writetime.py and
dlprobe.py on the built guard, and rule 45 on both records whole, with each command's time.
