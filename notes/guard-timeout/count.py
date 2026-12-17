"""How many of an extract's commands the heredoc rule refuses, by role and by the writer (cat, tee), with its time.
    python3 count.py TREE CONFIG CMDS.jsonl"""
import collections
import importlib.util
import inspect
import json
import os
import sys
import time

tree, cfg, cmds = sys.argv[1:4]
os.environ["MISHMERET_CONFIG"] = cfg
sys.path.insert(0, os.path.join(tree, "mishmeret"))
spec = importlib.util.spec_from_file_location("rg", os.path.join(tree, "mishmeret", "role_guard.py"))
rg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rg)
takes_cwd = len(inspect.signature(rg.heredoc_write_refusal).parameters) > 1    # patch3's takes the record's cwd
n, roles, writers, worst = 0, collections.Counter(), collections.Counter(), (0.0, 0)
t0 = time.perf_counter()
for line in open(cmds):
    r = json.loads(line)
    n += 1
    t = time.perf_counter()
    why = (rg.heredoc_write_refusal(r.get("command", ""), r.get("cwd") or os.path.dirname(cfg)) if takes_cwd
           else rg.heredoc_write_refusal(r.get("command", "")))
    worst = max(worst, (time.perf_counter() - t, len(r.get("command", ""))))
    if why:
        roles[r.get("role")] += 1
        writers[why.split("`")[1] + (" (a here-string)" if "<<<" in r.get("command", "") else "")] += 1
print(os.path.basename(cmds), "commands", n, "refused", sum(roles.values()), dict(writers))
print("  by role", dict(roles.most_common(9)))
print("  time: all", round(time.perf_counter() - t0, 1), "s; slowest one", round(worst[0], 4), "s on", worst[1],
      "chars")
