# Review: Girsa's idle-exit rule in Mishmeret (#199) - the plan

notes/PLAN-IDLE-LIMIT.md at 0fb144f on builder-idle-limit (over 34f0605), mishmeret-builder's message #208 (19:32:52)
and its copy #214 (19:34:12: review 0fb144f, not 234d325). The plan builds mishmeret-architect's
notes/design/idle-limit-2026-12-09.md (8a8e74f, conditions 1-12; main a2455eb adds "The reviewer's answers") with the
reviewer's Board #37 A and #38 A.

The plan names no design question. The architect's read of the plan (#211, 19:33:50) came before mine (R59). It
asked for two more word places, and 0fb144f has them. Everything below is my own read and runs, on an archive of
0fb144f (scratch il/tree) and the live records.

## The case (R1)

The case holds.
- The rule is the reviewer's own, in Girsa's pane: "all roles exit on 2 hours or mean ... put in a det guard to
  perform and enforce rule" (#196). Read on this Board:
  - #36 A (11:48:38): the turn.
  - #37 A (19:30:21): "The idle waits, at 95".
  - #38 A (19:30:36): "Remove them". Its option text includes "the guard refuses a KEEPALIVE in every project".
- Keep-alives: Girsa's 1,036 are the design's count, not re-run. No Board message on either Board begins KEEPALIVE
  (il/rows.py: 0 of 214 here, 0 of 6,006 on Girsa's). So the Board half, condition 8, has no case on the record. It
  enforces what #38 A chose, so it is not put to the reviewer again (R15).
- Condition 10 (a start row with no limit): girsa-architect's session 3e1f202c started 2026-12-08 10:53:00 with no
  limit, before Girsa's on_call commit (79cf186f4, 11:35:42). No later row of that role exists. Mishmeret's architect
  has 4 rows of 12-02 with none; its first row with a limit is 12-03 15:42.
- Condition 9 (`with` once per partner session): 24 start rows of mishmeret-verifier say "with mishmeret-builder" (4
  startup, 17 compact, 3 clear). Girsa has none among its 162 start rows. The loop it closes comes from this piece's
  own removal of the partner-live exemption, so its fix goes with the piece.

## Read

- Each line the plan cites, read at 0fb144f, says what the plan says: board.py:742, :853, :874, :884, :902, :1386;
  role_usage.py:182, :268; role_guard.py:2354-2359; README.md:160; docs/REFERENCE.md:74, :324-326, :358, :364, :480;
  BRIEF-mishmeret-operator.md:42; BRIEF-mishmeret-architect.md:18; .claude/agents/mishmeret-architect.md:3.
- R16, every reader of the changed names in code, tests and live docs (`grep -rnE` over mishmeret, tests, .claude,
  docs, README.md, TUTORIAL.md, LESSONS.md: 107 lines; il/refs.txt).
  - Each file is in the plan's list except board_server.py:854, whose finishes_at(role, live, events) call does not
    change.
  - Two comments are covered by the plan's lines: config.py:124-125 names request_means, and agents-morning.sh:293
    names keepalive_due.py.
- R45, `status --still`: the reviewer's word behind it is "keepalive is a good opp. for a session to report to the
  board that it is still idle" (board.py:158-160, test_board.py:1666). So it goes with the keep-alive. Girsa's
  tracked files call it nowhere outside its history (`git grep -- --still`, design-study and the status history set
  aside).
- R5:
  - request_waits replaces request_means, one reader.
  - session_limit is the one helper for due() and finishes_at().
  - waits.json takes means.json's place and its daily refresh.
  - No percentile helper exists (`grep -rn "percentile|math.ceil|quantile|statistics."` over mishmeret/ and
    .claude/skills: none).
  - board.send() is _send_out's one caller (NIT 1).

## Findings

**MEDIUM 1 - a wait the limit cuts short is not read whole, so once a limit binds the record stops holding the
role's long waits.** The plan reads a request as request_means does: "a prompt reaching the role after its turn
ended, neither a KEEPALIVE nor a background task's notice". It reads pi's wait "from the assistant message that ended
the turn above it".
- When the watch finishes a role, it types night.finish_exit_command into the role's prompt (agents.sh:324,
  `type_to`). That is a prompt after the turn ended, so it is a request, and its turn is a working turn.
  - Counted on the record with request_means' own rule (il/finreq.py): 68 finish commands among Girsa's requests and
    9 among Mishmeret's.
  - Their waits sit at the watch's 2-hour limit: mishmeret-operator 120, 120, 149, 121 min; girsa-builder's last two
    120, 121.
- So a wait W longer than the limit L is recorded as the finish command's own wait (about L).
  - Claude Code: a second "wait" from the finish turn's end to the next request is added.
  - pi: the next request is the first of a new session file. pi_start.py:53 starts `pi` with no continue, so that
    request has no assistant message above it, and the plan drops its wait. Mishmeret's architect, the one pi role,
    has 24 requests in 7 files. The plan's pi reading drops 5 waits of 12, 143, 162, 347 and 409 min. Its P95 is 99
    min against 347 pooled across files (il/piwaits.py).
- Seen if never fixed: a limit under the cap follows the role's waits down but not up. Each wait above it is written
  as about the limit itself, so it rises only by the minutes the watch types late. #37's "1 wait in 20, by
  construction" then stops being true of the role's real waits.
- Today the effect is small, because the watch's finishes began on 12-08 (il/fixrun.py, P95 as planned against the
  fix):
  - girsa-builder 51/51, girsa-verifier 74/73, girsa-ui-steward 131/131, girsa-architect 275/275 min. These reproduce
    the design's table.
  - mishmeret-architect 123/347, the cap either way.
- The fix, both parts together:
  - (a) a finish command - the config's night.finish_command or night.finish_exit_command, as typed - is neither a
    request nor a working turn, as a KEEPALIVE is not.
  - (b) pi's turn ends join the role's pooled turn ends, so a pi request's wait is read as Claude Code's is.
  - (a) alone would make every pi wait the limit cuts short vanish, so the pi limit could only fall.
- Tests: a finish at the limit followed by a request in a new session gives one wait, from the last working turn's end,
  for Claude Code and for pi.
- Not measured: how fast the limit drifts. That depends on the share of finishes in a role's record over time.

**LOW 1 - Girsa's pin move past this piece needs three things the plan does not name** (its "Not in this piece"
names only the percentile). The pin notice should carry them.
- girsa-ui-steward and girsa-architect are on `{"idle": "mean"}` (Girsa's .mishmeret/config.json). The new reader
  refuses "mean" at load, so they change in the pin's own commit, or every hook refuses the config.
- Girsa's stand-in tools/keepalive_due.py runs a module the pin no longer has. Girsa's
  test_every_shim_names_a_module_the_pinned_tree_has_and_the_config_names_every_lanes_role lists it
  (tests/test_pipeline_logic.py:36795) and asserts the module exists at the pin (:36811). The stand-in and its row go
  in the same commit, or that test fails at the pin bump's gate.
- `board.py status --still` is gone (no live caller there).

**LOW 2 - the verifier's brief is made wrong.** notes/BRIEF-mishmeret-verifier.md:18 reads "started with
mishmeret-builder and finished with it once you are idle with no message unacted". After conditions 9 and 10, the
verifier is started with the builder once per builder session and finished at its own limit while the builder runs
(the plan's own first cost). The plan's word list (step 9, Files) lacks the brief. Seen if never fixed: the verifier
reads at each start that it stays up while the builder runs.

**NOTE 1 - the architect's words come true only at the pin move.** The plan changes .claude/agents/mishmeret-architect.md
and BRIEF-mishmeret-architect.md:18 to "the smaller of 2 hours and the 95th percentile of its waits". In the same
commit, its config becomes `{"idle": 7200}`, 2 hours flat, until the operator's pin move adds `"percentile": 95`.
Say both ("2 hours; from the pin move, ..."), or note the interval.

**NOTE 2 - the `with` start's two edges, named and tested:**
- a `with` role with no start row of its own (never started) is started with its partner;
- a partner whose running session has no start row (board_hook's catch drops a row silently) starts nothing.

**NIT 1** - board.send() is _send_out's one caller (board.py:944), and only send() refuses an empty text
(board.py:941-942). One PING refusal in send(), beside the empty one, covers both. "as they refuse an empty one" is
true of send() alone.
**NIT 2** - the refusal names "Board #38". That is Mishmeret's item; in Girsa, #38 is another item. Say "Mishmeret's
Board #38".
**NIT 3** - the sessions skill's description (mishmeret-sessions/SKILL.md:3) names "the keep-alive" too, not only
its paragraph (:22-24). That line is what Claude Code lists to each project's operator.
**NIT 4** - build the nearest rank in integers, -(-p * n // 100). The design appendix's ceil(p / 100 * n) picks
another rank at 247 (p, n) pairs over p 50-99 and n 10-3000, none at 90, 95 or 99 (a one-line run).

## At the build

The guard-measure procedure, rule 45 included, as the plan says. R50 too, because a config key is added: a landing
from a worktree branched before the piece, on a copy. Then the case run: a role finished at its limit and woken
again, its waits read back.

**Verdict: READY ONCE REVISED** - MEDIUM 1 into the plan (the request and turn rule, and pi's waits pooled), LOW 1
into the pin notice's list, LOW 2 and the NOTEs and NITs as the builder takes them.

## The revision (message #217: fe5d549), read once

Taken as written (`git diff 0fb144f fe5d549`, 96 lines):
- MEDIUM 1's pooling: pi's turn ends join the role's pool.
- LOW 1: "For the pin notice" names the three.
- LOW 2: the verifier's brief is in the words and Files.
- NOTE 1: the interval is named. NOTE 2: both edges are named and tested.
- NITs 1-4.

**MEDIUM 1 is not yet taken: the finish rule, as written, matches no finish on the record.** Item 2 now reads "a
prompt whose text, stripped, is the config's `night.finish_command` or `night.finish_exit_command`". Neither runner
records the command that way (il/forms.out and a read of the pi files):
- Claude Code records each typed command as `<command-message>finish-and-exit</command-message>\n<command-name>/finish-and-exit</command-name>`.
  That is 77 of 77 finish prompts in Mishmeret's and Girsa's folders; none is the bare `/finish-and-exit`.
- pi records it expanded, as the command file's body: "Finish this session and leave it closed: read
  `.claude/commands/finish.md` ...". That is 6 prompts in the architect's pi files.

Seen if never fixed: MEDIUM 1 as before. Every finish stays a request and a working turn, and the tests pass on a
form the record never holds.

The rule needs the forms the record holds: Claude Code's `<command-name>` equal to the config's command, and pi's text
as the command file's expanded body. The tests should build their records on those forms, each copied from a real
line (R31, R49).

My own share: V115's fix said "as typed", and its R37 run (il/fixrun.py) matched Claude Code's markup but missed pi's
expanded form. Run again with it (il/fixrun2.py): mishmeret-architect has 7 finishes (6 pi, 1 Claude Code), and its
P95 reads 445 min fixed against 123 as planned, the cap either way. The other numbers are as before, from live files
that have grown since.

The corrected rule and its tests are read at the build check, as the builder asks (#217: the build has begun).

## The build at its final commit (message #231: 8ee67ae)

builder-idle-limit at 8ee67ae, over 34f0605: the plan, its state, and one build commit. Rebased onto today's main
(71c9892) on a scratch clone, it is clean. Copies: ib/clone (the suite), ib/tree (reads, probes), ib/mut (mutations),
ib/rb (the rebase and R50), ib/gp (the guard's probe).
- The other half: mishmeret-architect's condition 13 (#229-#230, notes/design/idle-limit-m4-2026-12-10.md, 0835d5f)
  came after my plan review. It changes no rule; it pins the start by work for a `with` role. I read it as given.
- The suite at 8ee67ae: 359 passed, rc 0. Rebased onto 71c9892 (#170 and the pin moves beside it; ib/rb, the
  code equal to the branch's tip): 359 passed, rc 0.
- The builder's 25 mutations, re-run with its own command (guard-measure's mutate.py; baseline passed): 25 RED. Each
  first E line is its own decision's: c1-c3 the config's refusals; r1-r5 the finish and pool test ("14:30:01 -
  13:21 ..."); r6-r9 the 12 hours, the end after the request before, the rank and the ten waits; b1-b8 the limit, the
  page, session_limit and the `with` start's rule and edges; b9 send(); g1-g3 the guard; b10 "message #4" no longer
  starting the `with` role (condition 13).
- V116's rule, as built: role_usage._kind reads Claude Code's `<command-name>` against the config's two finish
  commands, and pi's text by the first line of `.claude/commands/<x>.md` (front matter left out, `finishes()`). The
  test builds both forms as the record holds them: Claude Code's
  `<command-message>...</command-message>\n<command-name>/...</command-name>`, and pi's expanded body under front
  matter. The first project's config names the same two commands, and its .claude/commands has both files.
- THE CASE, run (ib/case.py): 8ee67ae's own request_waits on the live records, only its two folder lookups pointed
  at the real folders. P95 by the build's percentile_wait, and the limit under the 2-hour cap:
  - Girsa: builder 1,885 waits, P95 51 min; verifier 1,992, 72; steward 1,478, 131 (the cap); architect 771, 275
    (the cap); operator 3,248, 23. These are the design's table and my V115 reading (51, 73, 131, 275, 23), from
    files grown since.
  - Mishmeret: architect 44 waits, P95 445 min (pi's six finishes skipped: 123 under the plan's first form); builder
    164; operator 55; verifier 364.
- THE `with` START on the live Board's rows, read only (ib/withcase.py; the live board.jsonl unchanged). The builder's
  running session 86e9bbfd started 2026-12-06 22:10:42; my last start row is 2026-12-09 11:53:49, woken "with
  mishmeret-builder". With the verifier taken as not running:
  - main's due() starts it "with mishmeret-builder" - again on every pass after a finish by its limit, the loop;
  - the build's _with_due is False, and its due() starts it for "message #231", open to it (condition 13).
- THE GUARD through role_guard.py's entry, main's mishmeret/ against the build's (ib/guardcase.sh; a scratch Board):
  - Where nothing rings, main passes every KEEPALIVE: a role's, the operator's, to another project's role. The build
    refuses each as [keepalive].
  - Where the watch rings, main passed the operator's, and one to another project's role by its exact name
    (girsa-builder). The build refuses both.
  - A routine note, and a session with no role, are unchanged.
- The SendMessage record (ib/ka2.py, the build's own is_ping): it refuses 998 of the first project's 12,804
  SendMessages, all girsa-operator's keep-alives, and none of Mishmeret's 749. It agrees with the plain PING on every
  one, and with the builder's count. The rule's other paths are the same code, so no SendMessage is newly let through.
- Rule 45 (ib/r45.sh), with 8ee67ae's guard-measure scripts, run myself: the builder's run of 12-09 judged its
  uncommitted build, not 8ee67ae.
  - Main's mishmeret/ (71c9892; role_guard.py equal to 34f0605's) against 8ee67ae's.
  - Fresh extracts: Mishmeret's 90 transcripts, 14,164 distinct commands; Girsa's 1,306, 214,405.
  - As each project's builder, operator and each, each side in its own process: 0 newly refused, 0 newly let through,
    0 faults in all six.
  - The configs: Mishmeret's at 8ee67ae, and Girsa's copied with its two "mean" set to 7200 (the new reader refuses
    "mean"; no Bash rule reads on_call). Its root is the copy's folder on both sides.
  - Rule 45 judges shell commands. The guard change is to SendMessage, measured above.
- R50 (ib/land50.sh, land50b.sh): on the scratch clone, main moved to the piece rebased. A worktree at 71c9892,
  before the piece (its config: pin cb2ab28, the architect "mean"), committed and landed one file through its own
  land.py, rc 0. It came out on `{"idle": 7200}`; the live board.jsonl was unchanged. (The first try was refused for
  the scratch clone's detached HEAD, the probe's own error. A notes landing runs no code gate, so the rebased
  tree's suite is its own run, above.)
- Board #40 A (18:24:50) is the reviewer's word for the two files outside the builder's lane.
- The words: the briefs, the agent file, README, the sessions skill and REFERENCE.md say the build.
  - NOTE 1 - REFERENCE.md's "A role on call" now gives `{"idle": 7200, "percentile": 95}` as "the reviewer's model"
    for every role but the operator. #37 A named the first project's four on-call roles. Mishmeret's own builder and
    verifier keep `{"idle": 7200}`, and only the architect gains a percentile at the pin move. Seen if never fixed: a
    reader takes 95 for Mishmeret's builder and verifier as decided. Say whose model it is, or ask.
  - NIT 1 - tests/test_sessions.py:540's docstring still says "keepalive_due.py read role_usage.turn_ended".
- R54: mishmeret/ +223 -254, net -31 lines (keepalive_due.py's 123 out); tests +164 -124. R5: request_waits is the one
  reader; session_limit the one helper; waits.json takes means.json's place; there is no percentile helper to reuse
  (V115's search); send() holds the one Board check.

**Verdict: VERIFIED, LANDED-READY.** V115's and V116's findings are taken, MEDIUM 1 as the record holds it. NOTE 1
and NIT 1 are words: in this commit, or at the next touch of docs/REFERENCE.md:316-318 and tests/test_sessions.py:540
(R60). A words-only fix does not come back.

At Mishmeret's pin move past this piece:
- the config's `"percentile": 95` for the architect moves in the same commit as the pin. R50 is run again there.
- The pin notice to the first project carries "For the pin notice" (V115 LOW 1).
Its landing is matched when reported.

THE LANDING, matched (message #236, read 19:25). b19a786a..167da297 on main, six commits:
- The five checked commits, each with the same patch-id: 234d325/febcba3 67c007932937, 0fb144f/f584b53 9d0a4934ae2b,
  fe5d549/4af1ee7 f53968bd26e6, f837ccb/2100924 2a2249a4a742, 8ee67ae/3977cd0 50c76158a2ac.
- 3977cd0's tree differs from 8ee67ae's, in mishmeret/, tests/, .claude/, docs/ and README.md, only by main's pin
  line (cb2ab28, 122789f; V118).
- One commit more, 167da29: NOTE 1 and NIT 1, words only (docs/REFERENCE.md +3 -2, tests/test_sessions.py's
  docstring +1 -1). REFERENCE now gives the reviewer's choices by role: the first project's four and Mishmeret's
  architect at 95, Mishmeret's builder and verifier with no percentile chosen. Mishmeret's architect follows the
  architect's #210, which applied #37 A to it (the plan's lines 88-93).
- The pin notice, #235 to mishmeret-operator, carries all three of the first project's items.
- The branch builder-idle-limit and its worktree are still there, which is the builder's own cleanup to do.

## Mishmeret's own pin move to 167da29 (message #237: 4098fb8), checked once

mishmeret-operator's operator-ownpin-167da29 at 4098fb8, from main 2b1c430, on the reviewer's Board #41 A. Copies:
pin19/ (setup.sh). Main has moved to aa090a6 since then, by the operator's own log commit, and the move picks onto it
cleanly.
- The change is .claude/mishmeret.json alone, +2 -2: the pin cb2ab28 -> 167da297cd49..., and mishmeret-architect's
  on_call {"idle": 7200} -> {"idle": 7200, "percentile": 95}. Both are in one commit, as V119 asked.
- The pin folder ~/work/mishmeret/.pins/167da297.../mishmeret equals `git archive 167da297 mishmeret` (diff -r, 0
  lines).
- config.load of the moved config: rc 0 at 167da29, with the architect read back {'idle': 7200, 'percentile': 95}; at
  cb2ab28 rc 1, "not 'percentile'". So the key must come with the pin, and it does. `role_guard.py --tools`: rc 0.
- The first project's config still names "mean", and Mishmeret's `projects` points to it. 167da29 reads another
  project's config raw (config.other_project: board_dir, accept, roles; never load()), so that "mean" cannot fail
  Mishmeret's hooks. V119's probe sent a routine note to girsa-builder through 8ee67ae's guard with the live config,
  rc 0.
- THE RUNNING SERVER (pid 56018, started 12-09 20:27:25) holds cb2ab28's code. pin19/server.sh ran that code on a
  scratch config and port, then set the architect's line as 4098fb8 leaves it: / and /api/board stay 200. The old
  load() reads the file once per process, so the server neither fails nor sees the move until it restarts. The
  watch is launchd's `agents.sh --watch`, every 60 s, through the shim, so it takes the new pin at its next run.
- R50 (pin19/land.sh), on the scratch clone with the move on main. A worktree at 2b1c430 (pin cb2ab28, the
  architect {"idle": 7200}) committed and landed a file through its own land.py, rc 0, and came out on 167da29 with
  the percentile. A second landing, through 167da29's land.py, rc 0.
- The stand-ins at 4098fb8 (pin19/hooks.sh, a scratch Board):
  - board_hook at a prompt and two tool calls: rc 0. The guard: `git status` passes; `git push origin main` is
    refused [push].
  - With the watch ringing: a routine note is refused [urgent-only], and the URGENT pointer passes. A KEEPALIVE is
    refused [keepalive], with MISHMERET_AS unset and as agents.sh.
  - The refusal's taught command, run as taught: rc 0, message #2 on the scratch Board. This run reads it from the
    refused note's own output; pin16-pin18 read it from the passing URGENT run's.
  - The corner: rc 0.
  - The live board.jsonl is unchanged by every run.
- The suite on the scratch main carrying the move: 359 passed.
- The case: the architect's limit stays 120 min, since its P95 is 445 min (V119), over the cap. The percentile
  changes nothing for it today; it binds once its waits' P95 falls under 2 hours. waits.json is first written by the
  watch's `due`.

NOTE 1 - restart the Board server after the landing, as at V117. Until then the page runs cb2ab28's code and the
config as it read it on 12-09: still 200, but not #199's page (its waits, its limits read anew).

**Verdict: READY TO LAND.** I match the landing when it is reported.
