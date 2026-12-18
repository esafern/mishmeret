"""The commands two decision files judge differently, written as an extract of their own - to judge them again on
another tree (rule 45's old side re-run at the moment the new side ran: the time and id checks read the clock and
the Boards).
    python3 -I changed.py CMDS.jsonl OLD.jsonl NEW.jsonl OUT.jsonl"""
import json
import sys

cmds, old, new, out = sys.argv[1:5]
rows = open(cmds).readlines()
a = {r["i"]: bool(r.get("why")) for r in map(json.loads, open(old))}
b = {r["i"]: bool(r.get("why")) for r in map(json.loads, open(new))}
picked = [i for i in sorted(a) if i in b and a[i] != b[i]]
with open(out, "w") as fh:
    for i in picked:
        fh.write(rows[i])
print(len(picked), "changed")
