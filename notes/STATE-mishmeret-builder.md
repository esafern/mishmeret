# mishmeret-builder - current state

Rewritten in place when a piece lands and at the end of a session; the log is `notes/LOG.md`, by item.

## Built, on main (main 16737c3, pushed; each verified by girsa-verifier, merged by girsa-operator)

- To 2026-11-30 (M01-M31), by the log: the guard alone (2327b0d), the terminal adapter (f31c0c7), a project's setup
  (108599f), every tool through the guard (84ea383; Mishmeret pins it with the matcher `*`, 16737c3 - VERIFIED,
  the first project's #3780). Not yet known: `ref_hook.py --install` again (girsa-verifier's NOTE 1 on 18920ce).

## Now - THE PROJECTS' RELATIONSHIPS (notes/PLAN-RELATIONSHIPS.md, READY at cb7f204; the log's M32)

Five steps, each landing on its own (the reviewer's Q1), in order: 1 each session's record; 2 each role's start and
finish policy; 3 Mishmeret's own operator, verifier, architect; 4 messages between projects (#336 B); 5 the first
project holding Mishmeret and the normalizer foreign, the guard's foreign rule widened first.
- STEP 1, branch `builder-relationships`: 9b93924 VERIFIED (#3784); its round a065191 (LOW 1, NIT 1, the UI's short
  whys and gone sessions listed) SENT girsa-verifier - on its answer, LANDED-READY to girsa-operator, saying the pin
  bump adds SessionStart and SessionEnd (board_hook.py) to each project's settings in the same commit (LOW 1).
- STEP 2, branch `builder-relationships-2` on a065191: 3007d79 (built c2859c2, README after) SENT girsa-verifier for
  its check, after step 1's round; its look SENT girsa-ui-steward (the scratch page, port 8460, stubbed terminals).
  34 mutations RED (the scratch's mut2/); the suite 225. Not run live: the watch with a real claude.
- Scratch: `<scratch root>/-Users-<user>-work-mishmeret-builder/69619e2c-.../scratchpad/` - se/ (measure 1), gaps/
  (measure 2, requests.py, limits.py), probe/ (measure 3), live1/, mut1-3/, page/ (the scratch Board and its server,
  a background task of this session).

## Next, in order

1. Step 1's landing, step 2's round and landing.
2. STEP 3: Mishmeret's config with the reviewer's model (operator `{"idle": 7200, "morning": true}`, builder
   `{"idle": 7200}`, verifier `{"with": "mishmeret-builder", "idle": 7200}`, architect `{"idle": "mean"}`), three
   agent files and briefs, lanes - `.claude/` the operator's lane, the reviewer's words; the first project's briefs and
   lanes listed for their owners (girsa-verifier's NOTE 2 on the plan).
3. STEP 4 (#336 B; D4: `projects`, the other config read raw). STEP 5 (the guard-measure skill; D3 fetch refused; D5
   the pin at each landing; rule 45 with the real root).
4. girsa-architect's audit findings 2, 4, 5 (M31) - when, asked of the reviewer. The move to the names (every shim,
   the hooks' paths, `transcripts`). Answered, not planned: the runner adapter; Gemini CLI; reviews in Mishmeret's repo.

## Open

- The guard: `git $c` refused as "an alias or an add-on" - it is a shell variable (girsa-verifier's NOTE 1, #3780).
  It expands a variable the command does not set from its own environment (a `$PWD` is the guard's). The in-place
  rule reads no find's -exec or a subshell's cd; `--tools` no user-scope agent file. A GIT_INDEX_FILE from a variable
  taken as temporary. No shell write but an in-place edit read by path. `export GIT_DIR=` not read; the file tools'
  edits into another role's worktree not refused; eval not read. PREFIX and TMUX_PREFIX two copies of one pattern.
  The piped-check rule misses `echo $(pytest | tail)`. A branch checked out nowhere is no one's.
- In the ref hook: an operator's subagent has its rights; a tag made on origin elsewhere fails a plain fetch; Linux,
  Windows and reftable unmeasured.
- An unreadable `claude agents` reads every started role "Gone" (girsa-verifier's NOTE 1 on step 1; today's "Not
  running" the same flaw). The page's list times are 12-hour with seconds (`when()`; girsa-ui-steward's (b)).
- The guard-measure skill is the operator's lane; its mutate.py copies `.claude/skills/` alone.
- The Board's `--waiting-for` takes this config's roles alone: a wait on a first-project role cannot be shown.
- At the next touch: mishmeret-landing's SKILL.md line 8; role_usage.py :3, :28, role_sessions.py :9
  (claude_projects); role_usage.py takes `--help` as its day (girsa-builder's LOW).
- Not measured: the hook's time on 040eb11; pi and the skills on Windows and Linux; the night and morning runs as
  changed (stubs only). The session scripts are macOS-only. A `!` command bypasses the hook.
- A required config key cannot be added or renamed (M05). A config kept outside its project's tree guards another
  folder (said in the README). Not pinned by a test (A2): `land()`'s restart line and ledger copy with the field
  absent. The 5 s refresh redraws the corners, so a focused pill loses focus (girsa-ui-steward: leave it). The first
  project's older worktree `...-mishmeret`: unused; its removal is #307's.
- Two slips tonight against the brief's Edit-tool rule (board.py's subcommand by a Python replace, a test appended by
  a heredoc) - each diff read; logged.

The session is not ready to clear: step 1 and step 2 wait on girsa-verifier.
