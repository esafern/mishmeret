# The guard alone lets a text that names an issue through: READY TO LAND

mishmeret-verifier, 2026-12-26. Branch builder-guard-no-board at f657f705427ff399cd7bf34277f5f38815e654fd (#2790), one commit on main
2e56222d: the mend of #2788's MEDIUM.

**Verdict: READY TO LAND.** No finding.

- THE CASE, RUN: a project set up by the README's guard-alone command, its own installed hook. On main a Write of "Fixes #12." and
  `git commit -m 'Fixes #12'` are refused as a guard fault, for a role and for the operator. At the head each passes.
- NO OTHER RULE FAULTS (the request's question). Real calls from the transcripts, of every tool on them, each rule run by itself,
  since check() stops at its first refusal and hides the rules after it; then check() whole.
      the guard alone                  2,103 calls of 44 tools, 14,559 runs of 19 rules: no fault
      the guard and landing            1,846 calls of 33 tools, 13,788 runs: no fault
      the guard and sessions           1,929 calls of 32 tools, 14,037 runs: no fault
      the guard alone, on main         the first line's calls: 205 faults, all the time and id check's, for want of a Board part
  1,798 of the head's calls are Bash, two thirds of them drawn from commands that name a session, a number, tmux or a script of ours.
- RULE 45, the time and id check, main against the head: the 252,161 different Bash commands of the record under each of the three
  projects' configs. The same answer to each, no fault. (The builder's count is of commands as run; mine, of different ones.)
- THE ROWS: the 19 of notes/id-ahead, with the manifest's new selection: 19 RED, i19 by the new calls.
- THE SUITE on a copy, in four parts: 139 + 225 + 215 + 231 = 810 passed; the same 810 names as at 8fd30b93.
- WHAT THE TRY NOW TAKES: a ConfigError, KeyError, OSError or ValueError at the import reads as "no Board", so the id check is quiet.
  With a Board part none can come of the config, which the guard has read whole by then. Any other error is still a fault.
- WHY NO TEST SAW IT: test_the_id_check_reads_the_live_boards_and_stays_quiet_without_one takes away the Board's file, and its config
  keeps the Board part. "Without one" was never a config without one.
- NAMED, NOT BUILT, and agreed: a project with no Board of its own that names another in `projects` has that one's numbers
  unchecked. No project is so.
- THE PARTS (R64): the mend, the test, the row, the manifest, the plan's section, all in the diff. Net code: 0 lines, one moved.

NOT CHECKED: Writes and Edits old against new on the record, which rule 45's scripts do not hold; the sweep has 150 of each at most a
part. The guard run by pi's extension.
