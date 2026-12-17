"""mishmeret-architect's #1294 B (condition 6): commands with a cd after a keyword (KEYWORD_CD) followed by a reader
that judges where the shell was (`_dir_before`): a `.sh` run, a shell string (`bash -c`), land.py, or a write (`>`,
cp, mv, rm, tee). By its kind, and how many name a folder other than `.`/`..`/a variable alone.
    python3 -I bcount.py TREE CONFIG CMDS.jsonl"""
import collections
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
KINDS = {"script": r"\.sh\b", "shell string": r"\b(?:bash|sh|zsh)\s+(?:-\w+\s+)*-\w*c\b", "land.py": r"\bland\.py\b",
         "write": r"(?<![<>&\d])>>?(?!&)|\b(?:cp|mv|rm|tee)\s"}
n, kinds, rows, targets = 0, collections.Counter(), 0, collections.Counter()
for line in open(cmds):
    c = json.loads(line).get("command", "")
    n += 1
    if not re.search(r"\b(?:cd|pushd)\b", c):
        continue
    masked = rg.mask(c)
    k = next(rg.KEYWORD_CD.finditer(masked), None)
    if not k:
        continue
    after = masked[k.end():]
    found = [name for name, pat in KINDS.items() if re.search(pat, after)]
    if found:
        rows += 1
        kinds.update(found)
        t = c[k.start(2):k.end(2)] if k.group(2) else "(home)"
        targets["a variable" if t.startswith(("$", '"$'))
                else "a scratch or /tmp folder" if "tmp" in t or "scratch" in t
                else "a project's tree" if "/work/" in t or t.startswith("~/work") else t if t in (".", "..", "-")
                else "other"] += 1
print(os.path.basename(cmds), "commands", n, "with a keyword's cd then a reader of the place", rows, dict(kinds))
print("  the cd's folder:", dict(targets))
