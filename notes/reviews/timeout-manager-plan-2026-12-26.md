# Review: notes/PLAN-TIMEOUT-MANAGER.md at 6ad33cac (#2794)

mishmeret-verifier, 2026-12-26. A plan, reviewed once, on copies in my scratchpad. tmux ran on private servers only.
Times are UTC.

VERDICT: READY ONCE REVISED. The limit on tmux's calls has its case and is worth building, but as written it does not
end most of the calls when a server is stopped, and one call it ends starts a role in another role's pane. The case
against the manager rests on a sentence that is false: five long jobs of norm-builder's, under pi, ended with nobody
told for 2 to 10 hours. The reviewer's first question has to carry them.

## The case, run again

- THE WATCH HELD (#244): true, once. The log has no line between 12-10 21:05:31 and 12-11 13:40:13 (its own clock).
  The counts since: 2,527 messages, 2,050 named in the log, median 39 s, five over an hour (one more message than the
  plan's, sent since).
- CLAUDE CODE'S JOBS (the 1,595 not traced): traced, each by its own id. 5,929 jobs since 12-07: 4,143 told by a message
  of its own; 1,375 told inside a turn or by the queue; 381 stopped by the role; 15 never ran; 15 not told. Of those 15,
  11 belong to sessions whose last record is within 2 minutes of the job's, 4 within 2 to 30 minutes. None is a job
  untold for hours in a live session. (5,929 by id; the plan's 5,988 is by line.)
- PI'S JOBS: false as written, MEDIUM 1.

## Findings

MEDIUM 1. "Since 12-07 no case is shown of a job's end missed for hours": there are five. I took every command of a pi
session since 12-07 that leaves a process behind by a lone `&`, with or without `nohup`: 25 commands in the 58 sessions,
16 of them long jobs of norm-builder's with a log. Each job's end is its log's last write; the look is the role's first act
after it.

    started        ended           first act after    unseen    ended by
    12-08 10:13    12-08 10:38     12-08 20:14        9.6 h     a relayed message
    12-08 21:23    12-08 21:29     12-08 23:40        2.2 h     typed words
    12-08 23:40    12-09 00:27     12-09 08:58        8.5 h     "go"
    12-17 13:39    12-17 15:02     12-17 20:38        5.6 h     "status"
    12-22 18:57    12-22 21:58     12-23 05:52        7.9 h     "status"

  - The other eleven were looked at within 36 minutes, ten of them within 3, since the role was still in its turn.
  - The role's last words before the first silence were that the job was still running. After the third it slept 1,700 s
    more on a job that had ended eight and a half hours before. Release 0.3.0 waited on the fourth. Two of the five ran
    over a night, so part of those waits would have passed anyway.
  - The plan's count missed the last two because neither command holds `nohup`; "the last on 12-16" is wrong for the
    same reason (12-17, 12-21, 12-22, 12-23). It missed the second and third because unread.py finds a session by
    "2026-12-", the id cut short, and so reads the first file that holds that hour.
  - The silence of 12-13 17:01 is not Norm's: it is a session of Mishmeret's folder. The two jobs Norm started that
    day were seen within a minute of their ends. Not a case.
  IF NEVER FIXED: the reviewer decides question 1 on "two could be one" when it is five, the latest four days ago.
  WHAT TO PUT TO THE REVIEWER: I agree that job.py is not to be built for this. Between it and nothing there is a small
  step: a long job's last command sends its own role a Board message, and the watch rings it. Today `send` refuses a
  role's message to itself (board.py:1497). On a copy, with such a message let onto the Board, `rings` gave the ring for
  an idle pi session and none for a busy one. The last two of the five ran while Norm's watch was ringing. It tells of an
  end, not of a stall or of a job killed with its shell. NOT RUN: the guard on such a command line; a real pi session.

MEDIUM 2. The limit does not end a call whose output is captured, while the server is stopped. A tmux client hands its
output to the server, so a stopped server keeps the pipe of `$(...)` open after the client is dead, and bash waits on.
Limit 2 s, the server let go at 9 s:

    has-session, not captured (the one form hang.sh tried)                          2.0 s
    term_panes, term_cmd, term_tag_of, term_list, in_prompt's capture, term_split,
    and term_send as type_to calls it                                               9.0 s each, as long as the server

  So "the call is ended after 20 seconds" and "each pass is slow and does nothing" are false for a stopped server, the
  one cause the plan could reproduce. For a server that answers others while one call hangs (#244), A does work: run.
  IF NEVER FIXED: a stopped server holds the watch as long as before, with the limit in place.
  ONE FORM THAT WORKS, run: perl stays as the parent, reads tmux's output through a pipe of its own and prints it, and
  kills tmux at the alarm. All eight ended at 2.0 s. new-session with no server running returns at once, and the server
  it starts outlives the limit. The suites run with it: see CHECKED.

MEDIUM 3. Your question 3: yes. A `split-window` that is ended part-way starts the role in another role's pane.
`p=$(term_split ...)` is not checked in lay_out (agents.sh:313) and pane_for_role (agents.sh:334). The pane's id comes
back empty, and `tmux -t ""` takes the active pane. Run with one split cut: "book-builder: started in " with no pane,
status 0, the builder started in the operator's pane, whose tag was written over.
  This fault is there today when a split fails for another reason ("no space for new pane": run on 6ad33cac unchanged).
  A makes it reachable by a slow server.
  IF NEVER FIXED: one role's session is started, and later rung, in another's pane. The fix is a check at both lines.

LOW 1. A start that is cut is not "tried again, as today". start_bounded's status 1 keeps the ten-minute stamp; only 4,
a start that was typed and lost, removes it. Run: "not started - its pane %1 says why", though the pane says nothing,
then at the next pass "started here in the last ten minutes - not started again".
  IF NEVER FIXED: ten minutes' wait after each cut start, and a line that sends the reader to an empty pane.

LOW 2. A text that is cut is typed later. Three rings cut while the server was stopped were all typed when it went on,
on one line with no Enter, and the next pass's text came after them. In use, in_prompt then finds words in the prompt
and the role is not rung until somebody clears it. A split that is cut is made later too, a pane with no tag.
  So "the first pass after it answers again works" is false if a send was in flight.
  IF NEVER FIXED: after a stopped server, the roles rung meanwhile stay unrung, and the log says "(words)". The plan
  should say so at least; clearing the line before a retry is the builder's to weigh, since the words may be the reviewer's.

NOTE 1. A `has-session` that is cut reads as "no session": agents.sh tries new-session, gets "duplicate session", and
starts nothing (run). By reading, the watch may then say that the roles' session was gone and is made again. A cut
new-session leaves a session with one untagged pane; a cut respawn-pane does no harm. Both read, not run.
NOTE 2. Each cut writes a line of bash's own to the log, "Alarm clock: 14 perl -e ...".

## Your question 4: is 20 seconds long enough

Yes, on what I measured. A private server under macOS's background policy (`taskpolicy -b`), six busy processes beside it
under the same policy, panes with full history: 44 rounds of each call, but four of split-window and one of new-session
with no server running. The slowest of all was 0.13 s (display-message); capture-pane and new-session, either way, 0.12;
split-window 0.11; the rest 0.10 or less. Not measured: a machine short of memory, or just awake from sleep.

## Checked

- The plan's A and B on a copy: test_guard whole (113 passed), test_term and test_restart (38 passed). The plan's 363
  did not name test_guard, which reads term.sh.
- The parent form on a copy: test_term and test_restart (38), test_sessions (107), test_setup_project (6),
  test_background (49): all passed.
- The package's Python calls no tmux of its own; every call is term.sh's.
- NOT CHECKED: a real pass of the watch under launchd; WezTerm; Linux; why #244's call hung.

The probes are kept in my worktree's `.night/verifier-keep/tm/`, with no transcript's text.
