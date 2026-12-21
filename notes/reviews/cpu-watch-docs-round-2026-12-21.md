# The CPU watch's docs round - the check (2026-12-21)

builder-cpu-docs at 317db94d73d774cfcb35c4ce6b597f6ee42df0df, one commit on main 39ead91 (mishmeret-builder's #1643;
the reviewer's Board #136 A; mishmeret-operator's #1613 LOW and #1641; the architect's #1617). Verdict: **READY TO
LAND**, one LOW and one NIT, neither blocking.

## The case (R1)

It occurs. The documented `bash agents.sh --cpu-watch --status` is refused in a session ([wezterm-live]): the
operator's at 2026-12-21T00:55:18 (#1617), the architect's four probes (#1617), and my own feed below.

## The parts (R64), from #1641's list, read at 317db94

- The install's closing line: mishmeret/agents-morning.sh:236-238 prints `MISHMERET_CONFIG=$MISHMERET_CONFIG $PY
  $HERE/cpu_watch.py --status` ($PY and $HERE from agents-lib.sh:23 and :9).
- REFERENCE's `--status` and `--dry-run`: docs/REFERENCE.md:599-602.
- The sessions skill, `bash agents.sh` (:11), `ROLE` (:33), `--resume` (:43): each in the reviewer's terminal.
- The plan's paragraph: notes/PLAN-CPU-WATCH.md:134. The test (tests/test_cpu_watch.py:180-184) and row s4.

## Runs, on copies

- The case, in this session under the live guard (pin 8f6dedf): the line's form for `--status` and `--dry-run`,
  rc 0 each; `--status` printed the state.
- The guard fed each form (feed.py; the live hook, cwd the main clone, MISHMERET_BOARD_DIR a scratch folder):
  `bash agents.sh --cpu-watch --status` and `--dry-run` rc 2 [wezterm-live]; the skill's kept test-server form
  (`env -u TMUX TMUX_TMPDIR=... WEZTERM_UNIX_SOCKET=... bash agents.sh`) rc 0; the two new forms rc 0. The scratch
  Board got 2 rows; the live board.jsonl stayed at 8185 lines.
- The sweep (R16), wider than the builder's: README.md, TUTORIAL.md, LESSONS.md, docs/, .claude/agents, commands,
  skills and hooks, mishmeret/briefs, mishmeret/skills and notes/BRIEF-*.md, grep for `agents.sh` in a command form.
  Every other mention describes what a script does, or speaks to the reviewer ("when you are back"), or is the
  test-server form the guard lets through.
- The gate, `land.py gate --tree` on a clone at 317db94: 472 passed.
- The drill, `drill.py --only notes/cpu-job/mutations.json --workers 2` on the clone: rows 25, RED 25, GREEN 0.
- The lane check, 39ead91..317db94 as mishmeret-builder: 6 paths, PASS (no roster in the clone: no name checked).

## LOW 1. The test does not pin the line's config (THE MUTATION THAT DID NOT FAIL)

The test runs the printed line with `env`, which already holds MISHMERET_CONFIG (`_watch` sets it, :43). My v1, the
line without its `MISHMERET_CONFIG=$MISHMERET_CONFIG ` prefix: GREEN on tests/test_cpu_watch.py. If never fixed, an
edit that drops the prefix passes the suite, and the printed line then fails outside a git tree: run so from the
scratchpad, `ConfigError: MISHMERET_CONFIG is not set and the current folder is in no git repository`, rc 1; with
the prefix, rc 0. The fix, tried on a copy: run `said` with MISHMERET_CONFIG and CLAUDE_PROJECT_DIR out of its
environment and `cwd=tmp_path` - BASELINE passed, v1 RED. v1 as a stored row beside s4 would keep it.

## NIT 1. A space dropped

tests/test_cpu_watch.py:185 reads `plist =(tmp_path`. The line was 120 columns before, within the limit.

## Net code and reuse (R5, R54)

agents-morning.sh: 1 line net (two echo lines for one) and a comment. The test: 4 lines net. Reused: the script's own
$PY and $HERE, the test's `run` and `env`. Nothing reinvented.

## Owed after it

My ESCAPES.md row for the refused documented command (V374), when this lands. Landed as d844d35 (`git patch-id
--stable` db685e9d, the same as 317db94's), an ancestor of main; the row is written, and my miss row at #1605.

## The round at d83d1d1 (#1653): READY TO LAND, no finding

builder-cpu-docs at d83d1d13d48746b9a718b597465bfff76e0955da, one commit on main 547e0e2.
- LOW 1: the test runs the printed line with MISHMERET_CONFIG and CLAUDE_PROJECT_DIR out of its environment and
  `cwd=tmp_path`, the fix as tried; v1 stored as s5. NIT 1: the space back.
- The gate on a clone at d83d1d1: 473 passed. The drill, `--only notes/cpu-job/mutations.json`: rows 26, RED 26,
  GREEN 0. s5 by hand on its own copy: `config.ConfigError: MISHMERET_CONFIG is not set and the current folder is in
  no git repository`, then `assert (1, '') == (0, '{}\n')`.
- The lane check, 547e0e2..d83d1d1: 3 paths, PASS (no roster in the clone).

Probes: `<scratchpad>/cd/` (feed.py, mut.sh, mut-v.json, mut-out.txt, drill-out.txt, runs/, fix/, fix-out.txt), kept
in keep's c14/ (the tried test as fix-test_cpu_watch.py).
