"""Rule reach 1a's prototype replayed (notes/PLAN-ID-AHEAD.md): mishmeret-architect's numbers.py
(notes/design/scripts-2026-12-16.md) with its reader and Board timelines kept, and its count replaced - every text the
time check reads (an Edit's or Write's added lines in a .md or .txt; a Bash command naming board.py or git commit/tag,
or a .md/.txt with a write), once, judged by id_ahead_refusal with each Board's state at that moment - proto1a's, or,
with GUARD_DIR set to a copy of mishmeret/ (and MISHMERET_CONFIG to its project's config), the built role_guard's
(mishmeret-verifier's LOW 1 on the plan). A Write is judged whole: the file before it is not on the record (its NOTE
1). STATE_NOW=1 judges each text against today's Boards instead, as the hook would now (the verifier's LOW 2 on
08b63e6: false refusals the replay at each moment cannot see).
Input: JSONL lines prefiltered by rg (`rg -N --no-filename '#[0-9]' -g '*.jsonl' FOLDERS | rg '"type":
?"(tool_use|toolCall)"'`) from Claude Code transcripts or pi sessions. Run from this folder (proto1a.py beside it),
without -I.

    [GUARD_DIR=<copy>/mishmeret MISHMERET_CONFIG=<config>] \
        python3 replay.py OWN_BOARD OTHER_BOARD OTHER_NAME OUT.json FILE...
"""
import bisect
import json
import os
import re
import sys
from datetime import datetime, timezone

own_dir, other_dir, other_name, out_path, files = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
if os.environ.get("GUARD_DIR"):
    sys.path.insert(0, os.environ["GUARD_DIR"])
    from role_guard import id_ahead_refusal
else:
    from proto1a import id_ahead_refusal
NUM = re.compile(r"(?<![\w&#])#(\d{1,6})(?![\w;])")
CMD = re.compile(r"board\.py|git\s+(?:-C\s+\S+\s+)?(?:commit|tag)\b")
DOC = re.compile(r"\.(?:md|txt)\b")
WRITES = re.compile(r">|\btee\b|\bsed\s+(?:-\w+\s+)*-i|\.write\(|write_text\(")
OTHER = re.compile(other_name)


def timeline(d, kind="message", key="msg"):
    ts, mx = [], []
    for line in open(os.path.join(os.path.expanduser(d), "board.jsonl"), encoding="utf-8"):
        r = json.loads(line)
        if r.get("type") == kind:
            t = datetime.fromisoformat(r["ts"]).astimezone(timezone.utc).timestamp()
            ts.append(t)
            mx.append(max(r[key], mx[-1] if mx else 0))
    return ts, mx


def issued(tl, t):
    i = bisect.bisect_right(tl[0], t)
    return tl[1][i - 1] if i else 0


OWN, OTH = timeline(own_dir), timeline(other_dir)
OWN_I, OTH_I = timeline(own_dir, "item", "id"), timeline(other_dir, "item", "id")


def texts(row):
    """(tool, text) for each write the time check reads, from a Claude Code row or a pi entry."""
    msg = row.get("message") or {}
    for b in msg.get("content") or []:
        if not isinstance(b, dict):
            continue
        if b.get("type") == "tool_use":
            name, inp = b.get("name"), b.get("input") or {}
        elif b.get("type") == "toolCall":
            name, inp = {"bash": "Bash", "edit": "Edit", "write": "Write"}.get(b.get("name")), b.get("arguments") or {}
        else:
            continue
        if name in ("Edit", "Write", "MultiEdit"):
            path = inp.get("file_path") or inp.get("path") or ""
            if not path.endswith((".md", ".txt")):
                continue
            if name == "Write":
                yield name, inp.get("content") or ""
            else:
                edits = inp.get("edits") or [{"oldText": inp.get("old_string") or inp.get("oldText") or "",
                                              "newText": inp.get("new_string") or inp.get("newText") or ""}]
                for e in edits:
                    old = set((e.get("oldText") or e.get("old_string") or "").splitlines())
                    new = e.get("newText") or e.get("new_string") or ""
                    yield name, "\n".join(l for l in new.splitlines() if l not in old)
        elif name == "Bash":
            c = inp.get("command") or ""
            if CMD.search(c) or (DOC.search(c) and WRITES.search(c)):
                yield name, c


def when(row):
    t = row.get("timestamp")
    if isinstance(t, (int, float)):
        return t / 1000 if t > 1e11 else t
    try:
        return datetime.fromisoformat(str(t).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None



def counts(d):
    ts = []
    for line in open(os.path.join(os.path.expanduser(d), "board.jsonl"), encoding="utf-8"):
        r = json.loads(line)
        if r.get("type") == "message":
            ts.append(datetime.fromisoformat(r["ts"]).astimezone(timezone.utc).timestamp())
    return ts
OWN_C, OTH_C = counts(own_dir), counts(other_dir)
refused, texts_n, seen = [], 0, set()
for f in files:
    for line in open(f, encoding="utf-8", errors="replace"):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        t = when(r)
        if t is None:
            continue
        for tool, text in texts(r):
            key = (round(t), text[:200])
            if key in seen:
                continue
            seen.add(key)
            texts_n += 1
            def state(name, t=(float("inf") if os.environ.get("STATE_NOW") else t)):
                if name:
                    return issued(OTH, t), issued(OTH_I, t), bisect.bisect_right(OTH_C, t)
                return issued(OWN, t), issued(OWN_I, t), bisect.bisect_right(OWN_C, t)
            why = id_ahead_refusal(text, state, [other_name])
            if why:
                n = re.search(r"#(\d+)", why).group(0); i = text.find(n)
                refused.append({"t": datetime.fromtimestamp(t, timezone.utc).isoformat()[:19], "tool": tool, "why": why,
                                "ctx": text[max(0, i - 110):i + 50].replace("\n", " ")})
json.dump(refused, open(out_path, "w"), indent=0)
print("texts", texts_n, "refused", len(refused))
