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
same behind `X=1`, `nohup` and check.py's `--` (6 forms, two scripts behind three prefixes - the verifier's NIT 1).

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
2. THE ENUMERATION (#938 condition 2): every pattern built on BOUNDARY reads PREFIX or is named in a list beside
   PREFIX_READERS, each with its true reason; the test that holds PREFIX_READERS to the file
   (test_prefix_readers_lists_every_pattern_that_compiles_prefix) also reads every pattern built on BOUNDARY and fails
   on one in neither list. Named, not reading PREFIX (the verifier's MEDIUM 1, LOWs 2-3):
   - CD and KEYWORD_CD: NOT because no wrapper runs a builtin - an assignment, a redirection, `command` or `builtin`
     before cd still moves the shell (bash 3.2 and sh, all five; zsh, all but `command cd`), and neither reads them:
     `X=1 cd <main> && git reset --hard` passes the hook where `cd <main> && git reset --hard` is refused
     [main-tree]. Reading cd behind the whole PREFIX would be wrong the other way (`nohup cd`, `env cd` move
     nothing). 0 such cds on either record. A HOLE OF ITS OWN: its turn put to the reviewer (Board #103, which
     replaced #102 and #101), named in "What it still cannot read" and README's Limits.
   - SOURCE: it reads what a script's body sources, never what a command sources; no rule reads a file a command
     sources, bare or behind anything (`source push.sh`, `. ./push.sh` let through). On the record: Mishmeret 0, the
     first project 1,238, 1,205 of them a venv's activate. Named in "What it still cannot read" and Limits.
   - STDIN_SHELL and PIPED_TO_SHELL are not on BOUNDARY and read their own list (assignments, env, exec, command),
     not PREFIX: `nohup bash <<'EOF'` holding a push is let through, and behind timeout, sudo, time, nice, check.py's
     `--`, and `| nohup bash`. None on either record. Named in the list and in "What it still cannot read"; not
     folded into this piece, so its rule 45 stays SCRIPT's alone.
3. README's Limits loses the sentence on `nohup bash push.sh` and gains the three above; REFERENCE.md says what is
   read.
4. ONE READER, NOT DONE HERE (the verifier's NOTE 1): after item 1, SCRIPT and TMUX_SCRIPT differ only in their
   groups, the lookahead and TMUX_PREFIX. Main refuses `bash -n push.sh` [push] (bash's -n reads and does not run);
   the prototype also refuses `nohup bash -n push.sh`, the same old false refusal behind a wrapper. Kept as it is,
   named in "What it still cannot read"; merging the two is a later touch.

## Measure

THE PROTOTYPE (item 1 on a copy of main 4213100): every form of the case REFUSED with its bare form's tag (my 26 cases,
26 refused; the verifier's re-run, 27 of 27).
RULE 45 ON THE PROTOTYPE (decide.py `each`, the commands holding `.sh`, which alone SCRIPT can match): Mishmeret
"judged 2105: newly refused 0, newly let through 0, faults 0". The first project's: "judged 15815: newly refused 5,
newly let through 0, faults 0". Each of the 5 is a script behind `env -u NAME` or an assignment, now read, refused as
its bare `bash <script>` is: 4 [piped-check] (three of the ui-steward's commands and one of the verifier's, each a
scratch script holding `pytest ... | tail` or `| grep`), 1 [land-role] (a verifier's scratch script running
`board.py send` as the operator). So the cost is the fix's own intent: those scripts' checks are written to a file,
and a role sends as itself. A script decide.py cannot read (a scratch script since deleted) is judged as empty, on
both sides: the record's newly-refused count is a floor.

## The build

e5dbe99 (the build; b9427bd before the rebase on 7e3851e), 7eddcaa (#1228's condition 4; was 4bb509b), then wording
and pointers alone (bd8e634, bdfa46a, 2b6e67f, fea9484, 1eb0076; were 782a95c, 2d84600, e07d9d3, f0ab6dc, 4b3dbf6:
PREFIX_NOT_READ's reasons, README, REFERENCE.md, this plan; no pattern changed). The verifier's NIT 3 on 43f3b58.
- SCRIPT reads PREFIX, its word never an assignment; SCRIPT in PREFIX_READERS; PREFIX_NOT_READ, each entry a reason
  and a case the test runs.
- Mutations (notes/script-behind-wrapper/mutations.json, guard-measure's mutate.py): 7 rows, 7 RED (s7, SCRIPT
  reading any `.sh` word, added with the verifier's NIT 1: RED on the `nohup ls *.sh` line alone); s1 (SCRIPT
  without PREFIX) also RED on the behavior test alone ("AssertionError: X=1 bash push.sh"). The drill's manifest
  names the file (Board #80 A).
- The suite at b9427bd: "416 passed in 342.22s".

THE BUILD'S RUN OF RULE 45 (main 05ffece, role_guard.py the same at c241aae, against b9427bd; decide.py `each`, both
records whole, four processes at once): Mishmeret "judged 30427: newly refused 0, newly let through 0, faults 0"; the
first project's "judged 245730: newly refused 5, newly let through 0, faults 0" - the same five as the prototype's
run above, each refused as its bare form.
THE TIME (#938 condition 4): each command's judging time recorded (a scratch copy of decide.py). Shared run: the
total 198 s to 209 s (Mishmeret), 3,860 s to 4,193 s (the first project's). Every command over 10 s there (14, all
the first project's, 17,840 to 36,502 characters), and Mishmeret's three slowest, then timed ALONE through
role_guard.py's own main(), one at a time (notes/guard-timeout/alone.py on the 15 s measure's branch):

| | over 15 s | over 10 s | slowest |
| --- | --- | --- | --- |
| main | 5 | 6 | 26.87 s |
| B | 5, the same five | 11 | 29.57 s |

B adds 0.29 to 2.97 s on those 14 commands, 3 to 36% of their time (most 7 to 17%); the five over 15 s are over
on main already (the 15 s measure's piece). One of Mishmeret's goes 0.74 s to 1.58 s: it runs a script behind
`env -u ... X=...`, which B now reads (587 lines; refusal() 0.426 s with the file read, 0.001 s with reading stubbed).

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
deep; and a script a command writes in the same call is read as the file on disk is when judged. A cd behind an
assignment, a redirection, `command`, `builtin` or `time` (MEDIUM 1; Board #103). A file a command sources (LOW 2).
A shell fed a heredoc or a pipe behind a wrapper (LOW 3). `bash -n` read as running its script (NOTE 1). A quoted
script path, `bash "push.sh"` (the architect's B: 194 commands on the two records), and a script without `.sh`.

## The review

mishmeret-verifier's #1225 on f2aa1c3: READY ONCE REVISED (notes/reviews/script-behind-wrapper-2026-12-17.md). Its
re-run: the record now 30,730 and 246,236 triples, 64 and 1,522 of the form; the prototype 27 of 27; rule 45 "judged
2158 ... newly refused 0" and "judged 15870: newly refused 5", the same five. Question 1: the `.sh` filter is sound
(SCRIPT matches none of the 28,572 and 230,366 commands without `.sh`). Each finding taken: NIT 1 in the case,
MEDIUM 1 and LOWs 2-3 in item 2, NOTE 1 as item 4.

mishmeret-architect's #1228 (notes/design/script-behind-wrapper-2026-12-17.md): condition 2 not wholly met - CD's
reason false (its A, the verifier's MEDIUM 1), and the rest of the class unread (its B: a quoted script path, a sourced
file, a shell fed a script on stdin, a script without `.sh`). Its conditions: 1 one pattern for the script a command
runs; 2 its word read as the shell gives it, `source` and `.` as a shell's head; 3 CD, KEYWORD_CD and SOURCE read
PREFIX, a cd behind a prefix read as a keyword's cd (the cost: `env cd <main> && git reset --hard` refused); 4 the
enumeration's class every pattern that finds a command's start, each reason a case the test runs; 5 "What it still
cannot read" and Limits name what remains. Its scope: fold 1-4 into B, or keep B to its case and put 2 and 3 to the
reviewer. TAKEN: B keeps its case - built at b9427bd, reviewed to it, its rule 45 on both whole records running;
condition 4 folded in (4bb509b: each PREFIX_NOT_READ entry a case run, its bare form refused and its reason's form
let through; BASE_BOUNDARY's patterns were in the enumeration already); 5 here and in Limits; 1-3 one piece of their
own, its turn asked of the reviewer as Board #103 (replacing #101, the cd alone, and #102, whose count of sourced
commands was too high: mishmeret-architect's #1235 - 27 sourced `.sh`, not 1,253, would be read). #1235's NIT 1
(`time` before a cd) taken in e07d9d3; its NIT 2 had been 782a95c's.

mishmeret-verifier's #1248 on the build at 43f3b58: READY TO LAND, NITs 1-3 (the review's "## The build, checked once
at its final commit"). Its gate "417 passed"; s1-s6 RED; the case through each side's main(); rule 45 "judged 30730:
newly refused 0 ..." and "judged 246236: newly refused 5 ...", the prototype's five; no command newly past 15 s.
Each NIT taken: 1 the `nohup ls *.sh` assertion reads a body that pushes, so it can fail (s7); 2 README's Limits
name a script without `.sh`; 3 the build's commits named as rebased. The test fix goes back to the verifier once.
