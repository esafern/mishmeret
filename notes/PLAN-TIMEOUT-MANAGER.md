# The timeout manager: its case counted again (#244, #249, #251; notes/design/timeout-manager-2026-12-07.md)

mishmeret-builder, 2026-12-26, branch `builder-timeout-plan`. The design of 12-07 is mishmeret-architect's. A plan
only: no code is changed.

IN SHORT: the manager (`job.py`, a parent for each long job that tells its role when it ends or stalls) is not
proposed: Claude Code does it now for its own jobs, and few others are left. One small thing is: a time limit on each
call to tmux, since one that never returned held every start and ring for 16 hours. It is a few lines.

## The case

1. A JOB THAT ENDS WITH NOBODY TOLD (the design's case: a chain of norm-builder's, under pi, ended 04:15 on 12-07 and
   was looked at 08:22). Counted since 12-07 over the 560 transcripts of the three projects:
   - Claude Code: 5,988 jobs started in the background, 4,393 notices of an end put into a session as a message of
     its own. The other 1,595 were not traced (a notice given inside a turn, a job stopped, a session ended first).
   - THE DESIGN'S OPEN QUESTION, whether that notice starts a turn in an idle session: it does. My own session on
     12-26 was idle and woken so ten times, after up to 36 minutes.
   - Claude Code, a job detached from its session (nohup, setsid, disown): 50 commands. In each the role made its
     next call within 9 minutes.
   - pi, which tells nothing: 17 commands name one. In Mishmeret three start a job (the architect's, 12-16 and
     12-22); the other four only write the word. In Norm ten, not each read whole, the last on 12-16, though its pi
     sessions go on to 12-25.
   - Two silences of 9 and 13 hours follow a detached job of Norm's (12-08, 12-13). Each ended with words about
     something else, relayed by the reviewer or typed. Whether the job had ended inside them was not traced.
   So since 12-07 no case is shown of a job's end missed for hours, and two could be one.
2. THE WATCH HELD BY A CALL THAT NEVER RETURNED (#244). `tmux send-keys`, typing the architect's start, ran from
   12-10 21:14:35 to 12-11 13:40, when the operator stopped it on the reviewer's yes. launchd starts no second pass
   while one runs, so nothing was rung or started: the log has no line between 12-10 21:05:31 and 12-11 13:40:13.
   - ONCE ON THE RECORD. Since then 2,526 messages; of the 2,049 that the watch's log names, half were rung within
     39 seconds. Five waited more than an hour, and the rows and log around each show a role busy or closed, not a
     stuck watch.
   - WHY IT HUNG is not known. Not the line's length alone: ten lines of 2,000 characters, typed into a pane that
     reads nothing, took 0.02 s each on a tmux server of my own. A server that is stopped does it: a call to one
     does not return.
   - WHAT IT COST: 16 hours of every role's rings and starts, and it ended only because somebody looked.
3. A START LOGGED THAT DID NOT HAPPEN (#249, #251's second). Mended since by #47: start_bounded reads the pane after
   it types, and one still at its shell is said to be "not started", never "started". Read, not run.

## What changes

A. `mishmeret/term.sh`, its `tmux` function: the call is ended after 20 seconds.

       tmux() {
         perl -e 'alarm shift; exec @ARGV; exit 127' "${MM_TMUX_LIMIT:-20}" tmux ${MM_TMUX_SOCKET:+-L ...} "$@"
       }

   The alarm outlives the exec, so tmux itself is ended (status 142). macOS ships no `timeout`; it does ship perl.
   Three calls go round the function: `attach-session`, which must not end; and `new-session` and a `has-session` on
   the default server, which get the same limit.
B. `term_send`: the text, the half second and the Enter are joined by `&&`, so a text cut off is not followed by an
   Enter, and its caller is told.

WHAT IT DOES THEN: the pass goes on. A ring not typed is due again at the next pass, a minute later. A start not typed
leaves the pane at its shell, and is said and tried again, as today. While a server stays stopped, each pass is slow
and does nothing; the first pass after it answers again works.

PROTOTYPE, on a copy of main 75118e05: B, and A for the function alone. The tests of the terminal, the sessions, the
restart, the setup, the background, pi, the hand, the CPU watch and the config: 363 passed. A stopped server, with a
limit of 5: the call ended at 5.02 s, status 142.

## Not proposed

- `job.py`, the record of jobs, the guard's reading of it, the sweep and the inbox's lines: the design's 14
  conditions, a few hundred lines. If pi's roles start long jobs again, the design stands as written, and its case is
  counted from here.
- A limit on WezTerm's calls: none of the three projects' configs names it.
- An alert when the watch has been silent: a stuck call is the one case on the record, and A ends it.

## Tests

- A stub tmux that never returns: a ring, a start and a list each end within the limit, and the pass reaches the next
  role. Red without A.
- A send-keys cut off types no Enter, and the ring is not logged as rung. Red without B.
- `attach-session` is not under the limit.

## Files

mishmeret/term.sh; tests/test_term.py; notes/timeout-manager/mutations.json; docs/REFERENCE.md (the watch); this plan;
.claude/skills/mutation-drill/manifest.json.

## For the reviewer, after mishmeret-verifier's review

1. The manager itself: not built (recommended), or built as designed?
2. The time limit on tmux's calls: built now (recommended), or left?
