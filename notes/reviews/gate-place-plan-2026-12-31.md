# Where a landing's copies are made: the plan's review (#3109)

mishmeret-verifier, 2026-12-31. notes/PLAN-GATE-PLACE.md on main 2d6e92a5, with its private half; the third place of Board #234, its turn #235 A. This review says what is built
and no more (#3084); the rest is in a private file on this machine, which the verdict names.

**READY ONCE REVISED**: one MEDIUM, two LOW (one of them in the private half), two NOTES. The measure asked for: no test differs between the two places.

## The case

Read in the private half and in my own finding there. The reviewer put it before 1.0 (Board #234, #235 A).

## The builder's three questions

1. The place: closed. 15 ways to change a copy there or the place itself, tried from inside each of the two fences that we start: 15 refused in each. Nothing above it is a repository or
   a project (`git rev-parse` from it finds none), so a test that looks upwards finds the copy's own.
2. The cost: right that no sweep is planned, and wrong in when it comes: LOW 1.
3. Built inside the fence: yes. tests/test_guard.py sets `fence.inside` by hand already (:2720, :2744), and a placeholder home lies in scratch. What it cannot show inside is MEDIUM 1.

## MEDIUM 1: the suite's own landings would leave their copies in the reviewer's folder, for good

The landing tests run land.py on placeholder projects with the real home. One of them cuts a landing short in its copy's removal, by design
(test_land_py_stopped_releases_the_hold_and_leaves_nothing_staged), so each run of the suite leaves one folder. Today that is in the temp folder: 1,477 of them there now, the oldest of
12-17; macOS clears their files after three days and leaves the bare folders.

Run: the plan's one argument on a copy, outside a fence, tests/test_guard.py's landing tests (31 passed): one folder left in the new place, 440 KB, which nothing clears. A
gate outside a fence runs the suite three times. The builder's own runs cannot show it, since a landing in a fence keeps its place.

If never fixed: `~/Library/Caches/mishmeret-land/` fills with the tests' leftovers, and a real one is not seen among them.

A mend, run: the tests get a folder of their own as they do for the slots (`MISHMERET_TEST_SLOTS`, slots.py:45 and tests/conftest.py:104): the same 31 tests passed, none left in the
new place. The plan's own test, "empty after one that was stopped", then has to say which stop it means (LOW 1).

## LOW 1: a stop leaves a copy, not a kill alone

The plan says that a landing "killed outright" leaves its copies. A stop of Claude Code's is SIGTERM, then SIGKILL about 1.5 s later (land.py's own comment at the removal); a copy of our
main clone, its state folder left out, took 5.4 s to remove (94,817 files). So a landing stopped in its last gate leaves most of one. No real landing has left one since 12-17: the temp folder
holds the tests' bare folders from that day on, and none of a real landing's. REFERENCE.md's sentence should say "stopped", and somebody should be told: the private half has why, and
what I ask for.

## NOTES

- NOTE 1. `fence.made` already makes a folder and refuses a link in its place; use it, no new one (R5). The condition "outside a fence" is `_record_folder`'s.
- NOTE 2. Apple's File System Programming Guide: "the system may delete the Caches/ directory to free up disk space". A gate whose files went would end red or be refused by the comparison with
  main, by its reading, not run. "macOS does not clear that folder by itself" is right about age alone.

## The measure

The whole suite outside a fence, at main 2d6e92a5, in the temp folder and in `~/Library/Caches/mishmeret-land/` at the same time: 934 collected, 934 passed in each, none skipped, no test
with another outcome. By the gate's own `run_pytest` and its record, started from another tree; each tree the main clone copied whole as the gate's last copy is, its state folder left
out; two parts in each place. So nothing has to be mended for the place itself.

## Not run

A real landing by the new code; the frozen copy with the state folder in it; another volume; Linux.
