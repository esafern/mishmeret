# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-02 15:20)

- origin main dd99ac5 (pushed on Board #9 A, read back by fetch). main is ahead of it by notes alone - the operator's
  O02 commits (8c7b163 and this state's) - not pushed, waiting on the reviewer's word.
- Mishmeret's own pin: 8f6ee49 (main 7fea664, Board #3 A). The Board's server runs it, restarted after 39407a7 (the
  config's last change).
- Mishmeret's config names Girsa in `projects` (main 39407a7, #4 A). Girsa's own config did not name Mishmeret when
  read (2026-12-01) - girsa-operator's to land.
- Girsa pins f127816. Its bump to fb81b3d or later (the favicon) is girsa-operator's, sent the commit: the key and the
  pin in ONE Girsa commit.
- Pins made through main 8c7b163. Board: no message open, no item of this role open (#9 A: the push to dd99ac5).
- Kept, not deleted: the worktrees ~/work/mishmeret-ownpin-8f6ee49 (branch own-pin-8f6ee49) and
  ~/work/mishmeret-girsa-projects (girsa-projects), each landed; the first project's ~/work/mishmeret-ownpin
  (own-pin-f127816) was left before this role. Removable on the reviewer's word.
- Untracked in the main clone, none this role's to commit: the four skill links `.claude/skills/mishmeret-*` and the
  state folder `.night/`, which Mishmeret's own `.gitignore` does not list (README: a project's does) - a one-line
  change, not made, the reviewer's or the builder's; `.DS_Store` files; three empty files of 2026-11-05
  (complexity_ranks.txt, dead_code.txt, ruff_smells.txt), older than this role.
- Deleted 2026-12-02: the first session's scratch files (messages, land.py outputs, a test config), all in git or the
  log. Disposable, this session's scratchpad: msg-o02.txt and the finish's files, in git or on the Board.

## Next

1. At each landing: the new head's pin, then the push put to the reviewer on the Board (or on their word in this pane).
2. On the reviewer's word: the pin bump that brings step 2's `on_call` policy into `.claude/mishmeret.json`
   (notes/PLAN-RELATIONSHIPS.md, step 3), and `bash agents-morning.sh --install-watch`.
3. The no-tmux plan (notes/PLAN-NO-TMUX.md): its route is the reviewer's, after mishmeret-architect's answers (main
   686838d); mishmeret-verifier's note - a background-session daemon passes the first starter's environment to every
   background session, across projects.
