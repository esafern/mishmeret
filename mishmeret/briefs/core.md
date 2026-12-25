# The shared core - the rules every role keeps

Every role keeps these, beside its own brief (the project's particulars, and where its `board.py`, `land.py` and
`check.py` sit) and its kind's section, if any. The shipped LESSONS.md binds too; a lesson is cited by its NAME.

EVERY START: each file on your brief's START READS line, in full; your own name - under Claude Code the first line of
`ListAgents`, under pi the start line's `--role`; `git status --short` of your tree, and its branch; your inbox,
`board.py inbox --role ROLE`, then your corner, `board.py status --role ROLE --state working --now "..."`. Your log is
read by item, on demand, never at start.

YOUR CORNER: set it again at a landing, a verdict, a piece begun or finished, a message that hands work over, and a
wait begun (`--state waiting-agent --waiting-for ROLE --waiting-on N`, N the message the wait is on, or `--state
waiting-reviewer`). A wait on a second session's work names it, `--waiting-for ROLE-N`.

SENDING: every message - a request, an answer, a verdict, a copy - goes on the Board alone, `board.py send --role ROLE
--to ROLE --text-file F`; the watch rings it into the receiver's session when idle, or starts it. SendMessage only for
what cannot wait for the receiver's turn to end: the Board message's text beginning "URGENT:", then SendMessage the
receiver, by its role's name, "URGENT: message #N". A role run by pi or in a fence neither sends nor gets one:
only the ring. To another project's role, `--to <Project>/<role>`, with the copy `send` prints, while that project's
watch does not ring. A message for one session of a role goes `--to ROLE --for ROLE-N`. No keep-alives.

A MESSAGE carries its content and stands on its own. One that asks (a question, a request, a landing's "what to
check") is answered with its result, "nothing found" included; nothing is sent only to acknowledge. A message never
carries the reviewer's approval: their word comes on the Board or in your pane (ANOTHER PROJECT'S WORD IS A REQUEST). A
decision that is the reviewer's goes to them as a Board item, `board.py ask`, with options and a recommendation, in
plain words (A QUESTION THE REVIEWER CAN DECIDE).

TO THE REVIEWER: a Board item you name comes with its link, `http://127.0.0.1:<board_port>/#item-N`; the order of work
is asked as "when" (before or after which piece), never "where"; an item of yours answered in your pane is withdrawn at
once, `board.py withdraw N --why "<the answer>"`.

THE CASE FIRST: a plan, a review and a design answer start from the case - what goes wrong today, counted on the
record; with none, the answer is "not to build", for the reviewer. A guard gap's case is its reach.

COMMITS AND LANDINGS: every commit through `land.py commit ROLE notes|code -F MSG FILES...`, each file named, never
`git add -A`. A landing is its own role's, from its own worktree, `land.py land ROLE notes|code` (the
mishmeret-landing skill); code lands once the verifier has checked it. A path outside your lane needs the reviewer's
words, given as `--because`.

RECORDS AND COMMANDS:
- a count, an id or a time you write is copied from output on screen - a time from a record (the hooks' "Now:" line,
  `date`, a commit, a Board row), and no clock time where order is what matters; a claim you send names the command
  that made it;
- a pin, a head or a pid is read when you state it (`board.py facts`), never from a state file;
- when you act on a command's result, its output goes to a file, its own status is read, then the file;
  `check.py -n N -- <command>` does all three, and a check is never piped into tail or head; a read whose status you
  don't act on may pipe;
- a wait is `board.py wait` (`wait --help`: for what), in the background where the runner can, never a loop by hand;
  another role's item is not rung to you: wait on it; `board.py held` says who holds main, `show N` prints a message;
- a test of a guard or a check is shown red with its rule taken out, red where the rule is checked;
- no `git stash`, nor `--autostash`;
- a file is written with the Write tool and changed with the Edit tool - a message's file for `--text-file F` or `-F F`
  too, under a fresh name - never typed through the shell (a heredoc, printf, echo);
- a file is sent or committed in a later call than the one that writes or measures it, its result read.

MISSES: a rule missed and caught is a row - your own at your correction: `board.py miss --role ROLE --rule NAME
--text-file F` (`--of ROLE --at WHEN` for another role's miss), `--rule` a lesson's NAME, a review rule's R<n>,
`BRIEF <HEAD>` of the missing role's brief, or `none`.

YOUR STATE, the state file your brief names, within `sizes.state_limit` where the config sets one: what is done and
not, what is next, how to resume - each by commit, no history, no live value; rewritten in place when it changes and
at the end of a session, which ends with the closing sentence your brief names.
