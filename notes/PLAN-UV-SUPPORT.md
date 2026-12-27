# Plan: the guard reads through `uv run`

Written again 2026-12-26 by mishmeret-builder, on the reviewer's Board #19 A, #20 A and #21 A, the review of 12-06
(notes/reviews/uv-support-2026-12-06.md, NOT READY) and the architect's reading (notes/design/uv-support-2026-12-06.md).
The first plan is in git, 1419fc6. READY ONCE REVISED on 2026-12-27 (notes/reviews/uv-support-plan-2026-12-27.md); this
is the revision, with the architect's conditions 8 to 12 (notes/design/uv-rules-2026-12-26.md, #2814, #2818).

## The case

`uv run PROGRAM` runs PROGRAM, as `nohup` or `timeout 60` does. The guard reads through those and not through uv, so
what it refuses bare it lets through behind `uv run`: a check piped into tail, and the git acts that the review of the
wrappers names (guard-wrappers-2026-12-07.md, NOTE 3, left to this piece). Its reach is its case.

ON THE RECORD, the 356,849 commands of the three projects as extracted 2026-12-26 at 04:52. A command and its role are
counted once; one often stands there twice, as typed and with its `cd`, so these are the most there can be:

| What | By roles | By sessions with no role |
|---|---|---|
| `uv run` | 0 | 0 |
| `uvx`, `uv tool run` | 6, all girsa-operator, a type checker | 0 |
| `uv tool install`, `upgrade` | 1, girsa-operator | 8 |
| `uv sync` | 2, girsa-operator, `--dry-run`; 3, mishmeret-architect, on scratch projects | 1 |
| `uv add`, `uv lock` | 4, girsa-operator, its main clone | 1 |
| `uv pip install` | 5 girsa-operator, 2 girsa-demo-operator, 1 girsa-architect | 1 |
| `pip install` | 15: operators 10, girsa-ui-steward 2, girsa-builder 2, mishmeret-builder 1 | 8 |

## What to build

In role_guard.py, the form that the verifier tried (26 lines in, 10 out), and item 2's second list:

1. WRAP gets `uv [options] run [options]`, before any word. Every rule that reads through a wrapper then reads through
   this one. An option takes the next word only when it is one of UV_ARG's, and `-m` is not uv's: the program is found
   where uv finds it. My first form let any option take a word, and read only names on the guard's list. It lost
   refusals that main has, refused harmless commands, and left most programs unread.
2. UV_ARG whole: the 49 names that take a value in uv 0.13.13's `uv help run`. It has 14 today. Beside it the 47 that
   take none. An option in neither list, a later uv's, is read both ways, and the command is refused if either reading
   is (the architect's condition 12, #2818). The verifier ran it in the guard (#2820); it needs three things:
   - the unknown option's value is `_ARG`, never `WORD`: with `WORD` the pattern's time doubles with each repeat, past
     the hook's 15 s; with `_ARG` it stays at 0.1 ms;
   - `-m` and `--module`, which uv lists among the 47, are left out of the pattern's list, and `--` is put in by hand;
   - `_runs` needs the second reading too, or a listed script behind such an option passes.
3. NAMES gets `uv`, so that `"uv"` and `\uv` are read.
4. `_uv_run(words)`: the words after `run` and uv's options. It is `_runs`' own loop, taken out of it, and `_words` uses
   it too: `uv run pytest | tail` and `uv run -m pytest | tail` are then pytest's. A bare `x.py` behind uv is a path.
5. The architect's conditions 9 and 10 (#2814): `uv --directory D run git ...` is judged in D, as `env -C D` is, and a
   listed script behind any option of uv's is that script.

## Not built (Board #204 A)

#19 A says "all of it", and #20 A that others than the operator are refused what writes the shared environment. The
architect and the verifier agreed that neither rule below is built, and the reviewer answered so on 2026-12-27:

- ONLY THE OPERATOR CHANGES THE SHARED ENVIRONMENT, as a guard rule on uv's words. It would stand beside pip, which does
  the same and is not read. The one such change by another role on the record is girsa-builder's `pip install` of
  2026-11-12, before #20 A made it a rule. The folder is the place to hold it, and a fence does; today the first project
  has no fence.
- NO PACKAGE FROM OUTSIDE THE LOCK FILE (`uvx`, `uv tool run`, `uv run --with`). On the record it would have refused
  girsa-operator's six runs of a type checker and nothing else. pip, npx, npm and brew do the same job.

WHAT STANDS IN THE FIRST ONE'S PLACE: A SECOND LINE BESIDE #21 A's. #21 A puts UV_PROJECT_ENVIRONMENT=venv in the first
project's settings.json `env`. Its worktrees' `venv` is a link to the main clone's, and with that line alone a plain
`uv run` in a worktree changes the packages that every role and the gate use (measured by the verifier and by the
architect, uv 0.13.13, scratch projects). With UV_NO_SYNC=1 beside it, `uv run` and `uv add` leave them alone. So the
two lines are always told together: here, in REFERENCE, and to girsa-operator. A `uv sync` or a `pip install` typed in a
worktree still changes the shared environment, until that project has a fence. That is what the reviewer accepts.

NO CODE HERE EITHER (#21 A): a `uv lock --check` test is the project's own. Read 2026-12-26: the first project has
neither line and no such test; I tell its operator when this lands.

## The measure

On scratch copies of main d931edc0. The verifier's, on its form as it was before item 2's second list; with that list,
the guard's own tests are not run yet:

- 14 forms that run a listed script behind uv: each refused, as on main. 7 harmless forms: each let through.
- Each command that the guard's own tests judge, again behind nohup and behind `uv run`: of 2,151 refused behind nohup,
  1 passes behind `uv run`; it is named in #2816.
- The recorded commands that hold `uv`: none judged otherwise than on main. test_guard.py: 113 passed.

## The build's checks

- tests/test_uv_run.py: the forms above. The guard's own cases behind `uv run` as behind nohup. Each item red with it
  taken out. Both lists' names written in the test, with uv's version; the test does not run uv. An option in neither,
  before git, before a listed script and before a piped check.
- Rule 45 on the whole record, old against new. The time of the pattern on repeated forms.

## Limits

- `uvx pytest | tail` and `uv tool run pytest | tail` stay unread: none on the record, and a habit's slip, not a reach.
- Behind an option that neither list has, a harmless command may be refused. A short option with its value attached
  (`-p3.12`) is such a one.

## The build, 2026-12-27

- As planned, with three things more: `--name=value` holds its own value, so what follows is not read as one; the
  program may stand after a redirection (the one form of the verifier's 2,151 that was left); UV_WORKING_DIR, set on
  the command itself, is a folder as `--directory` is. Of two folders uv goes to the last (run, uv 0.13.13).
- settings.json's `env` reaches a Claude Code session's commands: ours sets CLAUDE_CODE_SHELL, and a command of this
  session has it.
- Tests: tests/test_uv_run.py, five. Mutations: notes/uv-support/mutations.json, 21 rows, each red. Three stored rows
  re-pointed, each red (guard-keys' k4, guard-wrappers' w2, test-audit's l22).
- Each command that the guard's own tests refuse, again behind nohup and behind `uv run`: 2,138 commands, 1,985 refused
  behind nohup, and each of those behind `uv run` too.
- THE BUILD'S RUN OF RULE 45, the code on main d6ba4141 against main's, each command as the role that ran it: 356,849
  commands, none newly refused, none newly let through, no fault. The record holds no `uv run` (the case), so this shows
  that nothing else is judged otherwise; what uv's forms do is the tests' to show.
- The whole suite: 849 passed, main's 844 and the five new.
- The pattern's time on 11 repeated forms, at 48 repeats: 42 ms at most, with the word reader's and git's rules.

## Files

- mishmeret/role_guard.py, tests/test_uv_run.py, notes/uv-support/mutations.json, the drill's manifest.json and
  overrides.json, docs/REFERENCE.md, README.md ("In progress").
