# Mishmeret

Mishmeret (Hebrew משמרת, "a watch, a shift of duty") is a harness for a team of AI coding agents.

Explore it: clone it, `cd mishmeret`, and run `claude` - the first session starts a tutorial (TUTORIAL.md). On a
machine with no Mishmeret set up, its hooks step aside for a session with no role. To see it run with no model:
`python3 mishmeret/demo.py`.

Claude Code and pi are each a harness for a single session of a specified model. Mishmeret is the outer harness for a team of them. It runs a
software project with several agent sessions, each in a standing role with its own git worktree, and gives the team
three things the single-agent tools do not: guardrails on what each role may do, one procedure for how work lands, and
one person in charge of every decision that is theirs. It is the process around the agents, not the agents
themselves.

- **Guardrails per role.** The role guard reads every tool call before it runs, shell scripts included, and refuses
  what the session's role may not do: a push, a write to the main tree, landing as another role, a change to another
  project's repository, a hook switched off. Git's own reference-transaction hook backs it up, judging every branch and
  tag move however it was made.
- **Separation of duties.** The builder builds in its own worktree. The verifier checks each plan and each build
  independently, on a copy. The operator lands and pushes, and pushes only on the reviewer's word. Maker and checker
  are different sessions, each held to its own lane.
- **One way to land.** Every commit and every merge goes through one procedure that runs the project's checks, holds
  main while it lands, and sends the work back to the verifier when it has to.
- **One place to decide.** The Board, a local web page, is where every role puts its questions and decisions to the
  person in charge, with options and a recommendation, and waits for the answer. Nothing is decided in a scrolling
  terminal.
- **Messages on the record.** A role's message to another goes on the Board, numbered and kept until its receiver
  marks it done, so the page shows what each role was asked and has not yet acted on.
- **Measured, not asserted.** A change to the guard is tested rule by rule (each rule's test must fail with the rule
  taken out) and replayed, old guard against new, on every command any session has ever run.

## Why a guard and not a prompt

An agent file can tell a role not to push. It cannot stop one command inside a shell, and a model trained to finish
the job treats a refusal it can only read as an obstacle to route around. Mishmeret's rules are code that runs before
the command does, read from one commit of Mishmeret that the project pins, so the rule a session meets is the rule
that was tested.

## Two runners: Claude Code and pi

A role runs under Claude Code or under pi (`@earendil-works/pi-coding-agent`), chosen per role in the project's config,
and both runners meet the same guard: Claude Code through its `PreToolUse` hook, pi through `pi_guard.ts`, an extension
that sends every bash, edit and write call to the same `role_guard.py`. A pi role is guarded, lands through the same
procedure, uses the Board, gets the same shipped skills, runs the project's session hooks and is on call like a Claude
Code role, and is counted in the token report and the means; `--resume` starts it fresh (A role run by pi, below).

## What it does

**Guardrails**

- **The role guard** (`role_guard.py`): a hook on every tool call. It refuses a push (the operator's, never forced or
  deleting), a git write in the main tree or in another role's worktree, moving a branch or tag another role owns,
  landing as another role, a git alias or add-on verb, writing git's config, any git write in another project's
  repository, an in-place `sed -i` of a tracked file, switching git's hooks off, stopping the live tmux server or
  WezTerm's panes, overwriting, moving or removing a file already in a hand-over folder such as `~/Downloads` (the
  reviewer's), and a time later than the clock written into a document. It reads the shell scripts a command runs,
  with the files they source. A tool it does not know, an MCP tool included, is refused until the project names its
  owners.
- **The ref hook** (`ref_hook.py`): git's own `reference-transaction` hook, judging every ref update by the guard's
  rule whatever made it, a script or a form the guard cannot read. It fails closed: with its shim or pin missing,
  it refuses.
- **The lane check**: which paths each role may commit; and, on every commit, whatever its paths, no added line or
  message line holding a personal address, a name from the local roster, or the machine's home folder, so a public
  repository stays free of them.
- **The time check at commit** (`time_precommit.py`): a commit whose added lines carry a time still ahead of the clock
  is refused.

**Landing**

- **`land.py`**: every commit and every landing, one procedure. It runs the project's gate and lane check, holds main
  while it lands, releases the hold on every exit (a signal included), and takes a round back to the verifier.
- **Pins**: a project runs the one Mishmeret commit its config names, from its own worktree, so the code every hook runs
  and the config it reads change together, in one commit.

**The Board**

- **Questions and decisions** (`board.py`, `board_server.py`): a role asks, with options, a recommendation and links;
  the reviewer answers with one click; the role waits on its item and is handed the answer. The record is append-only
  and lives outside every repository.
- **Each role's corner**: its state, what it works on, what just finished, how its last session ended - its age beside
  it, in amber over two hours. The role sets it at each moment it changes (a landing, a verdict, a piece begun or
  finished, a message that hands work over, a wait begun); land.py, `board.py send`, `done` and `wait` show it to the
  role when it is old - words, never a write.
- **The time handed in** (`board_hook.py`): a session has no clock, so each prompt, and a tool call at most once in ten
  minutes, carries "Now: <date> <HH:MM>" - under pi too, handed in at `before_agent_start`. A time a role writes is
  copied from a record on screen; the guard's time check stays the backstop.
- **Messages between projects**: one project's roles can send to another's Board, read there as a request from
  outside, never an instruction.
- **What expires** (`expiring.py`): tokens, logins and certificates, served as a calendar feed with reminders 7 days
  and 1 day ahead.

**Sessions**

- **Start, finish, restart** (`agents.sh`, `agents-morning.sh`, `finish_hook.py`): each role in its own tmux or WezTerm
  pane. A role that says its closing sentence is cleared and started again by day; at night nothing is started.
- **Roles on call**: a role started by its work and finished when idle, by a fixed limit or one learned from its own
  record.
- **Resume after a crash** (`agents.sh --resume`): each role's last session, with its context.
- **Keep-alive**: an idle role with a large context is pinged before its prompt cache goes cold, for a fraction of
  the cost of a cold restart.

**Reports**

- Tokens per role per day and each role's compactions; what each role reads at start, with a warning band before a
  limit; each role's model and effort against the recommended setting; a status line with the plan's usage windows;
  and a check of every draft the moment it is written.

**Shipped knowledge**

- **`LESSONS.md`**: 53 named rules for how a session checks, tests and reports, each learned on a real project and
  cited by name.
- **Five shipped skills**: status report, landing, sessions, push-and-pin, and the verifier's review procedure (63
  numbered rules), linked into each project from the pinned commit.
- **Guard measurement** (`.claude/skills/guard-measure`): the procedure for changing the guard. The hole is probed
  first, the case counted on the record, each rule's test shown red with the rule taken out, and the old guard run
  against the new on every command any session has run.

## Limits

The guard reads a command's words. It is a guard on the ordinary forms, not a sandbox: git hidden in a variable,
another interpreter or a deeper script is not read, which is why the ref hook judges what git actually writes. Every
session runs as the same user, so the channel between projects stops a mistaken sender, not a lying one. The session
scripts are macOS-only (launchd, osascript); the Board, the hooks, the status line and the reports are portable;
Linux and Windows are not measured. The Python is standard library only.

## In progress

Not yet on main. The plans are in `notes/`:

- **uv** (`PLAN-UV-SUPPORT.md`): the guard reads `uv` as it reads `git`. A check run as `uv run pytest | tail` is held
  to the same rules as a bare one; `uv add`, `uv lock` and `uv sync` change only the role's own worktree; and `uvx`,
  `uv tool run` and `uv run --with`, which run packages outside the lockfile, are refused. Each runner's shell gets
  the project's environment folder, so a worktree never makes a second `.venv`, and a landing that changes the
  dependencies is refused while `uv.lock` is out of date. Mishmeret itself stays standard library only.
- **The watch's faults and one doorbell for every message** (its plan reviewed, on the builder's branch until it
  lands): every message between roles goes on the Board and the watch rings it into the receiver's pane at idle,
  whatever runs either end; a direct cross-session message is kept for one marked `URGENT:`, and the guard holds roles
  to that. With it: the history page's title and one window for its links, readable link colors, no link where no
  history was kept, and a Board that works in a project with no sessions part.
- **Next, in order**: `land.py`'s gate run by the project's own Python, not the one that started it; two guard gaps
  (an unhooked `claude -p` outside a project, a pin a role could remove); a timeout manager; the guard keys
  `guard.sensitive_paths` and `guard.scripts`; then uv.

## Where it came from

I built Mishmeret to develop Girsa (girsa.net), which turns scanned 19th-century Hebrew books into corrected digital
editions: 140,000+ lines of code and tests, and 22 release candidates since July 2026, written by coding-agent
sessions (since October, these roles) and reviewed by me. Mishmeret now develops itself the same way, with its own
builder, verifier, operator and architect. It names no project of its own: a project supplies its roles and rules in
one config file.

## Getting started

To take the guard alone, one command writes what a project needs (The guard alone, below):

    python3 ~/work/mishmeret/mishmeret/setup_project.py <the main clone> --project NAME --operator ROLE \
        --role ROLE=WORKTREE[:pi] ... [--write]

Without `--write` it says what it would write. TUTORIAL.md walks it, a step at a time. The rest of this file is the
reference.

## Reference

### How a project uses it

A project keeps Mishmeret as a sibling checkout (`~/work/mishmeret`, or `MISHMERET_DIR`) and its own configuration in
`.mishmeret/config.json` - or in its old home, `.claude/mishmeret.json`, read when the new one is absent (Mishmeret's
own, until its config moves; Girsa's has). The config's folder's parent is the project's root, so a config kept
outside the project's tree guards another folder and leaves the project unguarded. Each file of the process in the
project is a shim: a few lines that run the same-named module
of `mishmeret/` with the same arguments, from the ONE commit the config names (`mishmeret_commit`), checked out as its
own worktree:

    git -C ~/work/mishmeret worktree add --detach ~/work/mishmeret/.pins/<sha> <sha>

The code every hook runs and the config it reads then change together, in one commit of the project. A pin is never
edited: a change is a new commit and a new pin. The shim's helper is the project's (in Girsa,
`.claude/mishmeret_shim.py`).

### The config

`mishmeret/config.py` is its one reader. Every field is required but those `OPTIONAL` there names (each absent is
taken as off), and no other is accepted. What a project may leave out whole is a part (`config.PARTS`), each all its
fields or none: the Board (its folder, port, page order and budget), the sessions (the tmux session and settings, the
transcripts, the agent files, the launchd prefix, the state folder, the night run's knobs), `sizes`, `start_reads`,
`effort`, and the landing (`land`). A module that reads a field of a part the project left out stops with that part's
sentence, naming itself. A role's drawing keys are required with the Board or the sessions.
`FIELDS` lists them with the module that reads each: the project's name, its roles (name, short name, tmux colour, the Board page's two
colours, whether it has a corner and a tmux pane), the page's order, the operator, the Board's folder and port, the
Board tab's icon (`favicon`, OPTIONAL: a PNG, its path from the project's root - Mishmeret's mem when absent; read at
the server's start, which a named file it cannot read stops; linked as `/favicon.png?v=<its hash>`, so a browser that
keeps a tab's icon by its address shows a changed one once the server restarts), the terminal (`terminal`: tmux, absent, or wezterm - below), the tmux session and settings file, each runner's transcripts
folder (`transcripts`, `{"claude": "~/.claude/projects",
"pi": "~/.pi/agent/sessions"}`; its old name `claude_projects`, Claude Code's folder alone, read as its `claude` until
both configs move; each runner a role uses needs its folder, with no default, so a role is never counted at nothing
in silence), the agent files, the project's Python, the launchd
prefix, the state folder and the night run's knobs (with the project's two commands that end a session, below);
and the reports' tables - the start-up documents' limits and where
a whole block of each goes (`sizes`), the briefs and the logs never named at start (`start_reads`), the recommended
effort per role (`effort`), and which files are drafts, their check and its two sentences (`drafts`); and the guard's
and the landing's - the list of the project's homes (its corpus roots) with a fallback, the other trees whose main
tree is the operator's (the Mishmeret checkout: nothing is written into its `.pins/`, by any role), the repositories
no role changes in any tree, their main clone or any worktree (another project's: `guard.foreign` - every git write
there refused to every role, a fetch, a tag, a push and a worktree too, and an in-place edit of a file it tracks; its
reads pass, and the list, show and get forms of branch, tag, worktree, notes, reflog, remote, config and
symbolic-ref; notes/PLAN-RELATIONSHIPS.md, step 5), the remotes never
pushed to, the checks whose own status must decide a commit, the pre-commit hook's path, the refs only their owner
moves (`guard.refs`, `{"refs/<ref glob>": "<role>"}`), main's branch by name (`guard.main`), a tool's owners
(`guard.tools`, below), and the hand-over folders (`guard.handover`, `["~/Downloads"]`, setup_project.py's default:
every role reads there, makes a new name, and re-points or removes a link - the roles hand the reviewer a file as a
link to its draft - but overwrites, moves or removes no file or folder there, nor writes through a link onto one;
notes/PLAN-DOWNLOADS.md); each role's worktrees
(`roles[].worktrees`); the role whose code
landing names its plan, the verifier a round goes back to, the project's lane check (a script run with ROLE,
`--doc-only`, `--range`, `--because`, `--plan`, read by its exit status), the live rulings file, what a review server
loads, and the gate's lists (`land`).
`MISHMERET_<FIELD>` overrides a field, `MISHMERET_NIGHT_<KEY>` one of the night run's; `MISHMERET_TRANSCRIPTS` names
the transcripts folder itself, and `MISHMERET_NIGHT_DRY_RUN=1` makes the night run say what it would type. A command
(never a hook) may run another tree with `MISHMERET_TREE`. A project's shim sets `MISHMERET_AS` to the path it runs
`board.py` by, for the commands the Board prints. The start scripts (`agents.sh`, `agents-morning.sh`) run only with
a project named - through the project's own, whose shim sets `MISHMERET_CONFIG` and marks it as the shim's, or with
`MISHMERET_CONFIG` set by hand; with neither, they stop and say so.

The session's role, for `land.py`, `board.py`, the Stop hook, the effort report and the ref hook, is `MISHMERET_ROLE`,
else Claude Code's `CLAUDE_CODE_AGENT`; the two set and differing are no role. The guard refuses a command that sets
either. The Bash guard's own role is the hook input's alone (Claude Code's from `--agent`, pi's extension's from
`--role`): an environment is inherited by a nested `claude -p`, which is no role.

### The guard alone

A project may take the guard and nothing else (notes/PLAN-GUARD-ONLY.md). Its config holds six fields - `repository`,
`mishmeret_commit`, `project`, `roles` (each a name, and a role's `worktrees`), `operator`, `guard` (`foreign`,
`refs`, `main`, `tools`, `handover` as it needs) - and no part. It needs the shim and its `.claude/hooks/role_guard.py`, the `PreToolUse`
hook in `.claude/settings.json`, and an agent file for each role, so that a session starts as its role (or pi's
`--role` with `pi_guard.ts`); for its protected refs, the ref hook's install. With no landing part, `git commit` and a
landing `git merge` run as git makes them - there is no `land.py`; every other rule stands: the main clone the
operator's, pushing the operator's and never a delete, the foreign repositories no role's, the stash, the checks'
status, the live tmux server.

Measured on a copy of a one-agent project's record (380 commands, every one run in its main clone): as its builder,
beside an operator, 34 refused - 10 pushes, 18 writes in the main clone, 5 into another project it vendors a file into,
and a stash - so the builder works in its own worktree and the operator lands and pushes; as its operator, 7. A session
started with no role is refused what the builder is: 34.

ONE COMMAND WRITES IT (notes/PLAN-PROJECT-SETUP.md), run once from a Mishmeret checkout by the reviewer or the
operator, in their own terminal:

    python3 ~/work/mishmeret/mishmeret/setup_project.py <the main clone> --project NAME --operator ROLE \
        --role ROLE=WORKTREE[:pi] ... [--foreign PATH ...] [--protect REF_GLOB ...] [--commit SHA] [--write]

It writes the six-field config (checked by its own tree's config.py first), the shim's helper (`project_shim.py`'s
text), the hooks' shims and `link_skills.py`'s, the `PreToolUse` hook beside what `.claude/settings.json` holds, the
shipped skills' line in `.gitignore` (Skills shipped to every project, below), and an agent file for each Claude Code
role; without `--write` it says what it would. Every path under the home folder is written `~/...`. It
never replaces a project's file - a second run writes nothing, and one that differs is kept and said - and runs no
git: it prints git's steps, each a command, in order - the pin (when absent), the files' add, their commit, each
worktree, the ref hook's install (after the pin and the commit: the hook fails closed), each role's start. A pi role
(`:pi`) gets an agent file too, which its start line appends to pi's system prompt; that line, printed by
`pi_start.py` (the one agents.sh runs), runs pi with the pin's `pi_guard.ts`. Its costs: each project keeps its own
copy of the shim's helper, which a later run does not replace; a pi role is guarded only when started by its line - a
bare `pi` runs no hook; settings.json is written back in json's own form (its spacing, and any non-ASCII as `\uXXXX`);
a relative path is taken from the folder the command runs in; the agent file names no tools, model or brief. With no
Board part, a refusal sends a role to ask its owner, never to send a Board REQUEST.

### Every tool through the guard

The hook's matcher is `*` (notes/PLAN-EVERY-TOOL.md), so every Claude Code tool call comes to the guard. Monitor's
command is judged as Bash's. A tool the config's OPTIONAL `guard.tools` names (`{"<tool name glob>": ["<role>", ...]}`,
or `["*"]`, every role of the config) is its owners' alone; a subagent, or a session with no role, is no owner. A tool
that only reads, asks, talks or keeps the session's own tasks (`role_guard.PASSES`) runs. Any other is refused until it
is placed - an MCP tool too, since an account's connectors reach every session - as pi's extension refuses a tool it
does not know. `role_guard.py --tools` names each tool a role's agent file grants that the guard would refuse, and
exits 1 when there is one: a pin bump runs it (`mishmeret-push-and-pin`).

An in-place shell edit - sed or gsed with -i, -I or --in-place, perl or ruby with -i - of a file git tracks in a guarded
tree is refused to every role, the operator too: such a file is changed through the Edit tool, which the guard and the
file's own checks see. A scratch file, or one git does not track, is not refused; a name the guard cannot read whole
(xargs, a `while read` loop, `$(...)`) is judged by the folder its readable start names, and `bash -c "..."`'s
argument is read as a command. Not read: a redirect, tee, cp, `awk -i inplace`, find's -exec and a script's own
write; a subshell's `(cd DIR; sed -i ...)` is judged by the folder before it. A file is judged as git tracks it at the moment the command is judged.

Its costs: a project moves its matcher to `*` in its own settings, and brings `guard.tools` in the commit that moves its
pin - under the old matcher the guard sees Bash and the file tools alone, as before; under `*` with no `guard.tools`,
every MCP call is refused (the first project's 617 of 30,656 calls on the record). Every other call pays the hook's
start, about 33 ms for a Read (47 ms for Monitor's command), measured on the prototype. A tool Claude Code adds is
refused until a Mishmeret commit places it, or the project's `guard.tools` names it.

### A check's own status, and each refusal counted

A check piped into `tail` shows `tail`'s exit status, so a failure reads as a pass; the guard refuses it, and was the
first project's most frequent refusal (notes/PLAN-CHECK-WRAPPER.md). The wrapper keeps the end of the output and the
check's own status in one step, through the project's shim:

    python3 <root>/.claude/check.py [LOG] [-n N] -- pytest -q tests/

It runs the command with its output and errors to LOG (a new temporary file when none is named), prints LOG's last N
lines (20), `rc=<its status>` and LOG's path, and exits with that status. No shell runs the command: a pipeline or a
redirect is `-- bash -c '...'`. A signal reads 128 + its number; a program not found 127, one the OS cannot start 126.
`land.py`'s gate and `commit --tests` run pytest through the same function. A LOG that cannot be written is said,
nothing runs, exit 2. The guard reads `check.py ... -- <check>` as that check, and its piped-check and check-status
refusals print the refused command up to the check as written (a `cd`, a variable), then the check as the wrapper's
line - naming the project's shim where it has one, else the `check.py` beside the guard itself. Where that line would
not parse (`bash -n`: the check inside a `for`, an `if` or a `( )`), the refusal names the check alone as the wrapper's
line, to be put where the check stands (a known limit: a retry loop's `while`, `until` or `{` before the check parses
as a word after `--`, so the line taught runs a program of that name and fails, exit 127 - 9 of the first project's
5,205 taught lines, loud, never a pass). The rule the piped-check refusal teaches is tied to how a result is used, not
to whether a command is a check: when you act on a command's result, write its output to a file, read its own status,
then read the file (with tail, head or grep, as much as you need); a read whose status you don't act on may pipe. The
guard itself still refuses only a check or a script so piped.

Every refusal's text names its rule as a tag, `refused by the role guard [<tag>]: ...`, never renamed once written.
Where the config has the Board part, each refusal is a row of the Board's record - its time, the role (none for a
session with no role), the tag and the session's id, never a word of the command - and the page shows each role's
count in its corner's head, "3 refused today", the week's and its most frequent rule on hover. A project with no Board
keeps no record. A fault writing the row is said and the refusal stands. Its costs: the shim is written by
`setup_project.py` at a pin that has `check.py`, and a project with its own shims may add it at its pin bump (until
then the refusal names the pin's own `check.py`); a refusal's write reads the whole record under its lock, about 40-50
ms a refusal on the first project's (11 MB), measured; a call let
through pays nothing. A way around the guard is let through, so it is never counted: only a sweep of what passed
(notes/check-wrapper/roles.py) sees one. Windows is unmeasured (a signal's status has no equivalent there).

### A ref is judged by the repository

A branch or a tag belongs to the shared repository, which the main clone and every worktree read, so the guard judges a
git command that moves one by the ref it moves, wherever in that repository it runs (not in a copy, which has its own
refs). Main's branch - the one `guard.main` names, and the one checked out in the main clone - is the operator's. A ref
`guard.refs` names is its owner's alone, the operator too refused it; an object replacement (`refs/replace/`) is the
operator's. The branch checked out in a role's worktree (`roles[].worktrees`) is that
role's and the operator's, and so is the worktree: another role may not move or delete that branch, remove or move that
worktree, or run a git write in it. The forms the guard cannot read for the ref they move (`update-ref --stdin`, `rebase
--update-refs`, `filter-branch`, `fast-import`, `replay`, xargs) and the shared repository's own writes (`replace`,
`reflog delete/expire`, `gc --prune`, `prune`) are the operator's alone - and so they reach a `guard.refs` ref of
another owner too. `git maintenance register` and `git init --separate-git-dir` in a guarded tree are refused to every
role. A branch checked out nowhere (a role's branch while its worktree holds another) is no one's. A subagent is no
role, so a role's own subagent is refused a git write in its parent's worktree too.

### The ref hook

The guard reads a command's words; a script, or a form it cannot read, moves a ref it never sees. Git's own
`reference-transaction` hook sees every ref update of the repository, whatever makes it, and `ref_hook.py` judges it by
the guard's own rule: main's branch may move forward (a landing) for any role, and back, be deleted or made a link only
by the operator; a `guard.refs` ref and a replacement are their owner's alone. A role's branch stays the guard's. The
role is the session's (`MISHMERET_ROLE`, else `CLAUDE_CODE_AGENT`); with none - a session with no role, or the reviewer's own terminal - a
protected move is refused and the refusal names the owner's pane. A copy of the main clone has its own refs, and is
left alone. Main's branch is named in the config (`guard.main`) so that a detached or mid-rebase main clone does not
leave it no one's; where it is set, `land.py` refuses a landing while the main clone holds another branch, so a wrong
name is met at the next landing.

Installed by the operator, once per clone, in the main clone, through the project's shim:
`python3 .claude/hooks/ref_hook.py --install`. It writes `.git/hooks/reference-transaction`, which the worktrees share,
naming the shim, the Python and the Mishmeret checkout by path and taking PATH and HOME as they were at the install -
the command's own environment (another config, another Python, git's exec path, a field's override) does not reach it.
It replaces its own older hook and refuses another's, and refuses when `core.hooksPath` is set. The order matters: the
pin bump that brings the hook lands first, then the install; before the pin ever moves back to a commit without it,
the hook is removed - else every commit in every tree is refused, the pin's own revert too. A hook installed before the
role's two names (notes/PLAN-GUARD-ONLY.md) passes `CLAUDE_CODE_AGENT` alone and still works; the install run again at
the bump that brings them writes the text that passes both. The hook fails closed: a
missing shim, a missing pin or its own fault refuses every transaction naming a ref under `refs/`. The reviewer's way
out is their own terminal's `git -c core.hooksPath=/dev/null ...`.

What would switch it off is the guard's to refuse, in a guarded repository, to every role, the operator too:
`core.hooksPath`, `include.` and `includeIf.` set by `-c` or `--config-env` on git's line, and a `GIT_CONFIG...=`,
`HOME=` or `XDG_CONFIG_HOME=` (another config file) where it reaches git - but for a read, `clone` and `init`.

Its costs, measured (notes/PLAN-REF-HOOK.md): a forward move of main that skips `land.py` is let through (the main tree's
rule refuses its words), and leaves the main clone holding the reverse diff staged; a tag made on origin outside the
shared repository fails a non-owner's plain `git fetch` (git would make it there) - `--no-tags` fetches the rest; an
operator's subagent carries the operator's variable, so has the operator's rights here; a script that detaches the
main clone leaves main's branch the one `guard.main` names, and `land.py` refuses every landing till the main clone
holds it again; a script that runs git with
its hooks off, or a shell write into the main clone's `.git/`, is read by neither. Git spends about 0.1 s a commit on a
hook, most of it starting `/bin/sh` for each state of each transaction. Measured with git 2.56.1 on macOS; git before
2.28 runs no such hook, and Linux, Windows and the reftable format are unmeasured.

### What the project's sessions must say

A session finishes; a change lands. The project has two commands of its own that end a session, named in its config
and never in a script, each ending its report with a sentence on a line of its own once every step is done - and with
what is left instead, when one is not:

- `night.finish_command` (in Girsa, `/finish`) ends with `The session is ready to clear.` The session is then cleared,
  exited and started again in its pane. The morning run (`bash agents-morning.sh`) types it.
- `night.finish_exit_command` (`/finish-and-exit`) ends with `The session is ready to clear and exit.` The session is
  cleared and exited, and nothing is started. The night run types it.

By day the project's Stop hook does the rest: its `.claude/settings.json` names `finish_hook.py` on `Stop`, which
starts `agents.sh --next` for a role's pane that said either sentence. That script types nothing over words standing
in the pane's prompt, and does not start a role twice in ten minutes; what it did is in `<state_dir>/next.log`.
While a night run is going it stands down and the run closes the session itself: at night nothing is started again,
and `bash agents.sh` starts each closed role in its pane when you are back.

By day it first pauses `night.finish_pause` seconds (120 when the config leaves it out, 0 for none), so the closing
message can be read; words typed in the prompt meanwhile hold the session open. A pi role's pause is a plain wait:
words in its editor at its end hold it, words sent within it start a turn. The closing message is also kept whole in
`<state_dir>/history/<role>.md`, not committed; the Board links each finished session to it ("whole message"). A
session started by hand in a worktree writes its worktree's history, which the Board does not read.

### Each session's record

How each role's session started and left is on the Board (notes/PLAN-RELATIONSHIPS.md, step 1): `board_hook.py`, named
in the project's `.claude/settings.json` on `SessionStart` and `SessionEnd` beside its other events, writes a row for
each start - why it began (Claude Code's `source`: startup, clear, resume) and what woke it (`MISHMERET_WOKEN`, when
its start set one) - and each end - Claude Code's `reason`, the closing sentence its transcript's last message holds,
and its last words (300 characters) when it holds none. `agents.sh --next` writes one for a finished role it did not
start again, and why. A role's corner, while no session of it runs, says "Left 14:32 without finishing" with its last
words, or "Gone since 14:32, no end recorded" (a start with no end: its process killed, or the Mac stopped); the
Finished sessions list keeps each end without the sentence, marked. Whether a role has started since its last finish
is read from the start rows. A session that said nothing (the one `/clear` leaves between a finish and its `/exit`) is
left out.

Its costs: two hook runs a session. A project's settings that do not name the two events write no rows, and a
finished session's summary then stays on its corner for good - a later session writes no start row either - so the pin
bump that brings this code adds the two events to the project's `.claude/settings.json` in the same commit as the pin. Measured on Claude Code 2.1.332 (macOS): every
end but a killed process runs the hook - `/exit` and Ctrl-C, `/clear`, a closed pane, SIGTERM and SIGHUP. A pi role's
sessions are recorded the same way: its extension runs the project's hooks (A role run by pi, below), the start row
carries `runner` ("pi 1.8.0"), and the end is judged on the last message pi hands the hook.

### A role on call

A role's OPTIONAL `on_call` (notes/PLAN-RELATIONSHIPS.md, step 2) starts it by its work and finishes it idle; absent,
the role is always on. `idle` is the seconds idle after which it is finished, or `"mean"` - 150% of the mean gap under
12 hours between the requests that reached it (a work message or a typed prompt), read from the project's session files,
Claude Code's and pi's, once a day into `<state_dir>/means.json`; `morning: true` starts it at `bash agents.sh`; `with` names a role it is
started and finished with. The reviewer's model: `{"idle": 7200, "morning": true}` for the operator, `{"idle": 7200}`
for the builder, `{"with": "<the builder>", "idle": 7200}` for the verifier, `{"idle": "mean"}` for an architect or a
UI steward.

`agents.sh --watch`, which launchd runs every minute once `bash agents-morning.sh --install-watch` is run, acts on
`board.py due`. A role not running is started in its pane when new work has come for it since its last start - a
Board message not acted on, or an answer to an item it asked - or when its `with` role runs. A running role is
finished - typed the project's `night.finish_exit_command`, only into an empty prompt and once a session (a finish
that did not end with its sentence leaves the role up for the reviewer, a next.log line each pass) - when `claude agents` lists it
idle, no message to it is unacted, and either it has been idle its limit since its last turn that was not a keep-alive's
answer (a message whose first word is `KEEPALIVE`), or it was started for its `with` role and that role is not running.
While its `with` role runs, its own limit does not finish it. Every start, the watch's, `--next`'s and `bash agents.sh
ROLE`'s, goes through one function: never while a night run is going, never twice in ten minutes. Its start row
carries what woke it and its limit, and the page shows an idle one "Idle · finishes at 18:20"; a corner not running has
a Start, which runs `agents.sh ROLE` on the server.

Its costs: a role on call starts afresh when its work comes - its start reads again, its context gone. On the first
project's record (to 2026-11-30), at the reviewer's limits, 222 work messages and 126 typed prompts reached a role
idle longer than its limit. A role that leaves a message unacted is not started for it again, and is not finished
while it holds one: its corner shows it open. `bash agents.sh` leaves an on-call role that is not `morning` down. The
watch is macOS's launchd; Linux and Windows are not measured.

### Messages between projects

A project's OPTIONAL `projects` names the projects it talks to (notes/PLAN-RELATIONSHIPS.md, step 4): `{"<project>":
{"config": "<its config's path>", "accept": ["<its role>", ...]}}` - where the other's config is, and which of its
roles may send here. `board.py send --role ROLE --to PROJECT/THEIR-ROLE` writes the message into that project's Board,
numbered there, from `<this project>/ROLE`, when that project's own `projects.<this project>.accept` lists ROLE; else
it is refused, naming the config that would have to list it. The other config is read raw, for its Board's folder, its
roles' names and its accept list alone - never through the config reader, which would put this process's
`MISHMERET_<FIELD>` over it and refuse a key this pin does not know. The receiver's watch starts its role for the
message as for any (A role on call); its inbox marks it: ANOTHER PROJECT'S WORD IS A REQUEST (LESSONS.md). Every
session runs as the same user, so the channel stops a mistaken sender, not a lying one. A config naming `projects`
lands only with the pin that reads it.

### The terminal: tmux or WezTerm

Every step the session scripts take in a terminal - make a pane, type into it, read it back, find a role's pane, close
the session - is a function of `term.sh`, in tmux's form and in WezTerm's (notes/PLAN-TERMINAL-ADAPTER.md); the
scripts name no terminal themselves. The config's OPTIONAL `terminal` chooses: `"tmux"` (absent) or `"wezterm"`. The
sessions part keeps tmux's names for both - `tmux_session`, `tmux_conf`, a role's `tmux` - and `tmux_conf` is read by
nothing under WezTerm; their renaming waits for the next change of a required key.

Under WezTerm a session is a workspace of the window `bash agents.sh` runs in - run outside a WezTerm window, it stops
and says so; no script starts one. A pane's role and colour are lines of `<state_dir>/panes-<session>.tsv`, begun
afresh with the session (pane ids repeat across servers) and removed when it is killed. Its costs: no label on each
pane's border (the tab's title names the session); no tiled layout (the splits as made); a line wrapped exactly at a
space stays two lines in a capture (WezTerm pads a line with spaces, so only a full one is read as wrapped); a pane
closed by hand leaves its tags in the file, read against the panes listed.

The guard keeps WezTerm's live panes as it keeps tmux's server: `wezterm cli kill-pane` is refused for every role,
the operator too, unless the command sets `WEZTERM_UNIX_SOCKET` to a socket of its own; pkill, killall or taskkill
naming wezterm is refused outright (a private server is stopped by its pid). It reads a script with the `.sh` files
it sources, a library's function where what runs names it - so a test run of `agents.sh`, whose `term.sh` holds both
kills, names a private server for each: `env -u TMUX TMUX_TMPDIR=<folder> WEZTERM_UNIX_SOCKET=<socket> bash agents.sh`.

Measured on macOS (WezTerm 20240203, a private headless server; tmux on its own): the same 22 checks on each. Not
measured: WezTerm's window (attaching, a start from inside one), Claude Code's own screen typed into by WezTerm, Linux,
and Windows - the case WezTerm is here for, where the scripts would run under Git Bash and a pane is a ConPTY (a pane's
command and a process's pane read its tty): the reviewer's own run on the Windows machine, before the case is called
done.

### Skills shipped to every project

`mishmeret/skills/` holds five Claude Code skills, Mishmeret's general procedures, pinned with the code they describe:
`mishmeret-status-report`, `mishmeret-landing`, `mishmeret-sessions`, `mishmeret-push-and-pin` and `mishmeret-review`
(notes/PLAN-REVIEW-SKILL.md: the verifier's check, its rules numbered R1, R2 ..., run by the role `land.verifier`
names, else the one the reviewer asks - typed elsewhere, it sends that role a REQUEST; where a project does not land
through `land.py`, the parts of the rules naming it or its gate are skipped and the rest holds; a project's own
review skill maps its numbers to these, and lessons are cited by name). Before each start
`link_skills.py` (notes/PLAN-SKILLS-REACH.md) links each skill whose config parts the project has into the
`.claude/skills/` of the folder the session starts in, from the pin, so a pin bump moves them at the next start:
`agents.sh` runs it for the main clone, and each start line `setup_project.py` prints runs it first through the
project's shim, `.claude/link_skills.py`. Its table names each skill's parts: landing the landing part, sessions the
sessions part, status-report the board, sizes and start_reads parts, push-and-pin and review none - so a guard-only
project gets those two. It replaces or removes only a link - one to a skill the pin no longer ships, or whose parts the
config lacks, is removed - and never a file or folder of the project's own; a fault is said and the start goes on. The
links hold this machine's path and are not committed: the project's `.gitignore` lists `.claude/skills/mishmeret-*`,
below any line that un-ignores the folder (setup_project.py adds the line). A role run by pi gets the same skills by
`--skill`, each by its path in the pin, and the project's own skills one by one. A project's own skill holds its
particulars and points to the shipped one for the rest. Its costs: a session started without the link step - a bare
`claude --agent R` - keeps the last start's links, an older pin's after a bump. A SessionStart hook cannot do it:
measured on Claude Code 2.1.334, a session reads its skills before that hook runs, and one relinked there still sends
the old skill. Windows is unmeasured (a symlink may need developer mode).

### A role run by pi

A role whose config entry names `"runner": "pi"` runs under pi (the coding agent `@earendil-works/pi-coding-agent`) instead of Claude Code. pi has
no `--agent` and runs no Claude Code hook, so `agents.sh` starts it as `pi --no-extensions --name ROLE --role ROLE -e
<the pinned tree>/mishmeret/pi_guard.ts`, with the agent file's effort as `--thinking`, the agent file appended to the
system prompt, and its `initialPrompt` as the first message. The extension puts every bash, edit and write call to the
project's own `.claude/hooks/role_guard.py`, as Claude Code does, and blocks it unless the guard lets it run; `read`
runs, and any other tool is blocked. It sets `MISHMERET_ROLE` and `CLAUDE_CODE_AGENT` to the role in each bash call,
for `land.py` and `board.py`. `agents.sh` starts nothing for a pi role whose extension file is missing.

The start line is `pi_start.py`'s alone (`setup_project.py` prints the same): the agent file's `model` as `--model`
(pi matches it to a model of its providers: `opus` is Claude Opus on the Anthropic subscription), each of the
project's `.claude/commands/*.md` as a `--prompt-template` (so `/finish-and-exit` is the project's own), and
`--presence <state_dir>/pi-sessions`. A pi role is not started while a session under its name runs, under either
runner, or while the running sessions cannot be read.

ON CALL LIKE A CLAUDE CODE ROLE (notes/PLAN-PI-FIRST-CLASS.md, piece 1). The extension runs the project's own hooks
from its `.claude/settings.json` on pi's matching events - SessionStart, UserPromptSubmit, PostToolUse (by its
matcher), Stop and SessionEnd, with Claude Code's fields and the last assistant message - so the Board records the
session, the draft check runs, and a hook's added context reaches the model. It writes `<state_dir>/pi-sessions/
<role>.json` (making the folder) while the session runs (its pid, session, busy or idle, its last line, its context) and removes it at
the end; `role_sessions.running()` reads it beside `claude agents`, taking only a live pi process started before the
file was written, so the Board, the page, the watch and the night run see a pi role as they see any other. Nothing is
typed into a pi role's pane: a script writes a request (`close`, or a command) to `<role>.request`, one at a time, and
the extension answers it once - sent when the session is idle with an empty editor, else busy, words or stale -
and the script acts on that answer as on words in Claude Code's prompt. A clear is a close and a fresh start: pi's
`/new` cannot be sent from a script (measured). A running role is told of a Board message or answer SendMessage
cannot carry (one whose sender or receiver runs pi) by the watch's ring, once, in words that name the watch, never
the reviewer; `board.py send` tells such a message's sender so. `claude update` runs only when some role is run by Claude Code.

A RUNNING SESSION'S RUNNER IS ITS OWN (the reviewer's #29; notes/PLAN-LIVE-RUNNER.md): a role the config switched to
pi while its Claude Code session still runs is reached as Claude Code - `--next`, the watch's finish and ring, the
night run and `board.py send` follow that session (`role_sessions.py --runner ROLE`: claude, pi, absent; a Claude
Code session under the name wins over a pi one). Absent or unreadable, the config's word stands. The other way round
- a pi session still running for a role switched back to Claude Code - is not read.

The token report, the role week and the means read pi's session files (notes/PLAN-PI-PIECE2.md) beside Claude Code's
transcripts: a call is every entry carrying usage - an answer, pi's own cache warming, a compaction, a branch summary
- on every branch of the session's tree, since a call on a branch left by `/tree` was spent all the same; a cache
write is weighted by its own kind (the one-hour cache's 2, the five-minute's 1.25, as pi's are); a request is a user
message whose nearest message above it in the tree ended a turn. A landing's session facts find a pi session's file by
its id; `transcript()`, which the watch's finish and the page read as Claude Code's records, stays Claude Code's.

What a pi role lacks: `agents.sh --resume`, which starts it fresh (the reviewer's #30: until a resume is on the
record); the status line and the keep-alive (Claude Code's alone); SendMessage, ListAgents,
Monitor, the Skill tool and the other tools outside bash, edit, write and read; and any MCP tool, which the extension
refuses as a tool it does not know. A pin older than the commit that brought `runner` refuses a config naming it.
Measured on pi 1.8.0 on macOS only; Linux and Windows are not. The guard keys `guard.sensitive_paths` and
`guard.scripts` have a plan of their own; uv's environment reaches pi's shell through the uv plan (In progress,
above).

### Tests

    python3 -m pytest tests/

They run against a placeholder project, with stub `tmux`, `wezterm`, `claude`, `osascript` and `launchctl` first on
PATH, so no test reaches a real tmux server or WezTerm, or starts a session (`tests/conftest.py`). The pi tests run pi itself with a scripted
provider (`tests/pi/`, no model), and are skipped where `pi` is not on PATH.

MIT licence (`LICENSE`).
