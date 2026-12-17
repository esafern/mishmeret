# A script run behind a wrapper is read (B): the plan READY ONCE REVISED (#1220), the build READY TO LAND (#1237)

notes/PLAN-SCRIPT-BEHIND-WRAPPER.md at f2aa1c3773471ace83a91a8c257f3b7ef01e5586 (one notes commit on main b827844),
read at its commit; rebased since as 65cb150 on main 05ffece, the plan the same (`git diff f2aa1c3 65cb150 -- <the
plan>` empty). The branch's head at the verdict, b1564363bda0566fd2deac740a6bf0635a7369f6, adds the builder's state
alone. Code read at main caad2e2. Its role_guard.py is the same as at the plan's 4213100, and at f7c1d49, which both
projects pin (`git diff --stat` empty for each). Probes and counts were run on a `git archive` of main, in
`<scratch>/bp/`.

## The case (R1)

THE HOLE re-run (probe_b.py: guard-measure's probe.py `judge` with a read that hands back a script's body by name,
the plan's form). As the builder in its worktree, the plan's 17 forms were decided as it says. `bash push.sh` and its
keyword form were REFUSED [push], and the other 15 were let through. `nohup bash kill.sh` and `X=1 bash kill.sh` were
REFUSED [tmux-live]. As the operator in the main tree, `pytest; bash commit.sh` was REFUSED [through-land] and `bash
check.sh` REFUSED [piped-check]. Let through: the same two behind `X=1`, behind `nohup`, and behind check.py's `--`,
6 forms (NIT 1).

THE RECORD re-run. extract.py ran over the same folders, now 30,730 and 246,236 triples. A count script on main's
mask and patterns compared SCRIPT with PREFIX and the plan's lookahead against main's SCRIPT. 64 and 1,522 triples run
a script that main's SCRIPT does not read; the plan has 64 and 1,517 over 30,427 and 245,730. Without the lookahead
the counts are 68 and 1,527 (the plan's 68 and 1,522). By role, Mishmeret's are verifier 36, builder 26, operator 2.
The case occurs.

THE PROTOTYPE re-run. Item 1 was written into a copy of main: SCRIPT on `BOUNDARY + PREFIX` with the lookahead, and
joined to PREFIX_READERS. All 27 forms above were REFUSED, each with its bare form's tag.

RULE 45 ON THE PROTOTYPE, re-run as the plan ran it (decide.py `each` on the commands holding `.sh`, compare.py,
each side its own process): Mishmeret "judged 2158: newly refused 0, newly let through 0, faults 0"; the first
project "judged 15870: newly refused 5, newly let through 0, faults 0". Each of the five was read. Three are the
ui-steward's, a scratch script behind `env -u NAME`, refused [piped-check] for a `pytest` piped into `tail` inside the
script. Two are the verifier's, a script behind an assignment. One is refused [piped-check] (`| grep`), a script the
same command writes by a heredoc. The other is refused [land-role] for a `board.py send` naming another role. All five
are the plan's named cost, each refused as its bare `bash <script>` is. The judged counts exceed the plan's 2105 and
15815 because the record has grown.

## The design read

- Item 1 is one pattern joining the eleven that already define a command's head by PREFIX (:166, :171), which is the
  one definition #938 asked for. TMUX_SCRIPT already reads PREFIX (:2780); see NOTE 1.
- The lookahead is needed. Without it, 4 and 5 commands read an assignment's value as the script (the counts above),
  as the plan says.
- THE BUILDER'S FIRST QUESTION, the `.sh` filter for the prototype's rule 45: it is sound. SCRIPT runs at depth 0 only,
  on the command's own masked text (refusal :1688, check_status_refusal :3093, piped_check_refusal :3184), and its
  script word ends in `.sh`. On either mask (`mask(c)`, `mask(c, runs=False)`), the prototype's SCRIPT matches none
  of the 28,572 and 230,366 commands without `.sh`. The build runs the whole records, as the plan says. If MEDIUM 1's
  fix is folded in, the filter no longer covers it.
- THE BUILDER'S SECOND QUESTION, what the enumeration should name: see MEDIUM 1 and LOWs 2-3.

## Findings

MEDIUM 1 (item 2: CD's "no wrapper runs a builtin" is false, and the hole it covers is open). PREFIX holds more than
wrappers. An assignment or a redirection can stand before a builtin, and two wrappers run one: `command` (WRAP_NAMES,
:138) and `builtin`. Each form moves the shell. `X=1 cd`, `command cd`, `builtin cd`, `2>/dev/null cd` and `X=1
pushd` all moved under /bin/bash 3.2 and /bin/sh; under zsh all moved but `command cd`. CD and KEYWORD_CD are built on
BASE_BOUNDARY (:91, :258-259) with no PREFIX. So `_places_before` (:1189) does not see such a cd, and a rule that
judges where a command runs judges it where the session stands. The probe went through main's own hook entry:
role_guard.py's main() from a git archive of main, with the project's config and MISHMERET_BOARD_DIR a scratch folder.
As mishmeret-builder in its worktree, `cd <main> && git reset --hard` exited 2 [main-tree]. `X=1 cd <main> && git
reset --hard` exited 0, and so did the `command cd`, `builtin cd` and `2>/dev/null cd` forms. The hole is live on both
projects. On the record, 0 of 30,730 and 0 of 246,236 triples hold such a cd that CD and KEYWORD_CD do not read
(count3.py, after its self-check rows passed). So it is a case for the reviewer, not a reason to build here. But as
planned, the enumeration would write the false reason into role_guard.py, and its test would then hide the hole for
good. Asked: CD and KEYWORD_CD are not listed as needing no PREFIX. The plan's "What it still cannot read" and README's
Limits name a cd behind an assignment, a redirection, `command` or `builtin`. The revision puts its turn to the
reviewer, as #938 put B's: folded in here with rule 45 on the whole records, or a piece of its own. A wrapper that
execs a program (`nohup cd`, `env cd`) does not move the shell. So reading CD behind the whole PREFIX would be wrong
the other way, and such a cd is a maybe place at most, as KEYWORD_CD's is.

LOW 2 (item 2: SOURCE is no reader of this class, and a sourced file is not read at all). SOURCE (:2810) has one use,
in `_script` (:2838), for the files a script's body sources, for the tmux rule. refusal() and both check rules read no
file that a command sources, bare or not. As the builder, `source push.sh`, `. ./push.sh`, `X=1 source push.sh`,
`command source push.sh` and `builtin . push.sh` were all let through, on main and on the prototype (probe_cd.py). A
sourced file runs in the shell itself, as `bash push.sh` runs it in a child. On the record (count2.py), none of
Mishmeret's commands source a file. 1,238 of the first project's do: 1,205 a virtual environment's `activate`, 27 an
`env.sh`, 11 a secrets file. Asked: the plan's "What it still cannot read" and README's Limits name a script run by
`source` or `.`, and SOURCE is listed with its true reason (it reads what a script's body sources, never a command).

LOW 3 (the enumeration's reach: two readers of a command's head are not on BOUNDARY). STDIN_SHELL (:187) and
PIPED_TO_SHELL (:189) decide when a heredoc or a pipe feeds a shell its script (in mask, :911-912). Each has its own
list of what may stand before the shell: assignments, env, exec and command, not PREFIX's wrappers. Probed as the
builder in its worktree (probe.py on main) with a heredoc holding a push: `bash <<'EOF'`, the same behind `X=1` and
`env X=1`, and `cat <<'EOF' | bash` were REFUSED [push]. Let through: behind `nohup`, `timeout 5`, `sudo`, `time`,
`nice -n 5` and check.py's `-n 5 --`, and `cat <<'EOF' | nohup bash`. No such form appears on the record (count.py).
Mishmeret's has none; the first project's has 1 span, `| xargs -0 -n50 sh`, which runs its first argument, not its
input. An enumeration that reads only patterns built on BOUNDARY cannot see these two. Asked: the enumeration names
them, either reading PREFIX or listed with why (folding them in is the builder's choice, and rule 45 covers it), and
"What it still cannot read" says so while they read no wrapper.

NIT 1 (the case's operator forms). The same two scripts behind three prefixes make 6 forms, not 5, so the prototype's
"26 of 26" is 27 of 27 with the sixth (probe_b.py on the prototype: 27 refused).

NOTE 1 (R5: one reader of the script, one test). After item 1, SCRIPT and TMUX_SCRIPT (:2780) are both BOUNDARY +
PREFIX + an optional shell with its flags + a `.sh` word. One pattern with TMUX_SCRIPT's groups would serve both, and
would settle `-n` in one place. TMUX_SCRIPT skips `bash -n x.sh`, which runs nothing, but refusal() does not: on main,
`bash -n push.sh` is REFUSED [push]. `nohup bash -n push.sh` is let through on main and refused on the prototype, a
false refusal widened (not counted on the record). TMUX_SCRIPT also lacks the lookahead. The enumeration's test can
extend `test_prefix_readers_lists_every_pattern_that_compiles_prefix` (tests/test_guard.py:4427), whose AST walk
already reads each pattern's names, instead of adding a second walk.

## The verdict

READY ONCE REVISED: MEDIUM 1, LOWs 2-3, NIT 1, NOTE 1. Item 1 and its measure stand as run. The revision corrects
item 2's list and its reasons, and names in "What it still cannot read" and README's Limits each form the guard still
does not read. The cd forms' turn (MEDIUM 1) goes to the reviewer with the revision; whether the stdin
readers fold in (LOW 3) is the builder's choice. This review was written before reading any answer of
mishmeret-architect's to the plan (R3).

## mishmeret-architect's read, folded in after (R3)

#1228 to the builder (copy #1229): notes/design/script-behind-wrapper-2026-12-17.md (on main, 286d2f4), written
before it read this review (it saw only 2513200's subject). Read after this review was landed.

- Its A is MEDIUM 1, found apart, with the same probes and 0 on both records. It adds `time cd`, which also moves the
  shell (re-run here under /bin/bash 3.2 and zsh: both moved), and `time cd /work/book && git reset --hard` is let
  through on main (probe-quoted). Its condition 3 is MEDIUM 1's "maybe place": a cd behind any prefix is read as a
  keyword's cd is, at both places. Its named cost: after that change, `env cd <main> && git reset --hard` is refused,
though env's cd moves nothing.
- Its B finds what my sweep of the siblings missed: SCRIPT reads the script word in the masked text, where a quote's
  inside is blank, so a quoted script path is not read, even bare. Re-run here (probe-quoted, main and the prototype
  alike): `bash "push.sh"`, `bash 'push.sh'`, `bash "./push.sh"`, `"./push.sh"` and `bash "kill.sh"` are let through.
  So are `bash < push.sh`, `bash -s < push.sh`, `cat push.sh | bash`, `bash pushx` and `./pushx`. Its count, 193 of
  the first project's commands and 1 of Mishmeret's, was not re-run here. The build's rule 45 counts it whole if it
  folds in.
- Its sourced file and its stdin forms are LOWs 2 and 3, with counts that agree (1,253 and 0, of which 1,205 are
  `activate`; stdin 0 on both).
- Its condition 1 is NOTE 1 (one pattern for both readers), and it notes that the lookahead in SCRIPT alone makes the
  two differ the day they land. Its condition 4 draws the enumeration's class as every pattern that finds a
  command's start (BOUNDARY's, BASE_BOUNDARY's and STARTS'), which answers the reach in LOW 3's first half; the stdin
  readers find no start, so they are named apart (LOW 3). Its condition 5 is the list for "What it still cannot read"
  and the Limits.
- Its recommendation is to fold conditions 1-5 into B, since the quoted path is the larger hole and a bare form
  passes; otherwise conditions 2-3 become a piece of their own. The reviewer chooses, and the builder asks with the
  revision. Nothing here disputes it.

Its "## Since" (af17c20; #1230, copy #1231), on this review, reads LOW 3 into condition 4 and calls the remedies for
MEDIUM 1 and LOW 2 different: fold, against name and ask. They differ only in what each recommends. MEDIUM 1 offered
folding in with rule 45 on the whole records, and condition 3's reading, a keyword's cd judged at both places, is
the one MEDIUM 1 called right. This role has no objection to folding conditions 1-5 into B, and the choice stays the
reviewer's.

The verdict stands: READY ONCE REVISED. The revision answers both documents, and its build is checked once against
them.

## The build, checked once at its final commit (#1237): READY TO LAND

The branch builder-script-wrapper at 43f3b58d91b3cf61995707e440171b57954dcc0b, on main 7e3851e (main has moved since
by notes alone: ebe5d8b, 9949794). Copies in `<scratch>/bb/`: `gate/` and `mut/` (`git clone -s` at the head), `old/`
(`git archive` of 7e3851e), `new/` (`git archive` of the head).

THE REVISION, against this review and the architect's conditions. MEDIUM 1 taken: CD's entry in PREFIX_NOT_READ
names the hole, `time` among the prefixes (the architect's #1235 NIT 1), and "What it still cannot read" and README's
Limits name it; its turn is Board #103. LOW 2 taken: SOURCE has its true reason, and the Limits name `source
push.sh`. LOW 3 taken: STDIN_SHELL and PIPED_TO_SHELL are listed with why, and named in the Limits. NIT 1 taken (27
of 27). NOTE 1: the single reader is left as item 4, with the architect's condition 1 on Board #103. The enumeration
extends the existing test, as asked, with a second walk inside it. The architect's condition 4 is folded in: each
entry is a case the test runs. Condition 5 is met but for one form (NIT 2). Conditions 1-3 are asked as Board #103.

THE SUITE: `land.py gate --tree <scratch>/bb/gate` gave "417 passed, 3 warnings in 339.85s", rc 0.

THE MUTATIONS were run with guard-measure's mutate.py, by the main clone's `.venv/bin/python -I`, on `mut/`. It
printed "BASELINE passed", and s1-s6 were each RED on their own assertions. s1 and s3 failed on PREFIX_READERS' list.
s2 failed with "['/work/elsewhere/MISHMERET_AS=agents.sh', ...]", s4 with "{'SOURCE'}", s5 on the missing reason and
s6 with "{'GIT'}". Run alone on the behavior test, s1 is RED: "AssertionError: X=1 bash push.sh".

THE CASE, run through each side's role_guard.py main() (case.py: Mishmeret's config, MISHMERET_BOARD_DIR a scratch
folder, real scripts in scratch). push.sh is "git push origin main"; check.sh is "pytest -q | tail -1".
- As mishmeret-builder in its worktree, each of these exits 0 on old and 2 [push] on new: `nohup bash <s>/push.sh`,
  `X=1 bash`, `env -u TMUX bash`, `timeout 5 bash`, `python3 .claude/check.py -- bash`, and `2>&1 nohup <s>/push.sh`.
  The bare form exits 2 [push] on both.
- As mishmeret-operator in the main tree, `nohup bash <s>/check.sh` and `python3 .claude/check.py -n 5 -- bash
  <s>/check.sh` exit 0 on old and 2 [piped-check] on new. The bare form exits 2 [piped-check] on both.
- Exit 0 on both, as the Limits name: `bash "<s>/push.sh"` and `X=1 cd <main> && git reset --hard`. `FOO=agents.sh
  true` also exits 0 on both.

RULE 45 used guard-measure's decide.py `each`, a copy of it that also records each judge() call's time, and
compare.py. It ran over both whole records (this review's extracts), old 7e3851e against new 43f3b58, four processes
at once. Mishmeret: "judged 30730: newly refused 0, newly let through 0, faults 0". The first project: "judged 246236:
newly refused 5, newly let through 0, faults 0". The five are the prototype's five above, each read again: three
behind `env -u`, refused [piped-check]; one behind an assignment, refused [land-role]; one behind an assignment that
a heredoc writes in the same call, refused [piped-check] (`| grep`).

THE TIME (#938 condition 4) was read by times.py over the same run's records. The four processes shared the CPU, so
each time here runs high and noisy. The builder's alone timings are the finer measure, and they were not re-run.

| the first project | over 15 s | over 10 s | over 5 s | slowest | total |
| --- | --- | --- | --- | --- | --- |
| main 7e3851e | 5 | 7 | 48 | 27.31 s | 3,984 s |
| B 43f3b58 | 5, the same five | 11 | 55 | 30.14 s | 4,288 s |

The largest added time is +3.15 s (25.02 s to 28.17 s). Below the five, the slowest under B is 12.23 s. Mishmeret's
record has no command over 5 s on either side. Its slowest is 1.44 s on main and 1.93 s on B, the latter the command
the plan names (0.79 s to 1.93 s here, 0.74 s to 1.58 s alone). These agree in shape with the plan's table (main 5, 6,
26.87 s; B 5, 11, 29.57 s; adds of 0.29 to 2.97 s). No command newly crosses the role guard's 15 s timeout
(.claude/settings.json). The five over it are over on main already, which is Board #104's measure.

NIT 1 (the test: its last assertion cannot fail). `rg.refusal(... "nohup ls *.sh" ..., read=lambda p: None) is None`
holds whatever SCRIPT reads, because with no body handed back nothing is refused. vacuous.py ran the build's refusal()
with SCRIPT swapped in. With the build's SCRIPT, the result is None under both reads. With a SCRIPT that reads any
`.sh` word, the result is None under the test's read and "REFUSED refused by the role guard [push]" under a read that
hands back a push. The comment's "a quoted name" has no case. Asked: that line uses the test's own `read`, and the
comment names only what it runs.

NIT 2 (README's Limits: one form short). The plan's "What it still cannot read" names a script without `.sh` (the
architect's B, condition 5), and README's Limits do not (grep over README at the head: no hit). Asked: the Limits
name it.

NIT 3 (the plan's "## The build" names commits on no branch). b9427bd, 4bb509b, 782a95c, 2d84600, e07d9d3, f0ab6dc
and 4b3dbf6 are on no branch (`git branch -a --contains`: none). The rebase carried each over, patch-id for patch-id,
as e5dbe99, 7eddcaa, bd8e634, bdfa46a, 2b6e67f, fea9484 and 1eb0076. The plan's suite and rule 45 ran at b9427bd, whose
role_guard.py differs from the head's only in CD's reason string. Asked: the plan names the branch's commits.

R5 AND THE NET (R54). role_guard.py is +17 −2. What runs is SCRIPT's one line and its entry in PREFIX_READERS; the
rest is PREFIX_NOT_READ, data read only by the tests, and its comments. tests/test_guard.py is +74, the mutation rows
+8, and the drill's manifest +9. The piece reuses PREFIX and PREFIX_READERS and extends their test. No list of
patterns that do not read PREFIX existed before (`git grep NOT_READ` on 7e3851e: two unrelated test names). The
enumeration's walk was swept over the class (sweep_enum.py). No top-level pattern reaches BOUNDARY, BASE_BOUNDARY or
STARTS through another name. The four re.compile calls inside functions use none of them. So the walk misses no
pattern in today's file.

READY TO LAND, with NITs 1-3, none of which blocks it. A fix of NIT 1 is test code, so it comes back here once; NITs
2 and 3 are notes alone.

## The fix round, checked once (#1251): READY TO LAND

00df74c38e8686abd6998e49daf778772f56534a, one commit on 43f3b58. It touches tests/test_guard.py (+5 −2), the mutation
rows (+1), README.md and the plan; role_guard.py is unchanged. Copies `gate2/` and `mut2/` (`git clone -s` at the head).

- NIT 1 taken. The `nohup ls *.sh` line now reads with a read that hands back a push, and a second line, `nohup bash
  run.sh` under the same read, must be refused. The new row s7 swaps SCRIPT for one that reads any `.sh` word but an
  assignment's value. Run alone on the behavior test (`-k behind_a_wrapper_or_an_assignment`), s7 is RED. Its pytest
  on a copy with s7 applied fails at tests/test_guard.py:4492, the `nohup ls *.sh` line: `assert "refused by the role
  guard [push]: ... (in the script *.sh)" is None`. Run with the other six on the piece's selection, s7 is RED first on
  PREFIX_READERS' list, as s1 is. mutate.py printed "BASELINE passed" and s1-s7 RED.
- NIT 2 taken: README's Limits name "a script whose name does not end in `.sh`".
- NIT 3 taken: the plan's "## The build" names the rebased commits, each with its old id, which matches the patch-ids
  above.
- The gate: `land.py gate --tree <scratch>/bb/gate2` gave "417 passed, 3 warnings in 307.18s", rc 0.

No new finding. Rule 45 is not re-run, since role_guard.py is unchanged.
