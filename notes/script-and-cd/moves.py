"""Each cases3.json row `<prefix> cd|pushd /work/book && git reset --hard` from the worktree, run in /bin/bash with
`/tmp` for the folder: does the shell move? Held to the row's expected decision (a move is refused) - the guard's
reading of a cd behind a prefix against bash's own (mishmeret-architect's #1294 condition 4).
    python3 moves.py CASES"""
import json
import re
import subprocess
import sys

wrong = 0
for want, _, cwd, cmd in json.load(open(sys.argv[1], encoding="utf-8")):
    m = re.fullmatch(r"(.*?)\b(cd|pushd) /work/book && git reset --hard", cmd, re.S)
    if cwd != "/work/book-builder" or not m:
        continue
    line = f"cd /; {m.group(1)}{m.group(2)} /tmp >/dev/null 2>&1; pwd"
    moved = subprocess.run(["/bin/bash", "-c", line], capture_output=True, text=True).stdout.strip() != "/"
    agree = moved == (want == "REFUSED")
    wrong += not agree
    print(f"{'ok ' if agree else 'BAD'} {'moves' if moved else 'stays':6} {cmd!r}")
print("bash", subprocess.run(["/bin/bash", "-c", "echo $BASH_VERSION"], capture_output=True, text=True).stdout.strip(),
      "wrong:", wrong)
