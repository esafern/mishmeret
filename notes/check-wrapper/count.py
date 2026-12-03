"""Count the role guard's refusals in Claude Code transcripts, per transcript folder (a worktree, so a role) and kind.
A refusal is a tool_result whose text holds 'refused by the role guard'; each tool_use_id counted once."""
import collections, glob, json, os, re, sys
root = os.path.expanduser("~/.claude/projects")
KINDS = [("piped", r"is piped into"), ("check-status", r"cannot stop `"), ("in-place", r"in-place|sed -i"),
         ("main-tree", r"main (tree|clone)"), ("tmux", r"tmux|LIVE panes"), ("time", r"minute|clock"),
         ("push", r"push"), ("stash", r"stash")]
per, kinds, first, last, seen = collections.Counter(), collections.Counter(), {}, {}, set()
for path in glob.glob(f"{root}/*/*.jsonl") + glob.glob(f"{root}/*/*/subagents/*.jsonl"):
    folder = os.path.relpath(path, root).split(os.sep)[0].replace(os.path.expanduser("~").replace("/", "-"), "~")
    if not re.search(sys.argv[1], folder):
        continue
    for line in open(path, encoding="utf-8", errors="replace"):
        if "refused by the role guard" not in line:
            continue
        try:
            r = json.loads(line)
        except ValueError:
            continue
        content = (r.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for c in content:
            if not isinstance(c, dict) or c.get("type") != "tool_result":
                continue
            text = json.dumps(c.get("content"))
            if "refused by the role guard" not in text or c.get("tool_use_id") in seen:
                continue
            seen.add(c.get("tool_use_id"))
            kind = next((k for k, p in KINDS if re.search(p, text)), "other")
            per[(folder, kind)] += 1
            kinds[kind] += 1
            ts = r.get("timestamp", "")[:10]
            first[kind] = min(first.get(kind, ts), ts); last[kind] = max(last.get(kind, ts), ts)
print("by kind:", sorted(kinds.items(), key=lambda x: -x[1]), "total", sum(kinds.values()))
for k in sorted(kinds): print(f"  {k}: {first[k]}..{last[k]}")
by_folder = collections.defaultdict(dict)
for (f, k), n in per.items(): by_folder[f][k] = n
for f, d in sorted(by_folder.items(), key=lambda x: -sum(x[1].values())):
    print(f"{sum(d.values()):5d} {f}  {dict(sorted(d.items(), key=lambda x: -x[1]))}")
