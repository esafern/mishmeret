# The brief core's gate: no core for a project without its parts (Board #125 A)

mishmeret-builder, 2026-12-20. Asked by mishmeret-operator's REQUEST #1541, on the reviewer's #125 A (first in the
builder's order, ahead of the CPU watch and the guard gaps). The design is mishmeret-architect's
notes/design/brief-core-guard-alone-2026-12-20.md (ded9a6f; its #1536), on mishmeret-verifier's MEDIUM 1 of its NOT YET
on the core's step 2 text (#1533; notes/reviews/brief-core-text-2026-12-20.md). What waits on it: the operator's step 2
(eeb54c1 and its round 0db9b6a, branch operator-brief-core), rebased onto this landing.

## The case

The shared core (mishmeret/briefs/core.md and four kind sections, shipped by step 2) tells every role to run
board.py and land.py. A project that took the guard alone has neither. Run by me on a scratch project, with the step 2
commit 0db9b6a's code (`git archive 0db9b6a mishmeret LESSONS.md`). The project was written by main's
setup_project.py `--project ga --operator ga-operator --role ga-builder=<wt> --commit 0db9b6a --sessions --write`.
Its config keys: agent_files, guard, launchd_prefix, mishmeret_commit, night, operator, project, repository, roles,
start_reads, state_dir, tmux_conf, tmux_session, transcripts. It has no board part and no landing part. The scripts
are in the session's scratch (gate/case.sh, and the commands below):

- SETUP wrote `notes/BRIEF-ga-builder.md` with "START READS: .claude/briefs/core.md, .claude/briefs/LESSONS.md", and
  `board_hook.py --core` and `--brief` entries into .claude/settings.json.
- THE LINKER, the pin's link_skills.py on the project (rc 0), linked core.md, LESSONS.md, architect.md, builder.md,
  operator.md and verifier.md into .claude/briefs/. A guard-only config with no sessions part (case.sh's) gets two of
  the five skills (push-and-pin, review), setup's three: the skills' parts rule exists, and the core does not take it.
- THE CHECK, on setup's project (proj2; case.sh's own check runs stopped at ModuleNotFoundError under `python3 -I`),
  with the builder's brief replaced by one of the project's own that names no core: the pin's
  `start_reading_report.py --check`, rc 1, and with `--pin-core`, rc 1, each "FAULT ga-builder: its START READS line
  does not name the shared core, .claude/briefs/core.md".
- THE HAND-BACK, the pin's core_back for ga-operator (what `board_hook.py --core` hands at a compaction): 6,973
  characters, with 13 mentions of board.py or land.py.

Reach: every project set up as the README's "The guard alone" and TUTORIAL.md's section 5 describe, from the first pin
that ships core.md. None on this machine today (the architect read the three configs: Mishmeret and Girsa have every
part; Norm gains land and start_reads at its step 3, and its pin links no core).

## The change (the architect's (a), its conditions 1-5)

1. ONE DEFINITION, in config.py beside PARTS: `CORE_PARTS = ("board", "landing", "sessions", "start_reads")`, and one
   function, `lacking(parts, cfg)`: the parts of `parts` the config lacks, each read as PARTS' own rule reads it
   (its first field in the config: a part is all its fields or none). link_skills.taken's own reading of a part
   (link_skills.py:33) calls it too, so the parts are read one way. The skills' table, link_skills.NEEDS, stays where it
   is (the architect's note: one table is my choice); the core's row is CORE_PARTS, in one place.
2. EACH READER CALLS IT, and where a part is lacking:
   a. link_skills.link_briefs(top, cfg) links nothing and removes each `.md` link it made before, each removal
      naming the parts lacking ("briefs: core.md needs parts this config lacks (board, landing) - its link removed"),
      as link() says for a skill. main() passes the config it already loads; cfg None loads it (the tests' calls).
   b. config.core_parts gives ([], []), so board.py's miss rules take no head from the core, and the hand-back says
      one line, config.no_core()'s: "No shared core for this project: its config lacks the board, landing parts the
      core needs (config.CORE_PARTS) - nothing more to read." The pin-with-no-core line stays as it is. The line is
      given by board_hook.back's `--core` branch BEFORE it imports start_reading_report (the verifier's LOW 1: that
      module reads start_reads at import, so without start_reads the hook said "No shared core handed back after the
      compaction (ConfigError ...): read your shared core again now"); core_back gives it too, for a project with
      start_reads and another part lacking.
   c. start_reading_report.report takes no core, by the link or with --pin-core, and says one line naming the parts
      lacking. No brief is faulted for not naming the core or a kind.
   d. setup_project.brief_parts writes no template and no `--core` entry, and says which parts are lacking and "then
      run this again", as it does for start_reads. The board_hook shim and the `--brief` entry are written as now:
      handing back the project's own brief needs start_reads alone.
3. NOT CHANGED: the core's text (condition 4, the operator's); a sizes part (the architect's note: a value the core
   names, not a tool); a core split by part (not recommended, no project asks).

## Files

- mishmeret/config.py: CORE_PARTS, lacking(), no_core(), core_parts' gate.
- mishmeret/board_hook.py: back()'s `--core` branch asks no_core() before its import (LOW 1).
- mishmeret/link_skills.py: taken() through lacking(); link_briefs(top, cfg) gated; main() passes the config.
- mishmeret/start_reading_report.py: core_back's line; report()'s gate and line.
- mishmeret/setup_project.py: brief_parts' gate.
- tests/test_shipped_skills.py: the new test (below); the link_briefs calls keep the placeholder config, which has
  every part.
- tests/test_board.py: test_the_shared_core_and_the_brief_come_back_by_their_own_entries_with_no_board_part (:3396)
  splits as condition 3 says: its `--core` assertions on a config with the four parts; its `--brief` ones, and the check
  that `--core` imports no Board module, keep the config with no Board part. Named to the operator at the landing,
  since its step 2 changes the same file (_miss_project, the hook run near :3463).
- tests/test_setup_project.py (found in the build, not named before it): setup's guard-alone runs expected the
  templates and the `--core` entry; now the shim and `--brief` alone, the parts said, and no fault from the report.
  The template path and the pin-with-no-core path run on a kept config with the four parts, as a pin move in a
  project that has them reaches them.
- README.md ("The shared brief core") and docs/REFERENCE.md ("The guard alone", and THE SHARED BRIEF CORE at
  :516-536: the linker, `--core`, setup's entry and template, the report's faults): which projects get the core
  (LOW 2).
- mishmeret/skills/mishmeret-push-and-pin/SKILL.md step 8 (:40-46): the briefs are checked against the new pin's core
  only where the config has the core's parts; that skill needs no part, so a guard-alone operator reads it (LOW 2).

## Tests

- ONE TEST WALKS THE PARTS (condition 3): a scratch core (core.md and a kind file) and a placeholder config. With the
  four parts, each reader finds the core: the linker links it, core_parts gives it, the report faults a brief that
  does not name it, brief_parts writes a template and the `--core` entry. Then each of the four parts left out in
  turn: no link (and the earlier link removed, the parts named), core_parts itself ([], []) (the verifier's NOTE 2:
  core_back calls lacking() for its words, so its line alone would not see core_parts' call taken out),
  `board_hook.py --core` run by its entry as the hook runs (its one line, start_reads lacking included: LOW 1), no
  fault and the report's line, no template and no `--core` entry, the `--brief` entry still written. The report and
  setup's check need start_reads and sessions to run at all, so start_reads' turn asserts them as they run without
  it (setup's paste line; the report is not run).
- RED WITH EACH CALL TAKEN OUT: one mutation row per call - the linker, core_parts, core_back, board_hook's branch,
  the report, setup - each red at that reader's own assertion and no other (THE MUTATION RED FOR ANOTHER REASON).
  One more: lacking() reading a part as present always.
- THE CASE AGAIN, on the built code: gate/case.sh's runs with this branch's mishmeret/ and a scratch core: no link,
  no fault (rc 0), no template, the hand-back's one line. And with the four parts, as before.
- The whole suite, before the verifier.

## Questions

None for mishmeret-architect: its conditions answer each. One choice of mine, named for the review: link_skills.NEEDS
is not merged with CORE_PARTS into one table (the architect left it to me); the shared part is lacking().

## The build (9efbcd7)

- The walk: tests/test_shipped_skills.py, test_the_core_reaches_a_project_only_with_its_four_parts_at_every_reader. The
  report is not run where sessions or start_reads is lacking: it stops at ConfigError without sessions (measured by
  running it there) and reads start_reads at import. Setup's git call for the pin's hook is stood in for, so the test
  needs no repository (the mutation copies have none).
- The mutation rows (guard-measure's mutate.py, the scratchpad's gate/mutations.json, `-k four_parts -x`): baseline
  passed; seven RED, each at its own reader's assertion - the linker ('board', ''), core_parts ('board',
  'core_parts'), core_back ('board', 'core_back'), board_hook's branch (start_reads: "No shared core handed back after
  the compaction (ConfigError ..."), the report (its lines lack the parts' line), setup (a template written), lacking()
  finding nothing (at the linker).
- The case again (gate/case-after.sh, this branch's mishmeret/ with 0db9b6a's core files, setup's --sessions project
  with no board or landing part): setup wrote the `--brief` entry alone and said "the config lacks the parts the shared
  core needs (board, landing)"; the linker linked nothing (rc 0); the check, plain and --pin-core, rc 0, its one line;
  the hook's `--core`: "No shared core for this project: its config lacks the board, landing parts ...".
- The whole suite at the build, before its commit: 457 passed (main's own count not run today).
