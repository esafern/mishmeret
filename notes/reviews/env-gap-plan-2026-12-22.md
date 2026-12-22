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

# The revision (627e2aa, the same day)

notes/PLAN-ENV-GAP.md at 627e2aaf26dc966e83c912da0fad8186b9d730a3 (#1869); what changed read, once. The prototype is
new4/, copied (role_guard.py's shasum d920af48, both sides); main's is 6453810's.

Verdict: **READY ONCE REVISED** - MEDIUM 4-7, each a form main refuses and new4 lets through, LOW 5-7. No second
read: the revision is read at the build's check. HIGH 4 and HIGH 5 are main's own, live, and not this plan's.

What was asked is done: HIGH 1 and 2 are closed. My 306 leads: 282 run, 13 pass, each one the plan names; the 86: none
that runs passes. Design 1 is the right shape: nothing is read past, whatever its nesting. What is left is in what it
writes in a word's place. MEDIUM and not HIGH: no role would write these (`$${` and `$$[` are in 0 of the record's
310,847 commands), and each fix is a line or a few, tried below.

## MEDIUM 4: `$$` opens nothing (design 2)

`echo $${; <push>; echo }` and `echo $$[; <push>; echo ]` run the push: bash reads `$$` first, its own id, and the
brace is text. BRACES and OPAQUE take the second `$` with the brace, so all up to the `}` is one word. mask() counts
the dollars before a quote for this very reason (its `$'` comment). Six forms.

## MEDIUM 5: a `name[` that is no subscript (design 2's last sentence)

ASSIGNED_AT takes any `|`, `&`, `(` or newline for a statement's start. A case arm's pattern has them (`case 'a[' in
q|a[) <push>;; esac; echo ]=`; five forms, one of them after a newline), and so does a redirection (`echo x >&a[;
<push>; echo ]=`, `>|a[`).

## MEDIUM 6: an array's value that bash refuses (design 2)

`X=(a | b`, a newline, `<push>`, a newline, `)`: an operator in an array is a syntax error; bash 3.2 drops that line
and RUNS the next. Seven forms (`;`, `|`, `&`, `>`, a `(`). The likeliest of the four: one unquoted `&` or `|` in a
list written over lines, and the commands under it go unread. An array is one word only when it holds no operator.

## MEDIUM 7: the stand-in runs into the word after it (design 1)

`` `true`git push origin main `` runs the push; main reads the backtick as a start and refuses it, live too. In
new4 it is `$____git`, one word. Eight forms, for tmux and pkill as for git. The same with a third level of backticks:
TICKED pairs the second level's opener with the third's, and the command between is glued to the stand-in.
`$(true)git push` and `${Z}git push` pass main today as well; design 8 is where all of them belong.

Seen if MEDIUM 4-7 are never fixed: a push, `--no-verify`, `tmux kill-server`, a reset of the main clone passes in a
form refused today. Eight of the forms, each round 11 commands other rules refuse: main refuses 82 of the 88, new4 21.

TRIED (R37), on a copy (fixit.py, fixit5.py): (4) `(?<!\$)(?:\$\$)*` before the opener; (5) no unpaired `)` inside, no
`<` or `>` before the separator; (6) no operator inside; (7) a stand-in before a name of NAMES ends in a blank, and no
TICKED where a third level stands. All 29 forms are refused; my two sets, the 82, and 121 commands on the other rules
as a builder and the operator: nothing lost. tests/test_guard.py: 102 passed. The 2,991 recorded commands these forms
can reach, as `each`: main, new4 and the trial decide alike. Random commands built round a push (wfuzz.py), run in bash
when a guard lets one pass: new4 lost 8 of 20,215, the trial 0 of 10,707. The fuzzer never made MEDIUM 7's first form,
so its 0 is no proof. A direction, not a design.

## LOW

- LOW 5, "one parse" is two again, in two places. `timeout -k 5 a=1 ` repeated: 18 times 6.26 s, 20 over 9 s, main
  0.01 s at 30 (_FILE may hold a `=`, so `5` is the option's or the file). `a=1=1=1 ` before an `a[;]=`: 14 times 2.37
  s, 24 over 8 (ASSIGNED_AT's `\S*=\S*`; `[^\s=]*=\S*` tried, 0.00). It fails closed. For the first, dropping design
  9's `=` in a file's name and naming it in Limits costs less than it.
- LOW 6, dashed()'s statements after the command (question 3): not read when the command ends in a backslash or in an
  unclosed heredoc, and read in the wrong folder when a cd follows (`cd <main> && "$(git reset --hard; git
  --exec-path)/git-log"; cd /tmp`). Main lets all three through. Read them where they stand, or name it.
- LOW 7, what is left of MEDIUM 2: an assignment over two lines before a shell (`X="1<newline>2" bash <<'EOF'`), a pipe
  that goes on over the line (`cat <<'EOF' | \<newline>bash`, `|<newline>...EOF<newline>bash`), `| (bash)`, `| { bash;
  }`, `> >(bash)`, `bash 0<<'EOF'`. Main's too. Read, or named.

## Main's own, live, not this plan's

Through the live pin's hook (19c38a7), judged and not run, each exits 0.
- HIGH 4: a line continuation inside a double-quoted string for a shell. `bash -c "true && \<newline> git push origin
  main"`; the same for eval, trap, `<<<` and `sh -c`. SHELL_C's `\\.` has no re.S, so the string matches nothing and
  none of it is read. This is ordinary shell, though the record holds none. re.S tried in memory: 8 forms refused; `bash
  -lc` (the word reader's) still passes. Single quotes are read.
- HIGH 5: a cd in a subshell or a substitution moves the guard, not the shell. `cd <main>; (cd /tmp); git reset
  --hard`, `cd <main>; N=$(cd /tmp && ls | wc -l); git reset --hard`, `cd <main> && (cd /tmp && ls) && git commit -m
  x` are each judged in /tmp. 170 recorded commands have a cd in parentheses and a git after it (a pattern's count, not
  read one by one). `_levels` gives the spans a fix needs.
- With HIGH 3 (Board #150): `bash -s a <<'EOF'`, `bash - <<'EOF'`, `bash /dev/stdin <<'EOF'`, `bash -s a <<<`.
Their order is the reviewer's, for the builder to ask on #150, which is open. I would take HIGH 4's flag in this
build, since rule 45 is run once for both, and HIGH 5 in #150's piece.

## The three questions

1. Yes: MEDIUM 4-7. _opaque is a hole wherever bash does not read the word as it does.
2. None found but by MEDIUM 4-7: 121 commands on the other rules, as a builder and the operator.
3. LOW 6. What it closes is right: 9 forms main lets through are refused.

The measures: 102 passed on my copy of new4. Rule 45's files compared again: 43,575 all the same, and 93,519 with 1
changed, HIGH 2's own form. The case's counts are its count files'. NOT checked: rule 45 on the first project's other
173,753 commands, or as the operator; any shell but bash 3.2; the suite beyond test_guard.py.

At the build, besides what the plan owes: each form of MEDIUM 4-7 a test. I run wfuzz.py, wprobe.py and wprobe2.py to
wprobe5.py on it.

# The build (41c08b6, the same day)

41c08b6bab6022db53a9b680b761c146f8c255a1 on 6453810 (#1924); main's code has not moved since. Checked on a clone and an
archive at that commit.

Verdict: **READY TO LAND** - LOW 8, a mutation row's text. One measure is owed by the builder before it lands: rule 45
on the first project as a builder and as the operator, not begun when I wrote this.

## Run

- The gate on the clone: 485 passed (515.50 s).
- The mutations: 79 of 79 RED, and the 12 stored rows that moved, RED. Each failing line read; a13 is LOW 8.
- The cases: my 306, 282 run and 16 pass, each named in README's Limits; the 86, none that runs. MEDIUM 4-7's 29
  forms, the 82 of the other rules, and 121 commands as a builder and the operator: none that main refuses passes.
- Random commands: 5,534 round a push (wfuzz.py), 2,018 round a shell's string (xfuzz.py): none that main refuses and
  that runs is let through.
- Time: `timeout -k 5 a=1 ` 30 times, 0.00 s, and `a=1=1=1 ` 24 times, 0.00 (over 8 on the prototype); 500 lines of
  `X=$(git log -1)`, 1.55 s on main and 2.15.

## Rule 45

- The builder's files, main against b445348, compared again: Mishmeret's 43,575 the same as each role, as a builder and
  as the operator; the first project's 267,272 as each role, 2 rows apart. I judged both rows again on main, b445348 and
  41c08b6. The [in-place] one is refused by all three, so its miss was that run's and not the guard's. The [foreign]
  one is the plan's.
- b445348 to 41c08b6 changes one function's answer, the strings a shell is given. Compared on all 310,847 commands, a
  string's own strings too (xsame3.py): 41 differ. Those 41 on main and 41c08b6, as each role, a builder and the
  operator: no decision changes, and two refusals name another rule. A script's body on disk is not compared.

## The new code: design 12

_shell_string's region is right: a quoted newline no longer ends it, and QUOTED pairs the quotes as bash does from the
shell's name on. A quote after the string can only make the region longer, and the string is its first word. 87 forms
(xshell.py): none lost. dashed() in place (design 11) and _OWN (design 9): none lost either.

## LOW 8

notes/env-gap/mutations.json's a13 is red for another reason: its replacement leaves a `)` over, and the pattern does
not compile. As meant (`_OWN + ")")`) it is RED by the timing test. Seen if never fixed: the drill calls that rule
pinned whatever the test does. A notes change.

## Main's own, for the next piece (Board #151 A)

The same reader as HIGH 3, on one line as on two; each exits 0 at the live hook, and passes main and this build:
- a continuation between the shell and its string: `bash -c \<newline> '<push>'`, `bash \<newline> -lc '<push>'`;
- a string behind a cluster or `--`, in a quoted substitution: `X="$(bash -lc '<push>')"`, `-ec`, `-c --` (`-c` alone
  is read);
- an odd quote in a comment after it: `bash -lc '<push>' # it's`.
_shell_string splits the command's raw text to the region's end, past the substitution's own `)` and into the comment,
so the quotes do not pair and the words come out cut. The record holds none of the first two.

## The plan's parts (R64)

In the build: role_guard.py, tests/test_env_gap.py, notes/env-gap/mutations.json, the drill's manifest, the moved rows
in five files, README's Limits and line 96's caption (NIT 1, closed). Owed: rule 45's two runs, above. HIGH 3 and HIGH 5
are the next piece, the reviewer's #151 A.

Net code: 195 lines in and 48 out of role_guard.py, blanks and comments left out. R5: `_paired` and `_opaque` count
brackets beside `_arith` and `_substitutions`; neither of those gives where a word ends or takes `{` and `[`, so
nothing is built twice.

# The fix after it (c377c69, the same day)

c377c69e8b03832921853b6d26c69cefd145ada7, one line of role_guard.py on 41c08b6 (#1947), the builder's own find after my
READY TO LAND.

The fault: an option of env's that wants a word, at a statement's end (`env -u; ls`, `env -C`), raised IndexError in
_env_given: _env_words counts the missing word. The hook refuses on its own fault, so at 41c08b6 it refused harmless
commands that main lets through; no push got past it. The prototype I read at the plan's revision has it too.

MY MISS (R16): I read _env_given and _env_words at both checks and did not follow the index past the words, and no
command of my sets or my fuzzer ended a statement on an option that wants a word. Not an escape (R7): it never
reached main.

Verdict: **READY TO LAND**, rule 45's two runs still owed first, as above.

Run on c377c69:
- the gate on a clone: 486 passed (444.83 s);
- the fix can change only a command that raised: the words read are exactly those up to the statement's end;
- 6,804 commands with that option missing its word, a push or `ls` after it (xmissing.py): 41c08b6 raises on all of
  them. main refuses 5,292, and so does the fix. main lets 1,512 through: 756 with `env 'A%=1' <push>`, the piece's own
  case, refused by the fix, and 756 with `ls`, let through by both;
- recorded commands cut and spliced (xcrash.py), faults main lacks: 643 in 22,867 at 41c08b6, none in 58,609;
- rule 45's files so far, 1,148,080 rows: no fault, so b445348's code stands for this commit's on them;
- rows a13 (LOW 8, closed), d9 and d9b: RED, each for its own reason;
- a script's body on disk, which I had left open: the builder's 1,716 files, 0 read differently (its output and both
  copies' code read, not run again).

Net code: no line more; one changed.

# The array's fix (5c2da70, the same day)

5c2da7093b26b364e7e259b259794f1848c4520a on c377c69 (#1982). The builder's rule 45 showed a hole behind my two READY TO
LANDs, and it did not land: `X=(<push>); "${X[@]}"`, refused by main, let through by every build. Design 13 closes it.

Verdict: **NOT YET** - HIGH 6, the same hole by another word. READY TO LAND at 41c08b6 and at c377c69 no longer stand.

## HIGH 6 - what stands in a `${...}` is hidden, and bash runs it

_opaque writes `${Y:-...}`, `${Y:=...}`, `${HOME:+...}` and `${HOME/*/...}` as one plain word, so no pattern reads what
is in it. Main refuses each of these; c377c69 and 5c2da70 let them through, and each runs the push:

    bash -c "${Y:-true; <push>}"        eval "${Y:-true; <push>}"        trap "${Y:-true; <push>}" EXIT
    bash <<EOF, then ${Y:-true; <push>} on a line of its own, then EOF
    ${Y:-<newline><push>}               nohup ${HOME:+<newline><push>}

- xfold.py: 23 words by 14 insides by 30 places, 9,660 commands, each one lost run with a stub git by bash 3.2, else
  by 5.3. 5c2da70 loses 946 that run (927 in 3.2, 19 in 5.3 alone); the array's are closed.
- xnest.py, the same words and places nested and altered: 122 of 1,756 run and are lost.
- xrules.py: the same shapes hide a reset in the main tree, a commit and `tmux kill-server`. Another role's name is
  still read: the word reader does not fold a `${`.
Seen if never fixed: a push that today's guard refuses gets past it.

THE CAUSE is the array's: a folded word REPLACES what main reads. Reading each kind of word's inside as well, one kind
at a time, leaves some behind: my first trial did that for `${...}` and still lost 26, `${HOME/*/git push ...}` (main
reads `.../git` as a path) and, in 5.3, an associative array's key (`declare -A X; X[<newline><push>]=1; ${!X[@]}`).

A FIX TRIED (R37; c24/fixit8.py, on c377c69, without design 13): each level read twice, folded and as written, in
_levels and in _segments. Then nothing main reads at that level is lost.
- 0 of the 9,660 lost, and 0 of 4,869 nested; 5c2da70's seven tests pass; the 209, 61 and 87 earlier forms lose none;
- no fault in 23,280 spliced commands; no slower than 5c2da70 (500 lines of `$(git log)`: 2.55 s, and 3.15);
- 5,031 recorded commands, a sixth of those a fold can touch, as each role: main, 5c2da70 and the trial all the same;
- the cost: 14 of the 209 forms that run nothing, refused by main, stay refused. A trial's code: no mutation was run.

## LOW 9 - a check piped inside such a word

_pipelines folds by a call of its own, so `eval "${Y:-true; python3 -m pytest | tail}"`, refused by main, passes. Seen
if never fixed: a failing check in that form reads as a pass. The trial does not reach it.

## bash 5.3 is on this machine

/opt/homebrew/bin/bash is 5.3.20 and stands first on the PATH, so `bash -c` in a role's shell is 5.3. A command in
`${ ...; }` runs there, and design 13's BRACES is right to leave it unfolded. My earlier parts ran 3.2 alone. Main's
own, for the next piece: `bash -c '${ <push>; }'`, the push its first word, exits 0 at the live hook; main refuses it
after an `X=`, after `true; ` and in `${| <push>; }`.

## The builder's lost.py

It makes a form small by the text alone, and the small form is then read for whether it runs. A command that runs can
shrink to one that does not, so its list does not show that nothing running was lost. Run it first, and shrink it only
while it still runs. My xlost.py, random words run first, found none either in 9,036 commands: random words
seldom build this form, and a grid does.

MY MISS (R16), at the plan's revision, 41c08b6 and c377c69: "nothing main refuses is let through" was run on forms
with the push AFTER the odd word, or in a `$( )` inside it, never with the push as the word's own text.

Not run at this head, since its code will change: the gate, the 84 mutations, rule 45's last counts.

# Both readings (572f15f, the same day)

572f15f74d3fd1c04d29f8f0f25c76a46e9767dc on 5c2da70 (#2001). HIGH 6 and LOW 9 are closed: each stretch is read folded
and as written, by the patterns, the word reader and _pipelines, and the array's own reader is gone. The check rules'
bodies moved unchanged into two functions that judge one reading each.

Verdict: **READY TO LAND** - LOW 10. Owed by the builder before it lands: rule 45 on the first project's 51,741 picked
commands in three roles, ended with no change but the [foreign] row and no fault.

Run, the lost forms in bash 3.2 and 5.3:
- the gate on a clone: 486 passed (407.56 s);
- the mutations: 83 of 83 and the 12 moved rows RED, each failing line read, each for its own reason; b11, b12 and e7b
  each take one of the double readings out;
- xfold.py, 0 lost of 9,660 (946 at 5c2da70); xrules.py, 0 of 4,608, the piped check among them; xnest.py, another
  seed than the builder's, 0 of 4,572; wfuzz.py, 0 of 4,415; no fault in 29,633 (xcrash.py);
- my 306 and 86: 16 that run pass, each named in README's Limits, and 0; none that main refuses. The 209, the 61 and
  the 87: none lost. In two roles, 121 commands each: none lost;
- time: 500 lines of `$(git log)`, 1.48 s on main and 2.34; 1,000 `x=(`, 1.17 and 1.46.

Rule 45: the builder's counts for Mishmeret's 5,178 picked commands on this head's code, 0 differ in three roles. The
pick is whole: of the 253,928 recorded commands it leaves out, a fold changes none (xunpicked.py).

LOW 10: `script f+= <push>`, a log named `f+=` (flock and timeout too), is refused by main and let through; script runs
it here. Named in the plan, and README's Limits name its kind. Seen if never fixed: a push behind such a name passes.
The plain cure, _OWN refusing main's `X=` alone, closes it and brings LOW 5's time back: `timeout -k 5 a+=1 ` 16 times
is 2.85 s and 24 times over 12, where this head takes 0.01 s at 40 (xown.py). For the next piece, since it reaches a
push.

The plan's parts (R64): as in the build's part above, design 13 rewritten. In the build: role_guard.py, the tests, the
rows, the manifest, README's Limits. Owed: rule 45's last run. The next piece: HIGH 3, HIGH 5, the three shell-string
forms, `${ <push>; }`, LOW 10.

Net code, the whole piece on 6453810: 213 lines in and 53 out of role_guard.py, blanks, comments and re-indenting left
out; since 5c2da70, 29 and 29. R5: no new reader; _split_pipes is _pipelines' own body.

Not checked: zsh; the first project's last run, above.

After it (#2013): that run, as each role and as a builder, shows the [foreign] row and two more, 118599 and 118654, and
no fault. Main refuses both as [in-place]; this head as [through-land], or [main-tree] as a builder, since design 12
reads the `git commit` in a string over many lines. I judged them again in three roles: refused by main and this head,
and with g2's rule out in main's words. They are the two of the build's part above whose refusals name another rule, so
the condition here was too narrow. The verdict stands. Still owed: the run as the operator, these three rows and no
other.
