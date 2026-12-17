# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-17, O15, after the Mac's restart)

- The watch enabled again (the reviewer's A in my pane, 08:11; it was still loaded, so no bootstrap); Girsa told #7811.
- MISHMERET'S OWN PIN f7c1d49: LANDED 3a8640a..bd4a3af (V289, V290), pinned, the server restarted on it; roles
  told #1195-#1197. Newest pins: 590f689 (status-report adds), 05ffece (window title, `nickname`; Norm's needs it in
  its pin move's commit - told by clipboard), 6e66fb9 (B; Girsa #7921). Not pushed past 82f6e6f.
- THE REVIEWER'S ITEMS on the Board (asked 12-17): #95 A (rule reach after B; #1209, #1210), #96 A (measure first, after B), #97 A (held; answered with tmux servers),
  #98 "explain more" - asked again as #100, #99 A (docs/board.png retaken, c2ce7a5; not pushed). Fresh-clone
  condition 10 was #52 A, landed (M59); the architect told #1198.
- THE REF HOOK runs in this repository (Board #42 A; LANDED 4b76ab9, V131; installed 12-11 16:21). Its risks and the
  recovery line are in the brief (THE REF HOOK). guard.main is "main".
- Pins by the full sha; every code landing pinned (newest f7c1d49 second close, c37e73b brief hook, bd5010e names check);
  notes-only heads are not; a prune keeps every pin a config names (#282). Girsa told of each (latest #6935).
- origin main 82f6e6f (pushed on the reviewer's word, 12-17 09:01; scan PASS, secret name 0; read back).
  The secret-name scan: `ls -A` of the first project's secret folder into the scratchpad, never into a repo. Before writing that a push makes something public, grep origin for it.
- Girsa pins 5f8c0e4 (every tree, read 12-17 08:12); a move to 7f8e6c8 was planned (its #460 A).
- Norm (~/work/sefaria-citation-normalizer) pins 943c99a (its .mishmeret/config.json, read 12-16 16:35); Board 8452.
  Pins, heads and pids here are notes: read each from its source before stating it (memory: live facts read live).

## The builder's queue (the reviewer's turns)

3. The timeout manager (notes/design/timeout-manager-2026-12-07.md); with it the watch's tmux calls' missing time
   limit (#251) and a cut-off start read as done (#250).
4. UV after pi; the push rules (#31); the #item-N links (#14); #10 open -t; the dangerous-open rule. no-tmux: HELD.
- SECRETS (the reviewer, 12-13): a project's secrets in its own repo; a note names a secret by its folder (LESSONS.md,
  A SECRET IS NAMED BY ITS FOLDER). Ours: the folder's two globs, LANDED 22d16d5 (V151; NOTE 1: a subfolder's file
  not covered). Girsa lists them with its pin move past 51bd82b. ANSWERED #357, notes/design/secrets-homes-2026-12-14.md
  (e736403): a folder entry; each guard adds the lists of its `projects`; condition 7, the runners' login files
  in the pinned code: the reviewer's A (#56, 12-14), to the architect #382 and the builder #383; turn not set. Its FOUND file names: mine removed (O14), the builder's #359, the verifier's #358.
- Turn not set: guard-measure's mutate.py copies no .claude/ (the builder's #312, #318; my lane); #107 with #111 and
  #123 (setup_project.py); the verifier's NOTE 1 on #68; pi session files' cleanup; V131 LOW 1's code half.
- Branches: `git branch --no-merged main` (the builder's; no-tmux HELD, #97 A). Mine: operator-verdict-words (held).
- Norm not told R7's default starts notes/reviews/ there (V160 NOTE 2).
- BUILDER'S ORDER (the brief hook and the second close landed): the status-report skill's three lines (#1175);
  script hole; second sessions; journal.
- COMPACTION (the reviewer, 12-16 21:25): the brief handed back by hook (the architect's 3') - to the builder #1059.
  The rest of the rule-reach order (1a, 7, 2, 1b, 4; #997) and the guard past the hook's 15 s (V NOTE 3, #1033)
  wait on the reviewer, not yet on the Board.
- WINDOWS (#950, #951): waits for the tester's report (message sent 12-16 10:22); then the plan's turn, asked.

## Next

1. First: the start reads; `git rev-list --count origin/main..main`; the inbox.
2. Code landings need the verifier's TYPED READY TO LAND; a tree on an older pin cannot type one. A pane answer: withdraw its Board item at once (#67's slip).
   Before each main-tree commit: board.held() - wait while another role holds (#479).
3. TODO (#62): a tmux server per project, the builder's plan (#421; with #424, #426 the watch's bare session);
   turn not set. The push-and-pin skill's retired values: the builder's, #432.
   TODO (the reviewer, 12-14 20:49): an ARCHIVED MESSAGES VIEW on the page - done messages, now only in
   board.jsonl (the page drops a message at done). The builder's build, girsa-ui-steward's look; turn not set.
   THE BOARD'S RECORD in a private repository: ~/work/mishmeret-board (git, no remote), committed hourly by
   launchd com.mishmeret.board-record (commit_record.py; errors to commit_record.log). Girsa's done (#519); Norm via clipboard.
4. At each landing: the new head's pin at once; girsa-operator told what it brings. The drill READY TO LAND (#698);
   LANDED d1ab62c (pinned); results folder notes/reviews/mutation-drill/ LANDED e4220d2; run waits my CPU word.
   Shims' line 2 (#1004): the builder's list.
   The 15th: REQUESTs to the architect (audit) and the verifier (drill, #81 A).
   OWN PYTHON LANDED 8370090 (pinned; #600-#602, Girsa #6896): the config's python is the main clone's .venv
   (3.15.2; pytest 9.2.0, playwright 1.65.2); commits by plain python3 .claude/land.py. Old branches rebase first.
   THE MONTHLY AUDIT (#79 A): a REQUEST to the architect on the 15th; NEXT 2027-01-15.
5. THE CPU (the reviewer, #431): I check CPU idle (top's 2nd sample), not the load average (it read 14 at 52% idle);
   idle < 15% twice a minute apart = LOW RESOURCE MODE to the roles and girsa-operator; off at > 30%. OFF since
   12-16 08:29:56 (33.84%; #932, #933, #7297). Written in ~/work/CLAUDE.md "Machine load" (#65 A, 16:56).

The session is ready to clear and exit.
