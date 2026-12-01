# mishmeret-builder - current state

Rewritten in place when a piece lands and at the end of a session; the log is `notes/LOG.md`, by item.

## Built, on main (main 0d7a290, pushed; each verified by girsa-verifier, merged by girsa-operator)

- To 2026-11-30 (M01-M31), by the log: the guard alone (2327b0d), the terminal adapter (f31c0c7), a project's setup
  (108599f), every tool through the guard (84ea383). Not yet known: `ref_hook.py --install` again (girsa-verifier's
  NOTE 1 on 18920ce).
- THE RELATIONSHIPS PLAN (notes/PLAN-RELATIONSHIPS.md; the log's M32): step 1, each session's record (a065191); step
  2, each role's start and finish policy (9dc611e); step 3, Mishmeret's own operator, verifier and architect (19a2145;
  Mishmeret's own pin at 19a2145 with each role's `on_call`, 28f6824; their worktrees made); step 4, messages between
  projects (0d7a290). The first project pins 9dc611e.

## Now

- Main e143bbb (pushed): steps 1-4 and step 5's first half (the guard's foreign rule widened); the first project pins
  e143bbb, nothing foreign in its config.
- THE WATCH: the python fix 5a661b7 and Mishmeret's own pin to it (ca9c9ea), each VERIFIED, are on main and pushed.
  The watch was installed again at 15:17. Its passes log "no pane for it" while no "mishmeret" tmux session exists:
  launchd sets no TERM, so tput gave no size. THE FIX, `builder-watch-size` 5042fa1 (code 5e1a1f8; a 200x50
  fallback, tput's stderr kept), is VERIFIED (#3808) and LANDED-READY was sent. Each on the reviewer's word: the
  push, then Mishmeret's own pin to 5e1a1f8. Its first pass after that makes the session and starts
  mishmeret-verifier. girsa-operator's: restart the 8451 Board server (#3805 NOTE 1).
- ASKED BY THE REVIEWER: sessions without tmux (Claude Code's `--bg`; pi's RPC mode and its extension; WezTerm, built
  but unmeasured off macOS). Recommended as a plan with a measure of `claude --bg`, after this lands.
- WAITING ON THE REVIEWER'S OWN WORD, each: each project's `projects` entry (step 4's channel); step 5's second half -
  the first project's config moving ~/work/mishmeret and the normalizer to `guard.foreign` (198 commands on its record
  newly refused, each a write there; the normalizer has no operator session yet, so its move is the reviewer's to
  time).
- Mishmeret's roles under their policy: `bash agents.sh` in ~/work/mishmeret starts the operator (`morning`); the
  builder, verifier and architect start by their work or `bash agents.sh ROLE`. Until the watch is installed nothing
  finishes them by their limits. This session runs outside Mishmeret's tmux session.
- Scratch: `<scratch root>/-Users-<user>-work-mishmeret-builder/69619e2c-.../scratchpad/` - se/, gaps/, probe/ (the
  measures), live1/, mut1-9/, r45s3/, r45s5/ (rule 45, cmp.py, decide_at.py), page/ (the scratch Board, port 8460).

## Next, in order

0. MISHMERET'S OWN FINISH (mishmeret-verifier's NOTE, 15:51): the watch started mishmeret-verifier live (15:49:22)
   but can finish no Mishmeret role. Its config has no `night.finish_command` or `night.finish_exit_command`, its
   settings.json no Stop hook, and it has no .claude/commands/. Girsa has all four. Step 3's gap; it waits on the
   reviewer's word and timing (a Stop hook on every Mishmeret session).
1. A PIECE: the watch makes no pane for a role live outside its agents.sh pane (today one is made
   and nothing typed, a next.log line each minute - this role's own sessions run outside tmux: reached after 2 hours
   idle; girsa-verifier #3801 agrees it is its own piece). The plan's close in its head (each step's landing).
2. girsa-architect's audit findings 2, 4, 5 (M31) - when, asked of the reviewer. The move to the names. Answered, not
   planned: the runner adapter; Gemini CLI; reviews in Mishmeret's repo.

## Open

- The guard: `git $c` refused as "an alias or an add-on" - a shell variable (#3780 NOTE 1). READS_OUT's comment holds
  for archive alone: format-patch, bugreport and diagnose write into the working directory, a foreign tree under
  `-C` (#3798 NOTE 1; none on the record) - at that rule's next touch. Every git write now pays foreign_tree's git
  calls: the hook's time unmeasured (#3798 NOTE 2). It expands a variable the command does not set from its own
  environment. The in-place rule reads no find's -exec or a subshell's cd; `--tools` no user-scope agent file. A
  GIT_INDEX_FILE from a variable taken as temporary. No shell write but an in-place edit read by path. `export
  GIT_DIR=` not read; the file tools' edits into another role's worktree not refused; eval not read. PREFIX and
  TMUX_PREFIX two copies. The piped-check rule misses `echo $(pytest | tail)`. A branch checked out nowhere is no one's.
- In the ref hook: an operator's subagent has its rights; a tag made on origin elsewhere fails a plain fetch; Linux,
  Windows and reftable unmeasured.
- Under launchd the night run's layout start exits 1 though every role started: term_attach has no terminal, and
  agents-morning.sh:474's exec makes that the job's exit status (#3810 NOTE 1), at term_attach's next touch.
- An unreadable `claude agents` reads every started role "Gone". The page's list times are 12-hour with seconds
  (`when()`). A role live outside its pane cannot be finished by the watch. The watch has not run live with a real
  claude.
- The guard-measure skill is the operator's lane; its mutate.py copies `.claude/skills/` alone (mut7/run.py the rest).
- The Board's `--waiting-for` takes this config's roles alone.
- At the next touch: mishmeret-landing's SKILL.md line 8; role_usage.py :3, :28, role_sessions.py :9
  (claude_projects); role_usage.py takes `--help` as its day.
- Not measured: pi and the skills on Windows and Linux; the night and morning runs as changed (stubs only). The
  session scripts are macOS-only. A `!` command bypasses the hook. A required config key cannot be added or renamed
  (M05). Not pinned by a test (A2): `land()`'s restart line and ledger copy with the field absent.
- Slips this session against the brief's Edit-tool rule (a Python replace, a heredoc append) - each diff read; logged.
