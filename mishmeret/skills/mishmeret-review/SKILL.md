---
name: mishmeret-review
description: Mishmeret's general procedure for the verifier's check of a plan, a build at its final commit, a round or a landing - the case first, every check run on a copy, claims and counts as run, sentences of absence over the whole class, mutations read by their failing test - for the verifier of a project run with Mishmeret alone (the config's land.verifier, else the role the reviewer asks); typed in another role's pane, it sends the verifier a REQUEST; the project's own skill, if it has one, holds its particulars (its copies, its data, its page) and maps its own rule numbers to these.
---

Shipped with Mishmeret (`mishmeret/skills/`), linked into the project's `.claude/skills/` by `link_skills.py` from the
commit the project pins. Each rule keeps its id (R1, R2 ...), never reused; a record cites it by id, a lesson by its
name in `LESSONS.md`.

**Only the verifier runs this** - the role the config's `land.verifier` names, else the role the reviewer asks. Typed
in any other role's pane: send the verifier a REQUEST naming the commit, branch or plan - `board.py send --role <you>
--to <the verifier>` where the project has the Board (the watch rings it; `send` says where none rings), else a live
message - and stop. A check by the role that built
the thing is the check the verifier exists to be independent of.

Where the project does not land through `land.py`, the parts of R2, R11, R12, R22, R23, R29, R35, R42, R50 and R57 that
name it or its gate are skipped (a gate there is the project's own test run), and the rest of each rule holds; every
other rule holds in any project.

## The procedure

- (R1) "Does the case occur?" is every review's first question. Before any code is read: open the plan's `## The case`
  links, re-run its counts on the live record, or read the `file:line` that runs the path today. With none
  ("constructed", "for later", a record no producer can make), the verdict is "not to build", put to the reviewer: no
  correctness review, no design answer. The same for an audit finding checked, and for a finding sent. A gap in the
  role guard is the exception (the reviewer, 2026-12-19): its reach is its case, since a command the guard lets
  through is never counted. One that would reach main, a push, another role's authority, the reviewer's files or a
  secret is built; any other goes on the project's list of known gaps.
- (R2) A build is checked once, at the piece's final commit, on a copy pinned to it (never the main tree, never the
  builder's worktree): the gate; the builder's measure re-run, not a second one built by hand; and above all the case
  the change is for, run, not only read - constructed only to reproduce a real one. Checks in proportion: a pure move
  gets the measure and a syntax-tree comparison; mutations are aimed at the new decisions only.
  Intermediate commits are not re-checked; every role's findings go in one round, which comes back once. A finding
  goes to its owner with its evidence; the verifier never fixes it.
- (R3) A plan is reviewed once, in one document: the verifier's own read first, the architect's answers to the plan's
  named design questions folded in after, each written before reading the other. A small piece (under about 200
  lines, no data written) gets one review. While the other half is out, no commit subject carries a finding.
- (R4) A plan is accepted as ready before the builder builds.
- (R5) In every plan and build, look for new code that solves what existing code solves, performs an action existing
  code could perform, or adds a second path for a job one path does (**DON'T REINVENT THE WHEEL**); each case is a finding quoting the code that should have been used.
- (R6) A plan's measure is read as run, not as predicted: the output of a committed script on a prototype. A count
  carries its query and each member's id. A probe that found a fault becomes a test in the fix's commit (asked of its
  owner); one that found nothing stays in the scratchpad unless a verdict cites it.
- (R7) A fault that escaped every check - found by the reviewer, a user or an audit - is recorded when its fix lands:
  the fault, the stage that should have caught it, the test that now catches the class, the fix's commit - in the file
  the project's own skill names, else `notes/reviews/ESCAPES.md`.

## Claims and records

- (R8) A claim sent - a sentence called true, a cause, a count, an id, a reason, a sentence about an earlier state -
  names the probe or command that ran it, and is written only after that run has returned and been read. A count is
  the script's, never a plan's prose; a guess is written as a guess.
- (R9) A value goes into a message or a file only as its command printed it in that turn: a patch id from `git
  patch-id`, a Board number from `board.py send`, a line number from `grep -n` (another's document's too), the commit a
  check ran on from `git rev-parse` in the copy, with the landing confirmed under it (`git merge-base --is-ancestor`) -
  never from `git log`'s order or the commit expected.
- (R10) No clock time where order is what matters: a time written is copied from a record on screen (the hooks' "Now:"
  line, `date`, a commit, a Board row), never an estimate. The verifier's corner is set again at each verdict and each
  wait begun.
- (R11) A sentence about what an output, a commit or a check holds names each file read and says "not read" of the
  rest. "Verified through" a commit extends only over checks the verifier can read, and goes out only after its own
  gate on that commit has returned.
- (R12) How a commit or a session was made - through `land.py`, through a shim, as which role - is read from its record
  (a transcript, its first message) or asked, never inferred from a message's form or a command's text.
- (R13) A cause, a doubt or a wait taken from an old record, a state line or another role's records is read where it
  was logged and forward to the record's last word on it, against the queue that owns it, and counted or run on
  today's data before it goes out.
- (R14) A term the project's pre-push scan looks for (the reviewer's names, address, home path) goes into a record as
  a placeholder (`<surname>`, `~`), a copied command's search term included.
- (R15) A question the reviewer has answered, whose answer no role's read disputes, is never carried as waiting on them
  nor put to them again; it comes back only with a new read that disagrees.

## Sentences of absence and classes

- (R16) A sentence of absence or of "never" is run first, over the whole class (**A SENTENCE OF ABSENCE IS A CLAIM**):
  every shape of input the function separates, each branch read to its return; every sibling in its family read and
  probed; forms written as variables; on main as well as the branch; the whole tree, tests included, never through a
  truncating pipe. A finding that a path misses a step lists every caller that reaches the same writer.

## Copies, probes and runs

- (R17) The copies a run uses are made before it starts, in their own command; a probe gets a copy of its own, never
  one a mutation runner is rewriting (**DO NOT MUTATE A TREE YOU ARE EDITING**). A whole suite on a copy goes through
  the machine's slots, `python3 .claude/slots.py run --wait 600 -- <the suite>` (`--take K` for one in K parts), in the
  background: a wait and a suite outlast a tool call.
- (R18) A rebase runs alone, as a command of its own.
- (R19) A command in a copy starts `cd <copy> || exit 1`; several steps go in a script file with `|| exit 1`; a check's
  status is taken in the statement right after it (`rc=$?`), never a pipe's.
- (R20) A delete is a command of its own, its paths written out whole under the scratchpad: never behind a shell
  variable, never chained with another step.
- (R21) A background run is waited on by its own completion notice, with no loop; never by a `pgrep -f` pattern, which
  matches the waiting shell.
- (R22) A red is reproduced in the form of the run that went red before a cause is sent; after a landing, in the
  frozen gate's form (`land.py gate --tree <a copy>`).
- (R23) The server a measure runs against is started as its record started it. A hand-over that names one test file
  and not the gate has not run the gate: the verifier's runs first.
- (R24) A reproduction re-runs the record's own command with every argument, read from its log.
- (R25) A probe's constructed input takes its times from the clock; a probe comparing two states of a setting runs
  each in its own process and calls the function as the served path does, with its arguments.
- (R26) A case runs in its job's own environment (a launchd job's: `env -i`, its plist's PATH, no TERM) and stubs
  nothing on the path the case is for. tmux runs real on a private server (`mkdir -p <a short folder> && env -u TMUX
  TMUX_TMPDIR=<that folder> WEZTERM_UNIX_SOCKET=<a socket of its own>`, in one command: with a folder that is not there
  tmux goes to the live server; its panes a profile-less shell, the stubs first), never the live one.
- (R27) A probe calls the path the product runs (its entry point, its arguments), not a helper beside it; a probe's
  commit in a copy runs git's hooks, so the probe's environment goes on that commit too.
- (R28) A probe that calls a Mishmeret module from outside its shim sets `MISHMERET_CONFIG` with
  `MISHMERET_CONFIG_BY_SHIM` beside it; one that imports a suite's `conftest` reads the session's variables first.
- (R29) A probe never sets another role's name for `land.py` (the role guard refuses it); what only that role's session
  can run is written as not run.
- (R30) `python -I` drops the script's folder from the import path: a script that then fails on its own import is the
  probe's error, not a finding.
- (R31) A fixture's serialization is read against the real file's, and a pattern over a real file's text is mutated to
  each form the real file and the fixtures write.
- (R32) A probe that reads a build's source anchors on what a line decides (its prefix), never on the whole line.
- (R33) A probe that counts a branch names which of the branch's conditions reached it. A probe of the guard's forms
  calls every rule `role_guard.py`'s `main()` runs for that tool, read from its `main()` at the pinned commit, never
  `refusal` alone - with `MISHMERET_BOARD_DIR` set to a scratch folder, since `main()` keeps each refusal on the
  config's Board and a probe's rows would count there as real.
- (R34) A name a change assigns inside a function is read at every use of that name in the function.

## Mutations

- (R35) A mutation runs alone and follows every other rule of the gate (encoding, newline). Its red is read by its
  failing test and first `E` line, against the same files unmutated on the same tree (**THE MUTATION RED FOR ANOTHER
  REASON**); one an owner reports red is re-run. One found green is re-run over the whole test files, then on the
  product's own output, on a copy, before it is called unpinned or inert (**THE MUTATION THAT DID NOT FAIL**). The
  mutations named at a plan's review aim at what the real records rest on, not at the fixtures'.

## Plans and builds

- (R36) "Does the case occur?" is put to each set, source or stage a plan draws: what it found on its record, read by
  the verifier, every column of the record read before its yield is called zero.
- (R37) A fix or a rule the verifier suggests is read and run, before it is sent, for its side effects on every kind of
  record and path it can meet, in the order the code reads them.
- (R38) A check is judged by what it says it checks (its docstring, the comment above it) before the probe; a finding
  that would remove it names what relies on it (`git grep` its name and its flag).
- (R39) A small fix is read against the module's own functions first (R5).
- (R40) A measure that assigns things (items to groups, an alignment) is read for how each assignment is made, counted
  by the rule that made it, before its rows; a count of what a rule receives is read from the build's own report,
  after the steps that run before the rule.
- (R41) A build's reason that is a sentence about the data is counted over its class, even when the behavior checks
  out.
- (R42) What a run that rewrites the data, or a gate, will end in is run (the plan's whole order on a copy, the code in) before a review
  says it; a fix's effect on a record is asked of that record as the data holds it.
- (R43) A condition a plan decides from one kind of record is read against the sentence it guards; an example in a
  docstring or a plan is read against the data as it stands.
- (R44) A fix that marks records is checked at every reader that rebuilds them: grep the constructor as well as the
  attribute.
- (R45) A cut is first searched for the reviewer's own word on the question (the Board, the status history); its "no
  record can reach it" is asked of every producer and every path into the code, not of today's data alone.
- (R46) A plan's code is read at its commit (`git show <commit>:path`), never in its owner's worktree.
- (R47) Who writes a record is asked of the record too (its actors, the Board's notices), not only of the code.
- (R48) A guard that drops records on a mismatch is asked what it drops on the real record before it is called safe.
- (R49) "Does a record hold the shape?" is asked of the tests' fixtures too, not only the live data.
- (R50) A change to how a tool finds its tree, root or config runs in the frozen gate's form (`land.py gate --tree <a
  copy>` from another tree) and against the branches it lands among. A change that adds a config key, optional or not,
  and a pin bump, run a landing from a worktree branched before it, on a copy.
- (R51) A landing rebased by keeping both sides of a test file is checked function by function against each writer,
  not by a whole-commit patch id.

## A change to a server

For a change to a server's code or to what it serves (a route, a handler, a page, a file a request reads) - the
Board's server too; a change that touches none skips this section.

- (R52) A change is read under its load: each request may run on its own thread, visitors arrive at once, two writes
  meet at one file. State a request writes - a cache, a memo, a flag - is read for a check-then-write race; a build a
  page load waits on is timed.
- (R53) A route is probed with the paths a visitor can send (`//`, `..`, an encoded slash).

## Landings and messages

- (R54) A verdict on a build ends with its net code lines and the project's helpers the search of R5 tried, with what
  each search found. Every verdict is sent with its word typed, `board.py send ... --verdict WORD --head SHA`: WORD
  from board.py's VERDICTS (a plan READY, READY ONCE REVISED or NOT READY; a build READY TO LAND or NOT YET), SHA the
  full sha of the head checked. Where the config's `land.verdict` is on, only READY TO LAND for that head lets code
  land.
- (R55) Each finding sent says in one sentence what is seen if it is never fixed - a claim too, probed before it is
  sent.
- (R56) A file is edited through the Edit tool, an append too, never by a heredoc; a whole-block move made by a script
  is checked line for line against git before it is committed.
- (R57) The verifier lands from a branch holding no read whose other half is still out (`land.py land` lands every
  commit on it): that piece lands first, or the read stays uncommitted until it is.
- (R58) A round whose parts are two owners' and land apart is two pieces, each checked when it lands; a commit left
  unchecked holds "verified through" behind it.
- (R59) When the other half's answer reaches the pane before the verifier's read is written, the review says so and
  marks what was its own.
- (R60) A note left "at the next touch" names its review file and line.
- (R61) A release audit's finding is an escape: its record (R7) is due when its fix lands.
- (R62) In a project other than Mishmeret, Mishmeret's pieces are Mishmeret's verifier's to check, not this one's; the
  project's own pin bump and its config's changes stay this verifier's. A fault a check meets in Mishmeret's own code
  goes to Mishmeret's roles (`board.py send --to Mishmeret/<role>`, where the config's `projects` lets it), never
  fixed in the project (**ANOTHER PROJECT'S WORD IS A REQUEST** on their side).
- (R63) A reply that reports the verifier's work landed ends by saying whether the session can be cleared. The
  project's finish command runs only with nothing queued and on the project's own limit or the reviewer's word;
  otherwise one line, "Not ready to clear:" and what is left - with nothing queued, that the session stays open - and
  the verifier waits.
- (R64) A build's final check walks the plan's parts - its file list, each design item, each part it gives to another
  role - and the review marks each: in the build (its path in the diff), landed (the commit on the project's main that
  carries it), or owed (the message that handed it to its owner, or the record naming what it waits for - a pin
  move, another piece). A part landed is read against the plan's words for it, and one the plan calls the same as
  another text is compared with that text whole (**WRITTEN IS NOT APPLIED**). A part in none of the three holds the
  verdict. An owed part stays in the verifier's state by that record until its commit is on main, checked then as
  its own piece (R58); the piece is called done only then.
- (R65) A review of a change to what a rule refuses or lets through (a guard, a fence, a check before a landing or a
  release) holds a table, begun at the plan's review: a row for each form of the class - refused, let through, or not
  run and why. The rows come from a source outside the change, named over the table: the manual of the program that
  reads the form (`man bash`, `git help <verb>`), the tool's input fields, each word a record can hold and each moment
  it can change - never from the plan's cases or from memory alone. They are written before the build's code is read; a
  round's own new forms get rows too. A row wrongly let through is a finding, or a limit the project already names. The
  verdict names each kind let through, gives the counts and the source, and never says that a gap is closed.
