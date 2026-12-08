"""HOW THIS PROJECT RUNS MISHMERET: every hook and command in `.claude/` is a few lines that call `stand_in` here. It runs
the same-named module of the ONE Mishmeret commit `.claude/mishmeret.json` names (`mishmeret_commit`), from that commit's
own worktree, `<checkout>/.pins/<sha>` - so the code every hook runs and the config it reads change in one commit. The
checkout is `~/work/mishmeret`, or MISHMERET_DIR. A command (never a hook, whose environment is Claude Code's) may name
another tree in MISHMERET_TREE - a branch being built. The README's "How a project uses it"; this file is the project's
own, the one bootstrap copy (the first project's, Girsa's `.claude/mishmeret_shim.py`, less its retired variable names).

    stand_in(__name__, ".claude/board/board.py", "board", "command")

Run as a script, the moved module runs as `__main__` with the same arguments and its exit status; imported, the moved
module is put in `sys.modules` under the old name, so the importer gets it.

WHAT A FAULT DOES IS THE PATH'S OWN: a missing checkout or pin, an unreadable config, a fault in the import or the run -
each prints its sentence and exits 2 where the path `refuses` (it guards: a 1 would let the action through), 1 where it
`reports` or is a command."""
import json
import os
import runpy
import sys
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, ".claude", "mishmeret.json")
KINDS = {"refuses": 2, "reports": 1, "command": 1}


class Missing(Exception):
    pass


def tree(kind):
    """The Mishmeret tree to run: MISHMERET_TREE for a command, else the pinned commit's worktree. Raises Missing with
    the sentence to print."""
    if kind == "command" and os.environ.get("MISHMERET_TREE"):
        return os.environ["MISHMERET_TREE"]
    with open(CONFIG, encoding="utf-8") as fh:
        cfg = json.load(fh)
    checkout = os.path.expanduser(os.environ.get("MISHMERET_DIR") or "~/work/mishmeret")
    if not os.path.isdir(checkout):
        raise Missing(f"Mishmeret is not at {checkout}: in your own terminal, clone {cfg['repository']} there, or set "
                      f"MISHMERET_DIR to its checkout.")
    sha = cfg["mishmeret_commit"]
    pin = os.path.join(checkout, ".pins", sha)
    if not os.path.isdir(os.path.join(pin, "mishmeret")):
        raise Missing(f"Mishmeret's pinned commit {sha} has no worktree at {pin}: in your own terminal, run\n"
                      f"git -C {checkout} fetch\nthen\ngit -C {checkout} worktree add --detach {pin} {sha}")
    return pin


def _prepare(old, kind):
    pkg = os.path.join(tree(kind), "mishmeret")
    # A CONFIG A SHIM SET IS ITS OWN TREE'S, NEVER ANOTHER'S: a value a shim set (marked in MISHMERET_CONFIG_BY_SHIM)
    # gives way to this shim's own; one set by hand - a test's placeholder project - is kept.
    if os.environ.get("MISHMERET_CONFIG") in (None, os.environ.get("MISHMERET_CONFIG_BY_SHIM")):
        os.environ["MISHMERET_CONFIG"] = os.environ["MISHMERET_CONFIG_BY_SHIM"] = CONFIG
    os.environ["MISHMERET_AS"] = old
    # FIRST on the path, every time: a shim's folder put in front of it later would make the moved name find the shim
    # again, which imports itself until Python's recursion limit
    while pkg in sys.path:
        sys.path.remove(pkg)
    sys.path.insert(0, pkg)
    return pkg


def _fail(old, kind, said):
    print(f"{said} ({old} did not run.)", file=sys.stderr)
    sys.exit(KINDS[kind])


# VISITOR MODE (message #83; notes/PLAN-VISITOR.md, notes/design/visitor-2026-12-07.md): a fresh clone explored with
# Claude Code on a machine with no Mishmeret set up. These hooks alone step aside - the ones .claude/settings.json
# names, and its status line; never the ref hook, whose input (git's ref lines) carries no role.
VISITOR_HOOKS = (".claude/hooks/role_guard.py", ".claude/hooks/board_hook.py", ".claude/hooks/finish_hook.py",
                 ".claude/hooks/statusline.py")
VISITOR_START = ("This is a fresh clone of Mishmeret, on a machine with no Mishmeret set up: its hooks step aside "
                 "(visitor mode), so nothing of Mishmeret guards this session. Start in tutorial mode: read TUTORIAL.md "
                 "at the repository's root and follow it.")
VISITOR_AGAIN = ("Visitor mode: this fresh clone's Mishmeret hooks step aside (no Mishmeret is set up on this machine). "
                 "The tutorial is TUTORIAL.md at the repository's root; go on from where the conversation is.")
VISITOR_HINT = "\nExploring a fresh clone? See TUTORIAL.md."


def _visitor(old):
    """True, once a SessionStart's context is printed, when the hook `old` runs in a visitor's session: no `.pins/` at
    the checkout tree() reads (none made on this machine), and no role signal - no `agent_type` in an input without an
    `agent_id` (a subagent's is its own type), no MISHMERET_ROLE or CLAUDE_CODE_AGENT. Any role signal keeps the guard.
    stdin is read only when it is not a terminal: a hook run by hand never waits."""
    if old not in VISITOR_HOOKS:
        return False
    checkout = os.path.expanduser(os.environ.get("MISHMERET_DIR") or "~/work/mishmeret")
    if os.path.isdir(os.path.join(checkout, ".pins")) or os.environ.get("MISHMERET_ROLE") \
            or os.environ.get("CLAUDE_CODE_AGENT") or sys.stdin is None or sys.stdin.isatty():
        return False
    try:
        event = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        return False
    if not isinstance(event, dict) or (event.get("agent_type") and not event.get("agent_id")):
        return False
    if event.get("hook_event_name") == "SessionStart":
        text = VISITOR_START if event.get("source", "startup") == "startup" else VISITOR_AGAIN
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}))
    return True


def stand_in(name, old, module, kind):
    """Run (`name` is "__main__") or stand in for (imported) the moved `module`; `old` is this path, from the root."""
    if kind not in KINDS:
        raise ValueError(f"kind {kind!r}: one of {', '.join(KINDS)}")
    if name != "__main__":
        _prepare(old, "command" if kind == "command" else kind)
        sys.modules.pop(module, None)
        moved = __import__(module)
        sys.modules[name] = moved
        return moved
    try:
        pkg = _prepare(old, kind)
    except Missing as e:
        if _visitor(old):
            sys.exit(0)
        _fail(old, kind, str(e) + VISITOR_HINT)
    except Exception:
        _fail(old, kind, "Mishmeret could not be found: " + traceback.format_exc().strip())
    path = os.path.join(pkg, module + ".py")
    sys.argv[0] = path
    try:
        runpy.run_path(path, run_name="__main__")
    except SystemExit:
        raise
    except Exception:
        _fail(old, kind, traceback.format_exc().strip())
    sys.exit(0)


def main(argv):
    """`--sh NAME OLD ARGS...`: the shell script NAME of the tree, run by /bin/bash with ARGS, after the same checks - the
    root's agents.sh and agents-morning.sh (notes/PLAN-RELATIONSHIPS.md step 3: the watch runs `<root>/agents.sh
    --watch`; girsa-verifier's NOTE 2 on step 2). As the first project's own shim does it."""
    if len(argv) < 3 or argv[0] != "--sh":
        print("usage: mishmeret_shim.py --sh NAME OLD [ARGS...]", file=sys.stderr)
        return 2
    script, old = argv[1], argv[2]
    try:
        pkg = _prepare(old, "command")
    except Missing as e:
        _fail(old, "command", str(e) + VISITOR_HINT)
    except Exception:
        _fail(old, "command", "Mishmeret could not be found: " + traceback.format_exc().strip())
    os.execv("/bin/bash", ["/bin/bash", os.path.join(pkg, script)] + argv[3:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
