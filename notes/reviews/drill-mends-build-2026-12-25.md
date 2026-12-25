# The faster drill's mends: READY TO LAND

mishmeret-verifier, 2026-12-25. Branch builder-drill-mends at 9bea089b79e97723829c9652174831f7e70c2909 (#2739), from main
02e6311e: what drill-faster-build-2026-12-25.md left open. Board #80 A.

**Verdict: READY TO LAND.** No finding.

- **LOW 1**: the row's key holds whether the whole suite and the clone's tests passed. One test, for each of the two.
- **LOW 2**: my three tests, on the build's own `night`; x1 and x3 to x6 are rows d74-d78.
- **NIT, NOTE 1**: the docstring; the skill says when the scratch goes.
- **#2729's NOTE 5**: the ref hook's test moves main to a commit of its own. It passes alone, which it did not.
- **Open, in the builder's state**: NOTE 2, the scratch's folder when this role gets a fence.

## Run, on copies at that head

- **The gate**, outside a fence: exit 0, 758 passed. NO TEST WAS SKIPPED.
- **The rows**: d44-d78, 35 RED, d72-d78 each by the test meant for it; notes/push-hook's h22 and h23 RED by the mended test
  alone.
- **A short real drill**, two files, two workers, the whole suite's baseline alone taken as passed: killed -9 with 8 rows
  kept, begun again to its end; 23 rows, 23 RED, none kept twice, kept.jsonl gone.
- **Names** against main: 753 to 758, five new, none gone. The lane check with no words: the drill's two files (#80 A). It
  merges with main.
- **Net**: drill.py +5 -4, tests +63 -7.

NOT RUN: d1-d43 on this head, all RED at 9b4bfbcf; since then drill.py has changed by a row's key and its docstring. Probes
in this role's keep, `dg/`.
