# A shipped check wrapper, the piped-check refusal naming it, and each refusal counted per role

The first project's request (Girsa/girsa-operator, Mishmeret's message #25, on its reviewer's "go on check output
change"); ordered by Mishmeret's reviewer, all three parts, after mishmeret-review (Board #15 A, relayed as message #30).
Its reviewer's words, quoted there: "the guards are a fail-safe we should avoid triggering them in the 1st pl, not
effic. how do we convince all roles to stop doing that? even they will figure a way around the guard if we let them".

THE PROTOTYPE'S RUN OF RULE 45 (the guard-measure skill, 2026-12-03): main's guard against the prototype's on every
command on the record - the first project's 194,066 (command, cwd, role) lines, Mishmeret's 6,517 - as a builder, as
the operator and as the role that ran each: newly refused 0, newly let through 0, faults 0, in all six. Every refusal
of the new side carries a tag (untagged 0 of 20,388, 17,721, 11,996, 235, 698 and 83). The wrapper's reading moves no
decision on the record: no command there runs a program named exactly `check.py` (599 name another script ending so,
`look_only_check.py` and the like, which the guard does not read as the wrapper).

THE REVIEW (mishmeret-verifier, notes/reviews/check-wrapper-2026-12-03.md, main 5a97bb9): READY ONCE REVISED.
Revised, each in the prototype, its test and its mutation:
- MEDIUM 1: the taught line keeps what stands before the check as written (a `cd`, a variable), then the wrapper's
  line; a `$NAME`, `$(...)` or backquote is no reason for `bash -c` (the shell expands them first). Run: from a green
  folder, the line taught for `cd <a red folder> && pytest ... | tail -3` reads rc=1. Every piped-check and check-status
  refusal on the record, its taught line (notes/check-wrapper/taught.py, then decide.py `each`) judged as the same
  role at the same folder by the new guard: passes 5,200 of
  5,200 (first project) and 34 of 34 (Mishmeret); 2,691 of them keep a `cd`, 995 start with a variable. Rule 45 again:
  0 / 0 / 0 in all six. Mutations g15 (the prefix dropped), g16 and g19 (not passed, each refusal) RED.
- LOW 1: the wrapper named is the project's `.claude/check.py` where it is, else the `check.py` beside the guard (in
  every pin that runs it, no config). g17 RED.
- NIT 1: `python3 -I|-u|-B|-q <...>/check.py -- <check>` is read as the wrapper. g18 RED.
- NIT 3: a LOG that cannot be written is said, nothing runs, exit 2 (not a check's 1). w9 RED.
- NIT 2: taken as a floor - about 200 piped refusals carry no month in roles.py (first seen in an api-request-blob
  record; a `user` record dates all of them, mishmeret-verifier's NIT 3 on the build); "girsa-builder 9 in December"
  is at least 9. roles.py unchanged.

THE BUILD'S CHECK (#40; review's last part, main 2bba018): VERIFIED, LANDED-READY at 11a7996, LOW 1 and NIT 1-3,
under the reviewer's hold (#41). LOW 1: 214 of 5,202 taught lines do not parse (`bash -n`) - the check inside a
`for`/`if`/`( )`, the kept prefix opening a list the line never closes; loud (rc 2, nothing runs), not a false pass.
Suggested: where the line does not parse, say to put the wrapper's words before the check where it stands. NIT 1: a
variable still lost when the check has a redirect of its own (`bash -c`): 1 and 3 on the record. NIT 2: an
exec-format error (a script with no shebang) reads "cannot write the log", exit 2 - the `except OSError` also catches
the command's start. NIT 3: this plan's NIT 2 sentence, corrected above. Open for the reviewer: fix LOW 1 (and the
NITs) before landing, back to the verifier once, or land as is.
- NOTE 1 (`bash -c "pytest -q"; git commit` passes check-status; older than this piece): left open, named below.

THE ROUND (the reviewer's "Fix first", message #44; their word on the rule, #46; 2026-12-06), back to the verifier once:
- LOW 1: `taught()` reads the line with `bash -n` (only when refusing). Where it does not parse, the refusal names the
  check alone as the wrapper's line, "put where the check stands in the command", the list's word before it (`do`,
  `then`, `(` ...) dropped, and the check's name where the check alone does not parse either. On the record as each
  role, the build 11a7996 against this round: taught lines 5,203 and 36; not parsed by `bash -n` 214 and 0 at the
  build, 0 and 0 now, 214 and 0 of them the check alone; every taught line passes the new guard (0 refused, 0 faults).
- #46: the piped-check refusal teaches a rule with no judgment in it - "Never pipe a command's output into head, tail
  or any other command: write it to a file, read the command's own status, then read the file. The wrapper does all
  three"; `set -o pipefail` and `PIPESTATUS` are no longer taught (the guard still takes them). The same rule in the
  four briefs' kept rules and README. The guard itself unchanged: widening it to every pipe into head or tail would
  newly refuse 77,082 of 195,608 commands on the first project's record and 2,528 of 7,182 on Mishmeret's, by any role
  (a count of the let-through commands with head or tail after a `|` in a pipeline; scratch headtail.py). Put to the
  reviewer on the Board, not built.
- NIT 2: a program the OS cannot start reads 126 in the log, not "cannot write the log" (`except OSError` in
  `run_to_log`). NIT 1 (a variable lost through `bash -c`, 1 and 3 on the record) and NIT 3 (corrected above) as named.
- Measured: rule 45, the build against this round, as each role: newly refused 0, newly let through 0, faults 0 on
  195,608 and 7,182 lines; g1-g23 RED (g2, g12, g19 rewritten for the new text; g20 the parse unread, g21 the list's
  word kept, g22 no name fallback, g23 the rule's sentence dropped); w1-w10 RED (w10: the start's fault read as the
  log's). The suite 262 passed.

THE ROUND'S CHECK (mishmeret-verifier, 30d517e): VERIFIED, LANDED-READY, LOW 1-2. The reviewer's answers (relayed by
mishmeret-operator, message #51, 2026-12-06): "Fix LOW 2, then land", without another round - the rule is one sentence
everywhere, "head or tail", as #46 and the briefs say (the refusal, README, the test and g23 changed); LOW 1, 9 of
5,205 taught lines whose `while`, `until` or `{` stays after `--` (exit 127, loud), a known limit, named in README;
"Yes, land the briefs" - the three other roles' briefs land on that word.

THE SENTENCE, AFTER THE LANDING (Board #22: "keep the guard as is", with a question back - head and tail keep a large
output out of context; Board #25, the reviewer's answer): "always use a file" is one extra step for the roughly two in
five commands that pipe today, nearly all reads whose status does not matter, and guidance the guard does not enforce is
broken quietly. So the rule is tied to how a result is used, not to the kind of command: "When you act on a command's
result, write its output to a file, read its own status, then read the file (with tail, head or grep, as much as you
need). A read whose status you don't act on may pipe." Changed: the piped-check refusal and its comment, README, the
four briefs (on the reviewer's words), test_guard's sentence and g23. The guard unchanged: rule 45 not run (no
decision can change; only a refusal's text did).
- NOTE 2: the cost, as named. The page: the refused span is `flex:none`, beside the telemetry, not sharing its width.

## The case

Measured 2026-12-03 on every Claude Code transcript of both projects' folders (`~/.claude/projects`: the first
project's main clone, Mishmeret's main clone, this worktree), read-only, by `notes/check-wrapper/count.py` and
`roles.py`, their output beside them (`count.out`, `roles.out`). Each tool call is counted once by its id (a resumed
session copies earlier lines into its new transcript); a role is the transcript's `agentSetting`, else `agentName`.
- 1,377 refusals by the role guard; the piped check is the largest kind, 559 by the refusal's text (`is piped
  into`), ahead of the main tree (247) and a time ahead of the clock (169). (count.py reads subagents' transcripts
  too; roles.py, below, does not: 555.)
- 555 piped-check refusals by role: girsa-builder 200, girsa-verifier 126, girsa-operator 120, girsa-ui-steward 41,
  girsa-architect 23, mishmeret-builder 21, girsa-demo-operator 14, mishmeret-verifier 4, girsa-verifier-2 3,
  girsa-builder-mishmeret 2, mishmeret-operator 1. Still coming: girsa-builder 9 in December's three days. Each is a
  turn spent and the command typed again.
- The fix is known and used: of 30,081 commands running a check, 12,887 sent its output to a file (`> F 2>&1`).
- The forms the request names as next, after a check and not refused: `|| true` 2, `; true` 2, on the whole record.
  `| cat`, `| head` and `2>&1 | grep` are refused today as a pipe.
- Today the guard keeps no record of a refusal: each is in its session's transcript alone, read by no report.

## Files

- `mishmeret/check.py` (new): `check.py [LOG] [-n N] -- COMMAND...` runs COMMAND with stdout and stderr to LOG (a new
  temporary file when absent), prints LOG's last N lines (20), `rc=<its status>` and LOG's path, and exits with that
  status. No shell: a pipeline is `-- bash -c '...'`. Its `run_to_log` is the one function that runs a command to a
  log: `land.py`'s gate and `commit --tests` call it (`land.run_pytest`), each printing its own.
- Its shim in each project, `.claude/check.py` (setup_project.py's list of shims).
- `mishmeret/role_guard.py`: every refusal's text carries its rule's tag at one place, `refused by the role guard
  [<tag>]: ...`, written at its site; the piped-check and check-status refusals name the wrapper with the refused
  check filled in, `python3 <root>/.claude/check.py -n 5 -- <the check>`; `_check_in` reads `check.py ... -- <check>`
  as the check it runs (a commit after it on `;` is refused as before); at `check()`'s exit, where the config has the
  Board part, a refusal row through `board._append`.
- `mishmeret/board.py`: the row type `refusal` (time, role or null, tag, session id; no word of the command);
  `board_server.py`: a count per role (the page's look girsa-ui-steward's).
- Tests: `tests/test_check.py` (new), `tests/test_guard.py`, `tests/test_board.py`, `tests/test_setup_project.py`.
- `README.md`: the wrapper; the record of refusals. `LESSONS.md` unchanged.

## The design (mishmeret-architect's notes/design/check-wrapper-2026-12-03.md, main d30e22a, folded in)

Conditions 1-6, all taken:
1. LOG optional, a new temporary file when absent, its path printed; the refusal's filled-in line names no LOG, so two
   checks never share one. (My (a), the shim, agreed: a PATH entry misses every start not made by the start lines.)
2. One run-to-a-log function, `check.run_to_log`, called by `run_gate` and `commit --tests`.
3. THE BOARD'S OWN RECORD where the Board is, NONE where it is not (not my `.git` file): its one reader is the Board, so
   a guard-only project's record would be read by no one. A row `{"type": "refusal", "ts", "role", "rule",
   "session"}` through `board._append`, as board_hook's rows are; the role null for a session with none, never
   dropped. NO WORD of the command (a secret can be its second or third word); the session's id leads to the
   transcript, which has it. A fault writing the row never changes the refusal: it goes to stderr.
4. A TAG IN EACH REFUSAL'S TEXT, not the function's name (`refusal` alone holds 14 of the 45 refusal sites - the main
   tree, push and stash, up to 553 of the 1,377 - and check()'s `or` chain cannot tell which rule returned). A test
   fails on a "refused by the role guard" with no tag; the record writes `untagged` for one, never drops it. A tag is
   never renamed once written. Rule 45 compares refused against let through, so the text's change moves no decision.
5. A WAY AROUND IS NOT COUNTED: it passes, so it is never refused. Only the sweep of what passed (roles.py's PASSED
   table) sees one; running it again is the reviewer's to ask for, not built here.
6. The refusal's write timed against the first project's record (its board.jsonl, 11,219,041 bytes: read and parsed
   in 40-51 ms by the architect).

## The design questions, as asked (to mishmeret-architect, #37)

1. THE WRAPPER'S NAME AND HOW A ROLE REACHES IT. (a) Through the project's shim alone: `python3 <root>/.claude/
   check.py LOG -- pytest -q` - works for every role and runner, from any folder, with nothing on PATH; long to type,
   but the refusal prints it filled in, so it is copied, not typed. (b) A short `check` put first on PATH by the start
   lines (agents.sh, setup_project.py's) - as short as the request asks, but absent from a session started any other
   way, and `check` is a common word another tool may own. Mine: (a), the refusal printing the whole line with the
   project's root; (b) only if its absence is said.
2. WHERE THE RECORD OF REFUSALS IS, for a project with no Board and no sessions part (the guard alone): one JSON line
   per refusal - the role, the time, the rule, the command's first three words (never its whole text: a command can
   hold a secret). Where the Board part is: `<board_dir>/refusals.jsonl`, private, beside board.jsonl. With none: (a)
   nothing kept; (b) the repository's git common dir, `<.git>/mishmeret-refusals.jsonl`, shared by every worktree and
   never pushed. Mine: (b) for every project, so one place whatever its parts, and the Board reads it there.
3. THE RULE'S NAME: today a refusal carries no id. Each refusal function's name (`piped_check`, `check_status`,
   `main_tree` ...) as the rule, so a new way around one shows under its rule. Kept stable once written.
4. THE KIN FORMS: the request asks the same for `; true`, `|| true`. On the record they passed 4 times in 30,081
   commands running a check; refused today only before a commit, merge, push or tag. Mine: no new refusal (COUNT,
   DON'T CHOOSE BY EXAMPLE) - the check-status refusal, where it does refuse them, names the wrapper; the count per
   role shows a new way around when one comes.

## The measure (on the prototype, before the plan's review)

PART 1, RUN on the uncommitted prototype (`mishmeret/check.py`, `tests/test_check.py`), 2026-12-03: the wrapper exits
with the command's own status (0, 1, 3), 143 for a SIGTERM, 127 for a program not found; stderr goes to LOG with
stdout; LOG's last 20 lines by default, 5 with `-n 5`, the status alone with `-n 0`; a line it cannot read exits 2 with
its usage. After conditions 1-2: LOG optional (two runs, two logs, each named); land.py's gate and `--tests` through
`run_to_log` (`run_pytest`). Five tests, passed; land.py's tests (`-k "check or land or gate or commit"`): 32 passed.
Eight mutations (`bash notes/check-wrapper/mutations.sh <a scratch folder> <a Python with pytest>`), each alone on an
APFS copy, each RED on the test of its own rule: w1 the status dropped, w2 stderr not kept, w3 a signal's raw -15,
w4 the whole LOG printed, w5 a missing program raising, w6 a bad head taken, w7 land.py running pytest past the one
function (its real pytest's exit 4, not the stub's 1), w8 one fixed log for every run.

PARTS 2-3, RUN on their uncommitted prototype (role_guard.py, board.py, board_server.py, setup_project.py; tests in
test_guard.py, test_board.py, test_setup_project.py; the guard-measure skill):
- The tests: every "refused by the role guard" string in role_guard.py carries a tag (45 sites; its wrong cases an
  untagged and a capitalised one); the piped-check refusal's filled-in line for a plain check, `2>&1` dropped, an
  assignment through `env`, `$(...)` through `bash -c`, a `bash -c` argument, a script; the check-status one; a check
  through the wrapper judged as that check (a commit after it on `;` refused, on `&&` not, `ls` not a check); a
  refusal's row (role, None for no role, tag, session; no command word; `untagged`; a write's fault said, the refusal
  kept; no Board, no row); the counts (today, 7 days, top rule, an 8-day-old row out); the setup's shim, and none at a
  pin without check.py.
- Fourteen mutations, nineteen after the review (`mutate.py` with notes/check-wrapper/guard-mutations.json, `tests/
  test_guard.py -k "tag_at_one_place or wrapper or boards_record"`, a Python with pytest), the
  baseline passed, each RED on its own rule's assertion: g1/g14 a tag dropped, g2/g12 the wrapper's line dropped,
  g3 no `bash -c`, g4 no `env`, g5 `2>&1` kept, g6 the wrapper opaque, g7 no row, g8 the raw role kept, g9 no
  `untagged`, g10 a write's fault raising, g11 a row with no Board, g13 the `bash -c` argument lost.
- THE WRITE, TIMED (condition 6): the whole hook on a refused command, five runs a side, on a copy of the first
  project's board.jsonl (11,236,485 bytes): the old guard 69-83 ms, the new 128-138 ms - about 50 ms a refusal for its
  row; a call let through writes nothing. Its row read back: `{"type": "refusal", "role": "girsa-builder", "rule":
  "piped-check", "session": ...}`, and the refusal's text named `~/work/<the first project>/.claude/check.py -n 5 --
  pytest -q` (the project's shim, before the review's LOW 1).
- THE PAGE'S LOOK (girsa-ui-steward, Girsa's #4662, taken whole): the count in the corner's head as one more muted
  `.tele` span, "3 refused today"; on hover, plain words first, the tag after: "Refused by the role guard: 3 today, 21
  in the last 7 days; most often a check's exit status read through a pipe (piped-check)"; nothing at 0; no colour; a
  session with no role on the cornerless line. Not seen in a browser yet.

## Its costs

- A refusal's write: about 50 ms a refused call on the first project's record (above); a call let through, nothing.
  The record grows by one short row a refusal (1,377 of every kind since October, by the transcripts).
- A project with no Board keeps no record (condition 3); adding the Board later starts its count then.
- The shim: written by setup_project.py at a pin that has check.py; a running project may add `.claude/check.py` at
  its pin bump. Until then the refusal names the pin's own check.py (`.pins/<sha>/mishmeret/check.py`), which moves
  with each pin.
- Open, older than this piece: `bash -c "<check>"; git commit` passes the check-status rule (review NOTE 1).
- A project's own program named exactly `check.py`, run with `--`, would be read as the wrapper: none on the record.
- The refusal texts change (a tag; the two check refusals' advice): a reader matching "refused by the role guard:"
  exactly no longer matches - in Mishmeret, one test, changed; role_usage.py and time_precommit.py match the words
  without the colon and are unchanged.
- The guard's own fault (`guard-fault`) is printed in main(), outside check(): it is tagged but not recorded.
- Not measured: Windows (a signal's status there); the page in a browser (girsa-ui-steward's look, read from text).

## When it is done

Landed; each project's pin past it; the first project's one line naming the wrapper in its START_HERE and each brief
(girsa-operator drafts, girsa-architect checks); the count on the Board showing the piped refusals fall.
