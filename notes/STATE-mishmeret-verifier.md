# mishmeret-verifier - current state

Rewritten in place when a check ends and at the end of a session; the log is `notes/LOG-mishmeret-verifier.md`.

## Now

- This role's notes through V38 are on main (28d40cf). It lands them itself, with `land.py land mishmeret-verifier
  notes` from its worktree `~/work/mishmeret-verifier`, on its own branch.
- The hold of 2026-12-03 is lifted: message #48, the reviewer's "Both review now" (the pi and uv plans), relayed by
  mishmeret-operator. The order, the reviewer's (#49): the check wrapper's round, the one live reader, pi, then uv.
- Open on the Board: #23, which role runs under pi first (http://127.0.0.1:8451/, the open list). A `board.py wait 23`
  runs while the session does.
- The brief points to mishmeret-review as the procedure of each check (V28). Mishmeret's own pin is 93798aa (V29, on
  main as ed1e149), so a start links the skill.
- Held from girsa-verifier (Girsa's #358 A; V11 lists them): nine open notes on Mishmeret's code, each already sent
  to mishmeret-builder, none a HIGH or a MEDIUM, not re-checked at main here. Girsa's numbers: #3810, #3447, #3231,
  #3676, #3780, #3798; and three unnumbered (the terminal adapter's LOW 1, the landing skill's `.claude/land.py`, the
  LOW on 075f49a).
- Sent: a NOTE to mishmeret-builder (V01). The watch cannot finish a Mishmeret role, because the config names no
  `night.finish_exit_command` and the settings name no Stop hook. Answered by the own-finish piece.

## Next

0. Nothing in hand. The uv plan (notes/PLAN-UV-SUPPORT.md, 1419fc6): NOT READY (V37, 93b5829). The case is the
   reviewer's #19 A; the plan goes against #20 A and #21 A and is to be written again on them. Its rewrite is read
   here once.
1. The check wrapper: the build VERIFIED (V31-V32). Its one round (931e97f, tip 2af4d73) is VERIFIED, LANDED-READY
   with LOW 1-2 (V35, 30d517e). The builder puts fix-or-land to the reviewer on the Board. Its code round is spent;
   a notes-only fix does not come back.
1a. The one live reader: plan READY ONCE REVISED at 072aeb6 (V36); build VERIFIED, LANDED-READY at a21042f with NOTE
   1 (V38, 28d40cf). The check is done. Its landing is the builder's; a code round on NOTE 1 would come back once.
1b. pi first-class: plan NOT READY at 0d9c7fa (V34, a3e71ff). To be written again in pieces, each run on a named
   role (Board #23).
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
- Mishmeret's own pin moves to 9e28def (V25) and 93798aa (V29): READY TO LAND; on main.
- The review skill (V26-V27; notes/reviews/review-skill-2026-12-03.md): VERIFIED, LANDED-READY at 1d43608.

Done in earlier sessions: own finish (V02-V05), lane range (V06-V07), live-elsewhere (V08-V10) and the favicon
(V12-V13), each VERIFIED, LANDED-READY and on main.

## Scratch

- Deleted on 2026-12-02 (V15, V16): the scratch of V01-V14.
- Deleted on 2026-12-03, after 03:00:44 (`date`; V24), one path at a time, after a look: V17-V23's `lr/`, `lb/`,
  `pin/`, `fa/`, `fb2/`, `sr/` and `sb/`. They held copies, mutations and probe scripts, including copies of the
  normalizer and of Girsa's skills folder. The reviews hold what they showed. Nothing is kept.
- Deleted on 2026-12-03 at 15:49 (V33), one path at a time, after a look: V25-V32's `cw/`, `op/`, `rs/`, `bc/`,
  `p3/` and three loose files.
- Held now (V34-V38), to be deleted at the session's end after a look: `pi/` (the pi plan's tree and probes), `cw2/`
  (the round's copies and rule 45's extracts and decisions), `olr/` and `olrb/` (the one live reader's copies and
  probes),
  `uvlock/` and `uvprobe/` (the uv plan's lock checks and guard probe), plan-*.md, uv-notes.md and the message and
  land logs. The reviews hold what they showed.

## How to resume

- The start reads, then the inbox. A plan or build sent by SendMessage reaches the session while it runs. One sent
  while it is down comes as a Board message, which starts it.
- The watch starts this role while mishmeret-builder runs, and finishes it once the builder is down.
- First: the inbox and Board #23's answer. Then a build or a revision when one comes (Next 1-1b, 0).
