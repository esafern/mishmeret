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
  tag move however it was made.
- **Separation of duties.** The builder builds in its own worktree. The verifier checks each plan and each build
  independently, on a copy, and a change lands only after its check. The operator keeps the main clone and pushes, and
  pushes only on the reviewer's word. Maker and checker are different sessions, each held to its own lane.
- **One way to land.** Every commit and every merge goes through one procedure that runs the project's checks, holds
  main while it lands, and sends the work back to the verifier when it has to.
- **One place to decide.** The Board, a local web page, is where every role puts its questions and decisions to the
  person in charge, with options and a recommendation, and waits for the answer. Nothing is decided in a scrolling
  terminal.
- **Messages on the record.** A role's message to another goes on the Board, numbered and kept until its receiver
  marks it done, so the page shows what each role was asked and has not yet acted on.
- **Measured, not asserted.** A change to the guard is tested rule by rule (each rule's test must fail with the rule
  taken out) and replayed, old guard against new, on every command any session has ever run.

## Words used here

| Word | Meaning |
|---|---|
| Reviewer | The person in charge. Every decision that is theirs (a design choice, the order of work, a push) is put to them, on the Board or in a role's pane |
| Role | A standing job held by one agent session at a time, with its own brief and git worktree: builder, verifier, operator and architect, and any a project adds (Girsa has a UI steward) |
| Builder | Plans and builds the changes, in its own worktree |
| Verifier | Checks each plan and each build independently, on a copy |
| Operator | Keeps the main clone, pins each new head of main, runs the Board, and pushes on the reviewer's word |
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
5. The builder lands it through `land.py land`: main is held, the branch is rebased, the gate runs, main moves forward,
   and the hold is released.
6. The operator pins main's new head and tells each project that pins Mishmeret what the landing brings. A push waits
   for the reviewer's word.

Any decision on the way (a design choice, the order of work, a push) goes to the reviewer as a question on the Board,
with options and a recommendation.

![The Board of the no-model demo](docs/board.png)

*The Board of the no-model demo (`python3 mishmeret/demo.py`): each role's corner with its open messages and the
guard's refusals today, and the questions waiting for the reviewer.*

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
- **Resume after a crash** (`agents.sh --resume`): each role's last session, with its context (a Claude Code role; a
  pi role starts fresh).
- **Keep-alive** (Claude Code only): an idle role with a large context is pinged before its prompt cache goes cold,
  for a fraction of the cost of a cold restart.

**Reports**

- Tokens per role per day and each role's compactions; what each role reads at start, with a warning band before a
  limit; each role's model and effort against the recommended setting; a status line with the plan's usage windows
  (Claude Code only); and a check of every draft the moment it is written.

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
- **Next, in order**: `land.py`'s gate run by the project's own Python, not the one that started it; three guard gaps
  (an unhooked `claude -p` outside a project, a pin a role could remove, an interpreter's heredoc that writes a
  tracked file); a timeout manager; the guard keys `guard.sensitive_paths` and `guard.scripts`; then uv.

## Where it came from

I built Mishmeret to develop Girsa (girsa.net), which turns scanned 19th-century Hebrew books into corrected digital
editions: 155,000+ lines of code and tests since July 2026, and 22 release candidates from September to December
2026, written by coding-agent sessions (since October, these roles) and reviewed by me. Mishmeret now develops itself
the same way, with its own builder, verifier, operator and architect. It names no project of its own: a project
supplies its roles and rules in one config file.

## Getting started

To see it run with no model: `python3 mishmeret/demo.py`. It builds a throwaway project in a temporary folder and shows
the guard refusing a builder's calls, a landing through the gate (that step needs pytest), and the Board.

To explore it with Claude Code: clone it, `cd mishmeret`, and run `claude`. On a machine with no Mishmeret set up, its
hooks step aside for a session with no role, and the first session starts a tutorial (TUTORIAL.md). The tutorial is
written for Claude Code; it has no pi path.

To take the guard alone in your own project, one command writes what it needs
([The guard alone](docs/REFERENCE.md#the-guard-alone)):

    python3 ~/work/mishmeret/mishmeret/setup_project.py <the main clone> --project NAME --operator ROLE \
        --role ROLE=WORKTREE[:pi] ... [--write]

Without `--write` it says what it would write. TUTORIAL.md walks it, a step at a time.

## The reference

The details of each part are in [docs/REFERENCE.md](docs/REFERENCE.md):

- [How a project uses it](docs/REFERENCE.md#how-a-project-uses-it): the shim and the pin
- [The config](docs/REFERENCE.md#the-config): every field, in tables
- [The guard alone](docs/REFERENCE.md#the-guard-alone): taking the guard and nothing else
- [Every tool through the guard](docs/REFERENCE.md#every-tool-through-the-guard)
- [A check's own status, and each refusal counted](docs/REFERENCE.md#a-checks-own-status-and-each-refusal-counted)
- [A ref is judged by the repository](docs/REFERENCE.md#a-ref-is-judged-by-the-repository), and
  [the ref hook](docs/REFERENCE.md#the-ref-hook)
- [What the project's sessions must say](docs/REFERENCE.md#what-the-projects-sessions-must-say): finishing a session
- [Each session's record](docs/REFERENCE.md#each-sessions-record)
- [A role on call](docs/REFERENCE.md#a-role-on-call): the watch
- [Messages between roles](docs/REFERENCE.md#messages-between-roles) and
  [between projects](docs/REFERENCE.md#messages-between-projects)
- [The terminal: tmux or WezTerm](docs/REFERENCE.md#the-terminal-tmux-or-wezterm)
- [Skills shipped to every project](docs/REFERENCE.md#skills-shipped-to-every-project)
- [A role run by pi](docs/REFERENCE.md#a-role-run-by-pi)
- [Tests](docs/REFERENCE.md#tests)

MIT license (`LICENSE`).
