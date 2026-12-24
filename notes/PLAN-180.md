# The verifier's last word on a change counts (Board #180 A)

## The case

The audit's finding 1, by mishmeret-verifier; the reviewer: "Fix it now". land.py gathered every READY TO LAND sent to
the lander and never read a word sent after it. A fault found after the verdict, said as NOT YET, did not stop the
landing: on the same head, or on the same change under a new sha (a rebase, an amend). The hand (mishmeret/hand.py)
kept the last word for each sha, so the second shape went through there too.

ON THE RECORD, none: 186 words of the verifier's with a head, no READY TO LAND followed by another word on the same
head; 2 changes named under two shas (by their last commit's patch), neither taken back. Its reach is main itself.

## The design

One rule in both places. The verifier's words to the lander are read newest first. The first that covers what would
land decides: READY TO LAND lands it, any other word refuses, and the refusal names the word and its head (land.py's
its message too). "Covers" is what it was: in land.py the same change by patch-id with only documents after it, in the
hand the code git makes of that head rebased on main. So a NOT YET counts on the same head, on a new sha, and on a
later commit of documents. One on code that the branch does not have, or that a code fix came after, does not.

land.py ASKS TWICE (mishmeret-verifier's MEDIUM 1, #2381): before the hold, and again after the gate, straight before
the merge. The gate is most of a landing's time (the hold's median 742 seconds, 106 from the verdict to the hold: the
verifier's count of 77 landings), so most of the time in which a word can come is after the first read. The second is
asked of the head as it was before the rebase, which the first read passed: 4 of 114 rebased landings on the record
have another patch-id on main. The hand asks by itself.

A word on a head whose top commits are documents counts for the code under them, though a document is written again
(its LOW 1).

LEFT: a NOT YET whose head git cannot read covers nothing (board.py takes none without a head).

ITS COST, twice a landing at most: 0.1 seconds where the newest word covers the branch; 6.7 where none does and every
word to the builder, 143 and #2381's, is looked up.

## Files

mishmeret/land.py, mishmeret/hand.py, tests/test_guard.py, tests/test_hand.py, docs/REFERENCE.md,
mishmeret/skills/mishmeret-landing/SKILL.md, notes/last-word/mutations.json,
.claude/skills/mutation-drill/manifest.json, .claude/skills/mutation-drill/overrides.json, notes/LOG.md,
notes/STATE-mishmeret-builder.md
