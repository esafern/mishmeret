#!/usr/bin/env python3
"""A project takes Mishmeret's guard alone (notes/PLAN-PROJECT-SETUP.md; the README's "The guard alone"). Writes into
the project's main clone what the guard needs - its config (`.mishmeret/config.json`), the shim's helper and the
hooks' shims (`.claude/`), the PreToolUse hook (`.claude/settings.json`), an agent file for each Claude Code role -
and the shipped skills' linker's shim (`.claude/link_skills.py`, run first by each start line) and its line in
`.gitignore`; then prints the steps that are git's, each a command of its own, in their order, for the operator: the pin, the
commit, each role's worktree, the ref hook, each role's start.

    python3 <mishmeret>/mishmeret/setup_project.py DIR --project NAME --operator ROLE --role ROLE=WORKTREE[:pi] ...
            [--foreign PATH ...] [--protect REF_GLOB ...] [--commit SHA] [--write]

DIR is the project's main clone; a relative WORKTREE or PATH is taken from the folder this runs in. `:pi` runs the
role under pi, guarded by the pin's pi_guard.ts when started by its printed line (a bare `pi` runs no hook). Without
--write it says what it would write. A file of the project's is never replaced (settings.json gains the hook beside
what it holds, written back in json's own form), so a second run writes nothing new. Every path under the home folder
is written as `~/...`. The pin is the commit this file runs from, or --commit."""
import argparse
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import config  # noqa: E402  (this tree's: the config written is the one it loads)
import link_skills  # noqa: E402  (the skills each start links, and pi's --skill for them)
import pi_start  # noqa: E402  (a pi role's start line, the one agents.sh types)

HOOK = {"matcher": "*",                 # every tool (notes/PLAN-EVERY-TOOL.md): a tool it does not know is refused
        "hooks": [{"type": "command", "command": 'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/role_guard.py"',
                   "timeout": 15}]}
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
SHIM = ".claude/mishmeret_shim.py"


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


def files(root, project, operator, roles, foreign, protect, commit):
    """{path from the root: its text} - what the guard needs, settings.json merged with the project's own."""
    # the hand-over folders (#66, the Board #34) only where the pin's config.py knows the key: an older one refuses a
    # config carrying it, and every hook fails closed (V94 NOTE 1)
    knows = '"handover"' in subprocess.run(["git", "-C", HERE, "show", f"{commit}:mishmeret/config.py"],
                                           capture_output=True, text=True).stdout
    cfg = {"repository": git(HERE, "remote", "get-url", "origin"), "mishmeret_commit": commit, "project": project,
           "roles": [{"name": operator}] + [{"name": r, "worktrees": [tilde(w)], **({"runner": "pi"} if pi else {})}
                                            for r, w, pi in roles],
           "operator": operator,
           "guard": {"main": git(root, "symbolic-ref", "--short", "HEAD"),
                     **({"handover": ["~/Downloads"]} if knows else {}),
                     **({"foreign": [tilde(f) for f in foreign]} if foreign else {}),
                     **({"refs": {g: operator for g in protect}} if protect else {})}}
    with open(os.path.join(HERE, "project_shim.py"), encoding="utf-8") as fh:
        shim = fh.read()
    out = {".mishmeret/config.json": json.dumps(cfg, indent=2) + "\n", SHIM: shim,
           ".claude/hooks/role_guard.py": HOOK_SHIM.format(module="role_guard"),
           ".claude/link_skills.py": COMMAND_SHIM.format(module="link_skills"),
           ".claude/check.py": COMMAND_SHIM.format(module="check")}
    path = os.path.join(root, ".gitignore")
    ignore = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    if IGNORED not in ignore.splitlines():
        ignore += ("" if not ignore or ignore.endswith("\n") else "\n") + IGNORED + "\n"
    out[".gitignore"] = ignore
    if protect:
        out[".claude/hooks/ref_hook.py"] = HOOK_SHIM.format(module="ref_hook")
    # a role run by pi gets its agent file too (mishmeret-architect's condition 14): pi's line appends it, so its body
    # is where the project names the role's brief, for both runners
    for role, place, tree, pi in [(operator, "the main clone", root, False)] + [(r, f"{r}'s own worktree", w, pi)
                                                                               for r, w, pi in roles]:
        start = f"pi --role {role} (its whole line: setup_project.py's)" if pi else f"claude --agent {role} --name {role}"
        out[f".claude/agents/{role}.md"] = AGENT.format(role=role, project=project, place=place,
                                                        start=f"cd {tilde(tree)} && {start}")
    path = os.path.join(root, ".claude", "settings.json")
    settings = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    pre = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
    if not any("role_guard.py" in h.get("command", "") for e in pre for h in e.get("hooks", ())):
        pre.append(HOOK)
    out[".claude/settings.json"] = json.dumps(settings, indent=2) + "\n"
    return out


def refused(text):
    """config.py's refusal of the config `text`, or None: it is loaded as this tree reads it before it is written
    (girsa-architect's Q1), so a config the pin would refuse is never written."""
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, ".mishmeret"))
        p = os.path.join(d, ".mishmeret", "config.json")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)
        was = os.environ.get("MISHMERET_CONFIG")
        os.environ["MISHMERET_CONFIG"] = p
        try:
            config.load()
        except config.ConfigError as e:
            return str(e).replace(p, "the config it would write")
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
    p.add_argument("--write", action="store_true")
    a = p.parse_args(argv[1:])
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
    made = files(root, a.project, a.operator, roles, [full(f) for f in a.foreign], a.protect, commit)
    kept = os.path.join(root, ".mishmeret", "config.json")
    cfg = json.load(open(kept, encoding="utf-8")) if os.path.exists(kept) else json.loads(made[".mishmeret/config.json"])
    # A PIN WITH NO LINKER (mishmeret-verifier's LOW 2 on notes/PLAN-SKILLS-REACH.md): the config the project keeps names
    # the pin every start runs; one older than link_skills.py gets no shim and no link step, said, never a failing one
    linker = subprocess.run(["git", "-C", HERE, "cat-file", "-e", f"{cfg['mishmeret_commit']}:mishmeret/link_skills.py"],
                            capture_output=True).returncode == 0
    if not linker:
        del made[".claude/link_skills.py"]
        print(f"the pin {cfg['mishmeret_commit'][:9]} has no mishmeret/link_skills.py: no start line links the shipped "
              "skills - move the project's pin to a commit that has it (its operator's step), then run this again")
    # the check wrapper's shim (notes/PLAN-CHECK-WRAPPER.md), which the guard's refusal names: only where the pin has it
    if subprocess.run(["git", "-C", HERE, "cat-file", "-e", f"{cfg['mishmeret_commit']}:mishmeret/check.py"],
                      capture_output=True).returncode != 0:
        del made[".claude/check.py"]
    for rel, text in made.items():
        if rel == ".mishmeret/config.json":
            why = refused(text)
            if why:
                raise SystemExit(f"not written: {why}")
        path = os.path.join(root, rel)
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if old == text:
            print(f"  as it is   {rel}")
            continue
        if old is not None and rel not in (".claude/settings.json", ".gitignore"):     # these two gain a line
            said = "it differs from mishmeret/project_shim.py" if rel == SHIM else "compare it with what this would write"
            print(f"  KEPT       {rel} - the project's own, not replaced: {said}")
            continue
        written.append(rel)
        print(f"  {'wrote ' if a.write else 'writes'}     {rel}")
        if a.write:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            if rel.endswith(".py"):
                os.chmod(path, 0o755)
    checkout = full(os.environ.get("MISHMERET_DIR") or "~/work/mishmeret")
    pin = os.path.join(checkout, ".pins", commit)
    steps = [] if os.path.isdir(os.path.join(pin, "mishmeret")) else [
        ("the pin", f"git -C {tilde(checkout)} worktree add --detach {tilde(pin)} {commit}")]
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
    # the session behind the cd, the link step with it (mishmeret-verifier's LOW 1: `cd && link; claude` ran claude in
    # the terminal's folder when the cd failed)
    start = (lambda r: f"{{ {LINK} claude --agent {r} --name {r}; }}") if linker else \
        (lambda r: f"claude --agent {r} --name {r}")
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
    print(("\nThen, in your own terminal or the operator's, in order:" if a.write else
           "\nNothing written (--write writes it). Then, in order:"))
    for i, (what, command) in enumerate(steps, 1):
        print(f"{i}. {what}:\n   {command}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
