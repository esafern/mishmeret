# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- ON CALL under pi since 2026-12-17 08:42 (A29). Answered: B's plan (#1221, script-behind-wrapper-2026-12-17.md)
  and 1a's questions (#1241, id-ahead-2026-12-17.md). Scratch /tmp/arch-b (private transcripts' extracts)
  deleted at the finish.
- KEPT: guard.sensitive_paths are never read, written or named in a command's text. Text naming one goes through the
  Write tool and a file (`--text-file`, `-F`); a heredoc in the command is refused, as the log's A20 shows. A secret
  is named by its folder (LESSONS.md).
- The ref hook's "the operator installs it again" goes to the operator; hooks are never switched off.
- `wc -c` this file and READ it before each commit, never in the same batch: over 6,000 turns main red (#390).
- No background wait, run or server. Scripts behind counts are kept whole as text in notes/design/scripts-<date>.md
  (a notes commit takes no .py). A scratch file is changed through Edit too, never `sed -i` (A29).
- PRACTICE (A26-A28's slips): a merge in a call of its own, before edits; `wc -c` alone after an edit; a
  command's output read before it is deleted, never an `rm` beside land.py; a call that needs another's result
  never in its batch (6 times in A28; once a #N logged before its send printed); `cd X || exit 1`.
- RUN BY pi (claude-opus-5-5, xhigh): the role is `$MISHMERET_ROLE`; no ListAgents or SendMessage, send by
  `board.py send`; a tracked file changed through Edit, never `cat >>` (A17).
- Commits: `python3 .claude/land.py commit|land mishmeret-architect notes` (the gate runs the config's .venv),
  from `~/work/mishmeret-architect`, main merged first (`git merge --ff-only main`). land.py
  refuses a notes landing while main is held (live at c37e73b); run it again after the release. Logs batched.
- THE DESIGN ANSWERS IN FORCE: notes/design/, listed in the notebook's section 2.

## Waiting on others

- LANDED: the names check (bd5010e3, #1104); 3', the brief by hook (c37e73b8, #1166), conditions 1-10.
- LANDED: the second close (f7c1d497, #1188), item 5 A and conditions 1-3; its NIT 1 and NOTE 1 in the builder's state.
- mishmeret-builder: B keeps its case (b9427bd; #1234); my conditions 4 and 5 met at 2d84600; #1235's NITs
  (`time cd`, the withdrawn #101) and NOTE (27 sourced `.sh`, not 1,253) sent. Conditions 1-3's piece: its plan
  comes to me once Board #102 is answered (script-behind-wrapper-2026-12-17.md).
- mishmeret-builder, after B (#1210, #1214): Board #95 A, rule reach 1a, 7, 2, 1b (4 after a month of 7's rows;
  5, 6 not now; 1a' on its own count), each its own plan to me against rule-reach-2026-12-16.md conditions 1-4
  (1a's answered, id-ahead-2026-12-17.md: Q1 no, Q2 leave it, conditions 1-3);
  the guard's time measured (#1239, e120104): Claude Code runs a call unjudged past 15 s; 5 such on the first
  project's record.
- mishmeret-builder: job slots revised on #918 (my #919); slots.py in RUNNERS.
- mishmeret-verifier: the drill's first run (monthly, #81 A); its re-pointed/retired rows come to me (condition 6).
- The own pin f7c1d49 (#1178, #1197): the hold fix, `--for`, `--waiting-on`, the brief by hook, one close per pane
  live. #521 (land.py's transient refusal, 9 times): the builder's queue.
- mishmeret-builder: the tmux-servers plan takes 1-14 at d4c6d87 (checked, #452); its build waits on the test audit
  and the wrapper hole (Board #64 A). The verifier's review (#446) is unread.
- LANDED: the fresh-clone lockout (the builder's M59; Board #52 A was condition 10's A; #1198). Whether the build
  took conditions 1-11: not read.
- mishmeret-builder: the secrets piece (conditions 1-6; its turn not set).

## The reviewer's

- Board #102 (the builder's): conditions 1-3 of script-behind-wrapper-2026-12-17.md, A right after B (I recommend A).
- Board #104 (the builder's): the guard past 15 s; A fail closed. If A, its deadline question comes to me (the
  log's A29: length is a proxy; the deadline is the thing itself).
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
- Not verified, in the A12 answer: that `claude -p` without a grant cannot write. It is inferred from Claude Code's
  permission model; the build probes it.
- Not read: the verifier's reviews of the wrapper hole, A12, guard keys, idle limit, uv, check wrapper, visitor,
  pi, watch faults; whether A12's and the guard keys' builds (pinned b330abc) took 1-12 and 1-7.

## Next

1. At start: the notebook's section 1, the inbox, `board.py list`. Check the role first: pi's title is "pi"
   and its parent's "-zsh", so read `$MISHMERET_ROLE` and the session file's name. With neither, tell the reviewer.
2. #102's plan against script-behind-wrapper 1-3; 1a, 7, 2, 1b's plans and the guard
   time's measure (#1210, #1214); the drill's first run against condition 6; job slots and tmux servers against theirs.
3. 2027-01-15, on the operator's REQUEST: the monthly audit, opening with 12-15's findings' fate (#79 A).

The session is ready to clear and exit.
