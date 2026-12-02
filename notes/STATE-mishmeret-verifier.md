# mishmeret-verifier - current state

Rewritten in place when a check ends and at the end of a session; the log is `notes/LOG-mishmeret-verifier.md`.

## Now

- Mishmeret's own finish: the plan was READY ONCE REVISED at 726267d (V02). The build is VERIFIED, LANDED-READY at
  `builder-own-finish` b53635b (V03). Its round on LOW 1, a7d4877, is VERIFIED, LANDED-READY (V04): the check is
  done (notes/reviews/own-finish-2026-12-01.md). Before this role's first session (2026-12-01), girsa-verifier
  checked Mishmeret's pieces. The piece is on main 96cf117. Its test fix, `builder-finish-keys` 3883743, is VERIFIED,
  LANDED-READY (V05). The own-pin bump (f127816 and both finish keys) is on main 9d2ee4f.
- The lane-range piece: plan READY (V06), build VERIFIED, LANDED-READY at `builder-lane-range` 7ab6929 (V07;
  notes/reviews/lane-range-2026-12-01.md). The check is done. The piece is on main 6828805, its lane check and test
  the same as 7ab6929's.
- This role's notes through V23 are on main. This role lands them itself, with `land.py land mishmeret-verifier
  notes` from its worktree `~/work/mishmeret-verifier`, which is on its own branch.
- Held from girsa-verifier (Girsa's #358 A; V11 lists them): nine open notes on Mishmeret's code, each already sent
  to mishmeret-builder, none a HIGH or a MEDIUM, not re-checked at main here. Girsa's numbers: #3810, #3447, #3231,
  #3676, #3780, #3798; and three unnumbered (the terminal adapter's LOW 1, the landing skill's `.claude/land.py`, the
  LOW on 075f49a).
- Sent: a NOTE to mishmeret-builder (V01). The watch cannot finish a Mishmeret role, because the config names no
  `night.finish_exit_command` and the settings name no Stop hook. Answered by the own-finish piece.

## Next

1. The land.py failed-release piece (notes/PLAN-LAND-RELEASE.md, Board #7): plan READY ONCE REVISED at 4587fb2
   (V17). The build is VERIFIED, LANDED-READY at `builder-land-release` 4a6d6ee, with NIT 1, notes only (V18;
   notes/reviews/land-release-2026-12-02.md). The check is done. The builder lands it. Mishmeret's own pin and
   Girsa's move by their operators.
2. The no-tmux piece (notes/PLAN-NO-TMUX.md): plan READY ONCE REVISED at `builder-no-tmux` 2aa21b8 (V14,
   notes/reviews/no-tmux-2026-12-02.md), the builder's revision c7d756d notes only, not re-checked. The reviewer did
   not approve the plan at 62d8d6d (Board #6: refine first). At 3b522c3 the builder has answered the reviewer's
   questions, and has not yet revised the proposal (step 1 gains a window of all roles) or asked the route again.
   That waits on piece 1 (V16) and the icon piece (below). **Waiting on the reviewer:** the route, once asked again;
   it blocks step 1's build. A revised plan that changes step 1 is read again here before its build.
3. The tab icon's changing address (notes/PLAN-FAVICON-ADDRESS.md; Girsa's message #8, Board #11 A): plan READY
   ONCE REVISED at `builder-favicon-address` aa5b226 (V20, notes/reviews/favicon-address-2026-12-02.md: LOW 1, the
   link in `_rendered`'s counted table; NOTE 1-2). The build is VERIFIED, LANDED-READY at 9d52596, no findings
   (V21). The check is done; the builder lands it. The piece is done only when the reviewer's tab shows Girsa's icon
   after Girsa's bump (NOTE 2), which is not this role's to run.
   Mishmeret's own pin move to cdbbcdc (`own-pin-cdbbcdc` 22cf363): answered READY TO LAND (V19), the operator's to
   land.
4. A held note (V11) is checked when the builder answers it or a piece touches it.
5. mishmeret-review's first part, the shipped skills reaching every project's starts (notes/PLAN-SKILLS-REACH.md):
   plan READY ONCE REVISED at `builder-review-skill` e9a4e49 (V22, notes/reviews/skills-reach-2026-12-03.md).
   The build is VERIFIED, LANDED-READY at 97761a5, no findings (V23). The check is done; the builder lands it. The
   normalizer's pin move and setup re-run are its operator's (the plan's "When it is done").

Done in earlier sessions: the live-elsewhere piece (notes/PLAN-LIVE-ELSEWHERE.md). The plan was READY ONCE REVISED at
ea646be (V08), the build VERIFIED at be87822 with LOW 1 (V09), and its round 7470a25 VERIFIED, LANDED-READY with no
findings (V10). The builder lands it. The check is done. The favicon piece (notes/PLAN-FAVICON.md): plan READY at
3614f9a (V12), build VERIFIED, LANDED-READY at `builder-favicon` b7638c5 with NIT 1, notes only (V13;
notes/reviews/favicon-2026-12-02.md). The builder lands it. The check is done.

## Scratch

- Deleted on 2026-12-02 (V15): 2026-12-01's scratch, the copies, logs and drivers of V01-V10 and their message drafts.
- Deleted on 2026-12-02 (V16): V11-V14's scratch (fv/, fb/, nt/, two PNGs, msg-v11 to msg-v14c), one path at a time.
- V17's `<scratchpad>/lr/`, V18's `lb/` (copies, mutations, case.sh and its runs), V19's `pin/`, V20's `fa/`, V21's `fb2/`, V22's `sr/` and V23's `sb/` are this session's
  scratchpad, which a later session does not see. Deleted at this session's finish. The review holds what they showed.

## How to resume

- The start reads, then the inbox. A plan or build sent by SendMessage reaches the session while it runs. One sent
  while it is down comes as a Board message, which starts it.
- The watch starts this role while mishmeret-builder runs, and finishes it once the builder is down.
- First: the inbox. Then Next 2's revised plan, or mishmeret-review's next part, whichever the builder sends.

The session is ready to clear and exit.
