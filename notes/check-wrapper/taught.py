"""From CMDS (the guard-measure skill's extract.py) and a decision file (its decide.py): each piped-check or
check-status refusal's taught line, as a CMDS line of its own (same cwd, role, folder), to OUT - for decide.py to
judge as `each` (notes/PLAN-CHECK-WRAPPER.md, the review's MEDIUM 1). Each line is also read by `bash -n` (the build
check's LOW 1); a line taught as the check alone, to be put where it stands, is counted apart. Read-only on its inputs.
    python3 -I taught.py CMDS DECISIONS OUT"""
import json, re, subprocess, sys
cmds, dec, out = sys.argv[1:4]
rows = [json.loads(l) for l in open(cmds)]
n = alone = bad = 0
with open(out, "w") as fh:
    for l in open(dec):
        d = json.loads(l); w = d.get("why") or ""
        m = re.match(r"refused by the role guard \[(piped-check|check-status)\]", w)
        if not m:
            continue
        t = re.search(r"(?:[Rr]un it as|first, as) `(.*?)`(?: - its last|, and the step|(, put where))", w, re.S)
        if not t:
            print("NO LINE:", d["i"], w[:120]); continue
        alone += bool(t.group(2))
        if subprocess.run(["bash", "-n", "-c", t.group(1)], capture_output=True).returncode:
            bad += 1; print("DOES NOT PARSE:", d["i"])
        fh.write(json.dumps(dict(rows[d["i"]], command=t.group(1))) + "\n"); n += 1
print(f"taught lines: {n}; the check alone, put where it stands: {alone}; not parsed by bash -n: {bad}")
