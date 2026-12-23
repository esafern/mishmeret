# Plan: what a shell is given to run, and where a cd leaves the shell (Board #151 A)

The reviewer's answer to Board #151: the env gap first, then these as one small piece. Its parts: mishmeret-verifier's
HIGH 3 and HIGH 5 (#1825, #1886), the three shell-string forms of #1937, `bash -c '${ <push>; }'` (#1987) and LOW 10
(#2010). Main's push waits for it (Board #152 A).

## The case

Each form run in bash 3.2 and 5.3 with a stub in git's place, then judged by main's guard (ca75b77's) as a builder. How
many of those that reach a push, or a hard reset of the main tree, main lets through: 50 of 88.

- THE SHELL'S OPTION OR NAME QUOTED (HIGH 3), 14 of 15: `bash '-c' '<push>'`, `bash \-c`, `sh '-c'`, `\eval '<push>'`,
  `'trap' '<push>' EXIT`. SHELL_C and SHELL_HEAD are patterns over the raw text, and want a plain `-` or name.
- WHAT A SHELL READS ON ITS INPUT (HIGH 3), 10 of 12: `bash -s a <<'EOF'`, `bash - <<'EOF'`, `bash /dev/stdin <<'EOF'`,
  `cat <<'EOF' | bash -s a`, `bash -s a <<< '<push>'`.
- THE SHELL'S STRING CUT WRONG (#1937), 9 of 12: `bash -c \<newline> '<push>'`, `X="$(bash -lc '<push>')"`, `bash -lc
  '<push>' # it's`: its words are split past the substitution's `)` and into the comment.
- BASH 5.3'S `${ <push>; }`, 6 of 12: alone, in quotes, in a shell's string. 5.3 stands first on this machine's PATH.
- LOW 10, a file named as an assignment, 2 of 3: `script f+= <push>`. New with the env gap's landing.
- A CD THAT DOES NOT MOVE THE SHELL (HIGH 5), 9 of 34: `cd <main>; N=$(cd /tmp && ls | wc -l); git reset --hard` is
  judged in /tmp and resets the main tree. So are `(cd /tmp)`, `cd /tmp | cat`, `cd /tmp &`. The same fault refuses what
  is fine: `(cd <main> && ls); git reset --hard` in a worktree, 5 of 6 such forms.

THE RECORD: a cd in parentheses with a git, a script or a write after it, in 43 of Mishmeret's 43,575 commands and 723
of the first project's 267,272, by the pattern
`\(\s*(?:[^()]*[;&|\n]\s*)?(?:cd|pushd)\s[^()]*\)[^#]*\b(?:git|rm|mv|bash|python3?)\b`; by mishmeret-verifier's
narrower one, 10 and 255 (#2043). It is ordinary shell. The others are rare; their case is their reach: a push, main,
another role's name.

## The design

1. THE SHELL'S STRING BY THE WORD READER (`_shell_given`, beside SHELL_C's matches in `shell_c`): in each statement
   `_segments` gives, the program behind PREFIX; when it is a shell, eval or trap, its string by `_shell_text`
   (`_shell_string`'s own second half, taken out and shared). The word reader already takes quotes, continuations and a
   substitution's end. A comment is blanked for it, only where the mask blanks it too. It ADDS to what main reads.
   Found at the build: an expansion that may be empty among a shell's words (`bash $X -c '<push>'`, `bash -c $X
   '<push>'`), which passed main, is stepped over.
2. ITS INPUT: `_FED`, one pattern for STDIN_SHELL and PIPED_TO_SHELL: `-`, `-s` with words after it, /dev/stdin and
   /dev/fd/0; before them any option (`-euo pipefail`, `+x`, `--norc`, `--rcfile f`) or a redirection of the output
   (#2043 MEDIUM 3); `|&` as `|`. `<<<` the same in `_shell_text`. `bash x.sh <<EOF` is not one: the body is the
   script's input.
3. `${ ...; }` IS A SUBSTITUTION: in `_substitutions`, in the mask inside `"..."` and a heredoc, and a start in
   BASE_BOUNDARY. In quotes only where a `; }` ends it: `echo "${ x" ; <push>` stays refused.
4. SCRIPT'S FILE MAY BE AN ASSIGNMENT'S SHAPE when no option's argument stands before it, so it parses one way: _OWN
   refusing main's `X=` alone would cost LOW 5's time again (#2010).
5. A CD COUNTS WHERE ITS SHELL IS (`_in_child`, in `_places_before`): one in a subshell or a substitution the command
   does not stand in, one a pipe takes or gives, one in a list its own `&` puts in the background, moves no one. The
   operators are read at the cd's own level: `cd <main> && (ls & wait)` and `cd <main> && { ls & }` move the shell.
6. THE WHOLE LINE IS READ TWICE (#2043 MEDIUM 1; `_twice`, on every rule that asks where a command stands): every cd
   followed, as main does, then 5's; refused when either refuses. 5 alone let through what main refuses wherever it
   reads the shell's end wrong: `ls | { cd <main> && <reset>; }`, `X=${ cd <main>; }; <reset>`, zsh's last part of a
   pipe, `cd <main> && echo ${X/&/b}; <reset>`, 20 of the review's 96 forms. The second reading runs only when the
   first passes and a cd was left out, and only adds refusals. In it a git behind an assignment is placed at the git,
   not at the assignment (MEDIUM 2: `X=${ ls && cd <main>; }`, a newline, `<reset>`).

COST, NAMED: the five false refusals of The case stay (`(cd <main> && ls); git reset --hard` in a worktree). A write
after a keyword's cd is judged where the shell was, as README's Limits say; behind a `(cd <copy>)` main had passed some
by luck, and 5 refuses them (The prototype, rule 45: one command). The longest shape measured, 300 lines of `(cd x &&
ls); git status`, takes 6.4 s where main takes 4.8; the guard's limit is 12.

NOT READ: `X="<push>"; eval "$X"`, a command in a variable, as today. With 3, three nested forms of 5.3's pass which
main refused by reading the quotes wrong: `"eval${|:"${Y=true;<push>}";eval "$Y";}"`, that same form; and the review's
LOW 2, `"${ ${Y:-bash -lc "${Y:-true;<push>}"};}"` and one whose command is an inner echo's output. A cd that fails,
one never reached and one not first in a body run apart are main's own gap, in README's Limits (#2043, question 2):
no rule for it, the fence's to close (Board #157 A).

## The prototype

As reviewed at 8701a6c, before 6; the build's own run is below it. On scratch, 116 lines in and 11 out of
ca75b77's role_guard.py.
- THE FORMS: 0 of the 88 pass; the five false refusals are gone. `ls || cd <main>; git reset --hard` stays refused.
- FOUND BY CHECKING IT, both fixed: rule 45 on Mishmeret's record showed `cd <x> && (a & b & wait)` read as a cd in the
  background; and an unended `"${ x"` hid the command after it.
- LOST AGAINST MAIN: none in 8,393 random commands judged as text; of 4,513 nested ones, one that runs, in 5.3, the
  variable's form named under Not read. No fault main lacks in 74,100. tests/test_guard.py and test_env_gap.py: 109
  passed.
- RULE 45, main against it, as the role that ran each, on the recorded commands it can touch (a cd beside a parenthesis,
  a pipe or an `&`; a shell, eval, trap, `<<<`, `${ `, script), 27,479 of Mishmeret's and 157,701 of the first
  project's: 0 faults, nothing refused before passes. Mishmeret's: 1 changed, the first project's 55.
  - 45 (1 and 44): [heredoc-write] before and after, now naming the folder the file is written in.
  - 9: a plain `git commit` or `git merge` in the first project's main tree, after a `(cd <elsewhere> && ...)`: HIGH 5
    on the record. 8 had passed; one was [check-status].
  - 2, one command run twice: `(cd <a copy> && ...); for D in ...; do cd <copy>/$D; sed -i ...; done`, now [in-place].
    A false refusal: a cd after a keyword is not followed for a write (README's Limits), and main passed it by judging
    it in the parenthesis's folder.

## The build

- THE FORMS: 0 of the 88 pass. Of the review's cd forms, with a git and with a script, none main refuses passes; nor of
  814 random ones (183 reach <main>: 19 pass main, 8 the build; of 5 such read, each turns on a cd or popd that fails
  or is never reached, README's Limits).
- THE TESTS: tests/test_shell_forms.py, 7; five fail on main's guard, one holds main's own refusals against design 5
  alone, one that every rule asking a folder reads twice. The whole suite: 493 passed.
- THE MUTATIONS: 44 rows, each RED. Three were GREEN at first: two got a test, the third changed only what bash does not
  run and its rule was deleted. The five stored rows whose line moved: RED.
- LOST AGAINST MAIN: 0 of the fold grid's 9,660 and of the other rules' 4,608 shapes; none that runs of 6,943 random
  and 3,918 nested commands (the variable's form of Not read, once in 6,413, on another seed). No fault main lacks in
  58,741.
- RULE 45, on the prototype's picked commands of both records, 0 faults, nothing refused before passes:
  - Mishmeret's 27,479, as the role that ran each, as a builder and as the operator: 0 changed.
  - the first project's 157,701, as the role that ran each: 10 newly refused, the prototype's 8 [through-land] and its
    one [in-place] command run twice; one [check-status] is now [through-land]. The 45 [heredoc-write] are as on main:
    the first reading's words stand. As its builder: 8 newly refused, five [through-land] and the [in-place] pair of
    those, and one [others-worktree], a `git checkout` in another role's worktree after a `(cd <elsewhere> && ...)`.
    As its operator: the 10 of the first run.

## Files

- mishmeret/role_guard.py
- tests/test_shell_forms.py, notes/shell-forms/mutations.json, .claude/skills/mutation-drill/manifest.json
- the stored rows whose line moves
- README.md: Limits, the forms now read

## Questions for the verifier, answered (#2043)

1. Drop the wrong place, or keep both? Keep both, the whole line read twice: design 6.
2. Is another cd's shell missed? Yes, main's own: README's Limits, and the fence (Board #157 A).
