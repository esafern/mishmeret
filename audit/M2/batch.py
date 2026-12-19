"""Run many probes: each line of the input file is ROLE|CWD|command (or ROLE|CWD|@Tool|{json}).
Expectation prefix optional: 'want=DENY ' before ROLE. Prints one line per probe; appends to results file."""
import json, sys
sys.path.insert(0, "/tmp/m2probe")
from g import run
out = open(sys.argv[2], "a")
for line in open(sys.argv[1]):
    line = line.rstrip("\n")
    if not line.strip() or line.startswith("#"):
        continue
    role, cwd, rest = line.replace("<NL>", "\n").split("|", 2)
    if rest.startswith("@"):
        tool, inp = rest[1:].split("|", 1)
        rc, why = run(role, cwd, tool, json.loads(inp))
    else:
        rc, why = run(role, cwd, "Bash", {"command": rest})
    res = "ALLOW" if rc == 0 else "DENY" if rc == 2 else f"RC{rc}"
    s = f"{res:5} {role:11} {cwd.replace('/tmp/scr/','')}: {rest}   || {why[:110]}"
    print(s); out.write(s + "\n"); out.flush()
