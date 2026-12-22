# Plan: the words before a command that the guard does not read (the env gap)

mishmeret-verifier's HIGH 2 on #1726 (notes/reviews/push-check-env-2026-12-22.md). The reviewer's answer to Board #147,
in mishmeret-builder's pane, 2026-12-22 10:32: "close the env gap next, before M2-1".

## The case

The guard steps over the words that may stand before a command (role_guard.py's PREFIX: assignments, wrappers with
their options, redirections) and judges the command behind them. It reads an assignment only as `NAME=`, NAME a shell
identifier. `env` takes any word holding a `=`. So in `env 'A%=1' git push origin main` PREFIX stops at `'A%=1'`, and
no rule reads the push. The verifier measured as a builder: a push with `--no-verify`, main moved with
`-c core.hooksPath=/dev/null`, `rm -rf` of the main clone; as the operator, a forced push.

THE SIBLINGS, swept on main 6453810: 94 leads, each run before `echo RAN` in /bin/bash 3.2, then before `git push
origin main` through guard-measure's probe.py as a builder. 76 run their command and are let through:
- env's word with a name that is no identifier, bare, quoted or escaped: `A%=1`, `A-B=1`, `A.B=1`, `1=1`, `/x=1`,
  `'A B=1'`, `'A;B=1'`, `A\ B=1`, `$'A%=1'`; after `-u X`, `-C <dir>`, a lone `-`, another assignment; behind `nohup`,
  `nice -n 5`, `time`, `X=1`, a redirection, a keyword or a group. sudo's `VAR=value` too.
- A plain name whose quoted value holds a separator: `env 'X=a;b'`, `'X=a|b'`, `'X=()'`. The mask gives the word back
  with its `;` in it, and PREFIX ends there.
- A quoted word holding a substitution: `env "X=$(date)"`.
- A variable the command sets: `V=X=1; env $V`.
- With no env at all, bash's own assignments: `X+=1 git push`, `X[0]=1 git push`, `X=(1 2) git push`. Each moves a
  `cd` behind it too.
Beside them, by the second set of cases: `env - git push` (env's lone `-`, its `-i`), `script X=1 git push` (its file
read as an assignment), and an expansion that may be empty after a prefix (`nohup $(true) git push`, `X=1 $V git
push`), which BOUNDARY reads at a start only.
The word reader has the same fault: `env 'A%=1' 'MISHMERET_ROLE=<another>' git status` passes, `env X=1
'MISHMERET_ROLE=<another>' ...` is refused.

THE RECORD, extracted 2026-12-22 (Mishmeret 43,575 commands, 2,879 with an env in command text; the first project
267,272 and 11,438), counted by the prototype's own patterns: an odd word of env's in 3 and 6 commands - Mishmeret's
are the verifier's probes of this hole, the first project's `env ${R:+NAME=$R} <python>` and the like; bash's three
forms before a command in 0 and 0; an expansion before an assignment or a name after a prefix in 3 and 0. None hides a
command the guard refuses. The case is its reach: a push, main, another role's name.

## The design

1. ONE DEFINITION OF BASH'S ASSIGNMENT, `SET_NAME` and `SET` (`X=`, `X+=`, `X[0]=`, `X=( )`), read by PREFIX,
   MOVE_PREFIX, SCRIPT_RUN, _ARG and ASSIGNS, each of which had its own copy of `[A-Za-z_]\w*=`.
2. ENV'S AND SUDO'S WORDS ARE GIVEN BACK BY THE MASK (`_env_given`, the last step of `_give_back`): each word
   `_env_words` or `_sudo_words` says is theirs, holding a `=`, that PREFIX would not read, becomes an assignment of
   the same length (`'A%=1'` -> `_=____`), a `$(...)` in it left readable. In the mask, not in shell_c's wrapped
   commands (`_wrapped`): the copy and hand-over rules read the mask and never shell_c. By place, not everywhere: a
   quoted `a;b=c` that is a grep's pattern stays as it is.
3. `_env_words`, `_past_assignments`: env's assignment is any word with a `=`, as env(1) reads it.
4. `_give_back` writes a given-back word's separators as `_` in place too (notes/PLAN-WRAPPER-HOLE.md, design 1, says
   so; the in-place path had kept them).
5. PREFIX reads an unquoted expansion straight before an assignment or a name the guard reads (`_EMPTY`), so `X=1 $PY
   -m pytest` keeps `$PY` as its program. On its own line only: the first prototype joined `git add $U` to the next
   line's `X=1 ...` (found by reading which recorded commands the two guards read differently).
6. env's lone `-`; and flock's, script's and timeout's own argument may hold a `=`.
7. ONE PARSE: `X=/bin/env` read two ways (an assignment; env by a path), so 20 repeats took 11.5 s on main - past 12 s
   the guard refuses, so it failed closed. A wrapper's path never starts as an assignment.

COST, NAMED: none new by design. `'X=1' git push` (exit 127) stays refused, as before.

NOT READ, and why:
- a name built by run-time output, `env "$(echo A-B)=1" git push`, `env $(echo X=1)` - README's Limits says so;
- an option of env's after an expansion the command does not set, `env $V -u X git push`;
- an empty expansion before a program that is not in NAMES (`nohup $(true) rm ...`): stepping over it would lose
  `$PY`'s own reading in `X=1 $PY script.py`.
The ref hook and the push hook judge what git does behind each, unless the command switches them off.

## Files

- mishmeret/role_guard.py
- tests/test_guard.py: each let-through form refused, each fine form fine, bash's cd forms, the timing
- notes/env-gap/mutations.json, .claude/skills/mutation-drill's manifest
- README.md: Limits' "a wrapper" sentence; the three not-read forms

## The prototype

A scratch copy (patch.py on main 6453810's role_guard.py):
- The 94 leads and the 54 cases of the second set: every form that runs is refused but the not-read ones above; the
  fine ones pass (`echo env 'A%=1' git push`, `env 'A%=1' git status`, `env 'A%=1' 'git push origin main'`).
- tests/test_guard.py: 102 passed.
- Timing, 20 leads each repeated 8 to 64 times, every PREFIX reader and the word reader: the slowest 0.38 s at 64
  repeats (`$V X=1 $W env`); `X=/bin/env` 0.02 s.
- RULE 45, IN PART. The commands the change can touch, picked by a pattern wider than it (env's words, bash's forms, an
  expansion before a name, a `.sh`): 69,056 of the first project's 267,272 and 12,140 of Mishmeret's 43,575. Judged by
  both sides, each as the role that ran it: 47,178 of the first project's, 0 decisions changed, 0 faults. NOT YET
  JUDGED: its other 21,878 and Mishmeret's 12,140 - the run is paused for the first project's release (its operator's
  #1812).
- Two fixes came after the 102 tests' run: env's lone `-` made env's alone (`xargs tar -cf -` had matched), and design
  5's line rule; the second came after rule 45's copy was made, too. Both copies were probed again on every case above,
  with the same decisions.

OWED AT THE BUILD: the whole suite, each rule red with it taken out, and rule 45 on both whole records, as `each`, a
builder and the operator.
