# Plan: a landing's two suites, one after the other under pressure

mishmeret-builder, 2027-01-01. Board #246 A ("Build it now, when under pressure"), which joins #244's second landing.
Plan and build go to the verifier together.

## The case

A code landing runs the branch's whole suite and main's at the same moment. The reviewer's rule of this morning, one
heavy run at a time on this Mac, is kept by a shared lock, and the lock cannot part two suites inside one landing. The
item's record: macOS's memory level at 2, a warning, with low resource mode off; the first project's operator measured
about 2.3 GB for each of its two suites.

## The change

`_gate_beside_main` in land.py asks `pressure()` once, when both copies are made and before either suite begins.

- **Pressure** is low resource mode on, or macOS's memory level over 1 (`kern.memorystatus_vm_pressure_level`: 2 is a
  warning, 4 critical).
- **Low resource mode** is read from `cpu_watch.json`. One project's config runs the machine's watch, so the file is
  looked for on this project's Board and on that of each project in `projects`; else the first project's landings,
  whose Board has no such file, would never see it. A reading older than `board.CPU_STALE` (150 s) is not one.
- **A machine without one of the readings** goes by the other. With neither (Linux, and no watch) the suites run side by
  side, as today. A reading not made is said, "not read".
- **Under pressure** the branch's suite runs first and main's after it. A red branch stops there: main's, which could
  change nothing, is not run. Otherwise they run side by side.
- **The landing says** which way it ran, and both readings.

A fault older than this piece, in the same function (#3171, LOW 1): side by side, a stop after the branch's suite had
ended and before main's had was not acted on until main's had run to its end. The wait for main's now stands where a stop
ends it.

What stays: both suites whole, the comparison test by test, a red one stops the landing, a stop kills what runs. In
the sequence main's suite has no thread of its own, so a stop there goes up as a stop and is not told as main's fault.

The third run, main after the merge, was always alone. The pressure is not read again in between: a landing that began
side by side stays so.

The cost: a landing under pressure holds main longer, by up to one suite. A hold has no time limit.

## Files

- `mishmeret/land.py`, `tests/test_guard.py`
- `README.md`, `docs/REFERENCE.md`, `mishmeret/skills/mishmeret-landing/SKILL.md`
- `notes/two-gates/mutations.json` and its row in the mutation drill's manifest (Board #80 A)

## Measured

14 rows, each red at its own promise. Inside my fence both readings are made: the level by `sysctl`, the watch's file.
Not run: a landing of the first project's; Linux.
