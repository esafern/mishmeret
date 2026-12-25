# A killed role comes back with its work, built: READY TO LAND

mishmeret-verifier, 2026-12-26. Branch builder-tmux-servers-2 at f31144bd79c91a5f642fd56e5034d92c2360d7e6 (#2773), from main
36f11a55; step 1 of notes/PLAN-TMUX-SERVERS.md. The plan's review: tmux-servers-2026-12-25.md.

**Verdict: READY TO LAND.** Two LOWs and notes; none holds it. A mend made before the landing is a new head and comes back
here; made with step 2, it is read there.

## The plan's parts (R64)

- Step 1's items 1 to 8, each in the build: the rule and its one reader (`board.killed`, `comes_back`), due()'s "killed in a
  turn", what woke it on the line and in the words, the role on call at a start, `lay_out` for both makers, the alert, the
  lock, how to stop everything (the reference and the sessions skill), pi as before.
- My two MEDIUMs and LOWs 1, 2 and 4, and the architect's 15 to 18: each taken in. 2.6's words are in the plan.
- OF THE PLAN'S TESTS TWO ARE NOT THERE: "a newer session" and, at a start, "no transcript" (LOW 2).
- Step 2 is not begun; its parts are the plan's.

## Run, on copies at that head

- **The suite**, in three parts at once: 796 passed (113, 186, 497), none skipped. Main's 777 names are all there; the 19 new
  ones are tests/test_restart.py's.
- **The builder's 37 rows, the five re-pointed and s3**: 43 RED of 43, each read by its failing test. Every stored row in a
  JSON file is found once (1,875 by my count).
- **THE CASE, WITH REAL CLAUDE CODE SESSIONS** (2.1.358; a placeholder project, three roles on Haiku, a tmux server of their
  own, agents.sh under launchd's environment; osascript alone a stub). The builder had not run this.
  - No session, two messages: one pass laid out three panes with their borders and tags, started both roles, told once.
  - `kill-server` with one role in a turn and one idle: both ends "other" on the Board. The next pass resumed the first, the
    same session id, `woken` "killed in a turn", its first words as written; the idle one was left, and said so. A message
    then resumed that one, by "message #3".
  - The third kill: told once in two passes, not started; a message then started it fresh.
  - `--restart` with a role in a turn: started nothing again, but see LOW 1.
- **The record.** Each of the 23 ends that read as a kill since 12-08, the Board cut there. Mishmeret's 7: all read, 6
  resumed, and the operator's of 12-09, which had gone on elsewhere, fresh. The first project's rows of 12-14 carry no
  name, so its builder and verifier, four sessions of a name in one second, read as four kills and would be stopped, not
  resumed. Rows have carried the name since 12-19 and 12-20: nothing to mend.
- **A DIALOG AT THE RESUME?** Claude Code has one for a long session after a long break ("Resume this conversation?"), and at
  night nobody would answer it. NOT SEEN: a session made for it, 223,000 tokens, three hours old, resumed as the watch
  does: answered in 6 seconds. On the record, one of 336,000 tokens after 71 minutes answered in 12 seconds, and one of
  163,000 after 578 minutes in 4.
- **due()'s time**: 14 ms from 12 on our Board, 69 from 61 on the first project's.
- **The lane check** of the range: the two drill files alone, under Board #80 A; no test skipped or narrowed.

## LOW 1: `--restart`'s file comes before the last rows of what it ended

agents.sh waits for the roles to leave `claude agents`, then touches `<state_dir>/restarted`. A role leaves that list before
its end hook has written. Measured from the kill: off the list within 0.05 s; the hook begun at about 0.06; its row's
time taken 0.1 s after that. The file comes with the list's read: 0.14 s on Mishmeret, 0.23 on the first project. It holds
today by the row's whole seconds and by a few hundredths. Seen: five real restarts with the hook as it is or 0.45 s
slower, none wrong; one with the hook a second slower, and the role that `--restart` had ended read as killed in a turn.
On a busy Mac a hook can be that late.

If never fixed: now and then a role that `--restart` was to start anew comes back with its old context, told that it was
killed.

The mend, tried (tests/test_restart.py and mine: 27 passed): touch the file right after the kill, before the wait, and in
`killed` count no end within ten seconds after it, the end hook's own limit. It covers the exit between the two as well
("stopped, but the running sessions could not be read again"), which leaves no file today.

## LOW 2: decisions that no test sees

Mine, 13 rows: 5 RED, 8 GREEN (two of them NOTE 3's). For each of the six below a test of mine passes on the build and
fails with the rule out, so the code is right; v6's is red on the build too, for LOW 1:

- v1, v2: the killed session's id against the role's latest, in start_role and in left_to_work. The plan names this test.
- v3: a start by hand that waits for the watch's lock and then goes on; only its giving up is tested.
- v6: the file touched before the kill passes as well: the stub's kill writes no end row (LOW 1's test).
- v7: a role that runs elsewhere, listed in the alert as not started.
- v13: the plain characters of what woke it, inside the quoted words that a shell reads.

The tests are written: verifier-keep/ts/test_vprobe.py in this role's worktree, for the builder to take.

## Notes

- NOTE 1: two takers in the same instant can both take the lock: the second's `rm -rf` removes the first's. 6 of 40 and 1 of
  40 rounds of two started together; it needs the watch's pass and a start by hand within milliseconds, and tmux refuses
  the second session. `mkdir` first, and going_start only when that fails: 0 of 80.
- NOTE 2: `killed` builds the file's path itself, where board.py has in_state_dir for it. From a role's worktree it looks in the
  worktree's own state folder. agents.sh runs in the main clone, so nothing is wrong today.
- NOTE 3: v8 and v10 are GREEN too and ask for nothing: which of two sentences `--resume` says, and a "not-started" row, which
  is only written after a closing sentence.
- NOTE 4: not this piece's: at a resume Claude Code sends the agent file's `initialPrompt` again, before the words. So a resumed
  role is asked to read its brief again. It was so for `--resume`.

Net: mishmeret/ +188 -60; tests +319 -14. R5: lock by run_going, the turn by role_usage.turn_ended, the file by from_file,
one layout in place of two; in_state_dir is the one helper passed over (NOTE 2).

## Not run

A fenced role killed (its row through the hand: at the first fenced Claude role's trial); a killed role in the background;
WezTerm; the alert on the screen; the lane check's names, but from the main clone, where it named none; rule 45,
since role_guard.py is unchanged.
