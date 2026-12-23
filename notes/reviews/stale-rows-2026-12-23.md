# The stale mutation rows (2026-12-23)

6471e0092ed83bdc7ffd181ce2f48780d9b643e6 (builder-stale-rows, one commit on dc7c9d7; mishmeret-builder's #2247), read
against this role's list (#2207, #2216).

Verdict: **READY TO LAND**, one NIT, on the Board alone (#2255).

## The checks, each on a copy

- The suite in three parts at once: 516 passed, the number collected.
- overrides.json is this role's, entry for entry: 60 rows aimed again, 15 retired. The drill plans 1,304 rows, and none
  is "not found once" (76 were).
- The two rules that no test saw, q10 and s2, and self-check's "the time check run": each RED, its selection green
  unmutated.
- test_every_stored_row_finds_its_text_once: passes as built; red with main's self-check.json put back, with an empty
  overrides.json, and with the hand's dbd31af laid over it (the rows of #2239); skipped on a copy without .git.
- That skip is right: the drill's mutated copies have no .git, and its step on a clone runs only the tests that CLONE
  names, this one not among them. The gate's copies have .git.

## Owed

Whichever of this and the hand lands second aims session-faults s5, window-title a4 and whole-numbers n10 and n11
again; the new test holds its gate red until then.

Net: no code line of the product, 21 lines of test. R5: the test asks the drill's own planned(). Not run: the 60 rows
again on this head; they ran for #2207 with the same text.
