# Plan: finished sessions' facts kept on disk, so a restarted server answers at once (#2370, #2403)

## The case

- 2026-12-24: after a restart of the first project's Board server, the first GET /api/board took nearly two minutes, the
  next ones 0.24 s (#2370). On a copy of its record: 31.5 s alone, and 43.4 s beside a landing's gate.
- WHERE IT GOES: the facts of each finished session, "2 h 10 min, session 3 of the day". For each of 540 sessions the
  server reads its transcript whole, and those of the other sessions begun that day: 1,382 transcripts, 9.1 GB (#2403).
  It keeps them in its memory alone, so every restart pays again, a pin move's among them, and the record grows.
- M07's item 5 (PLAN-BOARD-FIRST-ANSWER.md) made one request fill them and the others wait; it left the fill itself.

## The design

`with_facts` keeps FACTS in `<board_dir>/session_facts.json`, by a temporary file and a rename, and a new server reads
them back. About 25 lines in board_server.py.

- NO KEY OF SIZE AND TIME, against #2403's sketch: a session's start does not change, nor how many of its role's began
  before it that day, and the server has never read them twice in its life. The session's id is the key.
- A session whose transcript is not found has no facts and is not kept: it is looked for again at the next restart,
  which costs a look at the folder. One kept outlives its transcript, which Claude Code deletes in time.
- A file that cannot be read, or that holds a row of another shape, is none: the transcripts are read and it is written
  whole. One that cannot be written costs the next restart its reading, never the page.

NOT TAKEN: #2403's first step, each transcript's start remembered (31.5 s to 20.5 s). It would help the first answer
after this lands and no other.

ITS COST: that first answer is as slow as today, once for each Board. Facts once wrong stay wrong: to have them read
again, delete the file and restart the server.

WITH IT: the verifier's LOW 1 on #182 A (#2444), a link below the top folder in that test, and its mutation, g8.

## Files

- mishmeret/board_server.py, tests/test_board.py, tests/test_guard.py, docs/REFERENCE.md
- notes/kept-facts/mutations.json (new), notes/gate-copy/mutations.json, .claude/skills/mutation-drill/manifest.json
  (Board #80 A)
- notes/PLAN-KEPT-FACTS.md, notes/LOG.md, notes/STATE-mishmeret-builder.md

## The measure

On a copy of the first project's record, its transcripts only read, each in a fresh process, a landing's gate beside:

- main at 15a9dd5f: 43.4 s
- this, no file yet: 43.5 s, and the file is 50,161 bytes
- this, a restart: 0.3 s

The facts of the 540 sessions the same in all three, by their hash.
