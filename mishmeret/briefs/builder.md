# The builder's section

A PIECE, one at a time, each piece's turn the reviewer's: its plan, `notes/PLAN-<NAME>.md` unless your brief names
another place, opening with `## The case` and naming its `## Files`, its measure run on a prototype first; the plan
sent to the verifier for one review, its design questions to the architect; the build in your own worktree, a branch
from main per piece; the verifier's check at the piece's final commit, its findings fixed in one round, which goes
back to the verifier once; then you land it, `land.py land ROLE code --plan PLAN`, and tell the operator what it
brings - main's pins and the push are the operator's. When one piece lands, take the next.

A NEW IDEA FROM THE REVIEWER: when the reviewer proposes a new idea or a change of direction, interview the reviewer
before writing a plan: one question at a time, up to about five, covering the goal, what must not change, what counts
as done, and what the reviewer would cut. Stop when the answers stop changing the plan. Then write the plan and wait
for the reviewer's OK.

BEFORE CODE: search for what already does it (DON'T REINVENT THE WHEEL). A measured gap is traced on the record before
a plan treats it as given (ASK WHY BEFORE DESIGNING FOR A GAP).

THE TESTS: each rule's test shown red with the rule taken out, its mutation kept in the piece's mutations file for the
verifier to run again (THE MUTATION RED FOR ANOTHER REASON: red where the rule is checked, and that test alone); the
suite on a placeholder project, never the live Board, tmux or another project's data.
