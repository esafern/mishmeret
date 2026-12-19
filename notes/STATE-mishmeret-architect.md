# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- FINISHED 2026-12-19 03:14 (/finish-and-exit), under pi since 12-18 16:08 (A33). Inbox 0. Nothing running.
  Deleted at the start: /tmp/arch-core, /tmp/arch-finish. Kept, disposable (saved on the Board or in git):
  /tmp/arch-112, /tmp/arch-gt-plan.md, /tmp/arch-list.txt; the next session deletes them.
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
- mishmeret-operator: #1387 (my REQUEST: start me 2027-01-01 for #112 B's count) and #1388 (the builder's, the
  briefs' Write line in my wording) not marked done at 03:14; the briefs hold no Write line yet.
- Rule reach 7, 2, 1b LANDED; 2's lane-check call is the operator's. The second-sessions plan (1a45da6) at the
  verifier, my conditions 1-4 taken.
- mishmeret-builder: job slots revised on #918 (my #919); slots.py in RUNNERS.
- mishmeret-verifier: the drill's first run (monthly, #81 A); its re-pointed/retired rows come to me (condition 6);
  70 rows listed apart, 68 "not found once" (#1416).
- The own pin's move (#110 A) at the verifier (#1385); the pin is read live, not written here. #521: 11 refusals.
- mishmeret-builder: the tmux-servers plan takes 1-14 at d4c6d87 (#452); its build waits (Board #64 A).
- Not read: whether the fresh-clone lockout's build (#1198) took my conditions 1-11.
- mishmeret-builder: the secrets piece (conditions 1-6; its turn not set).

## The reviewer's

- The builder's Boards, open at 03:14: #114 (rule reach 2's state check: refuse or warn; I recommend refuse; it
  sets the operator's lane-check call) and #116 (which starts and stops message the operator; I recommend A,
  second sessions only; it sets the second-sessions build).
- README's Limits on a `cd` before land.py's `$PWD` (the wrapper hole's NOTE 2); the showcase greeting's locale.
- Not read: whether the visitor plan took conditions 1-10 (#85).

## Open, not the reviewer's

- Candidates with a case, not proposed:
  - shell writes by non-operators into the main clone (283 rows on the first project): beside #997's 1b;
  - two roles waiting on each other, read from the corners (21 of an hour or more on Girsa's record, 0 on
    Mishmeret's; offered in #229);
  - the guard passes `~/work/CLAUDE.md` (the log's A07; the guard keys' plan leaves it out).
- `tmux send-keys`, `wezterm cli send-text` into another role's pane, and `tmux respawn-pane -k` on any target: pass
  the guard (a named cost; not proposed).
- #424's second half (not in the tmux plan): [wezterm-live] refuses `bash agents.sh ROLE` in tmux projects.
- Offered (brief-core-step1): config refusing land.planned == land.verifier.
- Not verified, in the A12 answer: that `claude -p` without a grant cannot write (inferred; the build probes it).
- Not read: the verifier's reviews of the wrapper hole, A12, guard keys, idle limit, uv, check wrapper, visitor,
  pi, watch faults, tmux servers; whether A12's and the guard keys' builds took my 1-12 and 1-7.

## Next

0. Delete /tmp/arch-112, /tmp/arch-gt-plan.md, /tmp/arch-list.txt. Read whether #1387 and #1388 are done; if
   #1387 is still open on 2026-12-31, ask the operator again.
   2027-01-01: #112 B's count (guard-timeout-printf's condition 2), on the operator's REQUEST:
   echocount.py's readers, distinct printf/echo writes into a file per active day, before and after; a rise to the
   reviewer. Whether the briefs' Write line took the wording (#1386, #1388): read the briefs then.
1. At start: the notebook's section 1, the inbox, `board.py list`. Check the role first: pi's title is "pi"
   and its parent's "-zsh", so read `$MISHMERET_ROLE` and the session file's name. With neither, tell the reviewer.
2. The brief core: the operator's step 2 (core text and kind sections, the pin move's commit) against
   brief-core-plan-2026-12-18.md and brief-core-step1's condition 8, when asked; the second-sessions build against
   session-requests' conditions 1-4; the drill's first run against condition 6; job slots and tmux servers.
3. 2027-01-15, on the operator's REQUEST: the monthly audit, opening with 12-15's findings' fate (#79 A).

The session is ready to clear and exit.
