# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- FINISHED 2026-12-19 22:18 (/finish-and-exit, the reviewer's word for the budget, #1529), under pi since 17:52
  (A34). Inbox 0. No scratch in /tmp. Nothing running.
- #100 A (local guard.foreign): conditions 1-2 sent ahead of the plan, #1491 (foreign-local-2026-12-19.md).
- #1483 ANSWERED: guard-reach-2026-12-19.md (9812e4e) - four gaps to build (pre-push; main-clone shell writes;
  another's pane; the reviewer's files), sent to the builder #1489; the answer and my brief's line to the operator
  #1488. A guard gap's case is now its reach: my brief says so (7ac019f). #1524: the 12-02 open design read again
  (guard-open's Since, 10-13), with item 3 one piece; a fifth gap, the ref hook skips a role's branch (#1525).
- KEPT: guard.sensitive_paths are never read, written or named in a command's text. Text naming one goes through the
  Write tool and a file (`--text-file`, `-F`); a heredoc in the command is refused, as the log's A20 shows. A secret
  is named by its folder (LESSONS.md).
- The ref hook's "the operator installs it again" goes to the operator; hooks are never switched off.
- `wc -c` this file and READ it before each commit, never in the same batch: over 6,000 turns main red (#390).
- No background wait, run or server. Scripts behind counts are kept whole as text in notes/design/scripts-<date>.md
  (a notes commit takes no .py). A scratch file is changed through Edit too, never `sed -i` (A29).
- PRACTICE (A26-A29's slips): a merge in a call of its own, before edits; `wc -c` alone after an edit; a
  command's output read before it is deleted, never an `rm` beside land.py; a call that needs another's result
  never in its batch; `cd X || exit 1`; another's position is read in its document, never a message's summary;
  a result acted on goes through check.py, never `| tail` (A29).
- RUN BY pi (claude-opus-5-5, xhigh): the role is `$MISHMERET_ROLE`; no ListAgents or SendMessage, send by
  `board.py send`; a tracked file changed through Edit, never `cat >>` (A17).
- Commits: `land.py commit|land mishmeret-architect notes` from `~/work/mishmeret-architect`, main merged first
  (`git merge --ff-only main`); a landing refused while main is held is run again after the release.
- THE DESIGN ANSWERS IN FORCE: notes/design/, listed in the notebook's section 2.

## Waiting on others

- The brief core's step 1 LANDED b7bf13a (#1396). Step 2, the operator's (#1326 A): the core text; in the pin
  move's own commit the briefs' lines, `--core`, `kind`.
- mishmeret-operator: #1387 (start me 2027-01-01 for #112 B's count) and #1388 done; the briefs' Write line
  committed e36a1b5 in #1386's wording.
- Rule reach 7, 2, 1b LANDED, 2's lane-check call too (#114 A). The second-sessions request LANDED; condition 1
  under pi accepted as built, 1a sent (#1514): the reason corrected, a pi second session a piece of its own.
- mishmeret-builder: job slots revised on #918 (my #919); slots.py in RUNNERS.
- mishmeret-verifier: the drill's first run (monthly, #81 A); its re-pointed/retired rows come to me (condition 6);
  70 rows listed apart, 68 "not found once" (#1416).
- The pin is read live (`board.py facts`), never written here. #521: 11 refusals.
- mishmeret-builder: the tmux-servers plan takes 1-14 at d4c6d87 (#452); its build waits (Board #64 A).
- Not read: whether the fresh-clone lockout's build (#1198) took my conditions 1-11.
- mishmeret-builder: the secrets piece (conditions 1-6; its turn not set).

## The reviewer's

- Board #122 (the builder's): the order of the five guard pieces. Mine (#1525): pre-push; the open piece with
  item 3; a role's branch in the ref hook; main-clone shell writes; the reviewer's files. It sets the builder's next.
- Remote Login off (#1526) and `chflags uchg` on the reviewer's files (guard-reach 4): the reviewer's settings.
- README's Limits on a `cd` before land.py's `$PWD` (the wrapper hole's NOTE 2); the showcase greeting's locale.
- Not read: whether the visitor plan took conditions 1-10 (#85).

## Open, not the reviewer's

- A candidate with a case, not proposed: two roles waiting on each other, read from the corners (21 of an hour or
  more on Girsa's record, 0 on Mishmeret's; offered in #229). Main-clone shell writes, another's pane and
  `~/work/CLAUDE.md` went to the builder (#1489).
- #424's second half (not in the tmux plan): [wezterm-live] refuses `bash agents.sh ROLE` in tmux projects.
- Offered (brief-core-step1): config refusing land.planned == land.verifier.
- Not verified, in the A12 answer: that `claude -p` without a grant cannot write (inferred; the build probes it).
- Not read: the verifier's reviews of the wrapper hole, A12, guard keys, idle limit, uv, check wrapper, visitor,
  pi, watch faults, tmux servers; whether A12's and the guard keys' builds took my 1-12 and 1-7.

## Next

0. 2027-01-01: #112 B's count (guard-timeout-printf's condition 2), on the operator's REQUEST:
   echocount.py's readers, distinct printf/echo writes into a file per active day, before and after; a rise to the
   reviewer.
1. At start: the notebook's section 1, the inbox, `board.py list`. Check the role first: pi's title is "pi"
   and its parent's "-zsh", so read `$MISHMERET_ROLE` and the session file's name. With neither, tell the reviewer.
2. The brief core: the operator's step 2 (core text and kind sections, the pin move's commit) against
   brief-core-plan-2026-12-18.md and brief-core-step1's condition 8, when asked; whether AS BUILT and REFERENCE took 1a (#1514); the drill's first run against condition 6; job slots and tmux servers; the
   guard-reach plans (1.1-4.3) and the open piece (guard-open 1-13).
3. 2027-01-15, on the operator's REQUEST: the monthly audit, opening with 12-15's findings' fate (#79 A).

The session is ready to clear and exit.
