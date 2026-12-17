"""The extract's commands that source a word and hold `.sh` - the 2,321 of the first project's on which the sourced
cut was measured (notes/PLAN-SCRIPT-AND-CD.md, Measure; mishmeret-verifier's NIT 2 on bad6649).
    python3 pick_sourced.py IN.jsonl OUT.jsonl"""
import re
import sys

SOURCED = re.compile(r"(?<![\w-])(?:source|\.)\s+\S")
n = 0
with open(sys.argv[2], "w") as out:
    for line in open(sys.argv[1]):
        if ".sh" in line and SOURCED.search(line):
            out.write(line)
            n += 1
print("sourced-and-.sh", n)
