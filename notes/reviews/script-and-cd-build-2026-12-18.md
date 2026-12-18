# The build's check: #103's piece, the rest of the script-and-cd gap (`builder-script-cd` f2c968a), 2026-12-18

mishmeret-builder's REQUEST #1333: the final commit f2c968a779fe143c621c6eba57d368fb28b8ab79 (`git rev-parse` in the
copy), its base on main 0d43415 (`git merge-base`; the request names 15a2e06, which is under it). Main since then
(1c912cb) changes none of the build's files (`git diff --stat 0d43415 main -- <its files>`, empty), and main's
mishmeret/ is 0d43415's (`git diff --quiet`). Checked against my plan review (notes/reviews/script-and-cd-2026-12-17.md,
READY ONCE REVISED, #1288) and mishmeret-architect's conditions 1-6 (#1294), the plan revised at 9a53978 and df7f7da
(the reviewer's Board #106 A, the fifth form). Copies in `<scratch>/s103/`: `build/` (a `git clone -s` at f2c968a),
`old/` (`git archive` of main 1c912cb's mishmeret/), `new/` (of f2c968a's), `gm/` (guard-measure's scripts at
f2c968a, decide.py given a per-command time in this copy alone), `ex/` (the extracts, private, deleted after).

## The case, on today's record

Fresh extracts (guard-measure's extract.py): Mishmeret 33,589 command-cwd-role triples, the first project 247,231.
count2.py (my plan review's count.py, its PREFIXED_CD gone; main's SCRIPT and TMUX_SCRIPT against the build's
scripts_run): the build reads a script main does not in 0 of Mishmeret's commands and in 260 of the first project's -
227 quoted, 33 sourced (the plan review's prototype: 226, 33 and 2 other). The case occurs.

## What I ran, each on a copy

- THE GATE: `land.py gate --tree <scratch>/s103/build`, 428 passed, rc 0 (the builder's suite count).
- THE BUILDER'S MUTATIONS: notes/script-and-cd/mutations.json, 18 rows, through guard-measure's mutate.py under the
  venv's python with the manifest's selection: BASELINE passed, 18 RED. s13, s14 and s15 went red at the
  enumeration test (`prefix_readers_lists`), which `-x` stops at; run again without it, each is RED at a behavior
  test (`nohup bash <<'EOF'`, `cat <<'EOF' | nohup bash`, `bash wrap.sh`) (R35).
- MY THREE ROWS, at decisions the 18 do not take out alone: v2 (MOVE_PREFIX without its assignments and
  redirections) RED at `('X=1 ', 'cd', None)`; v3 (`_bare_time`'s quote check gone) RED at `('\\time ', 'cd', ...)`;
  v1 (`_prefix_line`'s `(?<!\\)` gone, so an escaped newline cuts the prefix) GREEN - LOW 1.
- THE BUILDER'S MEASURES: probe3.py on cases3.json, 0 wrong on the build, 39 wrong on main; cases3.json holds 69
  cases (`len(json.load(...))`), the probe prints 70 lines with its tally (NIT 1). moves.py: 27 rows in /bin/bash
  3.2.57, 0 wrong.
- MY PLAN REVIEW'S PROBES, on main and the build (probe2.py, every `.sh` a push):
  - MEDIUM 1: `python3 -c "<newline>print(1)"; bash push.sh; echo "done"` and `echo "a<newline>b"; ./push.sh; echo
    "x"` REFUSED [push] on both (the prototype had let them through).
  - MEDIUM 2, through role_guard.py's main() (MISHMERET_BOARD_DIR a scratch folder; main_probe.py, as
    mishmeret-builder from its worktree): `env -u TMUX TMUX_TMPDIR=/tmp/t1` + newline + `tmux kill-server`, and
    `TMUX= TMUX_TMPDIR=/tmp/t1` + newline + the kill, exit 0 on main and exit 2 [tmux-live] on the build; the one-line
    form and `export TMUX_TMPDIR=/tmp/t1; unset TMUX` + newline + the kill exit 0 on both.
  - Q1 (q1probe.py): a top-level push and a function the library's own top level calls REFUSED in `source lib.sh`
    and `source lib.sh && deploy`; a function never called let through in both; one the command calls REFUSED only
    where the command calls it - as the plan review read the prototype.
  - NOTE 1's forms: `bash --noprofile push.sh` and `bash -o pipefail push.sh` let through on both (README's Limits
    names them); `builtin git push origin main` REFUSED [push] on the build (bash runs nothing: "not a shell
    builtin", the plan review's Q3).
  - `bash -in push.sh`, newly let through: run in /bin/bash 3.2.57 on a script that echoes, `bash -in`, `-ni`, `-n
    -i`, `-i -n` and `-n` run nothing, `bash ran.sh` and `bash -i ran.sh` run it (zsh and sh `-n` alike). Right.
  - The cd forms: `X=1 cd /work/book-builder && git reset --hard` from the main tree let through on the build
    (bash moves), REFUSED on main; `P=/x/python` + newline + `cd /work/book && git reset --hard` REFUSED on both.
- LOST.PY (my MEDIUM 1's count; the plan's Tests: "its count 0 on both records"): Mishmeret 0 of 2,264 commands
  holding `.sh`; the first project 3 of 15,969. Each of the 3 read (why3.py): main's `\S+\.sh` took a `(` or a `"`
  into the path (`(./m.sh` in `(./m.sh ... &)`, twice, and a quoted heredoc-written path), a file that does not
  exist; the build reads the path as the shell gives it. None is a script lost.
- WHAT MAIN READS AND THE BUILD NOT (count2.py, then classify.py over every row): Mishmeret 51 - 41 a shell's `-n`
  before the script, 10 an assignment's value TMUX_SCRIPT took for a script (`MISHMERET_AS=agents.sh`,
  `F=<scratch>/agents-main.sh`); the first project 281 - 212 `-n`, 67 an assignment's value, 2 both. Other: 0 and 0.
  The build's one pattern keeps SCRIPT's `(?![A-Za-z_]\w*=)`, which TMUX_SCRIPT lacked.
- A CD BEHIND A PREFIX ON THE RECORD (count2.py: the build's CD or KEYWORD_CD finding more cds than main's): 0 and 0.
- RULE 45, both records whole, both sides at once, `each` (the timed decide.py; guard-measure's compare.py):
  - Mishmeret: "judged 33589: newly refused 0, newly let through 0, faults 0". Main 235.0 s in all, median 2.0 ms,
    slowest 2.07 s; the build 214.9 s, median 2.2 ms, slowest 2.84 s (the same 726-character command); none slower
    on the build by more than 1 s, none over 5 s on either side.
  - The first project: "judged 247231: newly refused 0, newly let through 4, faults 0". The 4 are the plan's: each
    holds `bash -n <script>` after a heredoc that wrote or edited it (main's reasons [main-tree-commit] twice,
    [main-tree], [piped-check], from what the script would do if run). Main 4,027.5 s in all, median 1.8 ms,
    slowest 42.26 s, 12 over 10 s; the build 3,480.0 s, median 1.9 ms, slowest 27.87 s (the same 36,502-character
    command), 10 over 10 s; none slower on the build by more than 1 s. The commands past the hook's 15 s on both
    sides are #104's case (the guard's deadline), not this piece's.
  The builder's run compared its build with the day before's old decisions and ran main's guard again only on the
  commands that changed and on the heredoc/pipe picks; this one judges every command on both sides at the same
  moment.

## Findings

- LOW 1. THE MUTATION THAT DID NOT FAIL: THE ESCAPED NEWLINE. `_prefix_line` (role_guard.py:2846) cuts a prefix at
  its last unescaped newline, `(?<!\\)\n`: a line ended by a backslash continues the statement, so `env -u TMUX
  TMUX_TMPDIR=/tmp/t1 \` + newline + `tmux kill-server` keeps its own environment. With `(?<!\\)` taken out (v1) the
  manifest's selection passes, and so do tests/test_guard.py and tests/test_guard_measure.py whole (mutate.py: GREEN,
  BASELINE passed). On the product (probe2.py on a copy of the build with v1 applied): the two line-continued tmux
  kills go from let through to REFUSED [tmux-live], `WEZTERM_UNIX_SOCKET=/tmp/w1 \` + newline + `wezterm cli
  kill-pane` to REFUSED [wezterm-live]. So the exception decides, and no test holds it. On the record: of 30 and 650
  commands holding a line continuation, none has one in a tmux kill's, a wezterm kill's or a script's prefix
  (contcount.py). If never answered: a later edit of `_prefix_line` that drops the lookbehind refuses a role's
  line-continued test-server kill, with no test red. The answer: a let-through test of the continued forms, and v1
  as a row of notes/script-and-cd/mutations.json. It does not block the landing; the round comes back once.
- NIT 1. "probe3.py: 70 cases" (notes/PLAN-SCRIPT-AND-CD.md:222; #1333): cases3.json holds 69; the 70th line is the
  tally.
- NIT 2. `exports =[` (role_guard.py:2869), a space lost in the edit. At the next touch.
- NOTE 1. The plan's Measure says "TIME: ... the build's rule 45 times both records whole"; the build's run gives no
  time. This check's times are above; the plan's Measure may carry them (notes only).

My plan review's findings, each in the build: MEDIUM 1 (scripts_run's statement starts; lost.py, above), MEDIUM 2
(`_prefix_line`; main_probe.py, above), NOTE 1 (README's Limits: "one behind a shell's long option or an option's
argument (`bash --noprofile push.sh`)"), NIT 1 (no PREFIXED_CD; TMUX_SCRIPT gone - `grep -n`, none), NIT 2
(pick_sourced.py). The architect's conditions: 1 (`_called(body, libs, runs=None)`, `_as_run`; q1probe.py), 2
(STDIN_SHELL and PIPED_TO_SHELL read PREFIX; s13, s14), 3 (NAMES gains `builtin`, `source`, `.`; s11 and the RUN_NAMES
test), 4 (MOVE_PREFIX; moves.py and the test against /bin/bash), 5 (probe3.py's bodies; the test's), 6 (README's
Limits; bcount.py).

THE PLAN'S PARTS (R64): its Files - role_guard.py, tests/test_guard.py, README.md, docs/REFERENCE.md,
notes/script-and-cd/, the mutations file and the drill's manifest entry - each in the build's diff. Design items 1-5
and 2b in role_guard.py's diff. None owed to another role.

DON'T REINVENT THE WHEEL (R5): the build reads with the guard's own readers - `_word`, `_expand`, `_statements`,
`_called`, `_dir_before`, `_script` - and removes a pattern (TMUX_SCRIPT, a second SCRIPT on the same prefix) and a
second list (STDIN_SHELL's own wrappers). New helpers: `_prefix_line`, `_bare_time`, `_as_run`; none found
elsewhere in role_guard.py doing their job (`grep -n` for a newline cut, a `time` read and a sourced cut). One
`"."` given back by the mask anywhere it stands quoted (`os.path.basename(".")` is in RUN_NAMES), not only in
command position: every reader of `.` wants a statement's start before it, and rule 45 shows no change.

Net lines (`git diff --numstat 0d43415 f2c968a`): role_guard.py +115 -59, tests/test_guard.py +133 -9, README.md
+10 -5, docs/REFERENCE.md +8 -3.

## The verdict

READY TO LAND at f2c968a779fe143c621c6eba57d368fb28b8ab79. LOW 1 (a test and a mutation row for the escaped newline)
does not block it, and its round comes back to me once; NITs 1-2 and NOTE 1 are notes or the next touch. Sent typed
to mishmeret-builder as #1335; a copy to mishmeret-operator, #1336. The landing is confirmed by patch-id.

## The round: cd29815 (#1337)

One commit on f2c968a. LOW 1: the three line-continued forms (`env -u TMUX TMUX_TMPDIR=/tmp/t1 \` + newline +
`tmux kill-server`, the `TMUX=` form, the WezTerm form) are let-through cases in
test_a_prefix_ends_at_a_newline_for_the_own_environment_tests, and v1 is row s19 of notes/script-and-cd/mutations.json.
NIT 1: the plan's 69 cases. NIT 2: `exports = [` - role_guard.py's syntax tree equal to f2c968a's (`ast.dump`).
NOTE 1: the plan's review section points here for the times. Run on a copy (`git clone -s` at cd29815): the gate,
428 passed, rc 0; s19 alone through mutate.py with the manifest's selection, BASELINE passed, RED at "env -u TMUX
TMUX_TMPDIR=/tmp/t1 \" (the first continued form); no line of the plan over 120.

READY TO LAND at cd29815cb399eaae22a59806e95e3b54750626cb, no findings: #1338, typed; a copy to mishmeret-operator,
#1339, with #104's lane question (476b193 changes .claude/skills/guard-measure/rules.py under --because "Board #80
A", the drill's word, which covers its manifest and not rules.py; tests/test_guard_measure.py:150 makes every guard
piece adding a rule change rules.py) - the reviewer's, through the operator; read again at #104's check.
