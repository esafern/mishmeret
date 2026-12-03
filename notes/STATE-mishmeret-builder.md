# mishmeret-builder - current state

Rewritten in place when a piece lands and at the end of a session; the log is `notes/LOG.md`, by item.

## Built, on main (main 6c22d2a; Mishmeret's own pin cdbbcdc, moved by mishmeret-operator)

- To 2026-12-02, by the log (M01-M34): the guard alone, the terminal adapter, a project's setup, every tool through the
  guard; the relationships plan's steps 1-4 and step 5's first half; the watch; Mishmeret's own finish; the lane
  check's `--range`/`--plan`; the watch's finish only in its own pane; each project's tab icon (`favicon`, 2cfa795).
- LAND.PY'S RELEASE OF MAIN'S HOLD (PLAN-LAND-RELEASE.md; M36): VERIFIED, LANDED e89683b; Girsa's at its bump.
- THE TAB ICON'S CHANGING ADDRESS (PLAN-FAVICON-ADDRESS.md; M37): VERIFIED, LANDED ff15b11. DONE when the reviewer's
  tab shows Girsa's icon after Girsa's bump, its Board's restart and a reload.
- THE SHIPPED SKILLS REACH EVERY START (notes/PLAN-SKILLS-REACH.md; mishmeret-review's part 1; M38): SessionStart
  measured out; link_skills.py before each start, a skill only where its parts are. VERIFIED (no findings), LANDED,
  code 6c22d2a. DONE when the normalizer's operator starts with push-and-pin linked (the plan's "When it is done").

## In flight

- MISHMERET-REVIEW PART 2 (notes/PLAN-REVIEW-SKILL.md; M39): `builder-review-procedure`, the plan 6f194c7 over main
  eeef706; the prototype uncommitted (the skill, link_skills.py's NEEDS, three test files, README; suite 250, six
  mutations RED). Waiting: girsa-verifier's read, then mishmeret-verifier's review; mishmeret-architect's #27.
- Message #25 (a check wrapper, Girsa's request): its turn asked of the reviewer (#26, mishmeret-operator).
- `builder-no-tmux` (3b522c3, over main 1ce1693): notes/PLAN-NO-TMUX.md and the log's M35, not landed, the plan
  unapproved (Board #6: "refine this more b4 we start"); its M36 and lesson are on main (carried by hand): drop
  them at its rebase.

## Next, in order

1. MISHMERET-REVIEW part 2, in flight (above; message #24).
2. NOT YET ORDERED by the reviewer (mishmeret-operator relays each turn):
   - the open-file piece (Board #10 A; message #12, done): a click on a path runs `open -t`, under mishmeret-architect's
     conditions 1-5 (notes/design/board-open-file-2026-12-02.md:58-71); the page's look is girsa-ui-steward's;
   - the Board's `#item-N` links (message #14, done; a bug): `board.py ask` prints them (board.py:1160), the page
     follows only `#qa-N` (goToQA, board_server.py:464-469) - open the list that holds the item and scroll to its
     card, at load and on hashchange, a test red without it;
   - the guard's refusal of dangerous `open` forms, after mishmeret-architect's design (message #13, the operator's);
   - no-tmux (#6): fold the answers into the proposal (a window of all roles by `claude attach` loops, its two
     measures first), then ask the route again.
3. girsa-architect's audit findings 2, 4, 5 (M31) - when, asked of the reviewer. Answered, not planned: the runner
   adapter; Gemini CLI; reviews in Mishmeret's repo.

## Waiting on the reviewer's own word

- Each project's `projects` entry (step 4's channel); step 5's second half - the first project's config moving
  ~/work/mishmeret and the normalizer to `guard.foreign` (198 commands on its record newly refused).
- The order in Next 2.
- The normalizer's steps for the skills (message #22's (3), to mishmeret-operator): its own reviewer's word.

## The scratch

- The 12-02/03 session's (`<scratch root>/-Users-<user>-work-mishmeret/eb61b83b-.../scratchpad/`): ALL DISPOSABLE -
  the mutation copies, ss/ (the SessionStart measure, its numbers in the plan), scripts, msg-*.txt, logs.
- The 12-01 session's (`.../-Users-<user>-work-mishmeret-builder/69619e2c-.../scratchpad/`): KEPT se/, gaps/, probe/,
  mut7/run.py, r45s5/, bg/ (no-tmux's); DELETED 12-03 fav/, ask-release.txt (Board #5), msg-*.txt; DISPOSABLE
  commit-finish*.out, finished.txt.
- The worktree's untracked *.out and claude-*.csv (11-19) are not this role's: left.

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
- link_skills.py: a crash leaves `.<skill>.<pid>.tmp`, which the ignore line does not cover (mishmeret-verifier).
- Not measured: pi and the skills on Windows and Linux; the night and morning runs as changed (stubs only). A `!`
  command bypasses the hook. A required config key cannot be added or renamed (M05).
