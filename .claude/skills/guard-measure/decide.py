"""Rule 45's one side: the guard in GUARD_DIR (a folder holding role_guard.py and config.py - a `git archive` extract
of the old commit, or a copy of the new `mishmeret/`, never the tree being edited) judges every command in CMDS
(extract.py's output) at its cwd, as ROLE - or, ROLE `each`, as the role that ran it (extract.py's; with none, a
session with no role) - under the project config CONFIG, with the Bash rules the hook runs
(rules.py, held to role_guard.check by a test). Writes one JSON line per command to OUT: {"i", "why"} (the refusal or
null) or {"i", "fault"}. Git's tree lookups, the scripts it reads and each Board's state (the id check's) are memoized:
the Boards are read as they stand at the run, alike for both sides. Each side runs in its own process.

    python3 -I decide.py GUARD_DIR CONFIG CMDS ROLE OUT"""
import functools
import json
import os
import sys


def main(folder, cfg, cmds, role, out):
    os.environ["MISHMERET_CONFIG"] = cfg
    for k in ("CLAUDE_PROJECT_DIR", "MISHMERET_AS", "MISHMERET_TREE"):
        os.environ.pop(k, None)
    sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), folder]
    import role_guard as rg
    from rules import judge
    rg._git_dirs = functools.lru_cache(maxsize=None)(rg._git_dirs)
    rg.guarded_git_dirs = functools.lru_cache(maxsize=None)(rg.guarded_git_dirs)
    # a newer guard's reads of the refs (notes/PLAN-PROTECTED-REFS.md), and of each Board for the id check (1a), once
    for name in ("_checked_out", "_head", "board_state"):
        if hasattr(rg, name):
            setattr(rg, name, functools.lru_cache(maxsize=None)(getattr(rg, name)))
    read = functools.lru_cache(maxsize=None)(rg._read)
    with open(cmds, encoding="utf-8") as fh, open(out, "w", encoding="utf-8") as w:
        for i, line in enumerate(fh):
            r = json.loads(line)
            c, cwd = r["command"], r["cwd"] or os.path.expanduser("~")
            who = (r.get("role") or rg.NO_ROLE) if role == "each" else role
            try:
                w.write(json.dumps({"i": i, "why": judge(rg, who, c, cwd, read)}) + "\n")
            except Exception as e:
                w.write(json.dumps({"i": i, "fault": f"{type(e).__name__}: {e}"}) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    main(*sys.argv[1:])
