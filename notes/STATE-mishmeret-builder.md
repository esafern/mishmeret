# mishmeret-builder - current state

Rewritten in place when a piece lands and at the end of a session; the log is `notes/LOG.md`, by item.

## Built, on main (main d863cc4, pushed)

- To 2026-11-30 (M01-M31), by the log: the guard alone (2327b0d), the terminal adapter (f31c0c7), a project's setup
  (108599f), every tool through the guard (84ea383). Not yet known: `ref_hook.py --install` again (girsa-verifier's
  NOTE 1 on 18920ce).
- THE RELATIONSHIPS PLAN (notes/PLAN-RELATIONSHIPS.md; the log's M32): steps 1-4 (a065191, 9dc611e, 19a2145,
  0d7a290) and step 5's first half (the guard's foreign rule widened, e143bbb).
- THE WATCH, live: the python fix 5a661b7 and the size fix 5e1a1f8 (a 200x50 session with no TERM). Both projects pin
  5e1a1f8. The watch is installed (15:17) and started mishmeret-verifier at 15:49:22 in the "mishmeret" session.

## Now

- THE PIECE, MISHMERET'S OWN FINISH (notes/PLAN-OWN-FINISH.md), on `builder-own-finish`. Its plan (726267d) was
  reviewed by mishmeret-verifier: READY ONCE REVISED (MEDIUM 1, NOTEs 1-2, NIT 1), and revised. CODE f127816: the
  watch types a finish once a session. Then the `.claude/` parts (the shim, the Stop entry, both command files, under
  "--because" with the reviewer's "yes go ahead"), the verifier's and architect's briefs (each lands its own notes),
  and the test of the four parts. VERIFIED (a8561d8, after one round, a7d4877). land.py's landing was REFUSED:
  Mishmeret's own lane check refuses `--range`. On the reviewer's choice, LANDED-READY went to girsa-operator for an
  ff merge. Then Mishmeret's own pin goes to f127816 with the two finish keys in the same commit, and Girsa's pin to
  f127816 before any Girsa watch is installed (it already has both keys).
- ASKED BY THE REVIEWER: sessions without tmux (Claude Code's `--bg`; pi's RPC mode and its extension; WezTerm, built
  but unmeasured off macOS). Recommended: a plan with a measure of `claude --bg`, after this piece.
- WAITING ON THE REVIEWER'S OWN WORD, each: each project's `projects` entry (step 4's channel); step 5's second half -
  the first project's config moving ~/work/mishmeret and the normalizer to `guard.foreign` (198 commands on its record
  newly refused, each a write there; the normalizer has no operator session yet).
- This session runs outside Mishmeret's tmux session: the Stop hook needs a pane, so it does nothing here.
- Scratch: `<scratch root>/-Users-<user>-work-mishmeret-builder/69619e2c-.../scratchpad/` - own/ (this piece's
  measure.py, parts.json, runs/), se/, gaps/, probe/, live1/, mut1-10/, r45s3/, r45s5/, page/ (the scratch Board,
  port 8460).

## Next, in order

0. A PIECE, the reviewer's choice (16:27): Mishmeret's own lane check takes land.py's `--range` and `--plan` (it
   refuses both: "no one runs `land.py land` here; the operator merges"), so each role lands its own work as the
   operator's brief, finish.md's step 4 and the verifier's and architect's briefs say. Until then, a role with notes
   unlanded on its branch stops at /finish's step 4 and is not cleared. Before the no-tmux plan.
1. A PIECE: the watch makes no pane for a role live outside its agents.sh pane (today one is made and nothing typed,
   a next.log line each minute; girsa-verifier #3801 agrees it is its own piece). The relationships plan's close in
   its head (each step's landing).
2. girsa-architect's audit findings 2, 4, 5 (M31) - when, asked of the reviewer. The move to the names. Answered, not
   planned: the runner adapter; Gemini CLI; reviews in Mishmeret's repo.

## Open

- The guard: `git $c` refused as "an alias or an add-on" (#3780 NOTE 1). READS_OUT's comment holds for archive alone
  (#3798 NOTE 1). Every git write pays foreign_tree's git calls, the hook's time unmeasured (#3798 NOTE 2). It expands
  a variable the command does not set from its own environment. The in-place rule reads no find's -exec or a
  subshell's cd; `--tools` no user-scope agent file. A GIT_INDEX_FILE from a variable taken as temporary. `export
  GIT_DIR=` and eval not read; the file tools' edits into another role's worktree not refused. PREFIX and TMUX_PREFIX
  two copies. The piped-check rule misses `echo $(pytest | tail)`. A branch checked out nowhere is no one's.
- In the ref hook: an operator's subagent has its rights; a tag made on origin elsewhere fails a plain fetch; Linux,
  Windows and reftable unmeasured.
- Under launchd the night run's layout start exits 1 though every role started: term_attach has no terminal, and
  agents-morning.sh:474's exec makes that the job's exit status (#3810 NOTE 1), at term_attach's next touch.
- An unreadable `claude agents` reads every started role "Gone". The page's list times are 12-hour with seconds
  (`when()`). Whether a running session takes a new Stop hook is unmeasured.
- The guard-measure skill is the operator's lane; its mutate.py copies `.claude/skills/` alone (mut7/run.py the rest).
- The Board's `--waiting-for` takes this config's roles alone. setup_project.py writes no finish parts.
- At the next touch: mishmeret-landing's SKILL.md line 8; role_usage.py :3, :28, role_sessions.py :9
  (claude_projects); role_usage.py takes `--help` as its day.
- Not measured: pi and the skills on Windows and Linux; the night and morning runs as changed (stubs only). The
  session scripts are macOS-only. A `!` command bypasses the hook. A required config key cannot be added or renamed
  (M05). Not pinned by a test (A2): `land()`'s restart line and ledger copy with the field absent.
- Slips this session against the brief's Edit-tool rule (a Python replace, a heredoc append) - each diff read; logged.
