# mishmeret-operator - current state

The log: `notes/LOG-mishmeret-operator.md`, by item.

## Now (O18, 2026-12-20 from 15:29)

Pins, heads, the push and other projects' pins: read live (the config, `ls .pins`, git, the status-report skill's
item 4); the values with their times are in the log (O17), never here (rule reach 2, #1432).

- OWN PIN: the move to d4233f7 with 1b's key (#118 A, V #1500) LANDED O17, the roles told; the status-report
  skill reads `board.py facts` (6ff130a). Read pins live: `board.py facts`. The next move brings step 2.
- THE PUSH: the reviewer's "push" (O18): scanned and pushed through f843f71. origin's two audit/round-2026-12-20
  branches are no role's: the reviewer's to judge.
- SECOND SESSIONS: our pin moved past them (#120 A, V #1517), with finish.md's and the four briefs' lines (O17).
- BRIEF CORE STEP 2, mine (notes/design/brief-core-plan-2026-12-18.md): eeb54c1 + round 0db9b6a on
  operator-brief-core (~/work/mishmeret-operator-core). V NOT YET #1533 (MEDIUM 1); its fix is the builder's gate
  (#1536), first in its order (#125 A). After the gate lands: rebase, back to the verifier once (#1533's round). On
  READY TO LAND: land it, pin it, then THE PIN MOVE, a new worktree
  from main: mishmeret_commit to it; settings.json's `--core` entry (setup_project.py's text: matcher compact,
  timeout 10); `"kind": "architect"`; the four briefs from the scratchpad's b/ (lost? write them again: particulars
  only, START READS naming .claude/briefs/core.md, the kind's, LESSONS.md); a test that our briefs have no
  start_reading_report fault; test_own_project.py:49; setup_project.py and `--tools` from the new pin. To the
  verifier; at its landing, the roles told their rules moved.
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
- ASKED: Board #126, Girsa's push asks (#1542); Girsa told at the answer.
- BUILDER'S ORDER: the core's gate (#125 A, #1541); the CPU watch by launchd (#124 A, #1538, #1540); the guard
  gaps by reach (#119 A: #1488's four, the dangerous-open rule); the #item-N links; #100 A's file; job slots
  (#123 A; rebase, case recounted first; #1539); the action journal; rule reach 4.
- WINDOWS (#950, #951): waits for the tester's report; then the plan's turn, asked.

## Next

1. First: the start reads; the inbox; every landing since the last pin, pinned at once. Then step 2 (above).
   Scratch: b/ (the pin move's brief drafts), copyruns.py and core_red.sh in the scratchpad - kept until the pin move.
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
5. THE CPU (the reviewer, #431): CPU idle (top's 2nd sample), not the load average; idle < 15% twice a minute
   apart = LOW RESOURCE MODE to the roles and girsa-operator; off at > 30%.
   - LOW RESOURCE MODE: OFF since 12-16 (#932).
   - THE WATCH (notes/cpu-watch/cpu_watch.sh, untracked until #124's piece; run in my session): RUNNING since
     2026-12-20 17:17:45 (O18; none ran 12-16 to then). Started again at every start (my brief).
