"""For the newly let-through commands: what main's SCRIPT read as a run script, and what the prototype reads.
    python3 why4.py OLD NEW CONFIG CMDS R45OLD R45NEW"""
import importlib.util
import json
import os
import sys

old_t, new_t, cfg, cmds, ro, rn = sys.argv[1:7]
os.environ["MISHMERET_CONFIG"] = cfg
sys.path.insert(0, os.path.join(old_t, "mishmeret"))     # config.py: the prototype changes role_guard.py alone


def load(tree, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(tree, "mishmeret", "role_guard.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


old, new = load(old_t, "rg_old"), load(new_t, "rg_new")
olds = [json.loads(l) for l in open(ro)]
news = [json.loads(l) for l in open(rn)]
rows = [json.loads(l) for l in open(cmds)]
for i, (a, b) in enumerate(zip(olds, news)):
    if a.get("why") and not b.get("why"):
        c = rows[i]["command"]
        mo, mn = old.mask(c), new.mask(c)
        o = [(c[m.start(1):m.end(1)], repr(c[max(0, m.start() - 30):m.end(1)])) for m in old.SCRIPT.finditer(mo)]
        n = [(p, a2) for _, p, a2 in new.scripts_run(c, mn)]
        print(i, "main read:", o[:3])
        print("   prototype read:", n[:3])
