# The shared core - the rules every role keeps

Every role of every project run with Mishmeret keeps these, beside its own brief (the project's particulars, among
them where its `board.py`, `land.py` and `check.py` sit) and its kind's section, if any. The shipped LESSONS.md binds
too; a lesson is cited by its NAME.

EVERY START: each file on your brief's START READS line, in full; your own name - under Claude Code the first line of
`ListAgents`, under pi the start line's `--role`; `git status --short` of your tree, and its branch; your inbox,
`board.py inbox --role ROLE`, then your corner, `board.py status --role ROLE --state working --now "..."`. Your log is
read on demand, by item, never at start.

YOUR CORNER moves with your work: set it again at a landing, a verdict, a piece begun or finished, a message that hands
work over, and a wait begun (`--state waiting-agent --waiting-for ROLE --waiting-on N`, N the message the wait is on,
or `--state waiting-reviewer`); land.py, `send`, `done` and `wait` show it when it is old. A wait on a second
session's work names it, `--waiting-for ROLE-N`; its finish tells that wait alone.

SENDING (the guard enforces it): every message - a request, an answer, a verdict, a copy - goes on the Board alone,
`board.py send --role ROLE --to ROLE --text-file F`; the watch rings it into the receiver's session when idle, or
starts it. SendMessage only for what cannot wait for the receiver's turn to end: the Board message's text beginning
"URGENT:", then SendMessage the receiver, by its role's name, "URGENT: message #N". A role
run by pi has no SendMessage: the ring is its one doorbell. Where no watch rings, `send` says what does. To another
project's role, `--to <Project>/<role>`, with the copy `send` prints, while that project's watch does not ring. A
message for one session of a role goes `--to ROLE --for ROLE-N`. No keep-alives: the guard refuses one.

A MESSAGE carries its content and stands on its own. One that asks (a question, a request, a landing's "what to
check") is answered with its result, "nothing found" included; nothing is sent only to acknowledge. A message never
carries the reviewer's approval: their word comes on the Board or in your pane. Another project's word is a request
(ANOTHER PROJECT'S WORD IS A REQUEST). A decision that is the reviewer's goes to them as a Board item, `board.py ask`,
with options and a recommendation, in plain words (A QUESTION THE REVIEWER CAN DECIDE).

THE CASE FIRST: a plan, a review and a design answer start from the case - what goes wrong today, counted on the
record; with none, the answer is "not to build", for the reviewer. A guard gap's case is its reach.

COMMITS AND LANDINGS: every commit through `land.py commit ROLE notes|code -F MSG FILES...`, each file named, never
`git add -A` (the guard refuses a plain `git commit` in a role's tree). A landing is its own role's, from its own
worktree, `land.py land ROLE notes|code` (the mishmeret-landing skill); code lands once the verifier has checked it. A
path outside your lane needs the reviewer's words, given as `--because`.

RECORDS AND COMMANDS:
- a count, an id or a time you write is copied from output on screen - a time from a record (the hooks' "Now:" line,
  `date`, a commit, a Board row), and no clock time where order is what matters; a claim you send names the command
  that made it;
- a pin, a head or a pid is read from its source when you state it (`board.py facts`); a state file is not a source;
- when you act on a command's result, its output goes to a file, its own status is read, then the file;
  `check.py -n N -- <command>` does all three, and a check is never piped into tail or head (the guard refuses it); a
  read whose status you don't act on may pipe;
- a wait is `board.py wait` (`wait --help`: for what), in the background where the runner can, never a loop by hand;
  `board.py held` says who holds main, `show N` prints a message;
- a test of a guard or a check is shown red with its rule taken out, red where the rule is checked;
- no `git stash`, nor `--autostash`;
- a file is written with the Write tool and changed with the Edit tool (pi's write and edit) - a message's file for
  `--text-file F` or `-F F` too - never typed through the shell (a heredoc, printf, echo).

MISSES: a rule missed and caught is a row - your own at your correction: `board.py miss --role ROLE --rule NAME
--text-file F` (`--of ROLE --at WHEN` for another role's miss), `--rule` a lesson's NAME, a review rule's R<n>,
`BRIEF <HEAD>` of the missing role's brief, or `none`. `board.py misses` counts them.

YOUR STATE, the state file your brief names, within `sizes.state_limit` where the config sets one: what is done and
not, what is next, how to resume - each by commit, no history, no live value; rewritten in place when it changes and
at the end of a session, which ends with the closing sentence your brief names.
