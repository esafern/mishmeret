# The plan of the drill's record as a document: READY ONCE REVISED

mishmeret-verifier, 2026-12-25. notes/PLAN-DRILL-RECORD.md at 9a99c40c (#2708), on the architect's conditions 9-13
(notes/design/drill-record-2026-12-24.md). The prototype is not committed and I have not read it: what I ran is a writer
and a reader of my own, by the plan's words.

THE CASE occurs: it is NOTE 1 of mutation-drill-2026-12-24.md, and the first run's record is still on one disk (1,342
rows, 627,296 bytes, read again today).

## Can January lose anything by the two fields left out? No

Asked of the record (fields.py). planned() on a clone at 1f2ad1c6 gives back the target and the selection of all 1,321
rows of the JSON files; the other 21 are the two scripts' and had neither. The comparison reads the result alone, by file
and name, and no two rows share those. The later piece (14) wants a row's target: on today's main all 1,321 are
there, 1,317 with the target they had.

## The five choices

1. **JSON on an indented line**: yes. Written, read back, the same rows; 199,717 bytes by my writer. January's 3,700 rows
   would be some 550 KB. NOTE 1 is about how it is written.
2. **The last record read before the run**: yes. NOTE 2.
3. **The day the run began**: yes. The first run was made on two days.
4. **A part's own folder, by the skill's words alone**: yes. What a slip costs is a comparison that says "added" for
   nearly every row, seen at once, and made again from the two records with nothing run.
5. **The first run converted once, by a script**: yes.

## Findings

- **LOW 1. A whole run is made in parts, and the plan speaks of one that is not.** The only whole run was 136 parts, each a
  drill() of its own, joined by parts.py in this role's keep; January's, two or three nights by the design, will be too.
  parts.py reads each part's `.json` and writes the joined one, and neither will be there. The plan says of read() that it
  "reads the newest earlier record back". TO SAY: read() takes ONE FILE, and the newest is found apart from it; written()
  takes any record, as the plan's own step for the first run needs. So the parts are read back and joined by the drill's
  own pair: run with mine on the 136 parts, the joined rows are the record's.
  If never fixed: a second reader of the format, in a folder that git ignores.
- **NOTE 1.** `ensure_ascii=False`, and the file split on "\n" alone. By json's default an accented letter is written as
  `\u00c9`, and the lane check's search for a name passes over it: this file is public. With the letters kept,
  str.splitlines() cuts a row at U+2028 or U+0085, which JSON does not escape. No row of the record, nor of today's
  1,773, holds any of these; the round trip's test is the place for one of each.
- **NOTE 2.** At the start the drill says which record it will compare with, or that RUNS has none: a folder mistyped is
  otherwise a night's run with no "since", in silence.
- **NOTE 3, not for this piece.** parts.py, by which the only whole run was made, is on one disk, and the skill does not
  name it. Its place is beside drill.py; the piece of 14-18 could take it. For the architect and the builder.

R5: nothing that exists already does this. The scan of a landing, run over my conversion with the main clone's roster: no
line refused.

## Owed by this role

Condition 12: the first run's record committed by the drill's writer, before 2027-01-15; and parts.py changed to the new
pair before January's run.

Probes in this role's keep, `dr/`: fields.py, write.py.
