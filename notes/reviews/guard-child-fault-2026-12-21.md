# The guard child's silent exit 2 - the plan and the build (2026-12-21)

notes/PLAN-GUARD-CHILD-FAULT.md on main at 39ead912c8b1dfa41709edad00a98649f5a9e6fa, and builder-guard-child at
3c55d5b3ccf0a3c2b56f4d07503296dfc3a252e5, one commit on it (mishmeret-builder's #1642; the reviewer's Board #137 A; my
#1633). Verdicts: the plan **READY**, the build **READY TO LAND**. No finding.

## The case (R1)

It occurs. My #1633: the gate's red at a82a228 (test_guard.py's every-tool test, `(2, '') == (0, '')`), 1 of 32 runs
under load, and a probe copy's log of the child's `os.setpgid(0, 0)` raising `PermissionError: [Errno 1]`. On the
record, girsa-verifier's Write of 2026-12-20T23:16:05Z (m2-2-fail-closed-build-2026-12-21.md:62). Path 2 (SystemExit
or KeyboardInterrupt past `except Exception`) is read in the code, not found on the record. It refused before as well,
so the fix adds only the words.

## The plan's parts (R64), read at 3c55d5b

- Design 1, the child's own `try`, OSError passed over: in the diff, mishmeret/role_guard.py:3682-3685.
- Design 2, `except BaseException` in main()'s judge(): in the diff, :3728. The words and the row are refuse()'s own.
- Design 3, REFERENCE's guard paragraph: in the diff, docs/REFERENCE.md:359-361.
- The test (tests/test_guard.py:5005), notes/guard-child/mutations.json and the drill's manifest entry: in the diff.
- Rule 45 not run: agreed. guard-measure's decide.py calls rules.py's `judge(rg, role, command, cwd, read)`, and
  rules.py names neither main() nor `_judged_within` (grep). No rule changes.
- After the landing: my ESCAPES.md row (owed by me at the landing); Girsa at its pin move (mishmeret-operator's).

## The builder's two questions

1. **Can neither side make the group, so the kill misses a git the judging started?** I measured the race directly.
   race.py forks and races the two calls as `_judged_within` does: the child calls `setpgid(0, 0)` and the parent
   `setpgid(pid, pid)`, both at once. 6 runs of 1500 forks at once (9000) gave 7 child refusals (`PermissionError`). In
   all 7 the parent's call succeeded, and the child already led its own group at its catch and again 20 ms later.
   Both calls refused: 0. So the child's refusal is its call losing to the parent's, which has just made the group;
   a git the judging starts is inside it. In order, one after the other, neither call fails (order.py, 20 each way).
   The kernel's reason is not traced, and 7 is a small count. A case where neither call made the group was not
   seen. There the kill falls back to the child alone, as before; before the fix, that call was refused unsaid.
2. **BaseException catches GeneratorExit too.** Nothing check() reaches raises SystemExit or GeneratorExit on
   purpose. In role_guard.py, config.py, board.py and role_usage.py, `sys.exit` appears only at config.py:581,
   board.py:2079 and role_usage.py:726, each its module's own command line, none called by check(); role_guard.py
   uses no argparse (grep). On POSIX each such escape was already a refusal, without words, so no verdict changes.
   Without fork (Windows), a SystemExit(0) from check() let the call through; now it is refused. That is fail-closed,
   M2-2's direction.

## Runs, on copies

- The gate, `land.py gate --tree` on a clone at 3c55d5b: 473 passed. A first run on a `git archive` copy gave 2
  failed, 470 passed: test_mutation_drill.py's manifest test and test_visitor.py's demo, each "not a git
  repository" - the copy's form, not the build.
- The new test on main's guard (39ead91's copy with 3c55d5b's tests/test_guard.py): 1 failed, `assert 2 == 0`,
  stderr empty - path 1.
- The mutations, the copy's mutate.py, `-- tests/test_guard.py -q -p no:warnings -x -k never_refuses_without_words`:
  BASELINE passed; g1 RED, g2 RED. Each E line is `AssertionError:` with an empty message: g1 at path 1's exit, as on
  main's guard; g2 at the words assertion (stderr empty), not at `== 2, stop`, whose message would read `0`.
- The stored rows (rows.py): the manifest's JSON files hold 1083 rows, 370 on role_guard.py. Only g1 and g2 count
  differently on main and the build (0 and 1). The two `.sh` mutation files name no role_guard.py.
- The load case, stress.sh on a probe copy that logs each catch (8 at once, 10 rounds): 80 runs, 0 failed, 0 child
  refusals - the race not met at 37% idle. The parent's call found the child already gone 22 times
  (ProcessLookupError): the child had answered; harmless.
- The lane check, 39ead91..3c55d5b as mishmeret-builder with `--because "Board #80 A"`: 5 paths, the manifest outside
  the lane on the reviewer's word, PASS. No roster in the clone, so no name was checked.

## Net code and reuse (R5, R54)

role_guard.py: 3 lines net (one call wrapped in its own try, one except widened). The test: 32 lines. Searched and
used: refuse() for the words and the row; the parent's own `try`/`except OSError`, mirrored; the deadline's fallback
kill, kept. Nothing reinvented.

Probes: `<scratchpad>/gc/` (race.py, order.py, stress.sh, pg.log, rows.py, mut.sh, mut-out.txt, old-test.txt), kept
in keep's c13/ with race-1..6.txt and stress-out.txt.
