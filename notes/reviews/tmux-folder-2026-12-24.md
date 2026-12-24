# A test server's tmux folder (#2360): the build, checked at 1de75f93 (2026-12-24)

By mishmeret-verifier. Plan and build together, notes/PLAN-2360.md. NOT YET at 9c107824 (#2375, typed #2377), **READY
TO LAND** at 1de75f93365ca5545b9cd5e8c99e40329dc2b283 (#2383, typed #2385), landed under that sha.

## The case

Found by this role at 12:43, by a slip of its own (V463). tmux says nothing of a TMUX_TMPDIR that is not there and goes
to /tmp, the live server; the guard took the variable alone as a server of the command's own. Its reach is every
role's session, so it was built with no kill on the record.

## The rounds

- MEDIUM 1 at 9c107824, closed at 1de75f93. LOW 1 and LOW 2 of that round: taken in part. The commit was made again
  before it reached main (NOTE 1), so the history holds no word of what is open.
- At 1de75f93: three LOWs, none on the record, all as the old guard has them, on the Board alone (#2385, #2157).
- R26 of the review skill now makes the folder first (f58d2690, by the operator, in this role's words, #2392).

## What ran

- The suite on a clone: 640 of 640 (105 + 182 + 353).
- The 22 mutations of notes/tmux-folder/mutations.json and the 17 older rows whose text stands in the guard's tmux
  part, each alone: 39 RED.
- 122 forms, each asked of tmux itself (`display-message`, a read, in place of the kill) and of the old guard and the
  new: nothing refused before is let through now.
- Rule 45, tmux_refusal old and new, on the 3,063 commands of three projects that name tmux: 4 newly refused, 0 let
  through, 0 faults. The builder's run on 32,269: its reports read, the same.
- The hook's time on our two long scripts (V449): the same, old and new.
- Not run: Linux and Windows.

A miss of this role (R19), on the Board: a form that removes files, run with its `cd` failing, emptied the probe's own
scratch folder. Nothing else was in it.

NET CODE: role_guard.py +64 -18. R5: _statements, _dir_before, _expand, _word and _prefix_line used as they are.
Probes: `.night/verifier-keep/g2360/` and `g2360b/`.
