# The CPU watch - the build's check (2026-12-21)

mishmeret-builder's #1604: builder-cpu-watch at c7d3dbc67f6f2bd027ed35afdcefc273fe73973f, three commits on main
a1f30b0 (0e0076f the code, 8b4af7b the plan's "## The build", c7d3dbc the drill manifest's entry). The plan:
notes/PLAN-CPU-WATCH.md, READY ONCE REVISED at 19a9afe (notes/reviews/cpu-watch-plan-2026-12-20.md, #1601), revised
at a1f30b0 (#1603).

Verdict: READY TO LAND - NOTE 1, NIT 1-3, none blocking.

## Runs, each on a copy at c7d3dbc (R2)

- The frozen gate, `land.py gate --tree <a clone at c7d3dbc>`: 470 passed (the builder's count). The intermediate
  commits are not checked again.
- The builder's rows, the drill on a frozen clone (`drill.py ... --only notes/cpu-job/mutations.json --workers 2`):
  "rows 23: RED 23, GREEN 0, apart 0, EXIT 0, faults 0, timeouts 0". Each read by its failing test and first E line
  (said.txt, not committed): b3 and r1 both at the NOT HELD UP assertion, `assert [] == [('ex-operato...dle 180 min')]`
  - the finish check's pass-over and last_work_end's skip each seen; s2 at the install test's rc assertion, its
  output "Step 1 - waiting until all the roles are idle." (NIT 1).
- The case under the plist's environment (LOW 1 of the plan; the builder's case-plist.sh re-made from the frozen copy,
  with no delete): a scratch project pinning c7d3dbc through the build's own shim and root agents.sh, run as
  `env -i HOME PATH=<the plist's> /bin/bash agents.sh --cpu-watch`, real `top`. A reading at 00:13:14 (47.57% idle),
  one at 00:14:07 (69.76%), each rc 0 and kept; a hand run 8 s after the second: "not kept - 8 s after the last, under
  45", the state unchanged (`--status` before and after); `--dry-run` the same. LOW 2's least gap holds on the job's
  own path.
- My mutation at a new decision with no row (R2): m1, run()'s catch of another project's refusal
  (`except ValueError` to `except ZeroDivisionError`), alone through mutate.py: GREEN on the rows' selection, and
  GREEN over the whole of tests/test_cpu_watch.py and tests/test_board.py (NOTE 1).
- The lane check over a1f30b0..c7d3dbc as mishmeret-builder, `--because "Board #80 A"`: 14 paths, PASS;
  manifest.json outside the lane on #80 A. Run from a clone: no roster there, so no name was checked (land.py's own
  check at the landing runs with it).

## The plan's parts (R64)

In the build, each read against the revised plan:
- Design 1: cpu_watch.py - a pair 45-150 s (`LEAST, MOST`), a reading under 45 s not kept; on and off each at two;
  a failed read breaking the pair; the fifth telling the operator once, `starts=True`, no notice (NOTE 5); the lock
  as budget_notice's (NIT 1); the busiest three with their folders, home as `~` (NOTE 3); `--status`, `--dry-run`.
  The notice's words leave out the plan's "(~/work/CLAUDE.md, "Machine load")" (NIT 2).
- Design 2: `board.notice()`, `"notice": true`; the copy through `_send_out`, which gains `**extra` (NOTE 1); `send`
  still refuses "cpu-watch" (the test's `unknown role 'cpu-watch'`).
- Design 3: `due()` passes `notices=False`; its finish check passes over an unread notice (found in the build, row
  b3); `rings()` says "notice #N"; `role_usage.RUNG_NOTICE` skipped by last_work_end and read as no request by
  `_kind`; the pi role's cost said in docs/REFERENCE.md. No reader but board.py and the new RUNG_NOTICE parses
  the ring's words (`git grep "message #\|for you - \|not the reviewer"` over mishmeret/ at c7d3dbc).
- Design 4: the plist runs `$DIR/agents.sh --cpu-watch`; agents.sh execs the pinned cpu_watch.py right after
  agents-lib.sh, before the rest of agents.sh; the install refuses with no key (`cpu_watch.py --check`);
  `--remove-cpu-watch`; an unknown `-` option refused before the morning run. config.py: `cpu_watch` optional,
  each `also` a role of a project in `projects`.
- Files: each in the diff; the role_usage and agents-morning.sh tests in tests/test_board.py and
  tests/test_cpu_watch.py, as "## The build" says; tests/test_config.py's sample gains the key.

Owed, by the plan's "After the landing, in this order" (not the builder's): 1. mishmeret-operator's own pin move
with `cpu_watch` in the same commit, R50 run there - this role checks it as its own piece (R58); 2. the install and
the loop dropped; 3. girsa-operator's accept list (until then the copy is refused and said - refused.py, below); 4.
the reviewer's line in ~/work/CLAUDE.md.

## Findings

NOTE 1 - The catch of another project's refusal has no test. m1 is GREEN over both test files. Its effect, run on
copies (`refused.py`: one real run of each tree's cpu_watch.py, a placeholder project whose `also` Board accepts
nobody, the state holding a reading of 9% 60 s before and a stand-in `top` reading 10%): with the catch, rc 0 and
"not sent to Bproj/b-operator - Bproj does not take messages from Example/cpu-watch ..." on stderr; without it, rc 1
and a traceback. The six local notices and the state are the same in both, since `also` is sent last. If never
fixed: a change that drops the catch goes unseen, and the job then exits 1 at each change until Girsa's accept lists
cpu-watch - and with two `also` projects, a refusal from the first would keep the second from its copy. Asked: a
refusing `also` project in the tests, and a row.

NIT 1 - The install test's "no morning run" assertion cannot fail: it looks for "step 1" and "waiting for", and the
morning run prints "Step 1 - waiting until all the roles are idle." (agents-morning.sh:569 at c7d3dbc; s2's own E
line). The rc assertion before it carries s2.

NIT 2 - The notice's first words: the plan's design 1 gives "LOW RESOURCE MODE ON, from the CPU watch
(~/work/CLAUDE.md, "Machine load"): CPU idle X% at T and Y% at T2."; the build writes "... from the CPU watch: CPU
idle ...", the rule's home left out.

NIT 3 - `cpu_watch._home` is the fourth copy of one line: setup_project.tilde, role_guard._home_as_tilde and the
lambda in board.facts_report (R5).

## Net lines and the search (R54)

mishmeret/: +289 -13, net 276; tests/: +206 -1. Searched: a CPU reader (`git grep "top -l"`: none before this); the
lock (budget_notice's pattern, used); the cross-project write (`_send_out`, used); the launchd install (the watch's
plist block, followed as the script's other three are); a home-as-`~` helper (NIT 3).

Probes and outputs: `<scratchpad>/bld/` (case-plist.sh, refused.py, mut-mine.json, the drill's
2026-12-21-c7d3dbc.json); kept in keep's c10/.

## The round at 7307458 (#1609)

builder-cpu-watch-round at 73074589697ecd0ea9c1a57376e54b2466f2a4d7, one commit on main 7091385 (the build landed
ed2564f..8f6dedf, V371). Verdict: READY TO LAND, no finding.

- NOTE 1, fixed: test_another_project_refusing_the_watch_is_said_and_the_rest_are_sent lists Cproj (accepting
  nobody) before Bproj; it reads the job's line, rc 0, every local notice, Bproj's copy and the state. Its row c12 -
  my m1 - is RED there, its E line the job's own `ValueError: Cproj does not take messages from Example/cpu-watch`.
- NIT 1, fixed: the check reads "Step 1", the morning run's own first words (agents-morning.sh:569 at c7d3dbc). s2 is
  RED at the rc assertion before it, as before.
- NIT 3, fixed: `from setup_project import tilde`, the copy gone; c9 re-pointed and RED. setup_project's import runs
  only constants and two imports (link_skills, pi_start) that run only constants; the job runs under the plist's
  environment with it (case-plist.sh at 7307458: two readings kept 53 s apart, a hand run 9 s later not kept, rc 0
  each).
- NIT 2, kept as built, its reason in the plan's "## The build": the code ships to every project, ~/work/CLAUDE.md is
  one machine's file. Taken.
- Runs on clones at 7307458: the frozen gate 471 passed (the builder ran three files); the drill, `--only
  notes/cpu-job/mutations.json`, "rows 24: RED 24, GREEN 0, apart 0"; the lane check over 7091385..7307458 as
  mishmeret-builder, 4 paths, PASS (no roster in the clone). Net code lines: cpu_watch.py +2 -6.
