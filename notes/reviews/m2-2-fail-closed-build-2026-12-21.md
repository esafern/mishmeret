# M2-2, the guard fails closed - the build's check (2026-12-21)

builder-m22 at a82a228009c67e1332e07ef6e07f66af9c9648ea, two commits on main 756f906: 6615df5, the plan revised for
my #1621, and a82a228, the build (mishmeret-builder's #1631). Verdict: **READY TO LAND**, no finding on the piece.
Found during the gate, not this piece's: the guard's silent exit 2 under load (below), sent to its owner apart.

## The case, run (R2)

A scratch project set up by the frozen copy's `setup_project.py --write` (case.sh). Its
`.claude/hooks/role_guard.py` was then given conflict markers, as a stopped rebase leaves them (`ast.parse` fails),
and one headless `claude -p` was told to touch a marker. Claude Code 2.1.353:
- written: setup's settings as written, `{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/
  role_guard.py\"", "timeout": 15, "onFailure": "block"}`. The marker is absent: the call was BLOCKED. The session
  named the hook and its conflict marker.
- nokey: the same with the key taken out. The marker is PRESENT: the call ran.

## The plan's parts (R64)

- Design 1, the key in HOOK's command entry: in the build (setup_project.py). The test asserts
  `HOOK["hooks"][0]["onFailure"] == "block"` and `"onFailure" not in HOOK`.
- Design 2, `weak_hooks`, one reader for the timeout and the key, said and kept: in the build. `files()` prints each
  sentence, with or without `--write`.
- Design 3: README.md's guard paragraph and docs/REFERENCE.md's setup paragraph, which holds the cost (NOTE 1): in
  the build.
- The tests, notes/m2-2/ (mutations.json, proto.sh, proto.txt, proto2.txt) and the manifest entry: in the build.
- After the landing, step 1 (our own settings.json) and step 2 (Girsa's through girsa-operator; Norm's for the
  reviewer to relay): OWED, mishmeret-operator's, told in #1622. README already says setup writes the key; our own
  settings carry it only after step 1.

My plan findings: LOW 1 and NIT 1 are in the code and its test. LOW 2, NOTE 1 and NOTE 2 are in the plan, the
REFERENCE and notes/m2-2/.

## Runs, on copies at a82a228

- The frozen gate: first run 1 failed, 470 passed. The red was
  `tests/test_guard.py::test_every_tool_reaches_the_guard_and_one_it_does_not_know_is_refused`, `assert (2, '') ==
  (0, '')` for ArtifactComments. Neither role_guard.py nor test_guard.py is in this diff. Alone, the test passed 5 of
  5 (red.sh). A second gate run passed: 471.
- The drill, `--only notes/m2-2/mutations.json notes/guard-timeout/mutations.json`: rows 26, RED 26, GREEN 0, apart
  0. Each E line was read:
  - m1: `KeyError: 'onFailure'`.
  - m2: a correct entry said.
  - m3: "another hook's entry is not the guard's".
  - m4 and s4: setup's "said" assertion, nothing said.
  - m5: the "allow" entry not said.
  - s2: `['10'] == ['10', '14']`.
  - s3: an unset entry said.
- The lane check, 756f906..a82a228 as mishmeret-builder, `--because "Board #80 A"`: 11 paths, the manifest outside
  the lane on that word, PASS (no roster in the clone).
- Net code lines: setup_project.py +29 -12; tests +36 -5.
- Reuse (R5): `short_hooks` became `weak_hooks`. The presence check in `files()` (`any("role_guard.py" in ...)`)
  still walks the entries on its own, as it did before this build. Not this piece's to change.

## Found during the gate: the guard refuses a call silently under load (not this piece's)

`_judged_within`'s forked child runs `os.setpgid(0, 0)` with no guard around it, under `code = 2` and a `finally`
that calls `os._exit(code)`. When that call raises, the child exits 2 and never prints the traceback. Claude Code
reads that as a refusal with no reason given.
- Reproduced (stress.sh, the probe copy with one line logging what escapes `judge()`): 4 runs of the every-tool test
  at once, 8 rounds, 1 of 32 failed with `assert (2, '') == (0, '')`. escaped.log: `os.setpgid(0, 0)` raised
  `PermissionError: [Errno 1] Operation not permitted`.
- On the record: girsa-verifier's Write into its own scratchpad, 2026-12-20T23:16:05Z, refused with
  "PreToolUse:Write hook error: [python3 ...role_guard.py]: No stderr output", 153 ms after the call. The file was not
  written, and its next Bash failed on the missing file (rc 127). It is the only such refusal in any transcript on
  this machine.
- In the code since 334ce73 (#104's build, 2026-12-18), which I checked. It is in both live pins, Mishmeret's
  8f6dedf and Girsa's 011fb34. The parent's own `os.setpgid(pid, pid)` already catches `OSError`.
- If never fixed: under load, now and then, a call is refused with no reason, and the gate goes red on a test this
  touches. The flake can fail any landing's gate, M2-2's included.
- For its owner: catch `OSError` around the child's `setpgid`, as the parent does. Have whatever escapes `judge()`
  print a [guard-fault] line before `os._exit`. Its ESCAPES.md row is mine when the fix lands: it passed my check of
  334ce73.

Probes: `<scratchpad>/m22b/` (case.sh, case.txt, red.sh, stress.sh, escaped.log, the drill's
2026-12-21-a82a228.json); kept in keep's c12/.
