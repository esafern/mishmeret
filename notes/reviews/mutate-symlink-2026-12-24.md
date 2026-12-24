# mutate.py copies a link as a link (#2320, #2319): the build, checked at 94dc196b (2026-12-24)

operator-mutate-limit at 94dc196bca5bf0a8ee41ae4290a8b01c4db81c69 - one code commit (94dc196b) past 96c9468b (the time
limit, V453), two notes commits between; both code commits land together. A small in-lane fix; plan and build together.

The case (#2319): mutate.py's `copytree` followed links, so each row copied the text behind them - a worktree's link to
a credentials file put that text in the scratch. The builder confirmed it on a placeholder.

Verdict: **READY TO LAND** (#2320), one NOTE (not blocking).

## What it does
`copytree(..., symlinks=True)`: a link is copied as a link, so what is behind it is not copied. A row whose own file,
resolved, is outside the copy is refused (`realpath` then `startswith(realpath(work)+sep)` -> ValueError) before any
write, since it would change the original; a link to a file inside the tree still writes the copy's own file. One test,
two self-check rows.

## What I ran, on a clone at 94dc196b
- tests/test_guard_measure.py and tests/test_mutation_drill.py: 9 passed.
- self-check.json: 26 rows, each RED, the baseline passing first (c30/sc_check.sh). The two new rows RED at their own
  assertions: "a link copied as a link" (symlinks=True->False) at "the text behind a link was copied"; "no row written
  through a link" (the guard removed) at "DID NOT RAISE ValueError".
- The case (the new test, read and run): an outside-leaving link is copied as a link, its text absent from the copy; a
  row on an inside link mutates the copy's own file, the original unchanged; a row on the outside link raises
  ValueError, the original untouched.

## NOTE 1 (the operator's question, "is that enough?")
Enough to land. #2319's leak was the text copied into scratch, which symlinks=True closes. The residual - a selected
test that itself writes or reads through an outside-leaving link now touches the original, where it once touched a copy
- reaches nothing today: the sweeps' selections run against placeholder trees in tmp_path, not the copy's
outside-linking paths (.claude/briefs, the shipped skills, a project's credentials link). The operator named it in the
docstring. Revisit if a selection ever traverses such a link; the stronger fix then is to drop outside-leaving links
from the copy entirely, at the cost of a test that reads an outside-linked file as input.

## Size
mutate.py +7/-3 (the product), self-check.json two rows, tests/test_guard_measure.py +30. No second path for an
existing one. Not run: the whole suite (the gate's); a tree with a link to a folder; Linux.
