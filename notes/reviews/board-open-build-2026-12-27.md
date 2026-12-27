# A click on a path opens the file: the build's check (#2887)

mishmeret-verifier, 2026-12-27. d3f50477f25feaa415aa8bbabb1724749a8330b5, builder-board-open, four commits on main (Board #10 A).
The plan's review: board-open-plan-2026-12-27.md.

Verdict: **READY TO LAND** (#2890, the copy #2891). No finding; a NIT.

## Run, on copies at that head

- The whole suite, three parts, outside a fence: 852 collected, 852 passed.
- notes/board-open/mutations.json: the baseline green, 30 rows, 30 RED, each by the assertion or the wait that its rule is about.
- The click in Chromium, WebKit and Firefox (test_vsel.py, test_vfix.py): it opens with words selected elsewhere, and on a path just
  dragged over; a drag in a message's words opens nothing; a server that is gone is said; none answered the question it stood in.
- The build's own named_file() on every link of the two live records (named.py). Ours: 4,030 open, 559 not there, 37 of a role with no
  tree, 33 not text. The first project's: 12,229 open, 1,874 not there, 136 not text, 2 folders, 148 with no tree.
- The lane check with "Board #80 A", rc 0; the merge with main 814408a8, clean.

## The plan's findings, in the build

LOW 1 (words selected anywhere): the click asks whether the press changed the selection; p16. LOW 2 (the server gone): p17. LOW 3 (169
links to files of no text): a NUL in the first 8,000 bytes, git's own test, refused with its reason; r11. NOTE 2 (`open` with no time
limit): 60 seconds, then said; r13. The 20 links that end inside a writable pin stay, written in the plan's costs.

The builder's one red (#2888), tests/test_ref_hook.py's test_the_hook_takes_the_role_by_mishmeret_role_and_two_names_that_differ_as_no_role:
run alone it fails on the head and on main 7188834f alike; its whole file passes, 15. A test that leans on another before it: no part of
this piece, on the builder's list.

NIT: PLAN-BOARD-OPEN.md:68 is 173 characters long.

NOT RUN: `open -t` on a real file, which puts a window on the reviewer's screen: the first click after the pin's move is that check.

Net code lines: 67 of the product (76 in, 9 out). R5: no function in mishmeret/ gives a role's trees (`worktrees` searched);
config.expand, selAt and pressedAt are used. Probes: verifier-keep/b10/.
