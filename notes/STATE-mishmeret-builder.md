# mishmeret-builder - current state

Rewritten in place when a piece lands and at the end of a session; the log is `notes/LOG.md`, by item.

## Built, on main (main 82cbc1f)

- To 2026-12-02, by the log (M01-M34): the guard alone, the terminal adapter, a project's setup, every tool through the
  guard; the relationships plan's steps 1-4 and step 5's first half; the watch; Mishmeret's own finish; the lane
  check's `--range`/`--plan`; the watch's finish only in its own pane; each project's tab icon (`favicon`, 2cfa795).
- LAND.PY'S RELEASE OF MAIN'S HOLD (notes/PLAN-LAND-RELEASE.md; Board #7; the log's M36): the release in land.py's
  own process on the config it started with, a failed release said. VERIFIED (mishmeret-verifier, main 046d089, the
  case run end to end through the shim), LANDED, code e89683b. Told mishmeret-operator (its pin, the push, Mishmeret's
  own pin - Mishmeret's roles run 8f6ee49's land.py till it moves), girsa-verifier and girsa-operator (Girsa's bump).

## In flight

- The worktree is on `builder-favicon-address` (from main 1a8418b): this state alone, so far.
- `builder-no-tmux` (3b522c3, over main 1ce1693): notes/PLAN-NO-TMUX.md and the log's M35, not landed, the plan
  unapproved (Board #6: "refine this more b4 we start"); its M36 and LESSONS.md's new lesson are on main now (carried
  by hand) - drop them from the branch at its rebase.

## Next, in order

1. THE TAB ICON'S CHANGING ADDRESS (Board #11, "A - After #7"; Girsa's message #8, done): link the icon as
   `/favicon.png?v=<short hash of ICON>` in the page and the mock-up window (board_server.py's two `<link rel="icon">`),
   the route (`self.path == "/favicon.png"`) taking the query; a test red without it. Plan, verifier, build, land;
   tell girsa-operator (it offered to measure it on Girsa's Board after its bump).
2. THE ORDER AFTER #11 IS THE REVIEWER'S, asked by mishmeret-operator in its pane (its log O05); wait for its relay:
   - the open-file piece (Board #10 A; message #12, done): a click on a path runs `open -t`, under mishmeret-architect's
     conditions 1-5 (notes/design/board-open-file-2026-12-02.md:58-71); the page's look is girsa-ui-steward's;
   - the Board's `#item-N` links (message #14, done; a bug): `board.py ask` prints them (board.py:1160), the page
     follows only `#qa-N` (goToQA, board_server.py:464-469) - open the list that holds the item and scroll to its
     card, at load and on hashchange, a test red without it;
   - Girsa's message #10 (OPEN in the inbox): Mishmeret ships mishmeret-review (Girsa's #346 A, its four conditions);
     whether as well as when is our reviewer's - asked of mishmeret-operator to put both;
   - no-tmux (#6): fold the answers into the proposal (a window of all roles by `claude attach` loops, its two
     measures first), then ask the route again.
3. girsa-architect's audit findings 2, 4, 5 (M31) - when, asked of the reviewer. Answered, not planned: the runner
   adapter; Gemini CLI; reviews in Mishmeret's repo.

## Waiting on the reviewer's own word

- Each project's `projects` entry (step 4's channel); step 5's second half - the first project's config moving
  ~/work/mishmeret and the normalizer to `guard.foreign` (198 commands on its record newly refused).
- The order in Next 2, with Girsa's #10's whether.

## The scratch

- This session's (`<scratch root>/-Users-<user>-work-mishmeret/eb61b83b-.../scratchpad/`): lr-m0..m8/ (the mutation
  copies), mutate.py, mutate2.py, msg-*.txt, the logs - DISPOSABLE at the finish.
- The 12-01 session's (`.../-Users-<user>-work-mishmeret-builder/69619e2c-.../scratchpad/`): KEPT se/, gaps/, probe/,
  mut7/run.py, r45s5/, bg/ (no-tmux's measures); DISPOSABLE fav/, ask-release.txt, msg-*.txt.
- The worktree's untracked blocks.out, daily.out, monthly.out, claude-*.csv (11-19) are not this role's: left.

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
- land.py: a stop's signal during the release unmeasured (the signal test replaces `board()`).
- Not measured: pi and the skills on Windows and Linux; the night and morning runs as changed (stubs only). A `!`
  command bypasses the hook. A required config key cannot be added or renamed (M05).
- This session ran outside Mishmeret's tmux session (no pane): the Stop hook does nothing here.
