import argparse, json, glob, os
# --help and a missing argument said in one line, exit 2 (message #81, Girsa's #80; notes/PLAN-HELP.md)
ap = argparse.ArgumentParser(prog="usage_tokens.py", description="Tokens of every API call in [START, END) UTC, "
                             "subagents included, deduped by message id; MARK's prompts listed.")
ap.add_argument("transcript", help="a session's transcript, <session>.jsonl")
ap.add_argument("start", help="UTC, as the transcript writes it: 2026-12-07T10:00")
ap.add_argument("end", help="UTC, the same form; not included")
ap.add_argument("mark", nargs="?", help="text whose user prompts are listed with their times")
a = ap.parse_args()
f, start, end, mark = a.transcript, a.start, a.end, a.mark
files = [f] + glob.glob(os.path.join(f[:-6], "subagents", "*.jsonl"))
seen, tot, marks = set(), dict(inp=0, cw=0, cr=0, out=0, calls=0), []
for fn in files:
    for line in open(fn, encoding="utf-8"):
        try: r = json.loads(line)
        except Exception: continue
        ts = r.get("timestamp", "")
        if not (start <= ts < end): continue
        m = r.get("message") or {}
        if mark and r.get("type") == "user" and isinstance(m.get("content"), str) and mark in m["content"]:
            marks.append(ts[:19])
        u = m.get("usage") if r.get("type") == "assistant" else None
        if not u or m.get("id") in seen: continue
        seen.add(m.get("id")); tot["calls"] += 1
        tot["inp"] += u.get("input_tokens", 0); tot["cw"] += u.get("cache_creation_input_tokens", 0)
        tot["cr"] += u.get("cache_read_input_tokens", 0); tot["out"] += u.get("output_tokens", 0)
print(f"calls {tot['calls']}  input {tot['inp']:,}  cache-write {tot['cw']:,}  cache-read {tot['cr']:,}  output {tot['out']:,}  subagent files {len(files)-1}")
if marks: print("marks:", marks[:3], "...", marks[-2:])
