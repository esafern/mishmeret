# Mishmeret: the reference

The overview, with the words used here and the life of a change, is the [README](../README.md); this file is the
detail of each part, a section a part.

## How a project uses it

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

## The config

`mishmeret/config.py` is its one reader; its `FIELDS` names the module that reads each field. Every field is required
except those its `OPTIONAL` names (absent means off), and no other field is accepted. A project may leave out a whole
**part** (`config.PARTS`), but a part is all its fields or none. A module that reads a field of a missing part stops
with that part's sentence and names itself.

**The fields every project has**

| Field | What it is |
|---|---|
| `repository` | Where to clone Mishmeret from; the shim says it when the checkout is missing |
| `mishmeret_commit` | The pin: the one commit whose tree every hook runs |
| `project` | The project's name: the Board's title, the morning alert |
| `roles` | Each role, as a table (below) |
| `operator` | The role that keeps the main clone |
| `guard` | The guard's rules (below); every key is optional, so `{}` is a guard with only its built-in rules |

**The parts a project may leave out**

| Part | Fields | Without it |
|---|---|---|
| Board | `board_dir` (the record's folder, outside every repository), `board_port`, `page_order` (the corners' order, by short name), `budget` (`{"warn_percent": 80}`: the plan window's percent at which each session is told once) | No Board: no page, no messages, no refusal counts |
| Sessions | `tmux_session`, `tmux_conf`, `transcripts` (each runner's folder: `{"claude": "~/.claude/projects", "pi": "~/.pi/agent/sessions"}`, no default), `agent_files` (`"{role}"` in place of the name), `launchd_prefix`, `state_dir`, `night` (below) | No start scripts, no watch, no night run |
| Sizes | `sizes`: the start-up documents' limits and where a whole block goes, the status items', the state files' | No size report |
| Start reads | `start_reads`: the briefs that name a START READS line, the logs never read at start | No start-reading report |
| Effort | `effort`: `{role: [recommended effort, why]}` | No effort report |
| Landing | `land` (below) | No `land.py`: `git commit` and merges run as git makes them |

A role's drawing keys (`short`, `colour`, `page_light`, `page_dark`, `corner`, `tmux`) are required when the project
has the Board or the sessions part.

**Optional fields**

| Field | What it is |
|---|---|
| `terminal` | `"tmux"` (absent) or `"wezterm"` (The terminal, below) |
| `python` | The project's Python, relative to the root, for the roles' panes; land.py's gate and `--tests` run pytest under it, from the main clone (a named one missing is refused); with none, under the Python that started land.py |
| `drafts` | Which written files are drafts, the check run on each, its two notes and its timeout |
| `expiring` | What expires (tokens, logins, certificates), served as a calendar feed |
| `projects` | The projects this one talks to (Messages between projects, below) |
| `favicon` | The Board tab's icon: a PNG, by its path from the project's root; Mishmeret's own when absent. Read at the server's start, and linked as `/favicon.png?v=<its hash>` so a changed icon shows once the server restarts |
| `claude_projects` | The old name of `transcripts`, Claude Code's folder alone; read until both projects' configs move |

**A role** (`roles[]`)

| Key | What it is |
|---|---|
| `name` | The role's name, which its agent file and its session carry |
| `short`, `colour`, `page_light`, `page_dark`, `corner`, `tmux` | Its short name, its tmux pane's color (`""` when it has no pane), its corner's two colors on the page (`""` when it has no corner), and whether it has a corner and a pane |
| `runner` (optional) | `"claude"` (absent) or `"pi"` (A role run by pi, below) |
| `worktrees` (optional) | Its worktrees' paths: each, and the branch checked out there, are the role's own |
| `on_call` (optional) | `{"idle": seconds, "percentile": 50-99, "morning": true, "with": "<role>"}`: started by its work, finished when idle (A role on call, below); absent, always on. `"mean"` is retired and refused |

**The guard** (`guard`, every key optional)

| Key | What it is |
|---|---|
| `trees` | Other trees whose main tree is the operator's, such as the Mishmeret checkout, whose `.pins/` no role writes into |
| `foreign` | Other projects' repositories no role changes, in any tree: every git write there is refused to every role (a fetch, a tag, a push and a worktree too), and an in-place edit of a file it tracks; reads pass, and the list, show and get forms of branch, tag, worktree, notes, reflog, remote, config and symbolic-ref |
| `refs` | `{"refs/<ref glob>": "<role>"}`: refs only their owner moves |
| `main` | Main's branch, by name |
| `tools` | `{"<tool name glob>": ["<role>", ...]}`: a tool's owners (Every tool through the guard, below) |
| `handover` | Hand-over folders, `["~/Downloads"]` (setup_project.py's default). Every role may read there, make a new name, and re-point or remove a link (the roles hand the reviewer a file as a link to its draft), but may not overwrite, move or remove a file or folder already there, edit one in place, or write through a link onto one (notes/PLAN-DOWNLOADS.md) |
| `retired_remotes` | Remotes never pushed to |
| `checks` | The checks whose own exit status must decide a commit |
| `homes`, `fallback_roots` | The project's corpus roots, with a fallback |
| `precommit` | The pre-commit hook's own path |

**The landing** (`land`)

| Key | What it is |
|---|---|
| `planned` | The role whose code landing names its plan |
| `verifier` | The role a round goes back to |
| `lane_check` | The project's lane check: a script run with ROLE, `--doc-only`, `--range`, `--because` and `--plan`, read by its exit status |
| `gate_sets`, `gate_env`, `hand_run` | The gate's test sets, each set's environment, and the test files no gate runs, each with why |
| `ledger` (optional) | The live rulings file |
| `server` (optional) | What a review server loads |

**The night run** (`night`): `check_every`, `you_idle`, `role_idle`, `landed_quiet`, `poll`, `context_limit` and `gap`,
in seconds or tokens; and, optional, the project's two commands that end a session (`finish_command`,
`finish_exit_command`) and the pause before a finished session is cleared (`finish_pause`, 120 seconds when absent;
What the project's sessions must say, below).

**From the environment.** `MISHMERET_<FIELD>` overrides a field, `MISHMERET_NIGHT_<KEY>` one of the night run's; `MISHMERET_TRANSCRIPTS` names
the transcripts folder itself, and `MISHMERET_NIGHT_DRY_RUN=1` makes the night run say what it would type. A command
(never a hook) may run another tree with `MISHMERET_TREE`. A project's shim sets `MISHMERET_AS` to the path it runs
`board.py` by, for the commands the Board prints. The start scripts (`agents.sh`, `agents-morning.sh`) run only with
a project named - through the project's own, whose shim sets `MISHMERET_CONFIG` and marks it as the shim's, or with
`MISHMERET_CONFIG` set by hand; with neither, they stop and say so.

The session's role, for `land.py`, `board.py`, the Stop hook, the effort report and the ref hook, is `MISHMERET_ROLE`,
else Claude Code's `CLAUDE_CODE_AGENT`; the two set and differing are no role. The guard refuses a command that sets
either. The Bash guard's own role is the hook input's alone (Claude Code's from `--agent`, pi's extension's from
`--role`): an environment is inherited by a nested `claude -p`, which is no role.

## The guard alone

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

## Every tool through the guard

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

## A check's own status, and each refusal counted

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

## A ref is judged by the repository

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

## The ref hook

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

## What the project's sessions must say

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
`<state_dir>/history/<role>.md`, not committed; the Board links each finished session that has a section there to it
("whole message"), a page titled "<project> history - <role>, session of <time>", every such link into one named
window. A session started by hand in a worktree writes its worktree's history, which the Board does not read.

## Each session's record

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
bump that brings this code adds the two events to the project's `.claude/settings.json` in the same commit as the pin.
Measured on Claude Code 2.1.332 (macOS): every end but a killed process runs the hook - `/exit` and Ctrl-C, `/clear`, a closed pane, SIGTERM and SIGHUP. A pi role's
sessions are recorded the same way: its extension runs the project's hooks (A role run by pi, below), the start row
carries `runner` ("pi 1.8.0"), and the end is judged on the last message pi hands the hook.

## A role on call

A role's OPTIONAL `on_call` (notes/PLAN-RELATIONSHIPS.md, step 2) starts it by its work and finishes it idle; absent,
the role is always on. `idle` is the seconds idle after which it is finished - its cap. With `percentile` P (50-99;
notes/PLAN-IDLE-LIMIT.md), the limit is the smaller of the cap and the P-th percentile of the role's idle waits, once
ten are on the record; under ten, the cap. A wait runs from the end of the role's last working turn to the next
request that reached it (a work message or a typed prompt; neither a keep-alive on the record, a background task's
notice nor a finish command - so a wait the limit cut short is read whole, into the next session). Waits of 12 hours
or more are left out. They are read from the project's session files, Claude Code's and pi's pooled, once a day into
`<state_dir>/waits.json`; the percentile is the nearest rank, taken at each read. `"mean"` is retired and refused at
load. `morning: true` starts it at `bash agents.sh`; `with` names a role it is started with, once per that role's
session. The reviewer's choices so far: `{"idle": 7200, "morning": true}` for an operator; `{"idle": 7200,
"percentile": 95}` for the first project's four other on-call roles and Mishmeret's architect (Board #37 A); Mishmeret's
own builder `{"idle": 7200}` and verifier `{"idle": 7200, "with": "<the builder>"}`, no percentile chosen.

`agents.sh --watch`, which launchd runs every minute once `bash agents-morning.sh --install-watch` is run, acts on
`board.py due`. A role not running is started in its pane when new work has come for it since its last start - a
Board message not acted on, or an answer to an item it asked - or when a session of its `with` role has started since
its own last start (a session of that role with no start row starts nothing). A running role is
finished - typed the project's `night.finish_exit_command`, only into an empty prompt and once a session (a finish
that did not end with its sentence leaves the role up for the reviewer, a next.log line each pass) - when `claude agents` lists it
idle, no message to it is unacted, and either it has been idle its limit since its last working turn, or it was
started for its `with` role and that role is not running. Its limit binds while its `with` role runs too. Every
start, the watch's, `--next`'s and `bash agents.sh
ROLE`'s, goes through one function: never while a night run is going, never twice in ten minutes. Its start row
carries what woke it and its limit - a row with none, from a session started before its role was on call, takes the
role's limit now - and the page shows an idle one "Idle · finishes at 18:20"; a corner not running has
a Start, which runs `agents.sh ROLE` on the server.

No keep-alives: nothing is sent to keep an idle role up (Board #38 A). The role guard refuses a SendMessage whose text
begins `KEEPALIVE`, from every role, as `[keepalive]`; `board.py send` refuses one on every path. The record's
keep-alives are still read as no work.

Its costs: a role on call starts afresh when its work comes - its start reads again, its context gone. On the first
project's record (to 2026-11-30), at the reviewer's limits, 222 work messages and 126 typed prompts reached a role
idle longer than its limit. A role that leaves a message unacted is not started for it again, and is not finished
while it holds one: its corner shows it open. `bash agents.sh` leaves an on-call role that is not `morning` down. The
watch is macOS's launchd; Linux and Windows are not measured.

## Messages between roles

A role's message to another goes on the Board: `board.py send --role ME --to ROLE --text-file F` (or `--text`) keeps
it, numbered ("message #N"), until its receiver marks it done with `board.py done N --role ROLE`. A role reads what
waits for it with `board.py inbox --role ROLE`, and waits for an answer with `board.py wait N`. A session writes only
as its own role. The page shows each corner's open messages. These commands need only the Board's record, not its
page's server.

ONE TEXT AND ONE DOORBELL (#124, the reviewer: "mid-turn sendmess only when the message is marked URGENT:";
notes/PLAN-WATCH-FAULTS.md). The receiver hears of a message from the watch, whatever runs either end:

- **A running role**: the watch types a ring naming the message into its pane when it is idle, once, in words that
  name the watch, never the reviewer.
- **A role not running**: the watch starts it for its new work, if it is on call (A role on call, above).
- **An urgent message**, one that cannot wait for the receiver's turn to end: its Board text begins "URGENT:", and
  the sender then sends the receiver, by its role's name, Claude Code's SendMessage `URGENT: message #N` - a pointer;
  the receiver reads #N on the Board. A role run by pi has no SendMessage: the ring is its one doorbell.

The role guard holds roles to this while the watch rings - its `<state_dir>/rings.txt` (the main clone's), which it
moves into place only after `board.py rings` succeeds, younger than 180 seconds. Then a role's SendMessage is refused
but an urgent message's pointer: N on the Board, the role's own, to that receiver by its name, not done, its text
beginning "URGENT:". One passes besides: a message to another project's role by its exact name - a scaffold, until
each project in `projects` pins a commit that rings every message. A keep-alive is refused first, ringing or not (A
role on call, above). Where nothing rings (no sessions part, the watch down), SendMessage passes,
and `board.py send` says the copy, headed "message #N", is the doorbell.

Its costs: a ring waits for the receiver's turn to end. `tmux send-keys` into another role's pane has no guard rule,
a keep-alive typed there included. A subagent's
SendMessage passes, its role being none of the config's. A pointer may name its receiver as ListAgents does when two
sessions share a name, "name [ref]".

A message is a request: the receiver acts on it within its own lane. It never carries the reviewer's approval, which
comes on the Board or in the receiving role's own pane.

## Messages between projects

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

## The terminal: tmux or WezTerm

Every step the session scripts take in a terminal - make a pane, type into it, read it back, find a role's pane, close
the session - is a function of `term.sh`, in tmux's form and in WezTerm's (notes/PLAN-TERMINAL-ADAPTER.md); the
scripts name no terminal themselves. The config's OPTIONAL `terminal` chooses: `"tmux"` (absent) or `"wezterm"`. The
sessions part keeps tmux's names for both - `tmux_session`, `tmux_conf`, a role's `tmux` - and `tmux_conf` is read by
nothing under WezTerm; their renaming waits for the next change of a required key.

Under WezTerm a session is a workspace of the window `bash agents.sh` runs in - run outside a WezTerm window, it stops
and says so; no script starts one. A pane's role and color are lines of `<state_dir>/panes-<session>.tsv`, begun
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

## Skills shipped to every project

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

## A role run by pi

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
session, the draft check runs, and a hook's added context reaches the model - and, as Claude Code shows it, a
PostToolUse hook's exit-2 stderr (a failing draft; #170), never an exit 1's. It writes `<state_dir>/pi-sessions/
<role>.json` (making the folder) while the session runs (its pid, session, busy or idle, its last line, its context) and removes it at
the end; `role_sessions.running()` reads it beside `claude agents`, taking only a live pi process started before the
file was written, so the Board, the page, the watch and the night run see a pi role as they see any other. Nothing is
typed into a pi role's pane: a script writes a request (`close`, or a command) to `<role>.request`, one at a time, and
the extension answers it once - sent when the session is idle with an empty editor, else busy, words or stale -
and the script acts on that answer as on words in Claude Code's prompt. A clear is a close and a fresh start, by
choice: `/new` sent from the extension reaches the model as text, and a new session through the extension's
`newSession()` was measured but not taken. A running, idle role is told of each Board message or answer to it by
the watch's ring, once, in words that name the watch, never the reviewer, whatever runs either end (Messages between
roles, above). `claude update` runs only when some role is run by Claude Code.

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
record); the status line (Claude Code's alone); SendMessage, ListAgents,
Monitor, the Skill tool and the other tools outside bash, edit, write and read; and any MCP tool, which the extension
refuses as a tool it does not know. A pin older than the commit that brought `runner` refuses a config naming it.
Measured on pi 1.8.0 on macOS only; Linux and Windows are not. The guard keys `guard.sensitive_paths` and
`guard.scripts` have a plan of their own; uv's environment reaches pi's shell through the uv plan (the README's In
progress).

## Tests

    python3 -m pytest tests/

They run against a placeholder project, with stub `tmux`, `wezterm`, `claude`, `osascript` and `launchctl` first on
PATH, so no test reaches a real tmux server or WezTerm, or starts a session (`tests/conftest.py`). The pi tests run pi itself with a scripted
provider (`tests/pi/`, no model), and are skipped where `pi` is not on PATH.
