# Plan: tests that wait for the event, not for a time

mishmeret-builder, 2026-12-28. mishmeret-verifier's LOW and NOTE of #2971; the turn is mishmeret-operator's (#3057).

## The case

One test of the slots that measured by time turned main's gate red on 2026-12-27 (notes/PLAN-SLOTS-TEST.md), at 0% idle.
Three more of the kind stand, two in the same file and one of the fence:

- `test_a_wait_ends_when_a_place_is_free` holds the slots for 2 s, in which two programs must start;
- `test_a_slot_stands_for_the_work_and_not_for_run` has 4 s to read a slot after its `run` is killed;
- the fence's "a slot, its words written" reads the words 1 s after the command's start.

SHOWN: with each start of `slots.py` slower by 2.5 s the first fails on main and passes here. With the words written
2.5 s late the fence's line fails on main and passes here. The second was not seen to fail.

A fourth, no matter of load: `test_the_hook_takes_the_role_by_mishmeret_role_and_two_names_that_differ_as_no_role` fails
whenever it is run without the tests before it, since the tag it moves then stands where it is moved to.

## What to build

1. The two tests of the slots hold them with a command that ends when the test says so: once the waiting job has said
   that it waits, and once the killed `run`'s slot has been read. The first then waits 2 s in vain, and must have said
   so once: with the slots freed at its first word, a job that says it at each look passed (row s20, green on the
   first build).
2. The fence's line looks for the words until they are there, 100 times at most.
3. The ref hook's test moves its tag to a commit that it makes.

## Not built, and why

- Longer times in place of the waits (`sleep 5`, tried by the verifier): a margin, and 3 s more at every gate.

## Files

- `tests/test_slots.py`, `tests/test_fence.py`, `tests/test_ref_hook.py`.

## Its limits

- The time limits that end a hung test stay (10 to 60 s): a machine slower than those is red still.
- No mutation row: no rule of the code changes. The rows of notes/PLAN-JOB-SLOTS.md run the slots' tests as before.
