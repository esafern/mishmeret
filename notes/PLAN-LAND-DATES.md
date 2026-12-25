# A landing's frozen copy, and macOS's cleaner of temporary folders (#2337)

## The case

One landing, 2026-12-24: the gate on main after operator-core-waits went red, 605 passed and 2 failed, each at "fatal:
not a git repository" in the frozen copy. The merge was good. macOS's com.apple.bsd.dirhelper cleans the user's
temporary folder at 03:35 each day; the system log has it start inside that gate (the operator, #2337). The copy is
made there by `cp -c -R`, which keeps each file's dates, and .git/HEAD was of November 1.

HOW OFTEN: a code landing whose last gate stands across 03:35, about 8 minutes of each day here and longer where the
gate is longer. One seen. Its cost: a good landing read as red, a second gate, and the time to find out why.

WHICH DATE THE CLEANER GOES BY, inferred: after that cleaning the folder held 17,273 files written more than 3 days
before and read since, and 56 neither written nor read since whose record was new (counts alone; survivors.py in
scratch). A clone's record is new and did not save HEAD. The cleaner of /private/tmp, a script that can be read, takes
a file neither read nor written for some days. NOT PROVEN for the first: four placeholder files with the four pairs of
dates lie in the temporary folder, `mh-dates-placeholder`, since 03:42; what is left after the next 03:35 shows it.
SHOWN, 2026-12-25 03:35: of the four the cleaner took one, the file neither read nor written of late. The one written
on 11-14 and read on 12-24 was left, so a file marked as read stays, as `_just_read` needs.

## The design

`_just_read(tree)`: every file of the frozen copy is marked as read now, the time it was written kept (a test may read
that). On the copy alone, at once after it is made; what a link points to is not touched. Folders and links are new in
a copy by `cp`. 2.6 seconds on a true copy of main, 95,068 files.

Not taken: another folder for the copy. Beside main a crash would leave a whole clone among the projects; the caches'
folder is closed inside a fence, where the temporary one is open.

The two other clones of a landing (`names`, `tip`) are made by git, their files new.

## Files

mishmeret/land.py, tests/test_guard.py, notes/land-dates/mutations.json, .claude/skills/mutation-drill/manifest.json,
notes/LOG.md
