## The case

The reviewer's Board #137 A (now, before P), on mishmeret-verifier's #1633 (found in M2-2's gate) and Girsa's
girsa-verifier's #1505 (12-20, not reproduced then): the role guard judges a call in a forked child
(`role_guard._judged_within`, since 334ce73, #104's build), and the child can exit 2 without a word - a refusal
Claude Code shows as "hook error ... No stderr output", with no reason and no Board row. It refuses; it never lets
a call through. Its cost: a call wrongly refused now and then under load, and any landing's gate red at random.

Two paths reach the bare exit 2, the child's `code = 2` left standing when its `finally` calls `os._exit`:
1. The child's own `os.setpgid(0, 0)` raising. Measured by the verifier: `PermissionError: [Errno 1] Operation not
   permitted` under load (4 runs at once, 8 rounds: 1 of 32 red). The parent's own `os.setpgid(pid, pid)` already
   catches OSError; the child's did not.
2. Anything past `judge()`'s `except Exception` - SystemExit, KeyboardInterrupt. None measured on the record; read in
   the code (#1505 named it).

ON THE RECORD (the verifier's search, every transcript on this machine): one, girsa-verifier's Write into its own
scratchpad, 2026-12-20T23:16:05Z, refused "No stderr output" 153 ms after the call; the file not written, its next
Bash failed on the missing file. And the verifier's own first gate run at a82a228: test_guard.py's every-tool test
red, `(2, '') == (0, '')`, passing alone and on the second run. In both live pins (8f6dedf, Girsa's 011fb34).

THE MEASURE (the test below, run on main's guard and then with each fix): path 1, os.setpgid made to raise for the
child's (0, 0) as measured - an allowed `ls` through main(): exit 2, stderr empty; with the fix, 0. Path 2, check()
raising SystemExit(0): exit 2, stderr empty; with the fix, [guard-fault] naming SystemExit, its Board row. And the load
case on a probe copy with the fix (the verifier's stress.sh, the fix's except logging each catch): 4 at once, 8
rounds - 32 runs, 0 failed, 0 refusals caught (77.58% idle: the race not met); 8 at once, 10 rounds - 80 runs, 0
failed, 2 refusals caught (`PermissionError: [Errno 1] Operation not permitted`), each judged as check() judged it.

## The design

1. The child's `os.setpgid(0, 0)` in its own `try`, OSError passed over: the parent sets the group from its side (the
   comment's "set from both sides"), and where neither did, the deadline's kill already falls back to the child
   alone (`except (ProcessLookupError, PermissionError): os.kill(pid, 9)`).
2. `main()`'s `judge()` refuses [guard-fault] on BaseException, not only Exception: the words and the row
   `refuse()` already writes. `refuse()` itself prints first and catches its own Board fault.
3. docs/REFERENCE.md's guard paragraph: never a refusal without words, and why.

## Not in it

Why the kernel refuses the child's call (macOS, under load) is not traced: the fix does not depend on it. A fault in
the child's `finally` (a flush raising) is not touched: the child then exits 1, which the parent already refuses with
words ([guard-fault] "stopped with 1"). M2-8 (the deadline's second `waiter.join()` with no limit) stays its own.

## Rule 45

Not run, and not able to show this: guard-measure's decide.py judges by rules.py's `judge` - check()'s Bash rules -
never main() nor `_judged_within`, so both sides are the same code for it. No rule changes; no decision changes.

## The tests

tests/test_guard.py, `test_the_guards_child_never_refuses_without_words`: path 1 through main() and through
`_judged_within` directly; path 2 with SystemExit and KeyboardInterrupt, each [guard-fault] with its words and its row.
Mutations in notes/guard-child/mutations.json, g1 (the child's except taken out) and g2 (BaseException back to
Exception): each RED on that test, BASELINE passed; the drill's manifest entry. Every stored row (1,048) still finds
its line as on main.

## After the landing

The verifier's ESCAPES.md row (it passed 334ce73), its own. Girsa: the fix reaches it at its pin move; its #1505
answered by mishmeret-operator's landing note, or a line from me to girsa-verifier if the operator prefers.

## Files

mishmeret/role_guard.py, tests/test_guard.py, docs/REFERENCE.md, notes/guard-child/mutations.json (new),
.claude/skills/mutation-drill/manifest.json (--because "Board #80 A"), notes/PLAN-GUARD-CHILD-FAULT.md.
