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

THE RECORD: a cd in parentheses with a git, a script or a write after it, by a pattern, in 43 of Mishmeret's 43,575
commands and 723 of the first project's 267,272. It is ordinary shell. The others are rare; their case is their reach:
a push, main, another role's name.

## The design

1. THE SHELL'S STRING BY THE WORD READER (`_shell_given`, beside SHELL_C's matches in `shell_c`): in each statement
   `_segments` gives, the program behind PREFIX; when it is a shell, eval or trap, its string by `_shell_text`
   (`_shell_string`'s own second half, taken out and shared). The word reader already takes quotes, continuations and a
   substitution's end. A comment is blanked for it, only where the mask blanks it too. It ADDS to what main reads.
2. ITS INPUT: `_FED`, one pattern for STDIN_SHELL and PIPED_TO_SHELL: `-`, `-s` with words after it, /dev/stdin and
   /dev/fd/0. `<<<` the same in `_shell_text`. `bash x.sh <<EOF` is not one: the body is the script's input.
3. `${ ...; }` IS A SUBSTITUTION: in `_substitutions`, in the mask inside `"..."` and a heredoc, and a start in
   BASE_BOUNDARY. In quotes only where a `; }` ends it: `echo "${ x" ; <push>` stays refused.
4. SCRIPT'S FILE MAY BE AN ASSIGNMENT'S SHAPE when no option's argument stands before it, so it parses one way: _OWN
   refusing main's `X=` alone would cost LOW 5's time again (#2010).
5. A CD COUNTS WHERE ITS SHELL IS (`_in_child`, in `_places_before`): one in a subshell or a substitution the command
   does not stand in, one a pipe takes or gives, one in a list its own `&` puts in the background, moves no one. The
   operators are read at the cd's own level: `cd <main> && (ls & wait)` and `cd <main> && { ls & }` move the shell.

COST, NAMED: a write after a keyword's cd is judged where the shell was, as README's Limits say; behind a `(cd <copy>)`
main had passed some by luck, and 5 refuses them (The prototype, rule 45: one command).

NOT READ: `X="<push>"; eval "$X"`, a command in a variable, as today. With 3, `"eval${|:"${Y=true;<push>}";eval "$Y";}"`
passes, that same form, which main refused by reading the quotes wrong.

## The prototype

On scratch, 116 lines in and 11 out of ca75b77's role_guard.py.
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

## Files

- mishmeret/role_guard.py
- tests/test_shell_forms.py, notes/shell-forms/mutations.json, .claude/skills/mutation-drill/manifest.json
- the stored rows whose line moves
- README.md: Limits, the forms now read

## Questions for the verifier

1. Design 5 drops the wrong place. The other way keeps both, so nothing is lost by a fault in it, and the five false
   refusals stay. I take the first: it is bash's rule, and the record will show each change.
2. Is another cd's shell missed: `coproc`, a function's body run later, `lastpipe`?
