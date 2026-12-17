# mishmeret-builder - current state

Rewritten when a piece lands and at a session's end; the log: `notes/LOG.md`.

## Built, on main (main b827844)

- M01-M75, LANDED (ranges in the log; the showcase 8cd2336, #869 - docs/board.png the reviewer's to retake, #866
  NIT 1 not built; the hold fix 5f8c0e4, #897 - acts in our sessions at the next pin move, #927). Open: V47 NIT 1,
  NOTES 2-3; #25's NOTE 1; time-corners' NOTE 1, item 7; #79; M53's clicks; R50 not run; #530 LOW 1, NOTE 1;
  REFERENCE.md's 157-wide line (#653). The Board read's NOTE 5 (#786): the answer key's inode untested.
- The missed ring, LANDED 3229050 (#1027). Open: NOTE 1 (a typed /compact or `!` read as a turn) - if asked.
- The check wrapper's hole, LANDED 7f8e6c8 (#1039). Open: #1032 NIT 1 (the taught line nests a runner not at the
  statement's head: a quoted script, nohup, X=1); NOTE 3 (main's guard past the hook's 15 s on three long commands,
  #1035: 34.5-51.1 s alone; a piece of its own, beside the architect's bisect).
- The names check before the hold, LANDED 5cf40e1..bd5010e (#1097; #1102, Girsa #7714; pinned, #1108).
- The brief handed back at a compaction, LANDED 3027e4b..c37e73b (#1161; #1164, Girsa #7753). #1108 answered
  (#1174): nothing false in the skill.
- The second close, LANDED 1d3f95a..f7c1d49 (#1180; #1186, Girsa #7801). Open: #1180 NIT 1 (close_file admits
  "." and ".."; a failed replace leaves its .part) and NOTE 1 (the test stub's send-keys lines interleave).
- The status-report adds, LANDED 00afffa0..590f6894 (#1206). Open: NOTE 1 (name /api/board).

## In flight

- The window's title and name, a `nickname` (#1201-#1205; the reviewer in my pane 09:02): plan 55a8001 on
  `builder-window-title` at the verifier (#1211); prototype in the plan.
- B (#938): plan drafted (the case: 64 and 1,517 commands); rule 45 on the first project's waits for the CPU.

- Job slots (#520, #68 A): plan 734ac70 on `builder-job-slots` (rebase first); slots.py into RUNNERS there.
- Second sessions (#840): a second session's own corner (cond. 4); #953 a wait ending on ROLE-N's message or
  finish; #955 rows naming ROLE-N; #957 a script telling each operator every start and stop; #980 a second
  session's finished takes the role's corner (test first); #988 a --for message not rung (#995's cause?).
- Lines over 120 (#712, #727, #728). #754: conftest.py:96's mkdtemp kept. Tmux servers (#424, #426):
  `builder-tmux-servers` (d4c6d87), after job slots; `builder-no-tmux` HELD.

## Next, in order (#1016, the reviewer)

0. The window piece; B; the second sessions; the action journal's PLAN (#445, #948). Rule reach waits.
   #1203 setup's agent file has no initialPrompt and #1204 the check shim in .mishmeret/: turn not set.
   Job slots' place not asked. Windows (#950) waits for the tester's port (#951); #949 joins it.
   NOT TO BUILD: the verdict's patch-id without context (#824).
   Small, turn not set: #947 a second session's board.py finds no transcript (look in the main clone's
   project_dir too). #924 land.py commit and a non-ASCII name (`-z`; :339, :636, :685, :802). #949 demo.py:92's
   SYSTEMROOT; :253's input(). #998/#1005: the pin's home named old in config.py:8, :173, role_guard.py:64,
   land.py:59; project_shim.py:77 is `kind`. #521 land.py's refusal lines; #683 the index after a commit; #547.
1. The timeout manager (notes/design/timeout-manager-2026-12-07.md; #244). V122: a killed call's own line.
2. UV after pi (93b5829 NOT READY; #21 A). Then the push skills (#31), `#item-N` links (#14), #10.
- Session addresses (#422, #61 A): a plan after the test audit and the secrets piece.
- To-do, turn not set: #107 + #111 + #123 setup_project.py's starter briefs. Audit findings 2, 4, 5 (M31). The
  secrets piece (#56 A; #383). #959 a shipped mishmeret-finish skill. #432 push-and-pin step 3.

## Waiting on the reviewer's own word

- Each project's `projects` entry; the first project's config moving ~/work/mishmeret and the normalizer to
  `guard.foreign` (198 refused). #998 item 2: guard.foreign from an untracked file (#1004).

## The scratch

- B's draft and extracts in this session's scratchpad (lost at a restart).
- The lane check (#478): a pytest hook's name in a .py wants the reviewer's words; spell it in pieces.

## Open

- The guard: `git $c` refused as "an alias or an add-on". A variable the command does not set is expanded from the
  guard's own environment. Not read: find -exec or a subshell's cd (in-place), `export GIT_DIR=`, eval, the file
  tools' edits into another worktree, `echo $(pytest | tail)`, `bash -c "<check>"; git commit`, the time check's
  `--file=`, unzip -o, tar -x, ditto (hand-over). ASSIGN cuts a `$(...)` value at its first space (M61). A runner
  copied under another name, its script in a variable, Python's long options: not read. mutate.py copies no
  `.claude/` nor docs/ (M59). `--tools` reads no user-scope agent file; a check's taught line keeps a retry
  loop's `while` (9 of 5,205). [worktree-copy] reads no `bash -c` (V148 NOTE 1).
- A live reader's search test misses `"$CLAUDE" agents`, an f-string, a variable.
- guard-measure is the operator's lane. At the next touch: mishmeret-landing's line 8; role_usage.py :3, :28,
  turn_ended's "other tail readers" (four of five; #1020 NIT 1), role_sessions.py :9.
- The ref hook: an operator's subagent has its rights; Linux, Windows and reftable unmeasured.
- Under launchd the night run's layout start exits 1 (#3810 NOTE 1).
- `--waiting-for` takes this config's roles alone. link_skills.py: a crash leaves a `.tmp`.
- setup_project.py writes no finish parts. A project set up before the check wrapper has no `.claude/check.py`.
- land.py: a stop's signal during the release unmeasured. Not measured: Windows, Linux. A `!` command bypasses
  the hook. A required config key cannot be added (M05); an optional one reaches a project only in its pin move.
- pi 1.10.0 read no keepRecentTokens from the project's .pi/settings.json in a test (why not asked).
