"""The commands two prototypes' heredoc rules judge differently (patch2's took the command alone, patch3's the cwd
too), each with the refusal and the statement's head, home folders as `~`.
    python3 -I differ.py OLD_TREE NEW_TREE CONFIG CMDS.jsonl"""
import importlib.util
import inspect
import json
import os
import re
import sys

a_tree, b_tree, cfg, cmds = sys.argv[1:5]
os.environ["MISHMERET_CONFIG"] = cfg


def load(tree, name):
    sys.path.insert(0, os.path.join(tree, "mishmeret"))
    spec = importlib.util.spec_from_file_location(name, os.path.join(tree, "mishmeret", "role_guard.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    sys.path.pop(0)
    f = m.heredoc_write_refusal
    return f if len(inspect.signature(f).parameters) > 1 else (lambda c, cwd: f(c))


a, b = load(a_tree, "rg_a"), load(b_tree, "rg_b")
home = os.path.expanduser("~")
n = 0
for i, line in enumerate(open(cmds)):
    r = json.loads(line)
    c, cwd = r.get("command", ""), r.get("cwd") or os.path.dirname(cfg)
    if "<<" not in c:
        continue
    x, y = a(c, cwd), b(c, cwd)
    if bool(x) != bool(y):
        n += 1
        at = c.find("<<")
        print(i, "OLD" if x else "NEW", "refuses:", (x or y)[:110].replace(home, "~"))
        print("    ", repr(c[max(0, at - 90):at + 30]).replace(home, "~")[:200])
print("differ:", n)
