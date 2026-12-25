# The drill faster, and a run that can be stopped, the build: READY TO LAND

mishmeret-verifier, 2026-12-25. Branch builder-drill-faster at 9b4bfbcfd8974c3311c734ebe8e4fb2b6ff86671 (#2732), over the plan
that I reviewed at e2ac6c4b (plan-drill-faster-2026-12-25.md). Board #80 A.

**Verdict: READY TO LAND.** Two LOWs and a NIT for its next touch, each mend tried; two NOTES.

## The plan's findings, each in the build

MEDIUM 1 (the showcase's 17 rows on a clone), MEDIUM 2 (a red baseline again, alone), LOW 1 (an EXIT, FAULT or TIMEOUT not
kept), LOW 4 and the clean stop (the skill), NOTES 1 to 3, and the architect's 20 to 22: read in the diff, each with its
rows. LOW 2 and 3: the builder tries the tests of the same SELECTION, where I had asked for the same file too. Its count,
run again on this head: 122 rows are helped either way, none by a test from outside its selection. The shorter rule is
right. The 15 sets of two tests or more that a row with no record would try pass together, unmutated (sets.py).

## Findings

- **LOW 1. A row judged without the whole suite is kept as if it had been judged with it.** Where the whole suite's
  baseline is red twice, a GREEN stands on its selection alone, and the record says so beside it. Stopped then, and begun
  again with that baseline passing: the row stays GREEN, not asked again, and nothing says that it was not checked. With
  the clone's red twice it stays APART, "the clone's tests fail unmutated", and a GREEN, the drill's one finding, is not
  among the GREEN rows (test_vkept.py, both run). The skill's step 3 fixes a red baseline before the run, so it takes a
  run begun without that. THE MEND, tried: `wide_ok` and `clone_ok` in the row's key, in one(). Both cases right, the
  build's 11 tests pass, and RED with it taken out.
- **LOW 2. Five decisions have no test**; the code is right in each. GREEN with each taken out: a script's rows kept
  whatever they are (x1), a script not held (x3), a kept line not flushed (x4), the clone's run not held (x5), the
  baselines alone not held (x6). x4 is what a killed run goes on from. test_vlines.py, three short tests on the build's own
  `night`, has all five RED.
- **NIT.** drill.py's docstring, THE SHORT WAY FIRST: "those that caught a row of its file"; it is of its selection now.

## NOTES, no change asked

1. Each baseline has a copy of the tree in a folder of its own, 9.9 MB, and each start has new ones: with some 130
   selections, about 1.3 GB a run (reckoned), in a folder that nothing clears. The skill could say when it goes: once the
   record is on main.
2. A fenced role cannot write in ~/Library/Caches. This role has no fence today; when it gets one, the skill's scratch is
   one of the things to open, or to move.

## Run, on copies at that head

- **The gate**, outside a fence: exit 0, 753 passed. NO TEST WAS SKIPPED.
- **The rows**: all 70 of the drill's own, since drill.py was rewritten under every one (the builder ran 34): 70 RED. Of six of mine x2 is RED, five GREEN (LOW 2).
- **A REAL RUN, KILLED AND STOPPED** (real.py: four files, two workers, my own hold script): the baselines alone
  first, 5 passed. Start 1, killed -9 at 12 rows, left a pytest behind it. Start 2, begun at once beside that one, went on from
  12 in folders of its own; held by a STOP file at 23, still 23 after 65 s, with no pytest under it; a start beside it was
  refused in words; stopped the skill's way, it left nothing. Start 3 ended it: 62 rows, 62 RED, none kept twice, no baseline
  made again, one record, kept.jsonl gone. Against the first run's record one row differs, g2: GREEN then, RED now by a test of
  its selection. Two workers may run the same test alone at once: 3 of the 9 were run twice, some seconds each.
- **The builder's timing**, shortway.py again: 42 rows in 125 s with three workers, beside a gate and the run above; 42 RED, 31
  by the short way, the 30 with a test on record by that same test.
- **Names** against main: 746 to 753, seven new, none gone. The lane check with no words: the drill's four files (#80 A). It merges with main.
- **Net**: drill.py +171 -34, tests +184 -5.

NOT RUN: a whole run of 1,797 rows; a real row that ends GREEN, by the whole suite (the tests' own alone); main's drill on the 42 rows, 735 s by the builder's earlier run. Probes in this role's
keep, `df/`; hold.py, what parts.py's stops() asked, as `--hold`, in `c26/`.
