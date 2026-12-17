"""guard-measure's probe.py with a read that serves each `.sh` a body by its name, so a script's rule shows - and,
for the cd rows (mishmeret-architect's #1294 condition 5), a body whose refusal depends on the folder:
reset.sh `git reset --hard`; libreset.sh a function `r` holding it; push.sh `git push origin main` (refused anywhere);
lib.sh a function `f` killing the roles' tmux; libg.sh a function `g` pushing; kill.sh the kill at its top level.
    python3 probe3.py TREE TESTS_DIR CASES"""
import importlib.util
import json
import os
import sys

BODIES = {"reset.sh": "git reset --hard\n", "libreset.sh": "r() { git reset --hard; }\n",
          "push.sh": "git push origin main\n", "lib.sh": "f() { tmux kill-server; }\n",
          "libg.sh": "g() { git push origin main; }\n", "kill.sh": "tmux kill-server\n"}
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
    read = lambda p: BODIES.get(os.path.basename(str(p)))
    wrong = 0
    for want, role, cwd, cmd in json.load(open(cases, encoding="utf-8")):
        why = judge(rg, role, cmd, cwd, read, fakes)
        got = "REFUSED" if why else "let through"
        wrong += got != want
        print(f"{'ok ' if got == want else 'BAD'} {got:11} {cwd[6:]:13} {cmd!r:66} {(why or '')[24:52]}")
    print("wrong:", wrong)


if __name__ == "__main__":
    main(*sys.argv[1:])
