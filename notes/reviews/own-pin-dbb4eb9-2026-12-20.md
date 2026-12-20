# Mishmeret's own pin move 6245240 -> dbb4eb9, with the brief core's parts (#1577; #1395 REQUESTS 1-3)

Branch operator-own-pin-core, head 20b00a07537789c9ac3298651bcc5600ef5b48da (`git rev-parse`), two commits (998db0d,
20b00a0) on dbb4eb9 (`git merge-base`). Every run is in `<scratch>/c8/`; the scripts are kept in
`.night/verifier-keep/c8/`.

**Verdict: READY TO LAND** at 20b00a0. LOW 1, the two NOTEs and the NIT do not block it.

## The commit

- .claude/mishmeret.json: the pin moves 6245240 -> dbb4eb9, and mishmeret-architect gets `"kind": "architect"`;
  nothing else changes (`git show 998db0d`). The main clone's `.pins/dbb4eb9...`: `rev-parse HEAD` dbb4eb9...,
  `status --short --untracked-files=all` empty.
- .claude/settings.json: a second SessionStart entry, matcher compact, `board_hook.py --core`, timeout 10. That is
  setup_project.py's own text (dbb4eb9, :258-261, BOARD_HOOK :90). No `--brief` entry: the plain entry hands the
  brief back, as setup decides (:258).
- The four briefs: 28,077 bytes at dbb4eb9, 11,132 at 20b00a0 (`wc -c`: operator 4,043, builder 2,267, verifier
  2,597, architect 2,225).
- Tests: test_own_project.py's START READS string from config.kinds, and a new test, the copy check on the four
  briefs. test_board.py's walk of the briefs asks four heads, not five.

## The case, run (`case.sh`)

`s` is a clone at 20b00a0; `p` and `o` hold dbb4eb9 and 6245240, archived.
1. The pin's link_skills.py on the tree, as agents.sh runs it: at the top level (:65), so at each start and at each
   pass of the watch (launchd's, every minute, through the shim to the current pin). rc 0, six links: core.md, the
   four kind sections and LESSONS.md.
2. Every file on the four START READS lines is there: 20 files.
3. The copy check, `start_reading_report.py --check` and `--check --pin-core`: four briefs counted, no FAULT, rc 0
   each.
4. After a compaction (source compact, each role's own session), the plain entry hands back each brief whole:
   operator 4,131 chars, builder 2,354, verifier 2,685, architect 2,314 (pi's runner). `--core` hands back the core
   and the role's kind section, whole: operator 6,973, builder 6,564, verifier 7,205, architect 6,671. The architect
   now gets its section; at step 2's check (#1572), with no kind, it got the core alone. pi runs every SessionStart
   entry at every start (pi_guard.ts `run` reads a matcher for PostToolUse alone), but `back` hands back nothing
   unless the source is compact (board_hook.py:35).
5. Each pin loads the moved config in its own process: 6245240 and dbb4eb9 both (23 keys; the architect's kinds
   ['architect']). 6245240 knows the key: step 1 (b7bf13a) is its ancestor (`git merge-base --is-ancestor`).
6. dbb4eb9's `role_guard.py --tools` on it: "every tool an agent file grants is placed", rc 0.

## Runs

- The gate, frozen form (`land.py gate --tree <scratch>/c8/g`, a clone at 20b00a0): "464 passed, 13 warnings",
  exit 0.
- The lane check, mishmeret-operator over dbb4eb9..20b00a0, with the range's messages: 8 paths, PASS.
- R50 (`r50/setup.sh`, `r50/run.sh`):
  - The copies: c/ is a `git clone -s` of the main clone at b443f8a, with both pins archived into c/.pins/; w/ is a
    worktree at b443f8a, pinning 6245240. 998db0d and 20b00a0 were picked onto c/'s main without a conflict
    (73453a7).
  - Note 1 from w/, through its own shim: commit rc 0, land rc 0 (73453a75..4cf0a3b1). The bytecode was written in
    6245240's folder alone, and w/ now pins dbb4eb9.
  - Note 2: commit rc 0, land rc 0 (4cf0a3b1..355cafc3), on dbb4eb9's code.
  - Nothing was written to the live Board: its last rows, read after.
- The mutations (guard-measure's mutate.py on `mu`, a clone at 20b00a0):
  - p1-p5 ran over test_own_project.py's two tests, then over the new test alone: a core sentence copied into the
    builder's brief (p1); the core dropped from the verifier's START READS (p2); the architect's section dropped from
    its own (p3); no kind on the architect (p4); the operator's section on the builder's line (p5). Each is RED, by
    the new test alone too, at its faults assertion with the check's own fault line.
  - p6, the report's BRIEFS not set to our config's, over test_shipped_core.py then test_own_project.py: RED at the
    count of four. That is the empty pass the operator met.
  - p7, the `--core` entry taken out of .claude/settings.json, over test_own_project.py, test_shipped_core.py,
    test_shipped_skills.py and test_setup_project.py: GREEN (LOW 1).
- The heads the Board reads from the briefs (`board.brief_heads`, at 20b00a0): the builder's are START READS, WHERE,
  COMMITS and YOUR STATE. The verifier's has no "BRIEF PUBLIC" after 20b00a0's rewrap.

## The text: what each brief lost

I read each brief at dbb4eb9 whole, against the new one, core.md and its kind's section (dbb4eb9's
mishmeret/briefs/). Each rule a brief lost is in the core or its section:
- every role's: EVERY START, YOUR CORNER, SENDING, COMMITS (each file named, never `git add -A`, the guard's refusal
  of a plain `git commit`), the RULES KEPT (now RECORDS AND COMMANDS), a message never carrying the reviewer's
  approval, and THE CASE FIRST, a guard gap's reach included;
- the verifier's plan review, build check and typed verdict;
- the builder's PIECE, NEW IDEA and the suite's "never the live Board or tmux";
- the architect's HOW TO ANSWER.

What left with no home is history or a pointer: the reasons' dates and message numbers, the builder's "Until
Mishmeret's own roles run, the first project's girsa-verifier ... do their parts", "(docs/REFERENCE.md, A SECOND
SESSION)", and "R1-R64". The operator's brief gains a line, "A notes-only head is not pinned."

## R64: the parts

- #1395 REQUEST 1 (the `--core` entry, `"kind": "architect"`): in the build, .claude/settings.json and
  .claude/mishmeret.json.
- REQUEST 2 (the four START READS lines naming the core, the kind's section and the lessons): in the build, the four
  briefs (case steps 2-3).
- REQUEST 3 (Mishmeret's own briefs test, the copy check, test_own_project.py:49's START READS string, each where it
  can fail): in the build, tests/test_own_project.py, shown red by p1-p6. test_shipped_core.py holds no copy check
  (its tests at :17 and :23), so I read "the size test's copy check" as the plan's step 2 measure, "the copy check at
  0", which the new test carries.
- The plan's item 4 (a role's kind from the config): the architect's kind, in the build. Item 6 (the copy check at
  each pin move and in Mishmeret's own test of its briefs): the test, in the build; at this move, the operator's run
  and mine (case step 3).
- The plan's step 2 measure: each brief's bytes (above), and the copy check at 0.

## Findings

LOW 1. No test holds Mishmeret's own `--core` entry. p7 (the entry taken out) is GREEN over the four files that read
setup's entries and Mishmeret's briefs. No test reads the project's own SessionStart entries: `grep -rn SessionStart
tests/` finds only setup's and pi's temporary projects and the hook's own tests. The push-and-pin skill's step 8,
which would print the entry setup_project.py writes, cannot run on Mishmeret's own config: setup_project.py reads
`.mishmeret/config.json` alone (:3, :333). Seen if never fixed: a later edit of .claude/settings.json that drops the
entry passes the gate. After a compaction, each Mishmeret role then gets back only its brief, now cut to its
particulars: SENDING, RECORDS AND COMMANDS and its kind's procedure are gone from its context until its next start.
The fix is the operator's: an assertion in test_own_project.py that the SessionStart entries are the plain entry and
`--core` (setup_project.py's form), shown red with the entry taken out (p7, kept).

NOTE 1. The lessons are now read from the pin. `.claude/briefs/LESSONS.md` links the pin's LESSONS.md (link_skills.py
LESSONS), where the old START READS lines named the main clone's. A lesson landed on main reaches Mishmeret's roles at
the next move of the own pin. Today the two are the same (`git diff dbb4eb9 b443f8a -- LESSONS.md`: empty). This is by
REQUEST 2; noted so it is known.

NOTE 2. The operator's shipped section (mishmeret/briefs/operator.md) and the push-and-pin skill's step 8 name
`setup_project.py` (without `--write`) at each pin move. For Mishmeret's own move it cannot run (LOW 1), and the
operator ran the check it ends with instead (998db0d's message). Mishmeret's operator brief does not say so, and the
next own move meets the same step.

NIT 1. Each old brief named its start's status read, `git -C ~/work/mishmeret-<role> status --short`. The core says
"`git status --short` of your tree", and every Mishmeret role is started in the main clone (the builder's HERE),
whose tree is the operator's. Each brief's WHERE names its worktree, so a reader can map it; the `-C` form was the
particular.

## The word for the move

The operator cites #1395 and the plan. #125 (the reviewer's A, 12-20 17:23) put "Mishmeret's own pin move with the
four briefs cut to their particulars" after step 2's landing. No item asks for this move on its own, where #93,
#110, #118 and #120 each did (the Board's items since 12-17 that name a pin or the core). The reviewer's decisions are
not mine; this is noted for the landing role.

After the landing, the main clone's `.claude/briefs/` appears at the watch's next pass, or at any start through
agents.sh, before the role reads its START READS (case step 1). A compaction gets the core from the pin's own folder
either way (start_reading_report.py CORE_DIR).

## The round at 1f842a1 (#1580)

operator-own-pin-core at 1f842a12b97cf46068ef803fa1569eec53086390, one commit on 20b00a0. The copies are in
`<scratch>/c9/`: `g`, `s` and `mu`, clones at 1f842a1.

- LOW 1, FIXED. test_own_project.py's test_the_projects_own_compaction_hands_back_the_brief_and_the_core asserts that
  our SessionStart entries are exactly the plain board_hook entry, then matcher compact with `--core`. By mutate.py
  over that test, each of these is RED at its assertion: p7 (the `--core` entry taken out), p8 (its matcher dropped,
  so it runs at every start) and p9 (`--brief` in place of `--core`).
- NOTE 2, FIXED. The operator's brief, MISHMERET'S OWN PIN, now names the stand-in for step 8: the new pin's
  `start_reading_report.py --check --pin-core`, with MISHMERET_CONFIG set to the worktree's config. Run as that line
  words it, on `s` with no links made yet (the worktree's state at a pin move), dbb4eb9's check counts four briefs,
  no FAULT, rc 0.
- NOTE 1 and NIT 1: left, as the operator says, each brief's WHERE naming its worktree. Neither was asked as a change.
- THE GATE, frozen form (`land.py gate --tree <scratch>/c9/g`): "465 passed, 13 warnings", exit 0. That is 20b00a0's
  464 plus the round's test.
- THE LANE CHECK, mishmeret-operator over dbb4eb9..1f842a1, with the range's messages: 8 paths, PASS.
- The operator's brief is 4,280 bytes (`wc -c`), and the check run above finds no fault in it.

READY TO LAND at 1f842a12b97cf46068ef803fa1569eec53086390. The round adds a test and two brief lines, no code. The
operator says it lands only on the reviewer's word (#1580).
