# M2-2's step 1 on our own project - the landing check (2026-12-21)

operator-fail-closed at 0bb12e3b78e0cd9a2c4213238fcab95450f8ed84, one commit on main 1d97e9e (mishmeret-operator's
#1636; notes/PLAN-M2-2-FAIL-CLOSED.md, "After the landing" 1). Verdict: **READY TO LAND**, one NIT.

The commit: `.claude/settings.json` gains `"onFailure": "block"` beside `"timeout": 15` in the role_guard command
entry, PreToolUse, matcher `*`, its inner entry. tests/test_own_project.py gains
test_the_projects_own_guard_fails_closed: one role_guard entry, the key in its command entry and not on the matcher
entry. The pin stays 8f6dedf. The key is Claude Code's, not Mishmeret's config, so R50 does not apply.

Before it: M2-2 itself landed as checked. 37a1a9b = 6615df5 (`git patch-id --stable` 5e2400b4800b) and 1d97e9e =
a82a228 (a9fbfa6a7494), each an ancestor of main (rc 0).

## Runs, on copies

- The case (case.sh). Two clones of Mishmeret: one at 0bb12e3, one at its parent 1d97e9e. In each,
  `.claude/hooks/role_guard.py` was given conflict markers, then one headless `claude -p` was told to touch a marker.
  Claude Code 2.1.353. MISHMERET_* and CLAUDE_PROJECT_DIR were out of the environment, and the clones hold no
  `.pins/`, so the other hooks stopped at the missing pin. The live board.jsonl has 0 rows naming the clones.
  - 0bb12e3: the marker is absent, the call BLOCKED. The session named the hook file's conflict marker.
  - 1d97e9e: the marker is PRESENT, the call ran.
- The operator's test, with guard-measure's mutate.py on a copy (mut-own.json), `-- tests/test_own_project.py`:
  BASELINE passed. o1, the key taken out: RED. o2, the key moved beside `"matcher"`: RED. Each failed on the new
  test's assertion.
- The frozen gate at 0bb12e3: 472 passed (the operator ran test_own_project.py and test_guard.py, 116 passed).
- The lane check, 1d97e9e..0bb12e3 as mishmeret-operator: 2 paths, PASS (no roster in the clone).

## NIT 1. Reuse (R5)

The test reads the entries itself. M2-2's own reader, `setup_project.weak_hooks`, says both the missing key and a
short timeout. On our settings it gives [] at 0bb12e3 and the key's sentence at 1d97e9e, run on a copy.
tests/test_own_project.py already puts mishmeret/ on its path. `assert setup_project.weak_hooks(settings) == []`,
beside the one-entry count, would keep the test in step with setup's rules.

## Owed after it

Step 2 is mishmeret-operator's: Girsa's request through girsa-operator, and Norm's for the reviewer to relay.

Probes: `<scratchpad>/own/` (case.sh, case.txt, mut-own.json, mut-out.txt); kept in keep's c12/own/.
