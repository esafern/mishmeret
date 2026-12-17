"""land.py commit/land calls that give a single-value option more than once (argparse keeps the last and says
nothing). Each hit printed (SHOW=1), to read by hand: one in a quoted text names land.py, it does not run it.
    [SHOW=1] python3 -I repeats.py CMDS.jsonl..."""
import collections
import json
import os
import re
import shlex
import sys

OPTS = ("--tests", "--because", "--plan", "-F")
for path in sys.argv[1:]:
    n, hits = 0, collections.Counter()
    for line in open(path):
        c = json.loads(line).get("command", "")
        for m in re.finditer(r"land\.py\s+(?:commit|land)\b[^\n;&|]*", c):
            n += 1
            try:
                words = shlex.split(m.group(0))
            except ValueError:
                words = m.group(0).split()
            twice = [o for o in OPTS if sum(w == o or w.startswith(o + "=") for w in words) > 1]
            if twice:
                hits.update(twice)
                if os.environ.get("SHOW"):
                    print("  ", twice, repr(c[max(0, m.start() - 80):m.end()])[:400])
    print(path.rsplit("/", 1)[-1], "land.py commit/land calls", n, "an option twice", dict(hits))
