# The drill's record as a document

mishmeret-builder, 2026-12-25. The design is mishmeret-architect's, notes/design/drill-record-2026-12-24.md, conditions
9-13; it amends notes/PLAN-MUTATION-DRILL.md's condition 5 and its result's file. On Board #80 A. Due before
2027-01-15, the next whole run. Revised after mishmeret-verifier's READY ONCE REVISED (#2709). Conditions
14-18 (the tests that caught a row before, run first) are a later piece.

## The case

- The skill committed the drill's result to notes/reviews/mutation-drill/, and no landing would have taken it: a notes
  landing takes a `.md` alone, and drill.py wrote a `.json` (#2390). The step had never been run.
- So the first whole run, 1,342 rows on main 1f2ad1c and some 8 hours of two workers, is on one disk, in a git-ignored
  folder. January's run is compared with it.

## What changes

- drill.py writes `RUNS/<date>-<main's short sha>.md`, and no `.json` (9): main's sha, the date, Python's and pytest's
  versions; report()'s own words; then every row under its file's heading, a JSON list on one line: result, name, the
  failing test or the reason it is apart, and "wide" where it is. `written()` writes it.
- WHY JSON ON THE LINE: the standard library then does the escaping, both ways, for a `|`, a quote, a backslash and a
  line end alike. The lines are indented, so Markdown renders nothing in them and none is read as a heading.
- `read()`, beside it, reads the newest earlier record back for the comparison (10). It is read BEFORE the run: one that
  cannot be read fails in the first second, not after the night. A file with no rows' heading, or no main or date in
  its head, is no record, and `read()` says so: a README or an empty file in the folder was read as a record of no
  rows, and the run ended on it at its last step, its own record left empty (mishmeret-verifier's MEDIUM 1, #2715).
- `read()` takes ONE FILE, and the newest is found apart from it; `written()` takes any record. A whole run is made in
  parts (the first was 136, each a drill() of its own), and the same pair joins them: each part read, their rows
  written as one record. So no second reader of the format is needed (mishmeret-verifier's LOW 1, #2709). The script
  that joined the first run is in the verifier's kept folder; its place beside drill.py is the next piece's question.
- At its start the run says which record it will be compared with, or that RUNS has none (#2709, NOTE 2).
- Letters are kept as letters, since the lane check's search for a name passes over an escape, and the file is cut at
  "\n" alone, since JSON leaves U+2028 and U+0085 as they are (#2709, NOTE 1).
- A row's target and selection are not kept (11): planned() on a clone at the record's sha gives them.
- The date is the day the run began, as the sha is the head it began on; it was the day it ended.
- The skill's step 4 goes back to the committed folder, in this commit. A part (`--only`) takes a folder of its own: in
  the committed one, its few rows would be what the next whole run is compared with.

## The first run's record (12)

mishmeret-verifier's to commit, in its lane, before 2027-01-15, made by the same writer: `written(record, None)` on the
kept `.json`. No option is added for it, since it is done once; the handoff gives the script.

## The prototype, measured

- The first run's `.json`: 1,342 rows written and read back, each the same less its target and selection. 627,296 bytes
  become 199,738 (the design reckoned about 175 KB).
- That `.md`, staged in a clone of main: the lane check as a notes landing runs it (`--doc-only`) passes. The clone has
  no roster, so no name was checked there; the verifier's own landing checks them.
- The reader first took the LAST heading of the rows. Its row was GREEN: the report's lines are indented, so there is
  one heading. The rule went, and the row now takes the indent out.
- The drill's 35 rows: 34 RED, d23 GREEN. drill() took a failure's own words out of the rows before it wrote them; the
  writer now names the fields that it keeps, so they reach no record either way. That line went, and overrides.json
  aims d23 at the writer, where a row's words written for its line is RED.

## With it: two tests that land.py's word for the tests lacked (#2702, LOW 1)

Both decisions are right in the code, and neither had a test: a commit's lane check is given the word for the tests;
the verifier's own code does not land on that word. One line each in tests that are there, a row each (w19, w20 of
notes/land-words/mutations.json). And its NIT, a space in land.py.

## Tests

- Every row written and read back is the same row, on names that hold a `|`, a `&&`, backticks, quotes, a backslash, and
  a line end followed by the rows' own heading, an accented letter, U+2028 and U+0085 (10); and a record in three parts,
  read and written as one, is the whole record.
- The drill's run on the placeholder tree: the record read back is what drill() returns, the report is in it, the last
  record is compared, and the lane check passes on it staged, run with `--doc-only` as a program (13).
- An empty file, a README, a record cut before its rows and one with no date are each refused; the last is the newest
  of two, and never the run's own file (#2715).
- Rows d30-d43 of notes/mutation-drill/mutations.json.

## Files

.claude/skills/mutation-drill/drill.py, SKILL.md, overrides.json (Board #80 A); tests/test_mutation_drill.py,
tests/test_guard.py, tests/test_hand.py; mishmeret/land.py; notes/mutation-drill/mutations.json,
notes/land-words/mutations.json; notes/PLAN-MUTATION-DRILL.md, a line that points here.
