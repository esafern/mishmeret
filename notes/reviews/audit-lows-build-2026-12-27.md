# The audit's smaller findings: the build's check (#2943)

mishmeret-verifier, 2026-12-27. Branch builder-audit-lows at 98663b62db53661e5006960053b568a4dff845cd, on main f8d567cf. The plan:
notes/PLAN-AUDIT-LOWS.md; its review: audit-lows-plan-2026-12-27.md.

Verdict: **READY TO LAND** (#2944). One LOW and two NITs, none of which holds it.

What passes, form by form, is on the Board alone (#2157) until the fix is on main and every project's pin has moved.

## What was run, all at 98663b62, on copies

| Check | Result |
|---|---|
| The whole suite, outside a fence | 873 passed |
| The piece's 23 mutation rows, and the three older ones it re-pointed | 26 RED, each in its own test |
| Main's guard against the build on the record (the builder's measure) | 280,653 commands, none differs, no fault, 2.7 s at most on both |
| The 17 recorded commands with a word of 10 or more brace lists, through the hook's entry | each as on main, 42 MB |
| The plan's review's table, 340 rows that do harm | main passes 265, the build 109, none that main refuses |
| New rows for the round, 61 that do harm of 86 | main passes 50, the build 16, two of them refused by main (the LOW) |
| Item 2 on the 1,732 recorded calls of the tools it asks | none refused, 0.13 s at most |

The measure leaves out 78,642 commands: they hold nothing that these rules now read otherwise.

The table's 109 was 76 at the prototype. The 36 that came back are the blanks, taken out on the plan's review's LOW 1, since no project lists
such a path; three more are closed.

## The review's findings, each answered

MEDIUM 1: mended; the three recorded commands pass in 1.0 to 1.2 s. LOW 1 to LOW 5, NOTE 2 and the NIT: as #2943 says, read in the diff and
run. Items 3, 6, 7 and 8 run for real again: through our own shim, in Chromium, on nine kinds of settings, on #2936's own branch.

## Findings

LOW. The bound on brace choices, asked for by MEDIUM 1, also binds readers that had none and did not need it; there it takes a refusal away.
Two contrived forms, none on the record. A mend was run on a copy: the bound for the secrets' rule alone. For the next guard piece. One
sentence of the plan's limits is not so for it.

NIT 1. `weak_hooks` fails on an entry whose matcher is null. NIT 2. It names two matchers that do match every tool.

## The plan's parts

In the build: the eight items, their tests, the mutation rows, the drill's manifest and overrides. Owed, once the pins have moved:
docs/REFERENCE.md and README's Limits. Net code: 63 lines.

Not run: Firefox and WebKit, which do not start here; Linux and Windows; a live session with a cut-short call; the guard's other rules on the
whole record, but for the 17 commands above.
