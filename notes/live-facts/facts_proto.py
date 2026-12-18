"""Rule reach 2's prototype read (notes/PLAN-LIVE-FACTS.md, THE PROTOTYPE; kept by the verifier's NOTE 3, #1425): the
status-report skill's discovery (every tree beside the checkout whose config names a mishmeret_commit, grouped by git
dir, each worktree's pin), plus Mishmeret's own row; for each project its main, origin/main, shim and Board pid. Read
only; one JSON line per project and the time taken. The build's board.py facts roots at config.main_clone's parent,
not at this script's CHECKOUT argument.

    python3 -I notes/live-facts/facts_proto.py CHECKOUT       e.g. ~/work/mishmeret
"""
import glob
import json
import os
import subprocess
import sys
import time

MINE = os.path.abspath(os.path.expanduser(sys.argv[1]))
WORK = os.path.dirname(MINE)
HOME = os.path.expanduser("~")
CONFIGS = (os.path.join(".mishmeret", "config.json"), os.path.join(".claude", "mishmeret.json"))
SHIMS = (os.path.join(".mishmeret", "mishmeret_shim.py"), os.path.join(".claude", "mishmeret_shim.py"))


def git(tree, *args):
    r = subprocess.run(["git", "-C", tree, *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def config(tree):
    path = next((os.path.join(tree, p) for p in CONFIGS if os.path.isfile(os.path.join(tree, p))), None)
    return (path, json.load(open(path, encoding="utf-8"))) if path else (None, {})


def pid_on(port):
    r = subprocess.run(["lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-t"], capture_output=True, text=True)
    return r.stdout.split()


def row(name, tree, path, cfg):
    trees = []
    listing = git(tree, "worktree", "list", "--porcelain") or ""
    for wt in sorted(l[len("worktree "):] for l in listing.splitlines() if l.startswith("worktree ")):
        if os.sep + ".pins" + os.sep in wt:
            continue        # Mishmeret's own pinned snapshots: the code the hooks run, not a project's tree
        wt_cfg = config(wt)[1]
        if "mishmeret_commit" in wt_cfg:
            trees.append([wt.replace(HOME, "~"), wt_cfg["mishmeret_commit"][:7]])
    port = cfg.get("board_port")
    return {"project": name, "config": path.replace(HOME, "~"),
            "shim": next((p for p in SHIMS if os.path.isfile(os.path.join(tree, p))), None),
            "main": (git(tree, "rev-parse", "main") or "")[:7],
            "origin/main": (git(tree, "rev-parse", "origin/main") or "")[:7],
            "pins": trees, "board": port, "board_pid": pid_on(port) if port else None}


t0 = time.time()
path, cfg = config(MINE)
rows = [row(cfg["project"], MINE, path, cfg)]
seen = {git(MINE, "rev-parse", "--path-format=absolute", "--git-common-dir")}
for tree in sorted(glob.glob(os.path.join(WORK, "*/"))):
    path, cfg = config(tree)
    if "mishmeret_commit" not in cfg or os.path.isdir(os.path.join(tree, "mishmeret")):
        continue
    gd = git(tree, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if gd in seen:
        continue
    seen.add(gd)
    main_tree = os.path.dirname(gd)          # the main clone, not the first worktree the glob met
    path, cfg = config(main_tree)
    rows.append(row(cfg.get("nickname") or cfg["project"], main_tree, path, cfg))
for r in rows:
    print(json.dumps(r))
print(f"{time.time() - t0:.2f} s", file=sys.stderr)
