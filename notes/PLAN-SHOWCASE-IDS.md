# Plan: the showcase's three stories, each its own commit (the reviewer's Board #143 A)

The verifier's request #1684 (its NIT 1 on the showcase, notes/reviews/demo-showcase-2026-12-14.md, in
mishmeret-verifier). After it lands, mishmeret-operator retakes docs/board.png (#99 A; told in a copy of #1684).

## The case

`demo.py --showcase` tells three stories with one commit id. Measured on main 19c38a7 (scratch sc/showcase-main.txt,
the kept project's board.jsonl): the builder's request "a check of the greeting's locale option at c3f3d66", the
verifier's corner "checking the greeting's build at c3f3d66" and the operator's "pinned main at c3f3d66" - after the
landing the builder's tree and main are one commit, and day() read both. The page, and so docs/board.png, shows the
landed commit, the build under check and an option still being built as one.

## The design

day() makes two commits on the builder's tree after the landing, never landed: "the greeting's build" (the verifier
checks it) and on it "the locale option, begun" (the builder's request names it). Each appends a comment line to
app.py and commits with `git commit -am`, as the demo's other git steps run. The words take `{build}`, `{head}`
and `{main}`; main stays the landed commit. Without pytest the landing is skipped and the two commits still differ
from main.

The prototype (the change itself, scratch sc/showcase-new.txt): main c132563, the verifier's build 1bb07e1, the
request's 29707e7; the builder's tree's log 29707e7, 1bb07e1, c132563.

## Files

- mishmeret/demo.py: day()'s two commits; DAY_END's verifier line takes `{build}`.
- tests/test_visitor.py: the showcase's test reads the three ids from the operator's corner, the verifier's and the
  request, asserts them apart, main's HEAD the landed one, and the builder's tree's last three commits in order.
- notes/demo-showcase/mutations.json: c16-c18 (the showcase's rows file; its manifest entry unchanged).

## The build

- The visitor tests: 11 passed.
- EACH CHANGE RED WITH IT TAKEN OUT: c16 (the verifier's corner names the request's commit), c17 (the request names
  the build), c18 (no commits of the day's own) - each RED at the three-ids assert, run on a `git clone -s` of the
  worktree with the two changed files copied in (scratch sc/mut_clone.py -> mut-sc2.txt), since the showcase's test
  skips on mutate.py's copy without .git; the drill's CLONE list already reruns it on a clone. A first c18 (the
  commits made on main) was red for another reason - the demo stopped, nothing to commit on main - and was replaced.

## Not in this piece

- docs/board.png's retake: the operator's, after the landing.
