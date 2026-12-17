# A script run behind a wrapper or an assignment is read

## The case

mishmeret-architect's #938 B (notes/design/check-wrapper-hole-2026-12-16.md, condition 2): SCRIPT (role_guard.py, the
pattern by which refusal(), check_status_refusal and piped_check_refusal read one level into a script a command runs)
reads no PREFIX, so a script run behind an assignment, a wrapper or check.py's `--` is not read; TMUX_SCRIPT, its
sibling for the live-server rule, does read PREFIX. README's Limits names it.

THE HOLE ON MAIN 4213100 (guard-measure's probe.py, its read handing back a script's body by name - push.sh "git push
origin main", commit.sh "git commit -m x", check.sh "pytest | tail", kill.sh "tmux kill-server"): as the builder in its
worktree, `bash push.sh` and `if true; then bash push.sh; fi` REFUSED [push]; let through: `X=1 bash push.sh`, `env X=1
bash push.sh`, `env -u TMUX bash push.sh`, `nohup bash push.sh`, `timeout 5 bash push.sh`, `nohup ./push.sh`, `X=1
./push.sh`, `sudo bash push.sh`, `time bash push.sh`, `command bash push.sh`, `exec bash push.sh`, `nice -n 5 sh
push.sh`, `2>&1 nohup bash push.sh`, `python3 .claude/check.py -- bash push.sh`, `python3 .claude/check.py -n 5 --
./push.sh` (15 of 17 wrapped forms); `nohup bash kill.sh` and `X=1 bash kill.sh` REFUSED [tmux-live]. As the operator in
the main tree: `pytest; bash commit.sh` REFUSED [through-land], `bash check.sh` REFUSED [piped-check]; let through the
same behind `X=1`, `nohup` and check.py's `--` (5 forms).

THE RECORD (extract.py over both projects' Claude Code and pi transcripts, 2026-12-17): Mishmeret 30,427 distinct
commands, the first project 245,730. Run a script behind a prefix that main's SCRIPT does not read: 64 and 1,517
(by role, Mishmeret: verifier 36, builder 26, operator 2; the first project: ui-steward 806, verifier 337, operator
209, builder 151, none 9, architect 3, demo-operator 2). The scripts most run so: agents.sh 24 in Mishmeret; the
first project's suite_parallel.sh 661, landing_rerun.sh 120, one_test.sh 115, restart_servers.sh 86. So the form is in
daily use and no rule reads those scripts; no recorded command is known to have used it to escape a rule.

## The design

1. SCRIPT READS PREFIX: `BOUNDARY + PREFIX + ...`, and joins PREFIX_READERS. Its script word is never an assignment
   (`(?![A-Za-z_]\w*=)`): with PREFIX, the pattern otherwise backtracks into the last assignment and reads
   `MISHMERET_AS=agents.sh` as a script (9 commands on the record, 4 and 5, each a role variable's value: the
   counts 68 and 1,522 without the lookahead).
2. THE ENUMERATION (#938 condition 2): every pattern built on BOUNDARY reads PREFIX or is named in a list of those
   that need not, with why (CD, KEYWORD_CD: no wrapper runs a builtin; SOURCE likewise), and a test reads
   role_guard.py's patterns and fails on one in neither list.
3. README's Limits loses the sentence on `nohup bash push.sh`; REFERENCE.md says what is read.

## Measure

THE PROTOTYPE (item 1 on a copy of main 4213100): every form of the case REFUSED with its bare form's tag (26 of 26).
RULE 45 ON THE PROTOTYPE (decide.py `each`, the commands holding `.sh`, which alone SCRIPT can match): Mishmeret
"judged 2105: newly refused 0, newly let through 0, faults 0". The first project's: "judged 15815: newly refused 5,
newly let through 0, faults 0". Each of the 5 is a script behind `env -u NAME` or an assignment, now read, refused as
its bare `bash <script>` is: 4 [piped-check] (three of the ui-steward's commands and one of the verifier's, each a
scratch script holding `pytest ... | tail` or `| grep`), 1 [land-role] (a verifier's scratch script running
`board.py send` as the operator). So the cost is the fix's own intent: those scripts' checks are written to a file,
and a role sends as itself. A script decide.py cannot read (a scratch script since deleted) is judged as empty, on
both sides: the record's newly-refused count is a floor.

## Files

mishmeret/role_guard.py, tests/test_guard.py, README.md, docs/REFERENCE.md.

## Tests

- tests/test_guard.py: each form of the case refused with its bare form's tag, by a script body the test writes on
  placeholder paths; `MISHMERET_AS=agents.sh python3 ...` reads no script; the bare and keyword forms as before.
- The enumeration's test (item 2), shown red with a BOUNDARY pattern added that neither reads PREFIX nor is named.
- Each rule red with it taken out (guard-measure's mutate.py); rule 45 on both records whole at the build, with the
  record's slowest command under the old guard and the new against the hook's 15 s (#938 condition 4's form).

## What it still cannot read

A script named by a variable (`bash "$S"`), run by an interpreter other than bash, sh or zsh, or more than one level
deep; and a script a command writes in the same call is read as the file on disk is when judged.
