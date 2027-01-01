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

**Mishmeret's own repository** finds its checkout from the clone itself: `MISHMERET_DIR` if set, else the main clone of
the clone the hook is in (`git rev-parse --git-common-dir`), else that folder. A clone with no `.pins/` of its own is a
visitor's: for a session with no role signal its hooks step aside (TUTORIAL.md). So a role session, or a shimmed
command such as land.py or board.py, in a second clone or a `git clone` copy of Mishmeret finds no pin unless
`MISHMERET_DIR` names the set-up checkout. A project that pins Mishmeret keeps `~/work/mishmeret` or `MISHMERET_DIR`.

**A missing pin**, for every session that is not a visitor's - a role, a session with no role, a subagent - leaves
reads: the guard's hook passes Read, Grep and Glob inside the clone's own tree, and ToolSearch, and refuses every other
tool, saying why the guard was kept (the `.pins/` folder, or the role signal by name and value) and the two commands
that make the pin - the config's operator's to run. Of the reads, ToolSearch alone passes while a
`guard.sensitive_paths` entry, or anything in a folder that it lists, lies inside the clone, links followed. A Read or a
Grep of a file that has a second name (a hard link) is refused: the other name may be a closed file's, one that no list
there holds. Not read in that state: a Grep of a folder holding such a file (the guard's own Grep check compares paths
too); no refusal row is written and a role cannot send on the Board. No hook makes a pin.
A project's clone keeps the same rule, by its own shim (`mishmeret/project_shim.py`, notes/PLAN-MISSING-PIN.md),
with no visitor mode: with the checkout or the pin missing, the reads above pass and every other tool is refused. A
Glob may list names outside the clone, through a link in it or a `**/../`. The shim is the project's own copy, which a
pin's move does not change: the operator copies the lines from the shipped one. `setup_project.py`, run again, says
whether the project's copy differs, not where. A project whose shim is older than the rule, or its own, adds it by the
two steps in the block's comment.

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
| `project` | The project's name: the terminal's title, and where code or another project matches it (the `projects` keys, a sender's name) |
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
| `tmux_socket` | The name of the project's own tmux server (`tmux -L <name>`), letters, digits, `_`, `.` and `-`; absent, tmux's default server, shared with every project that names none. A new project sets it (The terminal, below) |
| `background` | `true`: the roles run in Claude Code's background sessions, with no terminal needed (Roles in the background, below); absent, `false`: each in its pane |
| `nickname` | The project as a person reads it, for a long name: the Board's and a history page's titles, the calendar's name, the alerts, the tmux window `"<nickname> (tmux)"`; absent, `project`; never empty. A config gains it in the pin move to a commit that reads it - an older pin refuses the key |
| `python` | The project's Python, relative to the root, for the roles' panes; land.py's gate and `--tests` run pytest under it, from the main clone (a named one missing is refused); with none, under the Python that started land.py |
| `drafts` | Which written files are drafts, the check run on each, its two notes and its timeout |
| `expiring` | What expires (tokens, logins, certificates), served as a calendar feed |
| `projects` | The projects this one talks to (Messages between projects, below) |
| `cpu_watch` | `{"also": ["<project>/<role>", ...]}`: this project runs the machine's one CPU watch, its changes told to its own sessions by the hook and, as notices, to the roles named of projects in `projects` (The CPU watch, below). A config gains it in the pin move to a commit that reads it - an older pin refuses the key |
| `slots` | How many busy processes the heavy jobs of this machine may run at once (Slots for heavy jobs, below), 1 or more; absent, its cores less 6, at least 1. A config gains it in the pin move to a commit that reads it - an older pin refuses the key |
| `fence` | `{"hand": ["<role>", ...], "roles": ["<role>", ...]}`: the roles whose Board writes and landings go to the hand (The hand, below), and those of them that run inside a fence (The fence, below; absent, none). A config gains it in the pin move to a commit that reads it, never before |
| `favicon` | The Board tab's icon: a PNG, by its path from the project's root; Mishmeret's own when absent. Read at the server's start, and linked as `/favicon.png?v=<its hash>` so a changed icon shows once the server restarts |
| `claude_projects` | The old name of `transcripts`, Claude Code's folder alone; read until both projects' configs move |

**A role** (`roles[]`)

| Key | What it is |
|---|---|
| `name` | The role's name, which its agent file and its session carry |
| `short`, `colour`, `page_light`, `page_dark`, `corner`, `tmux` | Its short name, its tmux pane's color (`""` when it has no pane), its corner's two colors on the page (`""` when it has no corner), and whether it has a corner and a pane |
| `runner` (optional) | `"claude"` (absent) or `"pi"` (A role run by pi, below) |
| `worktrees` (optional) | Its worktrees' paths: each, and the branch checked out there, are the role's own |
| `branches` (optional) | The beginnings of its branches' names, those its fence leaves open to it (The fence, below); absent, its own name |
| `on_call` (optional) | `{"idle": seconds, "percentile": 50-99, "morning": true, "with": "<role>"}`: started by its work, finished when idle (A role on call, below); absent, always on. `"mean"` is retired and refused |

**The guard** (`guard`, every key optional)

| Key | What it is |
|---|---|
| `trees` | Other trees whose main tree is the operator's, such as the Mishmeret checkout, whose `.pins/` no role writes into, and whose pins the operator alone removes |
| `foreign` | Other projects' repositories no role changes, in any tree: every git write there is refused to every role (a fetch, a tag, a push and a worktree too), and an in-place edit of a file it tracks; reads pass, and the list, show and get forms of branch, tag, worktree, notes, reflog, remote, config and symbolic-ref |
| `refs` | `{"refs/<ref glob>": "<role>"}`: refs only their owner moves |
| `main` | Main's branch, by name |
| `tools` | `{"<tool name glob>": ["<role>", ...]}`: a tool's owners (Every tool through the guard, below) |
| `handover` | Hand-over folders, `["~/Downloads"]` (setup_project.py's default). Every role may read there, make a new name, and re-point or remove a link (the roles hand the reviewer a file as a link to its draft), but may not overwrite, move or remove a file or folder already there, edit one in place, or write through a link onto one (notes/PLAN-DOWNLOADS.md) |
| `sensitive_paths` | `["~/.config/<project>/token.json", ...]`: files no session reads or writes, a glob allowed, a folder by its ending `/` (The project's secrets and its gated scripts, below) |
| `scripts` | `{"<path from the repository's root>": ["<role>", ...]}`: a script its roles alone run, no `..` in its path |
| `tracked_writes` | `{"generated": ["<glob from the repository's top>", ...]}`: a tracked text file is changed by the file tools alone; the globs, the files a program writes (A tracked file is changed by the file tools, below) |
| `retired_remotes` | Remotes never pushed to |
| `push_check` | The project's own push check, a path from the main clone's top: run by the push hook after its own rules, in the push's own environment, it can only add a refusal (The push hook, below) |
| `checks` | The checks whose own exit status must decide a commit |
| `homes`, `fallback_roots` | The project's corpus roots, with a fallback |
| `precommit` | The pre-commit hook's own path |

A CLOSED REPOSITORY WHOSE NAME IS NOT TO BE COMMITTED (notes/PLAN-FOREIGN-LOCAL.md) goes in a second list, on this
machine alone: `.mishmeret/config.local.json` in the main clone, or `.claude/mishmeret.local.json` where the config is
`.claude/mishmeret.json`. It holds `{"guard": {"foreign": ["~/work/<name>"]}}` and nothing else, each path from `/` or
`~`. The guard adds its entries to the config's, from any worktree of the clone, and can take none away by it. Put the
file's name in `.gitignore` before you make it (setup_project.py does). A broken file, or an entry that is the
project's own repository, stops every write by git, land.py or a file tool, naming the file: take it away with `rm`,
then write it again. An entry that is no repository here closes nothing: `board.py facts` says how many the two lists
hold and how many of them are none, never a name. A pin older than this reads no such file, and says nothing.

**The landing** (`land`)

| Key | What it is |
|---|---|
| `planned` | The role whose code landing names its plan |
| `verifier` | The role a round goes back to |
| `lane_check` | The project's lane check: a script run with ROLE, `--doc-only`, `--range`, `--because` and `--plan`, read by its exit status |
| `gate_sets`, `gate_env`, `hand_run` | The gate's test sets, each set's environment, and the test files no gate runs, each with why |
| `gate_timeout` (optional) | Seconds before a gate's or `--tests`' pytest is killed with its process group (exit 124); 1,800 when absent |
| `verdict` (optional) | A code landing needs the verifier's READY TO LAND typed on the Board (`board.py send --verdict --head`) for the branch's head, or a commit under it with only documents after it. The verifier's newest word on the change counts, whatever sha it names: a NOT YET after it takes it back. The verifier's own code landing and a main-tree code commit take the reviewer's words. On when absent; `false` turns it off |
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
`refs`, `main`, `tools`, `handover`, `sensitive_paths`, `scripts`, `tracked_writes` as it needs) - and no part. It needs the shim and its `.claude/hooks/role_guard.py`, the `PreToolUse`
hook in `.claude/settings.json`, and an agent file for each role, so that a session starts as its role (or pi's
`--role` with `pi_guard.ts`); for its protected refs, the ref hook's install. With no landing part, `git commit` and a
landing `git merge` run as git makes them - there is no `land.py`; every other rule stands: the main clone the
operator's, pushing the operator's and never a delete, the foreign repositories no role's, the stash, the checks'
status, the live tmux server. It gets no shared brief core: the core sends every role to board.py and land.py, so it
reaches only a project whose config has the board, landing, sessions and start_reads parts (`config.CORE_PARTS`;
notes/PLAN-CORE-GATE.md).

Measured on a copy of a one-agent project's record (380 commands, every one run in its main clone): as its builder,
beside an operator, 34 refused - 10 pushes, 18 writes in the main clone, 5 into another project it vendors a file into,
and a stash - so the builder works in its own worktree and the operator lands and pushes; as its operator, 7. A session
started with no role is refused what the builder is: 34.

ONE COMMAND WRITES IT (notes/PLAN-PROJECT-SETUP.md), run once from a Mishmeret checkout by the reviewer or the
operator, in their own terminal:

    python3 ~/work/mishmeret/mishmeret/setup_project.py <the main clone> --project NAME --operator ROLE \
        --role ROLE=WORKTREE[:pi] ... [--foreign PATH ...] [--protect REF_GLOB ...] [--commit SHA] \
        [--landing [--verifier ROLE]] [--sessions] [--write]

It writes the six-field config (checked by its own tree's config.py first), the shim's helper (`project_shim.py`'s
text), the hooks' shims and `link_skills.py`'s, the `PreToolUse` hook beside what `.claude/settings.json` holds (its
`"timeout"` the guard's deadline and 3 s, 15, and `"onFailure": "block"` in the command's entry - so a hook that
cannot answer blocks the call, where without it Claude Code runs it (notes/PLAN-M2-2-FAIL-CLOSED.md); a project's own
role_guard entry with a shorter timeout, or without that key in its command's entry, or for some tools alone, is said,
kept, and so is `"disableAllHooks": true` in that file, which turns the guard off), the
shipped skills' line in `.gitignore` (Skills shipped to every project, below) and one for `__pycache__/`, where the
project has none (the hooks' bytecode, which a role's `git add -A` would commit), and an agent file for each Claude Code
role, naming the start line it prints (the link step first); without `--write` it says what it would. The key's
cost: a fault in `.claude/mishmeret_shim.py` or `.claude/hooks/role_guard.py` - conflict markers a stopped rebase
leaves - blocks every tool in that tree, Edit and `git rebase --abort` included, each call shown blocked with the
hook's error; the reviewer mends it from a terminal. With
`--sessions` (notes/PLAN-NORM-FIX.md) the config gains the sessions part agents.sh reads - its tmux session and
the tmux server of its own (`tmux_socket`, where the pin knows the key) both the project's name, its launchd prefix
`com.<that name>` - and each role a tmux pane (no Board corner), the state folder
`.night/` its `.gitignore` line, and the root gains `agents.sh` and `agents-morning.sh`, which run the pin's through
the shim's `--sh`. They are written only where they can run: the pin has them, the config the project keeps has the
sessions part the pin reads, and its shim is `project_shim.py`'s - else the reason is said; for a kept config with
no sessions part, the part to paste is printed, and for a role with `"tmux": false` its keys (`tmux` true and a
colour: a tmux role without one is a config the pin refuses, and every hook fails closed on it). A name that gives
`com.mishmeret`, Mishmeret's own watch's label, `default`, or no letters at all, is refused. Without
`--landing` no Board part is written, and the watch (`agents.sh --watch`) needs one, which it says.

With `--landing` (notes/PLAN-README-PROJECT.md) the project is more than the guard: the config gains the Board's part
(its folder beside the main clone, its port from the project's name) and the landing's (`--verifier`, else the operator,
gives the READY TO LAND; the gate is `tests/`, run by `.venv/bin/python`, which land.py says to make where it is
missing; the operator is `planned`, so another role's landing needs no plan; the first other role, one with "builder" in
its name before any, has the kind builder). Written with them: the shims of land.py, board.py and board_server.py, each
only where git tracks none in any folder; the Board's hook at its five events; and a starter `.claude/lane_check.py`,
which passes every file for every role until the project writes its lanes, but under `--doc-only`, land.py's for notes,
`.md` files alone. A config that has both parts gets these files
without the option; for a kept config that lacks one, the fields and each role's keys to paste are printed. A kept config
changed since its last commit is in the printed `git add`.

Every path under the home folder is written `~/...`. It
never replaces a project's file - a second run writes nothing, and one that differs is kept and said - and runs no
git: it prints git's steps, each a command, in order - the pin (when absent), the files' add, their commit, each
worktree, the ref hook's install (after the pin and the commit: the hook fails closed; it installs the push hook too, and
without `--protect` neither is), each role's start. Where git ignores any of the files, as in a project that ignores
`.claude/`, it says before the steps that no worktree would have the guard, and which line to take out. A pi role
(`:pi`) gets an agent file too, which its start line appends to pi's system prompt; that line, printed by
`pi_start.py` (the one agents.sh runs), runs pi with the pin's `pi_guard.ts`. Its costs: each project keeps its own
copy of the shim's helper, which a later run does not replace; a pi role is guarded only when started by its line - a
bare `pi` runs no hook; settings.json is written back in json's own form (its spacing, and any non-ASCII as `\uXXXX`);
a relative path is taken from the folder the command runs in; the agent file names no tools and no model. Where the
role's brief is there, or its template is written in the same run, the agent file's `initialPrompt` sends the role to
it; otherwise the setup prints that line, to add once the brief is written, since a role with none sits idle at its
start until someone types. With no Board part, a refusal sends a role to ask its owner, never to send a Board REQUEST.

## Every tool through the guard

The hook's matcher is `*` (notes/PLAN-EVERY-TOOL.md), so every Claude Code tool call comes to the guard. Monitor's
command is judged as Bash's. A tool the config's OPTIONAL `guard.tools` names (`{"<tool name glob>": ["<role>", ...]}`,
or `["*"]`, every role of the config) is its owners' alone; a subagent, or a session with no role, is no owner. A tool
that only reads, asks, talks or keeps the session's own tasks (`role_guard.PASSES`) runs. Any other is refused until it
is placed - an MCP tool too, since an account's connectors reach every session - as pi's extension refuses a tool it
does not know. `role_guard.py --tools` names each tool a role's agent file grants that the guard would refuse, and
exits 1 when there is one: a pin bump runs it (`mishmeret-push-and-pin`). A call that the guard cannot read, its input
empty, cut short or nested too deep, is refused.

A COMMAND BEHIND `uv run` is judged as it is bare, in the folder uv goes to (notes/PLAN-UV-SUPPORT.md): `uv run git
push` is git's push, `uv run pytest | tail` a piped check, `uv run tools/x.py` that script. uv's options are read by
name (`role_guard.UV_ARG`, `UV_FLAG`: uv 0.13.13's); one that neither names is read with a value and without, and either
reading can refuse the command. Not read: `uvx` and `uv tool run`. The guard does not refuse `uv sync`, nor a package
from outside the lock file (Board #204 A). WHERE WORKTREES SHARE ONE ENVIRONMENT by a link, a project puts TWO settings
in its settings.json `env`, never the first alone: `"UV_PROJECT_ENVIRONMENT": "<the link>"`, so that uv makes no second
environment, and `"UV_NO_SYNC": "1"`, or each `uv run` in a worktree changes the packages that every role uses. A `uv
sync` or a `pip install` typed in a worktree still does.

A command's words are read as the shell gives them (notes/PLAN-WRAPPER-HOLE.md). The mask a rule reads keeps quotes
around blanks, and gives back a quoted or escaped word standing in command text - a name it reads (git, tmux, every
wrapper and runner, and the programs that the rules on files know, `role_guard.FILE_NAMES`; `g"it"`, `\nohup`,
`".claude/check.py"`, `"$V/bin/rg"`; not one that a variable, a brace list or a program's output gives:
notes/PLAN-PROGRAM-NAMES.md), an assignment, an option with its value, `$'...'` decoded - so `env "X=1" git push` is
git's push (`role_guard.PREFIX_READERS` names each pattern that reads a wrapper's words this way, the script a command
runs among them: `nohup bash push.sh` is read as `bash push.sh`, a sourced file and a shell fed a heredoc or a pipe
behind a wrapper as bare ones; `role_guard.PREFIX_NOT_READ` names each that does not, with why - a statement's start,
and a cd, which reads MOVE_PREFIX, bash's own rule: behind `time` first and bare, assignments, redirections,
`command` or `builtin` it moves the shell and every reader takes it as a plain cd; behind `env`, `nohup`, `\time` or
the rest it moves nothing; notes/PLAN-SCRIPT-BEHIND-WRAPPER.md, notes/PLAN-SCRIPT-AND-CD.md). The script a command runs
is one pattern, `role_guard.SCRIPT`, its word the guard's shell word (a quoted path is read), matched at each
statement's start too (`scripts_run`); a sourced one is read as a library (`_called`, the command as what runs). The
word reader
reads env's split string (`-S`) as a command, env's `-C`, sudo's `-D` and uv's `--directory` or `UV_WORKING_DIR` as a cd
for the command after them, a role variable a statement sets, and board.py's and land.py's calls. land.py's land and
commit are refused in the project's trees while the command sets a `MISHMERET_<FIELD>` the config reads (its Board's
folder among them), or
`MISHMERET_CONFIG` naming another file than the tree's own config: land.py would read its verdict and take its hold
there. A variable the command sets reaches a `bash -c`, `eval` or script it runs. A quoted assignment where the
shell runs a command of that name (`"X=1" git push`) is refused too: the mask reads a word's shape, not its place.

An in-place shell edit - sed or gsed with -i, -I or --in-place, perl or ruby with -i, gawk with `-i inplace` - of a file
git tracks in a guarded tree is refused to every role, the operator too: such a file is changed through the Edit tool,
which the guard and the file's own checks see. So is an interpreter's inline write (notes/PLAN-A12-GAPS.md): python,
perl, ruby or node fed `-c`/`-e` or a heredoc, whose text opens such a file for writing - `open(p, 'w')` and its
modes, `Path(p).write_text`, perl's `open` with `>`, ruby's `File.write`, node's `writeFileSync` - with `p` a literal
or a name bound once to one; Python's `p` read whole, too, from each value a name is given and an f-string, `+`, `/`
or `os.path.join` of such (rule reach 1b's reader, every project's) - a name also stored by a loop, `+=` or an
unpacking never whole (a function's parameter is its own). A scratch file, or one git does not track, is not
refused; a name the guard cannot read whole (xargs, a `while read` loop, `$(...)`) is judged by the folder its
readable start names, and `bash -c "..."`'s argument is read as a command. A command's words are shell words: a
subshell's `)` or a backquote ends them, and a quoted script runs over its newlines to the file after it. Not read: a
whole-file write (a redirect, tee, cp, `cat >`), find's -exec, a script file's own write, a path built from what it
cannot read (a loop's name, `sys.argv`), a name perl, ruby or node binds twice; a subshell's `(cd DIR; sed -i ...)`
is judged by the folder before it. A file is judged as git tracks it at the moment the command is judged.

A TRACKED FILE IS CHANGED BY THE FILE TOOLS where the config lists `guard.tracked_writes` (notes/PLAN-TRACKED-WRITES.md;
absent, the guard judges as above). Then a whole-file write of a text file git tracks in a guarded tree - a redirect,
tee, cp, install, rsync, truncate, `dd of=`, `curl -o`, `wget -O` - is refused [tracked-write], and so is inline
Python whose write path has a readable start in a guarded tree: an f-string, `+`, `/`, `%` or `os.path.join` read up
to its first part the guard cannot read (`p = f"notes/BRIEF-{f}.md"` in a loop is judged by `notes/`). Let
through: a file git takes as binary (`git ls-files --eol` reads `i/-text`; the file tools cannot write an image), a
new or untracked file, scratch, a Python path with no readable start (`sys.argv[N]`, `os.environ[...]`, a call's
value), and a file under one of the part's `generated` globs (paths from the repository's top, `*` within one
folder), which any writer may change, an in-place edit too: the files a program writes on purpose (a mutation file,
a script's kept output). Not read: a script file's own write;
`open(sys.argv[1], "w")` given a tracked file passes (none on the record). NOR ARE THESE WRITERS, which pass in a role's
own worktree: mv, ln, ditto, patch, `git apply`, `git checkout <commit> -- FILE`, tar -x, unzip, `sort -o`, split,
ex and vim, awk's own `>`, the redirect `<>`, and rm (probed 2026-12-23; the audit's M2-7). There the rule keeps a
habit, and the diff and the verifier see what it misses; no reader is built for them. The first project does not
list it: its evidence files are written by programs on purpose. Python's paths read whole are the one write reader's
(`write_targets`), so in every project, the part listed or not, the in-place rule, [handover] and [pin] judge them:
a Python write by any value its name is given into a tracked file, a hand-over folder's file or a pin is refused. A
readable start is judged by its folder under the part alone.

A pin is the code every hook runs, so a command is judged by the paths it writes, as the file tools are ([pin]). The
pins are those in the `.pins/` of the config's `guard.trees`, and the `.pins/` the guard itself runs from. A command
that writes into a pin - a redirect, tee, cp, an in-place edit, an interpreter's write, a name removed inside it - is
refused to every role, the operator too. A command that removes or moves a pin, `.pins/` or a folder holding it (rm,
rmdir, unlink, mv, find -delete, `git worktree remove|move`) is the operator's alone, where `guard.trees` holds the
checkout - its prune of old pins; under a config that holds it foreign or not at all, no role's; and the pin the guard
runs from is no role's, since with it gone every hook fails closed and its undo is refused too. A name the guard cannot
read whole there (xargs, a variable) is refused to every role, but for the operator's own prune: a name removed in a
`.pins/` its `guard.trees` hold (`rm -rf .pins/$p`, `ls | xargs rm -rf` in it) - which may be the pin the guard runs
from, unread. Not read: a pin removed from inside an interpreter (`shutil.rmtree`) or by a script.

Its costs: a project moves its matcher to `*` in its own settings, and brings `guard.tools` in the commit that moves its
pin - under the old matcher the guard sees Bash and the file tools alone, as before; under `*` with no `guard.tools`,
every MCP call is refused (the first project's 617 of 30,656 calls on the record). Every other call pays the hook's
start, about 33 ms for a Read (47 ms for Monitor's command), measured on the prototype. A tool Claude Code adds is
refused until a Mishmeret commit places it, or the project's `guard.tools` names it.

## The project's secrets and its gated scripts

Two OPTIONAL guard keys (notes/PLAN-GUARD-KEYS.md) let a project swap an MCP server for a small script of its own,
which runs alike under Claude Code and pi, without handing its token to a model.

`guard.sensitive_paths` lists files no session reads or writes - a role, a subagent, a session with no role, the
operator too - refused as [sensitive]. The file tools, and pi's `read`, are refused one; Grep a folder holding one (it
reads content); Glob a pattern naming one (it lists names). A command is refused when its text names one anywhere - an
interpreter's inline code, and a mention in a commit message too - as `~`, `$HOME`, `${HOME}` or the absolute path,
quoted or not (`"$HOME"/.claude.json` is one word), a glob word that matches one, or a name read against the folder the
command runs in; inside `( )` and `$( )` alike. A mention's refusal says its way round: the text written with the Write
tool and passed as a file (`git commit -F`, `board.py send --text-file`). A name is matched by the file
(`st_dev` and `st_ino`, links followed: this Mac's volume ignores case, so `~/.CLAUDE.JSON` is the file), and one that
does not exist by its name, case-folded; measured on macOS alone. A folder holding one is refused only to a program that
reads what is under it - `grep -r`, `rg`, `cp -R`, `rsync -r`, `tar`, `zip -r`, `ditto`, `find` with `-exec` or piped into
`xargs` (a redirect or other stages between them too); `ls` and a bare `find` list names and pass. To search or copy a
clone that holds one: `git -C <the clone> grep`, `git clone`. Where `~/.claude.json` is listed, `claude mcp get` and
`claude mcp add` with a header are the operator's: `get` printed a server's headers whole on Claude Code 2.1.345 and
redacted on 2.1.346, and stays refused for a version that prints them. The project's own tool reads the file in its own
process, which the guard does not see, as intended; the reviewer's terminal writes it.

AN ENTRY THAT ENDS IN `/` IS A FOLDER, `~/.config/<project>/`: every path under it is closed, there or not, a new file
and a deeper folder too, and a write, a move or a removal of it. `ls` of it passes. It takes the place of the globs
`<folder>/*` and `<folder>/.*`, which match only the files that are there. A pin older than this reads such an entry as
the folder alone and leaves its files open: the entry goes in with the pin's move, never before, and comes out with it
(notes/PLAN-SECRETS.md, which says what is still not read). Every call walks the folder, so list one of secrets, not a
large one that holds some.

`guard.scripts` gives a script, by its path from the repository's root, to the roles that may run it; any other
session, a subagent and one with no role among them, is refused as [script]. Read: python, bash or `uv run` with its
path, `./` or an absolute path, from the main clone or a worktree, and `python -m` or `uv run -m` with its dotted name,
inside `( )`, `$( )` or backquotes too; a link to it is the script. Reading the script passes.

THE BOUNDARY IS A PROJECT'S; THE FILE IS THE MACHINE'S. Each project's guard keeps its own list, the list of each
project that its `projects` names, and the runners' own logins (pi's, and Claude Code's
`~/.claude/.credentials.json`), listed or not. A project that names no other keeps none of theirs. While a neighbor's
config is gone or cannot be read, its list is that of the last commit there that reads: what it has listed since is
open here until the file is mended, so a config is moved in two steps, the new place first, the old one taken away once
its neighbors name the new. With no such commit every command and file tool is refused, as [sensitive-unread]; a
message still goes. A neighbor's `~/.claude.json` is not taken over (Board #216).

NOT READ: a name the guard cannot read whole (a variable set elsewhere), a path built in code (`Path.home() / ...`), a
relative link by another name, a copy of the script, an import of it, `runpy`, a script that runs it. A name that the
shell puts together is read where it is by a backslash, a brace list or a glob (`k\ey`, `{a,key}`, `k*`), and not by
`$'...'`, a sequence (`{a..c}`), a brace list with a glob in it, a glob beside a backslash, a changed variable
(`${HOME%/}`) or a substitution. Nor is a listed folder given whole to a program not named above (`7z a`, `diff -r`), a
name that one program lists and another reads (`ls | while read f; do cat $f; done`), or the folder above it moved. It
stops a mistaken read, not a determined one: every session runs as one user (Limits, in the README).

A TOOL THAT CARRIES A FILE IS ASKED TOO: Artifact, and each tool that `guard.tools` grants, is refused as [sensitive]
when a string of its input is a listed file, or a path in a listed folder. Not seen: a listed folder by itself, a folder
that holds a listed file, an address (`file:`), a path inside a longer text, a glob or a variable, and what a file sent
holds.

## A check's own status, and each refusal counted

A check piped into `tail` shows `tail`'s exit status, so a failure reads as a pass; the guard refuses it, and was the
first project's most frequent refusal (notes/PLAN-CHECK-WRAPPER.md). The wrapper keeps the end of the output and the
check's own status in one step, through the project's shim:

    python3 <root>/.claude/check.py [LOG] [-n N] -- pytest -q tests/

It runs the command with its output and errors to LOG (a new temporary file when none is named), prints LOG's last N
lines (20), `rc=<its status>` and LOG's path, and exits with that status. No shell runs the command: a pipeline or a
redirect is `-- bash -c '...'`. A signal reads 128 + its number; a program not found 127, one the OS cannot start 126.
`land.py`'s gate and `commit --tests` run pytest through the same function, with a time limit (`land.gate_timeout`;
past it the process group is killed and the status is 124 - a kill macOS refuses with EPERM while the group exits is
taken as done) and a plugin of Mishmeret's own (`mishmeret/pytest_record/`) that records each test's outcome.
`--tests` must pass a test in that record; a run that writes none is refused (`--version`, `--help`). Given more than
once, every `--tests` is run, all in one pytest run; `none`, an option (`-k` would narrow them all) or an unclosed
quote beside a second is refused, exit 2, before anything is staged. A code landing
runs the branch's gate on a copy of the worktree taken whole, what git ignores with it, so an edit made there meanwhile
is not tested (a commit made there still refuses the merge; notes/PLAN-182.md); and
main's gate beside it, in parallel on a clone of main's tip (after it when the machine is under pressure: low resource
mode, or macOS's memory level over 1; the landing says which way, and why), and refuses a branch that passes fewer
tests than main or skips, xfails, deselects or no longer collects one that passed there (a test removed or renamed
included), unless `--because-tests` carries the reviewer's words: a word for a path, `--because`, is none for a test
(notes/PLAN-LAND-WORDS.md). The commit carries each word in a line of its own, and a landing judges each commit under
those that it carries. land.py gives the word for the tests to the project's lane check in `MISHMERET_BECAUSE_TESTS`,
always set, empty with no word; a project whose check refuses a weakened suite and does not read it needs both options
for one. Before the hold, it collects the landing set without
running it (`--collect-only`) at the branch's head, at its merge base with main, and - when the base collects a test
the head does not - at main's tip, and refuses a test collected at both the base and the tip that the head no longer
collects or deselects, on the same words; a collection that fails decides nothing, the gates do
(notes/PLAN-NAMES-CHECK.md). On a Mac, a code landing outside a fence makes its copies in
`~/Library/Caches/mishmeret-land/`, one folder for each landing, taken away at its end; inside a fence, and on another
system, in the temp folder. A landing that is stopped in its last gate has no time to take a big clone's copy away, and
macOS does not clear that place by age: the next landing of any project names what lies there ("also in ...: <folder>,
of <date>: a landing that was stopped, unless one is running") and leaves it, for you to delete once no landing runs
(notes/PLAN-GATE-PLACE.md). A LOG that cannot be written is said, nothing runs, exit 2. The guard reads `check.py
... -- <check>` as that check; every other rule reads the command after check.py's `--` as it reads one after `nohup` (`role_guard.RUNNERS`, the one
list of Mishmeret's scripts that run `-- COMMAND`: `check.py -- git push origin main` is refused as the push is), and
its LOG as a file the command writes (notes/PLAN-CHECK-WRAPPER-HOLE.md). Its piped-check and check-status
refusals print the refused command up to the check as written (a `cd`, a variable), then the check as the wrapper's
line - naming the project's shim where it has one (`.mishmeret/check.py`, else `.claude/check.py`), else the `check.py`
beside the guard itself. Where that line would
not parse (`bash -n`: the check inside a `for`, an `if` or a `( )`), the refusal names the check alone as the wrapper's
line, to be put where the check stands (a known limit: a retry loop's `while`, `until` or `{` before the check parses
as a word after `--`, so the line taught runs a program of that name and fails, exit 127 - 9 of the first project's
5,205 taught lines, loud, never a pass). The rule the piped-check refusal teaches is tied to how a result is used, not
to whether a command is a check: when you act on a command's result, write its output to a file, read its own status,
then read the file (with tail, head or grep, as much as you need); a read whose status you don't act on may pipe. The
guard itself still refuses only a check or a script so piped.

What a call writes is read twice, from one gatherer (`role_guard.checked_texts`): the lines an Edit or a Write adds
to a .md or .txt, a command naming board.py or git commit or tag (or writing a .md or .txt), and each message file it
names. The time check refuses a time of today later than the clock, or a minute left as x ([time-ahead], [time-x]).
The id check refuses a `#N` ahead of its Board's record by 1 to 20, on a Board past 200 messages ([id-ahead];
notes/PLAN-ID-AHEAD.md): a message on this project's Board, or on another project's when that project's name stands
just before it (`Girsa #N`, `Girsa's #N`, `Girsa: #N`, `Girsa Board #N`; not a path's part, not a role's name), an
item after `Board`, `item`, `decision` or `question`. It reads each Board a checked `#N` names once a call - about
0.07 s for a 16 MB record. Not caught: a number behind the record, one more than 20 ahead, one on another project's
Board written with a role's name alone or with its project's name further back. A command that searches for a number
and names board.py is judged as a write: the search goes in a call of its own. A message cited as `Board #N` is read
as an item: against today's Boards the first project's records hold 4 such old texts and Mishmeret's 1 (#495, the
first project's message), the way around `#N` alone.

Every refusal's text names its rule as a tag, `refused by the role guard [<tag>]: ...`, never renamed once written.
Where the config has the Board part, each refusal is a row of the Board's record - its time, the role (none for a
session with no role), the tag and the session's id, never a word of the command - and the page shows each role's
count in its corner's head, "3 refused today", the week's and its most frequent rule on hover. A project with no Board
keeps no record. A fault writing the row is said and the refusal stands. The guard judges in a forked child in its
own process group (`role_guard._judged_within`): past `role_guard.DEADLINE` (12 s, under the hook's 15) the group is
killed and the call refused [too-long], its own fault [guard-fault], each a row like any rule's (notes/PLAN-GUARD-
TIMEOUT.md); never a refusal without words - the child's own group call refused under load is passed over (the
parent's makes the group), and a SystemExit or KeyboardInterrupt in the judging is a [guard-fault] too
(notes/PLAN-GUARD-CHILD-FAULT.md). So is a git that cannot be started, or that leaves one of the guard's questions
unanswered for 10 s - whose repository a folder is, its refs, its worktrees and their branches, whether a file is
tracked: the call is refused, not judged as if git had said no (notes/PLAN-GIT-UNANSWERED.md,
notes/PLAN-GUARD-LOWS.md). The first Bash rule, [heredoc-write], refuses cat or tee copying a heredoc's or a
here-string's own text into a file, naming the Write tool for a new path and Edit for one that exists. Its costs:
the shim is written by `setup_project.py` at a pin that has `check.py`, and a project with its own shims may add it
at its pin bump (until
then the refusal names the pin's own `check.py`); a refusal's write reads the whole record under its lock, about 40-50
ms a refusal on the first project's (11 MB), measured; a call let
through pays nothing. A way around the guard is let through, so it is never counted: only a sweep of what passed
(notes/check-wrapper/roles.py) sees one. Windows is unmeasured (a signal's status has no equivalent there).

EACH MISS A ROW (notes/PLAN-MISS-ROWS.md; rule reach 7, Board #95 A): a rule nothing enforces is missed and caught,
and the catch is a row beside the refusal rows - `board.py miss --role WRITER [--of ROLE] [--reviewers] [--at WHEN]
--rule NAME --text-file F`. The writer is the session's own role (`miss` is in AS_ROLE, and the guard's [land-role]
reads it as it reads `send` and `ask`); `--of` the role that missed, a role or its second session `ROLE-<n>`, the
writer by default; the row's `by` is "self" when they are one, the writer's role when not, "reviewer" with
`--reviewers` (the operator's alone, for the reviewer's catches). `--at` is the miss's moment, required when writing
of another: a commit by its author date, a Board message `#N` of this project's Board, or an ISO time with its
offset; a role writing of itself without it gets the row's own time. `--rule` is read from the files at each call:
LESSONS.md's names, the review skill's R-ids, `BRIEF <HEAD>` of the missing role's brief and of the shared core's
parts it is handed back, read from the pin's own mishmeret/briefs/ (`config.core_parts`, which `board_hook.py --core`
uses too; a line's or a bullet's run of capitals ending in `:`, a parenthesized source allowed - sections, not rules)
and `none`; a name off the list is
refused with the nearest. The corner's head says "3 refused, 1 missed today" (the refused line's look; the 7 days',
the catchers and the rule missed most on hover), and wraps where it would be cut. `board.py misses [--days N]` counts
the rows by rule, role, model and catcher and joins each to the session of its role that spans its moment
(role_usage's readers keep each session's calls and compactions by time): its model then and its compactions before;
none spanning it, "session unknown"; two, "ambiguous". A self-reported row is said so: a session that misses more may
notice less. An escape's record stays notes/reviews/ESCAPES.md; its miss row is the count.

LIVE VALUES READ, NOT KEPT (notes/PLAN-LIVE-FACTS.md; rule reach 2, Board #95 A): a value that moves without a state
file knowing - a pin moved in another tree, a head moved by a landing, a pid changed at a restart - is read when it is
said, never copied from a state (#980: a pin told from a state was stale). `board.py facts [--json]` reads, for this
checkout and each project beside it whose config names a `mishmeret_commit` (grouped by git dir; the folder is the one
holding the checkout this board.py belongs to, `config.main_clone`), each tree's pin, main and origin/main (the last
fetch's), the Board's pid on its `board_port` (by lsof: "not running", or "pid unknown" where lsof cannot run) and how
many repositories its two `guard.foreign` lists close.
`size_report.live_values(line)` is the one pattern of a value stated as now: `pin`, `pins`, `pinned`, `own pin` with a
commit, unless the pin word stands right after "(" or "-" or after "since the"; `origin main` with one; `head is/at`
and `main is/at` with one; `pid N`, unless "stopped" follows. Parentheses pass nothing else: "(pid 21466)" and "(main
is f273d05)" are found. Nothing in a URL; no port (a setting with a home). The size report lists each
state line holding one in a LIVE VALUE line, never a failure of `--check`. Mishmeret's own lane check calls it on
each added line of a state file and refuses the commit (Board #114 A): "LIVE VALUE in <file>, line N: <the values> -
the value goes in the log with its time; the state names the read: board.py facts". A size_report.py that cannot be
loaded fails the check too.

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
the guard's own rule: main's branch may move forward for any role as a landing - a fast-forward to exactly the sha
`land.py` names in `MISHMERET_LANDING` on its one merge, a variable the guard refuses a command's words to set (by
`=` or `+=`; a script, `printf -v` or `read` is not read: the README's Limits) - and
forward otherwise, back, be deleted or made a link only by the operator; a `guard.refs` ref and a replacement are their owner's alone. A role's branch stays the guard's. The
role is the session's (`MISHMERET_ROLE`, else `CLAUDE_CODE_AGENT`); with none - a session with no role, or the reviewer's own terminal - a
protected move is refused and the refusal names the reviewer's own form, `! MISHMERET_ROLE=<owner>
CLAUDE_CODE_AGENT=<owner> git ...`, which works in any pane or terminal (a `!` line's role, measured both ways). A copy of the main clone has its own refs, and is
left alone. Main's branch is named in the config (`guard.main`) so that a detached or mid-rebase main clone does not
leave it no one's; where it is set, `land.py` refuses a landing while the main clone holds another branch, so a wrong
name is met at the next landing.

Installed by the operator, once per clone, in the main clone, through the project's shim:
`python3 .claude/hooks/ref_hook.py --install`. It writes `.git/hooks/reference-transaction`, which the worktrees share,
naming the shim, the Python and the Mishmeret checkout by path and taking PATH and HOME as they were at the install -
the command's own environment (another config, another Python, git's exec path, a field's override) does not reach it.
It replaces its own older hook and refuses another's, and refuses when `core.hooksPath` is set. It also measures
whether this machine's git runs the hook for `git symbolic-ref`, on a scratch repository with a recording hook, and
says so when it does not: main's branch made a link then passes the hook, and the role guard alone refuses it by its
words. Which git version first runs it is not measured, so no version is named. The order matters: the
pin bump that brings the hook lands first, then the install; before the pin ever moves back to a commit without it,
the hook is removed - else every commit in every tree is refused, the pin's own revert too. A hook installed before the
role's two names (notes/PLAN-GUARD-ONLY.md) passes `CLAUDE_CODE_AGENT` alone and still works; the install run again at
the bump that brings them writes the text that passes both. One installed before the landing token passes no
`MISHMERET_HOOK_VERSION`: it lets any role's fast-forward of main pass, as before, with a note at each to install it
again. The hook fails closed: a
missing shim, a missing pin or its own fault refuses every transaction naming a ref under `refs/`. The reviewer's way
out is their own terminal's `git -c core.hooksPath=/dev/null ...`.

What would switch it off is the guard's to refuse, in a guarded repository, to every role, the operator too:
`core.hooksPath`, `include.`, `includeIf.` and `hook.` set by `-c` or `--config-env` on git's line, and a
`GIT_CONFIG...=`, `HOME=` or `XDG_CONFIG_HOME=` (another config file) where it reaches git - but for a read, `clone`
and `init`.

Its costs, measured (notes/PLAN-REF-HOOK.md): a forward move of main that skips `land.py` is let through (the main tree's
rule refuses its words), and leaves the main clone holding the reverse diff staged; a tag made on origin outside the
shared repository fails a non-owner's plain `git fetch` (git would make it there) - `--no-tags` fetches the rest; an
operator's subagent carries the operator's variable, so has the operator's rights here; a script that detaches the
main clone leaves main's branch the one `guard.main` names, and `land.py` refuses every landing till the main clone
holds it again; a script that runs git with
its hooks off, or a shell write into the main clone's `.git/`, is read by neither. Git spends about 0.1 s a commit on a
hook, most of it starting `/bin/sh` for each state of each transaction. Measured with git 2.56.1 on macOS; git before
2.28 runs no such hook, and Linux, Windows and the reftable format are unmeasured.

### The push hook

The same install writes `.git/hooks/pre-push` (notes/PLAN-PUSH-HOOK.md), by the same shim and the same environment
rules, and reads both files before writing either: a pre-push hook not its own refuses the install, and neither is
written (git runs one pre-push file; a project's own push check goes in `guard.push_check`). Git runs it for every
push of the repository, from the main clone or a worktree, however the push was started: a script, git's dashed
`git-push`, `git subtree push`, a dry run. It hands the hook the remote and its URL and a line per ref, and
`ref_hook.py pre-push` judges them, in a guarded repository:
- a push by any role but the operator, or by a session with no role, is refused, as the guard's [push] refuses it;
- a push to a URL of a `guard.retired_remotes` remote (`git remote get-url --all`, and `--push`, compared exactly);
- for the operator, a deletion of a ref the remote has, a tag the remote has moved, and a branch moved but forward.
  `--force` never reaches the hook - a forced push and a plain one hand it the same line - so a move is judged by
  ancestry, the ref hook's own test; a remote sha the clone does not have cannot be judged, and is refused with
  "fetch, then push again";
- then the project's own check, if `guard.push_check` names one: a path from the main clone's top. Missing or not
  executable, the judgment refuses. Else, only once Mishmeret's rules have passed, the hook's shell runs it with the
  hook's two arguments and git's lines on its input, in the push's own environment - a variable set on the push's line
  (a project's word for the push), its PATH and HOME, git's variables - while Mishmeret's rules keep their clean room
  (notes/PLAN-PUSH-CHECK-ENV.md, the reviewer's Board #145 A). Its words reach the person as it writes them, on a
  pass too; its exit is the hook's, a non-zero one with a line naming it. It can only add a refusal, so what a line
  sets for it opens nothing Mishmeret's rules refuse.
The hook fails closed, as the ref hook does. Both hooks' shells run as `sh -p`: bash, macOS's /bin/sh, imports a
function the command exports (`BASH_FUNC_<name>%%`), which could stand in for one of their commands; privileged mode
imports none, and a /bin/sh without `-p` fails to start, so the hook refuses. A `!` line typed in a role's pane
carried that role in one pane and none
in another (both measured on 2026-12-21), so a refused push names a way out that works in any pane or the reviewer's
own terminal, as the operator: `! MISHMERET_ROLE=<operator> CLAUDE_CODE_AGENT=<operator> git push ...`, which keeps
the line rules. What they refuse, a deletion or a force, goes only as `! git push --no-verify ...` - the guard never
reads a `!` line. The guard refuses `git push --no-verify` and a prefix
git takes for it, and a `hook.` key on git's line (git documents `hook.<event>.enabled=false` as switching a hook
off), to every role. Its limits are the README's.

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
words in its editor at its end hold it, words sent within it start a turn.

One close per pane (notes/PLAN-SECOND-CLOSE.md): the Stop hook writes `<state_dir>/closing/<pane>` - the session and
a fresh token, whole - and hands the close its token. The close reads the file each second of its pause and once
before `/clear`, and stands down, said in next.log, when the file holds another close's token (the session said its
closing sentence again) or is gone: `board_hook.py` removes it at a prompt of that session (a ring, words sent) and at
any start in that pane. A ring inside the pause therefore stands the close down, and the session's next closing
sentence starts a fresh one. The close never removes the file; a file left behind is the next close's to replace. The
state folder is inside the project's tree and git-ignored (`.night` here). The closing message is also kept whole in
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
Finished sessions list keeps each end without the sentence, marked. How long each finished session ran, and which of
its day it was, are read once from the transcripts and kept in `<board_dir>/session_facts.json`: delete the file and
restart the server to have them read again. Whether a role has started since its last finish
is read from the start rows. A session that said nothing (the one `/clear` leaves between a finish and its `/exit`) is
left out.

Its costs: two hook runs a session. A project's settings that do not name the two events write no rows, and a
finished session's summary then stays on its corner for good - a later session writes no start row either - so the pin
bump that brings this code adds the two events to the project's `.claude/settings.json` in the same commit as the pin.
Measured on Claude Code 2.1.332 (macOS): every end but a killed process runs the hook - `/exit` and Ctrl-C, `/clear`, a closed pane, SIGTERM and SIGHUP. A pi role's
sessions are recorded the same way: its extension runs the project's hooks (A role run by pi, below), the start row
carries `runner` ("pi 1.8.0"), and the end is judged on the last message pi hands the hook.

At a start whose source is `compact` (Claude Code's SessionStart; pi's `session_compact`, which pi_guard.ts runs as
SessionStart and steers in before the next model call, `triggerTurn` unset), `board_hook.py` hands a role's own session
its brief: `start_reading_report.brief_of` finds it by the config's `start_reads.briefs` (the one file named the role
or ending `-<role>`), and `handed_back` gives it whole when it and its heading fit the runner's cap
(`BRIEF_CAPS`: Claude Code 9,500 characters, measured whole to 10,000 and cut from 10,001 by
notes/brief-hook/measure_cut.py; pi none), else the lines before its owner's mark
(`<!-- the part handed back after a compaction ends here -->`) or its first whole lines, under "Your brief's first
part, <path>, lines 1-N of M ...; read the rest of it now". None at startup, resume or clear, nor for a subagent; a
line when no one brief is found. `start_reading_report.py`'s report names each brief over Claude Code's cap with no
mark that fits (notes/PLAN-BRIEF-HOOK.md).

THE SHARED BRIEF CORE (notes/PLAN-BRIEF-CORE.md). A role's kinds are `config.kinds`: the operator, `land.verifier` and
`land.planned` name theirs (one role may be two: operator and verifier), a role none names may carry `"kind"`, one of
`config.KINDS`, and a `kind` on a keyed role is refused. `link_skills.py` links the pin's `mishmeret/briefs/*.md` and
`LESSONS.md` into `.claude/briefs/` (git-ignored) only where the pin has `core.md` and the config has the parts the
core needs - board, landing, sessions and start_reads (`config.CORE_PARTS`, read by `config.lacking`; notes/PLAN-CORE-
GATE.md); the links there are its own, and it removes them when the pin has none or the config lacks a part, naming
the parts. Where a part is lacking, every reader below takes no core, as with a pin that ships none.
`board_hook.py --core` hands back, at a compaction, the core and each of the role's kinds' sections, each under its own
heading and fitted like the brief within one cap, a section that cannot fit named to be read, a kind the pin ships no
section for said ("none at this pin"); where the config lacks a part, one line naming the parts lacking, said before
the report is imported. `--brief` hands back the brief alone. Both branch before `board.py` is imported, so they run in
a project with no Board part. `setup_project.py` writes the config's `start_reads` (`notes/BRIEF-*.md`) - or, for a
kept config without it, prints it to paste - and with it, only where the pin's board_hook.py knows the two modes (an
older one reads no argument, and each entry would run the plain hook), the board_hook shim, the `--core` entry and,
where no plain board_hook entry is, the `--brief` one (each SessionStart, matcher `compact`), and a brief template per
role at the glob's path where none is, only when the pin has a core; where the config lacks a part the core needs, the
shim and the `--brief` entry alone, the parts said. At its end it runs `start_reading_report.py --check --pin-core`
where the config has the sessions part the report reads, and prints its faults, never a stop: `--pin-core` reads the
core of the tree the report runs from - at a pin move, the new pin's, before any start links it - in place of the
project's link (a pin with no core says it ships none). Run plainly, the report reads the core through its link, else
the tree's own `mishmeret/briefs/core.md`; with neither, or a config lacking a part, it says so and checks nothing
against it. Its
faults: a START READS line not naming `.claude/briefs/core.md`, naming another kind's section, lacking its own, or
naming a `.claude/briefs/` file Mishmeret does not link; a brief sharing runs of 8 words with the core or a kind
section. A `.claude/briefs/` name the next start links (any, with no core; else one beside the core) is "not linked
yet", no fault; a kind file the pin never ships names no file, and so does every `.claude/briefs/` name where the
config lacks a part the core needs, since no start links one there.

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
while it holds one: its corner shows it open. `bash agents.sh` leaves an on-call role that is not `morning` down, unless
it was killed (below); `--resume` starts each that did not finish. The watch is macOS's launchd; Linux and Windows are
not measured.

## A role that was killed

A Claude Code role whose session was ended from outside - its pane, its terminal or the tmux server gone - is RESUMED,
with its context, by whatever starts it next: the watch, `bash agents.sh`, `bash agents.sh ROLE` or the page's Start
(notes/PLAN-TMUX-SERVERS.md, step 1). It is told so in its first words, with what started it. The sign is its end on
the Board: last words, no closing sentence, and Claude Code's reason `other`. An `/exit` or a `/clear` typed by hand has
a reason of its own, and the role starts fresh. So does one with no end on the Board (a Mac that stopped: `bash
agents.sh --resume` takes those too), one whose session went on under another id, each role after `--restart`, and a
role run by pi.

An on-call role killed in the middle of a turn is started by the watch without new work; one that had ended its turn
waits for its next message. A role killed a third time within a day is not resumed: you are told once, and a new
message starts it fresh.

When the roles' session is gone and a role is due, the watch makes the whole of it, as `bash agents.sh` does, and tells
you which roles were resumed, started fresh and not started. One start goes at a time: `<state_dir>/starting` holds its
process id, and one ten minutes old, or whose process is gone, does not count.

TO STOP EVERYTHING, take the watch away first, or it starts the roles that were cut within a minute:

    bash agents-morning.sh --remove-watch
    tmux kill-session -t <the config's tmux_session>       (with a `tmux_socket`: tmux -L <it> kill-session ...)
    bash agents-morning.sh --install-watch                 when the roles are to go on

`claude stop` typed by hand on a role in the background leaves the reason `other` too (measured, Claude Code 2.1.358),
so it reads as a kill, and that role comes back in the same way.

## The CPU watch

notes/PLAN-CPU-WATCH.md (the reviewer's #127 A, #129 B, #132 B). `cpu_watch.py` takes one CPU reading a run - idle
from `top -l 2 -n 0 -s 2`'s second sample - and launchd runs it every minute, at any hour, through the project's own
`agents.sh --cpu-watch` (so each run is the pinned commit's) once `bash agents-morning.sh --install-cpu-watch` is run;
`--remove-cpu-watch` removes it. One machine runs one: the install refuses a project whose config has no `cpu_watch`.
LOW RESOURCE MODE goes on at two readings under 15% idle and off at two over 30%, a pair 45 to 150 seconds apart - a
hand run beside the job's pairs nothing, nor does a sleeping machine's gap. Its state is `<board_dir>/cpu_watch.json`,
under its lock; the pinned commit's `mishmeret/cpu_watch.py --status`, run with `MISHMERET_CONFIG` set to the
project's config, prints it, and `--dry-run` says what one reading would send and writes nothing - in a session too,
where the guard refuses `agents.sh` in every form ([wezterm-live]: it reads the terminal's pane commands in
term.sh; Board #136 A). The install's closing line names the whole command.

Each change is kept in that state, its time and its words: the readings at their own times, and for ON the three
busiest processes, each with its working folder. THIS PROJECT'S SESSIONS hear it from board_hook.py, at their next
prompt or tool call, with no message and no ring (notes/PLAN-CPU-MODE-LINE.md; Board #148 A): an ON once per change, an
OFF only to a session told an ON, an ON again after a compaction; a subagent is told nothing. With no reading in 150
seconds the mode is not known, and nothing is said. No ring tells an idle session of the end, so the ON names a
command which, run in the background, ends when the mode does and so wakes a Claude Code session that holds work for
it; a pi role has no such wait, and reads the CPU at its next prompt.

Each `cpu_watch.also` role gets the change as a NOTICE on its own project's Board, from `cpu-watch`, a name no role has
(`send` refuses it), which that project's `projects.<this project>.accept` must list. A notice
(`"notice": true`) is rung into a running role in its own words - "the watch (not the reviewer): notice #N for you" -
and never starts a finished one, which finds it in its inbox at its next start. Neither a notice left unread nor its
ring's turn holds an idle Claude Code role up past its limit, and that turn is no request among its waits; a pi role's
limit runs from its presence turning idle, which the ring's turn moves. Another project's watch reads the mark once
its pin carries it: before, a notice there starts its role as any message does. A read that fails is no reading and
breaks the pair; at the fifth in a row the operator is told once, by a message that starts it - only a session mends
the job. Its costs: a reading takes about 3 seconds of `top`; the processes' names and folders go to the local
Boards.

## Slots for heavy jobs

notes/PLAN-JOB-SLOTS.md (the reviewer's #68 A). A look at the CPU sees the moment a job starts, so two jobs that both
see an idle machine start together. `slots.py` counts the busy processes of the heavy jobs instead, over every project
on the machine:

    python3 <root>/.claude/slots.py run [--take K] [--wait SECONDS] -- <command>
    python3 <root>/.claude/slots.py who

`run` takes K slots (1), all or none, runs the command with no shell between, and exits with its status, as `check.py`
does. K is the number of processes that the command keeps busy at once. With no K free it waits up to SECONDS (0), its
holders named once, and then exits 75 and runs nothing; a K over the count is refused, exit 2. `who` names each holder:
its role, the program (never the command's words, which may hold a secret), its process and `run`'s, and since when.

The count is the config's `slots`, else the machine's cores less 6, at least 1; where another project in `projects`
gives another, `run` says so. A landing's gate takes no slot, since it holds main and every role would wait longer for
it. Its cost is what the default leaves free: a gate may run two suites side by side, and two projects may land at once, so
four cores for the gates and two for the sessions and the Board.

A slot is a file in `~/.mishmeret/slots`, by the account's home whatever `HOME` says, locked by the kernel. The command
has the lock too: with `run` killed outright, the slot is held until the command ends, and `who` says that `run` is
gone. What a command leaves behind holds nothing. A role in a fence may write in the slot files alone and not in their
folder; `fence.py --start` makes them, so a config's higher `slots` reaches a fenced role at its next start.

It keeps apart only what goes through it: the guard refuses no heavy job outside it, `--take` is believed, and a project
on an older pin takes none. A large take can wait behind a stream of small ones. Windows has no such lock.

## The hand

notes/PLAN-FENCE.md, piece 1 (the reviewer's Board #154 A). `hand.py` is one process outside every session that writes
the Board and lands for the roles that the config's `fence.hand` names. IT CLOSES NOTHING BY ITSELF: until a role is
started in a fence that shuts the other ways, that role can still write the record and move main directly.

Each role has a door, the Unix socket `<state_dir>/doors/<role>.sock` (103 bytes of path at most, macOS's limit), and
who asks is the door's role, never the request's word. `agents.sh` names the door on the role's start line
(`MISHMERET_DOOR`), and with it `board.py`'s writes and `land.py`'s merge go to the hand; a session started without one
writes by itself, as before. So does a command that sets `MISHMERET_BOARD_DIR`, or another project's config: a door is
the door of its own project's record. It takes a closed list of requests, never a command:

- the Board's writes, `board.py`'s own functions; a READY TO LAND by the verifier's door alone;
- a landing's last step. land.py runs the rebase, the gate and the hold in the role's session as before; the hand
  then asks again, with main's own code, lanes and record: the branch is at the sha and holds main's tip; a code
  landing of the `land.planned` role names a plan with its case; the lane check passes; the verifier's READY TO LAND
  covers the code, git itself remaking the rebase of the head it names, and only documents may differ; the newest word
  that covers it counts, so a later NOT YET takes it back. `--because`, and `--because-tests`,
  must begin with an item and its answer, `Board #N X`, that the reviewer gave on the page: an answer that a role
  relayed does not count, and it stands for no verdict but the verifier's own landing's. Then it moves main, and pins
  the head of a code landing where the project keeps pins. It runs no test and no code of the branch, and makes no
  landing that land.py has stopped waiting for. Before those questions, again before main moves, and before a pin is
  made, it asks `git fsck` whether the repository's objects are sound, since neither a merge nor a checkout asks: an
  unsound one is refused in git's words, and a stray file in `refs/` is not one. A fault is asked about once more
  before it refuses, since git's own tidying can look like one, and no answer in 80 s is a refusal. One that stays is
  the operator's to mend. Each asking took 1.6 s on a repository of 26,000 objects and 32 s on one of 106,000, three
  of them to a code landing with a pin, within the 300 s that land.py waits;
- `land.py hand pin SHA` (a commit on main), `hand prune` (the pins that no config of this project or one beside it
  names, that no running command shows and that were made 14 days ago or more, however long a config named them: ask it
  a while after a pin moves, not at once), `hand drop BRANCH` (one that main holds in full) and
  `hand serve` (the Board's server started again: this project's own, which runs in its main clone; any other listener
  on the port, another project's Board too, is left alone and named).

`bash agents-morning.sh --install-hand` has launchd keep it running, through the project's own `agents.sh --hand`;
`--remove-hand` removes it. It is installed once, after the config names its roles; until then a start line gives no
door, since the hand has made none. Its log, `<state_dir>/hand.out`, has a line for each Board write (but a session's
own rows, which come at every tool call), each landing and each small request, with its door.

When the main clone's config changes, a new pin or a role added to `fence.hand`, the hand runs the named pin's
`hand.py --check` first, and gives way only when it passes, within a minute; when it fails the old hand stays and tells
the operator once. A role just added has its door at its next start after that. A new hand writes the git hooks again,
where the project has them, and starts the Board's server again from its pin; the operator is told of either that
fails. The watch asks each minute whether it answers, and tells the reviewer once when it does not. THE WAY BACK, in the
reviewer's own terminal, needs neither the hand nor a landing: `bash agents.sh --restart --no-fence` stops every
role's session and starts it without a door, and so does each later start, until a `--restart` without it. It leaves
the job running, which then serves nobody.

Not seen by the prune: a project kept in another folder than Mishmeret's neighbors, and the pin of a program started
through a project's shim; the shim's own words give the line that makes a pin again.

## The fence

notes/PLAN-FENCE.md, piece 2. macOS's sandbox (`sandbox-exec`) round the whole session of each role that the config's
`fence.roles` names, each of them in `fence.hand` too. The guard judges a command's words; the fence holds the act,
whatever its spelling. A Mac's alone. What a role run by Claude Code needs besides is under A CLAUDE CODE ROLE'S HOME.

`fence.py ROLE` prints a role's fence, made from the config. Writing is closed but for: its `worktrees`, scratch
(`/private/tmp`, `/private/var/folders`), git's objects, its own worktree's record and its own branches (`branches`, the
beginnings of their names; absent, the role's name), main's landing lock, the heavy jobs' slot files, its own sessions' rows and usage files, its
presence, its close files (`<state_dir>/closing/<role>/`) and, in its home, pi's own files. The Board's record, main,
the settings, the config and another role's tree are in no list: the hand writes the first two for it. Closed in its
own tree: `.claude/settings.local.json` and the files that tell git where the tree's settings are. Closed in scratch:
the folders where tmux and Claude Code (its daemon, its sessions, its way to the browser) keep their sockets. Closed
too: a signal to a program outside (but the question whether it lives, signal 0), another program's socket outside the
temp area (`/private/var/folders`), the Boards' ports and port 22 at every address, words typed into its terminal for
the shell outside, launchd, `open`, Apple events and `top` (it runs as root and can signal any program: a role in a fence reads the CPU's last
figures in `<board_dir>/cpu_watch.json`). Reading is not closed.
  In `<board_dir>/sessions` and `<state_dir>/closing/<role>` the files are open and the folders' own entries are not:
the role's start makes both, and refuses one that is a link. Where `sessions` is taken away while a fenced session
runs, that session's hook says nothing after a tool call until the role's next start; at a prompt it says its lines. A
program outside that writes a file whole where a role writes too makes a new one and renames it, and a lock there is
opened with no link followed. The hand's copy of a plan and the gate's record of what ran are made in the state
folder.

A PI ROLE'S HOME, `<state_dir>/homes/<role>`, is pi's folder for that role alone (`PI_CODING_AGENT_DIR`). The reviewer's
`AGENTS.md`, `settings.json` and `bin` are links in it, which the role cannot change; its login and its sessions are its
own, so it needs one sign-in, the reviewer's, in the role's own pane, where pi runs inside the fence. It takes three
lines: `/login`; `/model` with the provider and the model, `anthropic/<the model of the role's last session>`, since pi
took another provider's when it found no login; and the role's opening words, which were refused with that. Never start
pi on that folder outside the fence: its login file can hold a command that pi runs, and the role writes that
file. The usage figures, the page, the scripts and the guard read each home's sessions, pi's and Claude Code's, beside
the reviewer's own folder.

A CLAUDE CODE ROLE'S HOME, the same folder, is its `CLAUDE_CONFIG_DIR`. The reviewer's `CLAUDE.md`, `settings.json`,
skills, agents, commands and plugins are links in it; of what a next session would load, the role can write
`.claude.json` alone (README, Limits). Open beside it: the role's own temp folder, `<board_dir>/tmp/<role>`
(`CLAUDE_CODE_TMPDIR`), where its scratch is, and the socket by which another session would type into it, which no
program in a fence reaches. A start clears from it what has neither changed nor been read for three days. Claude Code's
updates are off inside (`DISABLE_AUTOUPDATER`); the reviewer's own sessions make them.
  IT SIGNS IN by `<state_dir>/claude-token.json`, one file for all such roles, which `claude --settings` reads. The
reviewer makes it, in a terminal window that is no role's pane, and closes the window after it:

    claude setup-token
    read "?Now copy the key, then press Return here: "; (umask 077; printf '{"env":{"CLAUDE_CODE_OAUTH_TOKEN":"%s"}}' "$(pbpaste | tr -d '[:space:]')" > <state_dir>/claude-token.json); pbcopy < /dev/null

The first line opens the browser and prints a token, good for a year. The second, for zsh, is pasted next and waits: copy
the token only then, since copying the line would put it off the clipboard. It shows nothing. Name the file in
`guard.sensitive_paths`, so that no session reads it, and with it `<state_dir>/homes/*/.claude.json*`,
`<state_dir>/homes/*/backups/*` and `<state_dir>/homes/*/backups/.*` (a `*` matches no name that begins with a dot, as
the copies' names do), which can name the reviewer's account. Any program of the reviewer's own can still read them. A
role is not started while the token's file is missing, a link, open to other users, or holds anything but a token.
  ITS FIRST START ASKS, in its pane, whether to trust the folder, and the reviewer answers ("No, exit" is the choice
that stands first); a later one may ask about the browser. The answers stay in its home. Where a start asks how to sign
in, do not: leave it, and tell the builder.
  A SESSION THAT A FENCED ROLE TRIES SOMETHING ON is not signed in by the role's own start. It is begun so, from the
role's shell, `...` being Claude Code's own options:

    MISHMERET_CONFIG=<the role's project's config> CLAUDE_CONFIG_DIR=<a folder in its scratch> python3 <that project's pin of Mishmeret>/mishmeret/fence.py --trial ...

It runs `claude --settings <the token's file> ...`, in the current folder, and nothing else. The config named is where the
token is found; neither it nor the role's door to the Board goes on to the session, whose hooks would take them for its
own. A trial that wants such a variable has it in `env` of its folder's `settings.json`. It refuses a role's home, which a role's shell has
in that variable; a `--settings` of the caller's, whose place is `settings.json` in that folder; and what the guard
refuses of `claude`, the caller's own role's name too. `-c` is refused with it: go on by `--resume <the session's id>`.
One with a screen asks how to sign in unless `<that folder>/.claude.json` holds `{"hasCompletedOnboarding": true}`.
  A start in the background (`background`) is refused: Claude Code cannot begin one from inside a fence. No SendMessage
goes into a fence or out of one, so an `URGENT:` message waits for the turn's end, as any other. `agents.sh --resume`
takes the role's last session by the Board's record from its home; with none there, as on the first start after the
move, the role starts fresh and the list of what is resumed says so.

ITS START: `agents.sh` has `fence.py --start ROLE` make the home and the fence, then try the fence: the record, main's
git files, the settings, the config, the fence itself and the home's links are each opened for appending inside it,
nothing written. Where one opens, macOS does not take the fence, or the hand has made the role no door, the role is not
started and its pane says why. Variables named `*_API_KEY`, `*_TOKEN` and `*_SECRET` do not go in with it.
`bash agents.sh --restart --no-fence` starts every role with neither door nor fence, from the reviewer's own folders.

ITS FINISH: the Stop hook writes the close file alone, the closing message in it. The watch, within a minute, puts the
message in the history and closes the session. A prompt in that minute stands the close down, and that message is then
in no history.

ITS LANDINGS: macOS makes no fence inside a fence, so a test that makes one cannot run there. Mishmeret's own leave
themselves out there and nowhere else on a Mac, by `fence.inside()`, macOS's word on the process that asks; a code
landing from inside says `N tests skipped; this gate ran inside a fence`. Run them outside a fence, at the commit
itself, before the project's pin moves to new code: from inside, a test that a branch skips for good is not seen.

## Messages between roles

A role's message to another goes on the Board: `board.py send --role ME --to ROLE --text-file F` (or `--text`) keeps
it, numbered ("message #N"), until its receiver marks it done with `board.py done N --role ROLE`. A role reads what
waits for it with `board.py inbox --role ROLE`, prints any message by its number, done or not, with `board.py show N`,
and waits for an answer with `board.py wait N`. The same `wait` takes, in place of an item's number, `--main` (no role
holds main; `board.py held` says who does), `--file F`, `--text F WORDS`, `--port N` or `--gone PID|WORDS`, and ends
with exit 0, or 1 at its `--timeout` (notes/PLAN-BOARD-READS.md). A session writes only as its own role.
`send` refuses a text that the role has sent that receiver before, word for word, and `land.py commit` the message of
one of the branch's last 200 commits: most often the file still holds an old text. A verdict with `--verdict` passes
(notes/PLAN-ACTION-JOURNAL.md).
The page shows each corner's open messages. These commands need only the Board's record, not its page's server (a
`--port` or `--gone` asks the machine). A long-lived reader (the server, `wait`) keeps the record parsed and parses it
again only when its size or mtime changed (role_usage's rule for transcripts);
a record whose last row is half written is parsed but
not kept. The server builds the page's answer once for every open tab, again when a row is written, the running
sessions are read again, or 5 s pass (notes/PLAN-BOARD-READ.md). Each of its answers tells the browser to show the page
in no other site's frame, where one click could be taken for the reviewer's answer (run in Chromium; Firefox and WebKit
were not).

A wait names the message it is on: `board.py status --role ME --state waiting-agent --waiting-for X --waiting-on N`,
N a message on this Board to X, from any role - refused for one to another role, or from X: a message's done is its
receiver's mark. Under a waiting corner's head the page shows that message's state as a plain fact, "On #555:
builder to architect, done at <time>" or "..., open" (the number then opens X's open messages), or "No message
named"; done says X took it up, not that the work is finished, so nothing is drawn as over (notes/PLAN-CORNER-WORD.md).

A SECOND SESSION of a role is one started by hand `--agent ROLE --name ROLE-<n>` (n a number). Its address is that
name, read from its transcript's `agent-name` record and counted only when its role part is the session's role; any
other name addresses as the role itself. `board.py send --to ROLE --for ROLE-N` writes a message for that session
alone: the watch rings it into ROLE-N and no other session, and holds it while ROLE-N is not running (send says so).
A session of a role may send to another session of the same role, and to itself only with `--self` (below). `inbox` and
`done` are the calling session's: its own messages by default, `inbox --all` the role's other sessions' too. An URGENT
pointer goes to the message's session. A second session does not own the role's start, idle limit or corner: those stay the role's
own session's, and a role's latest session is never a second one (notes/PLAN-SECOND-SESSIONS.md). Under pi a second
session is not supported: a pi session's presence is its role's file (`<presence dir>/<role>.json`), so a second one
would overwrite the first's and remove it at its end (the architect's condition 1a, #1514).

THE END OF A LONG JOB (notes/PLAN-TIMEOUT-MANAGER.md, C). pi tells a role nothing when a command it left running ends.
The job's last command sends its own session a message, and the watch rings it when the role is idle:

    ... > run.log 2>&1; python3 .claude/board/board.py send --role R --to R --self --text-file end.txt

The same words may be sent at each run. It tells of an end, not of a stall, nor of a job killed with its shell.

A SECOND SESSION'S OWN CORNER AND FINISH (notes/PLAN-SESSION-REQUESTS.md; #953, #955, #957):

- **Its corner**: `board.py status` run from a second session writes a corner keyed by its address; the role's is
  untouched. A wait on a second session's work names that session, `--waiting-for ROLE-N`, and `--waiting-on` is then
  a message for it: its finish tells a wait on it, never one on its role, and `status --waiting-for ROLE` says which
  of the role's second sessions run (the verifier's LOW 1, #1506). Every
  reader of the caller's corner reads the session's own: the reminder at send, done and wait, land.py's after a
  landing, and the status line's "this role waits for".
- **Its finish**: `board.py finished` records the session that ran it, under Claude Code or pi. A second session's
  finish sends each corner that waits on it "ROLE-N has finished: <its summary's first line> - your wait on it is
  over", for that waiting session.
- **On the page**: a line inside its role's corner, under the head, in the head's look: its name, state, stall, its
  own open messages, its Working on and its age; Just finished, Next and its finish's summary on hover. The line is
  drawn while the session runs or has a message open for it; a role with no corner has its sessions' lines on the
  cornerless line. A message for a second session is counted on its line, not on the role's. The quiet notice and
  the stall line read its corner as a role's.
- **Its start and stop, told** (the reviewer's Board #116 A): the hook sends the config's operator a message for a
  second session's start (startup or resume) and its stop (an end with words), by name. A fresh session's name is
  not readable at its start, so its start is told at its first prompt or tool use, or with its stop. A role's own
  sessions are not told: `board.py sessions [--since ISO]` lists every session's starts and ends by name, a start
  row naming its session where the name could be read.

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
beginning "URGENT:". To another project's role, by its name in `projects`, THAT project's watch decides
(notes/PLAN-CROSS-SEND.md): where its `rings.txt` is fresh, the same rule, N read on its Board; where not, the copy
passes; and while a project in `projects` cannot be read, an address none of this project's roles passes. A
keep-alive is refused first, ringing or not (A role on call, above). Where nothing rings (no sessions part, the watch
down), SendMessage passes, and `board.py send` says the copy, headed "message #N", is the doorbell - for another
project's role, by that project's watch.

Its costs: a ring waits for the receiver's turn to end. `tmux send-keys` into another role's pane has no guard rule
but the one on a role's start (Roles in the background, below): a keep-alive typed there passes. A subagent's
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
roles' names, its accept list and its watch's `state_dir` alone - never through the config reader, which would put this process's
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

Under tmux, the session `term_new` makes titles the outer terminal with the project's full name (`set-titles on` and
`set-titles-string`, `#` and `%` doubled) and names its window `"<nickname> (tmux)"`, which turns automatic-rename off
for it (notes/PLAN-WINDOW-TITLE.md). Both are the session's own, never global: projects may share one server and one
`tmux_conf`. A running session keeps its names until it is made again.

A TMUX SERVER OF THE PROJECT'S OWN (notes/PLAN-TMUX-SERVERS.md, step 2). On the default server a `kill-server` meant
for one project ends every project's roles. With `tmux_socket` in the config every tmux call of the scripts names that
server, `tmux -L <name>`, whatever pane they run in. By hand: `tmux -L <name> attach -t <the config's tmux_session>`,
`tmux -L <name> ls`; a bare `tmux ls` shows the default server's alone. Moving a running project, in this order:
1. its operator, the roles still running: every role's state saved; `bash agents-morning.sh --remove-watch`, else the
   watch starts roles between two steps; then the pin that knows the key and the key itself, in one commit. A role that
   finishes from here to step 2 is not cleared;
2. the reviewer, in a terminal outside tmux, since the operator's own pane goes too and the guard refuses this to every
   role: the project's session ended, never the server: `tmux -L default kill-session -t '=<session>'`;
3. in the same terminal, `bash agents.sh`, which brings back the roles that were cut and stays attached - but for a role
   run by pi, which its next message starts, or `bash agents.sh ROLE`; then, in another one,
   `bash agents-morning.sh --install-watch`.
While the default server still has a session of that name, agents.sh and the watch make none and say so.

EACH CALL TO TMUX ENDS WITHIN 20 SECONDS (notes/PLAN-TIMEOUT-MANAGER.md, A and B; perl does it, which macOS and most
Linux systems have), but for the attach. A server that is stopped, not gone, answers nothing, and one call to it held
the watch for 16 hours. A call that was cut is not taken for one that worked: no answer is not "no session", a pane
that was not made has no role started in it, and a text that was cut gets no Enter. The watch's next pass tries again.
A text already on its way may be typed when the server goes on: that role then has words in its prompt, and is not
rung until they are cleared. The night run looks at a role again after a silence. A finish command or a
question that was cut it does not type again: it leaves the role open for you, saying so. A /clear or /exit that was
cut it types again at the next pass. `--next` tells you, and types nothing.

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
The folder is made first: with one that is not there tmux says nothing and goes to the live server, so the guard
refuses a tmux kill whose folder is neither there nor made earlier in the same command, one with an empty value or the
live server's own folder, and `-S` with any socket in that folder. `tmux -L <name> kill-...` alone is refused too: a
project's own server is such a name in the live folder, and the guard cannot tell whose. So, for a test's tmux server: make its folder and set
its variable in the same command as the kill, or name its socket with `tmux -S`. A removal written in a function is
read where it stands, before the kill: put a cleanup in a quoted trap, `trap 'rm -rf "$D"' EXIT`. Each of tmux's own
commands on a line is read (`tmux ls \; kill-server`), behind a text of two lines or a redirect too, and `kill-session
-a`, which ends every session but the one it names. Not read: a tmux command given to another to run (`if-shell`,
`run-shell`, `set-hook`, `source-file`), and one behind a redirect that stands between `tmux` and its command.

Two things a pane does not inherit (notes/PLAN-SESSION-FAULTS.md). A tmux server takes the environment of the shell
that starts it, and every pane after it, another project's included: so `term_new` starts tmux without a project's
config or a role (MISHMERET_CONFIG, MISHMERET_CONFIG_BY_SHIM, MISHMERET_AS, CLAUDE_CODE_AGENT, MISHMERET_ROLE,
MISHMERET_WOKEN), removes each from the roles' session for a server another started, and makes its first pane again
after the removal. And a line typed before a new pane's shell has its line editor up is cut at the terminal's
MAX_CANON (1,024 bytes on macOS): a pi role's start line, longer with each skill, is written to
`<state_dir>/start-<role>.sh` and the pane types `. '<that file>'`. So is a fenced role's and a resumed one's. A Claude
Code role's fresh start is typed whole, held under 1,024 bytes by a test. Not measured: WezTerm's server environment; Linux (MAX_CANON 4,096 there).

Measured on macOS (WezTerm 20240203, a private headless server; tmux on its own): the same 22 checks on each. Not
measured: WezTerm's window (attaching, a start from inside one), Claude Code's own screen typed into by WezTerm, Linux,
and Windows - the case WezTerm is here for, where the scripts would run under Git Bash and a pane is a ConPTY (a pane's
command and a process's pane read its tty): the reviewer's own run on the Windows machine, before the case is called
done.

## Roles in the background

With the config's OPTIONAL `"background": true` each role that has a pane (`tmux`) and is run by Claude Code runs in one
of Claude Code's background sessions (`claude --bg`), and no terminal is needed for it (notes/PLAN-BACKGROUND.md). A
role run by pi keeps its pane. Absent or `false`, nothing changes. To turn it on or off, finish the roles, change the
config, and run `bash agents.sh`.

What stays the same: the watch's starts, rings and finishes, `bash agents.sh ROLE`, the closing sentences, the night
run, `--resume`. The scripts read a session's prompt and type into it through `background.py`, by a `claude attach` on a
pseudo-terminal of its own, a second or two each; the session is never stopped for that. Words standing in its prompt are
never typed over, by the watch, the night run or the morning: the attach that types reads the prompt first. The night
run says so once and leaves the role open; it looks again while it waits for another.

What differs:
- `bash agents.sh` still opens the window, in tmux or WezTerm. Each pane is a VIEW of its role (`background.py view`):
  you read it and type in it as before, and it goes on to the role's next session. Closing the window stops no role;
  `bash agents.sh` opens it again. One role alone: `claude attach` with the id that `claude agents` lists.
- `bash agents.sh --restart` stops the background roles too, with the window open or closed. A role that still runs ten
  seconds later is named, and left as it is.
- A finish is `claude stop`. It cuts a turn, so it goes only to the session that said the sentence, idle, with its
  prompt empty. A Bash command that session left running in the background runs on (measured, 20 s).
- What a start could not do is in `<state_dir>/next.log`: there is no pane to say it in.

ONE SESSION OF A NAME. A role is not started while any session of its name runs, or while the running sessions cannot be
read. A session that was in the background is resumed with its own saved options, since any others make Claude Code
start a copy; a copy made all the same is stopped, and said.

THE ENVIRONMENT IS SHARED. All of a user's background sessions, every project's, take their environment from one
process of Claude Code's: that of whoever started the first. A start gives the config's, the role's and the panes'
variables as empty in the session's settings, and what woke it as its own. Not cleared: `PATH` and the rest, and a
`MISHMERET_<FIELD>` override, so none may be set in a shell that starts roles.

Its costs: a view is drawn again, for a moment at 200 columns, when a script reads or types; each waiting view asks for
the running sessions every ten seconds (0.17 s of CPU).

ANOTHER ROLE'S SESSION IS NOT A ROLE'S TO STOP OR TYPE INTO. The role guard refuses `claude stop`, `kill`, `rm`, `attach`
and `respawn`, a `claude --resume`, and `background.py`'s steps, on a session of another role; `claude daemon stop`
while a role has one; and a target that it cannot read (`claude stop $ID`, `claude -c`, `... | xargs claude stop`, a
test's own sessions too): name the session by its id. `background.py` refuses the same by itself
when a role's session runs it, and `agents.sh --restart`, `--resume` and `--watch` and the night and morning runs then
say so and do nothing. They stay the watch's, a role's own finish's, and yours in a terminal of your own; a `!` command
typed in a role's pane is that role's. A test session that a role started, under no role's name, is its own to stop.

NOR DOES A ROLE START A SESSION UNDER ANOTHER ROLE'S NAME: the guard and git's hooks take a session's role from it. The
role guard refuses `claude --agent ROLE`, `pi --role ROLE` and `background.py start ROLE` for any role but the caller's
own, those of the projects in `projects` too, and a name that it cannot read; and `claude --name ROLE`, the name by
which the watch finds a role, where it can be read. `agents.sh ROLE` starts a role as before,
and a test's session takes an agent that is no role's. It reads the command as it is written, one level into a script:
a guard on the ordinary forms (README, Limits).

SUCH A START GIVEN TO A TMUX PANE IS JUDGED TOO (notes/PLAN-PANE-STARTS.md, Board #219 A): what is typed with
`send-keys`, the command of a new window, pane or session or of `respawn-pane`, and `run-shell`'s. It is refused to
every role but the project's operator, who may start its own project's roles that way, and under a name that cannot be
read; another project's role is refused to it, and so is a start that it runs itself, outside a pane. A script that
types a start whose role is a variable passes. A role's name in a sentence typed to a pane passes; a start in it is
refused where it stands as a command would: at the head of a line, after a `;`, in brackets or in backticks.

Measured on macOS, Claude Code 2.1.358: a start, a ring and a finish by launchd's own job, as `--install-watch` writes
it, with no terminal; a finish and fresh start with a view following it; the window closed, the roles running on.
Not measured: a logout or a restart of the machine, Linux, Windows, a view in WezTerm;
`claude update` while such sessions run. The status line, which writes the budget meter, is drawn with nobody attached
while a turn runs, and not between turns. A resumed session keeps the MISHMERET_WOKEN of its first start.

## Skills shipped to every project

`mishmeret/skills/` holds six Claude Code skills, Mishmeret's general procedures, pinned with the code they describe:
`mishmeret-status-report`, `mishmeret-landing`, `mishmeret-sessions`, `mishmeret-push-and-pin`, `mishmeret-mutations`
(its `mutate.py` takes one rule out at a time and names the test that fails) and `mishmeret-review`
(notes/PLAN-REVIEW-SKILL.md: the verifier's check, its rules numbered R1, R2 ..., run by the role `land.verifier`
names, else the one the reviewer asks - typed elsewhere, it sends that role a REQUEST; where a project does not land
through `land.py`, the parts of the rules naming it or its gate are skipped and the rest holds; a project's own
review skill maps its numbers to these, and lessons are cited by name). Before each start
`link_skills.py` (notes/PLAN-SKILLS-REACH.md) links each skill whose config parts the project has into the
`.claude/skills/` of the folder the session starts in, from the pin, so a pin bump moves them at the next start:
`agents.sh` runs it for the main clone, and each start line `setup_project.py` prints runs it first through the
project's shim, `.claude/link_skills.py` (in `.mishmeret/` where the project keeps its shim there). Its table
names each skill's parts: landing the landing part, sessions the sessions part, status-report the board, sizes and
start_reads parts, push-and-pin, review and mutations none - so a
guard-only project gets those three. It replaces or removes only a link - one to a skill the pin no longer ships, or
whose parts the config lacks, is removed - and never a file or folder of the project's own; a fault is said and the
start goes on. The links hold this machine's path and are not committed: the project's `.gitignore` lists
`.claude/skills/mishmeret-*`, below any line that un-ignores the folder (setup_project.py adds the line). A role
run by pi gets the same skills by `--skill`, each by its path in the pin, and the project's own skills one by one. A project's own skill holds its
particulars and points to the shipped one for the rest. Its costs: a session started without the link step - a bare
`claude --agent R` - keeps the last start's links, an older pin's after a bump. A SessionStart hook cannot do it:
measured on Claude Code 2.1.334, a session reads its skills before that hook runs, and one relinked there still sends
the old skill. Windows is unmeasured (a symlink may need developer mode).

## A role run by pi

A role whose config entry names `"runner": "pi"` runs under pi (the coding agent `@earendil-works/pi-coding-agent`) instead of Claude Code. pi has
no `--agent` and runs no Claude Code hook, so `agents.sh` starts it as `pi --no-extensions --name ROLE --role ROLE -e
<the pinned tree>/mishmeret/pi_guard.ts`, with the agent file's effort as `--thinking`, the agent file appended to the
system prompt, and its `initialPrompt` as the first message. The extension puts every read, bash, edit and write call
to the project's own `.claude/hooks/role_guard.py`, as Claude Code does (a read as Read, `~` the home folder), and
blocks it unless the guard lets it run; any other tool is blocked. It sets `MISHMERET_ROLE` and `CLAUDE_CODE_AGENT` to the role in each bash call,
for `land.py` and `board.py`. `agents.sh` starts nothing for a pi role whose extension file is missing.

The start line is `pi_start.py`'s alone (`setup_project.py` prints the same): the agent file's `model` as `--model`
(pi matches it to a model of its providers: `opus` is Claude Opus on the Anthropic subscription), each of the
project's `.claude/commands/*.md` as a `--prompt-template` (so `/finish-and-exit` is the project's own), and
`--presence <state_dir>/pi-sessions`. A pi role is not started while a session under its name runs, under either
runner, or while the running sessions cannot be read.

ON CALL LIKE A CLAUDE CODE ROLE (notes/PLAN-PI-FIRST-CLASS.md, piece 1). The extension runs the project's own hooks
from its `.claude/settings.json` on pi's matching events - SessionStart, UserPromptSubmit, PostToolUse (by its
matcher), Stop and SessionEnd, with Claude Code's fields and the last assistant message - so the Board records the
session, the draft check runs, and a PostToolUse or UserPromptSubmit hook's added context reaches the model (a
SessionStart hook's is dropped) - and, as Claude Code shows it, a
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

WHAT THE EXTENSION IS NOT: a full bridge from Claude Code to pi (mishmeret-architect's #152 and #170;
notes/design/pi-package-2026-12-09.md). It calls one guard by name, the project's `.claude/hooks/role_guard.py`, and
never runs settings.json's PreToolUse hooks. Any exit but 0 blocks the call, where Claude Code runs a call whose hook
exits 1. It runs four tools - read, bash, edit and write, each judged - and blocks every other, an MCP tool among
them. Of a hook's answer it reads additionalContext from PostToolUse and UserPromptSubmit hooks (a SessionStart
hook's is dropped) and a PostToolUse hook's exit-2 stderr, nothing more: no JSON decision. Started in a folder with
no `.claude/hooks/role_guard.py` (the folder pi starts in is the project), it blocks every bash, edit and write, by
design. The published bridges were read and not taken: each gets the guard wrong where the record
says it matters (a call run on a hook's exit 1, the first edit of a multi-edit call judged alone, a hook matched by `*`
never run), and none knows the role, the presence file or the scripts' verbs.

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
`guard.scripts` reach pi through its `read` and bash, judged as Claude Code's (The project's secrets and its gated
scripts, above). uv's two settings (A command behind `uv run`, above) stand in Claude Code's settings.json: a pi role
has them only where its own start sets them.

## How a change is checked

What a builder might do to land a change that should not land, and what stops it (the test audit:
notes/PLAN-TEST-AUDIT-CODE.md and mishmeret-architect's notes/design/test-audit-code-2026-12-14.md). Code is a program
that runs at every landing; diligence is a role's own check, which can be skipped. Each function and test named here
exists (`test_the_checks_table_names_functions_and_tests_that_exist`).

| What a builder might do | What stops it | Kind | Its tests |
| --- | --- | --- | --- |
| Land with no verdict | `verdict_refusal()` in land.py: the verifier's READY TO LAND typed on the Board for the branch's head (`land.verdict`) | code | `test_a_code_landing_needs_the_verifiers_typed_ready_to_land_on_its_head` |
| Move main around land.py | the role guard's [through-land] on the forms it reads; the ref hook's `refusal()`, which lets a role but the operator move main only to the sha in land.py's `MISHMERET_LANDING` | code | `test_the_role_guard_sends_every_commit_and_landing_in_this_repository_through_land_py`, `test_the_ref_hook_lets_each_roles_work_through_and_refuses_each_protected_move` |
| Narrow the suite: skip, xfail, deselect, delete, a conftest, a `-k` in an ini file | the gate run beside main's and compared test by test (`compared()`); the project's lane check on the diff | code | `test_land_compares_the_gate_with_mains_test_by_test`, `test_a_skip_a_narrowed_collection_or_a_test_fewer_needs_the_reviewers_words` |
| `--tests` that runs nothing | a test passed, read from the record of what ran (`run_pytest()`, mishmeret/pytest_record/) | code | `test_land_commit_names_its_tests_and_hands_the_lane_check_its_message`, `test_the_record_of_what_ran_holds_each_tests_outcome_and_a_run_that_wrote_none_is_refused` |
| A test that cannot fail | the verifier's mutations | diligence | |
| Weaken the guard or the checks | the pin; the lanes; the verifier's check of the build; guard-measure | code and diligence | |
| A hung gate | the time limit, `land.gate_timeout` (`run_to_log()`) | code | `test_a_check_past_its_time_limit_is_killed_with_its_process_group` |
| Forge a role or a verdict | [role-variable]; [land-role] on land.py and on board.py's send and ask | code, and a named cost | `test_the_role_guard_lets_a_role_land_through_land_py_only_as_itself` |
| A fault that escapes all of these | the verifier's record of escapes (the review skill's R7) | diligence | |

The audit's own attacks are tests every gate runs: a conftest that skips every test and a `-k` in an ini file
(`test_land_compares_the_gate_with_mains_test_by_test`), `--tests --version`
(`test_land_commit_names_its_tests_and_hands_the_lane_check_its_message`), and a script's fast-forward of main
(`test_the_ref_hook_lets_each_roles_work_through_and_refuses_each_protected_move`).

The named costs, in the README's Limits: a script, such as `python -c`, or bash's `printf -v` or `read`, that sets
`MISHMERET_LANDING` or a role's variable is not read by the guard (`test_a_scripts_token_passes_and_an_older_hook_keeps_its_rule`); and a conftest
hookwrapper that rewrites a failing test's report as passed changes the record from inside pytest. What catches either
is the lane check's diff and the verifier's read.

## Tests

    python3 -m pytest tests/

They run against a placeholder project, with stub `tmux`, `wezterm`, `claude`, `osascript` and `launchctl` first on
PATH, so no test reaches a real tmux server or WezTerm, or starts a session (`tests/conftest.py`). The pi tests run pi itself with a scripted
provider (`tests/pi/`, no model), and are skipped where `pi` is not on PATH.
