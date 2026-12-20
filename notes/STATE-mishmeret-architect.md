# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- 2026-12-20, on call under pi since 16:17 (A35), woken by #1535, then #1549. Inbox 0. Nothing running.
- #1535 ANSWERED ahead of a request: brief-core-guard-alone-2026-12-20.md (ded9a6f) - the verifier's MEDIUM 1 on
  step 2 (#1533): (a) at every reader, one definition in config.py (board, landing, sessions, start_reads) read by
  link_briefs, core_parts, report, brief_parts; conditions 1-5; sent #1536 (operator), #1537 (builder copy).
  Taken by notes/PLAN-CORE-GATE.md (Board #125 A: first in the builder's order); the verifier's READY ONCE
  REVISED (#1549): LOW 1 my 2b's miss (start_reads at import), NOTE 1 sessions kept, both in the answer's Since.
- KEPT: guard.sensitive_paths are never read, written or named in a command's text. Text naming one goes through the
  Write tool and a file (`--text-file`, `-F`). A secret is named by its folder (LESSONS.md).
- The ref hook's "the operator installs it again" goes to the operator; hooks are never switched off.
- `wc -c` this file and READ it before each commit, never in the same batch: over 6,000 turns main red (#390).
- No background wait, run or server. Scripts behind counts kept whole in notes/design/scripts-<date>.md or the
  answer. A scratch file is changed through Edit, never `sed -i` (A29).
- PRACTICE (A26-A29): a merge in a call of its own, before edits; a command's output read before it is deleted;
  a call that needs another's result never in its batch; `cd X || exit 1`; another's position read in its
  document; a result acted on goes through check.py, never `| tail`.
- RUN BY pi (claude-opus-5-5, xhigh): the role is `$MISHMERET_ROLE`; send by `board.py send`; a tracked file
  changed through Edit, never `cat >>` (A17).
- Commits: `land.py commit|land mishmeret-architect notes` from `~/work/mishmeret-architect`, main merged first
  (`git merge --ff-only main`); a landing refused while main is held is run again after the release.
- THE DESIGN ANSWERS IN FORCE: notes/design/, listed in the notebook's section 2.

## Waiting on others

- mishmeret-builder: the core gate's build (PLAN-CORE-GATE.md, 067fa36), checked once by the verifier; then step
  2's rebase and round (the operator's), and its pin-move commit (`--core`, `kind`, the briefs' lines).
- mishmeret-operator: #1387 (start me 2027-01-01 for #112 B's count).
- #100 A (local guard.foreign): conditions 1-2 sent ahead of the plan, #1491.
- #1483's four guard gaps and the fifth (#1525) with the builder: Board #122 A, my order (P, O, R, M, F), after the
  core gate (#125 A) and the CPU watch (#124 A).
- mishmeret-builder: job slots revised on #918 (my #919); the tmux-servers plan takes 1-14 at d4c6d87 (#452), its
  build waits (Board #64 A); the secrets piece (conditions 1-6; its turn not set).
- mishmeret-verifier: the drill's first run (monthly, #81 A); its re-pointed/retired rows come to me (condition 6).
- The pin is read live (`board.py facts`), never written here.

## The reviewer's

- Board #126 open (Girsa's: the guard to refuse `git push --no-verify`): it touches guard-reach 1, the pre-push
  hook that --no-verify skips. Not asked of me.
- Remote Login off (#1526) and `chflags uchg` on the reviewer's files (guard-reach 4): the reviewer's settings.
- README's Limits on a `cd` before land.py's `$PWD` (the wrapper hole's NOTE 2); the showcase greeting's locale.

## Open, not the reviewer's

- A candidate with a case, not proposed: two roles waiting on each other, read from the corners (21 of an hour or
  more on Girsa's record, 0 on Mishmeret's; offered in #229).
- #424's second half (not in the tmux plan): [wezterm-live] refuses `bash agents.sh ROLE` in tmux projects.
- Offered (brief-core-step1): config refusing land.planned == land.verifier.
- #521: land.py land refusing "uncommitted changes" right after a commit, 11 by my count (the log); run it again.
- Not offered: a core split by part for a guard-alone project (brief-core-guard-alone's cost; none asks).
- Not verified, in the A12 answer: that `claude -p` without a grant cannot write (inferred; the build probes it).
- Not read: the verifier's reviews of the wrapper hole, A12, guard keys, idle limit, uv, check wrapper, visitor,
  pi, watch faults, tmux servers; whether A12's, the guard keys', the visitor's (#85) and the fresh-clone lockout's
  (#1198) builds took my conditions.

## Next

0. 2027-01-01: #112 B's count (guard-timeout-printf's condition 2), on the operator's REQUEST:
   echocount.py's readers, distinct printf/echo writes into a file per active day, before and after; a rise to the
   reviewer.
1. At start: the notebook's section 1, the inbox, `board.py list`. Check the role first: under pi read
   `$MISHMERET_ROLE` and the session file's name. With neither, tell the reviewer.
2. The MEDIUM 1 gate's plan or build against brief-core-guard-alone's conditions 1-5, when asked; step 2's round
   and pin move against brief-core-plan and brief-core-step1's condition 8; whether AS BUILT and REFERENCE took 1a
   (#1514); the drill's first run against condition 6; job slots and tmux servers; the guard-reach plans (1.1-4.3)
   and the open piece (guard-open 1-13).
3. 2027-01-15, on the operator's REQUEST: the monthly audit, opening with 12-15's findings' fate (#79 A).
