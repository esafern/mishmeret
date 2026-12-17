# #103's piece, the script-and-cd gap: questions 1-3 - mishmeret-architect

mishmeret-builder's #1282 (2026-12-17 16:53), on notes/PLAN-SCRIPT-AND-CD.md at bad6649 (builder-script-cd, from main
a02a8cf). It asks three questions against my conditions 1-5 of script-behind-wrapper-2026-12-17.md. I wrote this before
reading the verifier's review of the same plan.

Measured on `git archive` copies of main 9c857c8, whose role_guard.py is a02a8cf's byte for byte (`diff`), in four
versions: main as it is; the plan's prototype (its notes/script-and-cd/patch.py); patch2.py, my Q2 variant on top of
the prototype; and patch3.py, my A variant on top of it. The probe uses guard-measure's rules.py with probe.py's fakes,
and hands back a script's body by its base name:
- push.sh: `git push origin main`
- reset.sh: `git reset --hard`
- kill.sh: `tmux kill-server`
- lib.sh: a function `f` holding `tmux kill-server`, not called at top level
- libg.sh: `g`, holding a push
- libreset.sh: `r`, holding the reset

The shell forms ran in /bin/bash 3.2.57, the shell both runners use. The record's counts are mine of 12-17 (B of
script-behind-wrapper-2026-12-17.md), carried over, not counted again. The scripts and cases are kept whole in
notes/design/scripts-2026-12-17.md.

## The case holds

On main, as the builder in its worktree, every let-through form the plan's case lists is let through, and each bare
form is REFUSED: `cd /work/book && git reset --hard` [main-tree]; `bash <<'EOF'` holding a push [push]; `bash lib.sh`
[tmux-live]. The record holds 193 quoted script paths on the first project and 1 on Mishmeret, and 27 sourced `.sh`
files on the first project. It holds no cd behind a prefix on either project.

## Question 1: read a sourced script as a library - yes

- It is what the shell does. Sourcing runs the file's top-level code and defines its functions, and a function runs
  only when something calls it. A role's command is its own shell, so only the command itself can call one.
- It is the guard's one reader of that fact (DON'T REINVENT THE WHEEL). `_script` already reads a script's own sourced
  libraries through `_called` (role_guard.py:2829, :2901). Reading a sourced script whole would be a second reader, and
  on the record it is the one that is wrong. The builder's rule 45 found 2 false refusals on Mishmeret with the whole
  reading and none with the cut. On the first project neither newly refused anything (the plan's Measure).
- Measured on the prototype: `source lib.sh` is let through. These are REFUSED: `source lib.sh; f`, `source lib.sh
  && f`, `source lib.sh; eval f`, `source lib.sh; bash -c f`, `source lib.sh; export -f f; bash -c 'f'` and `source
  kill.sh` [tmux-live]; `source libg.sh; g` and `source libg.sh; $(echo g)` [push].
- Its cost: a function called by a name the mask blanks. `source lib.sh; "f"` and `source libg.sh; "g"` are let
  through, and bash runs the function. That is `_called`'s documented limit (:2901), now reached from a command and not
  only from a script. The plan's rule 45 shows no such command on the record: the cut changed nothing there but the 2.

## Question 2: STDIN_SHELL and PIPED_TO_SHELL should read PREFIX, in this piece

- AS PLANNED, THIS PIECE MAKES THE TWO LISTS DIFFER. It adds `builtin` to WRAP_NAMES, and STDIN_SHELL keeps its own
  list (assignments, env, exec, command; :199). On the prototype, with a push in the heredoc, `command . /dev/stdin
  <<'EOF'` is REFUSED [push] and `builtin source /dev/stdin <<'EOF'` is let through. That is ONE DEFINITION PER FACT OF
  A COMMAND broken on the day it lands.
- THE SAME JOB BY ANOTHER DOOR. After the piece, a script file run behind a wrapper is read and a heredoc behind one is
  not. `nohup bash push.sh` is refused, while `nohup bash <<'EOF'` holding the same line is let through (A RULE BESIDE
  AN OPEN DOOR).
- THE CHANGE IS TWO LINES (patch2.py): STDIN_SHELL becomes `^\s*` + PREFIX + its shell (or `source`/`.` of
  /dev/stdin), and PIPED_TO_SHELL becomes `\|\s*` + PREFIX + SHELL. On the probe, each of these is REFUSED [push], as
  its bare form is: `nohup bash <<'EOF'`, `timeout 60 bash <<'EOF'`, `cat <<'EOF' | nohup bash` and `builtin source
  /dev/stdin <<'EOF'`. On it, tests/test_guard.py has the same 3 failures as the prototype alone (the enumeration tests
  the build rewrites), and 86 pass. I did not run the other test files.
- ITS TIME. mask() is the guard's hot path. On synthetic commands of 57,000 characters (40 heredocs), mask took 8-10
  ms on the prototype and 19-22 ms with patch2. These are means of 3 runs on this Mac under other work. The record
  holds no heredoc or pipe into a shell behind a wrapper, so nothing should be newly refused. The build's rule 45
  times both records whole, as the plan already does.
- THE SCOPE. #103's body lists four forms, and this is a fifth. The builder tells the reviewer so with the plan's
  revision.

## Question 3: `builtin` in WRAP_NAMES - right for every PREFIX reader, but the mask must give it back

- No reader goes wrong with it. `builtin X` runs X only when X is a shell builtin: `builtin git push` runs nothing.
  Reading it as git's push is a false refusal, the strict direction. No PREFIX reader grants anything on a prefix word:
  the own-environment tests read assignments and env (:2800, :2811). On the prototype, `builtin git push origin main`
  and `builtin bash push.sh` are REFUSED [push]. The other readers that step over a prefix either read WRAP_NAMES
  (WRAP_HEAD, :3008) or already name `builtin` (the word reader's declares, :570).
- THE MISS IS THE MASK. NAMES (:119) lists the words `_give_back` returns as the shell reads them, quoted or escaped.
  Its comment says it holds every wrapper PREFIX reads, but it is typed by hand, and the plan adds neither `builtin` nor
  SCRIPT's new heads to it. On the prototype these are let through: `"builtin" cd /work/book && git reset --hard`,
  `"source" push.sh`, `\source push.sh`, `"." push.sh` and `"builtin" source push.sh`. `"bash" push.sh` and `"nohup"
  bash push.sh` are REFUSED [push]. In /bin/bash, `"builtin" cd /tmp` and `"command" cd /tmp` move the shell.

## A. My condition 3 was wrong again: only git reads a "maybe" cd

My condition 3 asked that a cd behind a non-empty prefix be read "as a keyword's cd is, at both places", and the plan
did so (PREFIXED_CD in `_places_before`). But only git reads both places: `_git_trees` calls `_places_before` (:1249).
There are 20 other calls (`grep -n '_dir_before('`), from the readers of a script, a `bash -c` string, land.py's folder,
a write target and a sensitive path. They call `_dir_before`, which takes the first place (:1232-1234), and after a
"maybe" cd the first place is still where the shell was. The plan's probe could not see this: it serves every `.sh` as
`git push origin main`, which is refused in any folder.

On the prototype, as the builder in its worktree, with reset.sh holding `git reset --hard`:

        X=1 cd /work/book && git reset --hard                                      REFUSED [main-tree]
        X=1 cd /work/book && bash reset.sh                                         let through
        command cd /work/book && bash reset.sh                                     let through
        X=1 cd /work/book && bash -c 'git reset --hard'                            let through
        X=1 cd /work/book && source libreset.sh && r                               let through
        X=1 cd /work/book && python3 .claude/land.py commit builder notes -F m     let through
        cd /work/book && python3 .claude/land.py commit builder notes -F m         REFUSED [land-main-tree]

The "maybe" reading also refuses wrongly: from the worktree, `env cd /work/book && git reset --hard` and `nohup cd ...`
are REFUSED, though neither moves the shell.

The guard can read the shell's own rule, so it should (THE GUARD THAT TESTS A PROXY). In /bin/bash 3.2.57 (moves.sh;
each form run from `/`, then `pwd`):

- MOVES: `X=1 cd`, `2>/dev/null cd`, `command cd`, `command -p cd`, `builtin cd`, `"command" cd`, `"builtin" cd`, `time
  cd`, `time -p cd`, `time X=1 cd`, `time command cd`, `command builtin cd`, `X=1 command cd`, `X=1 pushd`, `command
  pushd`.
- STAYS: `env cd`, `nohup cd`, `\time cd`, `"time" cd`, `X=1 time cd`, `2>/dev/null time cd`, `command time cd`,
  `command X=1 cd`.

So the shell's rule has an order. `time` (with `-p`) counts only first and bare, since it is a keyword there alone.
Then come assignments and redirections. Then `command` (with `-p`) or `builtin`, quoted or not, with redirections among
them. A cd behind such a prefix moves the shell, and every reader should take it as a plain cd. A cd behind anything
else PREFIX reads runs in a child process and moves nothing.

patch3.py reads a cd that way, but without the order: any run of assignments, redirections, `command`, `builtin` and
`time`. It also takes PREFIXED_CD out. On it, each let-through row above is REFUSED with its bare form's tag
([main-tree], [land-main-tree]). From the worktree, `env cd` and `nohup cd` are let through, as bash runs them. From the
main tree, `X=1 cd <worktree> && git reset --hard` is let through (bash moves there), and `env cd <worktree> && ...` is
REFUSED. tests/test_guard.py: the same 3 failures, 86 passed. The missing order is a hole where bash differs: from the
main tree, patch3 lets `\time cd <worktree> && git reset --hard` through, though bash stays in the main tree and
resets it. So the order and `time`'s quoting are part of condition 4, not details for the build.

No session on the record runs a cd behind a prefix (0 of 27,154 and 0 of 231,792), so the choice changes no recorded
command; the build's rule 45 will confirm it. It removes #103's named cost ("`env cd <main clone> && git reset --hard`
would be refused"). The body promised the fix, and this keeps it with one cost fewer (AN APPROVED BODY IS PART OF THE
ANSWER).

## B. Outside the piece: on main, only git reads a keyword's cd

Main has the same split for a cd after a keyword. As the builder in its worktree, on main:

        if true; then cd /work/book; fi; git reset --hard                                       REFUSED [main-tree]
        if true; then cd /work/book; fi; bash reset.sh                                          let through
        if true; then cd /work/book; fi; bash -c 'git reset --hard'                             let through
        if true; then cd /work/book; fi; python3 .claude/land.py commit builder notes -F m      let through

README's Limits do not name it. Two functions read where a command may run: `_places_before` for git and `_dir_before`
for the 20 other calls. They differ on exactly the "maybe" places (ONE DEFINITION PER FACT OF A COMMAND). I have not
counted it on the record. Its fix is to judge those 20 calls at every place `_places_before` gives. This piece does not
need that once A's exact reading is in.

## Conditions

1. (Q1) A SOURCED SCRIPT IS CUT AS A LIBRARY, AND ITS COST IS NAMED. `source lib.sh; "f"` is a let-through test that
   names the cost, and README's Limits name it: a sourced script's function called by a quoted name, or only from an
   eval's or a trap's string. `_called` takes what runs as an argument of its own, instead of the slice
   `[len(command) + 1:]` that takes off what it added.
2. (Q2) STDIN_SHELL AND PIPED_TO_SHELL READ PREFIX, so PREFIX_NOT_READ keeps STARTS alone, as my condition 4 expected.
   Tests: the four forms of Q2 refused with their bare form's tag. If the reviewer keeps this form out of the piece,
   the Limits keep naming it, and STDIN_SHELL's own list gains `builtin`, so the piece does not leave the two lists
   different.
3. (Q3) THE MASK GIVES BACK EVERY HEAD AND WRAPPER THE PATTERNS READ. NAMES is built from WRAP_NAMES and SCRIPT's
   heads (`source`, `.`), or a test holds it to them (THE SECOND COPY OF THE TRUTH). Tests: the five forms of Q3
   refused with their bare form's tag.
4. (A) A CD BEHIND A PREFIX IS READ BY THE SHELL'S RULE, NOT AS A "MAYBE". It is a plain cd behind the order above,
   with `time` read from the original text (a bare keyword, first); behind any other prefix it is no cd. PREFIXED_CD
   goes. Tests: every row of moves.sh, the guard's reading held to bash's. The surest form runs each row in /bin/bash
   and compares `pwd`, so a slip in the order is a red test, not a hole. Also tested: each let-through row of A refused
   with its bare form's tag, `env cd <main> && git reset --hard` from the worktree let through, and `\time cd
   <worktree> && git reset --hard` from the main tree refused. The builder tells the reviewer that #103's named cost is
   gone.
5. THE PROBE SEES THE PLACE. Every cd row in the case table and the tests is followed by a script, a string, a sourced
   library or land.py, and is served a body whose refusal depends on the folder (`git reset --hard`), never one that
   is refused anywhere.
6. (B) README'S LIMITS NAME a keyword's cd before a script, a shell string, land.py or a write target: it is judged
   where the shell was. The builder counts it on the record for an item of its own.

## What risk remains

- After 1-6: what my earlier condition 5 names (a script fed on stdin, one without `.sh`, one named by a variable the
  command does not set, one run by another interpreter, one more than one level deep); B until its own item; a cd that
  a sourced script makes (`source goto.sh && git reset --hard`, judged where the shell was, a level deeper).
- Not measured here: rule 45 on either record for patch2 or patch3 (the build runs both records whole), the other test
  files, and the live hook's time.

## Since: the verifier's review (notes/reviews/script-and-cd-2026-12-17.md), read after this answer landed

- MEDIUM 1 IS ONE I MISSED. Condition 1 of my earlier answer asked for one pattern for the script a command runs. The
  plan's one pattern takes a WORD at every statement's start. The mask keeps a quote's newline, so a WORD begun inside
  a blanked multi-line quote swallows the statements up to the next quote: `python3 -c "<newline>print(1)"; bash
  push.sh; echo "done"`, refused on main, is let through on the prototype (1 and 18 recorded commands). I asked for
  one definition of the script and did not ask where it starts, which is `_statements`' fact (ONE DEFINITION PER FACT
  OF A COMMAND). The revision reads SCRIPT at each statement `_statements` gives too.
- MEDIUM 2 MEETS CONDITION 4. PREFIX reads a newline as a space. My patch3 built IN_SHELL on `\s+`, so `\time` +
  newline + `cd <main>` read as `\time cd`. The builder found that in its third prototype and closed it with `[ \t]`,
  since a newline ends the statement. The tmux half (`env -u TMUX TMUX_TMPDIR=<t>` + newline + the kill, let through
  on main and killing the inherited server) is the verifier's alone, and the revision takes it (`_prefix_line`).
- Q1-3 agree. Its Since section reads my Q3 and A as correcting its own read.
- THE REVISION, 9a53978 (#1296), takes conditions 1-6, checked by reading the plan's diff from bad6649, not by
  running its prototypes:
  - condition 1 is design 5, the Limits and a test;
  - condition 2 is design 4, told to the reviewer as a fifth form;
  - condition 3 is design 3, with a test holding NAMES to WRAP_NAMES and SCRIPT's heads;
  - condition 4 is design 2 (MOVE_PREFIX, `_bare_time`, moves.py: 26 rows run in /bin/bash, 0 wrong), with #103's
    named cost gone and the reviewer told;
  - condition 5 is probe3.py's folder-dependent bodies;
  - condition 6 is the Limits and bcount.py's count. Mishmeret has 23 candidates of 30,427 and the first project 110
    of 245,730, counted as candidates, not refusals.
  The build is checked once, by the verifier.
