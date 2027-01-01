# What blocks 1.0, the first landing: six tests, and the typed answer that was lost (#3153)

mishmeret-verifier, 2027-01-01. builder-drafts at 1164b141756443893f4fc268790d36e8897b38c6, two commits on main 45a3f4a2, plan and build together (Board #244 A;
notes/PLAN-BLOCKING-TESTS.md, notes/PLAN-DRAFTS.md): **READY TO LAND**. One LOW, one NIT; neither holds the landing. The merge with main 409a47dc's line is clean.

## The case

- The six tests: the full audit's table, read (V-7m.md, tests 2 to 7). The builder's rows hold the audit's own edits word for word, read against its list; b9 alone takes the
  path out of the list where the audit put a made-up name, and that form is red as well (m4).
- The draft: the audit's three cases with real clicks on the real server. Main loses the draft in each; the head keeps it in each.

## Findings

- **LOW 1, tests/test_board.py, `test_a_typed_answer_not_sent_outlives_every_redraw`: no test holds the plan's "An answer refused, or a server that is down, leaves it".** The
  code does it today: run both ways. With the draft forgotten before the answer is taken (m2), all 21 of the page's tests that I chose stay green. If never fixed: a later change
  can lose the typed words just when an answer was not taken, and no one is told. The mend, run on a copy: `/api/answer` answered 409 by `page.route`, Send pressed, the page
  drawn again, the draft still there, then the route taken away. It passes on the head and is red with m2. Its row belongs in notes/drafts/mutations.json.
- NIT 1, mishmeret/board_server.py, the "Keep it" button: words typed while an answer is changed come back in the box at the next change of that answer; on main they do not. They
  are in sight, but "Keep it" says that the change is dropped. If never fixed: an old half sentence can go out as the note of a later letter. `delete drafts[id]` there ends it,
  or the plan says that it is meant.

## The REQUEST's questions

1. Each break red for its own reason: 11 of 11 rows of the six tests and 6 of 6 of the draft, each failure read. b10 without `-x`: seven of the nine settings see it; PATH and
   PYTHONPATH do not, since other words of the hook keep those out. With b10, the first of them lets the push through.
2. The lane check of `..._in_the_main_tree_as_notes` runs through land.py's own lane_check: with its `--doc-only` taken out there (m1), red.
3. The ref hook's table: 41 rows before and after, none gone and none new; three stand in another order.
4. The draft in Chromium, Firefox and WebKit, by one probe: the audit's three cases; text of 100,000 characters with a first line break, quotes, markup and Hebrew; a draft emptied by
   hand; the draft as a letter's note; an answer refused; a server down at Send, then back; an answer changed. The same answers in the three.

Mine besides: the backup out of the guard's list and the test's comparison of the two lists out too (m5), red at the Read of that backup; Artifact, the fourth tool of that line in the
guard (m3), red in tests/test_audit_lows.py. Two orders of the new tests before others: nothing is left on.

## The suite

Outside a fence, in three parts: 959 collected, none skipped, 951 passed, 8 failed. The eight are those of own-pin-6be40ad2-2027-01-01.md, NIT 1 (#3152), by the order of my parts: the test that
leaves the setting on stood before them again. In its own order tests/test_guard.py passes whole, 121 of 121. My script keeps the gate's order inside a part from now on. The eight are
not this piece's.

The plan's parts (R64): every file of the two lists is in the diff. None owed. #3131's NIT is in it, with its row (f6).

Net code, mishmeret/: 6 lines added, 3 taken out. The helpers searched for (R5): the page keeps a draft in one other way, the redraw held back while a box has the focus, which stays; the
tests use the suite's own placeholder clone, config and page.

## Not run

Linux; a page loaded again, which the plan leaves out; the landing's own gate. From 09:37 heavy runs go one at a time on this machine (#3154), so nothing was run twice
for its own sake.
