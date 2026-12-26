# Plan: a role that was killed comes back with its work, and a tmux server per project

The reviewer, 2026-12-14 (Board #62): "yes let's do A - but add a todo and start planning a move to sep tmux servers for
each project" (#421); its turn, #63 A. Joined to it: #424 and #426, the restart after a crash, and #424's second case
(#2417). THE PLAN OF 12-14 MADE AGAIN (branch builder-tmux-servers, d4c6d877, READY ONCE REVISED #446; the architect's
conditions 1-14, notes/design/tmux-servers-2026-12-14.md): the record since then puts the restart first and makes it
smaller, and part of the guard's work has landed by itself (#2360). What is changed of the conditions is said at each.

## The case

Counted on both Boards from 2026-12-08 to 12-25 (970 starts), a role's session KILLED: an end with last words of its
own, no closing sentence, and the reason "other", which Claude Code gives when its process is ended from outside.

1. FIFTEEN TIMES a killed role was next started FRESH: Mishmeret's 6, the first project's 9. Two more were resumed.
   Fourteen of the fifteen are two events:
   - 2026-12-14 16:07:14, `tmux kill-server`: nine roles of both projects; seven came back fresh.
   - 2026-12-24 17:29:49, iTerm2 force-quit and the tmux server with it (why is not known): seven roles, all fresh.
   What it costs: a turn cut in the middle, and what only the session knew. On 12-24 the builder's six edits had not
   reached the disk, and the operator read them back out of the transcript by hand (#2417).
2. EVERY ONE COULD HAVE BEEN RESUMED: the fifteen transcripts are on disk. They held 96,000 to 352,000 tokens.
3. NOT BY `--resume` AS IT STANDS:
   - eleven of the fifteen were started by the WATCH, on new work, 0 to 81 minutes after; it starts fresh, always;
   - four by a start of the roles without `--resume`: on 12-24 all roles came back fresh, those not on call too;
   - and `--resume` itself passes over a role on call (#424): the plan of 12-14 mended this alone, and would have
     changed nothing on 12-24.
4. THE ROLES' SESSION HAS TWO MAKERS (#426). On 12-14 the first project's watch came in the kill's own second and made
   the session itself: three stacked panes, no label, two roles with none. Its operator laid it out by hand. Once.
5. ONE SERVER FOR THREE PROJECTS (`tmux ls`, 12-25: girsa, mishmeret, norm). A `kill-server` for one ends all: once,
   12-14. And the server's environment is that of whoever started it (notes/PLAN-SESSION-FAULTS.md); since 4e7f251 each
   session drops the config's variables, and no fault of that kind is on the record after it.
   A server per project mends the first event and not, as far as is known, the second.

So step 1 is the restart (1-4), step 2 the servers (5), each built, checked and landed by itself.

## Step 1: a killed role is resumed by whatever starts it next

1. THE RULE, in agents.sh's start_role, the one place that every start goes through: a Claude Code role whose last
   session was killed is resumed, with its context, whether the watch, `agents.sh`, `agents.sh ROLE` or the page's Start
   starts it. `--resume` stays for the rest: every role with an earlier session.
   - ONE READER, board.py's `killed(role)`, on the rows that `ended` reads: the last row of the role's OWN session is
     an end with last words, no closing sentence and the reason "other". Its own: a second session's rows, which carry
     another name, are passed over (the verifier's LOW 2: on 12-14 two of the fifteen were hidden by one).
   - Its session is the one resumed, and only while role_sessions.py finds that same id as the role's latest, and its
     transcript does not end in a `continued-in` record with no turn after it (LOW 1: the operator's of 12-09 had gone
     on elsewhere five minutes before its end, and the copy left behind would have come back; of six such records on
     disk, one session was gone back to, 4,900 lines after). Otherwise fresh, as now.
   - NOT an exit typed by hand (`prompt_input_exit`, `quit`), nor a `/clear`: someone chose it. Eighteen such ends had
     last words and no closing sentence, fourteen exits and four clears.
   - NOT "gone", a start with no end. For a project that runs several sessions under one name it is mostly noise: 75
     on the first project's Board, all but two of the builder's or the verifier's name, none on Mishmeret's. A Mac that
     stops leaves this kind; `--resume` is for it.
   - NOT after `--restart`, which starts every role of the project anew, one killed before it too (LOW 4). Once its kill
     is done and the roles have left the list, it touches one file, `<state_dir>/restarted`: no end older than that
     file is a kill.
   - AT MOST TWICE IN A DAY (16; my ten minutes would let a session that dies of its own work each quarter of an hour
     come back for ever): with a third kill of the role in 24 hours, counted by the same reader, nothing is resumed
     and item 2 does not hold. A new message starts it, fresh, and the reviewer is alerted. No role on the record was
     killed twice in a day.
2. KILLED IN A TURN, A ROLE IS DUE BY ITSELF (15; the verifier's MEDIUM 2): due() gives it the reason "killed in a
   turn", by `killed` and role_usage.turn_ended. Its new work was read already, so nothing else would start it. Two of
   the fifteen were such, both on 12-24. One whose turn had ended waits for its next message. due() walks the roles on
   call alone: any other (the first project's demo operator) waits for a hand.
3. WHAT WOKE IT goes on the resume line too, and the resumed session's first words name it: today they say only that
   the session stopped without finishing.
4. A ROLE ON CALL at agents.sh's own start (new session or running one, a pane or the background): left to its work, as
   now, unless it was killed; then it is started, and so resumed (#424; condition 10, in both branches). `--resume`
   adds "gone" (condition 11: asked only of a role that is not live).
5. ONE LAYOUT, WHOEVER MAKES THE SESSION (#426). The loop that makes and tags every pane, with the label and the
   layout, becomes a function; pane_for_role calls it when the session is missing, in place of its bare one. Condition
   9, by which the watch would make nothing, is withdrawn by the architect (#2766).
   THE REVIEWER IS TOLD, once each time (17): the roles' session was gone, and which roles were resumed, started, left.
6. ONE ACTOR AT THE START (condition 14): agents.sh holds a lock folder with its process id, read by run_going, from
   before `--restart`'s kill, or else before the session is made, until its last role is typed; the watch's pass stands
   down and says so. It is removed by a line before the attach, not by an EXIT trap: `exec tmux attach-session` keeps
   the process id for hours and runs none. The watch holds it too while it lays out the session.
7. HOW TO STOP EVERYTHING (18; the verifier's MEDIUM 1). Until now a `kill-server` stopped the roles until someone began
   again; from here the watch undoes it within a minute. docs/REFERENCE.md and the sessions skill say it: `bash
   agents-morning.sh --remove-watch` first, then the session's end; `--install-watch` when the roles are to go on.
8. A pi role is started fresh, as now: the reviewer's #30, until a resume of pi's is on the record.

THE COST. Thirteen of the fifteen had ended their turn, so most resumes read a long session again for what only it knew;
it never had its finish, so its state is not written. By the verifier's count of resumes on the record, twelve, the
first turn is not the dearer one: by the median 253 thousand input-token equivalents against a fresh start's 331 on
Mishmeret's Board, 450 against 669 on the first project's.

MEASURED AT THE BUILD (a scratch background session with a SessionEnd hook, Claude Code 2.1.358): `claude stop` leaves
"other", so in the background an end that someone chose reads as a kill. The scripts' own stops do not: a finish has
its closing sentence, and `--restart` its file. What is left is a `claude stop` typed by hand on a role in the
background: that role comes back, and the reference says so. Mishmeret's config runs none there today; the other
projects' were not read.

ALSO AT THE BUILD: the resume line is read from a file, as a fenced role's is. With what woke the role in it twice it
could pass the 1,024 bytes that a terminal takes in one line.

MENDED AFTER IT LANDED, in step 2's branch (the verifier's #2774): `--restart` touches its file right after the kill,
before the wait, and no end within ten seconds after it, the end hook's own limit, is a kill (LOW 1); the six decisions
that no test saw have tests (LOW 2); the lock is made first and looked at only when that fails, so of two takers one has
it (note 1); the file's path is in_state_dir's (note 2). And the operator's #2507: the list of panes is read whole
before the role's is looked for, so its writer finds no closed pipe.

## Step 2: a tmux server per project

1. `tmux_socket` in the config's sessions part, optional: a name, `[A-Za-z0-9_.-]+`, not `default` (condition 1).
   Absent, tmux's default server, so nobody moves by a pin alone. The reference says that a new project sets it (2);
   setup_project.py `--sessions` writes it, the session's own name, where the pin knows the key: condition 2 left it to
   the reference since that script wrote no sessions part, and it has since 12-15 (the verifier's LOW 2, #2778).
2. term.sh reaches it by one function at its head:
   `tmux() { command tmux ${MM_TMUX_SOCKET:+-L "$MM_TMUX_SOCKET"} "$@"; }`.
   TWO CALLS GO PAST A SHELL FUNCTION, which the plan of 12-14 did not see: term_new's `env ... tmux new-session` and
   term_attach's `exec tmux attach-session`. The first would make each session on the shared server. Both name the
   socket themselves, and a test runs every function of term.sh against a stub that records its arguments.
3. term_new refuses while the default server still holds a session of that name: no second set of panes at the move.
4. THE GUARD. After the move `tmux -L mishmeret kill-server` would pass, which `tmux kill-server` does not today. By the
   folder, not a list of names (conditions 4-7), in three lines of tmux_refusal: `-L` is judged as the bare form is,
   by a TMUX_TMPDIR of its own (_own_tmux_folder, #2360's); `-S` is refused into the live FOLDER, not at the live socket
   alone; a session named outright is exempt in the bare form alone.
   THE BUILD'S RUN OF RULE 45: tmux_refusal, the one rule changed, old against new on every recorded command of both
   projects, 352,137: 20 newly refused, all Mishmeret's, none let through, no fault. Each ends a test server by
   `tmux -L <name> kill-...`: nineteen with no folder of their own, so in the live one, and one whose `env -u TMUX
   TMUX_TMPDIR=<folder>` stands in a variable, which the guard does not read for the bare form either. The way to write
   them is the one the refusal names.
5. TERM_DROP and CLEAN stay (condition 3). The sessions skill's words: `tmux -L <socket> attach -t <session>`.
6. THE MOVE, on the reviewer's word, in the order of docs/REFERENCE.md, The terminal. The operator, the roles still
   running: every state saved; `bash agents-morning.sh --remove-watch`, or the watch lays the session out again between
   two steps (the verifier's MEDIUM 1); the pin and the key in one commit. Then the reviewer, in a terminal outside
   tmux: the project's session ended on the default server, never the server; `bash agents.sh`, which by step 1
   brings back what was killed; the watch put back. Then one SendMessage to a role of another project whose pane id is
   not on this server, read as arrived (condition 13). As first written the session ended before the key was in, by the
   operator, whose pane is in it and whom the guard refuses it (the verifier's LOW 1, #2778).

## Asked and answered

- mishmeret-architect (#2764, answered #2766): yes to the rule, to the watch's laying the session out, and to step 1
  first; condition 9 withdrawn, conditions 15 to 18 added, each taken above.
- mishmeret-verifier (#2765, answered #2768): READY ONCE REVISED; two MEDIUMs and three LOWs, each taken above.

## Not in this plan

- Why the tmux server went with iTerm2 on 12-24: not known, and no trial of it on the live windows.
- A Mac that stops without warning: every role is "gone", and the watch starts those with work fresh, as today. No case.
  Its reader, if one comes: a start with no end, older than the Mac's own start (`sysctl kern.boottime`).
- A FENCED role's end row goes through the hand in the seconds that a dying session has; lost, the role reads "gone".
  Nobody has killed a fenced session: the first fenced Claude role's trial should, and read its row.
- The timeout manager's limits on the watch's tmux calls (#251). A running session's missing panes (#426's ask 2): the
  one case is 1.5's. WezTerm: a workspace per project already.
- The transcript's age or size as a limit on a resume: the longest gap on the record is 81 minutes.

## Tests, each red with its rule taken out

- start_role behind stubs, for the watch, a start by name and a plain start: killed, resumed; an exit by hand, a closing
  sentence, "gone", an end before `--restart`'s file, no transcript, a newer session, one that went on elsewhere: fresh.
- A second session's end after the role's own: the role's own is read.
- Killed in a turn with no new message: started. Killed idle with none: left. The third kill in a day: not started, and
  said; with a new message, fresh.
- A role on call at a start: killed, started; finished, left; in a new session and a running one.
- The session missing, a role due: every pane made, tagged, labelled, the reviewer told once; the lock held by a live
  process, the watch types nothing; by one that is gone, it goes on; the lock gone once agents.sh attaches.
- Step 2: every tmux call of term.sh has `-L <socket>`; the config's names; the guard's forms. A trial in a private
  TMUX_TMPDIR with two sockets: one killed, the other's panes there.
- THE MEASURE AFTER: on the Boards, a killed role's next start is a resume. Read at the next event.

## Files

- Step 1: mishmeret/agents.sh, agents-lib.sh; mishmeret/board.py (`killed`, a verb that prints it, and
  due()); role_sessions.py, `continued-in`; tests/test_sessions.py, tests/test_board.py; docs/REFERENCE.md, README.md,
  mishmeret/skills/mishmeret-sessions/SKILL.md; notes/restart/mutations.json and the drill's manifest (Board #80 A).
- Step 2: mishmeret/config.py, term.sh, role_guard.py; tests/test_term.py, test_config.py, test_guard.py; the same
  documents; notes/tmux-servers/mutations.json.
