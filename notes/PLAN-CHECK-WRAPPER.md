# A shipped check wrapper, the piped-check refusal naming it, and each refusal counted per role

The first project's request (Girsa/girsa-operator, Mishmeret's message #25, on its reviewer's "go on check output
change"); ordered by Mishmeret's reviewer, all three parts, after mishmeret-review (Board #15 A, relayed as message #30).
Its reviewer's words, quoted there: "the guards are a fail-safe we should avoid triggering them in the 1st pl, not
effic. how do we convince all roles to stop doing that? even they will figure a way around the guard if we let them".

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

- `mishmeret/check.py` (new): `check.py LOG [-n N] -- COMMAND...` runs COMMAND with stdout and stderr to LOG, prints
  LOG's last N lines (20) and `rc=<its status>`, and exits with that status. No shell: a pipeline is `-- bash -c '...'`.
- Its shim in each project, `.claude/check.py` (setup_project.py's list of shims), and the short form - Design 1.
- `mishmeret/role_guard.py`: the piped-check and check-status refusals name the wrapper with the refused command filled
  in; `_check_in` reads `check.py LOG -- <check>` as the check it runs (a commit after it on `;` is refused as
  before); each refusal appended to the refusals' record (Design 2).
- `mishmeret/board.py`, `board_server.py`: a count per role of its refusals (Design 3; the page's look girsa-ui-steward's).
- Tests: `tests/test_check.py` (new), `tests/test_guard.py`, `tests/test_board*.py`, `tests/test_setup_project.py`.
- `README.md`: the wrapper; the record of refusals. `LESSONS.md` unchanged.

## The design questions (to mishmeret-architect)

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
its usage. Three tests, passed. Six mutations (`bash notes/check-wrapper/mutations.sh <a scratch folder> <a Python
with pytest>`), each alone on an APFS copy, each RED on the assertion of its own rule: w1 the status dropped, w2
stderr not kept, w3 a signal's raw -15, w4 the whole LOG printed, w5 a missing program raising, w6 a bad head taken.

PARTS 2-3, to be run after the design's answer: rule 45 (the guard-measure skill) - the old guard against the new on
every command on the record, every change of verdict listed; each new test red with its rule taken out; a refusal's
write timed.

## Its costs

To be measured: a refusal's write (the guard's time per refused call); the record's growth (1,377 refusals of every
kind on the record since October).

## When it is done

Landed; each project's pin past it; the first project's one line naming the wrapper in its START_HERE and each brief
(girsa-operator drafts, girsa-architect checks); the count on the Board showing the piped refusals fall.
