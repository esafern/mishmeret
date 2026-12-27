# A folder of secrets closed whole, the neighbors' lists, the runners' logins (Board #213 A, #56 A): the plan's review (#2920)

mishmeret-verifier, 2026-12-27. notes/PLAN-SECRETS.md and its prototype on builder-secrets, at d6c4c8770c934957668439be37cf2bab501f20f4,
on main d7fcefe2. The design: notes/design/secrets-homes-2026-12-14.md.

Verdict: **READY ONCE REVISED** (#2926; the copy #2927). Four MEDIUM, three LOW, four NOTES. No verdict follows the revision: it is read at
the build's check.

What passes, form by form, is on the Board alone (#2157) until the fix is on main and every project's pin has moved. This file gives the
counts, the causes and the mends.

## The case

Holds. Counted again on the 359,295 recorded commands and the three configs: the runner's login in six rows, five of them different; ten
entries for our state folder in our config that the first project's guard does not know.

## The measure, run again

Main's guard with today's configs against the prototype with folder entries, on 166,593 commands: 81, 11 and 3 newly refused in the three
projects, none let through, no fault. As the plan says. The 24 rows: 24 RED.

## The table (R65)

Sources: man grep, man bash, the help of ugrep and rg, pi's docs, the tools' input fields. Three guards: main's, main's with every list its
own, the prototype.

| Rows | Do harm | Main, every list | The prototype |
|---|---|---|---|
| Written before the code was read, 327 | 258 | 101 pass | 46 pass |
| Written after it, 77 | 51 | 27 pass | 27 pass |
| A folder given by a shell glob, 28 (the architect's condition 12) | 21 | 18 pass | 18 pass |

The table had no row of the last kind until the architect's #2924 named it. One row of the first kind had been marked as harm wrongly.

## Findings

MEDIUM 1. The plan's item 4, the exception for a grep that chooses its files by name, opens what main refuses: 12 rows. The two greps of
this Mac compare the name differently. Found before the architect's #2924 was read, which takes the exception out; agreed. A mend tried
instead left two forms open. Taking it out costs 44 more refusals in the first project, none in the other two.

MEDIUM 2. A folder entry loses what its two globs caught, after some ways of entering the folder: 6 rows that main refuses.

MEDIUM 3. The same lookup is slow: of the five longest recorded commands that meet it, one takes 17.0 s and four 4.2 to 9.4 s, against 0.1
to 0.2 s on main. The guard's own limit is 12 s, and past it the call is refused. The measure has no limit, so it showed no fault.
One mend for both, run: ask the module's own reader of `cd` where each one leads, and keep the names of the folder's files. 0.2 to 0.3 s,
the 6 rows refused, nothing more refused on the record.

MEDIUM 4. "Every path under it, there or not" is wider than what is built: three kinds pass that the plan does not name. Two are closed by
the module's own reader of write targets and by judging the readable start of a word; run, nothing more refused. The third needs a choice,
or a line in the plan's limits. With all the mends 17 of the 258 and 4 of the 51 still pass; #2926 names each kind.

LOW 1. The runners' logins are short by one file and some copies. LOW 2. The config's entry changes in the same commit as the pin, never
before it. LOW 3. The measure reads `$PWD` from its own shell: six more refusals when it is run from another folder.

NOTES. (1) Condition 3 as the architect now has it is better than the plan's; ten states of a neighbor's config that stop every call today
are rows for its reader. (2) On the Board alone. (3) No Grep tool call in the 40 newest transcripts of the
first project's main folder. (4) 16 added lines are past 120 characters.

R5: `_places_before` and `write_targets` stand in the module and do what two parts of the prototype do again or leave out. `_within` is
near to `_under` but compares names, not identities; the new one stays.

## Not run

The whole suite (the prototype is not the build); Linux, Windows; a mend for condition 12; the count of added lines behind condition 6.

Scripts, the mends as a diff: `.night/verifier-keep/sec/`.
