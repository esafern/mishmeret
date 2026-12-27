"""THE ONE READER OF A PROJECT'S MISHMERET CONFIG (design-study/STEP-MISHMERET-MOVE-PLAN.md in Girsa, section 1).

The mechanism names no project. What is the project's - its roles and their colours, the operator's name, the Board's
folder and port, the tmux session, where Claude Code keeps its transcripts, the night run's knobs - is in the
project's `.mishmeret/config.json` (its old home `.claude/mishmeret.json`), read here and nowhere else:

    MISHMERET_CONFIG    the config file's path (the project's shim sets it); unset, `<root>/.mishmeret/config.json`,
                        else `<root>/.claude/mishmeret.json` - the root from $CLAUDE_PROJECT_DIR, else `git rev-parse
                        --show-toplevel` in the current folder
    MISHMERET_<FIELD>   overrides a text or number field (a number field's value read as an int), and
    MISHMERET_NIGHT_<KEY> one key of `night` - no other table's key has a variable

A field missing from the file, but one OPTIONAL names (its reader takes it as off), or one the file has that FIELDS
does not list, is an error (ConfigError) - never a default (LESSONS.md, FLAT COORDINATE KEYS: a loader that raises
over one that returns nothing). The project's shim runs the one
pinned commit its config names, so the code and the config it reads change together, in one commit of the project.

    python3 config.py --shell    prints the fields the shell scripts read, as `NAME=value` lines for `eval`
"""
import json
import os
import re
import shlex
import subprocess
import sys

# EVERY FIELD, AND WHO READS IT (a test fails on a field no module reads: WIRED TO NOTHING). `repository` and
# `mishmeret_commit` are the project's shim's, which finds this code by them.
FIELDS = {
    "repository": str,          # the shim: where to clone Mishmeret from, said in its refusal
    "mishmeret_commit": str,    # the shim: the commit whose pinned tree every hook runs
    "project": str,             # board (a sender's), board_server (the history tab's target), expiring (the UIDs'
                                # host), term.sh (the terminal's title): the project's identity and full name
    "nickname": str,            # board_server, expiring, agents, agents-morning, term.sh (OPTIONAL): the project as a
                                # person reads it - titles, alerts, the window; absent, `project` (nickname(), below)
    "roles": list,              # board, board_server, agents-lib, agents: [{name, short, colour, page_light, page_dark,
                                # corner, tmux, runner (OPTIONAL: "claude", absent, or "pi"), worktrees (OPTIONAL: its
                                # worktrees' paths - each, and the branch checked out there, the role's own), on_call
                                # (OPTIONAL: ON_CALL - started by its work and finished idle; absent, always on),
                                # kind (OPTIONAL: one of KINDS, for a role no key names - kinds(), below)}]
    "page_order": list,         # board_server: the corners' order on the page, by short name
    "operator": str,            # agents (the pane selected last), and the guard and the landing tool when they move
    "board_dir": str,           # board: the Board's record and its files
    "board_port": int,          # board, board_server: the Board's page
    "terminal": str,            # term.sh (OPTIONAL): the session scripts' terminal, one of TERMINALS - tmux when absent
    "background": bool,         # agents, term.sh, finish_hook (OPTIONAL; notes/PLAN-BACKGROUND.md): true, the roles run by
                                # Claude Code run in its background sessions, a pane only showing one; absent, in panes
    "tmux_session": str,        # agents, agents-lib, agents-morning
    "tmux_conf": str,           # agents
    "tmux_socket": str,         # term.sh (OPTIONAL; notes/PLAN-TMUX-SERVERS.md, step 2): the name of the project's own
                                # tmux server (`tmux -L`); absent, tmux's default one, which other projects share
    "transcripts": dict,        # role_usage, agents-lib: each runner's transcripts folder, by its RUNNERS name
    "claude_projects": str,     # transcripts' old name, its `claude` folder: read until both pins and configs move
    "agent_files": str,         # agents: each role's agent file, "{role}" in its place, relative to the root
    "python": str,              # agents-lib: the project's Python, relative to the root
    "launchd_prefix": str,      # agents-morning: the launchd jobs' label prefix
    "state_dir": str,           # agents-morning: its night-run marks, logs and launchd output, relative to the root
    "night": dict,              # agents-morning: the night run's knobs (seconds, tokens)
    "sizes": dict,              # size_report: the start-up documents' limits and homes, the status items', the states'
    "start_reads": dict,        # start_reading_report: the briefs that name a START READS line, the logs never on it
    "effort": dict,             # effort_report: {role: [recommended effort, why]} - the roles whose agent files it reads
    "drafts": dict,             # draft_check_hook: which written files are drafts, the check run on each, its two notes,
                                # its timeout in seconds (under the project's own hook timeout, so it fires first)
    "guard": dict,              # role_guard, time_precommit: the trees only the operator changes, the repositories no
                                # role changes in any tree (`foreign`), the remotes never pushed to, the checks whose
                                # status decides a commit, the pre-commit hook's own path, the refs only their owner
                                # moves (`refs`, OPTIONAL: {ref glob: role}), the hand-over folders whose files and
                                # folders no role changes (`handover`, OPTIONAL: ["~/Downloads"]), the paths no session
                                # reads (`sensitive_paths`, OPTIONAL: ["~/.config/x/token.json"]), the scripts only
                                # their roles run (`scripts`, OPTIONAL: {"tools/x.py": [role, ...]}), a tracked text
                                # file changed by the file tools alone (`tracked_writes`, OPTIONAL: {"generated":
                                # [globs from the repository's top, the files a program writes on purpose]})
    "land": dict,               # land: the role whose code landing names a plan, the verifier a round goes back to, the
                                # lane check it runs, the live ledger, what a review server loads, the gate's lists
    "budget": dict,             # board, statusline: the plan window's percent at which each session is told once
    "expiring": list,           # expiring (board_server's feed): what expires - [{name, who, how, source}]
    "projects": dict,           # board (send --to PROJECT/ROLE) (OPTIONAL): the projects this one talks to -
                                # {"<project>": {"config": its config's path, "accept": [its roles that may send here]}}
    "favicon": str,             # board_server (OPTIONAL): the Board tab's icon, a PNG, its path from the project's root -
                                # Mishmeret's own mem when absent (notes/PLAN-FAVICON.md)
    "cpu_watch": dict,          # cpu_watch (OPTIONAL; notes/PLAN-CPU-WATCH.md): this project runs the machine's one CPU
                                # watch - {"also": ["<project>/<role>", ...], other projects' roles its notices reach}
    "slots": int,               # slots (OPTIONAL; notes/PLAN-JOB-SLOTS.md): how many busy processes the heavy jobs of
                                # this machine may run at once; absent, its cores less 6
    "fence": dict,              # hand (OPTIONAL; notes/PLAN-FENCE.md): {"hand": [the roles whose sessions write the
                                # Board through hand.py, each by a door of its own], "roles": [those of them that run
                                # inside a fence (fence.py); absent, none]}
}
GUARD = {"homes": str, "fallback_roots": list, "trees": list, "foreign": list, "retired_remotes": list, "checks": list,
         "precommit": str, "refs": dict, "main": str, "tools": dict, "handover": list, "sensitive_paths": list,
         "scripts": dict, "tracked_writes": dict,
         "push_check": str}     # the push hook's (OPTIONAL; notes/PLAN-PUSH-HOOK.md): the project's own push check, a
                                # path from the main clone's top - run after Mishmeret's, it can only add a refusal
LAND = {"planned": str, "verifier": str, "lane_check": str, "ledger": str, "server": dict, "gate_sets": dict,
        "gate_env": dict, "hand_run": dict, "gate_timeout": int, "verdict": bool}
SERVER = {"entry": str, "folders": list, "page": str}
# WHAT ONLY SOME PROJECTS HAVE - a Python for the tmux roles, drafts, a list of corpus homes, a pre-commit hook, a live
# ledger, a review server (girsa-architect, MISHMERET-OWN-CLAUDE-ARCHITECT.md in Girsa, 3: a required field only one
# project can fill is that project's field in Mishmeret's code), and repositories no role changes (girsa-verifier's
# review of that plan: a project's config then gains no field at its pin bump). Absent, its reader takes it as off.
# THE PARTS A PROJECT MAY LEAVE OUT (notes/PLAN-GUARD-ONLY.md): the guard needs only the project, its roles' names and
# its operator. Each part is what one reader needs together, all its fields or none (girsa-architect's answer, Q1);
# a read of a field of an absent part stops with that part's sentence, naming the module that read it (Config), never
# a KeyError - so this table is the one list of who needs what. `"land" in cfg` asks whether a part is there. A role's
# drawing keys (DRAWN) go with the Board or the sessions.
PARTS = {"board": ("board_dir", "board_port", "page_order", "budget"),
         "sessions": ("tmux_session", "tmux_conf", "transcripts", "agent_files", "launchd_prefix", "state_dir",
                      "night"),
         "sizes": ("sizes",), "start_reads": ("start_reads",), "effort": ("effort",),
         "landing": ("land",)}
PART_OF = {f: part for part, fields in PARTS.items() for f in fields}
# THE PARTS THE SHARED BRIEF CORE NEEDS (notes/PLAN-CORE-GATE.md; mishmeret-architect's condition 1): its text sends
# every role to board.py and land.py, the watch's ring and its START READS line - so where one is lacking, no reader
# (the linker, the hand-back, the report, setup) gives a project the core (mishmeret-verifier's MEDIUM 1, #1533)
CORE_PARTS = ("board", "landing", "sessions", "start_reads")
DRAWN = ("short", "colour", "page_light", "page_dark", "corner", "tmux")
OPTIONAL = {"python", "drafts", "guard.homes", "guard.precommit", "guard.foreign", "land.ledger", "land.server",
            "land.gate_timeout", "land.verdict", "night.finish_command", "night.finish_exit_command", "night.finish_pause", "expiring", "roles.runner", "guard.refs",
            "roles.worktrees", "roles.on_call", "roles.kind", "roles.branches",
            "guard.main", "guard.tools", "claude_projects", "guard.fallback_roots",
            "guard.trees", "projects", "favicon", "guard.handover", "guard.sensitive_paths", "guard.scripts",
            "guard.tracked_writes", "guard.push_check",
            "guard.retired_remotes", "guard.checks", "terminal", "background", "nickname", "cpu_watch", "slots", "fence",
            "tmux_socket",
            *(f for fields in PARTS.values() for f in fields),
            *("roles." + k for k in DRAWN)}
# WHAT EXPIRES (notes/PLAN-EXPIRING.md): each item's keys, and each source's kind with the kinds of its value -
# expiring.READERS reads one each (a test holds the two to one list); a name given twice is refused (girsa-architect:
# its events' UIDs would be one)
EXPIRING = {"name": str, "who": str, "how": str, "source": dict}
SOURCES = {"date": (str, type(None)), "jwt": (list,), "tls": (str,)}
# THE PROJECT'S OWN TWO COMMANDS THAT END A SESSION, never a name written in a script (the reviewer, 2026-11-10: a
# session finishes, "land" is a change reaching main; "add finish-and-exit and have the night run use that"):
# `finish_command`, after which the role is started again in its pane - the morning run types it; and
# `finish_exit_command`, after which nothing is started - the night run types it. OPTIONAL: a project with no role in
# tmux has neither run and no such command (Mishmeret's own); the run that finds its command absent stops and says so.
# `landed_quiet` keeps its name: Mishmeret pins itself, so a required key renamed here could not be committed - the
# pinned reader refuses the new config, this one the old.
# `finish_pause` (message #74; notes/PLAN-TIME-AND-CORNERS.md, item 8): seconds a day's finish waits before its /clear,
# so its closing message can be read; absent, agents.sh's 120; 0, none. Optional, so no pinned reader refuses it.
NIGHT = {"check_every": int, "you_idle": int, "role_idle": int, "landed_quiet": int, "poll": int,
         "context_limit": int, "gap": int, "finish_command": str, "finish_exit_command": str, "finish_pause": int}
# the reports' tables, each key required and no other (as NIGHT); a value is checked by its kind, and `files` (a path:
# [limit in bytes, where a whole block goes]) and `effort` ({role: [level, why]}) row by row
SIZES = {"warn_percent": int, "files": dict, "status_file": str, "item_pattern": str, "item_limit": int,
         "item_home": str, "state_files": str, "state_limit": int, "state_home": str}
START_READS = {"briefs": str, "logs": list}
BUDGET = {"warn_percent": int}
DRAFTS = {"pattern": str, "check": str, "passed": str, "failed": str, "timeout": int}
ROLE_KEYS = {"name": str, "short": str, "colour": str, "page_light": str, "page_dark": str, "corner": bool,
             "tmux": bool, "runner": str, "worktrees": list, "on_call": dict, "kind": str,
             "branches": list}      # the first letters of its branches' names, for its fence; absent, its own name
# A ROLE'S KINDS (notes/PLAN-BRIEF-CORE.md item 3; mishmeret-architect's condition 6): the shared core's sections, one
# file each under mishmeret/briefs/. The keys give them - the operator, land.verifier, land.planned, in this order, so a
# role two name is both (Norm's operator is its verifier) - and a role they do not name may write its OPTIONAL `kind`
KINDS = ("operator", "verifier", "builder", "architect")
# A ROLE STARTED AND FINISHED BY ITS OWN POLICY (notes/PLAN-RELATIONSHIPS.md step 2; the reviewer, 2026-11-30, for every
# project): OPTIONAL `on_call` - absent, the role is always on. `idle`, the seconds idle after which it is finished (as
# the night run's knobs) - its cap; `percentile` (OPTIONAL, 50-99), the limit the smaller of the cap and that
# percentile of the role's idle waits once it has ten (role_usage.request_waits; notes/PLAN-IDLE-LIMIT.md, Board #37 A:
# "mean" is retired, refused at load); `morning`, started by the morning start; `with`, another role it is started with
# once per that role's session (girsa-architect's D6: one object, its keys composing)
ON_CALL = {"idle": (int,), "percentile": (int,), "morning": (bool,), "with": (str,)}
# WHAT STARTS A ROLE (notes/PLAN-PI-ROLE.md): Claude Code, absent or "claude"; or pi, guarded by mishmeret/pi_guard.ts.
# A pin older than this commit refuses the key (its role keys are exact): it is named with the pin bump that brings it
RUNNERS = ("claude", "pi")
# WHERE THE SESSIONS RUN (notes/PLAN-TERMINAL-ADAPTER.md): tmux, or WezTerm - which runs on Windows too; term.sh holds
# each one's form of every terminal step, and the session part keeps tmux's names for both (girsa-architect's Q1).
# Each with the variable that names a session's own pane in its environment, for the Stop hook (finish_hook.py;
# girsa-verifier's MEDIUM 1 on the build: it read TMUX_PANE alone). A pin older than this commit refuses `terminal`.
TERMINALS = {"tmux": "TMUX_PANE", "wezterm": "WEZTERM_PANE"}


class ConfigError(Exception):
    pass


class Config(dict):
    """The loaded config: a read (`[]` or `.get`) of a field of a part the project left out raises that part's
    sentence, naming the module that read it."""

    def _absent(self, field):
        frame = sys._getframe(2)
        while frame and os.path.basename(frame.f_code.co_filename) == "config.py":   # this file's own helpers
            frame = frame.f_back
        # no caller outside this file: run as `config.py --shell`, its one script use
        who = os.path.basename(frame.f_code.co_filename) if frame else "the session scripts (config.py --shell)"
        part = PART_OF[field]
        return ConfigError(f"{path()}: this project's config has no {part} part ({', '.join(PARTS[part])}) - {who} "
                           "needs it")

    def __getitem__(self, field):
        if field in PART_OF and field not in self:
            raise self._absent(field)
        return dict.__getitem__(self, field)

    def get(self, field, default=None):
        if field in PART_OF and field not in self:
            raise self._absent(field)
        return dict.get(self, field, default)


def root():
    """The project's repository root: the config file's folder's parent (`<root>/.mishmeret/config.json`, or
    `<root>/.claude/mishmeret.json`)."""
    return os.path.dirname(os.path.dirname(os.path.abspath(path())))


def path():
    p = os.environ.get("MISHMERET_CONFIG")
    if p:
        return p
    top = os.environ.get("CLAUDE_PROJECT_DIR")
    if not top:
        out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if out.returncode != 0:
            raise ConfigError("MISHMERET_CONFIG is not set and the current folder is in no git repository")
        top = out.stdout.strip()
    new = os.path.join(top, ".mishmeret", "config.json")
    return new if os.path.exists(new) else os.path.join(top, ".claude", "mishmeret.json")


ROLE_VARS = ("MISHMERET_ROLE", "CLAUDE_CODE_AGENT")     # Mishmeret's own name, then Claude Code's


def session_role(env=None):
    """The session's role as its environment names it (land.py, board.py, finish_hook, effort_report, the ref hook -
    never the Bash guard, whose role is the hook input's `agent_type`: an environment is inherited by a nested run):
    MISHMERET_ROLE, else CLAUDE_CODE_AGENT; None when neither. The two set and differing name no role - a name no
    role has, naming both."""
    env = os.environ if env is None else env
    named = {v: env[v] for v in ROLE_VARS if env.get(v)}
    if len(set(named.values())) > 1:
        return "a session whose " + " and ".join(f"{v} ({r})" for v, r in named.items()) + " differ"
    return next(iter(named.values()), None)


def _typed(name, want, value, where, from_env=False):
    if want is int and from_env:
        try:
            return int(value)
        except ValueError:
            raise ConfigError(f"{where}: {name} must be a whole number, not {value!r}") from None
    if not isinstance(value, want) or (want is int and isinstance(value, bool)):
        raise ConfigError(f"{where}: {name} must be {want.__name__}, not {type(value).__name__}")
    return value


def _exact(have, want, where, prefix=""):
    """`have`'s keys are `want`'s, but an OPTIONAL one (named `prefix` + key) may be absent."""
    missing = sorted(k for k in set(want) - set(have) if prefix + k not in OPTIONAL)
    unknown = sorted(set(have) - set(want))
    if missing or unknown:
        raise ConfigError(f"{where}: " + "; ".join(
            ([f"missing {', '.join(missing)}"] if missing else []) + ([f"unknown {', '.join(unknown)}"] if unknown else [])))


_LOADED = {}


def load(p=None):
    """The config, every field checked, the MISHMERET_<FIELD> overrides applied as the environment stands NOW - the
    file is read once per process and path, the overrides on every call (a process that sets one later sees it)."""
    p = p or path()
    if p not in _LOADED:
        try:
            with open(p, encoding="utf-8") as fh:
                _LOADED[p] = json.load(fh)
        except (OSError, ValueError) as e:
            raise ConfigError(f"{p}: {e}") from None
    raw = _LOADED[p]
    if not isinstance(raw, dict):
        raise ConfigError(f"{p}: not a table of fields")
    _exact(raw, FIELDS, p)
    cfg = {}
    for name, want in FIELDS.items():
        env = os.environ.get("MISHMERET_" + name.upper()) if want in (str, int) else None
        if name not in raw and env is None:     # an OPTIONAL field the project has not (_exact let only those through)
            continue
        cfg[name] = _typed(name, want, raw[name] if env is None else env, p, from_env=env is not None)
    if "claude_projects" in cfg:                # the old name, read as the new until both configs move
        if "transcripts" in cfg:
            raise ConfigError(f"{p}: claude_projects is transcripts' old name - give transcripts alone")
        cfg["transcripts"] = {"claude": cfg.pop("claude_projects")}
    if "transcripts" in cfg and not (set(cfg["transcripts"]) <= set(RUNNERS)
                                     and all(isinstance(v, str) and v for v in cfg["transcripts"].values())):
        raise ConfigError(f"{p}: transcripts gives a runner of {', '.join(RUNNERS)} its folder, by the runner's name")
    for part, fields in PARTS.items():
        have = [f for f in fields if f in cfg]
        if have and len(have) != len(fields):
            raise ConfigError(f"{p}: the {part} part is all its fields or none - it has {', '.join(have)}, lacks "
                              + ", ".join(f for f in fields if f not in cfg))
    if "night" in cfg:
        _exact(cfg["night"], NIGHT, p + ": night", "night.")
        night = {}
        for k, t in NIGHT.items():
            env = os.environ.get(f"MISHMERET_NIGHT_{k.upper()}")
            if k not in cfg["night"] and env is None:     # an OPTIONAL command the project has not
                continue
            night[k] = _typed("night." + k, t, cfg["night"][k] if env is None else env, p, from_env=env is not None)
        cfg["night"] = night
    if cfg.get("terminal", "tmux") not in TERMINALS:
        raise ConfigError(f"{p}: terminal must be one of {', '.join(TERMINALS)}, not {cfg['terminal']!r}")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", cfg.get("tmux_socket", "x")) or cfg.get("tmux_socket") in ("default", ".", ".."):
        raise ConfigError(f"{p}: tmux_socket is a name of letters, digits, _ . and -, and not \"default\", tmux's own - "
                          f"not {cfg['tmux_socket']!r}")
    if cfg.get("nickname") == "":
        raise ConfigError(f"{p}: nickname must not be empty - leave it out for the project's own name")
    drawn = "board_dir" in cfg or "tmux_session" in cfg
    for i, r in enumerate(cfg["roles"]):
        if not isinstance(r, dict):
            raise ConfigError(f"{p}: roles[{i}] is not a table")
        _exact(r, ROLE_KEYS, f"{p}: roles[{i}]", "roles.")
        for k, t in ROLE_KEYS.items():
            if k in r:
                _typed(f"roles[{i}].{k}", t, r[k], p)
        if not all(isinstance(b, str) and re.fullmatch(r"[\w.-]+", b) for b in r.get("branches", [r.get("name", "x")])):
            raise ConfigError(f"{p}: roles[{i}].branches are the first letters of its branches' names, plain words")
        if r.get("runner", "claude") not in RUNNERS:
            raise ConfigError(f"{p}: roles[{i}].runner must be one of {', '.join(RUNNERS)}, not {r['runner']!r}")
        # NO DEFAULT FOLDER (mishmeret-architect's condition 7 on notes/PLAN-PI-PIECE2.md): a folder guessed where the
        # runner does not write would show the role at nothing, in silence
        if "transcripts" in cfg and r.get("runner", "claude") not in cfg["transcripts"]:
            raise ConfigError(f"{p}: transcripts gives no folder for {r.get('runner', 'claude')}, which "
                              f"{r.get('name', f'roles[{i}]')} runs")
        if not drawn:
            continue
        if any(k not in r for k in DRAWN):
            raise ConfigError(f"{p}: roles[{i}] needs {', '.join(DRAWN)} - the Board and the sessions draw each role")
        # a colour is "" only where the role is not drawn: no tmux pane, no corner on the page
        for k, used in (("colour", r["tmux"]), ("page_light", r["corner"]), ("page_dark", r["corner"])):
            if bool(r[k]) != used:
                raise ConfigError(f"{p}: roles[{i}].{k} must be " + ("a colour" if used else '"" (the role is not drawn)'))
    if drawn and len({r["short"] for r in cfg["roles"]}) != len(cfg["roles"]):
        raise ConfigError(f"{p}: each role's short name must be its own")
    if "page_order" in cfg and sorted(cfg["page_order"]) != sorted(r["short"] for r in cfg["roles"] if r["corner"]):
        raise ConfigError(f"{p}: page_order must name each role with a corner once, by its short name")
    if cfg["operator"] not in {r["name"] for r in cfg["roles"]}:
        raise ConfigError(f"{p}: operator {cfg['operator']!r} is not one of the roles")
    for field, keys in (("sizes", SIZES), ("start_reads", START_READS), ("drafts", DRAFTS), ("guard", GUARD),
                        ("land", LAND), ("budget", BUDGET), ("land.server", SERVER)):
        parent, _, key = field.rpartition(".")
        table = (cfg.get(parent, {}) if parent else cfg).get(key)
        if table is None:                       # an OPTIONAL table absent
            continue
        _exact(table, keys, f"{p}: {field}", prefix=field + ".")
        for k, t in keys.items():
            if k in table:
                _typed(f"{field}.{k}", t, table[k], p)
    # whose a ref or a worktree is (notes/PLAN-PROTECTED-REFS.md): a role of this config, a path a string
    for pattern, owner in cfg["guard"].get("refs", {}).items():
        if owner not in {r["name"] for r in cfg["roles"]}:
            raise ConfigError(f"{p}: guard.refs gives {pattern!r} to {owner!r}, which is not one of the roles")
        if not pattern.startswith("refs/"):         # the ref hook reads only what git writes under refs/
            raise ConfigError(f"{p}: guard.refs names {pattern!r}: a ref's full name, `refs/...`")
    for name, other in cfg.get("projects", {}).items():     # notes/PLAN-RELATIONSHIPS.md step 4 (#336 B)
        if not (isinstance(other, dict) and set(other) == {"config", "accept"} and isinstance(other["config"], str)
                and other["config"] and isinstance(other["accept"], list)
                and all(isinstance(r, str) and r for r in other["accept"])) or name == cfg["project"]:
            raise ConfigError(f"{p}: projects.{name} is another project's {{\"config\": its config's path, \"accept\": "
                              "[its roles that may send here]}")
    also = cfg.get("cpu_watch", {"also": []})       # notes/PLAN-CPU-WATCH.md: each a role of a project in `projects`
    if not (isinstance(also, dict) and set(also) == {"also"} and isinstance(also["also"], list) and all(
            isinstance(a, str) and a.count("/") == 1 and a.split("/")[0] in cfg.get("projects", {}) and a.split("/")[1]
            for a in also["also"])):
        raise ConfigError(f"{p}: cpu_watch is {{\"also\": [\"<project>/<role>\", ...]}}, each project one of "
                          "`projects`")
    if cfg.get("slots", 1) < 1:
        raise ConfigError(f"{p}: slots must be 1 or more, not {cfg['slots']}")
    fence, names = cfg.get("fence", {"hand": []}), {r["name"] for r in cfg["roles"]}      # notes/PLAN-FENCE.md
    if not (isinstance(fence, dict) and set(fence) - {"roles"} == {"hand"} and isinstance(fence["hand"], list)
            and all(isinstance(r, str) and r in names for r in fence["hand"])):
        raise ConfigError(f"{p}: fence is {{\"hand\": [roles of this config], \"roles\": [those inside a fence]}}")
    # inside a fence the Board's record is closed: a role with no door could write nothing
    if not isinstance(fence.get("roles", []), list) or [r for r in fence.get("roles", []) if r not in fence["hand"]]:
        raise ConfigError(f"{p}: fence.roles are roles that fence.hand names too: each writes by its door")
    for pattern, owners in cfg["guard"].get("tools", {}).items():     # notes/PLAN-EVERY-TOOL.md: ["*"] every role
        if not (isinstance(owners, list) and owners
                and (owners == ["*"] or set(owners) <= {r["name"] for r in cfg["roles"]})):
            raise ConfigError(f"{p}: guard.tools gives {pattern!r} to {owners!r}: a list of the roles, or [\"*\"]")
    # THE GUARD KEYS (notes/PLAN-GUARD-KEYS.md): a secret is a path, a script a path from the repository's root with no
    # `..` (mishmeret-architect's condition 7), run by roles of this config
    if not all(isinstance(s, str) and s for s in cfg["guard"].get("sensitive_paths", [])):
        raise ConfigError(f"{p}: guard.sensitive_paths must be a list of paths")
    for script, owners in cfg["guard"].get("scripts", {}).items():
        if (not script or os.path.isabs(script) or script.startswith("~") or ".." in script.replace("\\", "/").split("/")
                or not (isinstance(owners, list) and owners and set(owners) <= {r["name"] for r in cfg["roles"]})):
            raise ConfigError(f"{p}: guard.scripts gives {script!r} to {owners!r}: a path from the repository's root, "
                              "with no `..`, and a list of the roles")
    for i, r in enumerate(cfg["roles"]):
        if not all(isinstance(w, str) and w for w in r.get("worktrees", [])):
            raise ConfigError(f"{p}: roles[{i}].worktrees must be a list of paths")
        oc = r.get("on_call")
        if oc is not None:
            bad = sorted(set(oc) - set(ON_CALL)) or [k for k, ts in ON_CALL.items() if k in oc and (
                not isinstance(oc[k], ts) or (isinstance(oc[k], bool) and bool not in ts))]
            idle, pct = oc.get("idle"), oc.get("percentile", 95)
            if bad or not (isinstance(idle, int) and idle > 0) or not 50 <= pct <= 99:
                retired = " - \"mean\" is retired: the cap in seconds, and a percentile of the waits" \
                    if idle == "mean" else (f" - not {bad[0]!r}" if bad else "")
                raise ConfigError(f"{p}: roles[{i}].on_call is {{\"idle\": seconds}} with \"percentile\": 50-99, "
                                  "\"morning\": true|false and \"with\": a role, as it needs" + retired)
            if oc.get("with") is not None and oc["with"] not in {x["name"] for x in cfg["roles"]} - {r["name"]}:
                raise ConfigError(f"{p}: roles[{i}].on_call.with names {oc['with']!r}, not another of the roles")
            if not r.get("tmux"):
                raise ConfigError(f"{p}: roles[{i}] is on call, so it needs a pane to be started in (\"tmux\": true)")
    for k in ("planned", "verifier") if "land" in cfg else ():
        if cfg["land"][k] not in {r["name"] for r in cfg["roles"]}:
            raise ConfigError(f"{p}: land.{k} {cfg['land'][k]!r} is not one of the roles")
    if "land" in cfg and ("landing" not in cfg["land"]["gate_sets"]
                          or not set(cfg["land"]["gate_env"]) <= set(cfg["land"]["gate_sets"])):
        raise ConfigError(f"{p}: land.gate_sets must hold `landing`, and land.gate_env name only its sets")
    for i, r in enumerate(cfg["roles"]):
        if "kind" not in r:
            continue
        if r["kind"] not in KINDS:
            raise ConfigError(f"{p}: roles[{i}].kind must be one of {', '.join(KINDS)}, not {r['kind']!r}")
        if _keyed_kinds(cfg, r["name"]):        # one answer, never two: the keys' kind is not written again
            raise ConfigError(f"{p}: roles[{i}].kind - {r['name']} is {' and '.join(_keyed_kinds(cfg, r['name']))} "
                              "by the config's keys (operator, land.verifier, land.planned); leave `kind` out")
    if "budget" in cfg and not 0 < cfg["budget"]["warn_percent"] <= 100:
        raise ConfigError(f"{p}: budget.warn_percent must be 1 to 100, not {cfg['budget']['warn_percent']}")
    if "sizes" in cfg:
        _rows(cfg["sizes"]["files"], (int, str), f"{p}: sizes.files")
    if "effort" in cfg:
        _rows(cfg["effort"], (str, str), f"{p}: effort")
    _expiring(cfg.get("expiring", []), p)
    return Config(cfg)


def _expiring(items, p):
    """Each item its four keys and one source of SOURCES; no name twice."""
    names = []
    for i, it in enumerate(items):
        where = f"{p}: expiring[{i}]"
        if not isinstance(it, dict):
            raise ConfigError(f"{where} is not a table")
        _exact(it, EXPIRING, where)
        for k, t in EXPIRING.items():
            _typed(f"expiring[{i}].{k}", t, it[k], p)
        kind, value = next(iter(it["source"].items())) if len(it["source"]) == 1 else (None, None)
        if kind not in SOURCES or not isinstance(value, SOURCES[kind]) or (
                kind == "jwt" and not (len(value) >= 2 and all(isinstance(k, str) for k in value))):
            raise ConfigError(f"{where}.source must be one of {{\"date\": DATE or null}}, {{\"jwt\": [FILE, KEY, ...]}} "
                              f"or {{\"tls\": HOST}}, not {it['source']!r}")
        names.append(it["name"])
    twice = sorted({n for n in names if names.count(n) > 1})
    if twice:
        raise ConfigError(f"{p}: expiring names {', '.join(map(repr, twice))} more than once")


def _rows(table, kinds, where):
    """Each value of `table` a list of `kinds`, in order: a file's [limit, home], a role's [effort, why]."""
    for key, row in table.items():
        if not (isinstance(row, list) and len(row) == len(kinds) and all(
                isinstance(v, t) and not isinstance(v, bool) for v, t in zip(row, kinds))):
            raise ConfigError(f"{where}: {key} must be [" + ", ".join(t.__name__ for t in kinds) + f"], not {row!r}")


def expand(p, base=None):
    """A config path: `~` expanded; a relative one taken from `base`, else the project's root."""
    p = os.path.expanduser(p)
    return p if os.path.isabs(p) else os.path.join(base or root(), p)


def main_clone(repo):
    """The main clone's folder - the parent of git's common dir - since every role starts there, a worktree's report
    included (girsa-verifier's LOW on 9ccbdf2b: from a worktree the memory index was left out); `repo` when not git."""
    out = subprocess.run(["git", "-C", repo, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                         capture_output=True, text=True)
    return os.path.dirname(out.stdout.strip()) if out.returncode == 0 else repo


# how a fault in the local file is mended: the guard refuses every role's file tools until it is, the operator's too
FOREIGN_MEND = "take the file away with `rm`, then write it again"


def foreign_local(p=None):
    """(its entries, its path): `guard.foreign` entries kept on this machine alone (notes/PLAN-FOREIGN-LOCAL.md; Board
    #100 A), added to those of the config `p`, never in their place. ONE FILE PER REPOSITORY: beside the MAIN CLONE's
    config, whichever worktree's config was read - beside a worktree's it would be missed, and a miss says nothing."""
    p = os.path.abspath(p or path())
    top = os.path.dirname(os.path.dirname(p))
    at = os.path.join(main_clone(top), os.path.splitext(os.path.relpath(p, top))[0] + ".local.json")
    if not os.path.lexists(at):
        return (), at
    try:
        with open(at, encoding="utf-8") as fh:
            raw = json.load(fh)
    except (OSError, ValueError) as e:
        raise ConfigError(f"{at}: {e} - {FOREIGN_MEND}") from None
    entries = raw["guard"].get("foreign") if isinstance(raw, dict) and isinstance(raw.get("guard"), dict) else None
    if raw != {"guard": {"foreign": entries}} or not isinstance(entries, list) or not all(
            isinstance(e, str) and os.path.isabs(os.path.expanduser(e)) for e in entries):
        raise ConfigError(f'{at}: it holds {{"guard": {{"foreign": [paths]}}}} and nothing else, each path from / '
                          f"or ~ - {FOREIGN_MEND}")
    return tuple(entries), at


def transcripts(tree, runner="claude"):
    """A runner's folder for the sessions started in `tree`, under the config's transcripts' folder for it. Claude Code's:
    the tree's absolute path with every character but a letter or digit made "-" - the one rule (the audit's item 5:
    three, which disagreed for a path holding "_" or a transcripts folder of the project's own). pi's: "--", the path
    with its leading / dropped and every / \\ : made "-", "--" (pi 1.8.0's session-manager.js:296, its path resolved but
    no link followed)."""
    tree = os.path.abspath(tree)
    name = ("--" + re.sub(r"[/\\:]", "-", re.sub(r"^[/\\]", "", tree)) + "--" if runner == "pi"
            else re.sub(r"[^A-Za-z0-9]", "-", tree))
    return os.path.join(expand(load()["transcripts"][runner]), name)


def _keyed_kinds(cfg, role):
    """The kinds the config's keys give `role`, in KINDS' order."""
    land = cfg["land"] if "land" in cfg else {}       # a part's absence is no fault here (Config.get raises on it)
    return [k for k, named in (("operator", cfg.get("operator")), ("verifier", land.get("verifier")),
                               ("builder", land.get("planned"))) if named == role]


def kinds(role, cfg=None):
    """`role`'s kinds: those the keys give it, else its own `kind`, else none."""
    cfg = load() if cfg is None else cfg
    own = [r.get("kind") for r in cfg["roles"] if r["name"] == role and r.get("kind")]
    return _keyed_kinds(cfg, role) or own


def lacking(parts, cfg):
    """The parts of `parts` the config `cfg` lacks - a part is all its fields or none, so its first field says."""
    return [p for p in parts if PARTS[p][0] not in cfg]


def no_core(cfg=None):
    """The one line handed in place of the shared core where the config lacks a part it needs (CORE_PARTS), or None."""
    gone = lacking(CORE_PARTS, load() if cfg is None else cfg)
    return (f"No shared core for this project: its config lacks the {', '.join(gone)} "
            f"part{'s' if len(gone) > 1 else ''} the core needs (config.CORE_PARTS) - nothing more to read.") \
        if gone else None


def core_parts(role, core_dir, cfg=None):
    """The shared core's parts `role` is handed (notes/PLAN-BRIEF-CORE.md; mishmeret-architect's condition 4 on rule
    reach 7, #1400): ([(what, file name)] of core.md and each of its kinds' files `core_dir` holds, [its kinds with no
    file there]); ([], []) where `core_dir` has no core.md, or the config lacks a part the core needs. board_hook's
    --core hands them back and the miss rows' rule list reads their heads - one list for both."""
    cfg = load() if cfg is None else cfg
    if lacking(CORE_PARTS, cfg) or not os.path.isfile(os.path.join(core_dir, "core.md")):
        return [], []
    ks = kinds(role, cfg)
    has = [k for k in ks if os.path.isfile(os.path.join(core_dir, f"{k}.md"))]
    return [("The shared core", "core.md")] + [(f"Your {k} section", f"{k}.md") for k in has], \
        [k for k in ks if k not in has]


def brief_file(pattern, role, root):
    """`role`'s brief: of the files the briefs' glob `pattern` finds under `root`, the one named the role or ending
    `-<role>` (a second session's `agent_type` is its role); None for none or two."""
    import glob
    found = [p for p in glob.glob(os.path.join(root, pattern))
             if os.path.basename(p)[:-3] == role or os.path.basename(p)[:-3].endswith("-" + role)]
    return found[0] if len(found) == 1 else None


def role_names(**only):
    """The roles' names in the config's order; `tmux=True` or `corner=True` keeps those alone."""
    return [r["name"] for r in load()["roles"] if all(r.get(k) == v for k, v in only.items())]


def fenced_claude(cfg, state):
    """The Claude Code roles that a start puts inside a fence, each in a home of its own, which no SendMessage reaches
    (notes/PLAN-FENCE-HOMES.md, 47): `fence.roles`, none after `agents.sh --restart --no-fence`. `state`: its folder."""
    inside = (cfg.get("fence") or {}).get("roles", ())
    if not inside or not state or os.path.exists(os.path.join(state, "no-fence")):
        return set()
    return {r["name"] for r in cfg["roles"] if r["name"] in inside and r.get("runner", "claude") == "claude"}


def other_project(name):
    """Another project's Board, as this project's `projects` names it (notes/PLAN-RELATIONSHIPS.md step 4, #336 B):
    {"board_dir": its folder, "accept": the roles of THIS project it accepts, "roles": its roles' names, "rings": its
    watch's rings.txt or None (notes/PLAN-CROSS-SEND.md: a relative state_dir under its root, the folder holding its
    `.mishmeret/` or `.claude/`, as its own board.ringing() reads it under its main clone), "fenced": those of its
    roles that no SendMessage reaches, "homes": the folder of its roles' homes, or None, "slots": its `slots`, or None
    (slots.py)}. ITS CONFIG IS READ RAW, for those alone, never through load() (girsa-architect's D4): load() puts this
    process's MISHMERET_<FIELD> over the file, so a sender's MISHMERET_BOARD_DIR would put the message on the sender's
    own Board; and it refuses a key its pin does not know, so a project on an older pin could not read a newer one's.
    Raises ConfigError."""
    mine = load()
    entry = mine.get("projects", {}).get(name)
    if entry is None:
        raise ConfigError(f"this project's config names no project {name!r} in `projects`")
    path = expand(entry["config"])
    try:
        with open(path, encoding="utf-8") as fh:
            raw = json.load(fh)
        folder = os.path.expanduser(raw["board_dir"])   # as that project's own board.board_dir() reads it (#3791 LOW 1)
        accept = (raw.get("projects") or {}).get(mine["project"], {}).get("accept", [])
        roles = [r["name"] for r in raw["roles"]]
        state = raw.get("state_dir")
        state = os.path.join(os.path.dirname(os.path.dirname(path)), os.path.expanduser(state)) \
            if isinstance(state, str) and state else None
        rings, fenced = state and os.path.join(state, "rings.txt"), fenced_claude(raw, state)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        raise ConfigError(f"{path}: {name}'s config could not be read for its Board ({type(e).__name__}: {e})") from None
    return {"board_dir": folder, "accept": [r for r in accept if isinstance(r, str)], "roles": roles, "rings": rings,
            "fenced": fenced, "homes": state and os.path.join(state, "homes"), "slots": raw.get("slots")}


def neighbor_secrets(name):
    """The `guard.sensitive_paths` of the project `name` in `projects`, read raw as other_project reads, and nothing else
    of its config: a fault elsewhere in it leaves its list whole. While the file is gone, half written or its list is no
    list of paths, that of the newest commit of its HEAD that touched the path and reads
    (notes/design/secrets-build-2026-12-27.md, conditions 8-9). With none of these it raises ConfigError."""
    def listed(text):
        got = (json.loads(text).get("guard") or {}).get("sensitive_paths", [])
        if not (isinstance(got, list) and all(isinstance(s, str) and s for s in got)):
            raise ValueError("guard.sensitive_paths is no list of paths")
        return got
    path = expand(load()["projects"][name]["config"])
    try:
        with open(path, encoding="utf-8") as fh:
            return listed(fh.read())
    except (OSError, ValueError, TypeError, AttributeError) as e:
        why = f"{type(e).__name__}: {e}"
    top = os.path.dirname(path)
    while not os.path.isdir(top):               # its folder may be gone too
        top = os.path.dirname(top)
    at = "./" + os.path.relpath(path, top)
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}     # the caller's name no other repository
    git = lambda *a: subprocess.run(["git", "-C", top, *a], capture_output=True, text=True, timeout=3, env=env).stdout
    try:
        for sha in git("log", "-5", "--format=%H", "HEAD", "--", at).split():
            try:
                return listed(git("show", f"{sha}:{at}"))
            except (ValueError, TypeError, AttributeError):
                continue                        # the commit that took it away, or one that broke it
    except (OSError, subprocess.SubprocessError):
        pass
    raise ConfigError(f"{path}: {name}'s list of secrets could not be read ({why}), nor from its last commits")


# The shell scripts' names for the fields they read: field, its variable, how its value is written.
SHELL = (("project", "MM_PROJECT", str), ("tmux_session", "MM_SESSION", str), ("tmux_conf", "MM_TMUX_CONF", expand),
         ("python", "MM_PYTHON", expand), ("agent_files", "MM_AGENT_FILES", str),
         ("launchd_prefix", "MM_LAUNCHD_PREFIX", str), ("state_dir", "MM_STATE_DIR", expand),
         ("operator", "MM_OPERATOR_ROLE", str), ("terminal", "MM_TERMINAL", str),
         ("tmux_socket", "MM_TMUX_SOCKET", str))


def nickname(cfg):
    """The project as a person reads it (notes/PLAN-WINDOW-TITLE.md): the config's `nickname`, else its `project`."""
    return cfg.get("nickname") or cfg["project"]


def shell():
    """The fields the shell scripts read, as `NAME=value` lines (each value quoted for the shell): SHELL's, the root,
    the roles tmux starts in the config's order (MM_ROLES) and in the page's (MM_LAYOUT: tmux tiles its panes in the
    order they are made, as the page draws its corners), each one's colour (MM_COLOURS, `name=colour` words), and the
    night run's knobs."""
    cfg = load()
    cfg["tmux_session"]                     # the session scripts' part, read first: absent, they stop here
    tmux = [r for r in cfg["roles"] if r["tmux"]]
    by_short = {r["short"]: r for r in tmux}
    pairs = [("MM_ROOT", root())] + [(var, how(cfg[field]) if field in cfg else "") for field, var, how in SHELL]
    pairs.append(("MM_NICKNAME", nickname(cfg)))
    pairs.append(("MM_ROLES", " ".join(r["name"] for r in tmux)))
    order = cfg["page_order"] if "page_order" in cfg else list(by_short)    # no Board: the config's own order
    pairs.append(("MM_LAYOUT", " ".join(by_short[s]["name"] for s in order if s in by_short)))
    pairs.append(("MM_COLOURS", " ".join(f"{r['name']}={r['colour']}" for r in tmux)))
    pairs.append(("MM_PI_ROLES", " ".join(r["name"] for r in tmux if r.get("runner") == "pi")))
    # the roles that run in Claude Code's background sessions (background.py): pi has none
    pairs.append(("MM_BACKGROUND", " ".join(r["name"] for r in tmux if r.get("runner") != "pi")
                  if cfg.get("background") else ""))
    # the roles the morning start leaves to their work: on call, not `morning` (notes/PLAN-RELATIONSHIPS.md step 2)
    pairs.append(("MM_CALLED", " ".join(r["name"] for r in tmux if "on_call" in r and not r["on_call"].get("morning"))))
    # the roles whose start line gives a door to the hand (hand.py)
    pairs.append(("MM_HAND", " ".join(cfg["fence"]["hand"]) if "fence" in cfg else ""))
    # and those whose session runs inside a fence (fence.py)
    pairs.append(("MM_FENCED", " ".join(cfg["fence"].get("roles", [])) if "fence" in cfg else ""))
    pairs += [(f"MM_NIGHT_{k.upper()}", str(v)) for k, v in cfg["night"].items()]
    return "".join(f"{k}={shlex.quote(v)}\n" for k, v in pairs)


if __name__ == "__main__":
    if sys.argv[1:] == ["--shell"]:
        try:
            sys.stdout.write(shell())
        except ConfigError as e:
            print(f"mishmeret config: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        print(__doc__.strip())
