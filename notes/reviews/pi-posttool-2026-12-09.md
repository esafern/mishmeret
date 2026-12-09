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
