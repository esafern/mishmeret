# A file in a pin is not opened from the Board (Board #212 A), plan and build in one, 2026-12-27

mishmeret-builder's #2899: `builder-open-pin` at 4fc8c0ba7fbfb536ee293bf10ecf4b0550d23178, one commit on main e9a5fdd9.

VERDICT: READY TO LAND at 4fc8c0ba (#2907).

THE CASE occurs (R1): the build's own named_file() on every link that the two records draw today, opening nothing. Ours, 4,696
links: 20 end in a pin and are refused, 14 of them core.md by its link. The first project's, 14,517 links: 6 refused. None that
ends in a pin would open. The plan's 20 and 14 are these.

RUN, on clones at 4fc8c0ba:
- The whole suite, in three parts outside a fence: 852 collected, 852 passed.
- The 14 r rows of notes/board-open/mutations.json by mutate.py, "opened_as_text": BASELINE passed, 14 RED, r14 at
  `~/.pins/0a1b2c3/core.md`, r2 (its text shorter) at the folder. The 17 p rows are the page's, whose code this commit does not
  touch; they were red at d3f50477 (board-open-build-2026-12-27.md).
- The lane check for mishmeret-builder over e9a5fdd9..4fc8c0ba: PASS (it read no roster of names there).
- A merge with main 38f4e468, and with ecd2db84: clean.

THE TABLE OF FORMS (#2900's rule, its first use here). Rows from named_file's two inputs, man symlink(7), link(2), realpath(3), and
this volume's names; forms.py, a temporary home:

| Form | Result |
|---|---|
| by `~`; absolute; relative in a role's second tree; `..`; `.`; `//`; `/System/Volumes/Data` before it | refused, 7 |
| a link to the file; a link to a link; a relative link to its folder; a file that is not text | refused, 4 |
| another case (`.PINS`); a hard link outside the pin; a `.pins` that is itself a link to another folder | OPENS, 3 |
| no such file in a pin; a pin's folder | not opened, for that reason, 2 |
| `x.pins/`, `.pinsx/`, a file of the role's own | opens, rightly, 3 |
| a path of another volume or a network folder | not run: none here |

NOTE 1. The three that open are not on the record: 0 links in either hold `.PINS`; no file of the pins f645bd89 and ace5f728 has a
second hard link; the one `.pins` folder there is real. The plan names the first. Nothing to build (R1).

NIT 1. PLAN-BOARD-OPEN.md:70 is still past 120 characters (the last check's NIT).

READ: REFERENCE.md's step 3 says what #2892 found, that a role run by pi comes back by its next message or by its name. The plan's
item 4 and "What it costs" agree with the code. R5: board.py's facts tests a pin by the same two separators; role_guard's
pin_of() asks for the guard's own trees, which the Board's server does not load. Net product lines: 4 (5 in, 1 out).
Probes: verifier-keep/b212/.
