# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-02 21:11)

- origin main 1a1ba06 (pushed on the reviewer's word in this pane, O04, read back by fetch). main is ahead of it by
  this state's commit alone (notes), not pushed.
- Mishmeret's own pin: 8f6ee49 (main 7fea664, Board #3 A); the `on_call` lines are in the config since 28f6824 and the
  watch is installed (launchd: com.mishmeret.agents-watch). Since 8f6ee49 main's only code is 2cfa795 (the OPTIONAL
  favicon, no config change); the reviewer: no bump now (O04). The Board's server runs it, restarted after 39407a7
  (the config's last change).
- Mishmeret's config names Girsa in `projects` (main 39407a7, #4 A). Girsa's own config did not name Mishmeret when
  read (2026-12-01) - girsa-operator's to land.
- Girsa pins f127816. Its bump to fb81b3d or later (the favicon) is girsa-operator's, sent the commit: the key and the
  pin in ONE Girsa commit.
- Pins made through main's head (this state's commit, pinned at O04's commit). Board: no message open, no item of this
  role open.
- Worktrees left besides the pins: the main clone and the three roles' (architect, builder, verifier). The old
  own-pin and girsa-projects worktrees and the four merged branches removed on the reviewer's word (O04).
- Untracked in the main clone, none this role's to commit: the four skill links `.claude/skills/mishmeret-*` and the
  state folder `.night/`, which Mishmeret's own `.gitignore` does not list (README: a project's does) - a one-line
  change, not made, the reviewer's or the builder's; `.DS_Store` files; three empty files of 2026-11-05
  (complexity_ranks.txt, dead_code.txt, ruff_smells.txt), older than this role.
- Deleted 2026-12-02: the first session's scratch files (messages, land.py outputs, a test config), all in git or the
  log. Disposable, made 2026-12-02 (O02's scratchpad, msg-o02.txt and its finish's files; O03's finish files), in
  git or on the Board: to delete at the first finish of a later day.

## Next

1. At each landing: the new head's pin, then the push put to the reviewer on the Board (or on their word in this pane).
2. On the reviewer's word: Mishmeret's own pin moved from 8f6ee49 (the mishmeret-push-and-pin skill).
3. The no-tmux plan (notes/PLAN-NO-TMUX.md): its route is the reviewer's, after mishmeret-architect's answers (main
   686838d); mishmeret-verifier's note - a background-session daemon passes the first starter's environment to every
   background session, across projects.
