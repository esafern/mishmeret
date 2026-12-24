# An audit of the whole repository, at 80be5293 (2026-12-24)

Asked for by the reviewer in this role's pane. A report alone: no code changed, nothing sent to the builder; the
reviewer picks by number. Load assumed: one Mac, one person, three projects, up to about fifteen sessions at once.

## Must fix

1. A VERDICT TAKEN BACK STILL LANDS (land.py:627, `verdict_refusal`). It gathers every READY TO LAND this role ever sent
   the lander and never reads a later NOT YET on the same head; hand.py:88 keeps the last word on each head. Run: a
   probe in test_guard.py's placeholder clone, READY TO LAND then NOT YET, red ("still lands"). On the record: 0 of 184
   typed verdicts was taken back, so it has not happened. Fix: hand.py's `last` in land.py, and the probe as its test.
   If never fixed: a fault found after the verdict lands all the same.
2. ONE STUCK TERMINAL CALL STOPS EVERY START AND EVERY RING (term.sh, no call has a time limit; launchd starts no second
   pass while one runs). It happened: #244, #251, one `tmux send-keys`, 16 h 26 min. The timeout manager that would
   mend it is planned, not built. Fix now: one timer in `agents.sh --watch` that ends a pass after five minutes and
   logs it; #249's fault with it (a start cut off is logged as done).

## Should fix

3. THREE OF FOUR ROLES HAVE THE GUARD ALONE (fence.py:31, HOMES holds pi). Known, and decided (Board #168 A: the fence
   replaces the open items of the 12-20 audit). Asked of the guard at main's code, on a copy: those items' commands
   still pass. Fix: the fence's Claude half, the builder's next, before any new pattern in the guard.
4. A CODE LANDING HOLDS MAIN ABOUT 16 MINUTES (land.py:245, :979). 96 holds over two minutes since 12-15, 20.7 hours in
   all; the last fourteen 14.7 to 21.1 minutes. The branch's gate and main's run side by side, then the same tests run
   a third time on the frozen copy. The suite in three parts at once, today: 791 s of tests in 407 s. Fix: the third
   run in three parts.
5. THE NIGHT RUN READS A WAITING ROLE AS A WORKING ONE (agents-morning.sh:369). The pattern takes `board.py wait N`
   alone; `wait N --timeout S` and M96's `wait --text|--file|--main|--port|--gone` do not match (run). Open since the
   12-15 audit's item 6. Fix: `board\.py wait `, and a test.
6. A ROLE THAT CANNOT BE RUNG IS TOLD TO NO ONE (agents.sh:434). Words standing in its prompt stop the ring, rightly;
   the one trace is a line a minute in next.log. On it: 8.3 h (12-09, #164), 6.7 h (12-17, #1285), 1.2 h, 1.0 h. Fix:
   `alert` once, after 30 minutes.
7. THE CPU WATCH TEACHES A LOOP WITH NO END (cpu_watch.py:147). `until grep ...; do sleep 30; done` never ends if the
   job stops while the mode is on. Fix: `board.py wait --text F WORDS`, which has a limit, as the core asks.
8. EACH CODE LANDING COPIES 294 OLD PINS (land.py:947). 90,598 of the main clone's 96,461 files, 1.4 GB. Twenty pins:
   1.5 s to copy, 0.5 s to remove, so about 30 s for all, by that sample. 124 are 14 days old or more. Fix: `land.py
   hand prune`, already written, once the hand is on, and after each pin's move.
9. FIVE NEAR-COPIES OF ONE JOB'S INSTALL (agents-morning.sh:84-281). A change to PATH or to the launchctl step is made
   five times. Fix: one function for the file and its load, about 70 lines fewer.

## Nice to have

10. THE EFFORT REPORT'S "USER SETTING" COLUMN IS WRONG FOR A NEW MODEL (effort_report.py:29, :53). Its ids are written
    by hand and end at Opus 5.5: run today it prints that model's setting for sessions on Opus 5.6. The report itself
    says that the column decides nothing for a role. Fix: the column, `user_effort` and `MODEL_IDS` out, about 20 lines.
11. SERVER.LOG IS 99% THE PAGE'S OWN POLLS (board_server.py:1139): 43,044 of 43,372 lines. Fix: a good `GET /api/` is
    not logged.
12. LINES THAT DO NOTHING OR MISLEAD: `import link_skills` (setup_project.py:30) and `LEVELS` (effort_report.py:24) are
    used nowhere; three reports' usage lines name `.claude/hooks/`, where no project here keeps them.

## Looked at, no finding

The Board's record (11,001 rows read in 0.04 s of CPU) and its lock; the page's escaping, Host and Origin checks; the
landing's lock and stamps; the ref and push hooks; the fence's text; `HAND_RUN` in land.py, which the first project's
test reads; a withdrawn item whose answer would be hidden (0 of 34 on the record).

## Not read

role_guard.py but for its `main`, its messages' rules and fifteen commands asked of it; the page's JavaScript;
config.py's second half; setup_project.py, project_shim.py, start_reading_report.py, size_report.py and
time_precommit.py but for their heads; pi_guard.ts, demo.py; most tests; REFERENCE. Not run: a stuck tmux call, a night
run, launchd's jobs.

Probes: `.night/verifier-keep/audit/`.
