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
- This role's notes through V29 are on main, with the brief's transition sentence removed.
- The brief points to mishmeret-review as the procedure of each check (V28, the reviewer's word through message
  #36). Mishmeret's own pin move to 93798aa: READY TO LAND (V29), on main as ed1e149, so a start links the skill; the
  brief's "until ... 93798aa" sentence removed after it, on the reviewer's "yes". This role lands them itself, with `land.py land mishmeret-verifier
  notes` from its worktree `~/work/mishmeret-verifier`, which is on its own branch.
- Held from girsa-verifier (Girsa's #358 A; V11 lists them): nine open notes on Mishmeret's code, each already sent
  to mishmeret-builder, none a HIGH or a MEDIUM, not re-checked at main here. Girsa's numbers: #3810, #3447, #3231,
  #3676, #3780, #3798; and three unnumbered (the terminal adapter's LOW 1, the landing skill's `.claude/land.py`, the
  LOW on 075f49a).
- Sent: a NOTE to mishmeret-builder (V01). The watch cannot finish a Mishmeret role, because the config names no
  `night.finish_exit_command` and the settings name no Stop hook. Answered by the own-finish piece.

## Next

1. mishmeret-review part 2, the review skill (notes/PLAN-REVIEW-SKILL.md): the plan READY ONCE REVISED at f8094ba
   (V26); the build VERIFIED, LANDED-READY at `builder-review-procedure` 1d43608, tip 104d4f4 notes only (V27;
   notes/reviews/review-skill-2026-12-03.md). The check is done. Its landing is the builder's; the pin moves and the
   first project's table are their owners'.
2. The no-tmux piece (notes/PLAN-NO-TMUX.md): plan READY ONCE REVISED at `builder-no-tmux` 2aa21b8 (V14,
   notes/reviews/no-tmux-2026-12-02.md), the builder's revision c7d756d notes only, not re-checked. The reviewer did
   not approve the plan at 62d8d6d (Board #6: refine first). At 3b522c3 the builder has answered the reviewer's
   questions, and has not yet revised the proposal (step 1 gains a window of all roles) or asked the route again.
   **Waiting on the reviewer:** the route, once asked again; it blocks step 1's build. A revised plan that changes
   step 1 is read again here before its build.
3. A held note (V11) is checked when the builder answers it or a piece touches it.

Checked in the session of 2026-12-02/03 (V17-V23). Each is on main with the code checked (`git diff --stat` empty
over mishmeret/, tests/ and README.md, 2026-12-03 03:00):
- land.py's failed release (Board #7; notes/reviews/land-release-2026-12-02.md): VERIFIED at 4a6d6ee, landed as
  e89683b.
- The tab icon's changing address (Board #11 A; notes/reviews/favicon-address-2026-12-02.md): VERIFIED at 9d52596,
  landed as ff15b11. It is done only when the reviewer's tab shows Girsa's icon after Girsa's bump; that is not this
  role's to run.
- The shipped skills reaching every start (notes/reviews/skills-reach-2026-12-03.md): VERIFIED at 97761a5, landed
  as 6c22d2a. The normalizer's pin move and setup re-run are its operator's.
- Mishmeret's own pin move to cdbbcdc: READY TO LAND (V19); main's pin is cdbbcdc.
- Mishmeret's own pin move to 9e28def (`own-pin-9e28def` 2aa97df, message #23): READY TO LAND, NOTE 1-3 (V25),
  sent 2026-12-03 08:17. Its landing, the Board server's restart and the push are mishmeret-operator's.

Done in earlier sessions: live-elsewhere (V08-V10) and the favicon (V12-V13), each VERIFIED, LANDED-READY.

## Scratch

- Deleted on 2026-12-02 (V15, V16): the scratch of V01-V14.
- Deleted on 2026-12-03, after 03:00:44 (`date`; V24), one path at a time, after a look: V17-V23's `lr/`, `lb/`,
  `pin/`, `fa/`, `fb2/`, `sr/` and `sb/`. They held copies, mutations and probe scripts, including copies of the
  normalizer and of Girsa's skills folder. The reviews hold what they showed. Nothing is kept.
- V25's `op/` in this session's scratchpad: three copies of 2aa97df (`tree` and `tree2` relinked, `tree2` with a
  made-up grant), scratch state, Board and tmux folders, `suite.log`. Deleted at the session's finish.
- V26's `rs/` in the same scratchpad: the prototype's copy `proto/`, its diff, the mutations' copy and logs `mut/`,
  the first project's two files at ed059eae0, `own-read.md`. V27's `bc/`: copies of 1d43608, 104d4f4 and the merged
  tree, the mutations' copy and logs, `v1.sh`, the normalizer's copied config. V29's `p3/`: two copies of 2d6dc76
  (one with a made-up grant, one relinked), scratch folders, `suite.log`. Deleted at the session's finish.

## How to resume

- The start reads, then the inbox. A plan or build sent by SendMessage reaches the session while it runs. One sent
  while it is down comes as a Board message, which starts it.
- The watch starts this role while mishmeret-builder runs, and finishes it once the builder is down.
- First: the inbox. Then the builder's next plan (its state orders the check wrapper next), or Next 2's revised plan.

The session is ready to clear and exit.
