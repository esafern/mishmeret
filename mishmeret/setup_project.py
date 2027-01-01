#!/usr/bin/env python3
"""A project takes Mishmeret's guard alone (notes/PLAN-PROJECT-SETUP.md; the README's "The guard alone"). Writes into
the project's main clone what the guard needs - its config (`.mishmeret/config.json`), the shim's helper and the
hooks' shims (`.claude/`), the PreToolUse hook (`.claude/settings.json`), an agent file for each Claude Code role -
and the shipped skills' linker's shim (`.claude/link_skills.py`, run first by each start line) and its line in
`.gitignore`; then prints the steps that are git's, each a command of its own, in their order, for the operator: the pin, the
commit, each role's worktree, the ref hook, each role's start.

    python3 <mishmeret>/mishmeret/setup_project.py DIR --project NAME --operator ROLE --role ROLE=WORKTREE[:pi] ...
            [--foreign PATH ...] [--protect REF_GLOB ...] [--commit SHA] [--landing [--verifier ROLE]] [--sessions]
            [--write]

--landing adds the Board and land.py (notes/PLAN-README-PROJECT.md): their parts of the config, their commands' shims,
the Board's hook and a starter lane check. The verifier, whose READY TO LAND a change needs, is the operator unless
--verifier names another. A config that has the two parts gets the files without the option; for a kept one that lacks
either, what to paste is printed. --sessions adds the sessions part agents.sh reads (notes/PLAN-NORM-FIX.md), each
role's drawing keys, and the root's agents.sh and agents-morning.sh; for a project's kept config with no sessions
part, the part to paste is printed.
DIR is the project's main clone; a relative WORKTREE or PATH is taken from the folder this runs in. `:pi` runs the
role under pi, guarded by the pin's pi_guard.ts when started by its printed line (a bare `pi` runs no hook). Without
--write it says what it would write. A file of the project's is never replaced (settings.json gains the hook beside
what it holds, written back in json's own form), so a second run writes nothing new. Every path under the home folder
is written as `~/...`. The pin is the commit this file runs from, or --commit."""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import config  # noqa: E402  (this tree's: the config written is the one it loads)
import link_skills  # noqa: E402  (the skills each start links, and pi's --skill for them)
import pi_start  # noqa: E402  (a pi role's start line, the one agents.sh types)

# THE GUARD'S DEADLINE AND THE HOOK'S LIMIT (notes/PLAN-GUARD-TIMEOUT.md, design 1b): the guard refuses a call it has
# not judged in role_guard.DEADLINE seconds, so the hook gives it 3 s more; a test holds the two equal (role_guard is
# not imported here: it loads the project's config)
GUARD_DEADLINE = 12
HOOK = {"matcher": "*",                 # every tool (notes/PLAN-EVERY-TOOL.md): a tool it does not know is refused
        "hooks": [{"type": "command", "command": 'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/role_guard.py"',
                   "timeout": GUARD_DEADLINE + 3,
                   # FAIL CLOSED (notes/PLAN-M2-2-FAIL-CLOSED.md; the audit's M2-2): a hook that cannot run, crashes or
                   # outlives its timeout blocks the call - in the command's own entry; on the matcher entry it does
                   # nothing (mishmeret-verifier's measure, #1621)
                   "onFailure": "block"}]}


def weak_hooks(settings):
    """What settings' role_guard command entries lack, one sentence each - a timeout under the guard's deadline and 3 s
    (Claude Code's default, unset, is 60), or no `"onFailure": "block"` in the command's own entry: either way a call
    the guard has not judged runs. One reader of the entries for both (mishmeret-verifier's NIT 1 on the plan)."""
    out = []
    if settings.get("disableAllHooks"):
        out.append("the project's .claude/settings.json sets \"disableAllHooks\": true: no hook runs, the role guard's "
                   "neither, so no call is judged - take that key out")
    on = [e.get("matcher") or "*" for e in settings.get("hooks", {}).get("PreToolUse", [])
          if any("role_guard.py" in h.get("command", "") for h in e.get("hooks", ()))]
    if on and not {"*", ".*", ".+", "^.*$"} & set(on):
        out.append(f"the project's role_guard hook entry in .claude/settings.json has the matcher {' and '.join(on)}: "
                   "a call of any other tool runs unjudged - give it \"matcher\": \"*\"")
    for e in settings.get("hooks", {}).get("PreToolUse", []):
        for h in e.get("hooks", ()):
            if "role_guard.py" not in h.get("command", ""):
                continue
            if h.get("timeout", 60) < GUARD_DEADLINE + 3:
                out.append(f"the project's role_guard hook entry in .claude/settings.json gives the guard "
                           f"{h.get('timeout')} s, under its deadline ({GUARD_DEADLINE} s) and 3 s: a call it is still "
                           f"judging runs unjudged - give it \"timeout\": {GUARD_DEADLINE + 3}")
            if h.get("onFailure") != "block":
                where = (" - it is on the matcher entry, where it does nothing" if e.get("onFailure") == "block" else
                         "")
                out.append("the project's role_guard hook entry in .claude/settings.json has no \"onFailure\": "
                           f"\"block\" in its command's entry{where}: a call the guard cannot judge (a fault in its "
                           "shim or file, no python3, past the entry's timeout) runs unjudged - give it that key")
    return out
COMMAND_SHIM = '''#!/usr/bin/env python3
"""mishmeret/{module}.py, run from the commit the project's Mishmeret config pins (.claude/mishmeret_shim.py), with the
same arguments, or stood in for when imported. A missing checkout or pin is said, and the command exits 1."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mishmeret_shim  # noqa: E402

mishmeret_shim.stand_in(__name__, ".claude/{module}.py", "{module}", "command")
'''
# THE SHIPPED SKILLS REACH EACH START (notes/PLAN-SKILLS-REACH.md): each start line links them first, from the pin, into
# the tree it starts in - `;`, not `&&`: a fault is said, and the session still starts, guarded as before; a pin with
# no link_skills.py gets neither the shim nor the step
LINK = "python3 .claude/link_skills.py;"
IGNORED = ".claude/skills/mishmeret-*"      # the links hold this machine's paths: never committed
LOCAL_IGNORED = ".mishmeret/config.local.json"      # the closed repositories it names stay here (config.foreign_local)
HOOK_SHIM = '''#!/usr/bin/env python3
"""mishmeret/{module}.py, run from the commit the project's Mishmeret config pins (.claude/mishmeret_shim.py), with the
same arguments, or stood in for when imported. A missing checkout or pin is said, and the hook refuses: it fails
closed."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import mishmeret_shim  # noqa: E402

mishmeret_shim.stand_in(__name__, ".claude/hooks/{module}.py", "{module}", "refuses")
'''
AGENT = """---
name: {role}
description: {project}'s {role} - it works in {place}, started there with `{start}`.
---

You are {project}'s {role}. You work in {place}, started there with `{start}`. Mishmeret's role guard refuses what
is not this role's, and says why.
"""
# what each start sends first: agents.sh types no prompt (#1203, notes/PLAN-SETUP-PROMPT.md)
PROMPT = 'initialPrompt: "Read `{brief}` in full and follow it: it is the brief for this role."'
SHIM = ".claude/mishmeret_shim.py"
HELPERS = ("mishmeret_shim.py", "link_skills.py", "check.py", "slots.py", "land.py")     # these sit in one folder
# THE SHARED BRIEF CORE'S PARTS (notes/PLAN-BRIEF-CORE.md items 1, 2, 4; mishmeret-architect's conditions 2, 3, 7):
# the linked core git-ignored; where the config has start_reads, board_hook.py's shim - it reports, it refuses nothing -
# its `--core` entry at a compaction and, with no plain board_hook entry there, its `--brief`; and each role's brief
# template where the project has none. Without start_reads, the part to paste is printed and none of these written.
BRIEFS_IGNORED = ".claude/briefs/"
START_READS = {"briefs": "notes/BRIEF-*.md", "logs": []}
BOARD_HOOK = 'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/board_hook.py"'
REPORT_SHIM = '''#!/usr/bin/env python3
"""mishmeret/board_hook.py, run from the commit the project's Mishmeret config pins (.claude/mishmeret_shim.py), with
the same arguments, or stood in for when imported. A missing checkout or pin is said, and the hook exits 1: it
reports, it refuses nothing."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import mishmeret_shim  # noqa: E402

mishmeret_shim.stand_in(__name__, ".claude/hooks/board_hook.py", "board_hook", "reports")
'''
TEMPLATE = """# {project}'s {role}

START READS: {reads}

The shared core and your kind's section are Mishmeret's, read from .claude/briefs/ (linked at each start). This brief
holds only what they do not: {project}'s own.

## What the project is

## Its checks

## Its tags

## What is off limits
"""
# THE BOARD AND THE LANDING (--landing; notes/PLAN-README-PROJECT.md; the full audit's 4b-M4): a project set up from the
# README had neither, and one whose config named them was sent by the guard to a land.py that was not there
BOARD_SHIM = COMMAND_SHIM.replace(".claude/{module}.py", ".claude/board/{module}.py").replace(
    "os.path.dirname(os.path.abspath(__file__))", 'os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")')
BOARD_EVENTS = ("PostToolUse", "UserPromptSubmit", "Notification", "SessionStart", "SessionEnd")
LANE_CHECK = '''#!/usr/bin/env python3
"""{project}'s lane check: land.py runs it at each commit and each landing, as `lane_check.py ROLE [--doc-only]
[--range A..B] [--because WORDS] [--plan PATH]`, and goes on only where it exits 0. A STARTER: it lets every role change
every file. Write here which files each role may change, and exit 1 for any other. Keep --doc-only, which land.py gives
for notes: they meet no test and no verdict, so they take documents alone."""
import subprocess
import sys

args = sys.argv[1:]
what = args[args.index("--range") + 1] if "--range" in args else "--cached"
if "--doc-only" in args:
    names = subprocess.run(["git", "diff", "--no-renames", "--ignore-submodules=none", "--name-only", "-z", what],
                           check=True, capture_output=True, text=True).stdout.split("\\0")
    code = [name for name in names if name and not name.endswith(".md")]
    if code:
        sys.exit("FAIL: notes take documents (.md) alone; land as code: " + ", ".join(code))
print("PASS: no lanes are set, so every role may change every file ({path})")
'''
PAGE_COLOURS = (("#9a7f2e", "#bfa66e"), ("#3d8590", "#73aab2"), ("#4f8048", "#8fb487"), ("#4a6fa0", "#86a2c9"))
# THE ROOT'S SCRIPTS (notes/PLAN-NORM-FIX.md, #580): the pin's agents.sh and agents-morning.sh through the shim's --sh,
# as Mishmeret's own root scripts run theirs - the watch runs `<root>/agents.sh --watch`
ROOT_SCRIPTS = ("agents.sh", "agents-morning.sh")
ROOT_SCRIPT = '''#!/bin/bash
# {project}'s roles' sessions: Mishmeret's mishmeret/{name}, run from the commit the project's Mishmeret config pins
# (.claude/mishmeret_shim.py), with the same arguments.
exec python3 "$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)/.claude/mishmeret_shim.py" --sh {name} {name} "$@"
'''
# THE SESSIONS PART (--sessions; the verifier's HIGH 1 on notes/PLAN-NORM-FIX.md: agents.sh reads it first), its
# values the project's own: never com.mishmeret, whose label is Mishmeret's own watch's plist
COLOURS = ("#0891b2", "#7c3aed", "#d97706", "#059669", "#dc2626", "#2563eb", "#db2777", "#65a30d")
NIGHT = {"check_every": 1800, "you_idle": 900, "role_idle": 900, "landed_quiet": 120, "poll": 60,
         "context_limit": 200000, "gap": 5}


def knows(commit, key):
    """Whether the config.py of the pin `commit` knows `key`: an older one refuses a config carrying it, and every hook
    fails closed (V94 NOTE 1)."""
    return f'"{key}"' in subprocess.run(["git", "-C", HERE, "show", f"{commit}:mishmeret/config.py"],
                                        capture_output=True, text=True).stdout


def sessions_part(project, names, pi, commit):
    """The sessions part's fields, and each role's drawing keys by its name: a tmux pane each, no Board corner
    (`add_landing` gives one) - `names` the roles' names in order, `pi` whether any runs under pi, `commit` the pin that
    reads them: a tmux server of the project's own where it knows one (notes/PLAN-TMUX-SERVERS.md; #2778, LOW 2)."""
    slug = re.sub(r"[^a-z0-9]+", "-", project.lower()).strip("-")      # a tmux name and server, a launchd label
    # the verifier's LOW 1: com.mishmeret is Mishmeret's own watch's plist; `default` is tmux's shared server
    if slug in ("", "mishmeret", "default"):
        raise SystemExit(f"--sessions: the project's name {project!r} gives the tmux session and launchd label "
                         f"{slug or '(none)'!r} - Mishmeret's own, tmux's, or none; give --project a name of its own")
    fields = {"tmux_session": slug, **({"tmux_socket": slug} if knows(commit, "tmux_socket") else {}),
              "tmux_conf": "~/.tmux-agents.conf",
              "transcripts": {"claude": "~/.claude/projects", **({"pi": "~/.pi/agent/sessions"} if pi else {})},
              "agent_files": ".claude/agents/{role}.md", "launchd_prefix": f"com.{slug}", "state_dir": ".night",
              "night": dict(NIGHT)}
    prefix = slug + "-"
    drawn = {n: {"short": n[len(prefix):] if n.lower().startswith(prefix) else n, "colour": COLOURS[i % len(COLOURS)],
                 "page_light": "", "page_dark": "", "corner": False, "tmux": True} for i, n in enumerate(names)}
    return fields, drawn


def add_landing(cfg, root, verifier):
    """`cfg` with the Board and landing parts that it lacks. The Board's: each role a corner on its page, its folder
    beside the main clone, in no repository, its port from the project's name, the same at each run and below the ports a
    system hands out. The landing's: the gate `tests/`, on the main clone's `.venv`."""
    if "board_dir" not in cfg:
        for i, r in enumerate(cfg["roles"]):
            light, dark = PAGE_COLOURS[i % len(PAGE_COLOURS)]
            r.update({"short": r["name"], "colour": "", "tmux": False, **r, "corner": True, "page_light": light,
                      "page_dark": dark})
        cfg.update(board_dir=tilde(root + "-board"), board_port=20000 + zlib.crc32(cfg["project"].encode()) % 10000,
                   page_order=[r["short"] for r in cfg["roles"]], budget={"warn_percent": 80})
    if "land" not in cfg:
        # the operator, as demo.py's: a landing of the role named here needs a plan, and a first change has none
        cfg["land"] = {"planned": cfg["operator"], "verifier": verifier, "lane_check": ".claude/lane_check.py",
                       "gate_sets": {"landing": ["tests/"]}, "gate_env": {}, "hand_run": {}}
        others = [r for r in cfg["roles"] if r["name"] not in (cfg["operator"], verifier) and "kind" not in r]
        if not any(r.get("kind") == "builder" for r in cfg["roles"]):       # so its brief names the builder's section
            for r in sorted(others, key=lambda r: "builder" not in r["name"])[:1]:
                r["kind"] = "builder"
        cfg.setdefault("python", ".venv/bin/python")        # named though missing: land.py then says to make it (#102)


def landing_parts(root, project, cfg, made, has):
    """{path: text} of what the config's Board and landing parts need: each command's shim that the project has in no
    folder, the Board's hook at each event, the lane check that the config names where there is none."""
    if "board_dir" not in cfg or "land" not in cfg:
        return {}
    out = {}
    for name, rel, shim in (("land", ".claude/land.py", COMMAND_SHIM), ("board", ".claude/board/board.py", BOARD_SHIM),
                            ("board_server", ".claude/board/board_server.py", BOARD_SHIM)):
        theirs = subprocess.run(["git", "-C", root, "grep", "-l", "mishmeret_shim", "--", f":(glob)**/{name}.py"],
                                capture_output=True, text=True).stdout.split()
        if not theirs and has(cfg["mishmeret_commit"], f"mishmeret/{name}.py"):
            out[rel] = shim.format(module=name)
    out[".claude/hooks/board_hook.py"] = REPORT_SHIM
    settings = json.loads(made[".claude/settings.json"])
    for event in BOARD_EVENTS:
        entries = settings.setdefault("hooks", {}).setdefault(event, [])
        if not any(h.get("command", "").endswith("board_hook.py\"") for e in entries for h in e.get("hooks", ())):
            entries.append({**({"matcher": "*"} if event == "PostToolUse" else {}),
                            "hooks": [{"type": "command", "command": BOARD_HOOK, "timeout": 10}]})
    out[".claude/settings.json"] = json.dumps(settings, indent=2) + "\n"
    lanes = cfg["land"]["lane_check"]
    if not os.path.exists(os.path.join(root, lanes)):
        out[lanes] = LANE_CHECK.format(project=project, path=lanes)
    return out


def shim_folder(root):
    """The folder of the project's shim: `.claude`, or `.mishmeret` for a project that keeps it there alone (#3052)."""
    there = [d for d in (".claude", ".mishmeret") if os.path.exists(os.path.join(root, d, "mishmeret_shim.py"))]
    return (there or [".claude"])[0]


def beside(at, made):
    """`made` with the shim's helpers in the folder `at`, and each file that names or loads one naming it there."""
    if at == ".claude":
        return made
    # two hold the project's own lines too, and the shim is compared with the shipped one
    kept, out = (".claude/settings.json", ".gitignore", SHIM), {}
    for rel, text in made.items():
        if rel.startswith((".claude/hooks/", ".claude/board/")):
            text = text.replace('".."))', f'"..", "..", "{at}"))')
        for name in HELPERS:
            if rel not in kept:
                text = text.replace(f".claude/{name}", f"{at}/{name}")
        name = os.path.basename(rel)
        out[f"{at}/{name}" if rel == f".claude/{name}" and name in HELPERS else rel] = text
    return out


def tilde(path):
    """`path` with the home folder as `~`, as Mishmeret's configs write a path (girsa-verifier's MEDIUM 1 on the plan:
    the home folder holds its owner's name, and these files are committed)."""
    home = os.path.expanduser("~")
    return "~" + path[len(home):] if path == home or path.startswith(home + os.sep) else path


def full(path):
    """A path given on the command line, from the folder this runs in, `~` expanded."""
    return os.path.abspath(os.path.expanduser(path))


def git(where, *args):
    r = subprocess.run(["git", "-C", where, *args], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"git {' '.join(args)} in {where}: {r.stderr.strip()}")
    return r.stdout.strip()


def ignored(root, paths, *options):
    """{path: the ignore file, its line and the pattern} of those of `paths` that git, run with `options`, would not add:
    a tracked file is never one, nor is one that a `!` line lets in, which -v prints too."""
    r = subprocess.run(["git", "-C", root, *options, "check-ignore", "-v", "--", *paths], capture_output=True, text=True)
    return {path: by for by, path in (line.split("\t", 1) for line in r.stdout.splitlines())
            if not by.split(":", 2)[2].startswith("!")}


def files(root, project, operator, roles, foreign, protect, commit, sessions=False, start=None, verifier=None):
    """{path from the root: its text} - what the guard needs, settings.json merged with the project's own; with
    `sessions`, the sessions part and each role's drawing keys too. `start(role)`: a Claude Code role's start line,
    behind its cd - the one the printed steps give (#510)."""
    start = start or (lambda r: f"claude --agent {r} --name {r}")
    cfg = {"repository": git(HERE, "remote", "get-url", "origin"), "mishmeret_commit": commit, "project": project,
           "roles": [{"name": operator}] + [{"name": r, "worktrees": [tilde(w)], **({"runner": "pi"} if pi else {})}
                                            for r, w, pi in roles],
           "operator": operator, "start_reads": START_READS,
           "guard": {"main": git(root, "symbolic-ref", "--short", "HEAD"),
                     **({"handover": ["~/Downloads"]} if knows(commit, "handover") else {}),     # #66, the Board #34
                     **({"foreign": [tilde(f) for f in foreign]} if foreign else {}),
                     **({"refs": {g: operator for g in protect}} if protect else {})}}
    if sessions:
        fields, drawn = sessions_part(project, [r["name"] for r in cfg["roles"]], any(pi for _, _, pi in roles),
                                      commit)
        cfg.update(fields)
        for r in cfg["roles"]:
            r.update(drawn[r["name"]])
    if verifier:
        add_landing(cfg, root, verifier)
    with open(os.path.join(HERE, "project_shim.py"), encoding="utf-8") as fh:
        shim = fh.read()
    out = {".mishmeret/config.json": json.dumps(cfg, indent=2) + "\n", SHIM: shim,
           ".claude/hooks/role_guard.py": HOOK_SHIM.format(module="role_guard"),
           ".claude/link_skills.py": COMMAND_SHIM.format(module="link_skills"),
           ".claude/check.py": COMMAND_SHIM.format(module="check"),
           ".claude/slots.py": COMMAND_SHIM.format(module="slots")}
    path = os.path.join(root, ".gitignore")
    ignore = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    # the night run's state folder too (the verifier's LOW 2 on notes/PLAN-NORM-FIX.md: agents.sh writes its logs and
    # start scripts there, in the main clone)
    for line in [IGNORED, BRIEFS_IGNORED, LOCAL_IGNORED] + ([cfg["state_dir"] + "/"] if sessions else []):
        if line not in ignore.splitlines():
            ignore += ("" if not ignore or ignore.endswith("\n") else "\n") + line + "\n"
    # the hooks' bytecode, each tree's own: `git add -A` committed it, and the next role's merge stopped on its own
    # (Board #244 A, the full audit's 4d-M3); none added where a line of the project's own ignores it in every folder
    at = ["__pycache__/x.pyc", ".claude/__pycache__/x.pyc"]
    if len(ignored(root, at, "-c", "core.excludesFile=/dev/null")) < len(at):
        ignore = ignore.removesuffix("\n") + "\n__pycache__/\n"
    out[".gitignore"] = ignore
    if protect:
        out[".claude/hooks/ref_hook.py"] = HOOK_SHIM.format(module="ref_hook")
    # a role run by pi gets its agent file too (mishmeret-architect's condition 14): pi's line appends it, so its body
    # is where the project names the role's brief, for both runners
    for role, place, tree, pi in [(operator, "the main clone", root, False)] + [(r, f"{r}'s own worktree", w, pi)
                                                                               for r, w, pi in roles]:
        line = f"pi --role {role} (its whole line: setup_project.py's)" if pi else start(role)
        out[f".claude/agents/{role}.md"] = AGENT.format(role=role, project=project, place=place,
                                                        start=f"cd {tilde(tree)} && {line}")
    path = os.path.join(root, ".claude", "settings.json")
    settings = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    pre = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
    if not any("role_guard.py" in h.get("command", "") for e in pre for h in e.get("hooks", ())):
        pre.append(HOOK)
    for said in weak_hooks(settings):           # the project's own entry, kept: said, never changed
        print(said)
    out[".claude/settings.json"] = json.dumps(settings, indent=2) + "\n"
    return out


def brief_path(glob_, role):
    """The brief the glob finds for `role`: its `*` the role's name less what the glob's own text before `*` already
    holds (`notes/BRIEF-mishmeret-*.md` and `mishmeret-builder`: `notes/BRIEF-mishmeret-builder.md`)."""
    head, tail = glob_.split("*", 1)
    base = os.path.basename(head)
    cut = next((n for n in range(len(base), 0, -1) if role.startswith(base[-n:])), 0)
    return head + role[cut:] + tail


def brief_parts(root, project, cfg, made, has):
    """{path: text} of the brief core's parts (BRIEFS_IGNORED's note), settings.json in `made` gaining the entries;
    `cfg` the config the project keeps after this run. Without start_reads: the part to paste, and nothing else."""
    if "start_reads" not in cfg:
        print("the config has no start_reads part, so no brief template, no `--core` and no `--brief` entry are "
              "written; add this to .mishmeret/config.json, then run this again:\n  \"start_reads\": "
              + json.dumps(START_READS))
        return {}
    # ONLY WHERE THE PIN'S board_hook.py KNOWS THE MODES (mishmeret-architect's finding on 7293ffb): an older one reads
    # no argument, so each entry would run the plain hook - the brief twice, and under pi a start row at every start
    pin = cfg["mishmeret_commit"]
    hook = subprocess.run(["git", "-C", HERE, "show", f"{pin}:mishmeret/board_hook.py"], capture_output=True,
                          text=True).stdout
    if '"--core"' not in hook:
        print(f"the pin {pin[:9]}'s board_hook.py has no --core or --brief: no entry, shim or brief template for "
              "them is written - move the project's pin to a commit that has them, then run this again")
        return {}
    out = {".claude/hooks/board_hook.py": REPORT_SHIM}
    settings = json.loads(made[".claude/settings.json"])
    start = settings.setdefault("hooks", {}).setdefault("SessionStart", [])
    commands = [h.get("command", "") for e in start for h in e.get("hooks", ())]
    gone = config.lacking(config.CORE_PARTS, cfg)      # the core is no project's without them (PLAN-CORE-GATE.md)
    for mode, needed in (("--core", not gone), ("--brief", not any(c == BOARD_HOOK for c in commands))):
        if needed and BOARD_HOOK + " " + mode not in commands:
            start.append({"matcher": "compact", "hooks": [{"type": "command", "command": BOARD_HOOK + " " + mode,
                                                           "timeout": 10}]})
    out[".claude/settings.json"] = json.dumps(settings, indent=2) + "\n"
    if gone:
        print(f"the config lacks the parts the shared core needs ({', '.join(gone)}): no `--core` entry and no brief "
              "template are written - its rules send each role to board.py and land.py; add those parts to "
              ".mishmeret/config.json, then run this again")
        return out
    if not has(cfg["mishmeret_commit"], "mishmeret/briefs/core.md"):     # a template would name files never linked
        print(f"the pin {cfg['mishmeret_commit'][:9]} has no shared core (mishmeret/briefs/core.md): no brief template "
              "is written - move the project's pin to a commit that has it, then run this again")
        return out
    for r in cfg["roles"]:
        reads = [".claude/briefs/core.md"] + [f".claude/briefs/{k}.md" for k in config.kinds(r["name"], cfg)] + \
            [".claude/briefs/LESSONS.md"]
        rel = brief_path(cfg["start_reads"]["briefs"], r["name"])
        if not os.path.exists(os.path.join(root, rel)):                  # never over the project's own
            out[rel] = TEMPLATE.format(project=project, role=r["name"], reads=", ".join(reads))
    return out


def root_scripts(root, project, cfg, made, has):
    """{name: text} of the root's scripts that can run, each reason another is not written said - the verifier's
    HIGH 1 and MEDIUM 1 on notes/PLAN-NORM-FIX.md: agents.sh refuses a config with no sessions part, and a project's
    shim with no --sh exits 0 and does nothing. `cfg` is the config the project keeps after this run, `made` this
    run's files; a kept config with no sessions part is never replaced: the part to paste is printed."""
    why = []
    fields, drawn = sessions_part(project, [r["name"] for r in cfg["roles"]],
                                  any(r.get("runner") == "pi" for r in cfg["roles"]), cfg["mishmeret_commit"])
    # EACH ROLE'S KEYS TO PASTE (the verifier's HIGH 1 on a0073f8): a role with none gets them all; one with
    # `tmux: false` gets `tmux: true` AND a colour - a tmux role with `colour: ""` is a config the pin refuses, and
    # every hook fails closed on it
    keys = {}
    for r in cfg["roles"]:
        if any(k not in r for k in drawn[r["name"]]):
            keys[r["name"]] = drawn[r["name"]]
        elif r.get("tmux") is False:
            keys[r["name"]] = {"tmux": True, "colour": r.get("colour") or drawn[r["name"]]["colour"]}
    said = ("\n" + json.dumps(keys, indent=2)) if keys else ""
    if "tmux_session" not in cfg:
        print("the project's .mishmeret/config.json is kept, and has no sessions part: agents.sh reads it first. Add "
              "these fields to it" + (", and to each role named below its keys, for each role agents.sh should start"
                                      if keys else "") + ", then run this again:\n" + json.dumps(fields, indent=2) + said)
        why.append("the config has no sessions part")
    elif keys:
        print("agents.sh starts no role with \"tmux\": false; to start one, give it these keys:" + said)
    # A KEPT CONFIG THE PIN REFUSES (the verifier's HIGH 1): every hook would fail closed on it - no script beside it
    refusal = refused(json.dumps(cfg), root, "the kept config")
    if refusal:
        why.append(f"the config the project keeps is refused: {refusal}")
    if "tmux_session" in cfg and "board_dir" not in cfg:     # the verifier's LOW 1: the watch runs `board.py due`
        print("the config has no Board part (board_dir, board_port, page_order, budget): agents.sh starts the roles, "
              "but the watch (agents.sh --watch, agents-morning.sh --install-watch) needs it - add it to run them")
    shim = f"{shim_folder(root)}/mishmeret_shim.py"
    path = os.path.join(root, shim)
    if os.path.exists(path) and open(path, encoding="utf-8").read() != made[SHIM]:
        why.append(f"the project's {shim} is not mishmeret/project_shim.py's, and an older one has no --sh (copy it "
                   "over, then run this again)")
    out = {}
    for name in ROOT_SCRIPTS:
        if not has(cfg["mishmeret_commit"], f"mishmeret/{name}"):
            print(f"  not written {name} - the pin {cfg['mishmeret_commit'][:9]} has no mishmeret/{name}")
        elif why:
            print(f"  not written {name} - {'; '.join(why)}")
        else:
            out[name] = ROOT_SCRIPT.format(project=project, name=name)
    return out


def refused(text, root, said="the config it would write"):
    """config.py's refusal of the config `text`, or None: it is loaded as this tree reads it before it is written
    (girsa-architect's Q1), so a config the pin would refuse is never written. Its copy is made in the .git of `root`,
    the main clone, which no role's fence opens."""
    with tempfile.TemporaryDirectory(dir=os.path.join(root, ".git")) as d:
        os.makedirs(os.path.join(d, ".mishmeret"))
        p = os.path.join(d, ".mishmeret", "config.json")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)
        was = os.environ.get("MISHMERET_CONFIG")
        os.environ["MISHMERET_CONFIG"] = p
        try:
            config.load()
        except config.ConfigError as e:
            return str(e).replace(p, said)
        finally:
            os.environ.pop("MISHMERET_CONFIG") if was is None else os.environ.update(MISHMERET_CONFIG=was)
    return None


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("dir")
    p.add_argument("--project", required=True)
    p.add_argument("--operator", required=True)
    p.add_argument("--role", action="append", default=[], metavar="ROLE=WORKTREE[:pi]")
    p.add_argument("--foreign", action="append", default=[], metavar="PATH")
    p.add_argument("--protect", action="append", default=[], metavar="REF_GLOB")
    p.add_argument("--commit")
    p.add_argument("--landing", action="store_true")
    p.add_argument("--verifier", metavar="ROLE")
    p.add_argument("--sessions", action="store_true")
    p.add_argument("--write", action="store_true")
    a = p.parse_args(argv[1:])
    if a.verifier and not a.landing:
        raise SystemExit("--verifier is --landing's: the role whose READY TO LAND a change needs")
    root = full(a.dir)
    if git(root, "rev-parse", "--git-dir") != ".git":
        raise SystemExit(f"{root} is not a repository's main clone (its top folder, holding .git)")
    roles = []
    for given in a.role:
        role, _, tree = given.partition("=")
        pi = tree.endswith(":pi")
        tree = tree[:-3] if pi else tree
        if not role or not tree:
            raise SystemExit("--role takes ROLE=WORKTREE[:pi]: the role's worktree, the path it will be made at")
        roles.append((role, full(tree), pi))
    head = git(HERE, "rev-parse", "HEAD")
    commit = git(HERE, "rev-parse", "--verify", (a.commit or head) + "^{commit}")
    if commit != head:
        print(f"the pin {commit[:9]} is not the commit this runs from ({head[:9]}): its config.py may read these "
              "fields otherwise - the config is checked by this one")
    written = []
    kept = os.path.join(root, ".mishmeret", "config.json")
    has = lambda pinned, rel: subprocess.run(["git", "-C", HERE, "cat-file", "-e", f"{pinned}:{rel}"],
                                             capture_output=True).returncode == 0
    # A PIN WITH NO LINKER (mishmeret-verifier's LOW 2 on notes/PLAN-SKILLS-REACH.md): the config the project keeps names
    # the pin every start runs; one older than link_skills.py gets no shim and no link step, said, never a failing one.
    # Decided before the files: the agent files name the same start line as the printed steps (#510)
    pinned = json.load(open(kept, encoding="utf-8"))["mishmeret_commit"] if os.path.exists(kept) else commit
    linker = has(pinned, "mishmeret/link_skills.py")
    # the session behind the cd, the link step with it (mishmeret-verifier's LOW 1: `cd && link; claude` ran claude in
    # the terminal's folder when the cd failed)
    at = shim_folder(root)
    link = LINK.replace(".claude", at)
    start = (lambda r: f"{{ {link} claude --agent {r} --name {r}; }}") if linker else \
        (lambda r: f"claude --agent {r} --name {r}")
    made = files(root, a.project, a.operator, roles, [full(f) for f in a.foreign], a.protect, commit, a.sessions, start,
                 (a.verifier or a.operator) if a.landing else None)
    cfg = json.load(open(kept, encoding="utf-8")) if os.path.exists(kept) else json.loads(made[".mishmeret/config.json"])
    if not linker:
        del made[".claude/link_skills.py"]
        print(f"the pin {cfg['mishmeret_commit'][:9]} has no mishmeret/link_skills.py: no start line links the shipped "
              "skills - move the project's pin to a commit that has it (its operator's step), then run this again")
    # the check wrapper's shim (notes/PLAN-CHECK-WRAPPER.md), which the guard's refusal names, and the one of the heavy
    # jobs' slots: only where the pin has them
    for script in ("check.py", "slots.py"):
        if not has(cfg["mishmeret_commit"], f"mishmeret/{script}"):
            del made[f".claude/{script}"]
    if a.sessions:
        made.update(root_scripts(root, a.project, cfg, made, has))
    made.update(landing_parts(root, a.project, cfg, made, has))
    if a.landing and ("board_dir" not in cfg or "land" not in cfg):
        want = json.loads(json.dumps(cfg))
        add_landing(want, root, a.verifier or cfg["operator"])
        why = refused(json.dumps(want), root, "the kept config with the Board's and the landing's parts")
        if why:
            raise SystemExit(f"not written: {why}")
        keys = {r["name"]: {k: v for k, v in r.items() if was.get(k) != v}
                for r, was in zip(want["roles"], cfg["roles"])}
        keys = {name: k for name, k in keys.items() if k}
        print("the project's .mishmeret/config.json is kept, and lacks the Board's or the landing's part. Add these "
              "fields to it" + (", and to each role named below its keys" if keys else "") + ", then run this again:\n"
              + json.dumps({k: v for k, v in want.items() if k not in cfg}, indent=2)
              + ("\n" + json.dumps(keys, indent=2) if keys else ""))
    made.update(brief_parts(root, a.project, cfg, made, has))
    made = beside(at, made)
    # THE OPENING PROMPT, only where the brief it names is there or written now
    prompts, briefs = {}, cfg.get("start_reads", START_READS)["briefs"]
    # the kept config's roles too: a pin move's check names the operator alone (mishmeret-verifier's LOW 1, #2957)
    for role in dict.fromkeys([a.operator, *(r for r, _, _ in roles), *(r["name"] for r in cfg["roles"])]):
        rel, brief = f".claude/agents/{role}.md", brief_path(briefs, role) if "*" in briefs else briefs
        prompts[rel] = PROMPT.format(brief=brief)
        if rel in made and (brief in made or os.path.exists(os.path.join(root, brief))):
            made[rel] = made[rel].replace("\n---\n", f"\n{prompts[rel]}\n---\n", 1)
    for rel, text in made.items():
        if rel == ".mishmeret/config.json":
            judged = json.loads(text)
            if "land" in judged and os.path.exists(kept):       # --verifier may name a role of the kept config's alone
                judged["land"]["verifier"] = a.operator
            why = refused(json.dumps(judged), root)
            if why:
                raise SystemExit(f"not written: {why}")
        path = os.path.join(root, rel)
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if old == text:
            print(f"  as it is   {rel}")
            continue
        if old is not None and rel not in (".claude/settings.json", ".gitignore"):     # these two gain a line
            said = "it differs from mishmeret/project_shim.py" if rel == f"{at}/mishmeret_shim.py" else \
                "compare it with what this would write"
            print(f"  KEPT       {rel} - the project's own, not replaced: {said}")
            continue
        written.append(rel)
        print(f"  {'wrote ' if a.write else 'writes'}     {rel}")
        if a.write:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            if rel.endswith((".py", ".sh")):
                os.chmod(path, 0o755)
    texts = {rel: pi_start.read(os.path.join(root, rel)) or made.get(rel) for rel in prompts}
    idle = [rel for rel, text in texts.items() if text and not pi_start.front(text).get("initialPrompt")]
    if idle:        # a kept agent file too: a first run writes no brief, and a later one never replaces the file
        print("\nno initialPrompt in these agent files, so each role sits idle at its start until someone types; once "
              "its brief is there, add the line to its frontmatter:"
              + "".join(f"\n  {rel}: {prompts[rel]}" for rel in idle))
    # THE BRIEFS AGAINST THE CORE AT EACH PIN MOVE (notes/PLAN-BRIEF-CORE.md item 5; mishmeret-verifier's LOW 3): this
    # tree's report on the project's briefs, its faults said - never a stop
    if "start_reads" in cfg and os.path.exists(kept) and "transcripts" not in cfg:
        print("\nthe briefs against the shared core: not checked - start_reading_report.py reads the config's sessions "
              "part (--sessions writes it), which this config has not")
    elif "start_reads" in cfg and os.path.exists(kept):
        r = subprocess.run([sys.executable, os.path.join(HERE, "start_reading_report.py"), "--check", "--pin-core"],
                           cwd=root,
                           env=dict(os.environ, MISHMERET_CONFIG=kept), capture_output=True, text=True)
        found = [x for x in r.stdout.splitlines() if x.startswith(("FAULT ", "(the shared core"))]
        said = "no fault" if r.returncode == 0 else "its faults" if r.returncode == 1 and not r.stderr else \
            f"it did not run (exit {r.returncode}): {r.stderr.strip()}"
        print(f"\nthe briefs against the shared core (start_reading_report.py --check): {said}"
              + "".join("\n  " + x for x in found))
    checkout = full(os.environ.get("MISHMERET_DIR") or "~/work/mishmeret")
    pin = os.path.join(checkout, ".pins", commit)
    steps = [] if os.path.isdir(os.path.join(pin, "mishmeret")) else [
        ("the pin", f"git -C {tilde(checkout)} worktree add --detach {tilde(pin)} {commit}")]
    # not in git yet, from a run before this one, or changed since their last commit: a worktree needs them too
    written += [rel for rel in git(root, "ls-files", "-m", "-o", "--exclude-standard", "--", *made).splitlines()
                if rel not in written]
    if written:
        steps += [("the files", f"git -C {tilde(root)} add {' '.join(written)}"),
                  ("their commit", f"git -C {tilde(root)} commit -m \"Mishmeret's role guard, pinned at {commit[:9]}\"")]
    for r, w, _ in roles:
        if not os.path.exists(w):
            has = subprocess.run(["git", "-C", root, "show-ref", "--verify", "-q", f"refs/heads/{r}"]).returncode == 0
            steps.append((f"{r}'s worktree", f"git -C {tilde(root)} worktree add {tilde(w)} {r if has else '-b ' + r}"))
    if a.protect:
        steps.append(("the ref hook, after the pin and the commit",
                      f"cd {tilde(root)} && python3 .claude/hooks/ref_hook.py --install"))
    if ".claude/board/board_server.py" in made:
        steps.append((f"the Board, its page on http://127.0.0.1:{cfg['board_port']}/",
                      f"cd {tilde(root)} && python3 .claude/board/board_server.py --detach"))
    steps.append((f"{a.operator}'s start", f"cd {tilde(root)} && {start(a.operator)}"))
    # a pi role's line is pi_start.py's, as agents.sh types it (mishmeret-architect's condition 14): its agent file -
    # the project's own where it keeps one, else the one written here - and the project's commands, as its worktree
    # holds them; its skills and presence pi_start.parts' (one list: mishmeret-verifier's NOTE 3 on f9ce22e) - the
    # shipped ones the pin's, only when the pin links skills; the presence in the main tree's state folder
    shipped = os.path.join(pin, "mishmeret", "skills")
    _, commands, skills, presence = pi_start.parts(cfg, root, shipped)
    skills = [s for s in skills if linker or not s.startswith(shipped + os.sep)]
    for r, w, pi in roles:
        if pi:
            rel = f".claude/agents/{r}.md"
            text = pi_start.read(os.path.join(root, rel)) or made.get(rel)
            moved = lambda p: os.path.join(w, os.path.relpath(p, root)) if p.startswith(root + os.sep) else p
            line = pi_start.line(r, os.path.join(pin, "mishmeret"), os.path.join(w, rel), text,
                                 [moved(c) for c in commands], [moved(s) for s in skills], presence=presence,
                                 show=tilde)
        steps.append((f"{r}'s start", f"cd {tilde(w)} && " + (line if pi else start(r))))
    # A PROJECT THAT IGNORES .claude/ (Board #244 A, the full audit's 4b-M3): the `git add` below stopped, the commit
    # after it did not, and each worktree was made with no hook in it, unsaid
    never = ignored(root, list(made))
    if never:
        print(f"\nNO GUARD IN A ROLE'S WORKTREE: git ignores {len(never)} of these files ({next(iter(never))} is one), "
              "so no commit and no worktree holds them. Before the steps below, take out the line that ignores them:"
              + "".join(f"\n  {by}" for by in dict.fromkeys(never.values()))
              + "\nand name by itself what should stay out of git in that folder.")
    print(("\nThen, in your own terminal or the operator's, in order:" if a.write else
           "\nNothing written (--write writes it). Then, in order:"))
    for i, (what, command) in enumerate(steps, 1):
        print(f"{i}. {what}:\n   {command}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
