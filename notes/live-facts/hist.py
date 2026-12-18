"""Rule reach 2, condition 4 (notes/PLAN-LIVE-FACTS.md, THE HISTORY): the pattern over every line ever added to a
project's state files on main. Prints the counts and the commits a day it would have refused; writes each match
(commit, date, file, the matched text, the line) to OUT for reading. Read only:

    python3 -I notes/live-facts/hist.py TREE STATE_GLOB OUT     e.g. ~/work/mishmeret 'notes/STATE-*.md' <scratch>/m.txt
"""
import collections
import re
import subprocess
import sys

# the plan's Design 3, as measured; the build's size_report.live_values() is the one shipped copy
LIVE = re.compile(r"""(?ix)
    (?<![(-])(?<!since\sthe\s)\b(?:own\s+)?pin(?:s|ned)?:?\s+(?:is\s+|at\s+)?(?:Mishmeret\s+)?[0-9a-f]{7,40}\b
  | \borigin[\s/]main\s+(?:is\s+|at\s+)?[0-9a-f]{7,40}\b
  | \b(?:head|main)\s+(?:is|at)\s+[0-9a-f]{7,40}\b
  | \bpid\s*[0-9]{2,}\b(?![^.;]{0,3}stopped)
""")
URL = re.compile(r"https?://\S+")

tree, glob_, out = sys.argv[1:4]
log = subprocess.run(["git", "-C", tree, "log", "-p", "-U0", "--format=@@C %h %ad", "--date=short", "main", "--",
                      glob_], capture_output=True, text=True, check=True).stdout
added = matched = 0
commits, by_kind, by_file, rows = set(), collections.Counter(), collections.Counter(), []
days = set()
commit = date = path = None
for line in log.splitlines():
    if line.startswith("@@C "):
        _, commit, date = line.split()
        days.add(date)
    elif line.startswith("+++ "):
        path = line[6:] if line.startswith("+++ b/") else None
    elif line.startswith("+") and path:
        added += 1
        hits = [m.group(0) for m in LIVE.finditer(URL.sub("<URL>", line[1:]))]
        if hits:
            matched += 1
            commits.add(commit)
            by_file[path.rsplit("/", 1)[-1]] += 1
            for h in hits:
                by_kind[re.sub(r"[0-9a-f]{7,40}|[0-9]{2,}", "N", h.lower()).split()[0]] += 1
            rows.append(f"{commit} {date} {path.rsplit('/', 1)[-1]} {hits} | {line[1:].strip()[:220]}")
with open(out, "w", encoding="utf-8") as fh:
    fh.write("\n".join(rows) + "\n")
print(f"added lines {added}; matched {matched} in {len(commits)} commits over {len(days)} days with a state commit")
print("by file:", dict(by_file.most_common()))
print("by first word:", dict(by_kind.most_common()))
per_day = collections.Counter(r.split()[1] for r in {r.split()[0] + " " + r.split()[1] for r in rows})
print("refused commits by day:", dict(sorted(per_day.items())))
