"""For each command of compare.py's changes, what main's SCRIPT/TMUX_SCRIPT and the prototype's scripts_run read.
    python3 why.py OLD_TREE NEW_TREE CONFIG CMDS.jsonl NEEDLE..."""
import importlib.util
import json
import os
import sys


def load(tree, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(tree, "mishmeret", "role_guard.py"))
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.join(tree, "mishmeret"))
    spec.loader.exec_module(m)
    return m


old_tree, new_tree, config, cmds, *needles = sys.argv[1:]
os.environ["MISHMERET_CONFIG"] = config
old, new = load(old_tree, "rg_old"), load(new_tree, "rg_new")
seen = set()
for line in open(cmds):
    c = json.loads(line)["command"]
    if not any(n in c for n in needles) or c in seen:
        continue
    seen.add(c)
    mo, mn = old.mask(c), new.mask(c)
    print("== len", len(c))
    print("  old SCRIPT:", [c[m.start(1):m.end(1)][:80] for m in old.SCRIPT.finditer(mo)])
    print("  old TMUX_SCRIPT:", [c[m.start(3):m.end(3)][:80] for m in old.TMUX_SCRIPT.finditer(mo)])
    print("  new:", [(p[:80], (m.group(2), m.group(4))) for m, p, a in new.scripts_run(c, mn)])
