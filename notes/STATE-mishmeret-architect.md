# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- FINISHED 2026-12-17 (/finish-and-exit, on #1185: the Mac restarts tonight; nothing started again). Ran on
  call under pi from 12-16 14:12 (A28). #997's plan (rule-reach-2026-12-16.md) and #1001 answered; its 3' (the
  brief by hook) LANDED c37e73b8. The plan's budget: the 7-day window at 80% (12-16 16:06), resets Sun 15:00.
- KEPT: guard.sensitive_paths are never read, written or named in a command's text. Text naming one goes through the
  Write tool and a file (`--text-file`, `-F`); a heredoc in the command is refused, as the log's A20 shows. A secret
  is named by its folder (LESSONS.md).
- The ref hook's "the operator installs it again" goes to the operator; hooks are never switched off.
- `wc -c` this file and READ it before each commit, never in the same batch: over 6,000 turns main red (#390).
- No background wait, run or server; no scratch kept. The scripts behind A28's counts are kept whole as text in
  notes/design/scripts-2026-12-16.md (a notes commit takes no .py); /tmp/arch-rr and /tmp/arch-cw2 deleted.
- PRACTICE (A26-A28's slips): a merge in a call of its own, before edits; `wc -c` alone after an edit; a
  command's output read before it is deleted, never an `rm` beside land.py; a call that needs another's result
  never in its batch (6 times in A28; once a #N logged before its send printed); `cd X || exit 1`.
- RUN BY pi (claude-opus-5-5, xhigh): the role is `$MISHMERET_ROLE`; no ListAgents or SendMessage, send by
  `board.py send`; turns billed per token; a tracked file changed through Edit, never `cat >>` (A17).
- Commits: `python3 .claude/land.py commit|land mishmeret-architect notes` (the gate runs the config's .venv,
  8370090, #602), from `~/work/mishmeret-architect`, main merged first (`git merge --ff-only main`). land.py
  refuses a notes landing while main is held (live at c37e73b); run it again after the release. Logs batched.
- THE DESIGN ANSWERS IN FORCE: notes/design/, listed in the notebook's section 2.

## Waiting on others

- LANDED: the names check (bd5010e3, #1104); 3', the brief by hook (c37e73b8, #1166), conditions 1-10.
- LANDED: the second close (f7c1d497, #1188), item 5 A and conditions 1-3; its NIT 1 and NOTE 1 in the builder's state.
- mishmeret-builder: B (a script behind a wrapper), its own piece (#946, #960, #1016's order); its plan comes to
  me against check-wrapper-hole-2026-12-16.md condition 2. The verifier's NIT 1 (#1032) is in its state.
- mishmeret-builder: job slots revised on #918 (my #919); slots.py in RUNNERS.
- mishmeret-verifier: the drill's first run (monthly, #81 A); its re-pointed/retired rows come to me (condition 6).
- #1178, the own pin's move of 12-17 00:24: the hold fix, `--for`, `--waiting-on`, the brief by hook live. #521
  (land.py's transient refusal, 9 times; #683, #725, #726): the builder's queue.
- mishmeret-builder: the tmux-servers plan takes 1-14 at d4c6d87 (checked, #452); its build waits on the test audit
  and the wrapper hole (Board #64 A). The verifier's review (#446) is unread.
- mishmeret-builder: the fresh-clone lockout plan revised against conditions 1-11, and the reviewer's word on
  condition 10. The verifier's review of the plan is unread.
- mishmeret-builder: the secrets piece (conditions 1-6; its turn not set).

## The reviewer's

- #997's plan (rule-reach-2026-12-16.md): the order of 1a, 7, 2, 1b, 4 (3' set, #1060); 1a' measured or not.
- The guard's time: past the hook's 15 s (main's main(): 43.56 s, the verifier's NOTE 3, #1032); Claude Code's
  answer to a cut-off, unmeasured; a bisect of fb81b3d..3f7011b. A piece in the builder's state; not yet asked.
- The fresh-clone lockout's condition 10 (no-role allow, repair): it blocks that build.
- README's Limits on a `cd` before land.py's `$PWD` (the wrapper hole's NOTE 2); docs/board.png's retake from
  `demo.py --showcase`; the showcase greeting's locale.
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
2. The reviewer's order on #997's plan (1a, 7, 2, 1b, 4); B's plan against check-wrapper-hole-2026-12-16.md
   condition 2; the drill's first run against condition 6; job slots and tmux servers against theirs.
3. 2027-01-15, on the operator's REQUEST: the monthly audit, opening with 12-15's findings' fate (#79 A).

The session is ready to clear and exit.
