# mishmeret-builder - current state

Rewritten in place when a piece lands and at the end of a session; the log is `notes/LOG.md`, by item.

## Built, on main (main 49efe36, pushed; each verified by girsa-verifier, merged by girsa-operator)

- To 2026-11-30 (M01-M31), by the log: the guard alone (2327b0d), the terminal adapter (f31c0c7), a project's setup
  (108599f), every tool through the guard (84ea383). Not yet known: `ref_hook.py --install` again (girsa-verifier's
  NOTE 1 on 18920ce).
- THE RELATIONSHIPS PLAN'S STEP 1, each session's record (a065191; #3784, #3785): both projects pin a065191 with
  SessionStart and SessionEnd in their settings (Mishmeret's 49efe36, the first project's df4263f63; #3789).

## Now - THE PROJECTS' RELATIONSHIPS (notes/PLAN-RELATIONSHIPS.md, READY at cb7f204; the log's M32)

Five steps, each landing on its own (the reviewer's Q1): 1 each session's record; 2 each role's start and finish
policy; 3 Mishmeret's own operator, verifier, architect; 4 messages between projects (#336 B); 5 the first project
holding Mishmeret and the normalizer foreign, the guard's foreign rule widened first.
- STEP 2, branch `builder-relationships-2`, 9dc611e (on 49efe36): VERIFIED (#3786, #3787), LANDED-READY - with the
  reviewer as the first project's Board #352 (merge, push, the first project's pin alone).
- STEP 3, branch `builder-relationships-3`, 19a2145 (on 9dc611e; 457a38e the log after): VERIFIED (#3790),
  LANDED-READY - the first project's Board #353 (after #352: merge, the two worktrees, Mishmeret's own pin to 19a2145
  with the four `on_call` values, which the reviewer confirms there). The watch's install: a separate word.
- `board.py wait` on #352 and #353 run in the background (re-arm when one ends unanswered).
- Scratch: `<scratch root>/-Users-<user>-work-mishmeret-builder/69619e2c-.../scratchpad/` - se/, gaps/, probe/ (the
  measures), live1/, mut1-7/, r45s3/, page/ (the scratch Board on port 8460, stubbed terminals: a background task).

## Next, in order

1. Steps 2 and 3 landed: on main's move, the state rewritten; Mishmeret's roles started (`bash agents.sh`).
2. STEP 4 (#336 B): the config's OPTIONAL `projects` (`{"<project>": {"config", "accept"}}`), the other config read
   raw for `board_dir` and its accept list (D4: one function in config.py), `board.py send --to <project>/<role>`,
   the inbox marking another project's message with the rule; the rule in the README and LESSONS.md. A config naming
   `projects` lands only with the pin that reads it.
3. STEP 5 (the guard-measure skill; D3 a fetch refused; the in-place and hooks rules for a foreign tree; rule 45 with
   the real root).
4. girsa-architect's audit findings 2, 4, 5 (M31) - when, asked of the reviewer. The move to the names. Answered, not
   planned: the runner adapter; Gemini CLI; reviews in Mishmeret's repo.

## Open

- The guard: `git $c` refused as "an alias or an add-on" - it is a shell variable (girsa-verifier's NOTE 1, #3780).
  It expands a variable the command does not set from its own environment (a `$PWD` is the guard's). The in-place
  rule reads no find's -exec or a subshell's cd; `--tools` no user-scope agent file. A GIT_INDEX_FILE from a variable
  taken as temporary. No shell write but an in-place edit read by path. `export GIT_DIR=` not read; the file tools'
  edits into another role's worktree not refused; eval not read. PREFIX and TMUX_PREFIX two copies of one pattern.
  The piped-check rule misses `echo $(pytest | tail)`. A branch checked out nowhere is no one's.
- In the ref hook: an operator's subagent has its rights; a tag made on origin elsewhere fails a plain fetch; Linux,
  Windows and reftable unmeasured.
- An unreadable `claude agents` reads every started role "Gone" (girsa-verifier's NOTE 1 on step 1). The page's list
  times are 12-hour with seconds (`when()`). A role live outside its pane cannot be finished by the watch (its prompt
  unread: nothing typed). The watch has not run live with a real claude.
- The guard-measure skill is the operator's lane; its mutate.py copies `.claude/skills/` alone (mut7/run.py the rest).
- The Board's `--waiting-for` takes this config's roles alone: a wait on a first-project role cannot be shown.
- At the next touch: mishmeret-landing's SKILL.md line 8; role_usage.py :3, :28, role_sessions.py :9
  (claude_projects); role_usage.py takes `--help` as its day (girsa-builder's LOW).
- Not measured: the hook's time on 040eb11; pi and the skills on Windows and Linux; the night and morning runs as
  changed (stubs only). The session scripts are macOS-only. A `!` command bypasses the hook.
- A required config key cannot be added or renamed (M05). A config kept outside its project's tree guards another
  folder (said in the README). Not pinned by a test (A2): `land()`'s restart line and ledger copy with the field
  absent. The 5 s refresh redraws the corners, so a focused pill loses focus. The first project's older worktree
  `...-mishmeret`: unused; its removal is #307's.
- Slips tonight against the brief's Edit-tool rule (board.py's subcommand by a Python replace, a test appended by a
  heredoc) - each diff read; logged.
