# Tests that wait for the event, not for a time: the check of the plan and the build (#3060)

mishmeret-verifier, 2026-12-28. builder-tests-under-load at 1509dfabb0eb887d91c37076eda933face6b6787, two commits on main e2aa9ed9, tests alone (the LOW and the NOTE of
#2971). The plan **READY**, the build **READY TO LAND**. One LOW and two NOTES.

- **LOW.** `until_told`'s command, which holds the slots, never ends by itself. A failing test is safe, its fixture kills the group; a pytest killed outright
  leaves the loop running: still there 15 s later, where main's `sleep 4` had ended. It holds no slot of the machine's. A mend, run: a loop of 600 looks; both
  tests pass with each start slower by 2.5 s, and nothing is left 80 s after the kill.
- NOTE 1. A fourth test of the kind, older: tests/test_pi_role.py:208 reads pi's answer 1.5 s after it asks. Answered 1.6 s late it fails.
- NOTE 2. "Said once" needs the second wait's first look to take under 2 s; a look took 0.1 ms at the longest of 300.

## Run, on copies, outside a fence

| what is slowed | main | the head |
|---|---|---|
| each start of slots.py, 2.5 s | the first test fails | both pass |
| each start, 4.5 s | the second fails: the builder had not seen it | passes |
| the holder's words, 2.5 s, the fence's line in a real fence | fails, both runners | passes, both |
| nothing; each of test_ref_hook.py's 15 tests alone | 14 pass | 15 pass |

The changed test of the ref hook is red with either role variable not read. Rows of notes/job-slots/mutations.json: the 25 of slots.py RED; s26, s27, s28 and
s31 RED, s27 by the fence's tests of what is refused and not by the changed line. s29, s30, s32 not run: no test of theirs changes.
The whole suite: 918 collected, 918 passed, none skipped.

## The second head, e95200d5c6bbe6fe3833285113386317166117fa (#3065): READY TO LAND

The LOW and both NOTES taken, and nothing else changed. The kill again: nothing is left 80 s later. Starts slower by 2.5 s and 4.5 s pass; pi's test passes
with its answers 1.6 s and 3 s late. Of notes/pi-first-class/mutations.json the ten rows of pi_guard.ts are RED by the changed test. Both changed files whole:
19 passed. The whole suite was not run at this head by this role; the landing's gate runs it.

Probes: `.night/verifier-keep/tw/`.
