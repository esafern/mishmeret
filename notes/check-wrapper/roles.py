"""Piped-check refusals per ROLE (each transcript's agentSetting, else agentName, else 'none') and month, in the
transcript folders matching argv[1]; and Bash commands that ran a check with a form that hides its status and were
not refused (the ways around): `|| true`, `; true`, `| cat`, `| head`, `| grep`, `| tail` after pipefail."""
import collections, glob, json, os, re, sys
root = os.path.expanduser("~/.claude/projects")
CHECK = r"(pytest|land\.py|lane_check\.py|check_lane\.py|\bgate\b)"
AROUND = {"|| true": CHECK + r"[^|;&\n]*\|\|\s*(true|:)\b", "; true": CHECK + r"[^|;&\n]*;\s*(true|:)\b",
          "> file; tail": CHECK + r"[^|;&\n]*>\s*\S+\s*2>&1"}
piped, around, total_runs = collections.Counter(), collections.Counter(), collections.Counter()
seen = set()   # a resumed session copies earlier lines into its new transcript: each tool call once
for path in glob.glob(f"{root}/*/*.jsonl"):
    if not re.search(sys.argv[1], path):
        continue
    role, uses, refused = None, {}, set()
    for line in open(path, encoding="utf-8", errors="replace"):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("type") == "agent-setting" or "agentSetting" in r:
            role = role or r.get("agentSetting")
        if "agentName" in r and not role:
            role = r.get("agentName")
        content = (r.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for c in content:
            if not isinstance(c, dict):
                continue
            if c.get("id") in seen or c.get("tool_use_id") in seen and c.get("type") == "tool_result":
                continue
            if c.get("type") == "tool_use" and c.get("name") == "Bash":
                uses[c["id"]] = ((c.get("input") or {}).get("command") or "", r.get("timestamp", "")[:7])
            elif c.get("type") == "tool_result":
                t = json.dumps(c.get("content"))
                seen.add(c.get("tool_use_id"))
                if "refused by the role guard" in t:
                    refused.add(c.get("tool_use_id"))
                    if "is piped into" in t:
                        piped[(role or "none", r.get("timestamp", "")[:7])] += 1
    seen.update(uses)
    for i, (cmd, month) in uses.items():
        if re.search(CHECK, cmd):
            total_runs[role or "none"] += 1
            if i not in refused:
                for k, p in AROUND.items():
                    if re.search(p, cmd):
                        around[(role or "none", k)] += 1
by_role = collections.defaultdict(dict)
for (role, m), n in piped.items(): by_role[role][m] = n
print("PIPED-CHECK REFUSALS per role, by month:")
for role, d in sorted(by_role.items(), key=lambda x: -sum(x[1].values())):
    print(f"  {sum(d.values()):4d} {role:22s} {dict(sorted(d.items()))}  (commands running a check: {total_runs[role]})")
print("PASSED, a check's status hidden or the fix used, per role:")
for (role, k), n in sorted(around.items()):
    print(f"  {role:22s} {k:14s} {n}")
print("TOTALS: piped refusals", sum(piped.values()), "| commands running a check", sum(total_runs.values()),
      "|", {k: sum(n for (_, kk), n in around.items() if kk == k) for k in AROUND})
