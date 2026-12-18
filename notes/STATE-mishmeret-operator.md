# mishmeret-operator - current state

The log: `notes/LOG-mishmeret-operator.md`, by item.

## Now (O16, 2026-12-18 11:13)

- MISHMERET'S OWN PIN f7c1d49. Newest pins: 05ffece (`nickname`; Norm's goes in its pin move's
  commit - told), 6e66fb9 (B), ff32a9c (1a), 89dc4ff, a5bc907, f4acb0c (guard-measure, #105 A, #107 A), 15a2e06
  (every --tests run; Girsa #7933), 18f5bcd (lanes row), e31e0af (#103 script-and-cd; Girsa #7938). Origin 499cb0d:
  18f5bcd, e31e0af and later notes not pushed. #104 READY TO LAND (859b53a, V #1350), held by the builder for #113.
  Left: #1301 NIT 1 (rules.py:10's base, 29,994 and 245,898 pairs) at rules.py's next touch. The briefs' Write line
  (#104's NOTE 2) comes by the builder's REQUEST at #104's landing.
- BRIEF CORE (the architect's #1318; the reviewer "All three", my pane): 1 the builder's interview rule c29ce76; 2 the
  lanes row LANDED 18f5bcd, pinned (V #1323). STEP 2, mine, whole, after the builder's step 1 lands (my A, the
  architect's #1330, plan at dd017f2): mishmeret/briefs/core.md + four kind sections + the size test (core + a kind
  within 9,500), the four briefs trimmed; then our own pin moves. The interview rule: builder and architect only.
  #1360 (V325 LOW 2-3), #1365 (condition 8): settings.json's `--core` entry, the architect's `"kind"`
  and the four briefs' new START READS lines go IN the pin move's own commit, never before (the pinned f7c1d49 hook reads no argv: the brief twice; its config.py refuses
  "kind": every hook fails closed). The size test's copy check links `.claude/briefs/` or reads mishmeret/briefs/;
  test_own_project.py:49 holds the START READS string step 2 changes.
- THE REVIEWER'S ITEMS open: #100 (#98 explained), #110 (our pin; on A or B now to e31e0af or #104's head), #111
  (rules.py's lane; the builder's #113 asks the same for #104 and blocks its landing). No 30-minute waits on my own
  items; the watch rings their answers.
- THE REF HOOK runs here (Board #42 A, 4b76ab9); its risks and recovery are in the brief.
- Pins by the full sha; every code landing pinned; notes-only heads are not; a prune keeps every pin a config names
  (#282). Girsa told of each.
- origin main 499cb0d (the reviewer's word, 12-18 01:19; scan PASS 25 paths, secret name 0; read back).
  The secret-name scan: `ls -A` of the first project's secret folder into the scratchpad, never into a repo. Before writing that a push makes something public, grep origin for it.
- Girsa pins 5f8c0e4 (every tree, read 12-17 08:12); a move to 7f8e6c8 was planned (its #460 A).
- Norm (~/work/sefaria-citation-normalizer) pins 943c99a (its .mishmeret/config.json, read 12-16 16:35); Board 8452.
  Pins, heads and pids here are notes: read each from its source before stating it.

## The builder's queue (the reviewer's turns)

3. The timeout manager (notes/design/timeout-manager-2026-12-07.md); with it the watch's tmux calls' missing time
   limit (#251) and a cut-off start read as done (#250).
4. UV after pi; the push rules (#31); the #item-N links (#14); #10 open -t; the dangerous-open rule. no-tmux: HELD.
- SECRETS (the reviewer, 12-13): a project's secrets in its own repo; a note names a secret by its folder (LESSONS.md,
  A SECRET IS NAMED BY ITS FOLDER). Ours: the folder's two globs, LANDED 22d16d5 (V151; NOTE 1: a subfolder's file
  not covered). Girsa lists them with its pin move past 51bd82b. Condition 7, the runners' login files in the pinned
  code (notes/design/secrets-homes-2026-12-14.md): the reviewer's A (#56), the builder #383; turn not set.
- Norm not told R7 starts notes/reviews/ there (V160 NOTE 2).
- Turn not set: guard-measure's mutate.py copies no .claude/ (the builder's #312, #318; my lane); #107 with #111 and
  #123 (setup_project.py); the verifier's NOTE 1 on #68; pi session files' cleanup; V131 LOW 1's code half.
- Branches: `git branch --no-merged main` (the builder's; no-tmux HELD, #97 A). Mine: operator-verdict-words (held).
- BUILDER'S ORDER: #103 LANDED; #104 the guard's deadline (held for #113); rule reach 7, 2, 1b (4 after a month);
  the brief core's step 1 (then my step 2); second sessions, journal.
- WINDOWS (#950, #951): waits for the tester's report; then the plan's turn, asked.

## Next

1. First: the start reads; `git rev-list --count origin/main..main`; the inbox; #110, #111, #113 answered? - then
   the pin move, or #104's pin at its landing.
2. Code landings need the verifier's TYPED READY TO LAND; a tree on an older pin cannot type one.
3. TODO (#62): a tmux server per project, the builder's plan (#421; with #424, #426 the watch's bare session);
   turn not set. The push-and-pin skill's retired values: the builder's, #432.
   TODO (the reviewer, 12-14 20:49): an ARCHIVED MESSAGES VIEW on the page - done messages, now only in
   board.jsonl (the page drops a message at done). The builder's build, girsa-ui-steward's look; turn not set.
   THE BOARD'S RECORD in a private repository: ~/work/mishmeret-board (git, no remote), committed hourly by
   launchd com.mishmeret.board-record (commit_record.py; errors to commit_record.log). Girsa's done (#519); Norm via clipboard.
4. At each landing: the new head's pin at once; girsa-operator told what it brings. The drill READY TO LAND (#698);
   LANDED d1ab62c (pinned); results folder notes/reviews/mutation-drill/ LANDED e4220d2; run waits my CPU word.
   Shims' line 2 (#1004): the builder's list.
   OWN PYTHON LANDED 8370090 (pinned; #600-#602, Girsa #6896): the config's python is the main clone's .venv
   (3.15.2; pytest 9.2.0, playwright 1.65.2); commits by plain python3 .claude/land.py. Old branches rebase first.
   THE MONTHLY AUDIT (#79 A): REQUESTs to the architect (audit) and the verifier (drill, #81 A); NEXT 2027-01-15.
5. THE CPU (the reviewer, #431): I check CPU idle (top's 2nd sample), not the load average;
   idle < 15% twice a minute apart = LOW RESOURCE MODE to the roles and girsa-operator; off at > 30%. OFF since
   12-16 (#932).

The session is ready to clear and exit.
