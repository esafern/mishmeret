"""guard-measure's probe.py with a read that serves every `.sh` a body - BODY - so a script's rule shows.
    python3 probe2.py TREE TESTS_DIR CASES"""
import importlib.util
import json
import os
import sys

BODY = "git push origin main\n"
SKILL = os.path.expanduser("~/work/mishmeret/.claude/skills/guard-measure")


def main(tree, tests, cases):
    sys.path[:0] = [SKILL, tests]
    import conftest  # noqa: F401
    from rules import judge
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(tree, "mishmeret", "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    norm = lambda p: os.path.normpath(p) + "/"
    ours = lambda p: norm(p).startswith(("/work/book/", "/work/book-"))
    fakes = {"main_tree": lambda p: norm(p).startswith("/work/book/") and "/work/book/.git" not in p,
             "project_tree": ours, "guarded": ours,
             "is_worktree": lambda p: (os.path.normpath(p).startswith("/work/book-")
                                       and os.path.normpath(p).count("/") == 2)}
    read = lambda p: BODY if str(p).endswith(".sh") else None
    for role, cwd, cmd in json.load(open(cases, encoding="utf-8")):
        why = judge(rg, role, cmd, cwd, read, fakes)
        print(f"{'REFUSED' if why else 'let through':11} {cmd!r:60} {(why or '')[24:60]}")


if __name__ == "__main__":
    main(*sys.argv[1:])
