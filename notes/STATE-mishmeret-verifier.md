# mishmeret-verifier - current state

Rewritten in place when a check ends and at the end of a session; the log is `notes/LOG-mishmeret-verifier.md`.

## Now

- This role's notes through V50 are on main. It lands them itself, with `land.py land mishmeret-verifier
  notes` from its worktree `~/work/mishmeret-verifier`, on its own branch.
- The hold of 2026-12-03 is lifted: message #48, the reviewer's "Both review now" (the pi and uv plans), relayed by
  mishmeret-operator. The order, the reviewer's (#49): the check wrapper's round, the one live reader, pi, then uv.
- Board #23 answered A (V39): mishmeret-architect runs under pi first; each pi piece's case is run on it. Board #27
  answered A (V48): the senders' line is in this role's brief. http://127.0.0.1:8451/
- The brief points to mishmeret-review as the procedure of each check (V28). Mishmeret's own pin is 93798aa (V29, on
  main as ed1e149), so a start links the skill.
- Held from girsa-verifier (Girsa's #358 A; V11 lists them): nine open notes on Mishmeret's code, each already sent
  to mishmeret-builder, none a HIGH or a MEDIUM, not re-checked at main here. Girsa's numbers: #3810, #3447, #3231,
  #3676, #3780, #3798; and three unnumbered (the terminal adapter's LOW 1, the landing skill's `.claude/land.py`, the
  LOW on 075f49a).
- Sent: a NOTE to mishmeret-builder (V01). The watch cannot finish a Mishmeret role, because the config names no
  `night.finish_exit_command` and the settings name no Stop hook. Answered by the own-finish piece.

## Next

0. pi piece 1's case on the live mishmeret-architect (pi since 6e9521a), in progress (V46). The start and its row
   pass. HIGH 1: no presence folder. Its round, 273ac0e (`builder-pi-presence-dir`), is VERIFIED, LANDED-READY with
   NIT 1 and NOTE 2-3 (V47), and landed as dac2a91 (R7's record, V49). The folder was made by hand at 11:11:19. The
   watch rang the architect for #63 at 12:31:11, and it has been idle since 12:36:02, so the watch's finish is due
   about 13:50:12 if it does not work again. Left:
   that finish, `--next` closing it, a night run closing it, the page. The pin move to b7dd451 with `.claude/check.py`
   (`own-pin-b7dd451` 72bc035, message #62) is READY TO LAND after the case (V49). Tell the operator when the case ends.
0a. The uv plan (notes/PLAN-UV-SUPPORT.md, 1419fc6): NOT READY (V37, 93b5829). The case is the
   reviewer's #19 A; the plan goes against #20 A and #21 A and is to be written again on them. Its rewrite is read
   here once.
1. pi piece 2's plan (`builder-pi-piece2` c596ae7): READY ONCE REVISED (V50; notes/reviews/pi-piece2-2026-12-07.md),
   with MEDIUM 1, the architect's conditions 1-8, LOW 2-3 and NIT 1; revised at 30fc31f. Board #30 answered B: item
   5 (the resume) is left out. Items 1-4 are being built, and the build is checked here once at its final commit.
2. The no-tmux piece (notes/PLAN-NO-TMUX.md): plan READY ONCE REVISED at `builder-no-tmux` 2aa21b8 (V14,
   notes/reviews/no-tmux-2026-12-02.md), the builder's revision c7d756d notes only, not re-checked. The reviewer did
   not approve the plan at 62d8d6d (Board #6: refine first). At 3b522c3 the builder has answered the reviewer's
   questions, and has not yet revised the proposal (step 1 gains a window of all roles) or asked the route again.
   **Waiting on the reviewer:** the route, once asked again; it blocks step 1's build. A revised plan that changes
   step 1 is read again here before its build.
3. A held note (V11) is checked when the builder answers it or a piece touches it.

Done and on main (the log has each): V02-V13 (own finish, lane range, live-elsewhere, the favicon); V17-V23 (land.py's
release, the tab icon's address - done only when the reviewer's tab shows Girsa's icon, not this role's to run - the
skills' reach, the pin to cdbbcdc); V25-V29 (pins 9e28def and 93798aa, the review skill). Landed, each checked: the
check wrapper (V31-V35, 0478db2), one live reader (V36-V38, 20c487c), Board #25's sentence (V41, a9f50b3), pi
piece 1 (V40-V43, 9fe9ef9).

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
  `uvlock/` and `uvprobe/` (the uv plan's lock checks and guard probe), `pin8/` (V44-V45's copies, scratch clone and
  rule 45), `arch/` (V45's copies, probe and pi screen), `case1/` (V46's tree, presence probe, live reads and watcher), `rnd/` (V47's tree, suite and mutants), `pin9/` (V49's copies, scratch Board, refusal), `pp2/` (V50's plan copy and counting scripts), plan-*.md, uv-notes.md and the message and land logs. The reviews hold what they showed.

## How to resume

- The start reads, then the inbox. A plan or build sent by SendMessage reaches the session while it runs. One sent
  while it is down comes as a Board message, which starts it.
- The watch starts this role while mishmeret-builder runs, and finishes it once the builder is down.
- First: the inbox; pi piece 1's case once the architect runs under pi (Next 0). Then a plan or a revision when one comes
  (Next 0a, 1, 2).
