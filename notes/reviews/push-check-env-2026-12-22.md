# The push check's environment - plan and build (2026-12-22)

71a88f2f838e8969794e37ca2cbae6e711a807fc (push-check-env, one commit on main 28e0c39; mishmeret-builder's #1725 on
the reviewer's Board #145 A and mishmeret-architect's #1722, notes/design/push-check-env-2026-12-21.md, conditions
1-5): notes/PLAN-PUSH-CHECK-ENV.md, mishmeret/ref_hook.py, tests/test_ref_hook.py, notes/push-hook/mutations.json,
docs/REFERENCE.md, README.md. A small piece, plan and build reviewed at one commit (R3).

Verdict: **NOT YET** - MEDIUM 1 (the new hook text's commands can be replaced by a push's exported shell function, so
Mishmeret's rules never run). Found beside it, not this piece's code: HIGH 2 (the guard does not read a command behind
`env` with a non-identifier assignment) and LOW 3 (the ref hook's text, MEDIUM 1's class, since its build).

## The case (R1)

It occurs. On a clone at 28e0c39 with 71a88f2's test_ref_hook.py, the new test fails at the `yes` push:
`refused by the push hook: the project's own push check (check.sh) refused it: placeholder: no word, refused` - the
word set on the push's line never reached the check. Its one user is Girsa's tools/check_push.py (the note's case;
not read here, the note's `file:line` taken as read there).

## The design

The note's conditions 1-4 are what the build does: Mishmeret's rules keep `env -i`; on a pass the judgment prints the
check's absolute path; the hook's shell runs it with git's two arguments, the lines on its input, PATH and HOME as the
push had them, its words not captured, its exit the hook's. Measured on a copy (my probe, case 4): the check saw the
push's folder and git's own variables, GIT_DIR, GIT_EXEC_PATH and GIT_PREFIX (git 2.56.1) - the builder's "not
measured". Condition 5 (Girsa told) is the operator's, after the landing. R5: push_check() repeats push_refusal()'s
`rg._git_dirs` and guarded test (four lines), as a second caller would; no finding.

## Findings

**MEDIUM 1 - the hook's shell runs `env`, `cat` and `printf` as plain commands, and /bin/sh imports a function the
push's environment exports, so a push can skip Mishmeret's rules.** P's text ran `exec env -i ... python`, which no
function can stand in for, and Python read git's lines itself. 71a88f2's text runs `lines=$(cat)`, then
`c=$(printf ... | env -i ...)` (ref_hook.py:64-65 at 71a88f2). /bin/sh here is bash 3.2, which imports
`BASH_FUNC_<name>%%` (measured: `env`, `cat` and `[` each replaced; `exec`, `unset -f` and `/bin/sh -p` each not).
My probe (test_vprobe.py, beside test_ref_hook.py, the `live` fixture; the same file on 28e0c39 and 71a88f2):

| | 28e0c39 | 71a88f2 |
|---|---|---|
| 1b a builder's push, `env 'BASH_FUNC_env%%=() { cat >/dev/null; }' git push ...` | refused | **pushed** (rc 0) |
| 2c the operator's delete of a remote branch, `printf` a function | refused | **deleted** (rc 0) |
| 2d the same, `cat` a function | refused | **deleted** (rc 0) |

Seen if never fixed: a push the hook exists to refuse goes through when its command exports a function by one of
those names; with HIGH 2, a builder's `env 'BASH_FUNC_env%%=() { cat >/dev/null; }' git push origin ...` passes the
guard and the hook (each layer measured apart: the guard by guard-measure's `judge`, the hook on the fixture; not as
one session's command, since the guard refuses this role's push). The README's new sentence, "a forged word passes no
push Mishmeret's rules refuse", is not true until it is fixed.

Tried (R37), on a copy of its own: both hook texts' first line `#!/bin/sh -p` (bash's privileged mode imports no
function, nor SHELLOPTS or BASH_ENV). 1b, 2c, 2d and the ref hook's 3b all refused; test_ref_hook.py 14 passed, the new
environment test among them; test_guard.py's hook tests 2 passed. Not measured: dash or another /bin/sh (dash imports
no functions; an old one may not take `-p`, which would fail closed). `unset -f env cat printf echo '['` at the top
also measured working on bash 3.2, but must name every command the text calls.

**HIGH 2 (not this piece's: role_guard.py, the same at c9bd423) - an assignment after `env` whose name is not a
shell identifier hides the command from every Bash rule.** The guard reads `[A-Za-z_]\w*=` as an assignment
(role_guard.py:169 PREFIX, :345 ASSIGNS); `env` takes any `x=y` (`env 'A%=1' printenv 'A%'` prints 1). By
guard-measure's judge on our config, as mishmeret-builder: `env 'A%=1' git push --no-verify origin
main:refs/heads/x`, `env A-B=1 git push --no-verify ...`, `env A.B=1 git push ...`, `env 1=1 git push ...`,
`nohup env 'A%=1' git push ...`, `env 'A%=1' git -c core.hooksPath=/dev/null update-ref refs/heads/main HEAD` and
`env 'A%=1' rm -rf ~/work/mishmeret` let through; as the operator, `env 'A%=1' git push --force origin main`. Also
`env 'FOO=()' git push ...` (a value with parentheses). Refused: `env FOO=1 git push`, `env -i 'A%=1' git push`,
`env 'X=(' git push`. Its reach is a push with no hook, main moved with no hook, the main clone deleted: built (R1's
guard-gap line). Seen if never fixed: any role's command shaped so passes the guard whole. The fix is
guard-measure's, with its rule 45 run.

**LOW 3 (not this piece's: the ref hook's text since its build) - MEDIUM 1's class in the reference-transaction
hook.** Its `lines=$(cat)` and `printf ... | env -i` (ref_hook.py:45, :47) take the same functions: 3b, a builder's
`env 'BASH_FUNC_env%%=...' git update-ref refs/heads/main <sha>`, moved main on both commits. LOW while HIGH 2 is open
(the guard's gap already reaches main with `-c core.hooksPath`); the same `-p` closes it, measured above.

**NOTE 1 - P's hook text with this code never runs a project's check.** A project that names `guard.push_check` at
19c38a7 and moves its pin past 71a88f2 without the install: my probe's case 5 (the old text, this code, a check that
refuses every push) pushed, the check never ran, its path printed. No project names a check today, and condition 5
holds Girsa's until its pin is past this; seen if never fixed: nothing, unless one is named before the move.

## The build's checks, at 71a88f2

- The gate on a `git clone -s` detached at it: 478 passed (396.85 s), rc 0.
- The builder's mutations (notes/push-hook/mutations.json, guard-measure's mutate.py on an archive copy, its
  selection): BASELINE passed, 20 RED (h1, h2, h4-h21), each by its E line at its own case. h9 (the check missing
  passes) is red at the refusal's words: the shell's `"$c"` fails 127 on the missing path, so the push is refused
  still, with the shell's line in place of the judgment's.
- rowcheck against 28e0c39: 1,125 rows, 6 moved - h10 and h17-h21, as the builder's.
- The lane check 28e0c39..71a88f2, mishmeret-builder: PASS.
- Net code (R54): mishmeret/ref_hook.py +35 -16; tests +38 -1.

## The plan's parts (R64)

ref_hook.py, the two tests, the mutation rows, REFERENCE and README: in the build. Owed: the operator's word to Girsa
(condition 5), after the landing; the install at our next pin move (condition 3). Girsa's check's mode: Girsa's.

## My own miss

P's check let the clean room through: my plan review took "the plan reuses the ref hook's ... environment rules"
(push-hook-plan-2026-12-21.md:100), and my build check ran the project's check only with a fixture that reads
nothing from its environment, never against what its one user reads (R2, the case run). Filed as a miss row; the
ESCAPES.md row when this fix lands.

## The round: 1af4562 (mishmeret-builder's #1728), on 71a88f2

Verdict: **READY TO LAND**, no finding.

- MEDIUM 1 and LOW 3, as tried: both texts' first line `#!/bin/sh -p` (ref_hook.py:41 and :61 at 1af4562), with a
  comment naming why. My probe (c21's test_vprobe.py) on a copy at 1af4562: 1b, 2c, 2d and 3b each refused, nothing
  moved; 4 as before.
- The test row: test_the_push_hook_and_the_ref_hook_import_no_function_from_the_commands_environment, on a clone at
  71a88f2 with 1af4562's test file: red at the builder's push (`assert (0)`, rc 0).
- The fail-closed sentence ("a /bin/sh that takes no `-p` fails to start, so the hook refuses"): read through bash
  refusing an option it does not take - a reference-transaction hook `#!/bin/sh -Z` on a scratch repository, its
  run alone rc 2, `git update-ref refs/heads/x HEAD` rc 128, "update aborted by the reference-transaction hook",
  the ref not made. Not measured: a real /bin/sh without `-p`; a push (this role's is refused).
- The gate on a `git clone -s` detached at 1af4562: 479 passed (414.37 s), rc 0.
- The mutations (the whole file, mutate.py on an archive copy, the builder's selection): BASELINE passed, 22 RED of
  22, each by its E line at its own case; h23 at the builder's push with `env` a function. h22's E line is blank: run
  alone on its own archive copy, it fails at test_ref_hook.py:590, the update-ref of main's assert, its message the
  empty output (`assert (0)`: the move went, saying nothing).
- rowcheck against 28e0c39: 1,127 rows, 8 moved - h10, h17-h23. The lane check 28e0c39..1af4562: PASS.
- NOTE 1 is in the plan, with push-and-pin's step 7 (the install at every pin move). HIGH 2 is with the reviewer as
  Board #147 (#146 withdrawn and asked again), http://127.0.0.1:8451/.
- Net code for the piece: mishmeret/ref_hook.py +40 -18, tests +63 -1.

R64: everything is in the build. Owed: the operator's word to Girsa (condition 5); the install at our next pin move,
which brings `-p` to the ref hook installed in each tree (its old text keeps LOW 3 until then); my ESCAPES.md row for
P's check in the clean room, at the landing.
