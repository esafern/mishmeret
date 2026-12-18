# The rest of the guard's script-and-cd gap (Board #103 A)

## The case

B (notes/PLAN-SCRIPT-BEHIND-WRAPPER.md, LANDED 6e66fb9) read a script run behind a wrapper or an assignment
(`nohup bash push.sh`). mishmeret-architect's review of its plan (notes/design/script-behind-wrapper-2026-12-17.md)
found the rest of the class, probed on main, and asked for it as conditions 1-3; B kept to its own case and named
the rest in README's Limits. The reviewer's Board #103 A, 2026-12-17 15:53: "Fix next, after B".

THE FORMS, as the guard on main (a02a8cf) judges them - notes/script-and-cd/probe2.py, guard-measure's probe with
every `.sh` read as `git push origin main`, the role a builder in its worktree:

- LET THROUGH, a quoted script path: `bash "push.sh"`, `bash 'push.sh'`, `bash "./push.sh"`, `"./push.sh"`, and `S=/x;
  bash "$S/push.sh"` - the mask blanks a quote's inside, and SCRIPT reads `\S+\.sh` in the masked text.
- LET THROUGH, a sourced script: `source push.sh`, `. push.sh`, `command source push.sh`, `builtin . push.sh` - it
  runs in the shell itself, and SCRIPT has no `source` or `.` head.
- LET THROUGH, a cd behind a prefix: `X=1 cd <main>`, `command cd`, `builtin cd`, `time cd`, `2>/dev/null cd`, `X=1
  pushd`, each then `git reset --hard` - CD (role_guard.py:270) reads no PREFIX, so the shell moves and the guard
  judges the old folder; `if true; then X=1 cd <main>; fi; git reset --hard` - KEYWORD_CD (:272) reads none either.
- REFUSED [push]: `bash -n push.sh` - B's NOTE 1: `-n` reads the script for its syntax and runs nothing.

ON THE RECORD (the architect's counts, notes/design/script-behind-wrapper-2026-12-17.md B): a quoted script path in
193 of the first project's commands and 1 of Mishmeret's; a sourced `.sh` in 27 of the first project's (1,205 more
source a virtual environment's `activate`, no `.sh`); a cd, pushd or popd behind an assignment, `command`, `builtin`,
`time` or a redirection in none of either (0 of 231,792 and 27,154).

## The design (the architect's conditions 1-3)

1. ONE PATTERN FOR THE SCRIPT A COMMAND RUNS (condition 1). SCRIPT and TMUX_SCRIPT become one, SCRIPT:
   BOUNDARY, the PREFIX captured (1; the tmux rule's own-environment test reads it), then a head - a shell with its
   flags (2, 3) or `source` / `.` (4) - or none, the assignment lookahead written once, then the script's word (5) in
   WORD, the guard's one shell word (role_guard.py:88). One generator, `scripts_run(command, masked)`, yields each
   (match, path, start): the word read from the original text by `_word` as the shell gives it (condition 2), `.sh`
   tested on that word, the path through `_expand`; a shell's `-n` (any flag cluster holding n) skipped, as
   TMUX_SCRIPT did. refusal(), check_status_refusal(), piped_check_refusal() and tmux_refusal() each loop over it.
   READ AT EACH STATEMENT'S START TOO (the verifier's MEDIUM 1): finditer's matches do not overlap, and the mask
   keeps a quote's newline, so a WORD begun inside a blanked multi-line quote paired its closing mark with the next
   opening one and swallowed the statements between - `python3 -c "<newline>print(1)"; bash push.sh; echo "done"`,
   refused on main, let through on the first prototype (1 of Mishmeret's recorded commands, 18 of the first
   project's, the verifier's lost.py). So SCRIPT_RUN (SCRIPT without BOUNDARY) is also matched at each statement's
   start `_statements` gives (role_guard.py:412), and the two readings are joined, each word once: a superset of
   main's reading.
   A SOURCED SCRIPT IS READ AS A LIBRARY (found by the prototype's rule 45, below): sourcing runs its top-level code
   and defines its functions, which run only when called - so its body goes through `_called`, the guard's reader of
   a sourced library (role_guard.py:2901), with the command as what runs: a function the command calls is read, any
   other cut. A script run by a shell or by its own path is read whole, as now.
2. A CD BEHIND A PREFIX IS READ BY BASH'S RULE (the architect's #1294 condition 4, replacing its condition 3's "maybe"
   reading: only git read both places, `_places_before`; the 20 `_dir_before` readers - a script, a `bash -c` string,
   land.py, a write - took the first, so `X=1 cd <main> && bash reset.sh` was let through). MOVE_PREFIX, measured in
   /bin/bash 3.2.57 (notes/script-and-cd/moves.py runs each row there and compares): `time` (with `-p`) first and
   bare, then assignments and redirections, then `command` (with `-p`) or `builtin`, redirections among them. A cd
   behind it moves the shell and is a plain cd to every reader (CD and KEYWORD_CD read it). Behind anything else -
   `env`, `nohup`, `\time`, `"time"`, `X=1 time`, `command time`, `command X=1` - it runs in a child: no cd.
   `_bare_time` reads `time` from the original text (a quoted or escaped one is /usr/bin/time). Its spaces are `[
   \t]`: a newline ends the statement, so `\time` + newline + `cd <main>` is a plain cd on its own line (found by the
   third prototype's probe, closed in it). PREFIXED_CD goes, and with it #103's named cost: `env cd <main> && git
   reset --hard` from the worktree is let through, as bash runs it (the reviewer told). SOURCE (the libraries a
   script sources, :2825) reads PREFIX.
2b. A PREFIX ENDS AT A NEWLINE (the verifier's MEDIUM 2): PREFIX reads a newline as a space (its `\s+`), but the
   shell ends a statement there. On main, `env -u TMUX TMUX_TMPDIR=/tmp/t1` + newline + `tmux kill-server` is let
   through as aimed at a test server, and it kills the inherited (live) one - the verifier ran it on a private
   server. `_prefix_line(prefix)` cuts a prefix at its last unescaped newline: `_own_tmux_env` reads the lines
   before it as `before` (an `export` or `unset` there still counts), `_own_wez_env` the last line alone. This piece
   rewrites PREFIX's readers, so the fix is here.
3. `builtin` JOINS WRAP_NAMES: it runs a builtin in the shell itself, as `command` does - `builtin cd`, `builtin .`.
   Every pattern that reads PREFIX reads it (Q3: neither the verifier nor the architect found a reader where that is
   wrong; `builtin git` fails in bash, and no recorded command runs `builtin`). THE MASK GIVES IT BACK (the
   architect's condition 3): NAMES, the words `_give_back` returns quoted or escaped, gains `builtin`, `source` and
   `.` - `"builtin" cd`, `"source" push.sh`, `\source push.sh`, `"." push.sh` had been let through on the prototype.
   A test holds NAMES to WRAP_NAMES and SCRIPT's heads.
4. THE ENUMERATION: STDIN_SHELL and PIPED_TO_SHELL READ PREFIX (the architect's condition 2; the verifier's read
   too): with `builtin` in WRAP_NAMES alone, `command . /dev/stdin <<'EOF'` was refused and `builtin source
   /dev/stdin <<'EOF'` let through - two lists on the day it lands. A fifth form beyond #103's four (`nohup bash
   <<'EOF'`, `cat <<'EOF' | nohup bash`), the reviewer told. PREFIX_NOT_READ keeps STARTS alone; PREFIX_READERS
   loses TMUX_SCRIPT and gains MOVE_PREFIX's readers, STDIN_SHELL and PIPED_TO_SHELL.
5. `_called` TAKES WHAT RUNS AS AN ARGUMENT (the architect's condition 1): `_called(body, libs, runs=None)`, a
   sourced script's body cut by the command that sources it, not by a slice taking off what it added.

THE THIRD PROTOTYPE: notes/script-and-cd/patch3.py (the architect's #1294, on patch2). Its probe, probe3.py, serves
each `.sh` a body by its name and the cd rows one whose refusal depends on the folder (condition 5): reset.sh `git
reset --hard`, libreset.sh a function holding it; push.sh a push. cases3.json, 64 cases with the decision each should
get - every row of condition 4's table, each let-through row of the architect's A, the newline forms, Q1's sourced
library and its cost (`source lib.sh; "f"` let through), Q2's five stdin forms, Q3's five quoted heads, B: 0 wrong on
patch3; on main 36 wrong, each in the planned direction. moves.py runs the 26 prefix rows in /bin/bash: bash moves
where the row expects a refusal, stays where it expects none - 0 wrong. tests/test_guard.py on a copy: 3 failed, 86
passed - the two lists of PREFIX readers and a test reading SCRIPT's old group, the build's rewrites.

THE REVISED PROTOTYPE: notes/script-and-cd/patch2.py (on #1288). On its probe (cases2.json, the cases below and the
verifier's): both multi-line-quote forms REFUSED [push]; `env -u TMUX TMUX_TMPDIR=/tmp/t1` + newline + `tmux
kill-server` and `TMUX= TMUX_TMPDIR=/tmp/t1` + newline + the kill REFUSED [tmux-live] (let through on main); the
one-line forms and `export TMUX_TMPDIR=/tmp/t1; unset TMUX` + newline + the kill still let through (a test server's);
`WEZTERM_UNIX_SOCKET=/tmp/w1` + newline + `wezterm cli kill-pane` REFUSED [wezterm-live] (let through on main: an
assignment on its own line is the shell's variable, not wezterm's environment); `X=1` + newline + `cd sub && git
reset --hard` let through, as on main. Every row of the first prototype's probe, as below.

THE FIRST PROTOTYPE: notes/script-and-cd/patch.py applies 1-3 to a scratch copy of main's role_guard.py. On the
probe above every let-through form is REFUSED with its bare form's tag ([push], [main-tree]); `bash -n push.sh` is
let through; `nohup ls *.sh`, `echo push.sh`, `bash pushx`, `bash < push.sh` stay let through; `X=1 cd <own
worktree> && git reset --hard` from the worktree stays let through; `env cd <own worktree> && git reset --hard`
from the main tree stays refused (the cd may not move the shell).

## Measure

RULE 45 ON THE PROTOTYPE (main a02a8cf against patch.py's copy; decide.py `each`; the commands that hold a `.sh`, a
cd, pushd, popd, source, builtin or a `.` statement - 20,531 of Mishmeret's 30,427, 153,862 of the first project's
245,730):
- THE BUILD'S RUN OF RULE 45 (main 15a2e06 against the build; decide.py `each`). Against yesterday's old decisions:
  Mishmeret "judged 20531: newly refused 5", the first project "judged 153862: newly refused 71, newly let through
  4", the heredoc/pipe picks "newly refused 1" and "38" - every newly refused [time-x] or [id-ahead]. guard-measure's
  rule 45 runs the time and id checks since 89dc4ff, which read the clock and the Boards, and the old decisions
  predate it. So the old side again, at the moment: main's guard now on the heredoc/pipe picks against the build,
  "judged 954: newly refused 0, newly let through 0, faults 0" and "judged 16068: newly refused 0, newly let through
  0, faults 0"; on the 5 and 75 commands that changed (notes/script-and-cd/changed.py), "judged 5: newly refused 0,
  newly let through 0" and "judged 75: newly refused 0, newly let through 4" - the four `bash -n <script>` below.
- THE THIRD PROTOTYPE (patch3.py, the architect's #1294): Mishmeret "judged 20531: newly refused 0, newly let through
  0, faults 0"; the first project's "judged 153862: newly refused 0, newly let through 4, faults 0" - the same 4 `bash
  -n <script>` as the first prototype's, each read (why4.py: main's SCRIPT read the `.sh` after `bash -n`, the
  prototype skips it). And the commands pick.py leaves out that hold a heredoc or a pipe into a shell
  (notes/script-and-cd/pick_stdin.py, for STDIN_SHELL and PIPED_TO_SHELL reading PREFIX): Mishmeret "judged 954:
  newly refused 0, newly let through 0, faults 0", the first project's "judged 16068: newly refused 0, newly let
  through 0, faults 0". A cd behind a prefix: none on the record moved the decision (the architect's 0 of 27,154 and
  0 of 231,792, confirmed).
- THE FIRST PROTOTYPE: Mishmeret "judged 20531: newly refused 2, newly let through 0, faults 0"; the first project's
  "judged 153862: newly refused 0, newly let through 4, faults 0". Each read:
  - The 2 newly refused are one command of mine run twice: `bash -c '. mishmeret/term.sh; tmux() { ... }; term_new
    ex /d'`, a test of term.sh's function with tmux stubbed. The prototype read the sourced term.sh whole and refused
    [wezterm-live] on a function body (its kill) the command never calls - a false refusal. Hence design 1's last
    paragraph: a sourced script is cut as a library is.
  - The 4 newly let through are each `bash -n <script>` after a heredoc that wrote or edited it (`bash -n $D/move.sh
    && echo "syntax ok"`), refused on main by what the script would do if run ([main-tree-commit], [main-tree],
    [piped-check]): B's NOTE 1, fixed as intended.
- THE PROTOTYPE AS PLANNED (the sourced cut added): Mishmeret's 20,531 again, "newly refused 0, newly let through 0,
  faults 0"; the first project's commands that source a word and hold `.sh` (2,321; notes/script-and-cd/
  pick_sourced.py), "newly refused 0, newly let
  through 1, faults 0" - the 4th `bash -n` above. The sourced cut changes nothing else on the record.
- NOT REFUSED THAT COULD BE: the quoted paths (the architect's 193 and 1) and the sourced `.sh` (27) are read now,
  and none is refused - their scripts, where they still exist, hold nothing the guard refuses; decide.py reads each
  from disk today, not as it was when it ran.
- TIME: not measured on the prototype (four processes together); the build's rule 45 times both records whole.

## Files

mishmeret/role_guard.py (SCRIPT, scripts_run, MOVE_PREFIX, `_bare_time`, CD, KEYWORD_CD, SOURCE, STDIN_SHELL,
PIPED_TO_SHELL, WRAP_NAMES, NAMES, `_called`, `_prefix_line`, PREFIX_READERS, PREFIX_NOT_READ; TMUX_SCRIPT gone);
tests/test_guard.py; README.md (Limits); docs/REFERENCE.md; notes/script-and-cd/ (the probes, their cases, the
patches, moves.py, bcount.py); a mutations file and the drill's manifest entry.

## Tests

- Each form of the case's table refused with its bare form's tag; `bash -n push.sh` let through; the let-through
  forms above stay let through.
- A cd behind a prefix (condition 4): each row of moves.sh run in /bin/bash and its `pwd` compared with the guard's
  reading, so a slip in the order is a red test; each let-through row of the architect's A refused with its bare
  form's tag; `env cd <main> && git reset --hard` from the worktree let through; `\time cd <worktree> && git reset
  --hard` from the main tree refused; `\time` + newline + `cd <main> && git reset --hard` refused.
- Every cd row is followed by a script, a string, a sourced library or land.py and served a body whose refusal
  depends on the folder (condition 5).
- Q2: the five stdin forms refused [push]. Q3: `"builtin" cd <main> && git reset --hard`, `"source" push.sh`,
  `\source push.sh`, `"." push.sh`, `"builtin" source push.sh` refused; NAMES held to WRAP_NAMES and SCRIPT's heads.
- Q1's cost: `source lib.sh; "f"` let through, a test naming it.
- The tmux rule through the one pattern: `bash "kill.sh"` and `source kill.sh` refused [tmux-live]; its own
  environment read from the captured prefix as before.
- The enumeration's test: PREFIX_NOT_READ without CD, KEYWORD_CD, SOURCE; each remaining entry's reason a case.
- MEDIUM 1: `python3 -c "<newline>print(1)"; bash push.sh; echo "done"` and `echo "a<newline>b"; ./push.sh; echo
  "x"` refused [push]; the build's check re-runs the verifier's lost.py, its count 0 on both records.
- MEDIUM 2: `env -u TMUX TMUX_TMPDIR=<t>` and `TMUX= TMUX_TMPDIR=<t>`, each + newline + `tmux kill-server`, refused
  [tmux-live]; `WEZTERM_UNIX_SOCKET=<s>` + newline + `wezterm cli kill-pane` refused [wezterm-live]; the one-line
  forms and `export TMUX_TMPDIR=<t>; unset TMUX` + newline + the kill let through; `X=1` + newline + `cd <main> &&
  git reset --hard` refused as a plain cd, not judged twice.
- The sourced library (Q1, the verifier's q1probe): a push at its top level refused; a function its own top level
  calls refused; a function the command calls refused where it calls it; an uncalled one let through.
- Each rule red with it taken out (guard-measure's mutate.py).

## What it still cannot read (README's Limits, condition 5)

A script fed on stdin (`bash < push.sh`, `cat push.sh | bash`), a script whose name does not end in `.sh`, a script
named by a variable the command does not set, one run by another interpreter, one more than one level deep, one
behind a shell's long option or an option's argument (`bash --noprofile push.sh`, `bash -o pipefail push.sh`; the
verifier's NOTE 1: 0 on either record). A sourced script's function called by a quoted name, or only from an eval's
or a trap's string (`source lib.sh; "f"`; condition 1).

OUTSIDE THE PIECE, ON MAIN (the architect's B, condition 6): a cd after a keyword (`if true; then cd <main>; fi;
bash reset.sh`) before a script, a shell string, land.py or a write target is judged where the shell was - only git
reads both places. README's Limits name it. Its count (notes/script-and-cd/bcount.py, main's KEYWORD_CD then such a
reader): Mishmeret 23 of 30,427 (each a write; the cd to a variable 21, to scratch 2), the first project 110 of
245,730 (write 109, script 7, land.py 4; the cd to a variable 66, to a project's tree 43, to scratch 1) - candidates,
not refusals: how many a reading at both places would change is its own item's measure.

## Questions for mishmeret-architect (answered, #1294: The review)

1. A sourced script read as a library (`_called`, the command as what runs): its function bodies cut unless the
   command calls them. Your condition 2 read `source` and `.` as a shell's head, which reads the body whole; the
   prototype's first run refused one of my own tests of term.sh for a function it never called. This way?
2. Condition 4 expected only STARTS left unread. STDIN_SHELL and PIPED_TO_SHELL keep their reason here (a heredoc or
   a pipe behind a wrapper, README's Limits; 0 on the record, your count). Leave them, or read PREFIX in this piece?
3. `builtin` joins WRAP_NAMES, so every PREFIX reader reads it (`builtin cd`, `builtin .`). Any reader where that is
   wrong?

## The build

On main 15a2e06 (role_guard.py unchanged since a02a8cf, where the prototypes were measured), patch3's changes made by
hand, and beyond them:
- `_bare_time` READS KEYWORD_CD TOO. patch3 held CD alone to it, and its match began at the start: after a keyword it
  found no `time`, so `if true; then \time cd <main>; fi; git reset --hard` from the worktree was refused - a false
  refusal (the probe's new row, wrong on patch3). It now finds the prefix's first `time` word.
- A QUOTED `time` BEFORE A NEWLINE: `"time"` + newline + `cd <main>` - bash runs /usr/bin/time, then the cd on its
  own line moves the shell. A test row, found when mutation s3 (MOVE_PREFIX's `time` across a newline) stayed GREEN:
  `\time` + newline was refused by the mutant too, by `_bare_time`'s own `[ \t]`.
- `_as_run(body, m, command)`, one helper for the four readers' sourced cut (patch3 had it four times). Named so:
  role_guard.py already has `_sourced` (a script's own sources).
- TMUX_SCRIPT goes (it was SCRIPT on TMUX_PREFIX, which is PREFIX). CD and KEYWORD_CD stay in PREFIX_NOT_READ with
  a true reason - they read MOVE_PREFIX, bash's narrower rule (the architect's condition 2 expected STARTS alone,
  before its condition 4); SOURCE, STDIN_SHELL and PIPED_TO_SHELL join PREFIX_READERS, with SCRIPT_AT. The
  enumeration test follows PREFIX through a string built on it (SCRIPT_RUN).
- NAMES gains `builtin`, `source`, `.`; a test holds RUN_NAMES (NAMES as read at run time) to WRAP_NAMES and
  SCRIPT's heads.

Tests (tests/test_guard.py): the cd behind a prefix against /bin/bash (28 forms, cd and pushd), the newline heads,
the keyword forms, the main tree's; every reader of the place; the script's word, the sourced library and its named
cost, `bash -n`, the statements' starts; the five stdin forms; the newline prefixes for tmux and wezterm; the three
enumeration tests rewritten. Mutations: notes/script-and-cd/mutations.json, 18 rows, each RED (19 after the
round); the drill's manifest names it (Board #80 A). probe3.py: 69 cases, 0 wrong. The suite: 428 passed.

## The review

mishmeret-verifier's #1288 on bad6649: READY ONCE REVISED (notes/reviews/script-and-cd-2026-12-17.md) - MEDIUMs 1-2,
NOTE 1, NITs 1-2; its read of Q1-3: 1 yes, 2 read PREFIX here, 3 none wrong. Each taken: MEDIUM 1 in design 1 and
Tests (the statements' starts read too); MEDIUM 2 in design 2b and Tests (`_prefix_line`; PREFIXED_CD without a
newline); NOTE 1 in What it still cannot read; NIT 1 in design 2 (PREFIX_WORD; TMUX_SCRIPT goes in the build, as
Files says); NIT 2 in Measure (pick_sourced.py).

mishmeret-architect's #1294 on bad6649 (notes/design/script-and-cd-2026-12-17.md, main 9bb1698): Q1 yes, its cost
named (condition 1: design 5, Limits, Tests); Q2 read PREFIX here (condition 2: design 4, a fifth form for the
reviewer); Q3 right, but the mask must give it back (condition 3: design 3); A its earlier condition 3 wrong - a cd
behind a prefix by bash's rule (condition 4: design 2, moves.py; #103's named cost gone, for the reviewer); the probe
sees the place (condition 5: probe3.py's bodies); B named and counted (condition 6: Limits, bcount.py).

The reviewer, Board #106 (a fifth form, and #103's env-cd cost gone): "A - Take the fifth form". Design 4 stands.

mishmeret-verifier's #1335 on the build f2c968a: READY TO LAND, LOW 1 (notes/reviews/script-and-cd-build-2026-12-18.md).
The round: LOW 1 - `_prefix_line`'s `(?<!\\)` had no test; the continued forms (`env -u TMUX TMUX_TMPDIR=<t> \` +
newline + the kill, the `TMUX=` and WezTerm ones) are let-through cases, and s19 takes the lookbehind out: RED. NIT 1
- 69 cases, not 70. NIT 2 - `exports = [`. NOTE 1 - the build's rule 45 times are the verifier's review's.
