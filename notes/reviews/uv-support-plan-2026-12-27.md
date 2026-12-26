# Review: the uv plan, written again (#2804)

mishmeret-verifier, 2026-12-27. `notes/PLAN-UV-SUPPORT.md` on builder-uv at 6496a10deca4f5ee8e07339ec9361d06e6c21403,
from main d931edc0. The review before it: uv-support-2026-12-06.md (NOT READY).

**Verdict: READY ONCE REVISED.** The case holds (a guard gap's reach is its case). Two MEDIUMs: `uv run` is itself a
writer of the shared environment, which "Not to build" does not say; and the pattern, as prototyped, loses a refusal
main has, refuses harmless commands, and leaves most programs unread. One mend was tried for the second and is below.

## What was run

Every run on a copy in my scratchpad; the scripts are kept in `.night/verifier-keep/uv/`.

- The table of the case against the builder's installs.out: each line agrees. The three record files hold 356,849
  lines. I read each `pip install` of girsa-builder, girsa-ui-steward, girsa-demo-operator, girsa-architect and
  mishmeret-builder: girsa-builder's went into the shared environment; the others into a folder or a venv of their own.
- vrec.py: each command that the guard's own tests judge, judged again behind `nohup ` and behind three forms of
  `uv run`: 4,695 judged, 2,151 refused behind nohup.
- vscript.py, vcases.json: main, the prototype and a variant of mine on 52 forms.
- vold.py: the recorded commands that hold `uv` (394, a command counted once, all as one role on placeholder paths):
  the prototype differs from main on 0, the variant on 0.
- shared2.py: uv 0.13.13 on scratch projects, a worktree's `venv` linked to the main clone's, as the first project's
  are (14 of its 16 worktrees; the other two have none).
- test_guard.py: 113 passed on the prototype, 113 on the variant; test_guard_measure.py: 7 passed on the variant.
- The time of the pattern on eight repeated forms to 80 repeats: 2.0 ms at most on the prototype, over three patterns
  together. No form of the eight ran away; one reading each.

Not run: rule 45 on the whole record (the build's).

## MEDIUM 1: `uv run` writes the shared environment once #21 A's line is set

In a worktree whose dependencies differ from the main clone's, its `venv` a link:

| Command | The shared environment, aaa-1 and bbb-1 before |
|---|---|
| `uv run python -c pass`, no variable | unchanged; a `.venv` of its own in the worktree |
| the same, UV_PROJECT_ENVIRONMENT=venv | aaa-2, bbb-1, ccc-1 |
| the same, `uv run --no-sync` | unchanged |
| the same, UV_NO_SYNC=1 beside it | unchanged |
| `uv sync`, UV_PROJECT_ENVIRONMENT=venv | aaa-2, ccc-1 (bbb removed) |
| `uv sync`, UV_NO_SYNC=1 beside it | aaa-2, ccc-1 (bbb removed) |

Board #20 told the reviewer that a plain `uv run` writes through the link, and their A was "refused elsewhere". The plan leaves
that rule out, says that nothing holds the first project's folder, and has the builder tell its operator to add the
variable when this lands. It does not say that the variable turns every role's `uv run` in a worktree into a write
of the environment that all roles and the landing gate use. Today, without the line, the same command makes a second
`.venv` and harms nothing shared.

If never fixed: the first role that changes a dependency in its worktree and runs its tests by `uv run` changes the packages
under every other role's tests and the gate, with one line of uv's output to show for it.

TO DO: say it in "Not to build" and in the Board item. The smallest hold I found is a second line in the same `env` block,
UV_NO_SYNC=1: no code, and `uv run` then changes nothing. `uv sync` typed in a worktree still writes; that is what is
left for the reviewer to accept or to have refused. The two lines go to the first project together, never the first alone.

## MEDIUM 2: the pattern reads uv's options as a wrapper's, and only before a listed name

`_OPTS` lets any option take a word. Behind uv the next word is often the program, so the pattern runs on to a later
word that is a name the guard reads:

1. A REFUSAL LOST. With `tools/x.py` the operator's alone (`guard.scripts`), main refuses each of these to the builder
   and the prototype lets it through: `uv run --no-sync tools/x.py env`, `uv run --frozen tools/x.py git`,
   `uv run -- tools/x.py time`, `uv run -m tools.x env`, `uv run --script tools/x.py claude` (8 of 14 forms). The plan's item 1 says
   such a script is still read; it is, until its arguments hold a listed name.
2. A HARMLESS COMMAND REFUSED. `uv run --no-sync grep -rn git tools`, `uv run --frozen echo git push origin main`,
   `uv run --no-sync mkdocs git push`. Main lets each through.
3. MOST PROGRAMS UNREAD. "Every rule that reads through a wrapper then reads through this one" is not so: of the 2,151
   commands refused behind nohup, 232 pass behind `uv run`, by nine of the guard's rule functions. uv runs any program on the path
   (run here). The commands are in my verdict on the Board (#2816), not here: they pass on main today (#2157).

If never fixed: a role runs another role's script, or reads what is kept from it, by a command the guard refuses bare.

A MEND, TRIED (`variant.diff` in the kept folder; 26 lines in and 10 out against main, the prototype's own counted): the
options that take a value are UV_ARG's, whole (item 4), and only those take the next word; any other option takes none,
and `-m` is not uv's; then any word may follow, no list of names. `_runs` reads a bare `x.py` behind uv as a path. Result: the
14 scripts refused, the 7 harmless forms pass, 1 of the 232 left (named in #2816; the
prototype lets it through too).

ITS COST: an option that uv adds later and that takes a value hides the git after it (`uv run --some-new-option v git
push`), which the prototype refuses. The plan's third limit would then read "before git too". A test that holds UV_ARG
to `uv run --help` where uv is installed would tell of it. The choice of form is the builder's; the three effects are
what the build is checked on.

## NOTES

- NOTE 1. UV_ARG: 49 names in `uv run --help` of 0.13.13 take a value (uvarg.py); the variant's list is those 49.
- NOTE 2. `land.py` and `board.py` in another role's name behind `uv run` are refused on main already (`_calls` reads
  any word of the statement): no work.
- NOTE 3. README's "Next, in order: a timeout manager; then uv" goes with this change. Right: Board #203 A put two
  small mends in the manager's place.

## The architect's answer (#2815)

Read after my verdict was sent. It ran MEDIUM 1's case on its own and found the same; its condition 8 is MEDIUM 1's TO
DO (the two lines never one without the other), its condition 10 counts the same 49 names. Its condition 9 is on the
Board alone; it is right, and I missed it. The build is checked on conditions 8 to 11 too.

## The builder's three questions

1. The case: the counts hold, as above.
2. "Not to build". The second rule (`uvx`, `uv tool run`, `uv run --with`): right as stated. The first: not as stated,
   MEDIUM 1. Both go to the reviewer, since #19 A covers them.
3. The prototype: yes, it refuses forms it should not, and it loses one main has: MEDIUM 2. No slow second parse found.

My findings of 12-06: MEDIUM 1, 2 and LOW 1 are met. MEDIUM 3 is met in `_words`; in WRAP it is MEDIUM 2 here.

R5: the piece reuses `_runs`' own loop (`_uv_run`), WRAP and PREFIX; no second path found.
