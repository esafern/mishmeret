# A fenced role's own trial of Claude Code, `fence.py --trial`: the build's check

mishmeret-verifier, 2026-12-25. Branch builder-fence-trial at d07eeb8a (#2654), on ade604b2: NOT YET, one finding, its mend
tried (#2662). After the round, at f5d3313c: READY TO LAND.

## Finding

- **MEDIUM 1. THE LINE IN docs/REFERENCE.md DOES NOT START A TRIAL FROM THE SCRATCH.** fence.py finds its project by the
  current folder, and a trial's current folder is the project that Claude Code opens. Run with the variables that a
  role's shell has (where.py): from the project's main folder it starts; from a plain folder of the role's scratch, a
  traceback, "MISHMERET_CONFIG is not set and the current folder is in no git repository"; in another repository there, a
  traceback, no config; in a clone of Mishmeret there, "... is not there". So a trial could be made only in the
  project itself.
  THE TEST DOES NOT SEE IT: its Project sets MISHMERET_CONFIG (tests/test_fence.py:41), which agents.sh:130 takes out of
  each role's start.
  THE MEND, tried on a copy (mend.py): the line names the project, `MISHMERET_CONFIG=<its config> CLAUDE_CONFIG_DIR=...`,
  and the verb begins `claude` without that variable and MISHMERET_CONFIG_BY_SHIM; else the trial's own hooks would take
  the caller's project for theirs, since a shim keeps one set by hand (mishmeret_shim.py:73, read). The token's file is
  looked up before they go. It started from all three folders, and the build's test passes on it.

## The round (#2669), at f5d3313c: READY TO LAND

MEDIUM 1 is mended as tried, and wider, by the architect's #2665: the line names the project, and the trial inherits none of
the names of background.dropped() nor CLAUDE_CODE_AGENT, so that it is not taken for the role that began it. My note that
the door and MISHMERET_WOKEN could stay was wrong, and is withdrawn (#2667). The NIT is mended: with no config, one line.

- Of the nine names, all reached the trial at d07eeb8a and none does now (names.py). It starts from the main folder, a plain
  folder and another repository in the scratch (mend.py).
- The case again, true Claude Code in the placeholder fence: as below, `--resume` with the true list too.
- Rows t1 to t13, and two of mine (the panes' names kept; the token's file looked for too late): 15 of 15 RED.
- The guard lets the documented line through, `MISHMERET_CONFIG=` before it, alone and after a `cd` (probe.py).
- 742 test names, as before the round; none of main's gone. It merges with main; the lanes pass.
- The gate at that head, outside a fence: exit 0, 742 passed, none skipped, the 97 in it.

## What held at d07eeb8a

- THE CASE, true Claude Code 2.1.358 begun by the verb from a shell inside a placeholder Claude role's fence, with that
  role's variables, a made-up token and a stand-in server (case.py): the trial answered; `--resume <its id>` went on
  with it, the TRUE list of sessions asked from inside, which nobody had run; an unknown id and a stop of a session that
  had ended got Claude Code's own words; the role's home and another role's name were refused. After each, the role's
  home was as before, and the token in no output.
- The gate at that head, outside a fence: exit 0, 742 passed, none skipped, so the 97 that a fence cannot run are in it.
- Rows t1 to t10, each RED by the assertion it names; two of mine too (the refusal only said, the caller's folder replaced).
- No test name of main's is gone: 741 on the base, 742 here.
- The guard's question on a prompt of 60,000 characters takes 0.3 s; prompts full of such commands are not refused.
- It merges with main as it stood; the lanes pass.

## The plan's parts (R64)

fence.py, REFERENCE, the test and the rows: in the build. The gate from inside a fence: owed, the architect's 51-58
(#2652). The true token by the verb: at the first fenced role's own trial.

R5: the build uses session_refusal, token_file and home_of. It does not use role_usage.home_role, which I had named; its own
line reads a link, `..` and other letters, which home_role does not (run at the plan's review), and closes the folder of
the reviewer's own login too. Net code: fence.py +28.

NOT RUN: the file's older rows (their lines are not changed); a trial with a screen, by the verb.

Probes, in this role's keep, `tv/`.
