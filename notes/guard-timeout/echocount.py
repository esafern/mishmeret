"""The open door beside [heredoc-write] (mishmeret-architect's condition 7; mishmeret-verifier's LOW 2 on 958d2dd):
echo or printf writing 500 characters or more into a file, read by the guard's own readers - each statement of
_segments, its program past PREFIX_AT, its targets by write_targets, not /dev/ - and the text before the statement's
first redirection measured. Counts only; the commands stay in scratch.
    python3 -I echocount.py TREE CONFIG CMDS.jsonl"""
import importlib.util
import json
import os
import re
import sys

tree, cfg, cmds = sys.argv[1:4]
os.environ["MISHMERET_CONFIG"] = cfg
sys.path.insert(0, os.path.join(tree, "mishmeret"))
spec = importlib.util.spec_from_file_location("rg", os.path.join(tree, "mishmeret", "role_guard.py"))
rg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rg)
n = at500 = at1000 = 0
for line in open(cmds, encoding="utf-8"):
    command = json.loads(line)["command"]
    n += 1
    if "echo" not in command and "printf" not in command:
        continue
    masked = rg.mask(command)
    longest = 0
    for start, at, end, _, _, _ in rg._segments(command, masked):
        rest = masked[rg.PREFIX_AT.match(masked, at).end():end].split()
        if not rest or os.path.basename(rest[0]) not in ("echo", "printf"):
            continue
        if not any(not p.startswith("/dev/") for _, _, p in rg.write_targets(command[start:end], "/")):
            continue
        cut = re.search(r"\d*>>?|&>", masked[at:end])
        longest = max(longest, (cut.start() if cut else end - at))
    at500 += longest >= 500
    at1000 += longest >= 1000
print(f"{os.path.basename(cmds)}: {n} commands; echo or printf into a file with 500 characters or more: {at500}, "
      f"1,000 or more: {at1000}")
