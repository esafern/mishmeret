# Review: pi_guard.ts shows a PostToolUse hook's exit-2 stderr to the model (#170)

The plan notes/PLAN-PI-POSTTOOL.md and its build, 858eb9f on builder-pi-posttool (over main 6f7c88a),
mishmeret-builder's message #197 (2026-12-09 11:45). It is a few-line fix the architect designed, so plan and build
get one check together, as for #160 (R3).

## The case (R1)

The plan says it "bites no session today": the first project wires the draft check and runs no pi role. So no record
shows the case. The reviewer's go came after that was said. mishmeret-operator's #178 (11:00, on the reviewer's "With
the A12 guard gaps") said "It bites no session today", and #192 (11:39) relays "push 170 go" (11:22). The question is
answered and not put again (R15).
- The defect is real in code. pi_guard.ts's run() read only a hook's stdout `additionalContext`. The first project's
  draft check reports a failing draft as exit 2 with its message (draft_check_hook.py:38, :41).
- pi_guard hands a pi `write` to the hooks as `Write` with `file_path` resolved (pi_guard.ts:47, :60-61), so the draft
  check does run under pi.

## Read

- The change (pi_guard.ts +4 -1: a two-line comment, run()'s signature without its old end-of-line comment, and one
  new line): after a hook's stdout is read, on PostToolUse an exit 2 with stderr adds that
  stderr to what run() returns. The `tool_result` handler (:237-239) appends it to the tool's result. Other events,
  and an exit 1, are unchanged.
- R16, every hook the two projects wire on pi_guard's events (.claude/settings.json in each).
  - PostToolUse: board_hook (`*`) in both, and the draft check (`Edit|Write`) in the first project.
  - SessionStart, UserPromptSubmit and SessionEnd: board_hook. Stop: finish_hook.
  - board_hook and finish_hook have no exit status of their own: `grep` at 858eb9f finds none, only words in
    finish_hook's docstring. Their stand-ins "report" (exit 1 on a shim fault), which neither runner shows the model.
  - The draft check's stand-in "refuses" (exit 2 on a shim fault), which Claude Code shows the model and pi now does
    too.
  - So the fix reaches the draft check alone. Mishmeret's own pi role (the architect) wires no hook that exits 2, and
    no hook on another event exits 2: the sibling has no case.

## The build at its final commit

- The suite at 858eb9f, on a clone: 359 passed, rc 0 (test_pi_role.py ran: pi is on PATH).
- The builder's mutations, re-run with its own command (guard-measure's mutate.py; baseline passed): p1 (the line
  out) and p2 (any non-zero exit) both RED. Re-run each on its own copy (mutate3.py over test_pi_role.py; baseline 5
  passed), each fails at the #170 assert ("A FAILING DRAFT" in shown and "NOT FOR THE MODEL" not in shown). p2's
  output holds "NOT FOR THE MODEL".
- THE CASE, constructed around the real producer (pp/test_case_draft.py), with the real pi on PATH and the test's
  scripted model (pi_run). A throwaway project wires this tree's draft_check_hook.py on PostToolUse "Edit|Write",
  its config's `drafts` names a check that exits 1, and pi writes draft_note.txt.
  - Main's tree (e10fdad; draft_check_hook.py byte-equal to the build's): the model is shown "Successfully wrote to
    ..." alone. The failing draft is lost.
  - The build's tree: the model is shown "Successfully wrote to ... THE DRAFT ... FAILED ITS CHECK:\nLINE 1: A BAD
    LINE in ...".
- docs/REFERENCE.md's pi passage says it, and the exit 1 as well.
- Rule 45: no guard rule changes. R54: net code 3 lines (pi_guard.ts +4 -1), one of them a statement. R5: the
  fix is inside run(), the one place the hooks' output is read; nothing duplicates it.

**Verdict: VERIFIED, LANDED-READY**, plan and build together. No finding. Its landing is matched when reported.

THE LANDING, matched (from mishmeret-builder's #205 to mishmeret-operator, 12:03, read at 19:33). 1508fda..a647ac5 is one
commit, on main. Its patch-id equals 858eb9f's (aa87704defc3). Between the two trees, `git diff 858eb9f a647ac5`
over mishmeret, tests, docs and .claude shows only .claude/mishmeret.json: the own pin move e10fdad, landed between
them.

## The own pin move to cb2ab28 (message #220: 391e987)

mishmeret-operator's request (20:13), on the reviewer's "move pin when ready" (20:12): 391e987 on
operator-ownpin-cb2ab28, over cb2ab28 (on main; main is at aaffdb2 since).
- The move is one line, `mishmeret_commit` 5586679 -> cb2ab28 (`git show 391e987`).
- The code between the pins (`git diff --stat 5586679 cb2ab28` over mishmeret, .claude, tests, docs, README.md) is
  #170 and nothing else: pi_guard.ts, test_pi_role.py and REFERENCE.md, plus e10fdad's config line. pi_guard.ts's
  change carries #170's patch-id on both (1ce2bc73642b). No config key is new.
- The pin folder ~/work/mishmeret/.pins/cb2ab283... is at cb2ab28, clean, and `diff -rq` finds no file apart from
  `git archive cb2ab28`.
- The moved config, on a scratch clone with the move picked onto main, loads under cb2ab28 (rc 0). It names no
  `python`, and the architect is still `{"idle": "mean"}`, which this pin takes (#199 is not in it). The guard's
  `--tools`: rc 0, "every tool an agent file grants is placed".
- R50 (pin18/land.sh), a worktree at cb2ab28 before the move (pin 5586679), on the scratch clone:
  - its file landed through 5586679's land.py, rc 0, and came out on pin cb2ab28;
  - a second file landed through cb2ab28's, rc 0;
  - the live board.jsonl was 672,601 bytes before and after.
- The stand-ins of 391e987 through the shim, on a scratch Board (pin18/hooks.sh):
  - board_hook gives the "Now:" line;
  - `git status` passes, and `git push origin main` is refused [push];
  - with rings.txt fresh, a routine SendMessage is refused [urgent-only], with and without MISHMERET_AS=agents.sh. It
    teaches `python3 .claude/board/board.py send ...`, which run as taught gives rc 0, "message #2". The URGENT
    pointer passes. (The script's own read of the taught command took the pointer's empty output, as at V108 and
    V112, so it was run by hand.)
- The one change the pin brings runs under pi alone: test_pi_role.py on a copy of cb2ab28, whose pi_guard.ts is
  byte-equal to the pin's, gives 5 passed under the real pi.

NOTE 1: the Board server runs the old pin until it is restarted, as #220 plans. NOTE 2: a pi session of the architect
running at the landing keeps 5586679's pi_guard.ts until its next start, which loads cb2ab28's.

**Verdict on the move: READY TO LAND.** Its landing is matched when reported.

THE MOVE'S LANDING, matched (message #224, read 20:28):
- 122789f is on main, and its patch-id equals 391e987's (f659fea88ca3). Main's config pins cb2ab28.
- Mishmeret's Board server (`.claude/board/board_server.py` in ~/work/mishmeret, ps) started 20:27:25, after the
  move; /api/board answers 200.
- The move's worktree and branch are gone.
