"""HOW THIS PROJECT RUNS MISHMERET: every hook and command in `.claude/` is a few lines that call `stand_in` here. It runs
the same-named module of the ONE Mishmeret commit `.claude/mishmeret.json` names (`mishmeret_commit`), from that commit's
own worktree, `<checkout>/.pins/<sha>` - so the code every hook runs and the config it reads change in one commit. The
checkout is MISHMERET_DIR, else this clone's own main clone (checkout()). A command (never a hook, whose environment
is Claude Code's) may name another tree in MISHMERET_TREE - a branch being built. The README's "How a project uses
it"; this file is the project's own, the one bootstrap copy (the first project's, Girsa's `.claude/mishmeret_shim.py`,
less its retired variable names).

    stand_in(__name__, ".claude/board/board.py", "board", "command")

Run as a script, the moved module runs as `__main__` with the same arguments and its exit status; imported, the moved
module is put in `sys.modules` under the old name, so the importer gets it.

WHAT A FAULT DOES IS THE PATH'S OWN: a missing checkout or pin, an unreadable config, a fault in the import or the run -
each prints its sentence and exits 2 where the path `refuses` (it guards: a 1 would let the action through), 1 where it
`reports` or is a command."""
import glob
import json
import os
import runpy
import subprocess
import sys
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, ".claude", "mishmeret.json")
KINDS = {"refuses": 2, "reports": 1, "command": 1}


class Missing(Exception):
    pass


def checkout():
    """The Mishmeret checkout whose `.pins/` this clone runs from: MISHMERET_DIR, else the main clone of this clone
    itself - config.main_clone's command on ROOT, never the session's cwd - else ROOT (no git: a zip download). Until
    2026-12-13 it was `~/work/mishmeret`, so a clone anywhere else read another clone's `.pins/`
    (notes/PLAN-FRESH-CLONE-LOCKOUT.md: a cloud clone and an outside user's were locked out, reads included)."""
    if os.environ.get("MISHMERET_DIR"):
        return os.path.expanduser(os.environ["MISHMERET_DIR"])
    try:
        out = subprocess.run(["git", "-C", ROOT, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                             capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return ROOT
    return os.path.dirname(out.stdout.strip()) if out.returncode == 0 and out.stdout.strip() else ROOT


def tree(kind):
    """The Mishmeret tree to run: MISHMERET_TREE for a command, else the pinned commit's worktree. Raises Missing with
    the sentence to print."""
    if kind == "command" and os.environ.get("MISHMERET_TREE"):
        return os.environ["MISHMERET_TREE"]
    with open(CONFIG, encoding="utf-8") as fh:
        cfg = json.load(fh)
    where = checkout()
    if not os.path.isdir(where):
        raise Missing(f"Mishmeret is not at {where}: clone {cfg['repository']} there, or set MISHMERET_DIR to its "
                      "checkout.")
    sha = cfg["mishmeret_commit"]
    pin = os.path.join(where, ".pins", sha)
    if not os.path.isdir(os.path.join(pin, "mishmeret")):
        raise Missing(f"Mishmeret's pinned commit {sha} has no worktree at {pin}. It is made by the config's operator "
                      f"({cfg.get('operator')}), or on a machine with none, from a terminal on it:\n"
                      f"git -C {where} fetch\nthen\ngit -C {where} worktree add --detach {pin} {sha}")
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
GUARD_HOOK = VISITOR_HOOKS[0]


def _event():
    """The hook's input, read from stdin ONCE for _visitor() and _reads_pass() both (V142 NOTE 1) - None when stdin is
    a terminal (a hook run by hand never waits) or holds no JSON object."""
    if sys.stdin is None or sys.stdin.isatty():
        return None
    try:
        event = json.loads(sys.stdin.read() or "{}")
    except (ValueError, RecursionError):        # RecursionError: nested too deep to read; uncaught it exits 1, a pass
        return None
    return event if isinstance(event, dict) else None


def _kept(event):
    """Why a session is not a visitor: each role signal by its name and value, and the `.pins/` folder - [] for none."""
    why = [f"{v}={os.environ[v]}" for v in ("MISHMERET_ROLE", "CLAUDE_CODE_AGENT") if os.environ.get(v)]
    if event and event.get("agent_type") and not event.get("agent_id"):
        why.append(f"agent_type {event['agent_type']} with no agent_id")
    pins = os.path.join(checkout(), ".pins")
    if os.path.isdir(pins):
        why.append(f"the folder {pins}")
    return why


def _visitor(old, event):
    """True, once a SessionStart's context is printed, when the hook `old` runs in a visitor's session: no `.pins/` at
    the checkout tree() reads (none made on this machine), and no role signal - no `agent_type` in an input without an
    `agent_id` (a subagent's is its own type), no MISHMERET_ROLE or CLAUDE_CODE_AGENT. Any role signal keeps the
    guard."""
    if old not in VISITOR_HOOKS or event is None or _kept(event):
        return False
    if event.get("hook_event_name") == "SessionStart":
        text = VISITOR_START if event.get("source", "startup") == "startup" else VISITOR_AGAIN
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}))
    return True


# A MISSING PIN, FOR EVERY SESSION THAT IS NOT A VISITOR (notes/PLAN-FRESH-CLONE-LOCKOUT.md, mishmeret-architect's
# conditions 4-6; the reviewer's Board #52 A): with no guard to run, these tools alone pass, and only inside this clone,
# and only while no `guard.sensitive_paths` entry lies inside it - a narrower rule than the guard's, never a copy of it,
# held to it one way by a test (the shim never passes what the guard refuses). Every other tool is refused.
READS = ("Read", "Grep", "Glob", "ToolSearch")


def _inside(path, root):
    path, root = os.path.realpath(path).casefold(), os.path.realpath(root).casefold().rstrip(os.sep)
    return path == root or path.startswith(root + os.sep)


def _reads_pass(event):
    """True when the guard's hook may let `event`'s call through with its pin missing."""
    tool, args, cwd = event.get("tool_name"), event.get("tool_input") or {}, event.get("cwd")
    if tool not in READS:
        return False
    if tool == "ToolSearch":                    # a query: no file, nothing sent out
        return True
    try:
        with open(CONFIG, encoding="utf-8") as fh:
            listed = json.load(fh).get("guard", {}).get("sensitive_paths", [])
    except (OSError, ValueError, AttributeError):
        return False
    files = [q for p in listed for q in glob.glob(os.path.expanduser(p))] + [os.path.expanduser(p) for p in listed]
    files += [os.path.join(d, x) for q in files if q.endswith(os.sep) for d, dirs, names in os.walk(q)
              for x in dirs + names]            # a folder's entry, read as the guard reads it
    if any(_inside(f, ROOT) for f in files):    # a secret inside the clone: nothing passes, as before
        return False
    path = os.path.expanduser(args.get("file_path" if tool == "Read" else "path") or ("" if tool == "Read" else "."))
    if not path or not (os.path.isabs(path) or cwd):
        return False                            # no base for a relative path (V142 LOW 1)
    path = os.path.join(cwd or "", path)
    if tool == "Glob":                          # the pattern joined and normalized: a `..` may not climb out
        pattern = os.path.normpath(os.path.join(path, os.path.expanduser(args.get("pattern") or "")))
        if not _inside(pattern, ROOT):
            return False
    if not _inside(path, ROOT):
        return False
    # a file with a second name may be a secret from outside the clone, and one that no list here holds: the guard
    # closes some that no config names (a Glob gives names alone; git checks a file out with one name)
    return tool == "Glob" or not (os.path.isfile(path) and os.stat(path).st_nlink > 1)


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
        event = _event() if old in VISITOR_HOOKS else None
        if _visitor(old, event):
            sys.exit(0)
        if old == GUARD_HOOK:
            try:
                passes = bool(event) and _reads_pass(event)
            except Exception:                   # a fault refuses: uncaught it would exit 1, a pass
                passes = False
            if passes:
                sys.exit(0)
            kept = _kept(event)
            _fail(old, kind, f"{e}\nThe guard is kept because of {', '.join(kept) or 'no role signal and no .pins/'}; "
                  f"Read, Grep and Glob inside {ROOT}, and ToolSearch, still pass - this "
                  f"{(event or {}).get('tool_name') or 'call'} is refused until the pin is made." + VISITOR_HINT)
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
