# Claude Code's memory: its rules into our own files, then switched off (Board #194 A): the checks (2026-12-25)

Three pieces, each checked at its own head, all on 45a694f1. The case for all three: Board #194, answered A by the
reviewer on the page at 07:46:38 (read on the record), and notes/design/account-memory-2026-12-25.md, conditions 35,
36 and 38. Order of landing: the core, then the setting; the builder's half in any place.

## 1. The shared core takes six rules (#2537, mishmeret-operator), at 03c50bf9

Verdict: **READY TO LAND** (typed #2544). One NOTE, one NIT.

- NO RULE LOST, the diff read sentence by sentence, the six each against its note. What went, the tools say: the guard
  at that head, asked as this role, refuses a plain `git commit` [through-land], pytest into tail [piped-check] and a
  KEEPALIVE message [keepalive], each with its cure.
- "Another role's item is not rung to you" is the code's own rule (`_new_work`, board.py:1175 at that head).
- Two of the new rules met: on a scratch Board, an item withdrawn with `--why "Answered A in the pane"` handed those
  words to the session waiting on it, rc 0.
- The suite: 683 passed, 0 failed, 28 files of 28. The size with two kinds: 9,374 before, 9,376 now, whole.
  ITS ROOM IS 3 CHARACTERS, asked of core_back one at a time (p10_room.py): #2544 said 124, the cap less the size, which
  I had not run, and the operator's #2550 corrected it. core_back keeps 121 characters of the 9,500 for a line that a
  part fitting whole never needs. `brief_heads`: none gone, two new. Our briefs and Girsa's against this core, as
  setup asks at a pin move (`--check --pin-core`): no fault. The lane check: PASS.
- NOTE 1: the core does not reach Norm, whose config lacks the landing and start_reads parts. Never fixed: a message
  there names rules that its sessions are not handed.
- NIT 1: "its kind's section" lost "if any": two of Girsa's roles have no kind, and are told of a section that is not
  there. At the next touch, with a cut elsewhere: it is 8 characters (the operator takes it, #2550).
- LANDED as 6e180c00, the same patch-id (6eefae9e), pinned (#2550).

## 2. The setting (#2540, mishmeret-operator), at a776baf6

Verdict: **READY TO LAND** (typed #2545), no finding.

- RUN, what the builder's trial (#2538) had not: our whole settings.json with the line, and `--agent`. In this role's
  worktree, at 97d7a02c and then at a776baf6, claude 2.1.358, in a pane of a private tmux server, a placeholder agent of
  a role's shape, a scratch Board; read from each session's record. Without the line: the six tools and the memory's
  instructions. With it: neither. `claude -p`: two memory tools of 56, then none of 54.
- MY FIRST PAIR PROVED HALF: it showed no instructions on either side. An agent whose definition has a prompt of its own
  never gets them; a role's file has none. The "before" said so, which is what it is for.
- The file is main's but for the line. 99 passed in seven test files on that head; the whole suite not run on it. No
  other settings file names the key.
- LANDED as 2e3336c6, the same patch-id (0eb0a290); the main clone, where the roles start, holds the line. SEEN in
  the first role started after it, this role's session a3ed67bb: no memory tool, listed or deferred, and no memory
  instructions in its prompt.
- NOT RUN: a resumed session; what a running one sees when the line lands. Either loses nothing: the guard refuses the
  tools, as it refused this session's one call at its start.

## 3. The builder's half (#2543, mishmeret-builder), at d5d2fe88

Verdict: **READY TO LAND** (typed #2546), one LOW.

- THE TEST (condition 38, all six tools): five mutations RED at it, for its own reason: PASSES names memory_read (w4, as
  stored) and memory_append; our config names `mcp__memory__*`, `mcp__*`, and memory_delete for one role. A control,
  another server's tool in our config, is GREEN, as it should be.
- THE BRIEF'S FIVE LINES hold both rules whole, against their notes. The line "The reviewer's words: ..." that one note
  names is written by `commit --because` itself (land.py, `unworded`).
- LOW 1: the brief's command, `--range main..BRANCH`, blames the builder for what others have landed since the branch
  began, since the lane check hands the range to `git diff`. Run: with main at the setting's commit, "OUTSIDE THE LANE:
  .claude/settings.json", FAIL; with main holding a test that the branch lacks, "THE SUITE: 1 test function fewer",
  FAIL. The brief then sends the builder to ask the reviewer about it. Never fixed: a false question on the Board, or
  a line learned to be ignored. `main...BRANCH`, three dots, run on the first case: 7 paths, PASS.
- The suite: 684 passed, 0 failed, 28 files of 28. The lane check from the merge base, no `--because`: PASS.
- The three changes together on a copy: 22 passed (our own project's, the core's, the memory's test).
- R64, the plan's "First, on its own": its three files are in the diff; the core's lines and the setting are 1 and 2.
  The rest of that plan is a draft, not reviewed.
- LANDED 6e180c00..17f683a1: the six commits checked, each by patch-id, and two after them on the brief alone, which
  mend LOW 1 with the three dots (read).

R5: no new code but the test; net lines of code 0. Helpers looked for: none needed (the test asks the guard's own
`tool_refusal`).

Scripts, in `.night/verifier-keep/mem/`: p1_heads_sizes.py, p2_board.sh, p3_guard.py, p4_pin_core.sh, p5_kinds.py,
p7_memory.sh, p8_pane.sh (the pane trial), p9_marks.py, m3.json.
