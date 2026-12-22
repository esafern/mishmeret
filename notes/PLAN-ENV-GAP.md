# Plan: the words before a command, and the commands inside a word, that the guard does not read (the env gap)

mishmeret-verifier's HIGH 2 on #1726 (notes/reviews/push-check-env-2026-12-22.md). The reviewer's answer to Board #147,
in mishmeret-builder's pane, 2026-12-22 10:32: "close the env gap next, before M2-1". REVISED on the verifier's NOT
READY (#1825, notes/reviews/env-gap-plan-2026-12-22.md): designs 1 to 4 are new; "The findings" says where each went.
READY ONCE REVISED (#1886), revised and BUILT: "The build", at the end.

## The case

The guard steps over the words that may stand before a command (role_guard.py's PREFIX: assignments, wrappers with
their options, redirections) and judges the command behind them. Two faults:

A. PREFIX STOPS AT A WORD IT DOES NOT KNOW, and the command behind it is not read. `env` takes any word holding a `=`;
   PREFIX reads `NAME=` alone. So `env 'A%=1' git push origin main` passes, and with it `--no-verify`, main moved with
   `-c core.hooksPath=/dev/null`, `rm -rf` of the main clone; as the operator, a forced push. The same with bash's own
   `X+=1 git push`, `X[0]=1 git push`, `X=(1 2) git push`, `X=$((1+2)) git push`. Swept on main 6453810: of the
   builder's 94 leads 76 run their command and pass, of the verifier's 306, 237.
B. A PATTERN GOES ON FROM THE END OF ITS LAST MATCH, so a command inside a word it took in is never read. Main lets
   through `git log -1 "$(git push origin main)"`, `git status $(git push --no-verify origin main)`, `X=$(<push>) git
   status`, `git -C <main> status $(git -C <main> reset --hard)`, `git log <(<push>)`, `git status > $(<push>)`,
   `X=$(pkill tmux) pkill -0 x` (the verifier's HIGH 2, live at the pin). Closing A alone widens B: the first
   prototype's longer PREFIX let through 34 forms main refuses, `nohup $(<push>) git status` among them (HIGH 1).

THE RECORD, extracted 2026-12-22 (Mishmeret 43,575 commands, the first project 267,272): an odd word of env's in 3 and
6 commands - Mishmeret's are the verifier's probes, the first project's `env ${R:+NAME=$R} <python>` and the like;
bash's forms before a command in 0 and 0; an expansion before an assignment or a name after a prefix in 3 and 0. None
of these hides a command the guard refuses; B hides one, harmless (The prototype, rule 45). The case is its reach: a
push, main, another role's name.

## The design

1. EACH SUBSTITUTION IS A STATEMENT OF ITS OWN, FOR EVERY PATTERN (`_levels`, `_found`): B's cure, and what lets A's be
   as wide as bash. `_substitutions` finds each `$(...)`, backtick and `<(...)`, counting its parentheses. The command,
   then each body, is scanned as one stretch, in which a substitution inside it is one word of its length, `$____`; run
   into a name the guard reads (`` `true`git push ``), its last character is a blank, so the name stands alone (#1886
   MEDIUM 7). A third level of backticks is not paired at the second's: the text is then read as written. So no
   match can take in a command unread, and no nesting ends PREFIX early. Every `finditer` over a pattern that compiles
   PREFIX becomes `_found(PATTERN, command, masked)`: GIT (twice), CP, HANDOVER_PROG, INTERPRETER, READS_UNDER,
   CLAUDE_MCP, RUNS, SCRIPT, SOURCE, TMUX_KILL, PKILL, WEZ_KILL, DASHED. Positions stay the command's own, so what a
   rule reads round a match stands.
2. A WORD THAT HOLDS BLANKS OR SEPARATORS AND RUNS NOTHING WHERE IT STANDS is one word there too (`_opaque`):
   `$((1+2))`, `$[1 + 1]`, `${Y:-a b}`, an array's `(...)`, a subscript. A substitution in one is still read, by 1.
   A `${` ends where bash ends it, at the first `}` no `${` inside it takes. A subscript holding a
   separator counts only where an assignment can stand: in `echo a[; git push; echo b]=c` the push runs. Where bash
   does not read the word, it hides nothing (#1886 MEDIUM 4-6): `$$` opens none (`echo $${; <push>; echo }`); a case
   arm's `)` or a redirection's `>` starts no assignment (`q|a[) <push>;; esac; echo ]=`, `>&a[; <push>`); an array
   holding an operator is a syntax error, and bash runs its next line.
3. ENV'S AND SUDO'S WORDS ARE GIVEN BACK IN EACH STRETCH (`_env_given`): each word `_env_words` or `_sudo_words` says is
   theirs, holding a `=`, that PREFIX would not read, becomes an assignment of the same length (`'A%=1'` -> `_=____`).
   By place, not everywhere: a quoted `a;b=c` that is a grep's pattern stays. It meets no raw `$(`, by 1.
4. THE OTHER READERS SEE THE SAME TEXT: the word reader (`_segments`); where a `cd` leaves (`X=$((1+2)) cd <main>`);
   mask()'s own two questions, whether a heredoc goes to a shell (`env 'A%=1' bash <<'EOF'`, `cat <<'EOF' | env 'A%=1'
   bash`, `X=(1 2) bash <<'EOF'`); the check rules' statements (`X=(1 2) pytest | tail`); [heredoc-write]'s program.
5. ONE DEFINITION OF BASH'S ASSIGNMENT, `SET_NAME` and `SET` (`X=`, `X+=`; `X[0]=` and `X=( )` are one plain word by
   2), read by PREFIX, MOVE_PREFIX, SCRIPT_RUN, _ARG and ASSIGNS, each of which had its own copy of `[A-Za-z_]\w*=`.
6. `_env_words`, `_past_assignments`: env's assignment is any word with a `=`, as env(1) reads it; one after an
   unquoted expansion the command does not set too (`env $Z 'A%=1' ...`, `env $Z 'MISHMERET_ROLE=<another>' ...`).
7. `_give_back` writes a given-back word's separators as `_` in place too (notes/PLAN-WRAPPER-HOLE.md, design 1, says
   so; the in-place path had kept them).
8. PREFIX reads an unquoted expansion straight before an assignment or a name the guard reads (`_EMPTY`), so `X=1 $PY
   -m pytest` keeps `$PY` as its program; on its own line only. EXPANSION gains `$*`, `$@`, `$!` and two together.
9. env's lone `-`, repeated too; flock's, script's and timeout's own argument may be an expansion (`timeout $T git
   push`, `timeout 5 $Z git push`), and holds no `=` (`_OWN`; #1886 LOW 5).
10. ONE PARSE: `X=/bin/env` read two ways (an assignment; env by a path), so 20 repeats took 11.5 s on main - past 12 s
    the guard refuses, so it failed closed. A wrapper's path never starts as an assignment; `_OWN` and a subscript's
    assignments before it are read one way too.
11. A DASHED PROGRAM'S SUBSTITUTIONS stay in place before its `git <verb>` (`dashed()`), not after the command: a
    trailing backslash, an open heredoc or a later cd changes nothing (#1886 LOW 6).
12. A SHELL'S STRING OVER TWO LINES (#1886 HIGH 4; Board #151 A), in both its readers. SHELL_C takes re.S, so `bash -c
    "true && \<newline> <push>"` matches (`sh -c`, `<<<`, eval and trap too). FOUND at the build, wider than the
    question: `_shell_string` ended a shell's words at a quoted newline, so `bash -lc '...'`, `-ec`, `-o pipefail -c`
    and `-c --` with any string over two lines went unread, no continuation needed. A quoted newline ends nothing now.
13. EACH STRETCH IS READ TWICE, its odd words folded by 2 and then as written, by the patterns, the word reader and the
    check rules (`_pipelines`): bash can run what a folded word holds, by `X=(git push origin main); "${X[@]}"` or `bash
    -c "${Y:-true; git push origin main}"` (#1987 HIGH 6, LOW 9). A fold adds a reading and takes none of main's away.

COST, NAMED:
- a program in a variable before git's words, after a prefix: `nohup $SSH git push origin main`, `X=1 $ECHO git
  push origin main` are refused, as `$SSH git push origin main` is today (design 8; the verifier would keep it);
- `'X=1' git push` (exit 127) stays refused, as before.
- `X=(git push origin main)` stays refused, though alone it runs nothing: `"${X[@]}"` after it runs the push. This plan
  had let it go as a false refusal; design 13.

NOT READ, each named in README's Limits:
- a quoted `"$@"` or `"${a[@]}"` with nothing in it, before a command: `nohup "$@" git push`;
- an expansion among a wrapper's own options: `nice $Z -n 5 git push`, `nohup $Z -- git push`, `env $V -u X git push`;
- `arch -e X=1 -arm64 git push`; a wrapper's file or duration that holds a `=` or is named as a wrapper, `flock FOO=1
  git push`, `script -q a=1 git push`, `script -q ./env git push`; main refuses two of these, `script f[0]= git push`
  and `flock f+= git push`, the file no assignment to main's pattern;
- an expansion run into the name, `${Z}git push`; a name broken over a continuation, `gi\<newline>t push`;
- a heredoc's shell behind an assignment over two lines, a pipe that goes on over the line, `| (bash)`, `| { bash; }`,
  `> >(bash)`, `bash 0<<'EOF'` (#1886 LOW 7), and a check piped inside a substitution in an odd word of env's (`env
  A%=$(pytest | tail) ls`): main's too;
- an empty expansion before a program that is not in NAMES (`nohup $(true) rm ...`): stepping over it would lose `$PY`'s
  own reading in `X=1 $PY script.py`;
- a wrapper in a variable, a glob or a brace (`$E 'A%=1' git push`, `{env,X=1} git push`), named there already.
The ref hook and the push hook judge what git does behind each, unless the command switches them off.

## The findings of #1825

- HIGH 1 and HIGH 2: designs 1 and 3, built here: one cause, one place.
- HIGH 3 (`bash '-c' '<push>'`, `\eval`): another cause, a word after the command's name; with #1886's HIGH 4 (a
  continuation in `bash -c "..."`) and HIGH 5 (a subshell's cd) asked as Board #151, all three live on main. Answered
  A, split: HIGH 4 HERE (design 12), HIGH 3 and 5 one small piece right after.
- MEDIUM 1: 1 and 3. MEDIUM 2: 4. MEDIUM 3: 1 and 2.
- LOW 1: 6; `env $V -u X` named. LOW 2: 9. LOW 3: 8, the quoted ones named. LOW 4: named.
- NOTE 1: a statement's words are read once for all its env's, and a variable looked up in `_assigned`'s cached pairs
  (The prototype, Timing). NOTE 2: Cost.
The trial's way (the verifier's R37: match again inside each substitution's span) was not taken: it left PREFIX to end
inside a nested one, and `git log <(...)`.

Of #1886: MEDIUM 4-6 are in design 2, MEDIUM 7 in 1; LOW 5 in 9 and 10, LOW 6 in 11, LOW 7 named (Not read).

## Files

- mishmeret/role_guard.py
- tests/test_env_gap.py: each let-through form refused, each fine form fine, bash's cd forms, the timing (a file of its
  own, so a mutation runs it in 3 s)
- notes/env-gap/mutations.json, .claude/skills/mutation-drill/manifest.json; the stored rows whose line moved, in
  notes/check-wrapper-hole, guard-timeout, guard-wrappers, script-and-cd and test-audit
- README.md: Limits' "a wrapper" sentence, the not-read forms; line 96's caption, `demo.py --showcase` (#1801)

## The prototype

A scratch copy: patch.py, patch4.py and patch5.py on main 6453810's role_guard.py, 200 lines in and 41 out.
- THE CASES, run in /bin/bash 3.2 first, then judged as a builder. How many that run are let through, main and then the
  prototype: the builder's 94, 76 and 0; the verifier's 306, 237 and 13, each named above (5 of LOW 4's, 8 a program
  in a variable, a glob or a brace); its 86 with a push inside a word, 8 and 0, the 34 among them; 29 more, HIGH 2's and
  MEDIUM 1 and 2's, 27 and 0. No form that runs and main refuses is let through. The fine ones pass.
- THE REDESIGN ATTACKED: 97 forms aimed at its own code. The first copy let through 6 that main refuses (an unclosed
  subscript, `${X:-{}`: design 2's last two sentences) and took 15 s on 16 heredocs opened on one line. Now 92 run, and
  each is refused; the 16 heredocs take 0.02 s.
- tests/test_guard.py: 102 passed.
- Timing, main and the prototype: 1,500 lines of `env A=$V python3 x.py`, 1.45 and 1.38 s; `env X=1 $A` 200 times, 0.01
  and 0.53 s; the 25 longest of 3,000 recorded commands, 4.84 and 5.39 s in all, the slowest 0.66 and 0.76 s.
- RULE 45, main against this prototype, each command as the role that ran it. Mishmeret's whole record, 43,575: 0
  changed. The first project's, the 93,519 of 267,272 the change can touch (picked by a pattern wider than it: a
  substitution, a word with blanks in it, a continuation, env's words, an expansion before a name): 1 changed. 0
  faults on either side. The one is B, on the record: `[ "$(git rev-parse <commit>:<f>)" = "$(git hash-object <f>)" ]`
  in a foreign tree, now [foreign]. Main refuses that `git hash-object` alone, or first in the line, and lets it
  through behind the `rev-parse`. It only reads; that the rule refuses it is as before, not this plan's.

## The build

- tests/test_env_gap.py, seven tests. Six fail on main's guard; MEDIUM 4-7's there only at its last line, which calls
  `_opaque` (main refuses each of its forms), and it is red with each of their rules taken out. The seventh is the
  crash's, below.
- A CRASH, found after the verifier's READY TO LAND at 41c08b6 (#1937), by reading script files on disk: `env -u; ls`,
  env's or its option's argument missing at a statement's end, raised IndexError in `_env_given`. Fixed (`min(stop,
  ...)`). No test, neither fuzzer and none of 310,847 recorded commands had shown it: they counted refusals, not
  faults. A fuzzer that counts faults main lacks: 25 forms at 41c08b6 in 28,071 commands, none after in 161,097.
- A HOLE THE BUILD OPENED, found by rule 45 after the second READY TO LAND, at c377c69 (#1956): `X=(git push origin
  main); "${X[@]}"`, refused by main, was let through from the prototype on, since an array was one word that runs
  nothing. The first project's record as a builder showed it by its words alone: four commands run a script that holds
  a `land.py commit` in an array, and the refusal named the `land.py land` after it instead. Neither the cases nor the
  fuzzers held an array that is run. Its first cure, at 5c2da70, read an array's value alone; the verifier's grid of
  each folded word in each place bash can run it (#1987 HIGH 6) lost 946 of 9,660 commands there, `${Y:-...}` and its
  kin run by `bash -c`, eval, trap or a shell's heredoc. Design 13, the verifier's trial made code, closes the class.
- SCRIPTS A COMMAND RUNS: 1,716 files on disk that the recorded commands name or the two repositories hold; the
  strings a shell is given in each are the same before and after design 12.
- WHAT MAIN REFUSES AND THE BUILD LETS THROUGH, with design 13. The verifier's scripts, each lost form run with a stub
  git in bash 3.2 and 5.3: its grid, 0 of 9,660; the other rules' commands in the shapes that run, 0 of 4,608; nested
  and altered ones, 0 of 4,512. Random commands judged as text, 8,403: 2 small forms, `flock f+= git push`, named
  above, and `ingit push`, which is no git.
- EACH RULE TAKEN OUT: notes/env-gap/mutations.json, 83 rows, 83 RED (a13 rewritten: its text had not compiled, #1937
  LOW 8). With both readings, the rules on where bash reads no such word matter only behind another odd word (`echo
  a[; X=$((1+2)) git push; echo b]=c`), and cases pin them there. Four rows GREEN at first were rules that did
  nothing; three are deleted (`_env_words`' second test, SET's own `X[0]=`, `_env_given`'s skip of a `$(`). The fourth,
  SET's `X=( )`, had one use its deletion showed, `X=($((1+1)) 2) git push`: arithmetic is now one word before an
  array is read, and three forms and a row pin it. The 12 stored rows moved, each RED under its file's selection.
- THE CASES AGAIN, main and then the build, how many that run are let through: 76 and 0 of the builder's 94; 237 and 16
  of the verifier's 306, each named under Not read (three more than the prototype's 13: `script -q a=1`, by 9); 8 and 0
  of its 86; 27 and 0 of the 29. The 97 forms aimed at the new code: none that runs is let through. The verifier's
  fuzzer, 5,300 commands on the final code: none main refuses is let through. No fault main lacks in 92,821.
- THE SUITE: 486 passed, tests/test_ref_hook.py in one process: split over shards, two of its tests fail, on main too,
  for want of the file's tests before them.
- RULE 45, main against b445348 on both whole records (43,575 and 267,272), as `each`, a builder and the operator: 0
  faults. Mishmeret's: 0 changed. The first project's: the known `git hash-object`, in each role; 11 refusals in other
  words, as builder and operator, the array's hole; and two [in-place] rows that differ only when my CPU throttle
  paused a `git ls-files`, the same on both sides when run alone. The final code on every recorded command that holds a
  word it folds, a script, a shell's string over two lines or env's end (5,178 and 51,741), against main in the same
  roles: 0 faults; Mishmeret's, 0 changed; the first project's, 3 in each role - the `git hash-object`, and two refused
  before and after in other words, a `git commit` in a `bash -c '...'` over many lines that design 12 now reads
  (#2013, #2014). The verifier: of the commands that pick leaves out, a fold changes none (#2010).
