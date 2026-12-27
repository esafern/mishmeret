# The timeout manager: its case counted again (#244, #249, #251; notes/design/timeout-manager-2026-12-07.md)

mishmeret-builder, 2026-12-26, branch `builder-timeout-plan`. The design of 12-07 is mishmeret-architect's. A plan
only: no code is changed.

IN SHORT: five long jobs of norm-builder's, under pi, ended with nobody told for 2 to 10 hours. The manager designed
for that (`job.py`, a parent for each long job) is a few hundred lines; proposed in its place is a small step: a job's
last command may send its own role a message, and the watch rings it. And a time limit on each call to tmux, since one
that never returned held every start and ring for 16 hours.

REVISED on mishmeret-verifier's READY ONCE REVISED (#2795; notes/reviews/timeout-manager-plan-2026-12-26.md): the case
of the jobs' ends (MEDIUM 1; the first text said there was none), the limit's form (MEDIUM 2), a split cut part-way
(MEDIUM 3), a cut start and a cut text (LOW 1, 2).

## The case

1. A JOB THAT ENDS WITH NOBODY TOLD. Since 12-07 (the end is the log's last write; UTC):

       ended         first act after it    unseen    what ended the wait
       12-08 10:38   12-08 20:14           9.6 h     a message relayed by the reviewer
       12-08 21:29   12-08 23:40           2.2 h     typed words
       12-09 00:27   12-09 08:58           8.5 h     "go"
       12-17 15:02   12-17 20:38           5.6 h     "status"
       12-22 21:58   12-23 05:52           7.9 h     "status"

   All five are norm-builder's, under pi, which tells a session nothing. They are the verifier's finding; I read the
   words that ended each wait, and the first act after, in the sessions. The ends are the verifier's reading. Eleven
   more of its long jobs were looked at within 36 minutes. The last two of the five ran while Norm's watch was ringing.
   Two ran over a night, part of which would have passed anyway.
   - Claude Code tells its own: 5,929 jobs, 15 not told, each of those within 30 minutes of its session's last record
     (the verifier's trace, by each job's id). The design's open question, whether the notice starts a turn in an idle
     session: it does. My own session on 12-26 was idle and woken so ten times, after up to 36 minutes.
   - MY FIRST COUNT WAS WRONG: it looked for `nohup`, which two of the five do not hold, and my script read the wrong
     session for two others, its id cut short.
2. THE WATCH HELD BY A CALL THAT NEVER RETURNED (#244). `tmux send-keys`, typing the architect's start, ran from
   12-10 21:14:35 to 12-11 13:40, when the operator stopped it on the reviewer's yes. launchd starts no second pass
   while one runs, so nothing was rung or started: the log has no line between 12-10 21:05:31 and 12-11 13:40:13.
   - ONCE ON THE RECORD. Since then 2,526 messages; of the 2,049 that the watch's log names, half were rung within
     39 seconds. Five waited more than an hour, and the rows and log around each show a role busy or closed, not a
     stuck watch.
   - WHY IT HUNG is not known. Not the line's length alone: ten lines of 2,000 characters, typed into a pane that
     reads nothing, took 0.02 s each on a tmux server of my own. A server that is stopped does it.
   - WHAT IT COST: 16 hours of every role's rings and starts, and it ended only because somebody looked.
3. A START LOGGED THAT DID NOT HAPPEN (#249, #251's second). Mended since by #47: start_bounded reads the pane after
   it types, and one still at its shell is said to be "not started", never "started". Read, not run.

## What changes

A. EACH CALL TO TMUX ENDS WITHIN 20 SECONDS: `mishmeret/term.sh`, its `tmux` function. perl stays as the parent, reads
   tmux through a pipe of its own, prints what it says, and kills it at the alarm, status 142. An `exec` under the
   alarm is not enough: a tmux client hands its output to the server, so `$(tmux ...)` waits on a stopped server after
   the client is dead. Three calls go round the function: `attach-session`, which must not end; and `new-session` and
   a `has-session` on the default server, which get the same limit. 20 s: the slowest good call that the verifier
   measured, on a machine kept busy, took 0.13 s.
B. A CALL THAT WAS CUT IS NOT TAKEN FOR ONE THAT WORKED:
   - agents.sh's two `p=$(term_split ...)` are checked: with no pane's id, nothing is tagged or typed. Today an empty
     id is tmux's active pane, so a failed split starts the role in another role's pane, and writes over its tag.
   - `term_send`: the text, the half second and the Enter are joined by `&&`.
   - a start whose typing was cut takes its ten-minute stamp away, as one still at its shell does, so the next pass
     tries again.
   - a `has-session` that was cut (142) is not "no session": the pass ends, saying so.
C. A JOB'S LAST COMMAND MAY WAKE ITS ROLE. `board.py send --role R --to R --self` is let through, a message from a
   role to itself; without `--self` it is refused as today, since it is most often a slip. The watch then rings the
   role when it is idle, by the rules it has. A job's line ends so:

       ... > run.log 2>&1; python3 .claude/board/board.py send --role R --to R --self --text-file end.txt

   It tells of an end, not of a stall, nor of a job killed with its shell.

WHAT IT CANNOT DO: a text already on its way when the server stops is typed when it goes on, with no Enter: that role
has words in its prompt, is not rung, and the log says "(words)", until somebody clears them. A split cut part-way can
still make its pane later, with no role's tag. While a server stays stopped each pass does nothing; the first pass
after it answers again works, but for such a prompt.

PROTOTYPE, on a copy of main 75118e05: A for the function alone, and `term_send`'s `&&`. The tests of the terminal,
the restart, the sessions, the background and the setup: 200 passed. On a stopped server of my own, limit 2 s, let go
at 9 s: term_has, term_panes, term_tag_of, term_list, term_split, term_capture and term_send, each output captured,
ended at 2.0 s. The text sent then stood in the pane later, and the split's pane was there. C and the rest of B were
not prototyped; the verifier let such a message onto a copy's Board, and `rings` gave the ring for an idle pi session
and none for a busy one.

## Not proposed

- `job.py`, the record of jobs, the guard's reading of it, the sweep and the inbox's lines: the design's 14
  conditions. If a stall or a killed job is what is missed next, the design stands as written.
- A limit on WezTerm's calls: none of the three projects' configs names it.
- An alert when the watch has been silent: a stuck call is the one case on the record, and A ends it.

## Tests

- A stub tmux that never returns, its output captured and not: a ring, a start and a list each end within the limit,
  and the pass reaches the next role. Red without A; the captured form red with a plain `exec`.
- A split that fails, or is cut: no role is typed or tagged in another's pane, at both places. Red without B.
- A send-keys cut off types no Enter, and the ring is not logged as rung. With no answer from the server, a ring types
  nothing. A start cut off is tried at the next pass. A `has-session` cut off makes no session.
- `attach-session` is not under the limit.
- C: `--to` one's own role is refused without `--self`; with it the row is written, and an idle session is rung, a
  busy one not. The guard on the whole line above, as each role. A real pi session is rung (tests/pi/'s scripted
  provider).

## Files

mishmeret/term.sh, mishmeret/agents.sh, mishmeret/board.py; tests/test_term.py, tests/test_restart.py,
tests/test_board.py; notes/timeout-manager/mutations.json; docs/REFERENCE.md (the watch; a long job's end); this plan;
.claude/skills/mutation-drill/manifest.json. A line in a role's brief on ending a long job so is each project's own.

ANSWERED A on the page, Board #203, 2026-12-26: A, B and C built, `builder-tmux-limit`.

## The build, 2026-12-26

- A and B as planned: `limited` in term.sh, 142 when a call was cut. Four things more, each the same rule at one more
  place: panes not listed are not "no panes" (the role was given a second one); a silent default server is not one
  without the session; a finish whose /clear was not typed is told to the reviewer; a start by name says it has no pane.
- C with two rules of its own. `--self` passes the refusal of an old text (Board #202), since each run of a job ends in
  the same words; the verifier found the same (#2798's MEDIUM). From a second session it goes to that session.
- A REAL WATCH PASS on a real tmux server of its own, stopped, limit 2 s: a pass with a start due ended after 2.9 s and
  did nothing, one with a ring due after 2.5 s. Let go, the next pass started the role, and rang it.
- NOT YET (#2809, notes/reviews/tmux-limit-build-2026-12-26.md): B did not hold where a session's pane is looked for by
  its process. The night run typed into another role's pane, a fenced role's finish was lost with no word, and a role
  due its finish was said to run elsewhere. Mended as the verifier's own mend does. Then each read of tmux and each use
  of its answer was gone through, and three more were mended in the night run: a screen not read is not a role that did
  not say it is ready; no /exit after a /clear that was cut; a finish command or question that was cut is not typed
  over, but left for the reviewer.
- LEFT: a /clear or /exit that was cut is typed again at the night run's next pass. If the first came through after all,
  with no Enter, the role gets "/clear/clear" as words. The /exit after it is a line of its own, so the role still
  closes: the verifier ran the night run on a real tmux server stopped at one call, each call in turn (#2842), with a
  stand-in for the session. Not run with a real Claude Code, where the words may begin a turn before the /exit.
- LEFT (#2842's NOTE 1): a finish command cut at its Enter still arrives when the server goes on. The role then
  finishes, though the reviewer was told "not typed - left open for you". It takes a stop in the half second between the
  text and its Enter.
- LEFT, a silence that does no harm: the morning's script says "its pane was not found", or "did not finish; look at its
  pane"; a start by name says "its pane is not at its shell". Nothing is typed.
- The verifier ran C under a real pi session: the job's end was put on the Board, rung, and sent to its model.
- Mutations: notes/timeout-manager/mutations.json, 35 rows, each red. 14 stored rows re-pointed, each red.
- If tmux stops between a start's Enter and the look at its pane, the start counts as made, and the role is tried again
  only after its ten minutes.

## For the reviewer

1. A long job's end: the small step, C (recommended); the manager as designed; or neither?
2. The time limit on tmux's calls, A and B: built (recommended), or left?
