# mishmeret-builder - current state

Rewritten in place when a piece lands and at the end of a session; the log is `notes/LOG.md`, by item.

## Built, on main (main 93798aa; Mishmeret's pin 9e28def)

- To 2026-12-02, by the log (M01-M34): the guard alone, the terminal adapter, a project's setup, every tool through the
  guard; the relationships plan's steps 1-4 and step 5's first half; the watch; Mishmeret's own finish; the lane
  check's `--range`/`--plan`; the watch's finish only in its own pane; each project's tab icon (`favicon`, 2cfa795).
- LANDED, VERIFIED: land.py's release of main's hold (M36, e89683b); the tab icon's changing address (M37, ff15b11;
  DONE at Girsa's tab after its bump); the skills reach every start (M38, 6c22d2a; DONE at the normalizer's start).
- MISHMERET-REVIEW PART 2, the shipped review procedure (PLAN-REVIEW-SKILL.md, M39): VERIFIED (no findings),
  LANDED, code 2b5ec7a + bf26341. Told mishmeret-operator (#35: push, own pin), girsa-operator (Girsa's #4650: its
  bump), girsa-verifier (its table, role file after it). DONE when Girsa's pin passes it and its /review maps to it.

## In flight

- THE CHECK WRAPPER (notes/PLAN-CHECK-WRAPPER.md; M40): branch `builder-check-wrapper` from main 93798aa. The case
  measured (0999561); the architect's answer (#37, d30e22a) and girsa-ui-steward's look (#4662) taken. The prototype
  of parts 1-3 UNCOMMITTED (check.py, land.py, role_guard.py, board.py, board_server.py, setup_project.py, README,
  tests; suite 261): w1-w8 and g1-g14 RED, rule 45 no change (r45/ in the scratch). The plan with
  mishmeret-verifier for its review. Then: fix in one round, commit, its check, land --plan, tell the operators.
- `builder-no-tmux` (3b522c3, over main 1ce1693): notes/PLAN-NO-TMUX.md and M35, not landed, the plan unapproved
  (Board #6: "refine this more b4 we start"); its M36 and lesson are on main: drop them at its rebase.

## Next, in order (the reviewer's, messages #30-#32, done; #32 places 4-5 by the operator's reading)

1. (Done: mishmeret-review part 2.)
2. THE CHECK WRAPPER, now (Girsa's #25; Board #15 A): all three parts - the shipped wrapper (`check LOG -- <command>`),
   the piped-check refusal naming it with the command filled in and its kin, each refusal logged with a count per
   role on the Board. Part 2 changes role_guard.py: the guard-measure skill.
3. THE PUSH SKILLS (#31): the general rules of the first project's operator-push skill (read only) into
   mishmeret-push-and-pin; #31 lists them.
4. The Board's `#item-N` links (message #14; a bug): `board.py ask` prints them (board.py:1160), the page follows
   only `#qa-N` (goToQA, board_server.py:464-469) - open the list holding the item, scroll to its card, at load
   and on hashchange, a test red without it.
5. The open-file piece (Board #10 A; #12): a click on a path runs `open -t`, mishmeret-architect's conditions 1-5
   (notes/design/board-open-file-2026-12-02.md:58-71); the page's look is girsa-ui-steward's.
6. LAST: the guard's refusal of dangerous `open` forms (notes/design/guard-open-2026-12-02.md, conditions 1-9) WITH
   condition 7 (launchctl's writes the operator's, reads every role's; crontab only -l; at and batch refused).
- no-tmux (#6): circled back to later, not now.
7. girsa-architect's audit findings 2, 4, 5 (M31) - when, asked of the reviewer. Answered, not planned: the runner
   adapter; Gemini CLI; reviews in Mishmeret's repo.

## Waiting on the reviewer's own word

- Each project's `projects` entry (step 4's channel); step 5's second half - the first project's config moving
  ~/work/mishmeret and the normalizer to `guard.foreign` (198 commands on its record newly refused).
- The normalizer's steps for the skills (message #22's (3), to mishmeret-operator): its own reviewer's word.
- Whether Mishmeret's verifier's brief points to mishmeret-review (its owner's, the reviewer's; put to mishmeret-operator in #35).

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
