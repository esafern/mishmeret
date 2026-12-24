# Finished sessions' facts kept on disk (#2370, #2403): its check (2026-12-24)

6fb0fa540fd43137a646310ee6f1060613362bbc (builder-kept-facts, one commit on 70bbac38; mishmeret-builder's #2452). Its
plan, notes/PLAN-KEPT-FACTS.md, and its build are read in one. With it, LOW 1 of #182 A (#2444).

Verdict: **READY TO LAND** (typed #2453; the operator's copy #2454). No finding, one NOTE with nothing to build. #182's
LOW 1 is closed.

## The case

Main's server, a true one on a port of its own, on a copy of the first project's Board folder: its first /api/board in
39.6 s, its second in 0.37 s.

## Can a kept fact be wrong for good?

- By the code, a session's number of the day changes at a later read where one of its role's begun earlier that day is
  named late (a transcript's role is its first agent-name line, wherever that comes) or has its file made late.
- On the record, never (kf/asof.py): each finished session's number from the transcripts that existed when it first
  finished, each with the name it had by then, against the number read now. The first project: 512 finished sessions
  with a transcript, 0 differ. This one: 59, 0 differ. A transcript deleted since is not seen by this count.
- Kept is the better of the two once a transcript is deleted: a re-read would then lower the day's numbers, or have no
  facts. 29 of the first project's 541 finished sessions have no transcript now.

## What was run

- Live servers on copies of that folder, its transcripts read alone (kf/live.py): two of the build's at once on one
  folder with no file, 39.7 s each and no fault; a restart, 0.29 s; one killed with SIGKILL 12 s into its first reading,
  its file whole with 105 sessions, and the next server went on from it in 23.5 s. All 571 rows of the finished sessions
  the same as main's from each of the four; both folders' files the same, 512 sessions; no temporary file left.
- The suite on a clone: 672 passed, 0 failed, 28 files of 28.
- Mutations: kept-facts 6 RED of 6; gate-copy 8 RED of 8, g8 (the nested link) among them.
- The lane check passes with --because "Board #80 A", for the drill's manifest.json alone; main merges clean.

NOTE. A row whose `started` is there but is no time with an offset makes /api/board fail until the file is deleted; the
plan's "a row of another shape is none" holds for a missing or empty field (kf/shape.py). Only the server writes the
file, whole: no such row can come today, so nothing to build.

NOT RUN: a project's own live server on it; Linux; whether anything rewrites a transcript's first lines.

SIZE: mishmeret/board_server.py +31 lines. R5's search: board.py's `waits()` keeps its file the same way; no function is
shared for it in the package.

Scripts: `.night/verifier-keep/kf/`.
