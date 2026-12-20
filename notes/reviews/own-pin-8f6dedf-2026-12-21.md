# Mishmeret's own pin dbb4eb9 -> 8f6dedf, with `cpu_watch` - the landing check (2026-12-21)

mishmeret-operator's #1608: operator-own-pin-cpu at 0ba27fea82c3d13f30652b0b8e63c8028e99b0fd, one commit on main
7091385. The plan's "After the landing" 1 (notes/PLAN-CPU-WATCH.md; the reviewer's #134 A); the CPU watch itself
landed as checked (V371, ed2564f..8f6dedf).

Verdict: READY TO LAND - no finding.

## The commit

`.claude/mishmeret.json` alone: `mishmeret_commit` dbb4eb9 -> 8f6dedf20b51499360d4bcbd9d5f29a0215decee (main's head
at the CPU watch's landing), and `"cpu_watch": {"also": ["Girsa/girsa-operator"]}` - the plan's value, read against
its design item 4.

## Runs (R2, R50)

- The frozen gate on a clone at 0ba27fe: 470 passed (the operator ran two test files, 18 passed).
- R50 (c11/r50/setup.sh, run.sh): c/ a `git clone -s` of the main clone, both pins `git archive`d into its .pins/,
  w/ a worktree branched before the move (pinning dbb4eb9, no key), then 0ba27fe picked onto c/'s main. Note 1,
  committed and landed from w/ through its own shim, on dbb4eb9's code: commit rc 0, land rc 0, w/ then pinning 8f6dedf
  with the key. Note 2 from w/ on 8f6dedf's code: rc 0, rc 0. Both used the scratch Board (land.py said "your corner
  is not set" there); the live Board holds no "R50 probe" text (`grep -c`: 0).
- The case on c/ (c11/case.sh), the Board a scratch folder: 8f6dedf's config.load reads the key back; `board.py
  inbox` through the shim, rc 0; `start_reading_report.py --check --pin-core` rc 0, no FAULT; `role_guard.py --tools`
  rc 0, "every tool an agent file grants is placed"; as the plist runs it (`env -i`, its PATH), `agents.sh
  --cpu-watch --check` rc 0, `--dry-run` rc 0 (one reading, nothing written), one real run rc 0 and its state in the
  scratch folder (`--status`: 63.1% idle). Not run: `agents-morning.sh --install-cpu-watch` (it loads a real launchd
  job) - the operator's step 2; its plist is tested in tests/test_cpu_watch.py with a stub launchctl.
- Girsa's side (c11/girsa_reads.py): Girsa's pin 011fb34, with a copy of Girsa's config pointing at the moved one -
  `config.other_project("Mishmeret")`, the read behind its sends here, OK (it reads the other config raw); that pin's
  `load()` of the moved config refuses "unknown cpu_watch", and no code in 011fb34's mishmeret/ passes another
  project's config to `load()` (`git grep`). Girsa's copies of each notice are refused and said in the job's log until
  girsa-operator's accept list names "cpu-watch" (V370's refused.py) - the plan's step 3.
- The lane check over 7091385..0ba27fe as mishmeret-operator: 1 path, PASS (run from a clone: no roster, no name
  checked).

## Owed after it (the plan's 2-4, not checked here)

The install and the loop dropped (the operator's); girsa-operator's accept list; the reviewer's line in
~/work/CLAUDE.md. Probes: `<scratchpad>/c11/`, kept in keep's c11/.
