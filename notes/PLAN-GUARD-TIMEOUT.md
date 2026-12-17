# The guard past the hook's 15 s - the measure (Board #96 A)

## The case

mishmeret-verifier's NOTE 3 (notes/reviews/check-wrapper-hole-2026-12-16.md; #1032, #1035): on very long commands the
role guard runs past the PreToolUse hook's `"timeout": 15` (both projects' settings; `setup_project.py` writes it).
Three of the first project's commands (27,029 to 36,502 characters) took 34.5 to 51.1 s in decide.py, one 43.56 s
through the guard's own main(). The reviewer's answer, Board #96 A ("Measure first, after B"), relayed by
mishmeret-operator in #1212: before any fix,

1. count the commands on both records that take over 15 s through main's guard, each timed alone;
2. find out what Claude Code does when a PreToolUse hook runs past its timeout - refuses the call, or runs it
   unjudged - with a placeholder hook on a scratch project (and pi's extension, if it has a limit);

then a fix is planned on those numbers and put to the reviewer. This plan is the measure; the fix is its own plan.

## Step 2: what a timed-out hook does - CLAUDE CODE RUNS THE CALL UNJUDGED

notes/guard-timeout/hook-timeout.sh, Claude Code 2.1.351, headless (`claude -p`), a placeholder hook that sleeps,
then refuses (exit 2). Run twice (2026-12-17), the same each time:

| run | the hook | permission | ran |
| --- | --- | --- | --- |
| E | answers in time (sleep 0, timeout 5) | `--allowedTools "Bash(touch:*)"` | no: refused |
| D | past its limit (sleep 6, timeout 2) | the same | YES |
| F | past its limit | `--permission-mode auto`, no allowance (as a role's session) | YES |

D and F each record `"hook_no_verdict": {"hook_event": "PreToolUse", ..., "timed_out": true}`, shown to the session as
"A hook didn't answer in time, so it didn't check this action." The call then goes to the permission step as if no
hook had run: a first probe (B) touched a path outside the session's working folder, and that step asked for approval,
denied headless. So a command the guard would refuse, if the guard takes longer than 15 s on it, runs whenever the
session's permissions allow it: in auto mode, whenever its classifier does.

pi FAILS CLOSED: mishmeret/pi_guard.ts:54 calls the guard with `timeout: 20000`, and anything but exit 0 - a
timeout among them - blocks the call ("the guard gave no answer ... - nothing runs").

## Step 1: the commands over 15 s - FIVE, ALL ON THE FIRST PROJECT'S RECORD

The candidates: rule 45's run for B (notes/PLAN-SCRIPT-BEHIND-WRAPPER.md), main's guard (05ffece; role_guard.py is the
same at 7e3851e) on both whole records - Mishmeret's 30,427 commands, the first project's 245,730 - each command's
judging time recorded (a scratch copy of guard-measure's decide.py, `time.perf_counter()` around judge()). Four
processes ran together, so those times are high. Mishmeret: none over 5 s (slowest 1.44 s). The first project's: 5
over 15 s, 11 over 10 s, 56 over 5 s. Each over 10 s there (14) was then timed ALONE through the guard's own main(),
one process at a time (notes/guard-timeout/alone.py), with Mishmeret's three slowest:

- Over 15 s alone on main's guard: 5 - 26.87, 21.06, 18.27, 17.85 and 17.26 s. Over 10 s: 6 (the sixth 11.17 s).
  The other nine 7.2 to 9.8 s. Mishmeret's three: 0.74 to 1.27 s.
- The five: each a heredoc writing a file, 27,029 to 36,502 characters, 387 to 527 lines; three girsa-builder's,
  two girsa-architect's (Claude Code sessions). All 14 over 10 s in the shared run are heredocs of 17,840 to 36,502
  characters.
- The verifier's NOTE 3 found three of these answered live within 6 s under the guard of their day (live.py): the
  guard grew slower on long commands since; its profile there spreads the time over many rules (write_targets,
  tmux_refusal, interpreter_texts, sensitive_refusal, ...).
- A command not over 10 s in the shared run is taken as under 15 s alone: no command timed alone was slower alone
  than shared (the 14 on main's guard: alone 7.2 to 26.9 s, shared 8.9 to 29.9 s).
- B (a script behind a wrapper) adds 0.29 to 2.97 s on the 14; the same five pass 15 s under it.

## What the numbers say

A long heredoc - a role writing a big file through Bash - is judged by no rule once the guard passes 15 s: five such
commands of 276,157 on the two records, of two roles (the verifier dated three: 10-01, 10-26, 12-02). Under pi the
same command is blocked after 20 s, its write lost. The guard is a guard on the ordinary forms, not a sandbox
(README's Limits), but here any form passes, padded long enough. The fix is planned next, on these numbers, and put
to the reviewer.

## The fix: the choice put to the reviewer

A. FAIL CLOSED (recommended): the guard keeps its own deadline under the hook's limit, and refuses a command it has
   not judged by then, as pi's extension does at 20 s: "too long to judge in time - write the file with the Write
   tool, or split the command". Its cost on the record: the five commands, each a big file a role wrote through a
   heredoc, refused; the Write tool's content goes through the guard's write rules instead (their time on 36,502
   characters to be measured in the plan). How the deadline is kept is the architect's question: an alarm signal may
   not stop a long regex match, so the judging may need a child process that is killed at the deadline.
B. A LONGER LIMIT: the hook's `"timeout"` from 15 s to 60 s (.claude/settings.json; setup_project.py writes it for
   every project). All five judged today, each waiting up to 27 s first; still open past 60 s, and no bound on how
   slow the guard grows.
C. A FASTER GUARD on long commands: profile and fix the rules that grow with a command's length (the verifier's
   profile: a spread over many rules; the architect's bisect, fb81b3d..3f7011b). Open-ended; still open past 15 s
   until every rule is fast. Worth doing after A or B, as its own piece.

## The reviewer's answer (Board #104 A, 2026-12-17 15:52)

"A and todo faster guard. also - why are we still getting heredocs? all should use edit". So: fail closed, its own
plan (the next after #103's piece, Board #103 A); C, a faster guard, on the to-do list, its turn not set.

WHY HEREDOCS (a grep of `cat`/`tee` `>` or `>>` a file `<<` a word, over guard-measure's extracts of both records):
nothing steers a role off them. The guard refuses an in-place edit of a tracked file (`sed -i`, a script writing
it) and names the Edit tool, but lets a heredoc write any file; and the Edit tool changes only a file that exists -
a new file is the Write tool's, which no brief names. On the record:

| | commands | a heredoc into a file | into a scratch path | a .md/.txt | code (.py .sh .js .html .json) | other |
| --- | --- | --- | --- | --- | --- | --- |
| the first project | 245,730 | 16,092 (6.5%) | 11,368 | 1,947 | 2,187 | 590 |
| Mishmeret | 30,427 | 1,219 (4.0%) | 996 | 41 | 98 | 84 |

By role, the first project: girsa-builder 5,335, girsa-verifier 4,126, girsa-operator 3,391, girsa-architect 1,285,
girsa-ui-steward 1,239; Mishmeret: mishmeret-builder 810 (mostly its Board message files in the scratchpad),
mishmeret-verifier 180, mishmeret-operator 136. The five slow commands are this class: big files written through
Bash (a design note, a scratch script, a code file appended to with `cat >>`). The extracts carry no time, so how
many are recent is not measured here.

FOR THE FIX'S PLAN: "all should use edit" as a guard rule - a heredoc that writes a file refused, naming the Write
tool for a new file and the Edit tool for an existing one, every role, both projects. A heredoc fed to a program's
stdin (`python3 - <<EOF`, `git commit -F - <<EOF`) writes no file and is not this rule's (it is also slow when
long: named, its own question). Its cost is the table above, measured again at the build by rule 45.

## The fix (Board #104 A): its design

1. THE GUARD KEEPS ITS OWN DEADLINE. main() judges in a forked child (`_judged_within(DEADLINE, judge)`) and waits
   for it at most DEADLINE seconds; past it the child is killed and the call refused: `refused by the role guard
   [too-long]: the guard could not judge this call in 12 s, and past the hook's limit it would run unjudged - write a
   big file with the Write tool, or split the command`. A child, not a signal: a signal's handler runs between
   Python's steps, and one long regex match is a single step. DEADLINE = 12, under the hook's 15 (setup_project.py
   writes 15; a test ties the two). The child's own fault stays [guard-fault], as now. Without fork (Windows, #950)
   it judges in-process with no deadline, as today - named. pi's extension (20 s) now gets the guard's refusal first.
2. A HEREDOC THAT WRITES A FILE IS REFUSED (the reviewer: "all should use edit"): `cat` or `tee` writing a file
   (`>`, `>>`, `tee F`) from a heredoc, refused [heredoc-write] for every role, naming the Write tool for a new
   file and the Edit tool for an existing one. A heredoc fed to a program's stdin is not this rule's.
3. A FASTER GUARD (C): on the to-do list, its turn not set (the reviewer's "todo faster guard").

THE PROTOTYPE (notes/guard-timeout/deadline-patch.py on a scratch copy of main a02a8cf; alone.py, each command alone
through the guard's main(), the machine 52 to 70% idle):
- The six slowest commands on the record, 14.7 to 33.0 s on main in this run (11.2 to 26.9 s in step 1's - the time
  is the wall's, so a busy machine pushes a command past the deadline): each refused [too-long] at 12.10 to 12.13 s.
- Ordinary commands, every 97th of Mishmeret's from 3,000 (62) and every 1,999th of the first project's from 20,000
  (111): no exit status changed; the added time a median of 0.00 s, at most 0.03 s and 0.06 s on one command (the
  fork; the child's judging the same).
- The first build of the prototype named its function `_within`, which role_guard.py already defines (a path inside
  folders): 32 of the 62 ordinary commands faulted [guard-fault] in the child. Renamed `_judged_within`; the build's
  test runs main() on ordinary calls and compares their decisions with check()'s.

THE COST ON THE RECORD: the five commands over 15 s alone and any over 12 s on the machine of the moment (step 1:
one more alone at 11.17 s; in this run 14.73 s). The heredoc rule: 16,092 of the first project's commands and 1,219
of Mishmeret's would be refused had it stood (the table above); every role writes a file with the Write tool
instead, which the briefs name (a REQUEST to the operator at the landing).

## Questions for mishmeret-architect

1. The deadline by fork in main() - or the hook's own wrapper (`.claude/hooks/role_guard.py`, the shim) running the
   guard as a child with a timeout, the guard itself untouched?
2. The heredoc rule: only `cat`/`tee` into a file, or every command whose stdin is a heredoc and whose stdout goes
   to a file (`python3 - <<EOF > f`)? A heredoc into a program with no file (`python3 - <<EOF`) is left alone.

## Files

- notes/guard-timeout/hook-timeout.sh - step 2's probe.
- notes/guard-timeout/alone.py - step 1's timer; one.py - one command's exit status and stderr.
- notes/guard-timeout/deadline-patch.py - the deadline's prototype.
- The build: mishmeret/role_guard.py (main's deadline, the heredoc rule), tests/test_guard.py, README.md,
  docs/REFERENCE.md; the briefs' Write line by REQUEST to the operator.
