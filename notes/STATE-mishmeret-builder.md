# mishmeret-builder - current state

Rewritten in place when a piece lands and at the end of a session; the log is `notes/LOG.md`, by item.

## Built, on main (main 93798aa; Mishmeret's pin 9e28def)

- To 2026-12-02, by the log (M01-M34): the guard alone, the terminal adapter, a project's setup, every tool through the
  guard; the relationships plan's steps 1-4 and step 5's first half; the watch; Mishmeret's own finish; the lane
  check's `--range`/`--plan`; the watch's finish only in its own pane; each project's tab icon (`favicon`, 2cfa795).
- LANDED, VERIFIED: land.py's release of main's hold (M36, e89683b); the tab icon's changing address (M37, ff15b11;
  DONE at Girsa's tab after its bump); the skills reach every start (M38, 6c22d2a; DONE at the normalizer's start).
- MISHMERET-REVIEW PART 2, the shipped review procedure (PLAN-REVIEW-SKILL.md, M39): VERIFIED (no findings),
  LANDED, code 2b5ec7a + bf26341. Told mishmeret-operator (#35: push, own pin), girsa-operator (Girsa's #4650: its
  bump), girsa-verifier (its table, role file after it). DONE when Girsa's pin passes it and its /review maps to it.

## In flight

- THE CHECK WRAPPER (notes/PLAN-CHECK-WRAPPER.md; M40, M41): branch `builder-check-wrapper` from main 93798aa. The
  build cdfcdd5 VERIFIED, LANDED-READY at 11a7996 (#40, 2bba018); the round on LOW 1, #46's rule and NIT 2:
  931e97f VERIFIED, LANDED-READY (30d517e), LOW 1-2 open: Board #24 (A land now, recommended; B fix and land; C
  fix, check, land), `board.py wait 24` running. Then: rebase on main, land --plan PLAN-CHECK-WRAPPER, tell
  mishmeret-operator and girsa-operator (its pin; its briefs' line naming the wrapper).
- Board #22 (widen the guard to every pipe into head or tail; A keep, recommended): `board.py wait 22` running.
- ONE LIVE READER (notes/PLAN-ONE-LIVE-READER.md; M42): branch `builder-one-live-reader` from main a3e71ff, plan and
  build a21042f (conditions 1-6, the plan review f174f85's LOW 1-4 and NIT 1-2 taken; r1-r17 RED, 267 passed), with
  mishmeret-verifier for the build's check. Its log and state lines live on this branch, which lands first.
- `builder-no-tmux` (3b522c3, over main 1ce1693): HELD by the reviewer; its M36 and lesson are on main: drop them
  at its rebase.

## Next, in order (mishmeret-operator's #49, the reviewer's answers of 2026-12-06; Board #17-#20)

1. The check wrapper landed (above).
2. ONE LIVE READER landed (above). #47's faults kept apart (not readers; the plan says so).
3. PI, two pieces (notes/design/pi-first-class-2026-12-06.md, conditions 1-14; 14: the brief through the agent
   file's body, one pi start line): the plan written again in pieces, each on a named role (mishmeret-verifier's
   a3e71ff, NOT READY, MEDIUM 1-7); which role runs pi first is the reviewer's, on the Board.
4. UV after pi: the plan written again on #19-#21 (review 93b5829 NOT READY, MEDIUM 1-3); conditions 1 and 6 stand
   (#21 A: UV_PROJECT_ENVIRONMENT in settings.json `env`, a `uv lock --check` project test); README.md:119.
5. The push skills (#31: the first project's push rules into mishmeret-push-and-pin); the `#item-N` links (#14:
   goToQA, board_server.py:464-469); #10 open -t (notes/design/board-open-file-2026-12-02.md:58-71); the
   dangerous-open rule (notes/design/guard-open-2026-12-02.md, conditions 1-9, with 7).
- Turn not set: the watch faults (O06's `_new_work`, board.py:711; #47's `at_shell` and `start_bounded`);
  girsa-architect's audit findings 2, 4, 5 (M31).

## Waiting on the reviewer's own word

- Each project's `projects` entry (step 4's channel); step 5's second half - the first project's config moving
  ~/work/mishmeret and the normalizer to `guard.foreign` (198 commands on its record newly refused).
- The normalizer's steps for the skills (message #22's (3), to mishmeret-operator): its own reviewer's word.
- Whether mishmeret-verifier's brief points to mishmeret-review (asked in #35).

## The scratch

- 12-03's (`<scratch root>/-Users-<user>-work-mishmeret/0852f4ff-...`, `f7ef4dab-...`): DISPOSABLE (the measure's
  scripts and rows in notes/check-wrapper/; r45/'s extracts are made again by extract.py).
- The 12-01 session's (`.../-Users-<user>-work-mishmeret-builder/69619e2c-.../scratchpad/`): KEPT se/, gaps/,
  probe/, mut7/run.py, r45s5/, bg/ (no-tmux's).

## Open

- The guard: `git $c` refused as "an alias or an add-on" (#3780 NOTE 1). READS_OUT's comment holds for archive alone.
  Every git write pays foreign_tree's git calls, unmeasured. It expands a variable the command does not set from its
  own environment. The in-place rule reads no find's -exec or a subshell's cd; `--tools` no user-scope agent file. A
  GIT_INDEX_FILE from a variable taken as temporary. `export GIT_DIR=` and eval not read; the file tools' edits into
  another role's worktree not refused. PREFIX and TMUX_PREFIX two copies. The piped-check rule misses `echo $(pytest |
  tail)`. A branch checked out nowhere is no one's.
- The ref hook: an operator's subagent has its rights; a tag made on origin elsewhere fails a plain fetch; Linux,
  Windows and reftable unmeasured.
- Under launchd the night run's layout start exits 1 (term_attach, agents-morning.sh:474's exec; #3810 NOTE 1).
- An unreadable `claude agents` reads every started role "Gone". The page's list times are 12-hour with seconds.
- The guard-measure skill is the operator's lane. The Board's `--waiting-for` takes this config's roles alone.
  setup_project.py writes no finish parts. At the next touch: mishmeret-landing's SKILL.md line 8; role_usage.py :3,
  :28, role_sessions.py :9 (claude_projects); role_usage.py takes `--help` as its day.
- land.py: a stop's signal during the release unmeasured.
- link_skills.py: a crash leaves `.<skill>.<pid>.tmp`, which the ignore line does not cover (mishmeret-verifier).
- Not measured: pi, the skills on Windows, Linux; the night and morning runs as changed. A `!` command bypasses the
  hook. A required config key cannot be added or renamed (M05).
