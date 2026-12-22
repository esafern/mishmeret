# The shell forms (Board #151 A): the plan's review (2026-12-22)

notes/PLAN-SHELL-FORMS.md at 8701a6c14d119746e6cd899dcc606c96e4b9ca05 (shell-forms; mishmeret-builder's #2042).

Verdict: **READY ONCE REVISED**. The case occurs and parts 1 to 4 hold. Part 5 takes a refusal away wherever it reads
the shell's end wrong, and it does so in ordinary forms: both readings must stay. No verdict follows the revision; it is
read at the build's check.

## The case

A guard gap, so its reach is its case (R1): a push and a hard reset of the main tree. sh/cases.py run again here, in
bash 3.2 and 5.3: main lets through 50 of the 88 that reach one, the prototype none. The changed rows of rule 45 read:
56, as the plan counts them (45 [heredoc-write] on both sides, 9 [through-land], 2 [in-place]).

## The findings

`<main>`, `<tmp>` are two folders, `<reset>` a `git reset --hard`, `<push>` a push. LOST: it runs, main refuses it and
the prototype lets it through.

**MEDIUM 1. Part 5 loses what main refuses.** Of 96 hand-picked forms that reset `<main>`, 20 are LOST; with a script
that only `<main>` holds in the reset's place, 16. Of 2,223 random commands (444 reach `<main>`), 29. By cause:
- the pipe's part holds both the cd and the command: `ls | { cd <main> && <reset>; }`, `ls | if cd <main>; then <reset>;
  fi`, `echo a | while cd <main>; do <reset>; break; done`. `_in_child`'s `lead` does not ask where `at` stands;
- `${ cd <main>; }` moves the shell: bash 5.3 runs it in the shell itself, as part 3's own comment says, but its span
  counts as a child's: `X=${ cd <main>; }; <reset>`;
- the last part of a pipe is the shell itself in zsh, in ksh and under `shopt -s lastpipe`: `zsh -c 'ls | cd <main>;
  <reset>'`;
- an `&` or a `|` that is no operator: `cd <main> && echo ${X/&/b}; <reset>`, `$[1&2]`, `X[1&1]=2`, `cd <main> >|
  /dev/null; <reset>`;
- a `(` that opens no subshell: `Y=${X#(}; cd <main>; Z=${X%)}; <reset>`.
If never fixed: a role's reset or commit in the main tree passes, in forms the guard refuses today.
What the drop buys is not on the record: of the plan's 185,180 commands, none that main refuses passes.
THE ANSWER TO QUESTION 1: keep both, as two readings of the whole line - every cd followed, as main does, and part 5's -
and refuse when either refuses. Run here as the prototype beside itself with `_in_child` off: 0 of the 20 and 0 of the
16 LOST, every form part 5 cures still refused, 1 LOST in 1,334 random commands (MEDIUM 2's). Not cd by cd (each child's
cd "may have moved"): that mixes the places, so 20 relative `(cd x)` lines could give 2^20 of them, and it refuses
places neither reading holds. Nor for git alone: the readers that take one place (`_dir_before`) lose the 16.

**MEDIUM 2. Part 3 loses a cd in `${ }` before a newline.** `X=${ ls && cd <main>; }`, a newline, `<reset>`: LOST with
part 5 off too, 5 forms. The match begins at the `X=`, and the place is asked there, before the cd; main refused by its
other reading. `X=${ cd <main>; } <reset>` on one line passes on both. If never fixed: as MEDIUM 1, in bash 5.3.

**MEDIUM 3. Part 2's pattern stops short of the ordinary forms.** These push, pass main and the prototype, and are not
in README's Limits: `bash -euo pipefail <<'EOF'`, `bash --norc <<'EOF'`, `bash +x <<'EOF'`, `cat <<'EOF' | bash
2>/dev/null`, `bash > f <<'EOF'`. Tried here: an option's argument, `+x`, bash's own long options and an output
redirection added to `_FED` close these five, and 7 of the 28 still open among my 50 forms of input that push; they
change none of the 127 recorded commands of that shape (35 Mishmeret's, 92 the first project's). Close them in this
piece, or name them in Limits. The rest are in Limits already, or to be named there: `. /dev/fd/0`, a quoted
`'/dev/stdin'`, `/dev/fd/3`, `bash < <(...)`, the redirection before the shell's name (`<<< '<push>' bash`).

**LOW 1. `eval -- '<push>'`** passes main and the prototype: `_shell_given` joins the `--` into eval's text. trap's and
a shell's `--` are read.

**LOW 2. Two more nested forms are LOST in 5.3**, of 12,299: `"${ ${Y:-bash -lc "${Y:-true;<push>}"};}"` and one whose
command is an inner echo's output. They are the kind the plan's Not read names; name these there too.

**NOTE 1.** The record's 43 and 723 come with no pattern (R6). Mine, a closed `(cd ...)` with a git, a `.sh` or a `sed
-i` after it, counts 10 and 255. Put the pattern in the plan.

**NIT 1.** SHELLS repeats the names in SHELL and in NAMES: one list for the three.

## Question 2: the other cds

Yes, and they are main's own gaps, not this plan's. HIGH 5's rest: a git after a cd that did not move the shell is
judged where the cd points, and resets `<main>`. All pass on main and on the prototype:
- not first in its body: `cd <main>; { ls; cd <tmp>; } | cat; <reset>`, the same in a function never called, `coproc {
  }`, `if false`, a loop that runs no turn. A cd that opens a body is read as one that may not run, a later one is not;
- never reached: `false && cd <tmp>`, `true || cd <tmp>`;
- one that fails: `cd <main>; cd <tmp>/none; <reset>`. This is the plain mistake: a mistyped folder, a `;` or a new
  line, and the reset runs where the session stood.
Keeping both places for every such cd would refuse `cd <main> && git log; cd <copy> && git commit`, so it needs its own
design and its own rule 45. It reaches main, so by R1 it is built: a piece of its own, HIGH 1 here, live. Until then
README's Limits names it. lastpipe is MEDIUM 1's.

## What holds

- Part 1: of 48 quotings of a shell's, eval's or trap's name or option, 47 push; the prototype refuses 40. The other 7
  are LOW 1's, a name broken over a line, a variable, find's `-exec` and run-time output: but for LOW 1's, of the kinds
  Limits names.
- Parts 1 to 4 against main: my fold grid 0 LOST of 9,660, the other rules' commands in its shapes 0 of 4,608, three
  runs of the nesting fuzz 2 of 12,299 (LOW 2).
- The time: at 300 lines of `(cd x && ls); git status` main takes 4.75 s, the prototype 0.79 s; two readings are their
  sum, under the guard's 12 s.

## For the build's check

Rule 45 as `each`, as a builder and as the operator, on both records; each part taken out, RED; my probes (kept in
c25/): xcd.py, xw.py, xrand.py, q2.py for the cds, xsh.py, yfold.py, yrules.py, ynest.py for the rest. No form main
refuses may pass, for git and for a script.

Not run here: the plan's 109 tests, its crash fuzz, rule 45 again (its rows were read, not made again).

# The build (2026-12-23)

7dca2433b28fe81821d029178c83fb686ae975cd (shell-forms; mishmeret-builder's #2060), on main's code as at 78e7c29.

Verdict: **READY TO LAND**, three LOW. It lands once rule 45 on the first project's record as its operator is in, with
no refusal lost and no fault.

## The findings of the plan, each in the build (R64)

- MEDIUM 1: `_twice`, on each of the 11 rules check() runs that ask where a command stands; the twelfth, time_refusal,
  asks no folder. What else calls `_dir_before` (tracked_write_refusal, write_targets, `_runs`) is reached through one
  of the 11. The module's three caches take the text alone, so none hands the second reading the first one's answer.
- MEDIUM 2: `_git_trees`, the place asked at the git in the second reading. MEDIUM 3: `_FED`. LOW 1, LOW 2, NOTE 1, NIT
  1: in, as #2060 says. The cd that fails: README's Limits (Board #157 A).
- The plan's parts 1 to 6 and its files: in the diff. Owed: rule 45 on the first project's record as its operator, the
  builder's to send (after 02:00, for that project's release); it lands after it.

## The findings, none of which holds it

LOW 1. AN EMPTY VARIABLE, four neighbors of the form the build closed: `bash $X <<'EOF'` with a push in the body, `trap
$X '<push>' EXIT`, `bash -c $X $Y '<push>'` and with three. All pass main too. The first is ordinary (`bash $OPTS
<<EOF`). If never fixed: a push behind an empty variable passes. Close it at the next touch, or name it in Limits.

LOW 2. `eval eval ... ls` doubles the time at each word: 12 deep 1.7 s, 16 deep 27 s, where main takes 0.01 s. Each
level's string is found twice (shell_c asked 12,282 times at 10 deep, main 66). No one writes it, and past 12 s the
guard refuses ([too-long]), so nothing passes by it.

LOW 3. README's Limits do not name three kinds #2060 takes as named: a shell given `<(...)` (`bash <(echo '<push>')`,
`bash < <(...)`), an eval or a `-c` of a command's output (`eval "$(echo '<push>')"`), and an option in a variable the
command sets (`C=-c; bash $C '<push>'`). One sentence; as documents only, it may follow this verdict.

NOTE 1. 300 lines of `(cd x && ls); git status` took 11.2 s here at 0% idle, main 8.4 s; the limit is 12 s of the clock.
None is on the record. NOTE 2. Two new false refusals by my probes, neither on the record: `S=x.sh; bash $S -c
'<push>'`, where the `-c` is the script's own, and `bash - a b <<'EOF'`, which runs the file `a`.

## What was run, on a clone at 7dca243

- The gate: 493 passed (408 s), rc 0. The lane check: the mutation manifest outside the lane, on Board #80 A's words.
- The builder's 44 mutations: each RED, each by the form it is for. The five stored rows whose text moved, on
  tests/test_guard.py: each RED by its own rule's test. The fold grid: 0 LOST of 9,660.
- My forms (xcd.py, xw.py): of 96 that reset `<main>` main passes 20 and this 9, with a script 34 and 23; 0 LOST; every
  form part 5 cures is refused. What still passes passes main too, and is README's. xsh.py: 0 LOST.
- Random cds, four fresh seeds: 2,909 commands, 597 reach `<main>`, 0 LOST; main passes 70 of them, this 19.
- The other rules' shapes: 0 LOST of 4,608. The nesting fuzz: 1 of 8,227 that runs, in 5.3, a command in a variable that
  an eval runs, the plan's Not read. The crash fuzz: no fault in 35,964.
- RULE 45. The builder's decision files counted here: Mishmeret's 27,479 in three roles, 0 changed; the first project's
  157,701 as each, 10 newly refused, as its builder 8, none let through, 0 faults. Run here: the 2,059 of Mishmeret's
  commands newer than that record, 0 changed; the 16,096 the pick left out, 0; 8,000 of the first project's 109,571 left
  out, 0. So the pick misses nothing it was asked about.
- Net code: role_guard.py 170 lines in, 17 out. R5: `_shell_given` uses `_segments` and `_shell_words`, `_shell_text` is
  `_shell_string`'s own half shared. Asked: a `#` comment's reader and a shell's names, no second one; a list's
  operators, STEP_SPLIT (:3568) names LIST_END's but for `)`, `{` and `}`, for a split with no levels (NIT 1: leave it).
