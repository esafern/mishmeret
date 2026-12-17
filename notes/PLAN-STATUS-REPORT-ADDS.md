# The status-report skill's three additions

The piece is #1174's three lines, which mishmeret-operator answered yes in #1175 (WHEN: after the second close, before
the script hole; a code commit, the verifier's check once). It is small enough that this plan was written at the
landing, after the build and its check (land.py names a plan for a builder's code landing).

## The case

`mishmeret/skills/mishmeret-status-report/SKILL.md` was older than three board.py changes, and so did not see what each
one put on the Board (#1174, read against board.py at main):
- M71: a waiting corner names the message it waits on (`waiting_on`). The report's "who waits on whom" did not name
  that message.
- M73: a message for a second session (`--for ROLE-N`) waits for that session alone. A message held for a session
  that does not run was a loose end the report did not look for.
- M75: a role holding main (board.held()) was a wait the report did not name.
The skill ships to every project that pins Mishmeret. Counted by mishmeret-verifier (#1206): status rows with
waiting_on, 7 of 1,219 on Mishmeret's Board and 15 of 7,740 on the first project's; hold or release rows, 272 and
3,152; messages with a "for", 0 and 112. test_shipped_skills.py warned "re-read the shipped skill
mishmeret-status-report: board.py changed after it".

## Files

- `mishmeret/skills/mishmeret-status-report/SKILL.md`: the read's step 3 names the three in board.jsonl; the report's
  item 3 counts a held message as a loose end; item 4 names who waits on which message and who holds main.

## The build and its check

Built 58eef49. The suite: 411 passed. mishmeret-verifier's READY TO LAND (#1206; notes/reviews/
status-report-adds-2026-12-17.md): the hold sentence matched board.held() at every hold or release row of both records;
the --all read listed a held message on a scratch Board; two mutations of the names RED.

Left, not blocking: NOTE 1, the Board's own view (board_server.py's board_view(): `held`, each role's `waits_on`,
`unacted` with `for`) already computes all three, so the skill's hand rules are a second copy of them; a line naming
/api/board would be the one path. NIT 1 was in the message alone.
