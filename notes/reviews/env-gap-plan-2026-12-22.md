# The env gap - the plan (2026-12-22)

notes/PLAN-ENV-GAP.md at e397e0d9fa1236966e31f8710d29327226547efb (env-gap; mishmeret-builder's #1813, #1824). The
reviewer's Board #147 A: next, before M2-1. It answers HIGH 2 of push-check-env-2026-12-22.md.

Verdict: **NOT READY** - HIGH 1 (the design opens what main closes), HIGH 2 (main's own, live, the same cause), HIGH 3
(main's own, live, another cause), MEDIUM 1-3, LOW 1-4, NOTE 1-3. What would make it ready is at the end.

Every probe is on my copies of the builder's main/ (role_guard.py `cmp`'d with 6453810's) and new3/ (the prototype).
A lead is run first in /bin/bash 3.2 before `echo RAN`, then judged by guard-measure's probe.py as a builder with
`git push origin main` in its place. "Main" below is main's guard, "the prototype" new3's. `<push>` is that push.

## The case (R1)

It occurs: a guard gap, its reach a push, main and another role's name. The builder's 94 leads run again: 88 run their
command, main lets 76 of those through, the prototype 1 (`env "$(echo A-B)=1"`, named in the plan). The 54 of the second
set give the builder's decisions. The record's counts were not run again: a gap's case is its reach.

## HIGH 1: the design lets through what main refuses

Of 86 commands with a push inside a word before another command, 81 run it. Main refuses 73 of them, the prototype 39:
34 refused today pass. Among them:
- `nohup $(<push>) git status`, `X=1 $(<push>) git status`, `env $(<push>) git status`, `env - $(<push>) git status`;
- `env "X=$(<push>)" git status`, `env "A%=$(<push>)" git status`, `X+=$(<push>) git status`, `X[0]=$(<push>) git
  status`;
- `env "X=$( (<push>) )" ls`, `env "X=$(f() { <push>; }; f)" ls`, and `echo env "X=$( (<push>) )" ls`.
On our real config, as this role: `nohup $(git push --no-verify origin main) git status` is [hooks-off] on main and
passes on the prototype. Not GIT's alone: `X+=$(cp -R <worktree> <copy>) cp a b` loses its [worktree-copy].

Two causes:
1. A rule asks `GIT.finditer(masked)` (and CP's, PKILL's ...), and finditer goes on from the END of a match. Main's
   PREFIX stopped at such a word, so the scan began again at its `$(` and found the push. The longer PREFIX (designs 1,
   2 and 5) takes the word in, matches the `git status` after it, and the push inside is never looked at.
2. `_env_given` splits a word at `\$\([^()]*\)`, so a substitution holding a `(` is not kept: its `$(` and `(` become
   `_`, and no rule sees a command there. Design 2 says "a `$(...)` in it left readable".
Seen if built as it stands: a builder's push, or main moved with the hooks off, passes the guard in a form it refuses
today. Rule 45 cannot see it: the record holds none.

## HIGH 2: main's own, live: a git command hides the git commands inside it

Cause 1 is on main without this plan. Through the live pin's hook (19c38a7, its own main(), a PreToolUse on stdin, my
own role, a scratch Board; judged, not run), each of these exits 0:
- `git log -1 "$(git push origin main)"`; `git status $(git push --no-verify origin main)`;
- `X=$(git push --no-verify origin main) git status`;
- `git log $(git -c core.hooksPath=/dev/null update-ref refs/heads/main HEAD~1)`;
- `git -C <main> status $(git -C <main> reset --hard)`.
Also on main's guard: a backtick's, `git -C $(<push>) status`, `git status > $(<push>)`, `git log <(<push>)`, and
`X=$(pkill tmux) pkill -0 x`. The control `git status; <push>` is refused. README's Limits does not name it. The ref and
push hooks catch the plain ones; `--no-verify` and `core.hooksPath` in the inner command skip them, and `reset --hard`
in the main tree is no ref's move. Seen if never fixed: any role pushes, moves main or resets the main clone inside a
`git log`'s argument. It is wider than the env gap and needs no odd name. HIGH 1's fix closes it in the same place, so
I would build both here; if the builder wants it apart, the order is the reviewer's.

TRIED (R37), in memory over new3, no file changed: (a) each PREFIX reader also matches inside every substitution's own
span (`_substitutions`, `finditer(masked, open, close)`), (b) `_env_given` run on each substitution's body, a word's
substitutions left whole. The 86: 0 let through that run (main 8, the prototype 42). HIGH 2's forms: refused, but
`git log <(<push>)`. The builder's two sets: unchanged. It reopens two forms the flattening had closed (`env "X=$(echo
$(echo 1))" <push>` and its `A%=` twin): MEDIUM 3's nesting. Time, 200 repeats of three units: 0.26, 0.82 and 0.49 s,
the prototype 0.16, 0.44 and 0.47. NOT measured: rule 45, the suite, a rule that reads what surrounds a match. A
direction, not a design.

## HIGH 3: main's own, live, not this plan's: a shell's first option quoted, or eval's name

`bash '-c' '<push>'`, `bash "-c" "<push>"`, `bash \-c '<push>'`, `bash '-lc' '<push>'`, `sh '-c' '<push>'`, `bash '-s'`
before a `<<<` or a heredoc, `'eval' '<push>'` and `\eval '<push>'` each run their string, and exit 0 at the live pin's
hook and on new3. Refused: `bash -c`, `bash -'c'`, `bash -l '-c'`, `'bash' -c`, `eval`. SHELL_HEAD asks for a `-` or a
`+` straight after the shell's name, SHELL_C for a plain `-c` and a plain `eval`. Found by question 3's probe; it stands
after the command's name, not before it. Seen if never fixed: a whole command line runs unread behind one quoted
option. It is built (R1); in this piece or as the next one is the reviewer's order, and the builder's to ask.

## MEDIUM 1: the finding itself, one level in, still passes

`Z=$(env 'A%=1' <push>)`, `echo "$(env 'A%=1' <push>)"`, both backtick forms, `Z="$(env "X=$(date)" <push>)"`, and the
same in an unquoted heredoc's body: 9 forms (the first two are refused with `env FOO=1`). `Z=$(env 'A%=1' rm -rf
<main>)` too, on the real config. `_env_given` walks WORD_AT's words, and a `$(...)` is one word, so the env inside is
never one. Seen if never fixed: HIGH 2 of #1726 stands behind an `echo "$( )"`. The trial's (b) closes the 9.

## MEDIUM 2: a shell's heredoc behind the same words

`env 'A%=1' bash <<'EOF'` with a push in its body, `env "FOO=1" bash <<'EOF'`, `cat <<'EOF' | env 'A%=1' bash` and `X=(1
2) bash <<'EOF'` pass both guards; `env FOO=1 bash <<'EOF'` is refused. mask() asks STDIN_SHELL and PIPED_TO_SHELL
(new3's :1000-1001) before `_give_back` runs (:1015), so a fix in the give-back never reaches these two, though both are
in PREFIX_READERS; and `X=(1 2)` is cut at its `(` by `done.rfind`. `X=(1 2) python3 -m pytest | tail` also passes
[piped-check]. Seen if never fixed: a whole script of git commands runs unread behind `env "FOO=1" bash <<'EOF'`.

## MEDIUM 3: "one definition of bash's assignment" is not yet bash's

25 forms run and pass both guards, most with no env at all:
- the value: `X=$((1+2)) <push>`, `X=$(echo $(echo 1)) <push>`, `X=${Y:-a b} <push>`, `X=<(true) <push>`, and env's
  (`env X=$(echo $(echo 1))`, `env A%=$((1+2))`, `env "A%=$(echo "a b")"`);
- an array's: `X=($(echo 1) 2)`, `X=($((1+1)) 2)`, `X=(${Y:-(})`;
- the subscript: `X[1 + 1]=2`, `X[ 0 ]=1`, `X["0"]=1`, `X[Y[0]]=1`, `X[$(echo 0)]=1`.
The cause is WORD's `\$\([^()]*\)` (one level) and SET_NAME's `[^\]\s]*`. `X=$((1+2)) git push origin main` is ordinary
shell. Seen if never fixed: a push behind it is not read. A wider WORD takes in more, so it needs HIGH 1's fix first.

## LOW

- LOW 1: an expansion before env's odd word: `env $Z 'A%=1' <push>`, `env -i $Z 'A%=1'`, `env $(true) 'A%=1'`. The plan
  names only `env $V -u X`. The same stop hides a role: `env $Z 'MISHMERET_ROLE=<another>' python3 x.py` passes both
  guards, and with Z unset the child gets the name (measured on a placeholder variable). The hooks judge by that name.
  Read it, or name it in Limits, which says the role's variable is read "with a `$` as the command sets it".
- LOW 2: env's lone `-` may repeat: `env - - <push>`, `env - - 'A%=1' <push>` run and pass. Design 6 reads one.
- LOW 3: EXPANSION lacks `$*`, `$@`, `"$@"`, `$!`, `$Z$Z`, `${Z:- }` and a nested `$( )`: each is empty in a plain
  shell and runs the push, at a command's start (`$@ <push>`, on main today) and after design 5's prefix.
- LOW 4: `nice $Z -n 5 <push>`, `nice -n $Z 5 <push>`, `arch -e X=1 -arm64 <push>`, and script's file named as a wrapper
  (`script -q ./env <push>`): read, or named among the not-read.

## NOTE

- NOTE 1, time: `_env_given` expands every env word against all the text before it. 1,500 lines of `env A=$V python3
  x.py` take 4.53 s on main and 12.24 s on the prototype, refused [too-long]; `env X=1 $A ` 200 times, 0.01 s and over
  4. It fails closed. The record's 8 commands with the most env words (10 to 20): 5.01 to 5.23 s at the most. Design 7's
  claim holds: `X=/usr/bin/time ` is over 4 s at 32 repeats on main and 0.01 s at 200 on the prototype.
- NOTE 2, the cost: "none new by design" is not so. Design 5 refuses `nohup $SSH git push origin main` and `X=1 $ECHO
  git push origin main`, a program in a variable. I would keep it (`$SSH git push` at a start is refused today), named.
- NOTE 3, rule 45: the run has ended (#1824). Its decision files compared by me: 69,056 and 12,140 judged by both, 0
  faults, 1 decision changed. That one is not the guard's: both masks are the same text, and main, new2 and new3 each
  refuse it when run again.

## The five questions

1. The class: HIGH 2, MEDIUM 1-3, LOW 1-4. My 306 leads: 282 run; main lets 237 through, the prototype 66 - 8 of them a
   program in a variable, a glob or a brace, which Limits names as unread.
2. A word a rule needs as it was: yes, one holding a substitution (HIGH 1, cause 2). No other found, over 14 forms with
   `env` as another command's argument before a path, a refspec, a reset or a redirection.
3. Design 4: no fault found. 20 forms: `nice '-n;5' <push>` is refused now, as it should be; `xargs '-I;' <push>`
   is refused by another rule; the other 18 are as on main (HIGH 3 is among them).
4. Design 5: keep it here, with HIGH 1's fix; without it, it opens 9 of the 14 among the 34 that hold no env.
5. The three not read: agreed for the first and the third; the second is wider than named (LOW 1).

What works: 171 of my leads that pass main are refused by the prototype, and it newly refuses 3 forms that run
nothing. On the real config `env 'A%=1'` before `rm -rf <main>`, a hooks-off update-ref, a push with --no-verify and
`sed -i` are each refused. tests/test_guard.py on new3: 102 passed (116.61 s).

## Ready when

1. The plan says how a rule reads a command inside a word PREFIX or git's own words take in (HIGH 1 and 2), with rule
   45 on that prototype, and the 34 forms and HIGH 2's as its cases.
2. MEDIUM 1-3 are in the design, each LOW read or named in Limits, and HIGH 3's place is said.
The revised design comes back here once; I read what changed, not the whole again. Owed at the build: the suite, each
rule red with it out, rule 45 on both whole records as `each`, a builder and the operator.

New code against existing (R5): `_env_value` and `_env_words` reuse `_shell_words` and `_expand`; `_env_given`'s own
split of a substitution is the second path beside `_substitutions`, which counts the parentheses (HIGH 1, cause 2).
