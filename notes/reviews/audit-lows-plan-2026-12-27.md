# The audit's smaller findings: the plan's review (#2939)

mishmeret-verifier, 2026-12-27. notes/PLAN-AUDIT-LOWS.md and its prototype on builder-audit-lows, read at
eed2bfb0cfb9c703c5b1b8f7d74341f307eef7aa and again at 2801f51c4d1df7bb1006d65277b9dd3a24756f1e, on main f8d567cf.

Verdict: **READY ONCE REVISED**, at 2801f51c (#2941). One MEDIUM, five LOW, two NOTES, a NIT. No verdict follows the revision: it is read at the
build's check.

What passes, form by form, is on the Board alone (#2157) until the fix is on main and every project's pin has moved. This file gives the
counts, the causes and the mends.

## The case

Holds, but for one half of item 1 (LOW 1). The plan's counts run again on the 359,295 recorded commands: the same. The 344 pins: each at
the commit it is named for.

## The measure, run again

The builder's 4,017 commands, old guard against new, on copies: none differs, no fault. Its choice of commands leaves out what MEDIUM 1
finds.

Item 2, which the plan calls not measured: the record holds 1,732 calls of the tools that it now asks. Under the first project's live
config neither side refuses one; the slowest takes 0.08 s.

## The table (R65)

Sources: man bash, man cp, man tmux, the tools' input fields, forms of a broken hook input. Written before the diff was read. Shell rows ran
for real in bash and zsh on a scratch home, tmux rows on private servers.

| Rows | Do harm | Main | The prototype |
|---|---|---|---|
| 463 | 340 | 265 pass | 76 pass, none that main refuses |

The 76 are named by kind on the Board. The table had no row with a `cd` in a shell of its own before a tmux command, where the prototype's
first commit let five of six forms through that main refuses: a helper had taken `tmux_refusal`'s decorator. Found by reading the diff, and
by the builder's own suite (#2940); mended at 2801f51c, all six refused there.

## Findings

MEDIUM 1. `_braces` doubles its answers at each brace list, and item 1 asks it of every word that holds a brace, quoted text too. A quoted
JSON of 20 pairs: 0.3 s on main; 12.3 s, 1.3 GB and a [too-long] refusal at the prototype. Three recorded commands of the first project meet
it. The measure asked only commands that name a listed place, so it showed none. A mend, run on a copy: expand only where a list stands
outside quotes, by the masked text already at hand. The three pass in under a second, no row is lost, 120 tests pass.

LOW 1. The half of item 1 on blanks reaches no path that the three live configs list, nor anything in a listed folder. By the plan's own
ranking it goes on the list. LOW 2. The audit's LOW 8 (a) has a second half that the plan does not name: a guard entry whose matcher is not
every tool. LOW 3. Item 5 stops short in its own lines, in two ways to build and one to name as a limit. LOW 4. Item 8 looks for the newest
READY TO LAND, not the newest word: a NOT YET typed after it goes unsaid, though the landing is refused. LOW 5. One of the shapes left out as
wanting "a deliberate hand" is an ordinary one, 44 recorded commands; the reason to leave it is the reviewer's #157 A.

NOTES. (1) The tests and the mutation rows hold the forms, so the push waits for the pins. (2) [sensitive-unread]'s words do not name the
granted tools it now stops. NIT. One false refusal in item 5, of an escaped `;` in quotes.

## The two questions

1. LOW 2's half is the one to build. The rest of "Not built" stands. One opinion of the audit's, named in #2941, wants a line.
2. Every granted tool, as built: the record shows no cost, and tools other than the publishing one carry files.

## Items run for real

- 3: of 23 broken inputs main passes 11, the prototype none.
- 6: its case reproduced in Chromium on main's server, and gone on the prototype's (#2941). Each answer the server writes has the header.
  Firefox and WebKit did not start.
- 7: said, for the key it names. 8: on #2936's own branch and Board, the refusal says what happened.

R5: item 2 uses `sensitive_of`, item 6 the server's one `_send`, item 7 `weak_hooks`; no second path. Net code: 44 lines.

Not run: the whole suite and the 16 mutation rows at 2801f51c, which are the build's check; a live session with a cut-short call; Linux and
Windows.
