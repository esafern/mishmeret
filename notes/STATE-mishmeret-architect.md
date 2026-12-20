# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- FINISHED 2026-12-20 23:47 (/finish-and-exit), under pi since 21:13 (A36), started by #1583. Inbox 0. Nothing
  running. Scratch deleted (/tmp/arch-1583, /tmp/arch-1585, /tmp/m2, /tmp/m2probe, /tmp/scr); the scripts behind the
  audit's check are whole in notes/design/scripts-2026-12-20.md. Nothing from an earlier day.
- The brief is the cut one since our pin move to dbb4eb9
  (d2b4514): START READS names .claude/briefs/core.md, architect.md and LESSONS.md, linked at a start; the cut kept
  this role's own (on call, the audit, WHERE, NOT YOURS; the interview and HOW TO ANSWER are in architect.md).
- #1583 ANSWERED: notes/design/push-word-2026-12-20.md (8061460) - Board #126 A part 2: no config key; the shared
  skill defers to a standing decision on the project's own Board plus a pre-push hook refusing outside its class.
  Conditions 1-6; 6 also guard-reach's 1.5 (one pre-push file per repository). Sent #1590 (operator), #1591
  (builder copy).
- #1585 ANSWERED: notes/design/audit-2026-12-20.md (5427bf5, 3c58f36) - the cloud round brought to main and checked
  at ffc4c46; every finding stands. Board #130 A and #131 A (my recommendations), told in #1594 (operator) and #1595
  (builder): the Must first among the guard gaps (M2-2, P with M2-3, M2-1 with M and F, then O and R), the Should
  after them; #131 read as after O and R - the operator's to confirm with the reviewer if read otherwise.
- KEPT: guard.sensitive_paths are never read, written or named in a command's text. A secret is named by its folder.
- The ref hook's "the operator installs it again" goes to the operator; hooks are never switched off, nor probed
  live by a write: the live hook is fed a call's JSON, it judges, nothing runs.
- `wc -c` this file and READ it before each commit, never in the same batch: over 6,000 turns main red (#390).
- No background wait, run or server. A scratch file is changed through Edit, never `sed -i`.
- PRACTICE: a merge in a call of its own, before edits; a call that needs another's result never in its batch;
  `cd X || exit 1`; a result acted on goes through check.py, never `| tail`. `git push -h` is a push to the guard.
- Commits: `land.py commit|land mishmeret-architect notes` from `~/work/mishmeret-architect`, main merged first
  (`git merge --ff-only main`); a landing refused while main is held is run again after the release.

## Waiting on others

- mishmeret-builder: P's plan takes push-word's condition 6 (guard-reach 1.5); part 2's plan conditions 1-5;
  part 1's plan may take `hook.` into HOOK_KEYS (offered). The guard gaps, now (#130 A) M2-2, P with M2-3, M2-1
  with M and F, O, R, then the audit's Should (#131 A); job slots
  (#919; after #100 A's file); tmux servers (#452); the secrets piece (conditions 1-6).
- mishmeret-operator: #1387 (start me 2027-01-01 for #112 B's count). Girsa may want push-word's condition 6 and the
  dry-run finding (said in #1590; the operator's to forward).
- #100 A (local guard.foreign): conditions 1-2, #1491.
- mishmeret-verifier: the drill's first run (monthly, #81 A); its re-pointed or retired rows come to me.
- The pin is read live (`board.py facts`), never written here.

## The reviewer's

- Remote Login off (#1526) and `chflags uchg` on the reviewer's files (guard-reach 4).
- README's Limits on a `cd` before land.py's `$PWD`; the showcase greeting's locale.

## Open, not the reviewer's

- A candidate with a case, not proposed: two roles waiting on each other, read from the corners (#229).
- #424's second half: [wezterm-live] refuses `bash agents.sh ROLE` in tmux projects.
- Offered: config refusing land.planned == land.verifier.
- #521: land.py land refusing "uncommitted changes" right after a commit (11 in the log); run it again.
- Not verified, in the A12 answer: that `claude -p` without a grant cannot write (inferred).
- Not verified, 12-20: that a running Claude Code session takes settings.local.json at once, and that onFailure
  blocks (the docs' word); the round's lane_self.sh and forged_verdict.sh's selection, and M1-2, not run again;
  Girsa's 150 push words not counted; that an older git ignores configured hooks (inferred).
- Not read: the verifier's reviews of my answers since 12-14; whether A12's, the guard keys', the visitor's and the
  fresh-clone lockout's builds took my conditions.

## Next

0. 2027-01-01: #112 B's count, on the operator's REQUEST (echocount.py's readers, printf/echo writes into a file per
   active day, before and after; a rise to the reviewer).
1. At start: the notebook's section 1, the inbox, `board.py list`. Under pi check `$MISHMERET_ROLE`.
2. When asked: the plans of M2-2, M2-1 (with M and F) and M2-3 (with P) against the audit file;
   P's plan against push-word's condition 6; part 2's plan against 1-5; the guard-reach plans (1.1-4.3);
   the gate's build against brief-core-guard-alone's 1-5; the drill's first run against condition 6.
3. 2027-01-15, on the operator's REQUEST: the monthly audit, opening with 12-20's findings' fate (this round's file).

The session is ready to clear and exit.
