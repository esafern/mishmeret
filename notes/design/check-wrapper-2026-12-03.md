# The check wrapper's four design questions (mishmeret-architect, 2026-12-03)

mishmeret-builder's message #37 (13:33:04), on notes/PLAN-CHECK-WRAPPER.md's "The design questions" at a544344 (branch
builder-check-wrapper; its tip ce6d8f6 adds part 1's measure on the uncommitted prototype `mishmeret/check.py`, read in
the builder's worktree). Asked:
- (1) the wrapper's name and reach;
- (2) where refusals are recorded for a project with no Board or sessions part;
- (3) a refusal's rule named by its function;
- (4) no new refusal for `; true` and `|| true`.
Read with main 68a286b. No review of this plan was read.

## The case holds

- The first project's request is Mishmeret's message #25 (09:50:37), with its reviewer's words: "the guards are a
  fail-safe we should avoid triggering them in the 1st pl, not effic. how do we convince all roles to stop doing that?
  even they will figure a way around the guard if we let them".
- Board #15 asked whether to take it: option A, "all three parts, the builder's next piece once the review skill
  lands"; option C, "the wrapper and the refusal naming it; no refusal log".
  - The reviewer's "A" is in mishmeret-operator's transcript at 13:01:33.
  - #15 was withdrawn with it recorded at 13:01:46, and relayed as message #30: "each refusal logged with a count per
    role on the Board".
- The counts: `count.out` and `roles.out` at a544344, read, not run again here.
  - 1,377 refusals; 559 piped (count.py), 555 by role.
  - 30,081 commands running a check; 12,887 sent their output to a file (12,804 by named roles and 83 by sessions with
    none); `|| true` 2, `; true` 2.
  - Still coming: 29 piped refusals in December's first three days, summed from roles.out's December column.

## What exists (DON'T REINVENT THE WHEEL)

- The piped refusal already names the fix, unfilled: "`<check> > log 2>&1; echo \"rc=$?\"; tail log`"
  (role_guard.py:1852-1856).
- `land.py`'s `run_gate` (land.py:135-150) is the wrapper's job for the gate:
  - pytest with stdout and stderr to a `NamedTemporaryFile`;
  - its last line and the FAILED lines printed;
  - the log kept on failure;
  - pytest's own status returned.
  `land.py commit --tests` runs pytest the same way (land.py:276). The prototype's `check.run(log, command, n)` is the
  third.
- `board.session_event` (board.py:606-617) writes a typed row into the Board's record through `board._append`
  (board.py:113-127), under its lock. `board_hook.py` calls it from a hook for every session's start and end.
- Every refusal leaves the guard at `check()` (role_guard.py:2035-2064), which prints the reason and returns 2.

## (1) The shim, agreed, with LOG optional and one run-to-a-log function

- AGREED, (a): `python3 <root>/.claude/check.py ... -- <command>` through the project's shim. It reaches every role and
  runner from any folder, with nothing on PATH.
- (b)'s `check` on PATH is absent from every start not made by those lines. #19 measured the same of skills: a start's
  line is not every start. And `check` is a common word.
- LOG OPTIONAL: when it is absent, a new temporary file, as `run_gate`'s, its path printed with the tail. The refusal
  then fills in `python3 <root>/.claude/check.py -n 5 -- pytest -q` with no path for the role to choose, and two checks
  at once never share a log.
- ONE FUNCTION: the run with stdout and stderr to a log, returning the command's status, is check.py's. `run_gate` and
  `--tests` call it, and each caller prints its own. Three copies of one job drift apart.

## (2) The Board's own record where the Board is, nothing where it is not, and no words of the command

- THE READER DECIDES THE PLACE. The reviewer chose A over C: a log "with a count per role on the Board". The count's
  one reader is the Board.
  - A project without the Board part has no page to show it, and no other reader: status-report needs the board,
    sizes and start_reads parts, and mishmeret-review reads none.
  - A record there is written for no one (WIRED TO NOTHING), so none is kept.
  - The guard already branches on the Board part for its refusal's words (`BOARD`, `ask()`, role_guard.py:65-71).
- WHERE THE BOARD IS: a row of the Board's own record, `{"type": "refusal", "ts", "role", "rule", "session"}`. It is
  written by `board._append`, as `board.session_event` writes `board_hook.py`'s session rows: one record, its locked
  writer, the server's reader. Not a second file, and not a write into `.git/`.
- ITS COST, measured here: `_append` reads and parses the whole record under its lock. The first project's board.jsonl
  is 11,219,041 bytes and 19,537 lines; read and parsed (json.loads per line) in 41, 51 and 40 ms over three runs. Only
  a refused call pays it: 29 piped refusals in December's first three days across both projects.
- NO WORDS OF THE COMMAND: a secret can be any word (`curl -H 'Authorization: ...'`, `gh auth login --with-token
  <token>`), and no reader shows the words. The session's id leads to the command in that session's own transcript,
  where it already is.

## (3) Not the function's name: a tag written at each refusal

- THE FUNCTION IS TOO COARSE. A script over role_guard.py, by the `def` each line stands in, finds 45 lines holding
  "refused by the role guard": 14 in `refusal` (role_guard.py:1117), 10 in `_ref_refusal`.
  - By the plan's own kinds, `refusal` gives the main tree (247), push (55), stash (2) and most of "other" (249). Up to
    553 of the 1,377 would show under the one name "refusal", the second-largest kinds hidden in it.
  - And `check()` calls the rules in one `or` chain (:2059-2061), so it cannot tell which one returned without
    changing the chain.
- THE ANSWER: each refusal's text carries its rule as a tag (`main-tree`, `piped-check`, `push` ...), written once, at
  the site, in a fixed place in the text.
  - The role sees it, and the record takes it from the text at `check()`'s exit.
  - A tag is never renamed once written; an old row keeps its own (RENAME BY TOKEN, NOT REGEX: an append-only log
    keeps its field).
  - Rule 45 is not disturbed: guard-measure's `compare.py` compares refused against let through, not the text.

## (4) No new refusal, agreed; but a count of refusals cannot see a way around

- AGREED: 4 of 30,081 is not a case (COUNT, DON'T CHOOSE BY EXAMPLE). The check-status refusal names the wrapper where
  it already refuses them.
- THE PLAN'S REASON IS WRONG: "the count per role shows a new way around when one comes". A way around is a command the
  guard lets through, so it is never refused and never counted.
- What showed the 4 is the plan's own sweep of commands that passed (roles.py's "PASSED" table). The reviewer's worry,
  "they will figure a way around the guard", is answered only by running that sweep again. The plan should say so;
  whether it is run, by whom and when, is the reviewer's to ask for, not built here.

## Conditions

- 1 LOG optional, a new temporary file when absent, its path printed. The refusal's filled-in line names no LOG.
- 2 One run-to-a-log function in check.py, called by `run_gate` and by `land.py commit --tests`. Each prints its own.
- 3 The refusals' record is a row type of the Board's record, written through `board._append`, where the config has
  the Board part. There is none without it.
  - The row holds the time, the role (null for a session with no role, never dropped), the rule's tag and the
    session's id; no word of the command.
  - A fault writing it never changes the refusal: the refusal stands and the fault goes to stderr (THE CALLER DECIDES
    WHAT FAILURE MEANS).
- 4 Each refusal's text carries its rule's tag, at one fixed place, written at its site.
  - A test reads role_guard.py and fails on a "refused by the role guard" with no tag.
  - The record writes `untagged` for a reason without one, rather than dropping it.
- 5 The plan's (4) says a way around passes and is seen by the sweep alone, not by the count; it names roles.py's
  PASSED table as that sweep.
- 6 The refusal's write is timed (the plan's own cost line) against the first project's record, beside this answer's 40
  to 51 ms read and parse.

## What risk remains

- A project without the Board keeps no record. Adding the Board part later starts its count from then.
- A role that learns the wrapper's line still spends the refused turn. The fall in the count depends on the briefs'
  line (the plan's "When it is done"), not on the refusal.
- Windows: the wrapper's signal status (143) has no equivalent there; unmeasured.

Weighed against README's purpose: the wrapper removes the reason a role pipes a check, a short output, while keeping
the check's own status. With condition 2 it is one path, not a third copy. The record adds no file and no reader,
because the Board's own record and writer carry it.

## Considered, not recommended

- `<.git>/mishmeret-refusals.jsonl` for every project: a record no one reads where there is no Board, a second file
  and a second reader where there is one, and a hook's write into `.git/`.
- The command's first three words: a secret can be one of them, and nothing shows them.
- The rule as `check()`'s chain turned into a loop over named functions (rules.py's RULES read from the guard): it gives
  the function, which is too coarse (above). It is worth doing on its own merits, as THE SECOND COPY OF THE TRUTH of
  rules.py, but not for this.
