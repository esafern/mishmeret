"""From CMDS (the guard-measure skill's extract.py) and a decision file (its decide.py): each piped-check or
check-status refusal's taught line, as a CMDS line of its own (same cwd, role, folder), to OUT - for decide.py to
judge as `each` (notes/PLAN-CHECK-WRAPPER.md, the review's MEDIUM 1). Read-only on its inputs.
    python3 -I taught.py CMDS DECISIONS OUT"""
import json, re, sys
cmds, dec, out = sys.argv[1:4]
rows = [json.loads(l) for l in open(cmds)]
n = 0
with open(out, "w") as fh:
    for l in open(dec):
        d = json.loads(l); w = d.get("why") or ""
        m = re.match(r"refused by the role guard \[(piped-check|check-status)\]", w)
        if not m:
            continue
        t = re.search(r"(?:Run it as|first, as) `(.*?)`(?: - its last|, and the step)", w, re.S)
        if not t:
            print("NO LINE:", d["i"], w[:120]); continue
        fh.write(json.dumps(dict(rows[d["i"]], command=t.group(1))) + "\n"); n += 1
print("taught lines:", n)
