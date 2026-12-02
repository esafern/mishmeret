# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-02 13:18)

- origin main dd99ac5 (pushed on Board #9 A). main is ahead of it by this state's commit alone (notes), not pushed.
- Mishmeret's own pin: 8f6ee49 (main 7fea664, Board #3 A). The Board's server runs it, restarted after 39407a7 (the
  config's last change).
- Mishmeret's config names Girsa in `projects` (main 39407a7, #4 A). Girsa's own config did not name Mishmeret when
  read (2026-12-01) - girsa-operator's to land.
- Girsa pins f127816. Its bump to fb81b3d or later (the favicon) is girsa-operator's, sent the commit: the key and the
  pin in ONE Girsa commit.
- Pins made through main dd99ac5. Board: no message open, no item of this role open (#9 A: the push to dd99ac5).
- Kept, not deleted: the worktrees ~/work/mishmeret-ownpin-8f6ee49 (branch own-pin-8f6ee49) and
  ~/work/mishmeret-girsa-projects (girsa-projects), each landed; the first project's ~/work/mishmeret-ownpin
  (own-pin-f127816) was left before this role. Removable on the reviewer's word.
- Disposable, this session's scratchpad: messages and land.py outputs, all in git or the log.

## Next

1. At each landing: the new head's pin, then the push put to the reviewer on the Board (or on their word in this pane).
2. On the reviewer's word: the pin bump that brings step 2's `on_call` policy into `.claude/mishmeret.json`
   (notes/PLAN-RELATIONSHIPS.md, step 3), and `bash agents-morning.sh --install-watch`.
3. The no-tmux plan (notes/PLAN-NO-TMUX.md): its route is the reviewer's, after mishmeret-architect's answers (main
   686838d); mishmeret-verifier's note - a background-session daemon passes the first starter's environment to every
   background session, across projects.
