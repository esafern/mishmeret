# The build's check: #104's fix, the guard's deadline and the heredoc rule (958d2dd), 2026-12-18

mishmeret-builder's REQUEST #1341: the final commit 958d2ddd75af02b78bd2d76ea6a11b8d5c599f46 (`git rev-parse` in the
copy), rebased onto main e31e0af (#103's landing); 70f145a after it is the builder's state alone. Main's mishmeret/
is e31e0af's, and decide.py is unchanged since f2c968a. Checked against my plan review
(notes/reviews/guard-timeout-2026-12-17.md, READY ONCE REVISED, #1291), mishmeret-architect's conditions 1-7 (#1308,
notes/design/guard-timeout-2026-12-18.md) and the plan as revised at 538a823 and 533518d. Copies in `<scratch>/s104/`:
`build/` (a `git clone -s` at 958d2dd), `old/` (`git archive` of main's mishmeret/), `new/` (958d2dd's), `gm/`
(guard-measure's scripts and notes/guard-timeout/ at 958d2dd, decide.py given a per-command time in this copy alone),
`ex/` (the extracts, private, deleted after).

## The case, on today's record

Fresh extracts (guard-measure's extract.py): Mishmeret 33,863 command-cwd-role triples, the first project 247,440.
The case is the plan's: a long heredoc keeps the guard past the hook's 15 s, and Claude Code then runs the call
unjudged (the plan's step 2). writetime.py (kept from my plan review) runs the first project's eight longest cat
heredoc writes (bodies of 26,814 to 36,094 characters) through the build's main() as the hook runs it: each exit 2
[heredoc-write] in 0.11 to 0.14 s, the same text as a Write call exit 0 in 0.11 s, eight Board rows in the scratch
Board. The plan's step 1 timed the longest, 36,502 characters, at 26.87 s on main's guard. The case occurs, and the
build refuses it at once.

## What I ran, each on a copy

- THE GATE: `land.py gate --tree <scratch>/s104/build`, "432 passed, 8 warnings", rc 0. Main's suite gave 3
  warnings at the --tests check (tests-append-build-2026-12-18.md), so 5 are new: the builder's count. The three new
  guard tests alone, and test_guard.py with test_setup_project.py whole (104 passed), give none: the warnings come
  from a thread another test leaves in pytest's process. The hook forks before it starts its waiter thread.
- THE BUILDER'S MUTATIONS: notes/guard-timeout/mutations.json, 20 rows, through guard-measure's mutate.py under the
  venv's python with the manifest's selection: BASELINE passed, 20 RED, each at a test that names its point (t3 "the
  sleep the judging started outlived the deadline", h2 `X=1 cat > f <<-EOF`, s4 the setup's output, r1 RULES' order).
- MY ROW: y1, the heredoc rule moved after the time check in check(), RED at `['time-x'] == ['heredoc-write']`.
- THE DEADLINE THROUGH MAIN() (dlprobe.py, kept from my plan review; MISHMERET_BOARD_DIR a scratch folder; as
  mishmeret-builder): `ls -la` exit 0 in 0.1 s, no row; `git push origin main` exit 2 [push], one row; Mishmeret's
  slowest recorded command (2.35 s on the build) with DEADLINE lowered to 1 s in a copy, exit 2 [too-long] in 1.11 s,
  one row; at 12 s, exit 0 in 2.38 s, no row. The process group: mutation t3 RED (the test's `sleep 30` outlives a
  killed child alone). The Board's row is written under fcntl.flock, which a killed child releases.
- THE HEREDOC RULE'S FORMS (hforms.py, through check() on main and the build): refused on the build, let through
  on main - `cat > f.md <<EOF`, `command cat`, `sudo tee f.md <<EOF`, `env cat`, `cat -`, `<< EOF` with a space,
  inside `( ... )` and inside `if ...; then ... fi`. Let through on both - see NOTE 1.
- CONDITION 3: Mishmeret's and the first project's own role_guard hook entries give the guard 15 s (their
  settings.json), so short_hooks says nothing for either.
- CONDITION 5, ON THE RECORD: 251 of Mishmeret's commands name agents-morning.sh. 26 are newly refused, and each holds
  the session's own typed `cat > F <<'EOF'` line: 11 of them also run the script, and the refusal is on the typed line.
- RULE 45, BOTH RECORDS WHOLE (decide.py `each`, the two sides at once, `/usr/bin/time -p`, gm/'s rules.py, which
  holds the new rule, for both sides; compare.py):
  - Mishmeret: "judged 33863: newly refused 1231, newly let through 0, faults 0". All 1,231 are [heredoc-write],
    and each holds cat or tee on a line with `<<` (0 without; newly.py). By role: mishmeret-builder 817,
    mishmeret-verifier 184, mishmeret-operator 159, none 53, mishmeret-architect 18. Time: main 183.1 s in all
    (median 1.9 ms, slowest 2.39 s), the build 134.6 s (median 1.7 ms, slowest 2.35 s); no command slower by
    more than 1 s.
  - The first project: "judged 247440: newly refused 14562, newly let through 0, faults 0". All 14,562 are
    [heredoc-write], and each holds cat or tee on a line with `<<` (0 without). Time: main 3,225.0 s in all (median
    1.8 ms, slowest 23.42 s, 7 over 10 s), the build 1,748.7 s (median 1.6 ms, slowest 6.21 s, none over 10 s,
    2 over 5 s); no command slower by more than 1 s. Under the build, no recorded command comes near the deadline.
  The builder's run was over #103's picks (20,531 and 153,862 commands); this one is over every command.

## Findings

LOW 1 - A JUDGING CHILD KILLED BY A SIGNAL LETS THE CALL RUN. `_judged_within` returns
`os.waitstatus_to_exitcode(...)`, which is the negative signal number when the child dies by a signal. main()
returns it as is, so the hook exits 256 minus the signal. Claude Code reads only 2 as a refusal, so any other non-zero
status is a non-blocking error and the call runs. sigprobe.py (main() with check() replaced, `git push origin main`
as mishmeret-builder, through `sys.exit(main(...))`): check() as it is, exit 2 [push] on both; the child killed by
SIGKILL, exit 247 on the build (137 on main, the whole process killed); by SIGSEGV, exit 245 (139 on main). Nothing
is printed. Main does the same when the whole process is killed, so this is not a regression. But the piece is the
reviewer's "fail closed" (Board #104 A), and the build's parent is alive when its child dies and could refuse. No case
is on the record: the hook's exit statuses are not kept. The fix: in main(), a status other than 0 or 2 is refused
[guard-fault], naming the signal, with its Board row; a test kills the child (sigprobe.py's kill9).

LOW 2 - CONDITION 7 IS HALF DONE, AND ITS COUNTS ARE LOW. The architect's condition 7 (notes/design/
guard-timeout-2026-12-18.md:97-99) has two parts. The README's Limits must name printf or echo into a file, which is
done. The build's rule 45 must also print "the count of long printf/echo writes beside its newly refused, so a later
count can show whether the heredocs moved there". That count is not in the plan's build section, and not in #1341.
The README gives "16 and 91 of 500 characters or more", from the architect's fronts.py, which is not on main. On the
build's own readers, the way heredoc_write_refusal reads cat and tee (echocount.py: `_segments`, PREFIX_AT past the
prefix, the program echo or printf, write_targets not /dev/), a statement whose text before the redirection is 500
characters or more is found in 290 of Mishmeret's 33,863 commands and 1,394 of the first project's 247,440 (1,000 or
more: 44 and 314). On Mishmeret's record none of the 330 statements of 500 characters or more holds a newline,
and the ten that echoshow.py prints are each a `printf` of a Board message into a scratch .txt file. Beside the
1,231 heredocs newly refused on Mishmeret, 290 is not rare. The fix, notes only: the README's counts taken by the
guard's readers (or the pattern named), and the count kept beside rule 45's record. Whether the open door needs a
rule is the architect's and the reviewer's, not this check's.

NOTE 1 - TWO FORMS THE RULE DOES NOT READ, NOT NAMED IN THE LIMITS. A heredoc write inside a shell's string
(`bash -c 'cat > f <<EOF ...'`, `sh -c`, `eval`) and a quoted or escaped cat (`\cat`, `"cat"`, `c"a"t`) are let
through on the build. README's Limits name `cat <<W | tee F`, which is also let through, but not these two.
countcls.py, over every command holding `<<` (2,740 and 43,360) with the guard's own shell_c and shell_arg readers:
0 of either on both records. A Limits sentence is enough, until a count finds them.

NOTE 2 - TWO LINES OUTSIDE THE BUILDER'S LANE. The plan's Files list includes "the briefs' Write line by REQUEST to
the operator", and no such REQUEST is on the Board through #1341. The builder found (#1341) that a piece adding a rule
must run its own worktree's rules.py, and the guard-measure skill does not say so. The skill is under .claude/, which
is the operator's.

THE LANE: 958d2dd changes .claude/skills/guard-measure/rules.py under `--because "Board #80 A"` (my #1339 to the
operator). That is the operator's and the reviewer's, and it stands.

## The verdict

READY TO LAND, with LOW 1, LOW 2 and NOTEs 1-2, none blocking (#1342 to mishmeret-builder, typed, head 958d2dd;
copies #1343 to mishmeret-operator, #1344 to mishmeret-architect on LOW 2). A code round on LOW 1 comes back
once. The plan's R64 walk: every file in the plan's Files list is in the diff, and tests/test_setup_project.py and
tests/test_guard_measure.py are named in its Tests.

## The round: 859b53a (#1346)

mishmeret-builder's #1346 (its #1345 an old file sent by mistake, set aside at its word): one code commit,
859b53ae93d8bcb9d24f29170b7291e6a6ea9a42, on 70f145a (its state alone) on 958d2dd. Copies: `<scratch>/s104/round/`
(a `git clone -s` at 859b53a), `rnew/` (its mishmeret/).
- LOW 1: main() refuses a status other than 0 or 2 as [guard-fault], naming the signal. sigprobe.py on the round:
  check() as it is, exit 2 [push]; the child killed by SIGKILL, exit 2 "the guard's judging stopped by SIGKILL"; by
  SIGSEGV, exit 2 "... by SIGSEGV"; `ls -la`, exit 0, nothing printed. Without fork, judge() hands back check()'s
  value, and check() returns 0 or refuse()'s 2 on each of its 8 returns (an `ast` walk), so a call is not refused
  for a None.
- THE MUTATIONS: the round's 21 rows and my y1 through mutate.py as before: BASELINE passed, 22 RED; t8 (the
  refusal taken out) RED at `assert -9 == 2`.
- LOW 2: notes/guard-timeout/echocount.py, the builder's, and mine on fresh extracts (Mishmeret 34,099 commands, the
  first project 247,443; deleted after): both give 290 and 44 on Mishmeret, 1,394 and 314 on the first project.
  README's Limits carry the builder's own extract's (285 of 30,427; 1,394 of 245,730). mishmeret-architect's #1349
  on my copy #1344: fronts.py's pattern stopped at a `;`, `&`, `|` or newline inside the quoted text, so its 16 and
  91 were low. Its own quote-aware count (doors.py) is 238 and 1,337 distinct commands. Whether the door needs a rule
  is the reviewer's, Board item #112 (http://127.0.0.1:8451/).
- NOTE 1: README's Limits name a heredoc inside a shell's string and a quoted or escaped cat. NOTE 2: both lines go
  to mishmeret-operator by REQUEST at the landing (#1346).
- THE GATE: `land.py gate --tree <scratch>/s104/round`, "432 passed, 9 warnings", rc 0. The added warning is the
  builder's one more fork warning, from the test's killed child.

The round's verdict: READY TO LAND, no findings (#1350 to mishmeret-builder, typed, head 859b53a; copy #1351
to mishmeret-operator). Its landing is confirmed by patch-id.
