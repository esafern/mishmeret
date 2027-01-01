# Mishmeret

Mishmeret (Hebrew משמרת, "a watch, a shift of duty") is a harness for a team of AI coding agents. To try it, see
[Getting started](#getting-started).

Claude Code and pi are each a harness for one session of one model. Mishmeret is the outer harness for a team of
them. It runs a software project with several agent sessions, each in a standing role with its own git worktree, and
gives the team three things the single-agent tools do not: guardrails on what each role may do, one procedure for how
work lands, and one person in charge of every decision that is theirs. It is the process around the agents, not the
agents themselves.

- **Guardrails per role.** The role guard reads every tool call before it runs, shell scripts included, and refuses
  what the session's role may not do: a push, a write to the main tree, landing as another role, a change to another
  project's repository, a hook switched off. Git's own reference-transaction hook backs it up, judging every branch and
  tag move however it was made, and its pre-push hook judges every push the same way.
- **Separation of duties.** The builder builds in its own worktree. The verifier checks each plan and each build
  independently, on a copy, and a change lands only after its check. The operator keeps the main clone and pushes, and
  pushes only on the reviewer's word. Maker and checker are different sessions, each held to its own lane.
- **One way to land.** Every commit and every merge goes through one procedure that runs the project's checks, holds
  main while it lands, and sends the work back to the verifier when it has to.
- **One place to decide.** The Board, a local web page, is where every role puts its questions and decisions to the
  person in charge, with options and a recommendation, and waits for the answer. Nothing is decided in a scrolling
  terminal.
- **Messages on the record.** A role's message to another goes on the Board, numbered; the page shows it until its
  receiver marks it done, and the Board's record keeps it after, so the page shows what each role was asked and has
  not yet acted on. The watch tells the receiver when its turn ends; only a message marked `URGENT:` may cut into a
  turn.
- **Measured, not asserted.** A change to the guard is tested rule by rule (each rule's test must fail with the rule
  taken out) and replayed, old guard against new, on every command any session has ever run.

## Words used here

| Word | Meaning |
|---|---|
| Reviewer | The person in charge. Every decision that is theirs (a design choice, the order of work, a push) is put to them, on the Board or in a role's pane |
| Role | A standing job held by one agent session at a time, with its own brief and git worktree: builder, verifier, operator and architect, and any a project adds (Girsa has a UI steward). A second session of a role, started by hand as `<role>-<n>`, has its own messages, corner and finish but does not own the role's start or idle limit; the operator is told when one starts and stops |
| Builder | Plans and builds the changes, in its own worktree |
| Verifier | Checks each plan and each build independently, on a copy |
| Operator | Keeps the main clone, pins each new head of main, runs the Board, and pushes on the reviewer's word, given for each push or once for a class of them |
| Architect | Answers design questions and weighs proposals; writes no code |
| Main clone | The project's main checkout. It is the operator's; other roles change main only by landing |
| Worktree | A role's own checkout of the repository, where it works on its own branch |
| Landing | A change reaching main, always through `land.py`. Not to be confused with finishing, which ends a session |
| Gate | The checks a commit and a landing must pass: the project's tests and the lane check |
| Lane | The paths a role may commit |
| Pin | The one Mishmeret commit a project runs, named in its config and checked out as its own worktree (`.pins/<sha>`). A project moves its pin when it chooses |
| Guard | `role_guard.py`, the hook that judges every tool call before it runs |
| Board | A local web page and an append-only record: questions for the reviewer, messages between roles, and each role's corner |
| Corner | A role's box on the Board: its state, what it is working on, what it just finished |
| On call | A role started by its work and finished when idle, instead of always running |
| The watch | A launchd job that runs every minute: it starts a role that has new work, finishes an idle one, and rings |
| Ring | A line the watch types into an idle role's pane to tell it of new work |

## Why a guard and not a prompt

An agent file can tell a role not to push. It cannot stop one command inside a shell, and a model trained to finish
the job treats a refusal it can only read as an obstacle to route around. Mishmeret's rules are code that runs before
the command does, read from one commit of Mishmeret that the project pins, so the rule a session meets is the rule
that was tested.

## The life of a change

```mermaid
flowchart LR
    R([Reviewer]) -->|asks| P[Builder writes the plan]
    P -.->|design question| A[Architect]
    P --> VP{Verifier reviews the plan}
    VP -->|findings| P
    VP -->|ready| B[Builder builds in its worktree]
    B --> VB{Verifier checks the build on a copy}
    VB -->|findings| B
    VB -->|verified| L[Builder lands it through land.py]
    L --> O[Operator pins main's new head]
    O -->|on the reviewer's word| U[Push]
    O --> X[Each pinning project told what it brings]
```

1. The reviewer asks for a change, in a role's pane or on the Board.
2. The builder writes a plan in `notes/`. It opens with the case: what goes wrong today, counted on the record. The
   architect answers its design questions, and the verifier reviews it.
3. The builder builds on its own branch, in its own worktree. Each commit goes through `land.py commit`, which runs the
   lane check and the tests the change touches.
4. The verifier checks the build on a copy: the case first, every check run, each new test shown to fail with its fix
   taken out.
5. The builder lands it through `land.py land`: the verifier's READY TO LAND for its head is read from the Board, the
   tests are collected to refuse one the branch removed before main is held, main is held, the branch is rebased,
   the gate runs beside main's (after it, on a machine under pressure) and is compared with it test by test, main moves
   forward, and the hold is released.
6. The operator pins main's new head and tells each project that pins Mishmeret what the landing brings. A push waits
   for the reviewer's word.

Any decision on the way (a design choice, the order of work, a push) goes to the reviewer as a question on the Board,
with options and a recommendation.

![The Board of the no-model demo](docs/board.png)

*The Board of the no-model demo (`python3 mishmeret/demo.py --showcase`): each role's corner with its open messages and
the guard's refusals today, and the questions waiting for the reviewer.*

## Two runners: Claude Code and pi

A role runs under Claude Code or under pi (`@earendil-works/pi-coding-agent`), chosen per role in the project's config,
and both runners meet the same guard: Claude Code through its `PreToolUse` hook, pi through `pi_guard.ts`, an extension
that sends every bash, edit and write call to the same `role_guard.py`. A pi role is guarded, lands through the same
procedure, uses the Board, gets the same shipped skills, runs the project's session hooks and is on call like a Claude
Code role, and is counted in the token report and the means; `--resume` starts it fresh
([A role run by pi](docs/REFERENCE.md#a-role-run-by-pi)).

## What it does

**Guardrails**

- **The role guard** (`role_guard.py`): a hook on every tool call. It refuses a push (the operator's, never forced or
  deleting), a git write in the main tree or in another role's worktree, moving a branch or tag another role owns,
  landing as another role, a git alias or add-on verb, writing git's config, any git write in another project's
  repository, an in-place `sed -i` of a tracked file, switching git's hooks off, stopping the live tmux server or
  WezTerm's panes, overwriting, moving or removing a file already in a hand-over folder such as `~/Downloads` (the
  reviewer's), a time later than the clock written into a document, a `#N` written ahead of its Board's record
  (a message or item number guessed or written before the send that issues it), and, while the watch rings, a role's
  direct message to another session but an `URGENT:` message's pointer. It reads the shell scripts a command runs,
  with the files they source. A tool it does not know, an MCP tool included, is refused until the project names its
  owners. A project's secrets (`guard.sensitive_paths`) no session reads, under either runner; its gated scripts
  (`guard.scripts`) only their listed roles run. Where a project lists `guard.tracked_writes`, a tracked text file is
  changed by the file tools alone: a redirect, tee, cp or inline Python rewriting one is refused, its generated files
  excepted.
- **The check wrapper** (`check.py`): a check piped into `tail` shows `tail`'s exit status, so the guard refuses it.
  The roles run a check as `python3 .claude/check.py -n N -- <command>` instead: its own status, the full output in a
  log, and the last N lines, in one step.
- **The ref hook** (`ref_hook.py`): git's own `reference-transaction` hook, judging every ref update by the guard's
  rule whatever made it, a script or a form the guard cannot read. It fails closed: with its shim or pin missing,
  it refuses. Its install writes git's `pre-push` hook too, **the push hook**: the operator alone pushes, and never
  deletes, moves a tag the remote has, or moves a branch but forward (notes/PLAN-PUSH-HOOK.md).
- **The lane check**: which paths each role may commit; and, on every commit, whatever its paths, no added line or
  message line holding a personal address, a name from the local roster, or the machine's home folder, so a public
  repository stays free of them.
- **The time check at commit** (`time_precommit.py`): a commit whose added lines carry a time still ahead of the clock
  is refused.

**Landing**

- **`land.py`**: every commit and every landing, one procedure. It runs the project's gate and lane check, holds main
  while it lands, releases the hold on every exit (a signal included), and takes a round back to the verifier. A notes
  commit in the main tree or a notes landing is refused while another session holds main, so it never spoils that
  landing's gate; run it again after the release.
- **Pins**: a project runs the one Mishmeret commit its config names, from its own worktree, so the code every hook runs
  and the config it reads change together, in one commit.

**The Board**

- **Questions and decisions** (`board.py`, `board_server.py`): a role asks, with options, a recommendation and links;
  the reviewer answers with one click; the role waits on its item and is handed the answer. A double click
  answers one question: when a redraw changes what lies under the pointer, the list's buttons wait until it moves. The
  record is append-only and lives outside every repository. On a Mac, a click on a file's path in a role's words opens
  it in the text editor.
- **Each role's corner**: its state, what it works on, what just finished, how its last session ended - its age beside
  it, in amber over two hours. The role sets it at each moment it changes (a landing, a verdict, a piece begun or
  finished, a message that hands work over, a wait begun); land.py, `board.py send`, `done` and `wait` show it to the
  role when it is old - words, never a write.
- **The time handed in** (`board_hook.py`): a session has no clock, so each prompt, and a tool call at most once in ten
  minutes, carries "Now: <date> <HH:MM>" - under pi too, handed in at `before_agent_start`. A time a role writes is
  copied from a record on screen; the guard's time check stays the backstop.
- **The brief handed back** (`board_hook.py`): after each compaction, the role's brief (the config's
  `start_reads.briefs`) is handed back - whole within the runner's cap (Claude Code keeps a hook's text whole to 10,000
  characters, so 9,500; pi none), else its owner's marked part or its first lines, saying which and asking for the
  rest. Under pi it is steered in before the next model call. `start_reading_report.py` names a brief over the cap.
- **The shared brief core** (notes/PLAN-BRIEF-CORE.md): a pin that ships `mishmeret/briefs/core.md` and a section per
  kind of role (operator, verifier, builder, architect) has them linked into `.claude/briefs/` at each start, read
  through each brief's START READS line and handed back after a compaction by `board_hook.py --core`; a project's brief
  keeps only its own. `start_reading_report.py --check` faults a brief that does not name the core or its kinds'
  sections, names another kind's, or copies the core back in; at a pin move, `setup_project.py` runs it with
  `--pin-core`, against the new pin's core before any start links it. The core sends every role to board.py and
  land.py, so only a project with the Board, landing, sessions and start_reads parts gets it; one that took the guard
  alone gets none, from any of these (notes/PLAN-CORE-GATE.md).
- **Each miss a row** (notes/PLAN-MISS-ROWS.md): a rule nothing enforces, missed and caught - by the role itself, the
  verifier or the reviewer - is written as a row, `board.py miss`, by its rule (a lesson's name, a review rule's
  R<n>, a head of the role's brief, or `none`), the role that missed, who caught it and the miss's moment. The corner
  says "1 missed today" beside its refusals; `board.py misses` counts them by rule, role, model and catcher, each
  with its session's model and compactions before it.
- **Live values read, not kept** (notes/PLAN-LIVE-FACTS.md): a pin, a head or a pid in a state file goes stale
  without the file knowing. `board.py facts` reads them now - each project pinning Mishmeret, each tree's pin, main,
  origin/main and the Board's pid - and the size report lists each state line that states one, a LIVE VALUE line.
  Mishmeret's own lane check refuses a commit that adds one.
- **Messages between projects**: one project's roles can send to another's Board, read there as a request from
  outside, never an instruction.
- **What expires** (`expiring.py`): tokens, logins and certificates, served as a calendar feed with reminders 7 days
  and 1 day ahead.

**Sessions**

- **Start, finish, restart** (`agents.sh`, `agents-morning.sh`, `finish_hook.py`): each role in its own tmux or WezTerm
  pane. A role that says its closing sentence is cleared and started again by day; at night nothing is started. One
  close per pane: a prompt or a second closing sentence within the close's pause stands it down
  (`<state_dir>/closing/<pane>`, in the project's git-ignored state folder).
- **A tmux server per project** (the config's OPTIONAL `tmux_socket`): a server ended for one project ends no other's.
- **Roles in the background** (`background.py`, the config's OPTIONAL `background`): the roles run in Claude Code's
  background sessions, no terminal needed; the window's panes are views, and closing it stops no role.
- **Roles on call**: a role started by its work and finished when idle, by a fixed cap or the smaller of the cap and
  a percentile of its own idle waits. Nothing keeps an idle role up: the guard refuses a keep-alive.
- **The CPU watch** (`cpu_watch.py`, launchd every minute): LOW RESOURCE MODE on at two readings under 15% idle and
  off at two over 30%, each change said once to each session at its next prompt or tool call, with no message or ring.
- **Slots for heavy jobs** (`slots.py`): how many busy processes the machine's heavy jobs may run at once, across every
  project on it. A whole suite runs as `python3 .claude/slots.py run --wait 600 -- <the suite>`: it waits for a place,
  or says who holds them.
- **Resume after a crash**: a Claude Code role whose session was killed goes on with its context at its next start,
  whoever starts it, at most twice a day; `agents.sh --resume` does so for every role's last session. A pi role starts
  fresh.

**Reports**

- Tokens per role per day and each role's compactions; what each role reads at start, with a warning band before a
  limit; each role's model and effort against the recommended setting; a status line with the plan's usage windows
  (Claude Code only); and a check of every draft the moment it is written.

**Shipped knowledge**

- **`LESSONS.md`**: 56 named rules for how a session checks, tests and reports, each learned on a real project and
  cited by name.
- **Six shipped skills**: status report, landing, sessions, push-and-pin, the verifier's review procedure (65
  numbered rules), and mutations, whose script takes one rule out at a time and names the test that fails; linked
  into each project from the pinned commit.
- **Guard measurement** (`.claude/skills/guard-measure`): the procedure for changing the guard. The hole is probed
  first, the case counted on the record, each rule's test shown red with the rule taken out, and the old guard run
  against the new on every command any session has run.

## Limits

The guard reads a command's words. It is a guard on the ordinary forms, not a sandbox: git, or another program that a
rule names, hidden in a variable, another interpreter or a deeper script is not read, which is why the ref hook judges
what git actually writes, and the push hook what git actually pushes. Git's own dashed programs (`git-push`,
`"$(git --exec-path)/git-reset"`) are read as `git <verb>`, and `git subtree`'s push, commits and
branch moves as what they do. The push hook judges by the role in the command's own environment, so a command that
sets another role (an interpreter's `env=`) is judged as that role; `--no-verify` in a form the guard does not read
skips it, and git's `send-pack` or `http-push` run so
most likely do too (inferred); a push from a fresh clone, or a shell's write that removes `.git/hooks/pre-push`,
runs no hook of ours. A retired remote is known by its URL as git gives it, not another spelling of the same
repository. A project's own push check runs in the push's own environment, so a word set on the push's line reaches
it, a forged one too: it can only add a refusal, so a forged word passes no push Mishmeret's rules refuse. A `!`
line in a role's pane carried that role in one pane and none in another (measured), and a push
from the reviewer's own terminal or an app reads as a session with no role; each refusal names a form that works in
any of them, `! MISHMERET_ROLE=<operator> CLAUDE_CODE_AGENT=<operator> git push ...`, and `--no-verify` for what the
hook refuses even the operator.
A command is read behind the words that may stand before it: assignments as bash reads them (`X+=1`, `X[0]=1`, `X=(1
2)`), what env takes for one (`env 'A%=1'`), wrappers with their options, redirections, an expansion that may be empty;
and inside a substitution wherever it stands (`git log "$(git push)"`). Not read (notes/PLAN-ENV-GAP.md): a command
after a quoted `"$@"` with nothing in it; an expansion among a wrapper's options (`nice $Z -n 5 git push`), one before a
program no rule names (`nohup $(true) rm ...`) or run into the name (`${Z}git push`); a name broken over
two lines by a backslash; `arch -e X=1 -arm64 git push`; a file or a duration that holds a `=` or is named as a wrapper
(`flock FOO=1 git push`, `script -q ./env git push`); a wrapper in a variable, a glob or a brace (`{env,X=1} git
push`).
A script is read one level in, bare, quoted, behind a wrapper or an assignment (`nohup bash "push.sh"`), and a sourced
one as a library - its top level and the functions the command calls (`source lib.sh; f`); a shell fed a heredoc or
a pipe behind a wrapper (`nohup bash <<'EOF'`) is read too, and a cd behind a prefix as bash moves the shell (`X=1
cd`, `command cd`, `time cd` move it; `env cd`, `nohup cd` do not). Not read: a heredoc whose shell stands behind an
assignment of two lines, in a group (`<<'EOF' | (bash)`, `| { bash; }`, `> >(bash)`), after a pipe that goes on over
the line, that names its descriptor (`bash 0<<'EOF'`, `bash /dev/fd/3`), that is read by a quoted or longer path
(`bash '/dev/stdin'`, `bash /dev//stdin`), or that stands before the shell's name (`<<< '...' bash`); a shell
given `<(...)`, an eval or a `-c` of a command's output (`eval "$(echo '...')"`), an option in a variable (`C=-c; bash
$C '...'`), and a variable that may be empty before a shell's heredoc, before trap's string or twice after `-c` (`bash
$X <<'EOF'`, `trap $X '...' EXIT`, `bash -c $X $Y '...'`); a script fed
on stdin (`bash < push.sh`), one whose name
does not end in `.sh`, one named by a variable the command does not set, one run by another interpreter or more than one
level deep, one behind a shell's long option or an option's argument (`bash --noprofile push.sh`); a sourced
script's function called by a quoted name or only from an eval's or a trap's string (`source lib.sh; "f"`); and a cd
after a keyword before a script, land.py or a write target, which is judged where the shell was - only git and a shell's
string read both places (`if true; then cd <main>; fi; bash reset.sh`; notes/PLAN-SCRIPT-AND-CD.md, Board #103).
A cd in a shell of its own (`(cd /tmp)`, `$(cd /tmp)`, `cd /tmp | cat`, `cd /tmp &`) is read both ways, as moving the
shell and as not, and refused when either is (notes/PLAN-SHELL-FORMS.md). Any other cd is read as if it ran and
worked, so what follows is judged in its folder though the shell never moved: one that fails (`cd <main>; cd
/tmp/none; git reset --hard`), one never reached (`false && cd /tmp`), and one not first in a body that a pipe or an
`&` runs apart, or that does not run (`{ ls; cd /tmp; } | cat`, a function never called, `if false`).
A git command or a cd in a loop is judged in each folder that the loop's list names (`for t in a b; do git -C $t reset
--hard; done`; notes/PLAN-TREES-AND-NAMES.md). Not read, and so let through, is a folder given by a positional parameter
(`set -- <main>; git -C $1 ...`, `for t; do`, a function's own `$1`, `bash -c '... $1' _ $t`); by a program's output or
a `read` (`$(cat f)`, `| while read t`, `select`, `printf -v`); by a variable added to or changed (`t+=/x`,
`D=$D/$t`, `${t%/}`, `${t##*/}`, `${t/a/b}`, `${!t}`); by an array, a range (`{a..c}`), a `$'...'` or a `~+`; by an
`export GIT_DIR=...` before git; by `env -C ${t:-x}` on a loop's own variable; by the `{}` of xargs or find; or in
zsh's own loops (`for t (a b)`, `foreach`). Nor is git itself as a word of the list (`for g in git; do $g ...`). The ref
hook still judges the refs that such a command moves; the files it changes, only a fence keeps.
The hand (docs/REFERENCE.md#the-hand) checks what comes through its doors and closes nothing else: a role not started in
a fence can still write the record and move main beside it. The fence (docs/REFERENCE.md#the-fence) is a Mac's; it
closes writing, not reading, and scratch stays open to every role. A Claude Code role's `.claude.json`, in its home,
must stay open to it, and can name programs that the role's next session starts, inside the same fence.
The fence leaves open besides: a push over HTTPS where a login for it is saved on the machine (a key that asks a person
at each push is to close it, and is not in use yet); `ps`, which shows what other programs were started with; and the
sockets that other programs keep in the temp area. It holds the roles that `fence.roles` names and no other: in
Mishmeret's own config the verifier's session is outside it, and the builder's tests, run there, with it. The start line
that setup prints makes no fence: only a start by `agents.sh` does.
Every session runs as the same user, so the channel between projects stops a mistaken sender, not a lying
one, and a path a project's `guard.sensitive_paths` closes stops a mistaken read, not a determined one - a role's
own script that opens it passes, and only the projects that list it, or name one that does in `projects`, close it.
A model session a role starts runs without the guard unless it loads it: `claude` outside the project's trees or with
`--setting-sources` that leaves out `project`; `pi` without Mishmeret's extension, anywhere. A start under another
role's name is read in what a command gives a tmux pane too (docs/REFERENCE.md#roles-in-the-background). Not read there:
tmux in a variable, a function's own argument, a text from a program's output or a file, keys given by number, a
redirect in the middle of the command, those of tmux's commands that keep or run a text or a command of their own, and
WezTerm's own commands; nor can the guard tell whether the reviewer asked the operator for a start.
A role's name, and land.py's landing token (`MISHMERET_LANDING`, by which the ref
hook lets main move), are refused in a command's words (`=`, `+=`), quoted, escaped or `$'...'`, as the shell gives
them: a statement's assignments, env's and sudo's options and assignments (past `--` too), every word of export,
declare and their kin (after `command` or `builtin` too), after a wrapper, a group, a keyword, a case arm, a function's
start, a redirection or an expansion that may be empty, inside a command or process substitution and an unquoted
heredoc's, and in a shell's `-c`, trap's or `<<<`'s string; a word with a `$` as the command sets it (`V="X=1"; env
$V`, `${Y:-"X=1"}`). Not in a script's, by `printf -v` or `read`, or from run-time output (`env $(echo X=1)`):
`python -c` that sets a role or the token forges it. find's `-exec` and a command piped to a shell (`echo '...' |
bash`) are not read as wrappers, so git and a role variable pass through them. A `$PWD` the shell leaves as it is
(`MISHMERET_CONFIG='$PWD/...'`) is read as land.py's folder. So is an unquoted `$PWD` the shell has already
expanded elsewhere - after a `cd` to another folder, or with `PWD=` set on the same line - which names that folder's
config, and passes (Board #142 A). board.py's and land.py's calls are read the same way, a
path in a variable the command sets too; a variable it does not set is read from the guard's own environment. A word
before a command is read by its shape, not its place, so a quoted assignment where the shell runs a command of that
name (`"X=1" git push`, `X=1 "Y=2" git push`: exit 127) is refused.
The guard judges a call within 12 s (role_guard.DEADLINE) and refuses one it has not judged [too-long]; the time is
the wall's, so a busy machine refuses a long command sooner. A call judged by what git says is refused, the operator's
too, when git cannot be started or says nothing for 10 s [guard-fault]: run it again; where git
cannot be started, tell the operator. A hook that cannot answer - past its entry's 15 s, a fault in its shim or file, no
python3 - blocks the call, since setup writes
`"onFailure": "block"` in the entry's command (Claude Code 2.1.295 or later; measured on 2.1.353, notes/m2-2/);
without the key the call runs unjudged.
Without fork (Windows) it judges with no deadline. A file is written with the Write or Edit tool: cat or tee copying a
heredoc's or a here-string's own text into a file is refused [heredoc-write], from the session's own words, never a
script it runs (notes/PLAN-GUARD-TIMEOUT.md, Board #104 A). Not read: a program's own output (`python3 - <<W > F`),
echo or printf into a file (285 of Mishmeret's 30,427 recorded commands and 1,394 of the first project's 245,730
write 500 characters or more that way, 44 and 314 of them 1,000 or more: notes/guard-timeout/echocount.py), a heredoc
piped into tee (`cat <<W | tee F`) and one inside a shell's string (`bash -c`, `eval`) - the last two none on either
record.
The gate's record of what ran is written inside pytest, so a conftest hookwrapper that rewrites a failing test's
report as passed forges that. What catches both is the lane check's diff and the verifier's read
([How a change is checked](docs/REFERENCE.md#how-a-change-is-checked)). The session
scripts are macOS-only (launchd, osascript); the Board, the hooks, the status line and the reports are portable;
Linux and Windows are not measured. The Python is standard library only.

## Where it came from

I built Mishmeret to develop Girsa (girsa.net), which turns scanned 19th-century Hebrew books into corrected digital
editions: 155,000+ lines of code and tests since July 2026, and 22 release candidates from September to December
2026, written by coding-agent sessions (since October, these roles) and reviewed by me. Mishmeret now develops itself
the same way, with its own builder, verifier, operator and architect. It names no project of its own: a project
supplies its roles and rules in one config file.

## Getting started

To see it run with no model: `python3 mishmeret/demo.py`. It builds a throwaway project in a temporary folder and shows
the guard refusing a builder's calls, a landing through the gate (that step needs pytest), and the Board. With
`--showcase` it adds two roles and a fictional working day, for a Board in use.

Mishmeret's own gate runs its tests on the Python its config names, `.venv/bin/python` in the main clone, holding
pytest and playwright, for the Board page's tests (the code needs only the standard library): `python3 -m venv .venv
&& .venv/bin/python -m pip install pytest==9.2.0 playwright==1.65.2 && .venv/bin/python -m playwright install
chromium`.

To explore it with Claude Code: clone it, `cd mishmeret`, and run `claude`. In a clone with no Mishmeret set up (no
`.pins/` in it), wherever it is, its hooks step aside for a session with no role, and the first session starts a
tutorial (TUTORIAL.md). The tutorial is written for Claude Code; it has no pi path.

### Your own project

It needs a git repository with a commit on its main branch, its tests in `tests/`, and a Python with pytest in its
`.venv`, which git ignores: a landing runs the tests with it. From the project's main clone, with Mishmeret's at
`~/work/mishmeret`:

    python3 ~/work/mishmeret/mishmeret/setup_project.py . --project book --operator operator \
        --role builder=../book-builder --landing --sessions --write

This writes the guard, the landing command, the Board's commands, a brief for each role to fill in, and a starter lane
check, which lets every role change every file until you write your own, and takes only `.md` files as notes, which land
with no test and no verdict. It then prints the steps left, each a command, in order: the pin, the commit, the builder's
worktree, the Board, and each role's start. Without `--write` it only says what it would do.

It installs neither of git's hooks, so a script that moves main or pushes by itself is not stopped: for both, add
`--protect 'refs/tags/v*'` (the tags that only the operator may then move), and run the step that it prints for them.

A person starts each role, in a terminal of its own, by the line printed for it: the guard refuses to let one session
start another as a role.

Then a first change goes to main. The builder, in its session, changes `app.py`, writes the commit's message to a file
and commits:

    python3 .claude/land.py commit builder code -F ../message.txt app.py --tests tests/

The operator, in its session, checks that commit and says so on the Board (`--verifier ROLE`, at the setup, gives this
to a role of its own):

    python3 .claude/board/board.py send --role operator --to builder --text "checked" \
        --verdict "READY TO LAND" --head COMMIT

The builder lands it. The landing is refused without that word, or when a test fails:

    python3 .claude/land.py land builder code

To take the guard alone ([The guard alone](docs/REFERENCE.md#the-guard-alone)), leave out `--landing --sessions`: there
is then no Board and no landing command, and a change goes to main by `git merge`. TUTORIAL.md walks that setup, a step
at a time.

## The reference

The details of each part are in [docs/REFERENCE.md](docs/REFERENCE.md):

- [How a project uses it](docs/REFERENCE.md#how-a-project-uses-it): the shim and the pin
- [The config](docs/REFERENCE.md#the-config): every field, in tables
- [The guard alone](docs/REFERENCE.md#the-guard-alone): taking the guard and nothing else
- [Every tool through the guard](docs/REFERENCE.md#every-tool-through-the-guard)
- [The project's secrets and its gated scripts](docs/REFERENCE.md#the-projects-secrets-and-its-gated-scripts)
- [A check's own status, and each refusal counted](docs/REFERENCE.md#a-checks-own-status-and-each-refusal-counted)
- [A ref is judged by the repository](docs/REFERENCE.md#a-ref-is-judged-by-the-repository), and
  [the ref hook](docs/REFERENCE.md#the-ref-hook)
- [What the project's sessions must say](docs/REFERENCE.md#what-the-projects-sessions-must-say): finishing a session
- [Each session's record](docs/REFERENCE.md#each-sessions-record)
- [A role on call](docs/REFERENCE.md#a-role-on-call): the watch
- [The CPU watch](docs/REFERENCE.md#the-cpu-watch)
- [The hand](docs/REFERENCE.md#the-hand): one process that writes the Board and lands
- [Messages between roles](docs/REFERENCE.md#messages-between-roles) and
  [between projects](docs/REFERENCE.md#messages-between-projects)
- [The terminal: tmux or WezTerm](docs/REFERENCE.md#the-terminal-tmux-or-wezterm)
- [Roles in the background](docs/REFERENCE.md#roles-in-the-background)
- [Skills shipped to every project](docs/REFERENCE.md#skills-shipped-to-every-project)
- [A role run by pi](docs/REFERENCE.md#a-role-run-by-pi)
- [How a change is checked](docs/REFERENCE.md#how-a-change-is-checked)
- [Tests](docs/REFERENCE.md#tests)

## The version

[VERSION](VERSION) holds it, as three numbers. A change raises the first where a project must change its config or its
settings as it moves its pin, the second where it brings something new, and the third where it only mends. Main
carries the number of the release that comes next; the release is the commit that the operator tags `v` and that
number, on the reviewer's word. A project still pins a commit, never a number.

MIT license (`LICENSE`).
