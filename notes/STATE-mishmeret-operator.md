# mishmeret-operator - current state

The log: `notes/LOG-mishmeret-operator.md`, by item.

## Now (O25, begun 2026-12-23)

NO HEAVY RUN 12-23 23:00 to 01:30 (#2129). The finds of #2167, #2173 and #2184: on the Board alone till closed on main.
AT 97% OF THE 7-DAY WINDOW (#164 A): finish, commit, exit. The drill in parts (#2296), stopped by
22:45 and for a slot Girsa asks: the empty file STOP (#2301), up to 8 minutes before it ends.
THE PUSH of #173 A is made (O25). OUR NEXT MOVE, asked as Board #175: to the slow guard (7d85535; the stamp in it), and
on A in the same commit `"fence": {"hand": ["mishmeret-architect"]}` after `cpu_watch`; my brief's lines with it.
THE CORE'S LINE on `board.py wait` (#2307): operator-core-waits; lands on a verdict, after the builder's.
With it the core is full (test_shipped_core.py): a new line takes an old one out.
#168 A: #56, #100 and #126's second half planned after the fence.
THE FENCE (#154 A; notes/design/protect-the-thing-2026-12-22.md, conditions 1-10): the builder's (#2047). By 9 I work in
my own worktree and the lander writes main. With its piece: mishmeret-review's R1 takes guard-measure's lines (#2050).
Piece 1, the hand, on main, off (REFERENCE, "The hand"): on #175 A the builder and the verifier told before its start.
Piece 2 asks them for two sign-ins, pi's and Claude's (#2197): to be told before it is built.
THE PUSH KEY, a USB one (#158 A): design/push-key-steps-2026-12-22.md, with the reviewer. Mine: at step 5 Girsa told;
at 6 an approved push, twice; then my word before each; at 7 the token's last day to Girsa.
Waits the reviewer: the USB key; an API key to change (#2040, told);
`claude auth login` before 12-28; Remote Login off (#140 A; port 22 open at O24's end); may I stop the demo's
server (O24, the log)? Norm's own move to b9f9389 is committed there, not landed (ef88ef3).

Pins, heads and the push: read live (`board.py facts`, git); values with times in the log, never here (#1432).

- THE AUDIT ROUND of 2026-12-20 (the reviewer's, in the cloud; girsa-operator's #1584): origin's two
  audit/round-2026-12-20 branches are its reports, unmerged (the reviewer's). On main as
  notes/design/audit-2026-12-20.md; picked (#130 A, #131 A): the builder's order below.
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
- Turn not set: #107 with #111 and #123 (setup_project.py); the verifier's NOTE 1 on #68; pi session files' cleanup;
  V131 LOW 1's code half.
- Branches: `git branch --no-merged main` (the builder's; no-tmux HELD, #97 A). Disused ones deleted on the
  reviewer's word (O17, the log); a landed piece's branch is deleted at its landing.
- BUILDER'S ORDER (#2192): the fence (#154 A), begun;
  then job slots (#123 A), the action journal, rule reach 4.
- WINDOWS (#950, #951): waits for the tester's report; then the plan's turn, asked.

## Next

1. First: the start reads; the inbox; #175's answer; every code landing since the last pin (b55e951) pinned.
2. Code landings need the verifier's TYPED READY TO LAND; a tree on an older pin cannot type one.
   Our pin moves as at O21 (the log): worktree ~/work/mishmeret-operator-core, `--tests` named, after the landing
   `ref_hook.py --install`, the Board restarted, the roles and Girsa told.
3. TODO (#62): a tmux server per project, the builder's plan (#421, #424, #426); turn not set. Push-and-pin's
   retired values: the builder's, #432.
   TODO (the reviewer, 12-14 20:49): an ARCHIVED MESSAGES VIEW on the page - done messages, now only in
   board.jsonl (the page drops a message at done). The builder's build, girsa-ui-steward's look; turn not set.
   THE BOARD'S RECORD in a private repository: ~/work/mishmeret-board (git, no remote), committed hourly by
   launchd com.mishmeret.board-record (commit_record.py; errors to commit_record.log). Girsa, Norm: done.
4. At each landing: the new head's pin at once; girsa-operator told what it brings.
   The drill's results: notes/reviews/mutation-drill/. Shims' line 2 (#1004): the builder's list.
   THE MONTHLY AUDIT (#79 A): REQUESTs to the architect (audit) and the verifier (drill, #81 A); NEXT 2027-01-15.
5. THE CPU (#431): the launchd job com.mishmeret.cpu-watch says LOW RESOURCE MODE (on: two under 15% idle; off: two
   over 30%); my brief has its use. girsa-operator relays its notice to Girsa's roles.

Disposable: the scratchpads .../s/642360104832 (O24) and .../s/343123207712 (O25). Kept in .night/operator-keep/:
Norm's two texts, the push's pushscan.py (run a copy in the scratchpad, where it writes), the reviewer's three
clipboard texts of 12-22. Look at the clipboard before pbcopy: only over an empty one or a relay of mine.

The session is ready to clear and exit.
