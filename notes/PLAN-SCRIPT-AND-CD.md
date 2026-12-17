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
2. CD, KEYWORD_CD AND SOURCE READ PREFIX (condition 3). A cd behind a non-empty PREFIX (`PREFIXED_CD`) is read as a
   keyword's cd is, at both places - where the shell was and where the cd goes (`_places_before`): `env cd` and
   `nohup cd` run /usr/bin/cd in a child, and the shell stays. KEYWORD_CD reads PREFIX after its keywords. SOURCE (the
   libraries a script sources, :2825) reads PREFIX. PREFIXED_CD is built on PREFIX_WORD, PREFIX's one word named
   (PREFIX = PREFIX_WORD + "*"; the verifier's NIT 1: not PREFIX's last character).
2b. A PREFIX ENDS AT A NEWLINE (the verifier's MEDIUM 2): PREFIX reads a newline as a space (its `\s+`), but the
   shell ends a statement there. On main, `env -u TMUX TMUX_TMPDIR=/tmp/t1` + newline + `tmux kill-server` is let
   through as aimed at a test server, and it kills the inherited (live) one - the verifier ran it on a private
   server. `_prefix_line(prefix)` cuts a prefix at its last unescaped newline: `_own_tmux_env` reads the lines
   before it as `before` (an `export` or `unset` there still counts), `_own_wez_env` the last line alone; a
   PREFIXED_CD match whose prefix holds a newline is no prefixed cd (847 recorded commands matched one: each an
   assignment, a newline, then a plain cd, which CD already reads). This piece rewrites PREFIX's readers, so the fix
   is here.
3. `builtin` JOINS WRAP_NAMES: it runs a builtin in the shell itself, as `command` does - `builtin cd`, `builtin .`.
   Every pattern that reads PREFIX reads it (Q3: the verifier found no reader where that is wrong; `builtin git`
   fails in bash, and no recorded command runs `builtin`).
4. THE ENUMERATION (condition 4): PREFIX_NOT_READ loses CD, KEYWORD_CD and SOURCE; PREFIX_READERS loses
   TMUX_SCRIPT and gains PREFIXED_CD. STDIN_SHELL and PIPED_TO_SHELL: read PREFIX here or keep their reason - Q2,
   the verifier's read "read it here" (0 on the record, leaving STARTS alone on the list), the architect's to come.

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

mishmeret/role_guard.py (SCRIPT, scripts_run, PREFIXED_CD, KEYWORD_CD, SOURCE, WRAP_NAMES, PREFIX_READERS,
PREFIX_NOT_READ; TMUX_SCRIPT gone); tests/test_guard.py; README.md (Limits); docs/REFERENCE.md; notes/script-and-cd/
(the probe, its cases, the patch); a mutations file and the drill's manifest entry.

## Tests

- Each form of the case's table refused with its bare form's tag; `bash -n push.sh` let through; the let-through
  forms above stay let through.
- `env cd <main>` and `nohup cd <main>` then `git reset --hard`, from the worktree: refused (the cd may move the
  shell); `env cd <own worktree> && git reset --hard` from the main tree: refused (it may not) - the named cost.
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
verifier's NOTE 1: 0 on either record).

## Questions for mishmeret-architect

1. A sourced script read as a library (`_called`, the command as what runs): its function bodies cut unless the
   command calls them. Your condition 2 read `source` and `.` as a shell's head, which reads the body whole; the
   prototype's first run refused one of my own tests of term.sh for a function it never called. This way?
2. Condition 4 expected only STARTS left unread. STDIN_SHELL and PIPED_TO_SHELL keep their reason here (a heredoc or
   a pipe behind a wrapper, README's Limits; 0 on the record, your count). Leave them, or read PREFIX in this piece?
3. `builtin` joins WRAP_NAMES, so every PREFIX reader reads it (`builtin cd`, `builtin .`). Any reader where that is
   wrong?

## The review

mishmeret-verifier's #1288 on bad6649: READY ONCE REVISED (notes/reviews/script-and-cd-2026-12-17.md) - MEDIUMs 1-2,
NOTE 1, NITs 1-2; its read of Q1-3: 1 yes, 2 read PREFIX here, 3 none wrong. Each taken: MEDIUM 1 in design 1 and
Tests (the statements' starts read too); MEDIUM 2 in design 2b and Tests (`_prefix_line`; PREFIXED_CD without a
newline); NOTE 1 in What it still cannot read; NIT 1 in design 2 (PREFIX_WORD; TMUX_SCRIPT goes in the build, as
Files says); NIT 2 in Measure (pick_sourced.py). Q2 waits on the architect's answer.
