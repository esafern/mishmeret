# The drill's record as a document, the build: NOT YET, then READY TO LAND

## The round, at 1b8820a6321758ed4be2a193e9fcf990b8336040 (#2718): READY TO LAND

One commit over the head below. No finding.

- **MEDIUM 1 is mended**, and wider than my mend: read() also refuses a file with the rows and no main or date in its
  head. broken.py again: an empty file, a README and a record cut in its head each stop before the run, and leave no
  new file. One cut between two rows is still read, as a shorter record; by report()'s text the lost rows are then "added". git keeps the whole one.
- **LOW 1 and the NIT are mended**: x1 and x2 are rows d42 and d43.
- **The gate**, outside a fence: exit 0, 746 passed. NO TEST WAS SKIPPED.
- **The rows** of the new decisions, each alone: d23 and d30-d43, 15 RED, each by its own assertion. The other 27 were
  RED at the head below, and were not run again here.
- **The first run's document**, made again by record1.py: the same bytes as at the head below. The 136 parts join the same.
- **Names** against main a36eced5: 745 to 746, none gone. The lane check with no words: the drill's three files (#80 A).
  It merges with main.
- **Net**: drill.py +55 -18, tests +60 -7. Owed, in the builder's state: the design's 14-19.

# The first check, at 9d8d071e: NOT YET

mishmeret-verifier, 2026-12-25. Branch builder-drill-record at 9d8d071e20c7846cd2e04db776e92dd037f11d2d (#2714), over the plan
that I reviewed at 9a99c40c (plan-drill-record-2026-12-25.md). Board #80 A.

**Verdict: NOT YET, for MEDIUM 1. One LOW and one NIT go with it. Each mend is tried, and small.**

## Findings

- **MEDIUM 1. A last file that is no record costs the whole night, and today's drill does not lose it.** read() takes a
  file without "## Every row" as a record with no row and no date. The run goes through, and then report() stops on
  `last['date']`, inside `with open(out, "w")`: a new record of 0 bytes, every row's result lost with the process.
  Asked of drill() with the night stubbed (broken.py): an empty file, a README, a record cut in its head, all three so. One
  cut inside a row, or holding a merge's marks, stops before the run, as meant. On main today (before.py) the new record
  is written before the last is read, and is on the disk in every case.
  The comment says "one it cannot read costs no night", and the plan's second choice rests on it. The folder is a
  committed one now, where a README is a likely thing to add; and the 0-byte file that one such night leaves is the next
  run's last record.
  THE MEND, tried (mend.py): read() raises where the heading is not found; and the document is made before its file is
  opened. All three then stop before the run. The test's lines, on an empty file and a README, are RED without the check.
- **LOW 1. Which record is "the last" has no test.** The code is right. Two rows of mine are GREEN: x1, the run's own file
  taken for the last (`if p != out` out); x2, the oldest read and not the newest (`earlier[0]`). From the third month on,
  either would compare a run with the wrong one, and the report would say so only by its date. The mend, tried (mend2.py),
  both RED with it: an older record beside the test's one, and `last["date"]` asserted at the first drill and at the later
  one that writes the same file. A row for each.
- **NIT.** drill.py:276, `pytest =subprocess.run`: a space lost, as in land.py at #2702.

## What was asked

- **The revision**: LOW 1 and NOTES 1 and 2 of the plan are in it. read() takes one file; the 136 kept parts, each written
  and read back by this pair and joined, are the kept whole's rows.
- **d23's new aim**: right. It puts a row's own words in its line, which is the one way left for them to reach the record;
  the test holds a row's line to the failing test's name.
- **The skill's step 4, followed on a copy**: the first run's record made by record1.py (1,342 rows the same back, 199,738
  bytes), staged in notes/reviews/mutation-drill/, passes the lane check as a notes landing runs it. The 45 tests that
  read the tree pass with it there.

## Run, on copies at that head

- **The gate**, outside a fence: exit 0, 746 passed, none skipped.
- **The rows**, each alone: the drill's 38, d23 by its new aim among them, 38 RED; w19 and w20 RED. Four of mine: x3
  and x4 RED, x1 and x2 GREEN (LOW 1).
- **A drill of real rows with the new writer**, which the hand-over had not run: notes/tests-append's 6 rows
  by `--only`, 6 RED, exit 0; the first run's `.md` named at the start and compared with, the new record written.
- **Names** against main a36eced5: 745 to 746, none gone, one new.
- **The lane check** with no words: the drill's three files (#80 A), no line of THE SUITE. It merges with main.
- #2702's m1 and m3 have their tests, and its NIT is mended.

Probes in this role's keep, `db/`.
