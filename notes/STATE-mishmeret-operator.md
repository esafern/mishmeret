# mishmeret-operator - current state

The log: `notes/LOG-mishmeret-operator.md`, by item.

## Now (O18, 2026-12-20 from 15:29)

Pins, heads, the push and other projects' pins: read live (the config, `ls .pins`, git, the status-report skill's
item 4); the values with their times are in the log (O17), never here (rule reach 2, #1432).

- OWN PIN: moved onto the brief core (step 2) on #128 A, V #1579/#1581: LANDED O18, pinned, the Board server
  restarted, the roles told (#1587-#1589), Girsa (#8162). Our briefs name .claude/briefs/core.md and the kind's
  file; a compaction hands them back (--core). The verifier checks the landing's patch-ids. Read pins live:
  `board.py facts`.
- THE PUSH: the reviewer's "push" (O18, twice): scanned and pushed through 19a9afe; read origin live.
- THE AUDIT ROUND of 2026-12-20 (the reviewer's, in the cloud; girsa-operator's #1584): origin's two
  audit/round-2026-12-20 branches are its reports. On main as notes/design/audit-2026-12-20.md (the architect,
  #1593; every finding stands at today's main). With the reviewer: Board #130 (the three Must), #131 (Should,
  Nice); the architect tells me and the builder the pick. The branches stay on origin, unmerged: the reviewer's.
- SECOND SESSIONS: our pin moved past them (#120 A, V #1517), with finish.md's and the four briefs' lines (O17).
- THE GUARD GAPS: five pieces by reach (#1488's four, the dangerous-open rule #1523/#1525); their order is the
  reviewer's, the builder's Board #122. The reviewer's own, said to them: `chflags uchg` on ~/work/CLAUDE.md;
  Remote Login off if unneeded (#1526).
- #100 A (12-19): a local, uncommitted config file adding to guard.foreign only - the builder's piece (#1486);
  after it lands, our private foreign names move there in the pin move that brings it; Norm's operator told then.
- 2027-01-01: a REQUEST to the architect for #112 B's recount (#1387).
- THE REF HOOK runs here (Board #42 A, 4b76ab9); its risks and recovery are in the brief.
- Every code landing pinned by its full sha; notes-only heads are not; a prune keeps every pin a config names
  (#282). The first project's pin moves are girsa-operator's; it is told each landing.
- The push's secret-name scan: `ls -A` of the first project's secret folder into the scratchpad, never into a repo.
  Before writing that a push makes something public, grep origin for it.

## The builder's queue (the reviewer's turns)

3. The timeout manager (notes/design/timeout-manager-2026-12-07.md); with it the watch's tmux calls' missing time
   limit (#251) and a cut-off start read as done (#250).
4. UV after pi; the push rules (#31); #10 open -t. no-tmux: HELD.
- SECRETS: each project's in its own repo, named by folder (LESSONS.md). Ours LANDED 22d16d5 (V151 NOTE 1: a
  subfolder's file not covered). Condition 7, the runners' login files in the pinned
  code (notes/design/secrets-homes-2026-12-14.md): the reviewer's A (#56), the builder #383; turn not set.
- Turn not set: guard-measure's mutate.py copies no .claude/ (the builder's #312, #318; my lane); #107 with #111 and
  #123 (setup_project.py); the verifier's NOTE 1 on #68; pi session files' cleanup; V131 LOW 1's code half.
- Branches: `git branch --no-merged main` (the builder's; no-tmux HELD, #97 A). Disused ones deleted on the
  reviewer's word (O17, the log); a landed piece's branch is deleted at its landing.
- BUILDER'S ORDER (#1596; #130 A, #131 A, #133 A in my pane): the CPU watch by launchd (#124 A); the audit's Must
  - M2-2, then P with M2-3 and `--no-verify` (#126 A 1), then M2-1 with M and F; O and R (#122 A); the audit's
  Should (#131 A; land.py's branchless rebase stamp beside M2-6, #135 A, #1599); the #item-N links; #100 A's
  file; the push skill's choice (#126 A 2, push-word-2026-12-20.md); job slots (#123 A); the action journal;
  rule reach 4. Girsa told.
- WINDOWS (#950, #951): waits for the tester's report; then the plan's turn, asked.

## Next

1. First: the start reads; the inbox; every landing since the last pin, pinned at once.
2. Code landings need the verifier's TYPED READY TO LAND; a tree on an older pin cannot type one.
3. TODO (#62): a tmux server per project, the builder's plan (#421, #424, #426); turn not set. Push-and-pin's
   retired values: the builder's, #432.
   TODO (the reviewer, 12-14 20:49): an ARCHIVED MESSAGES VIEW on the page - done messages, now only in
   board.jsonl (the page drops a message at done). The builder's build, girsa-ui-steward's look; turn not set.
   THE BOARD'S RECORD in a private repository: ~/work/mishmeret-board (git, no remote), committed hourly by
   launchd com.mishmeret.board-record (commit_record.py; errors to commit_record.log). Girsa's done (#519); Norm
   via clipboard.
4. At each landing: the new head's pin at once; girsa-operator told what it brings. The drill READY TO LAND (#698);
   LANDED d1ab62c (pinned); results folder notes/reviews/mutation-drill/ LANDED e4220d2; run waits my CPU word.
   Shims' line 2 (#1004): the builder's list.
   THE MONTHLY AUDIT (#79 A): REQUESTs to the architect (audit) and the verifier (drill, #81 A); NEXT 2027-01-15.
5. THE CPU (#431): CPU idle (top's 2nd sample), not the load average; idle < 15% twice a minute apart = LOW
   RESOURCE MODE to the roles and girsa-operator; off at > 30% twice a minute apart (the reviewer, 12-20 22:45).
   - LOW RESOURCE MODE: OFF since 2026-12-20 18:36 (on 18:28-18:30 and 18:32-18:36; #1559-#1570).
   - THE WATCH (notes/cpu-watch/cpu_watch.sh, untracked until #124's piece; run in my session): RUNNING since
     2026-12-20 22:45:49 (O18; none ran 12-16 to 17:17:45). Started again at every start (my brief).
   - #124's launchd piece: build READY TO LAND (#1606). At its landing: pin; ask the reviewer for our pin move
     with `cpu_watch` in it (R50 by the verifier); then `--install-cpu-watch` (never under an older pin: it falls
     through to the morning run), the loop dropped from my start; girsa-operator asked to accept "cpu-watch".
