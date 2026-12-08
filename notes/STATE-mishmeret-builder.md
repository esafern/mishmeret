# mishmeret-builder - current state

Rewritten in place when a piece lands and at the end of a session; the log is `notes/LOG.md`, by item.

## Built, on main (main ed3b020)

- To 2026-12-07: the log's M01-M50 (pi pieces 1-2, the push hole, the time and corners, #79, #81, #86, #83). Open
  from them: pi piece 1's V47 NIT 1, NOTE 2, NOTE 3; Board #25's NOTE 1; V55 NOTE 3's wrappers; time-corners' NOTE 1
  and item 7's week-after measure (about 2026-12-14); #79 wezterm unmeasured live.
- #96 the time check reads every Board message file: LANDED f3169e8e..6c6ac803 (V89, V92 matched; M51).
- #66 ~/Downloads (`guard.handover`; Board #34 A): LANDED a276aa18..ed3b0206 (V94, round V95; M52). Its key goes
  into each project's config IN the pin-move commit (an older config.py refuses it): told mishmeret-operator (#120),
  with Girsa's notice; V94 NOTE 2 checked at that move.

## In flight

- `builder-no-tmux` (3b522c3): HELD by the reviewer; drop its M36 and lesson (on main) at its rebase.

## Next, in order (the operator's #105, #109, on the reviewer's word)

1. The watch faults (5a): O06's `_new_work` (board.py); #47's `at_shell` (a pager hides the pane's command) and
   `start_bounded` (stamp before the start, a lost start blocks ten minutes). In the same round, #117, the Board's
   links: Board #35 B (--accent #6ab0ff / #0b57d0 every link, visited too, hover underline; girsa-ui-steward's
   shots after); the history title "Mishmeret history - <role>, session of <time>"; one named window; no "whole
   message" link without history (V93). And #124 (the reviewer's "go. and the guard enforces
   it. mid-turn sendmess only when the message is marked URGENT:"): every message on the Board, the watch rings it
   for every pair and runner (rings() is pi-only today); routine SendMessage copies stop (send's reminder, the
   briefs); the guard refuses a SendMessage not beginning "URGENT:"; #125: the four briefs say the rules, in the
   same landing (Girsa's at its pin move). Plan: #N required?; a watch off; two pins.
2. #102: land.py's gate takes the project's Python from the config; land.py leaves a hold it did not take, and its
   output carries no hand-hold hint. Say how it meets PLAN-UV-SUPPORT.md item 3.
3. The architect's A12 guard gaps: a role's `claude -p` from a folder with no project settings; `rm -rf` of .pins and
   `worktree remove --force` of a pin pass for a non-operator.
4. The timeout manager (notes/design/timeout-manager-2026-12-07.md, conditions 1-14).
5. The guard keys `guard.sensitive_paths`, `guard.scripts` (Board #18 A): they stop a mistaken read, not a determined one.
6. UV after pi (review 93b5829 NOT READY, MEDIUM 1-3; #21 A). Then the push skills (#31), the `#item-N` links (#14),
   #10 open -t, the dangerous-open rule.
- To-do, turn not set: #107 + #111 - setup_project.py's starter brief and state per role kind, and a kept guard hook
  narrower than `*` said, never "as it is"; #123 joined (the reviewer's "y"): setup_project.py offers the board
  part and copies the board.py, board_server.py stand-ins; and a FAULT - a config with a board part and no sessions
  part fails /api/board (board_server.py:643 last_prompt -> role_usage.project_dir :34 -> Config.get raises), a
  test red without the fix. girsa-architect's audit findings 2, 4, 5 (M31).

## Waiting on the reviewer's own word

- Each project's `projects` entry; the first project's config moving ~/work/mishmeret and the normalizer to
  `guard.foreign` (198 newly refused). The normalizer's skill steps (#22's (3)).

## The scratch

- This session's (`/private/tmp/claude-501/s/923687512282/scratchpad/`): DISPOSABLE, but f86/ui-answer-5888.txt
  (girsa-ui-steward's answers for #117) goes into the plan.
- The 12-01 session's (`.../69619e2c-.../scratchpad/`): KEPT se/, gaps/, probe/, mut7/run.py, r45s5/, bg/.
- .pins was pruned to 9 (#109): an old pin is made in a copy, never in .pins.

## Open

- The guard: `git $c` refused as "an alias or an add-on". Every git write pays foreign_tree's git calls. A variable
  the command does not set is expanded from the guard's own environment. The in-place rule reads no find -exec or a
  subshell's cd. `export GIT_DIR=` and eval not read; the file tools' edits into another role's worktree not refused.
  The piped-check rule misses `echo $(pytest | tail)`; the check-status rule passes `bash -c "<check>"; git commit`.
  The time check reads no `git commit --file=` nor an attached `-F<f>` (V89 NOTE 3; none on the record). The
  hand-over rule reads no find -delete, unzip -o, tar -x, xargs, an interpreter's writes, ditto, dd.
  guard-measure's mutate.py copies no `.claude/`. The demo with no `claude` CLI unmeasured. `--tools` reads no
  user-scope agent file; a GIT_INDEX_FILE from a variable is taken as temporary; a branch checked out nowhere is no
  one's; a check's taught line keeps a retry loop's `while`/`until`/`{` (9 of 5,205).
- One live reader's search test misses `"$CLAUDE" agents`, an f-string, a variable.
- The ref hook: an operator's subagent has its rights; Linux, Windows and reftable unmeasured.
- Under launchd the night run's layout start exits 1 (#3810 NOTE 1).
- The page's list times are 12-hour with seconds; a list unreadable at the first read shows no states. The Board's
  `--waiting-for` takes this config's roles alone. link_skills.py: a crash leaves `.<skill>.<pid>.tmp`. At the next
  touch: mishmeret-landing's SKILL.md line 8 and its `--plan`; role_usage.py :3, :28, role_sessions.py :9.
- The guard-measure skill is the operator's lane (rules.py only on the reviewer's words). setup_project.py writes
  no finish parts. A project set up before the check wrapper has no `.claude/check.py` (V44's NOTE 2).
- land.py: a stop's signal during the release unmeasured. Not measured: pi, Windows, Linux; the night and morning
  runs past stubs. A `!` command bypasses the hook. A required config key cannot be added (M05); an optional one
  reaches a project only in its pin-move commit (#66).
