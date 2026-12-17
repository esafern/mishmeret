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

## Step 1: the commands over 15 s - PENDING

The candidates: rule 45's run for B (notes/PLAN-SCRIPT-BEHIND-WRAPPER.md), main's guard (05ffece; role_guard.py is the
same at c241aae) on both whole records, each command's judging time recorded (a scratch copy of guard-measure's
decide.py). Four processes ran together, so those times are an upper bound. Each command over 10 s there is then timed
alone through the guard's own main(), one process at a time (notes/guard-timeout/alone.py).

## Files

- notes/guard-timeout/hook-timeout.sh - step 2's probe.
- notes/guard-timeout/alone.py - step 1's timer.
- This plan. No code changes: the fix is planned on these numbers and put to the reviewer.
