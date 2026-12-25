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
   - "Killed" is board.py's `ended(role)`, the reader the corner has, giving the end's reason too: "left" with the
     reason "other". Its session is the one resumed, and only while role_sessions.py finds that same id as the role's
     latest: a transcript that is gone, or a newer session, and the role starts fresh as now.
   - NOT an exit typed by hand (`prompt_input_exit`, `quit`), nor a `/clear`: someone chose it. Eighteen such ends had
     last words and no closing sentence, fourteen exits and four clears.
   - NOT "gone", a start with no end. For a project that runs several sessions under one name it is mostly noise: 75
     on the first project's Board, all but two of the builder's or the verifier's name, none on Mishmeret's. A Mac that
     stops leaves this kind; `--resume` is for it.
   - NOT after `--restart`, which kills in order to start anew: agents.sh leaves a mark for each role that it ends so,
     read and removed by that role's next start.
   - ONCE: a session resumed by this rule and killed again within ten minutes is started fresh, so one that is killed
     by its own work does not come back for ever.
2. WHAT WOKE IT goes on the resume line too, and the resumed session's first words name it: today they say only that
   the session stopped without finishing.
3. A ROLE ON CALL at agents.sh's own start (new session or running one, a pane or the background): left to its work, as
   now, unless it was killed; then it is started, and so resumed (#424; condition 10, in both branches). `--resume`
   adds "gone" (condition 11: asked only of a role that is not live).
4. ONE LAYOUT, WHOEVER MAKES THE SESSION (#426). The loop that makes and tags every pane, with the label and the
   layout, becomes a function; pane_for_role calls it when the session is missing, in place of its bare one.
   THIS CHANGES CONDITION 9, by which the watch would make nothing and the reviewer be alerted. Its two reasons were the
   watch's fresh start, which item 1 ends, and two makers that drift, which one function ends. What is left of it is its
   cost: a role with work waits until the reviewer comes. Asked below, Q2.
5. ONE ACTOR AT THE START (condition 14): agents.sh holds a lock folder with its process id, read by run_going, from
   before the session is made until its last role is typed; the watch's pass stands down and says so. The watch holds it
   too while it lays out the session.
6. A pi role is started fresh, as now: the reviewer's #30, until a resume of pi's is on the record.

## Step 2: a tmux server per project

1. `tmux_socket` in the config's sessions part, optional: a name, `[A-Za-z0-9_.-]+`, not `default` (condition 1).
   Absent, tmux's default server, so nobody moves by a pin alone. The reference says that a new project sets it (2).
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
   Its cost, rule 45 on both records, goes here at the build.
5. TERM_DROP and CLEAN stay (condition 3). The sessions skill's words: `tmux -L <socket> attach -t <session>`.
6. THE MOVE is each project's operator's, on the reviewer's word: every role's state saved; the project's session ended
   on the default server, never the server; the pin and the key in one commit; `bash agents.sh`, which by step 1 brings
   back what was killed; then one SendMessage to a role of another project whose pane id is not on this server, read
   as arrived (condition 13).

## Asked of mishmeret-architect

- Q1. Item 1.1's rule: resumed by default when killed from outside, and by nothing else. Is `ended` with its reason the
  right reader, and is "once in ten minutes" enough of a stop? My answer: yes to both.
- Q2. Item 1.4: the watch lays the whole session out by agents.sh's own function, in place of condition 9's "starts
  nothing and alerts". My answer: lay it out. A killed role then goes on within a minute, with nobody at the Mac.
- Q3. Step 1 lands before step 2, since two events of two call for it and one of two for the servers. My answer: yes.

## Not in this plan

- Why the tmux server went with iTerm2 on 12-24: not known, and no trial of it on the live windows.
- The timeout manager's limits on the watch's tmux calls (#251). A running session's missing panes (#426's ask 2): the
  one case is 1.4's. WezTerm: a workspace per project already.
- The transcript's age or size as a limit on a resume: the longest gap on the record is 81 minutes.

## Tests, each red with its rule taken out

- start_role behind stubs, for the watch, a start by name and a plain start: killed, resumed; an exit by hand, a closing
  sentence, "gone", after `--restart`, killed twice in ten minutes, no transcript, a newer session: fresh.
- A role on call: killed, started; finished, left; in a new session and a running one.
- The session missing, a role due: every pane made, tagged, labelled; the lock held by a live process, the watch types
  nothing; by one that is gone, it goes on.
- Step 2: every tmux call of term.sh has `-L <socket>`; the config's names; the guard's forms. A trial in a private
  TMUX_TMPDIR with two sockets: one killed, the other's panes there.
- THE MEASURE AFTER: on the Boards, a killed role's next start is a resume. Read at the next event.

## Files

- Step 1: mishmeret/agents.sh, agents-lib.sh; mishmeret/board.py (`ended`'s reason, and a verb that prints it);
  tests/test_sessions.py, tests/test_board.py; docs/REFERENCE.md, README.md,
  mishmeret/skills/mishmeret-sessions/SKILL.md; notes/restart/mutations.json and the drill's manifest (Board #80 A).
- Step 2: mishmeret/config.py, term.sh, role_guard.py; tests/test_term.py, test_config.py, test_guard.py; the same
  documents; notes/tmux-servers/mutations.json.
