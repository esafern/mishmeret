"""Commands the plan's grep (heredocs.py's W) counts as a heredoc file write that heredoc_write_refusal lets through.
    python3 missed.py TREE CONFIG CMDS.jsonl N"""
import collections
import importlib.util
import json
import os
import re
import sys

tree, cfg, cmds, n = sys.argv[1:5]
os.environ["MISHMERET_CONFIG"] = cfg
sys.path.insert(0, os.path.join(tree, "mishmeret"))
spec = importlib.util.spec_from_file_location("rg", os.path.join(tree, "mishmeret", "role_guard.py"))
rg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rg)
W = re.compile(r"(?:^|[;&|(]\s*|\n)\s*(?:\S+=\S+\s+)*(?:cat|tee)\b[^\n<]*?(>>?|\btee\b)\s*(\S+)[^\n]*<<-?\s*['\"]?\w+")
kinds, shown = collections.Counter(), 0
for line in open(cmds):
    c = json.loads(line).get("command", "")
    m = W.search(c)
    if m and not rg.heredoc_write_refusal(c):
        target = m.group(2)
        kinds["/dev/null" if "/dev/null" in target else "&" if target.startswith("&") else "other"] += 1
        if shown < int(n) and "/dev/null" not in target:
            shown += 1
            print(repr(c[max(0, m.start() - 60):m.end() + 40]))
print(dict(kinds))
