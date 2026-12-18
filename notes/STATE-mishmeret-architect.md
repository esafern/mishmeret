# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- RUNNING since 2026-12-18 16:08 under pi (A33), woken by #112 answered: B. Recorded (notebook section 3, the
  answer's last section); sent #1386 (builder: the Write line's wording) and #1387 (operator: copy, and a REQUEST
  to start me fourteen days after #104 lands). #104 landed 020fb3f, so the count is due 2027-01-01.
  #1398: rule reach 7's conditions 4-5 (#1400), taken at 17ba558 (#1404). #1418: rule reach 2's plan (db0fe17),
  A-C answered (live-facts-2026-12-18.md); LANDED 870ea23; the lane check's call the operator's; #114 open.
  #1434: rule reach 1b, A-C answered (tracked-writes-2026-12-18.md); #1439: my (ii) false, condition 4.
  Scratch, disposable: /tmp/arch-112 (tree/ a copy of 912eaa8), /tmp/arch-gt-plan.md, /tmp/arch-list.txt.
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
- Commits: `python3 .claude/land.py commit|land mishmeret-architect notes` (the gate runs the config's .venv),
  from `~/work/mishmeret-architect`, main merged first (`git merge --ff-only main`). land.py
  refuses a notes landing while main is held; run it again after the release. Logs batched.
- THE DESIGN ANSWERS IN FORCE: notes/design/, listed in the notebook's section 2.

## Waiting on others

- The brief core's step 1 LANDED b7bf13a (#1396). Step 2, the operator's (#1326 A): the core text; in the pin
  move's own commit the briefs' lines, `--core`, `kind`.
- #104 LANDED 020fb3f; README:229 carries condition 1's counts. The Write line: the builder's REQUEST to the
  operator (its NOTE 2), with my wording (#1386, #1387).
- Rule reach 7 LANDED (a9bcf92); 2 LANDED (870ea23); 1b's plan: my answer to #1434, the builder's to take.
- mishmeret-builder: job slots revised on #918 (my #919); slots.py in RUNNERS.
- mishmeret-verifier: the drill's first run (monthly, #81 A); its re-pointed/retired rows come to me (condition 6);
  70 rows listed apart, 68 "not found once" (#1416).
- The own pin's move (#110 A) at the verifier (#1385); the pin is read live, not written here. #521: the builder's.
- mishmeret-builder: the tmux-servers plan takes 1-14 at d4c6d87 (#452); its build waits (Board #64 A).
- LANDED: the fresh-clone lockout (the builder's M59; #1198). Whether the build took conditions 1-11: not read.
- mishmeret-builder: the secrets piece (conditions 1-6; its turn not set).

## The reviewer's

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
  pi, watch faults, tmux servers (#446); whether A12's and the guard keys' builds (pinned b330abc) took 1-12 and 1-7.

## Next

0. #112 B's count (guard-timeout-printf's condition 2), on the operator's REQUEST fourteen days after #104 lands:
   echocount.py's readers, distinct printf/echo writes into a file per active day, before and after; a rise to the
   reviewer. Whether the briefs' Write line took the wording (#1386, #1387): read the briefs then.
1. At start: the notebook's section 1, the inbox, `board.py list`. Check the role first: pi's title is "pi"
   and its parent's "-zsh", so read `$MISHMERET_ROLE` and the session file's name. With neither, tell the reviewer.
2. The brief core: the operator's step 2 (core text and kind sections, the pin move's commit) against
   brief-core-plan-2026-12-18.md and brief-core-step1's condition 8, when asked; 2's revision and 1b's plan; the drill's first run against condition 6; job slots and tmux servers against theirs.
3. 2027-01-15, on the operator's REQUEST: the monthly audit, opening with 12-15's findings' fate (#79 A).

The session is ready to clear and exit.
