# mishmeret-operator - current state

The log: `notes/LOG-mishmeret-operator.md`, by item.

## Now (O23, from 2026-12-22 16:28)

THE NEXT PUSH: Board #161. Our pin's move to d72c2bd: Board #159; ee770f0 is READY (#2111), landed with the mode off.
M1-1 LANDED 3d2f84e, pinned; Girsa told, Norm by its notice. Our own shim's: cdd9212.
THE FENCE (#154 A; notes/design/protect-the-thing-2026-12-22.md, conditions 1-10): the builder's (#2047). By 9 I work in
my own worktree and the lander writes main. With its piece: mishmeret-review's R1 takes guard-measure's lines (#2050).
THE PUSH KEY, a USB one (#158 A): design/push-key-steps-2026-12-22.md, with the reviewer. Mine: at step 5 Girsa told;
at 6 an approved push, twice; then my word before each; at 7 the token's last day to Girsa.
Waits the reviewer: the USB key; an API key to change (#2040); `claude auth login` before 12-28; Norm's notice
(.night/operator-keep/norm-env-fix-landed.txt).

Pins, heads and the push: read live (`board.py facts`, git); values with times in the log, never here (#1432).

- THE AUDIT ROUND of 2026-12-20 (the reviewer's, in the cloud; girsa-operator's #1584): origin's two
  audit/round-2026-12-20 branches are its reports, unmerged (the reviewer's). On main as
  notes/design/audit-2026-12-20.md; picked (#130 A, #131 A): the builder's order below.
- THE GUARD GAPS (P, O, R, M, F; Board #122): P landed, the rest replaced by the fence (#154 A). The reviewer's own:
  #140 A, Remote Login off - port 22 still open, 12-22 16:28.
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
- M2-2 (the guard fails closed) LANDED 1d97e9e, ours aacc2ec (#1637's NIT 1, setup.weak_hooks in our test, left).
  Girsa asked (#8308); Norm's has it.
- BUILDER'S ORDER (#1596; #130 A, #131 A, #133 A in my pane): the audit's Must - M2-2, #137, P with M2-3 (LANDED
  19c38a7), #145, the env gap (LANDED ca75b77) done; next its HIGH 3 and 5 (#151 A), M1-1 (#153 A), the CPU mode in
  the time line (#148 A), the fence (#154 A, in place of M2-1, M, F, O, R); the audit's Should
  (#131 A; land.py's rebase stamp beside M2-6, #135 A, #1599); the #item-N links; #100 A's file; the push
  skill's choice (#126 A 2, push-word-2026-12-20.md); job slots (#123 A); the action journal; rule reach 4. Girsa told.
- WINDOWS (#950, #951): waits for the tester's report; then the plan's turn, asked.

## Next

1. First: the start reads; the inbox; every code landing since the last pin (ca14a1c), pinned at once.
2. Code landings need the verifier's TYPED READY TO LAND; a tree on an older pin cannot type one.
   Our pin moves as at O21 (the log): worktree ~/work/mishmeret-operator-core, `--tests` named, after the landing
   `ref_hook.py --install`, the Board restarted, the roles and Girsa told.
3. TODO (#62): a tmux server per project, the builder's plan (#421, #424, #426); turn not set. Push-and-pin's
   retired values: the builder's, #432.
   TODO (the reviewer, 12-14 20:49): an ARCHIVED MESSAGES VIEW on the page - done messages, now only in
   board.jsonl (the page drops a message at done). The builder's build, girsa-ui-steward's look; turn not set.
   THE BOARD'S RECORD in a private repository: ~/work/mishmeret-board (git, no remote), committed hourly by
   launchd com.mishmeret.board-record (commit_record.py; errors to commit_record.log). Girsa, Norm: done.
4. At each landing: the new head's pin at once; girsa-operator told what it brings. The drill READY TO LAND (#698);
   LANDED d1ab62c (pinned); results folder notes/reviews/mutation-drill/ LANDED e4220d2; run waits my CPU word.
   Shims' line 2 (#1004): the builder's list.
   THE MONTHLY AUDIT (#79 A): REQUESTs to the architect (audit) and the verifier (drill, #81 A); NEXT 2027-01-15.
5. THE CPU (#431): the launchd job com.mishmeret.cpu-watch, INSTALLED 2026-12-21 00:56 (O18), sends LOW
   RESOURCE MODE itself (on: two under 15% idle; off: two over 30%). My session loop and its script are gone.
   State: my brief's form (the docs' too since d844d35, #136 A). A message from it on failed reads is mine to
   mend. Girsa accepts "cpu-watch" (#1651); girsa-operator relays it to Girsa's roles.

Disposable: O23's scratchpad, .../s/069806653302/scratchpad. Deleted: O22's. Kept: .night/operator-keep/.

The session is ready to clear and exit.
