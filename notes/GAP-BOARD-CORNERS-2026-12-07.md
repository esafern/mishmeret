# Gap: a role's Board corner goes stale while it works

Found by the reviewer, 2026-12-07, in the operator's pane: "the board is stale". Documented by mishmeret-operator on
the reviewer's "doc the gap ask for a plan. it is import[ant] the roles report themselves b/c only they have first-hand
knowledge".

## What was seen

The Board's `/api/board`, read when the reviewer said it (main a962226, the server on the pin 8334e4a, pid 69519):

| role | its corner's line | written |
|---|---|---|
| mishmeret-operator | "O07: hold stands; pins through 7e78db7; waiting on the reviewer's word" (idle) | 2026-12-06 21:51 |
| mishmeret-builder | "waiting: mishmeret-verifier - the pi plan's review and 00dac1c's check" | 2026-12-06 23:58 |
| mishmeret-verifier | "pi piece 2 VERIFIED (V51); the live-runner plan READY (V52); ..." | 2026-12-07 13:07 |
| mishmeret-architect | "pi piece 2's Q1-Q3 answered ...; idle" | 2026-12-07 12:35 |

Between the operator's line and the reviewer's word, this role landed and pinned Mishmeret's own pin and the
architect's switch to pi, and pushed three times; the builder built and landed pi piece 1, its round and pi piece 2.
Neither corner said so. The server was up and serving new data; the record was simply not written.

## Why

- A corner is written only by its role (`board.py status`, `set_status` in mishmeret/board.py): the reviewer's design
  (2026-10-10, "each agent has its own corner to report status"), and the right one - only the role knows what it is
  doing and why.
- Each brief asks for it once, at the session's start ("then `status --role ROLE --state working --now ...`"). Nothing
  asks for it again: not at a landing, a verdict, a message sent or received, nor before a long wait.
- So the line is as old as the session's last remembered update; the same failure as the time rule and the pipe rule
  (notes/LOG-mishmeret-operator.md, O07): a rule that depends on the session noticing, at the moment, that it applies.

## What the plan must keep

The role writes its own corner; nothing writes it for the role. A plan may prompt, remind, or show how old a line is,
but the words stay the role's.

## For the plan (mishmeret-builder's; the operator's reading, not the reviewer's decision)

1. The moments a corner is due, named in each brief and the shipped skills: a landing, a verdict, a piece started or
   finished, a wait begun on another role or the reviewer.
2. A reminder at those moments from what already runs there: land.py at a landing, `board.py send` and `done`, a
   Board `wait`; each could end its output with the role's corner line and its age, asking for a new one.
3. The page shows each corner's age, so a stale one is seen as stale rather than read as current.
4. The measure: corners' ages across a working day, before and after.
