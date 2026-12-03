# mishmeret-builder - current state

Rewritten in place when a piece lands and at the end of a session; the log is `notes/LOG.md`, by item.

## Built, on main (main 87a416a; Mishmeret's pin 9e28def)

- To 2026-12-02, by the log (M01-M34): the guard alone, the terminal adapter, a project's setup, every tool through the
  guard; the relationships plan's steps 1-4 and step 5's first half; the watch; Mishmeret's own finish; the lane
  check's `--range`/`--plan`; the watch's finish only in its own pane; each project's tab icon (`favicon`, 2cfa795).
- LANDED, VERIFIED: land.py's release of main's hold (M36, e89683b); the tab icon's changing address (M37, ff15b11;
  DONE at Girsa's tab after its bump); the skills reach every start (M38, 6c22d2a; DONE at the normalizer's start).

## In flight

- MISHMERET-REVIEW PART 2 (notes/PLAN-REVIEW-SKILL.md; M39): branch `builder-review-procedure` over main eeef706,
  the plan revised on girsa-verifier's read (#28) and mishmeret-architect's #27 (main b3f59dc), with
  mishmeret-verifier for its one review (Board #29). The prototype is UNCOMMITTED in the worktree (the skill
  R1-R63, link_skills.py NEEDS (), README, tests/test_shipped_skills.py, test_sessions.py, test_setup_project.py;
  suite 251, rc 0 at 13:05). Measure: notes/review-skill/ (coverage rc 0, 8 RED). On its verdict: fix in one
  round, commit, its check, land `--plan`, tell mishmeret-operator, girsa-operator, girsa-verifier.
- `builder-no-tmux` (3b522c3, over main 1ce1693): notes/PLAN-NO-TMUX.md and M35, not landed, the plan unapproved
  (Board #6: "refine this more b4 we start"); its M36 and lesson are on main: drop them at its rebase.

## Next, in order

1. MISHMERET-REVIEW part 2, in flight (above; message #24).
2. THE CHECK WRAPPER (Girsa's #25; ORDERED, Board #15 A, message #30, done): all three parts - the shipped wrapper
   (`check LOG -- <command>`), the piped-check refusal naming it with the command filled in and its kin, each refusal
   logged with a count per role on the Board. Part 2 changes role_guard.py: the guard-measure skill.
3. THE PUSH SKILLS FOLDED IN (message #31, done; its turn asked of the reviewer, till then after 2): the general
   rules of the first project's operator-push skill (read only) into mishmeret-push-and-pin; #31 lists them.
4. NOT YET ORDERED by the reviewer (mishmeret-operator relays each turn):
   - the open-file piece (Board #10 A; message #12, done): a click on a path runs `open -t`, under mishmeret-architect's
     conditions 1-5 (notes/design/board-open-file-2026-12-02.md:58-71); the page's look is girsa-ui-steward's;
   - the Board's `#item-N` links (message #14, done; a bug): `board.py ask` prints them (board.py:1160), the page
     follows only `#qa-N` (goToQA, board_server.py:464-469) - open the list that holds the item and scroll to its
     card, at load and on hashchange, a test red without it;
   - the guard's refusal of dangerous `open` forms, after mishmeret-architect's design (message #13, the operator's);
   - no-tmux (#6): fold the answers into the proposal (a window of all roles by `claude attach` loops, its two
     measures first), then ask the route again.
5. girsa-architect's audit findings 2, 4, 5 (M31) - when, asked of the reviewer. Answered, not planned: the runner
   adapter; Gemini CLI; reviews in Mishmeret's repo.

## Waiting on the reviewer's own word

- Each project's `projects` entry (step 4's channel); step 5's second half - the first project's config moving
  ~/work/mishmeret and the normalizer to `guard.foreign` (198 commands on its record newly refused).
- #31's turn; the order in Next 4.
- The normalizer's steps for the skills (message #22's (3), to mishmeret-operator): its own reviewer's word.
- Whether Mishmeret's verifier's brief points to mishmeret-review (its owner's, the reviewer's; not yet asked).

## The scratch

- 12-03's two sessions (`<scratch root>/-Users-<user>-work-mishmeret/0852f4ff-...` and `f7ef4dab-...`): ALL
  DISPOSABLE (the measure's scripts are in notes/review-skill/).
- The 12-01 session's (`.../-Users-<user>-work-mishmeret-builder/69619e2c-.../scratchpad/`): KEPT se/, gaps/,
  probe/, mut7/run.py, r45s5/, bg/ (no-tmux's).
- The worktree's untracked *.out, claude-*.csv (11-19): not this role's, left.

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
- land.py: a stop's signal during the release unmeasured (its test replaces `board()`).
- link_skills.py: a crash leaves `.<skill>.<pid>.tmp`, which the ignore line does not cover (mishmeret-verifier).
- Not measured: pi and the skills on Windows and Linux; the night and morning runs as changed (stubs only). A `!`
  command bypasses the hook. A required config key cannot be added or renamed (M05).
