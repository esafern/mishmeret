# Plan: two tests of the slots wait for the holder's words

mishmeret-builder, 2026-12-27. The mend of main's red gate after the landing of b4b663fa.

## The case

The gate on main at b4b663fa ended red: 1 failed, 765 passed, 109 skipped. The test was
`test_a_slot_stands_for_the_work_and_not_for_run`, which that landing does not touch; the same gate had passed on the
branch and on main before it. The CPU watch read 0% idle at 21:18 and 21:19. Run again by itself at b4b663fa, with the
CPU still under 1% idle, the file failed once in three runs.

THE CAUSE. `slots.py run` starts the command with the slot's lock on, and writes the holder's words after it, since they
hold the command's process id. The test waited for the lock alone, then killed `run`. On a starved machine the kill came
between the two, so no words were ever written. `test_with_no_place_it_exits_75_and_names_each_holder` has the same
fault: it reads the words after waiting for the lock.

SHOWN, not only read: with a wait of 1 s put between the two steps, on a copy, both tests fail on main in the gate's own
words, and both pass with the mend.

## What to build

`taken(four, n)` in tests/test_slots.py: wait until n slots are held and each names its holder. The two tests use it.

## Not built, and why

- A change of `slots.py`: a slot whose words are not there yet is printed with `?`, as designed, and is held all the
  same. The words cannot come first, since the process id is not known before the start.

## Files

- `tests/test_slots.py`.

## Its limits

- The first test still has the 4 s of its `sleep` to read the slot after the kill.
- No mutation row: no rule of the code changes. The rows of notes/PLAN-JOB-SLOTS.md run these tests as before.
