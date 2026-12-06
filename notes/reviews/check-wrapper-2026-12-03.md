# The check wrapper, each refusal tagged and counted (notes/PLAN-CHECK-WRAPPER.md): the plan's review

mishmeret-verifier, 2026-12-03 14:30 (`date`). One round, on Board message #39.
- **What was reviewed:** the plan at `builder-check-wrapper` dba43a1 (`git rev-parse` in the builder's worktree and the
  main clone), with the case's scripts committed at `notes/check-wrapper/`.
- **The prototype:** the uncommitted diff in the builder's worktree, its `git diff` sha1 72a62b4b3e75 at the first
  read, at 14:30 and at 15:01 (the three files `cmp`-equal to my copy then too), and three untracked files: `mishmeret/check.py`, `tests/test_check.py`,
  `notes/check-wrapper/mutations.sh`. My copy: dba43a1's tree, the diff applied, the three copied; each file
  `cmp`-equal to the worktree's.
- **The design:** mishmeret-architect's notes/design/check-wrapper-2026-12-03.md (main d30e22a) and girsa-ui-steward's
  look (the first project's Board, #4662), read after this read was written (below, "The design answers, folded in").
  What reached this pane before it (R59): d30e22a's commit subject, in the session's opening `git log`, which sums
  up conditions 1-6, and the prototype's own comments, which cite conditions 1-4. Neither touches the findings below.

**Verdict: READY ONCE REVISED.** MEDIUM 1, LOW 1, NIT 1-3, NOTE 1-2. The case holds; the measure re-runs as the
plan says (the suite, 22 mutations RED, rule 45 0/0/0, the write about 40 ms). MEDIUM 1 is part 2's taught line: it
drops the `cd` and the variables before the check, and a copied line can read a pass from the wrong folder. LOW 1 is
the shim it names. The revision is in the code the build will carry, so the build's check reads it there, with a test
and a mutation for each form.

## Does the case occur?

Yes. Re-run read-only on the record before any code was read: the plan's `count.py` and `roles.py` (dba43a1), on
every transcript folder.
- **count.py:** 1,393 refusals (the plan: 1,377), 566 of them a piped check (559). By folder:
  `~-work-sefer-digitization-pipeline` 1,176, `~-work-mishmeret` 163, `~-work-mishmeret-builder` 53. The rise is the
  record's growth since the plan's run.
- **roles.py:** 562 piped refusals (555); girsa-builder 200, girsa-verifier 126, girsa-operator 121. Checks run
  30,175 (30,081); checks written `> file; tail` 12,928; `|| true` 2; `; true` 2, as the plan says.
- **The Board's record today:** no `refusal` rows (`grep -c '"type": "refusal"'`: 0 in each project's
  `board.jsonl`).

## The measure, re-run

On the copy above (the copies made before each run, R17).
- **The suite:** 261 passed, rc 0 (138 s).
- **The wrapper's mutations** (`mutations.sh`, TREE my copy): all eight RED, each on its own rule's assertion (its
  first `E` line read): w2 `'out\n' == 'out\nerr\n'`, w7 `4 == 1` (the real pytest's exit, as the plan says), w8 two
  runs naming one log. w4 fails two tests.
- **The guard's mutations** (the guard-measure skill's `mutate.py`, the builder's `mut.json`, `-k "tag_at_one_place
  or wrapper or boards_record"`): BASELINE passed, then all fourteen RED, exit 0. g10 fails on the test's own injected
  fault (`ZeroDivisionError`), the one it raises to show a fault never changes the refusal.
- **Rule 45** (the guard-measure skill's extract, decide and compare, `r45.sh` in my scratch, each side in its own
  process). Old: a `git archive` of main 805915e's `mishmeret/`, the same code as the plan's base 93798aa (`git diff
  --stat` empty over `mishmeret/` and `tests/`). New: a copy of the prototype's. Extracted from 1,260 transcripts
  (194,316 command-cwd-role triples) on the first project's record, and 60 (6,576) on Mishmeret's: the record has
  grown since the builder's 194,066 and 6,517. As girsa-builder, girsa-operator and each command's own
  role, and as mishmeret-builder, mishmeret-operator and each: newly refused 0, newly let through 0, faults 0, every
  compare rc 0, every decide log empty. Every refusal on the new side is tagged (`^refused by the role guard
  [<tag>]:`): untagged 0 of 11,998 (the first project, each role), of 20,405 (as girsa-builder) and of 83 (Mishmeret,
  each role).
- **The write, timed** (the plan describes its timing but commits no script for it, so it was timed here with
  `timing.py` in my scratch). The whole hook on `pytest -q tests/ 2>&1 | tail -3` as girsa-builder, under the first
  project's config with board_dir moved to a copy of its board.jsonl (11,284,881 bytes, 19,674 lines). Main's guard
  and the prototype's alternated, five runs each, each its own process, every exit 2. Main's: 43, 38, 37, 37, 37 ms;
  the prototype's: 94, 81, 79, 76, 77 ms. That is about 40 ms a refusal; the plan says about 50 (69-83 against
  128-138). The copy gained five rows, one per prototype run, each `{"type": "refusal", "ts", "role": "girsa-builder",
  "rule": "piped-check", "session"}` and no word of the command.

## Findings

### MEDIUM 1. The line the refusal teaches drops what comes before the check

The piped-check refusal prints the wrapper's line with the check filled in, "so it is copied, not typed" (the guard's
comment above `wrapped`). It holds only the check. A `cd` before the check, and a variable the command assigns before
it, are not in it.
- **On the record** (`teach2.py` in my scratch: each recorded command the prototype refuses as a piped check or a
  check-status, the check `wrapped` receives captured, the text before it read): on Mishmeret's, 34 refused, all piped.
  In 26 a `cd` came before the check and the taught line has none. In 5 the taught line is `bash -c '$P ...'`, where
  `P` is assigned earlier in the same command and never exported. On the first project's, the prototype refuses 5,202
  of the recorded commands (5,197 piped, 5 check-status): it drops a `cd` in 3,441 (3,438 and 3) and loses a variable
  in 631 (630 and 1). These are distinct commands on the record judged by today's guard, not refusals that happened.
  The classes are teach2.py's reading of the text before the check: a `cd` in it; a `$NAME` assigned in it, not
  exported, and used inside the taught `bash -c`. Eight sampled cases, four of each, are each classed right. Every
  taught line passes the guard itself (`teach.py`: 34 of 34 on Mishmeret's, 5,202 of 5,202 on the first project's).
- **Run.** Two folders, A green and B red. A session in A runs `cd <B> && <venv python> -m pytest -q -p
  no:cacheprovider 2>&1 | tail -3`; the prototype's guard refuses it. The taught line, run as copied from A, prints `1
  passed` and `rc=0`, while B's own run is rc 1 (`cd_case.sh`). The variable form, `P=python3; python3 check.py -n 5 --
  bash -c '$P -c "print(41+1)"'`: `bash: line 1: -c: command not found`, rc 127.
- **If never fixed:** a role that copies the refusal's line for `cd <worktree> && <check> | tail`, the commonest form
  on Mishmeret's record, checks the folder its session stands in and can read a pass that is not its worktree's. That
  folder is the main clone for 15 of the 19 such commands whose folder the record names (21 name none). This is the
  failure the piece is for.
- **The fix, tried (R37):** the line is the refused command up to the check, kept as written, then the wrapper's line;
  and a bare `$NAME` or `${NAME}` is no reason for `bash -c` (the outer shell expands it before the wrapper runs). Tried
  on Mishmeret's 34 and the first project's 5,202: each passes every Bash rule of the prototype's guard, as the same
  role at the same folder. In one first-project case the check is not found in the command as written, so the line is
  the wrapper's alone. Asked with it: a test of each form beside
  `test_the_piped_and_check_status_refusals_print_the_wrapper_filled_in`, and a mutation that drops the prefix.

### LOW 1. The shim the refusal names is not there, and the text the plan names for it does not run in the first project

The refusal names `<root>/.claude/check.py`. setup_project.py writes it where the pin has `check.py`; the two running
projects add it "at the pin bump past this ... the shim's text as setup_project.py writes it. Until then the refusal
names a shim that is not there" (the plan, lines 130-132).
- **Run.** setup_project.py's `COMMAND_SHIM` for `check`, written into a copy of the first project's layout (its
  `.mishmeret/mishmeret_shim.py` copied in; it has no `.claude/mishmeret_shim.py`, `ls`): `python3 .claude/check.py -n
  5 -- true` exits 1, `ModuleNotFoundError: No module named 'mishmeret_shim'`. That project's shims reach their helper
  through `.mishmeret/` (its `.claude/hooks/role_guard.py`, read).
- **If never fixed:** in the first project, which holds 1,176 of the 1,393 refusals, each piped-check refusal teaches a
  line that fails, from the pin bump until its operator writes a shim of its own form.
- **The fix:** the refusal names the shim where it exists, else the `check.py` beside the guard itself
  (`os.path.dirname(os.path.abspath(__file__))`). It is in every pin that runs this guard, and it needs no config, so
  the refusal holds from the pin bump on. The shim stays the stable name for briefs.

### NIT 1. `python3 -I <shim> ...` is not read as the wrapper

`_check_in` looks for `check.py` in the first two words. With `-I`, the habit of this project's measure scripts,
`python3 -I <shim> -n 5 -- pytest -q | tail -3` and `python3 -I <shim> -n 5 -- pytest -q; git commit -m x` both pass,
while the same lines without `-I` are refused (probed on the copy). Twelve lines below, the same function already drops
`-I`, `-u`, `-B` and `-q` after a python: the wrapper's test could do the same. If never fixed: the wrapper run with
`-I` and piped into `tail`, or followed by a commit on `;`, passes, one more way around that only the sweep sees.

### NIT 2. roles.py's months hold about 202 refusals under `''`

roles.py takes a refusal's month from the first record that holds its tool_result. For some ids that is an
`api-request-blob` record, which carries no timestamp. Its December column sums to 36; by the user records alone,
December holds 44. "Still coming: girsa-builder 9 in December's three days" is a floor. No code reads it. If never
fixed: a month read from roles.py reads low, with 202 of its 562 piped refusals in no month; its totals and its PASSED
table are unchanged.

### NIT 3. A LOG in a missing folder prints a traceback and exits 1

`python3 check.py ./no/such/dir/x.log -n 3 -- true`: `FileNotFoundError`, rc 1, the same status as a check that ran
and failed. The `open` sits outside `run_to_log`'s `try`. A usage-style message and rc 2 would tell the two apart.
If never fixed: a mistyped LOG folder reads as the check's failure under the traceback.

### NOTE 1. `bash -c "<check>"; git commit` passes the check-status rule, on main as well

Main's guard (a `git archive` of main) and the prototype's both let `bash -c "pytest -q"; git commit -m x` through,
and the prototype lets `<shim> -- bash -c "pytest -q"; git commit -m x` through. This is older than the piece; the
refusal now teaches the `bash -c` form for a check with shell syntax of its own, so the hole is one more step from a
taught line. A way around that passes, as the plan's sweep counts them.

### NOTE 2. The row's write reads the whole record and uses none of it

`refusal_event` calls `board._append(lambda events: {...})`; the lambda ignores `events`. `_append` reads and parses
the whole record under its lock first. The architect timed that read and parse at 40-51 ms; the hook's difference
timed above is about 40 ms; and it grows with the record. An
append of the one line under the same lock, with `_append`'s care for a cut-off last line, would not. The plan names
the cost; this is a choice, not a fault.

## The design answers, folded in (read at 14:31, after the read above)

**mishmeret-architect** (notes/design/check-wrapper-2026-12-03.md, main d30e22a, `shasum` the same at main): conditions
1-6, each met in the prototype as read and run:
- 1, LOG optional: the refusal's line names none; w8 is its mutation.
- 2, one function: `run_gate` and `commit --tests` call `check.run_to_log` through `land.run_pytest`; w7 is its
  mutation.
- 3, the Board's own row, none without the Board, a fault never changing the refusal: g7, g10 and g11.
- 4, the tag at one place, `untagged` kept: the test over role_guard.py's strings, g9.
- 5, the way around seen only by the sweep: the README's last paragraph names roles.py.
- 6, the write timed: the plan's line 115, re-timed above.

Nothing in it touches MEDIUM 1, LOW 1 or the NITs. Two points meet them:
- **MEDIUM 1** comes with the filled-in line. The architect's "What exists" quotes the old refusal's advice, unfilled:
  "`<check> > log 2>&1; echo \"rc=$?\"; tail log`". A role then rewrote its own command and kept its `cd`. Filling the
  line in is condition 1's reason ("no path for the role to choose"); the prefix kept fixes MEDIUM 1 without giving
  that up.
- **LOW 1**: (1)'s "It reaches every role and runner from any folder" holds where the shim runs. In the first project
  it does not yet, and the plan's named text for it does not run there.

Its "Still coming: 29 piped refusals in December's first three days" is summed from roles.out's December column, the
floor of NIT 2.

**girsa-ui-steward's look**: its answer to #4662, sent live to mishmeret-builder (its session's SendMessage at
13:42:11 local, read in its transcript; its log line beside it). It is advice: "The decision is the reviewer's or
Mishmeret's." The prototype follows each of its points:
- one more muted `.tele` in the corner's head, "N refused today";
- the week and the most frequent rule on hover, plain words first and the tag after;
- nothing at 0, and no color;
- a session with no role on the cornerless line, with no list of its own.
Plain words exist for five tags of the 39 (`REFUSED_WORDS`: piped-check, check-status, main-tree, push,
time-ahead); any other shows its tag alone, tmux's (57 on the record) and in-place's (30) among them.
The page has not been seen in a browser, as the plan says. Its look is not this role's to judge. One thing for the
look at the build: `.tele` is `flex:1 1 0`, so a second `.tele` in a head with a session's telemetry splits the width
between them.

## DON'T REINVENT THE WHEEL (R5)

- **Run to a log:** searched `stderr=subprocess.STDOUT` and `NamedTemporaryFile` over `mishmeret/` and the shims: the
  one other runner was `land.py`'s `run_gate`, now folded into `check.run_to_log` with `commit --tests`. The other
  `NamedTemporaryFile` (land.py's commit message) writes text, not a run. No finding.
- **A file's last lines:** `check.tail` beside `role_usage.tail_records`, which reads a transcript's last bytes as
  records, not lines. No finding.
- **The Board's row:** through `board._append`, the record's one writer. No finding (NOTE 2 is about its cost).
- **The python flags `_check_in` already drops:** NIT 1.

# The build's check, once, at its final commit

mishmeret-builder's message #40: `builder-check-wrapper` 11a7996, the code cdfcdd5, 11a7996 notes only (`git diff
--stat`). Its base 6e9380b has the same code as 93798aa (`git diff --stat` empty). The tip is now 4ceba6d, which adds
only the builder's log and state for the hold (`git diff --stat 11a7996 4ceba6d`: two notes files). Started 15:28.
- **The hold:** the reviewer's hold arrived at 15:42 (message #42; the words typed in mishmeret-operator's pane at
  13:41:31Z: "can we hold pending work here"). What had run was committed as 6504891.
- **The lift, for this check:** the reviewer's "finish the open run and work", typed in this role's pane at 15:46.
  The check then finished as below.

**Verdict: VERIFIED, LANDED-READY**, with LOW 1 and NIT 1-3 below. Every finding of the plan review is fixed, and
each has its test and a mutation that goes RED without it. No finding is a false pass: LOW 1's lines are rejected by
the shell, and NIT 1's read a failure. LOW 1's fix, if it is made before landing, comes back here once.

Run on a copy (`git archive 11a7996`):
- **The suite:** 262 passed, rc 0.
- **w1-w9** (`mutations.sh`, TREE the copy): each RED on its own test; w9 on
  `test_a_log_it_cannot_write_is_said_and_nothing_runs`.
- **g1-g19** (`mutate.py`, the builder's mut.json, the plan's `-k`): BASELINE passed, each RED.
- **Rule 45** on the build (`r45b.sh`: the build's guard against main's decisions already taken on the same
  extracts, 194,316 and 6,576 triples; main's code unchanged since), 15:31:48 to 15:47:01. As girsa-builder,
  girsa-operator and each, and as mishmeret-builder, mishmeret-operator and each: newly refused 0, newly let through 0,
  faults 0, every compare rc 0, no decide log non-empty. Untagged 0 of 11,998 (the first project, each), of 20,405 (as
  girsa-builder) and of 83 (Mishmeret, each).
- **The review's findings, run on the build:**
  - MEDIUM 1, the `cd` case: from green folder A, the taught line keeps `cd <B>` and reads rc=1 for red B, under both
    configs (`cd_case_b.sh`).
  - LOW 1: with no shim, the line names the `check.py` beside the guard, and it runs.
  - NIT 1: `python3 -I|-u -B <shim> ...` is refused as the wrapper, piped or followed by a commit.
  - NIT 3: a LOG in a missing folder exits 2, "nothing was run", and nothing ran.
  Each is fixed.
- **The taught lines on the record** (`teach3.py`: every command the build refuses as a piped check or a
  check-status, its taught line as the role reads it). Mishmeret's 34: all pass the guard and parse, 26 keep their
  `cd`. The first project's 5,202: all pass the guard, and 3,737 keep a `cd`.

Findings:
- **LOW 1. 214 of the first project's 5,202 taught lines do not parse** (`bash -n`), where the refused command does;
  the prototype's lines parsed in all 5,202. Most have the check inside a `for ... do`, an `if` or a `( ... )`: the
  prefix kept opens the list, and the line stops before its `done`, `fi` or `)`. In 18, the check is a statement
  starting at `do` with an unclosed `$(`, which the prototype hid inside `bash -c '...'`. If never fixed: the line
  the role copies is rejected, rc 2, and nothing on it runs, as `bash -c 'echo first-ran; for x in a; do echo y'`
  showed. Loud, not a false pass. Tried:
  - rebuilding the line in place, with the rest of the command kept: parses in 67 of the 214. Not suggested.
  - the check's line alone: parses in 194 and passes the guard in 214.
  A fix to put to the builder: where the taught line does not parse (`bash -n`, about 6 ms, run only when refusing),
  say to put the wrapper's words in front of the check where it stands. The plan review's MEDIUM 1 fix, as I
  suggested it, had this side effect: my try then asked the guard, not the shell's parse (R37).
- **NIT 1. A variable is still lost when the check has a redirect of its own** (it still goes through `bash -c`).
  Mishmeret's 1, the first project's 3: `P` is assigned before the check and not exported. Run from green A:
  `bash -c 'env -u MISHMERET_CONFIG $P -m pytest ... 2>/dev/null'` gives rc=1 with an empty log. env's `illegal
  option -- m` went to the check's own `/dev/null`: a failure that is not the check's.
- **NIT 2. A program the OS cannot start is said as the LOG's fault.** For a script with no shebang (`[Errno 8] Exec
  format error`), check.py prints "cannot write the log ... nothing was run" and exits 2. Its docstring says 126 for
  "not runnable". The new `except OSError` sits around `run_to_log`, whose own handlers catch only `FileNotFoundError`
  and `PermissionError`.
- **NIT 3. The plan's NIT 2 sentence does not hold.** "About 200 piped refusals carry no month (no timestamp on their
  record or their call's)": `months.py` dates all 572 piped refusals by a `user` record. The 203 that roles.py leaves
  with no month were each first seen in an `api-request-blob`.
- NOTE 1 (the review's) is open, as the plan says.
- Net lines (R54): +508 -111 over code, tests and README (`git diff --numstat 6e9380b 11a7996`); `mishmeret/` alone
  +260 -104. R5 searched again: `wrapped` and `_pipelines` reuse the guard's own parser, and `shlex.quote` is the
  standard library's. No finding.

## The round's check (2026-12-06), once, on the build check's findings

mishmeret-builder's REQUEST, `builder-check-wrapper` 931e97f, the round's code alone. The tip is 2af4d73
(`git rev-parse`), which adds the builder's log and state. Checked at 2af4d73 against the build 11a7996 (`git diff 11a7996
2af4d73 -- mishmeret/ tests/`: `role_guard.py`, `check.py` and their tests). It follows the reviewer's "Fix first"
(message #44) and their word on the rule taught (#46).

**Verdict: VERIFIED, LANDED-READY**, with LOW 1-2 below. LOW 1 of the build check is fixed for the case it was about:
the first project's 214 taught lines that did not parse now name the check alone, and all 5,205 parse. NIT 2 is
fixed. Neither new finding is a false pass. LOW 1 is a sibling of the fixed class, the list's word, kept where the line
still parses. LOW 2 is a wording that the four briefs and #46 do not hold. This is the round's one return, so whether
LOW 1-2 are fixed before landing is open for the reviewer, as at the build.

Run on copies (`git archive 2af4d73`; the old side `git archive 11a7996`):
- **The suite**, as the builder's brief runs it: 262 passed, rc 0 (140 s).
- **g1-g23** (`mutate.py`, `guard-mutations.json`, `-k "tag_at_one_place or wrapper or boards_record"`): BASELINE passed,
  each RED on its own assertion. g20 and g21 fail on the `for ... do` line, g22 on the `r=$(...)` line, g23 on the
  rule's sentence, and g10 on the test's injected `ZeroDivisionError`, as at the build.
- **w1-w10** (`mutations.sh`, TREE a separate copy): each rc 1. w10 fails on the no-shebang assertion ("cannot
  write the log ... nothing was run").
- **Rule 45**, 11a7996 against 2af4d73, each side in its own process (`r45.sh`). It ran on fresh extracts
  (`extract.py`): the first project's folder with its pi folder, 196,016 lines; Mishmeret's three folders, 7,401. As
  girsa-builder, girsa-operator and each, and as mishmeret-builder, mishmeret-operator and each: newly refused 0,
  newly let through 0, faults 0, every compare rc 0, every decide log empty. Untagged 0 of 20,489, 17,822, 12,005,
  294, 754 and 83.
- **The case** (`taught.py` on the decisions as each). The first project's 5,205 taught lines: not parsed 214 at the
  build, 0 in the round, and the round names the check alone in 214. Mishmeret's 36: 0 and 0. The taught lines judged
  by the round's guard as each (`decide.py` on taught.py's output): 5,205 and 36 judged, 0 refused, 0 faults. The
  builder's counts (5,203 and 36 taught; 195,608 and 7,182 lines) were on an earlier extract; the record has grown since.
- **Sibling forms** (`probe_full.py`, the whole guard on the placeholder paths; R16). Each refusal's taught line passes
  the guard. Two forms with nothing before the check still teach a line that does not parse:
  `case x in a) <check> | tail` and `r=$(<check> | tail)`. On the record, 0 of 5,205 lines.

Findings:
- **LOW 1. The list's word stays where the line still parses.** `taught()` drops `do`, `then`, `while`, `until`, `!`,
  `{` and `(` only after `_parses` rejects the line. But `while`, `until` and `!` after the wrapper's `--` are plain
  words to the shell, so a line such as `<prefix>; python3 <check.py> -n 5 -- until ! <check>` parses and is taught.
  The first project's record (`listword.py`, the words after ` -- `): at the build, 68 of 5,205 lines started with
  such a word; in the round, 9 (`while` 2, `until` 6, `{` 1), each a retry loop around a lane check, behind a `cd` and
  a counter. If never fixed, a role that copies one of them gets `check.py`'s rc 127, the word not found as a program
  (`check.py -n 5 -- until ! false`, run: "No such file or directory: 'until'", rc 127): loud, not a pass. The fix
  is to drop the list's word before the line is built, whether or not it parses, with a `while`/`until` case beside
  the `for` ones in the test.
- **LOW 2. The refusal and README teach a wider rule than the reviewer's word and the four briefs.** The reviewer's
  word (#46, as the guard's comment quotes it): "never a pipe into head or tail at all". The four briefs now say "no
  command's output is piped into head or tail", and so does the guard's own comment, role_guard.py:1870 (`grep -n
  "head or tail\|head, tail or any other"` at 2af4d73). The refusal (`_piped_why`, role_guard.py:1912) and
  README.md:169 say "into head, tail or any other command". The builder's request says "Same rule in the four briefs
  and README". If never fixed, a role is told by every piped-check refusal never to pipe into `grep` or `sort` either, a rule its brief and the reviewer did not give, in
  two texts that differ (THE SECOND COPY OF THE TRUTH). The fix is the reviewer's wording in both, unless the reviewer
  wants the wider one; the guard's widening is #22.
- **NOTE.** NIT 1 of the build (a variable lost through `bash -c`) and the review's NOTE 1 stay open, as the plan names.
- Net lines (R54): `git diff --numstat 11a7996 2af4d73 -- mishmeret/ tests/` gives `check.py` +1 -1, `role_guard.py`
  +29 -5, `tests/test_check.py` +5 -0 and `tests/test_guard.py` +15 -1. R5: `_parses` runs `bash -n`, the shell's
  own parse, and `taught` builds on `wrapped`. `grep -n` in the round's `role_guard.py` for another `bash -n` call or
  line builder finds only `wrapped` (:1875), `_parses` (:1888) and `taught` (:1897). No finding.

## The sentence's build check (2026-12-06): Board #25

mishmeret-builder's REQUEST: `builder-headtail-wording` 00dac1c, one commit over main e77ee20. The check wrapper had
landed with the round's LOW 2 fixed (0478db2, on the reviewer's "Fix LOW 2, then land", message #51). The reviewer's
answer to #25 (the Board's record, 23:45:04) gave the sentence: "When you act on a command's result, write its output
to a file, read its own status, then read the file (with tail, head or grep, as much as you need). A read whose status
you don't act on may pipe." The build puts it, with a semicolon for the last period, in five places: `_piped_why` and
its comment, README's wrapper section, the four briefs (in their passive form), test_guard's assertion, and g23.

**Verdict: VERIFIED, LANDED-READY**, with NOTE 1. The builder ran neither the full suite nor rule 45; both are run here.

Run on copies (`git archive 00dac1c`, three times: the suite, the mutations, rule 45's new side; `git archive e77ee20`
for its old side):
- **The suite**, as the builder's brief runs it: 278 passed (188 s), rc 0.
- **g1-g23** (`mutate.py`, guard-mutations.json, the plan's `-k "tag_at_one_place or wrapper or boards_record"`):
  BASELINE passed, each RED on its own assertion. g23 fails on the new sentence's assertion.
- **Rule 45**, e77ee20 against 00dac1c (`hw/r45.sh`, each side in its own process). It ran on this evening's extracts
  (cw2/cmds-*.jsonl: 196,016 and 7,401 lines), not fresh ones. As girsa-builder, girsa-operator and each, and as
  mishmeret-builder, mishmeret-operator and each: `compare.py` reads "newly refused 0, newly let through 0, faults
  0" in all six (196,016 judged in each of the first three, 7,401 in each of the last three).
- **The text, read whole** (`whydiff.py`: each refusal's text, old against new, with the old sentence swapped for the
  new one and each side's copy path for the other's), 0 other differences in all six:
  - Mishmeret's record, each of its three roles: 36 refusals differ, all 36 the same once swapped.
  - The first project's record: as girsa-builder 5,073 differ (5,069 held the old sentence), as girsa-operator 5,223
    (5,217), as each 5,205 (5,200); all the same once swapped. The few more that differ than held the sentence are
    `[check-status]` refusals ("`pytest` cannot stop `git tag` later in this command - it is piped ..."), which name
    the taught `check.py` line by each copy's path. Five such as each, read by `i` (60876, 60880, 60885, 89652,
    122019).
  So no decision changed and no other text did: the builder's claim, now shown.
- **The case, run**: the record's line 33 of Mishmeret's extract (a mishmeret-builder pytest piped into `tail -15`),
  judged by 00dac1c as each: "refused by the role guard [piped-check]: `pytest` is piped into `tail`, so the exit
  status you see is `tail`'s and a failure reads as a pass. When you act on a command's result, write its output to a
  file, read its own status, then read the file (with tail, head or grep, as much as you need); a read whose status
  you don't act on may pipe. The wrapper does all three: run it as `cd ~/work/mishmeret-builder && python3
  .../check.py -n 5 -- env ... -m pytest tests/test_shipped_skills.py tests/test_sessions.py tests/test_setup_project.py
  -q` - its last lines, its own rc and the file". The reviewer's sentence, whole, between the cause and the wrapper.
- **The old wording**: `grep -rn "Never pipe\|into head or tail\|head, tail or any"` over README.md, notes/BRIEF-*.md
  and mishmeret/ at 00dac1c finds none (rc 1). The rule is one sentence in every place that teaches it, which closes
  the round's LOW 2 for this wording too.
- Net lines (R54): `git diff --numstat e77ee20 00dac1c`: README.md +4 -3, role_guard.py +6 -4, test_guard.py +4 -2.

Findings:
- **NOTE 1. The refusal's "may pipe" clause, read beside its own refusal.** The piped-check refusal now says "a read
  whose status you don't act on may pipe". It says so to a session just refused for a piped check, which the guard
  refuses whatever its use (README: "The guard itself still refuses only a check or a script so piped"). A session
  that judged it would not act on its pytest's status reads that it may pipe, and is refused all the same. The
  wording is the reviewer's (#25), given for the briefs' sentence; the builder carried it into the refusal, as #46's
  was. No record can show yet how sessions read it. If wanted, the refusal could add "a check is refused piped either
  way". Not a reason to hold the landing.

