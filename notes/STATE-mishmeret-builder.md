# mishmeret-builder - current state

Rewritten in place when a piece lands and at the end of a session; the log is `notes/LOG.md`, by item.

## Built, on main (main 885d3bf)

- To 2026-12-03: the log's M01-M39 (mishmeret-review part 2 DONE when Girsa's pin passes it).
- THE CHECK WRAPPER (notes/PLAN-CHECK-WRAPPER.md; M40-M41, M43): LANDED 0d0fe56..0478db2. DONE when Girsa's pin
  passes it, its START_HERE and briefs name the wrapper, and the Board's piped refusals fall.
- ONE LIVE READER (notes/PLAN-ONE-LIVE-READER.md; M42-M43): VERIFIED (28d40cf, NOTE 1), LANDED f30f9f8..20c487c on
  2026-12-06. Told mishmeret-operator. DONE when each project's pin passes it; pi's rows joined running() (piece 1).
- PI PIECE 1, a pi role on call (notes/PLAN-PI-FIRST-CLASS.md; M44): LANDED 0f9deff..2736b71 on 2026-12-07; the
  case's round on V46 (HIGH 1, the presence folder made; LOW 1, send's words) VERIFIED (V47), LANDED ..dac2a913, gate
  305. Untested: the morning's step 2. Open: V47 NIT 1, send's "or starts it" holds only on call; NOTE 2, the
  cross-project send still asks a pi sender for SendMessage; NOTE 3, a failed presence write is silent. Board #25's
  NOTE 1 open.
- PI PIECE 2 (notes/PLAN-PI-PIECE2.md; #30 B, #31 A): LANDED 396eba9..a962226, gate 313.
- #29 A, A RUNNING SESSION'S RUNNER (notes/PLAN-LIVE-RUNNER.md): VERIFIED (V54, no findings), LANDED
  a1ee85a..017e3c4, gate 322; piece 2's NIT 1 in it. Told mishmeret-operator.
- THE PUSH HOLE (message #67, done; notes/PLAN-GUARD-WRAPPERS.md): one WRAP list before git, tmux, pkill, wezterm
  and a piped check; V55's round (MEDIUM 1, a parse doubling per repeat) VERIFIED, LANDED ed65f55..885d3bf, gate 323.
  Told mishmeret-operator, for girsa-operator too (Girsa's pin 93798aa has the hole). Open: V55 NOTE 3's wrappers.

## In flight

- `builder-no-tmux` (3b522c3): HELD by the reviewer; drop its M36 and lesson (on main) at its rebase.
- THE TIME AND THE CORNER (messages #68, #70, planned and built together), `builder-time-corners`: the plan drafted
  with its case (notes/PLAN-TIME-AND-CORNERS.md); waiting on Board #32 (the time line's rate) and #33 (who changes
  the briefs and log heads), http://127.0.0.1:8451/; then the verifier's plan review.

## Next, in order (the operator's state, on the reviewer's word)

1. #68 with #70, on #32 and #33's answers. Then ~/Downloads' rule (message #66; the case and rule 45 first). Its
   case, read: Girsa's record has 648 commands naming ~/Downloads - 207 `ln -sf` making a link there (the roles'
   hand-over of a file to the reviewer, a name re-pointed at a revised draft) and 6 `rm` of a role's own file there;
   Mishmeret's 7. #66's rules 2 and 4 as worded would refuse them: the plan's question, a role's own link vs the
   reviewer's file.
2. UV after pi: the plan written again on #19-#21 (review 93b5829 NOT READY, MEDIUM 1-3); #21 A:
   UV_PROJECT_ENVIRONMENT in settings.json `env`, a `uv lock --check` project test; README.md:119.
3. The push skills (#31: the first project's push rules into mishmeret-push-and-pin); the `#item-N` links (#14:
   goToQA, board_server.py:464-469); #10 open -t (notes/design/board-open-file-2026-12-02.md:58-71); the
   dangerous-open rule (notes/design/guard-open-2026-12-02.md, conditions 1-9, with 7).
- Turn not set: the watch faults (O06's `_new_work`, board.py:711; #47's `at_shell` and `start_bounded`);
  girsa-architect's audit findings 2, 4, 5 (M31).

## Waiting on the reviewer's own word

- Each project's `projects` entry (step 4's channel); step 5's second half - the first project's config moving
  ~/work/mishmeret and the normalizer to `guard.foreign` (198 commands on its record newly refused).
- The normalizer's steps for the skills (message #22's (3), to mishmeret-operator): its own reviewer's word.

## The scratch

- This session's (`/private/tmp/claude-501/s/923687512282/scratchpad/`): DISPOSABLE - extracts, decisions, the
  probes' outputs.
- The 12-01 session's (`.../-Users-<user>-work-mishmeret-builder/69619e2c-.../scratchpad/`): KEPT se/, gaps/,
  probe/, mut7/run.py, r45s5/, bg/ (no-tmux's).

## Open

- The guard: `git $c` refused as "an alias or an add-on" (#3780 NOTE 1). READS_OUT's comment holds for archive alone.
  Every git write pays foreign_tree's git calls, unmeasured. It expands a variable the command does not set from its
  own environment. The in-place rule reads no find's -exec or a subshell's cd; `--tools` no user-scope agent file. A
  GIT_INDEX_FILE from a variable taken as temporary. `export GIT_DIR=` and eval not read; the file tools' edits into
  another role's worktree not refused. A branch checked out nowhere is no one's.
  The piped-check rule misses `echo $(pytest | tail)`. A check's taught line keeps a retry
  loop's `while`/`until`/`{` (9 of 5,205, exit 127). The check-status rule passes `bash -c "<check>"; git commit`.
- One live reader's search test misses `"$CLAUDE" agents`, an f-string command, a command in a variable (NOTE 1,
  28d40cf); its docstring should name them.
- The ref hook: an operator's subagent has its rights; a tag made on origin elsewhere fails a plain fetch; Linux,
  Windows and reftable unmeasured.
- Under launchd the night run's layout start exits 1 (term_attach, agents-morning.sh's exec; #3810 NOTE 1).
- The page's list times are 12-hour with seconds. A list unreadable at the page's first read shows no states.
- The guard-measure skill is the operator's lane. The Board's `--waiting-for` takes this config's roles alone.
  setup_project.py writes no finish parts. A project set up before the check wrapper has no `.claude/check.py`: its
  refusal teaches the pin's path, stale at the next pin move; no pin bump adds it (V44's NOTE 2). At the next touch: mishmeret-landing's SKILL.md line 8 and its `--plan` (a
  path); role_usage.py :3, :28, role_sessions.py :9 (claude_projects); role_usage.py takes `--help` as its day.
- land.py: a stop's signal during the release unmeasured. link_skills.py: a crash leaves `.<skill>.<pid>.tmp`.
- Not measured: pi, the skills on Windows, Linux; the night and morning runs past stubs. A `!` command bypasses the
  hook. A required config key cannot be added or renamed (M05).
