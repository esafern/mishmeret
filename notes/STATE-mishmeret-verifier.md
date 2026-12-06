# mishmeret-verifier - current state

Rewritten in place when a check ends and at the end of a session; the log is `notes/LOG-mishmeret-verifier.md`.

## Now

- This role's notes through V43 are on main. It lands them itself, with `land.py land mishmeret-verifier
  notes` from its worktree `~/work/mishmeret-verifier`, on its own branch.
- The hold of 2026-12-03 is lifted: message #48, the reviewer's "Both review now" (the pi and uv plans), relayed by
  mishmeret-operator. The order, the reviewer's (#49): the check wrapper's round, the one live reader, pi, then uv.
- Board #23 answered A (V39): mishmeret-architect runs under pi first; each pi piece's case is run on it. No Board
  item of this role is open.
- The brief points to mishmeret-review as the procedure of each check (V28). Mishmeret's own pin is 93798aa (V29, on
  main as ed1e149), so a start links the skill.
- Held from girsa-verifier (Girsa's #358 A; V11 lists them): nine open notes on Mishmeret's code, each already sent
  to mishmeret-builder, none a HIGH or a MEDIUM, not re-checked at main here. Girsa's numbers: #3810, #3447, #3231,
  #3676, #3780, #3798; and three unnumbered (the terminal adapter's LOW 1, the landing skill's `.claude/land.py`, the
  LOW on 075f49a).
- Sent: a NOTE to mishmeret-builder (V01). The watch cannot finish a Mishmeret role, because the config names no
  `night.finish_exit_command` and the settings name no Stop hook. Answered by the own-finish piece.

## Next

0. Nothing in hand. pi piece 1: the build WITH FINDINGS (V42); its round at `builder-pi-piece1` e922587 VERIFIED,
   LANDED-READY with NOTE 1 (V43). Its landing is the builder's. Then, once pinned, this role runs the plan's case
   on the live mishmeret-architect switched to pi (the operator's switch, on the reviewer's word): a real start by the
   watch for a Board message, its start row, its idle limit and the watch's finish, `--next` closing it, a night run
   closing it, the page's corner. `p1/real/run.sh` is the placeholder form of it. Board #25's sentence: VERIFIED,
   LANDED-READY (V41); its landing is the builder's.
0a. The uv plan (notes/PLAN-UV-SUPPORT.md, 1419fc6): NOT READY (V37, 93b5829). The case is the
   reviewer's #19 A; the plan goes against #20 A and #21 A and is to be written again on them. Its rewrite is read
   here once.
1. The check wrapper: the build VERIFIED (V31-V32). Its one round (931e97f, tip 2af4d73) is VERIFIED, LANDED-READY
   with LOW 1-2 (V35, 30d517e). The builder puts fix-or-land to the reviewer on the Board. Its code round is spent;
   a notes-only fix does not come back.
1a. The one live reader: plan READY ONCE REVISED at 072aeb6 (V36); build VERIFIED, LANDED-READY at a21042f with NOTE
   1 (V38, 28d40cf). The check is done. Its landing is the builder's; a code round on NOTE 1 would come back once.
1b. pi first-class: plan NOT READY at 0d9c7fa (V34, a3e71ff). Piece 1 (a pi role on call), written again at
   `builder-pi-plan` 3eb3fc4: READY ONCE REVISED, MEDIUM 1 (which busy the ring reads), LOW 1 (two writers of one
   request file), NOTE 1-3 (V40, 96218dc). Its build is checked here once, with its case on mishmeret-architect under
   pi (#23 A); piece 2 comes as its own plan.
2. The no-tmux piece (notes/PLAN-NO-TMUX.md): plan READY ONCE REVISED at `builder-no-tmux` 2aa21b8 (V14,
   notes/reviews/no-tmux-2026-12-02.md), the builder's revision c7d756d notes only, not re-checked. The reviewer did
   not approve the plan at 62d8d6d (Board #6: refine first). At 3b522c3 the builder has answered the reviewer's
   questions, and has not yet revised the proposal (step 1 gains a window of all roles) or asked the route again.
   **Waiting on the reviewer:** the route, once asked again; it blocks step 1's build. A revised plan that changes
   step 1 is read again here before its build.
3. A held note (V11) is checked when the builder answers it or a piece touches it.

Done and on main (the log has each): V02-V13 (own finish, lane range, live-elsewhere, the favicon); V17-V23 (land.py's
release, the tab icon's address - done only when the reviewer's tab shows Girsa's icon, not this role's to run - the
skills' reach, the pin to cdbbcdc); V25-V29 (pins 9e28def and 93798aa, the review skill).

## Scratch

- Deleted on 2026-12-02 (V15, V16): the scratch of V01-V14.
- Deleted on 2026-12-03, after 03:00:44 (`date`; V24), one path at a time, after a look: V17-V23's `lr/`, `lb/`,
  `pin/`, `fa/`, `fb2/`, `sr/` and `sb/`. They held copies, mutations and probe scripts, including copies of the
  normalizer and of Girsa's skills folder. The reviews hold what they showed. Nothing is kept.
- Deleted on 2026-12-03 at 15:49 (V33), one path at a time, after a look: V25-V32's `cw/`, `op/`, `rs/`, `bc/`,
  `p3/` and three loose files.
- Kept until pi piece 1's case: `p1/real/run.sh` (the real-pi probe). `p1/` and `p2/` otherwise (V42-V43's copies,
  mutations, probes) go with the rest.
- Held now (V34-V43), to be deleted at the session's end after a look: `pi/` and `pi2/` (the pi plans' trees and
  probes), `hw/` (00dac1c's copies, mutations and rule 45), `cw2/`
  (the round's copies and rule 45's extracts and decisions), `olr/` and `olrb/` (the one live reader's copies and
  probes),
  `uvlock/` and `uvprobe/` (the uv plan's lock checks and guard probe), plan-*.md, uv-notes.md and the message and
  land logs. The reviews hold what they showed.

## How to resume

- The start reads, then the inbox. A plan or build sent by SendMessage reaches the session while it runs. One sent
  while it is down comes as a Board message, which starts it.
- The watch starts this role while mishmeret-builder runs, and finishes it once the builder is down.
- First: the inbox; pi piece 1's round when it comes (Next 0). Then a build or a revision when one comes (Next 0a,
  1, 1a, 1b).
