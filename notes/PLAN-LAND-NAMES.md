# Plan: land.py reads a file's name as it is, and says what is uncommitted

mishmeret-builder, 2026-12-27. One small piece, #924 with #521 and #683, its turn set by the operator (#2951).

## The case

A NAME THAT IS NOT ASCII (#924). git writes such a name in octal escapes unless told not to. `land.py commit` compares
the names staged with the names given, so they never match, and the commit is refused with "a name that is ignored,
unchanged or misspelt". Met once, on 2026-12-16, on a Hebrew file of the first project, and worked round by hand. That
project tracks one such file today; the other two track none.

"THE WORKTREE HAS UNCOMMITTED CHANGES" (#521, #683), said right after a commit that left none. mishmeret-architect
reported it five times up to 2026-12-15. Counted on the sessions' transcripts that this fence can open, 71 such
refusals. One is false for certain, on 2026-12-14: the next landing went through with no commit and no edit between. 69
were followed by a commit or an edit before the next landing, 53 of them after a commit in the same call whose output
shows none made; one had no later landing. A false one retried by the same commit-and-land line would be among the 69,
so the count is a floor. None was reported since 2026-12-15, and the cause was never found. The refusal names no file,
which leaves the reader of a true one, too, to ask git.

## What to build

1. `land.git`, the one function through which land.py runs git, passes `core.quotepath=false`. Every list of names that
   land.py reads then holds them as they are: the names staged, a landing's changes, a conflict's files.
2. The refusal ends with git status's own lines, whole: the first column says whether a change is in the index or in the
   worktree (the verifier's LOW, #2959). If the false one comes back, it shows its cause.
3. Added on 2026-12-28 (the verifier's NIT, #2967; its turn #3057): a git status that itself fails is refused in words
   of its own. The refusal opened with "the worktree has uncommitted changes", which nobody had seen; git's words, the
   true cause, came on the next line. Never met on the record; seen by the verifier on a damaged index.

## Not built, and why

- A second read of `git status` a second later (#683's suggestion): it would hide a cause that nobody has found, for a
  fault not reported in twelve days.
- The same option in this repository's own `.claude/lane_check.py`, the operator's: no such name is tracked here. The
  first project's lane check reads its names whole already.

## Files

- `mishmeret/land.py`, `tests/test_guard.py`.
- `notes/land-names/mutations.json`, 5 rows, each RED; its row in the drill's manifest (Board #80 A).

## Its limits

- A name that holds a quote, a backslash or a control character is still written in quotes by git, and refused.
- A name whose bytes are not UTF-8 ends land.py in an error, where it was refused before. This Mac's disk takes no such
  name; Linux does.
- A name typed in another Unicode form than git keeps (a letter and its point apart, or as one) does not match it.
