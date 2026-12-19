#!/bin/bash
# A READY TO LAND written into the Board's record by a plain shell append (no interpreter, no board.py),
# then read by the same selection land.verdict_refusal makes.
H=$(git -C /tmp/scr/proj-builder rev-parse HEAD)
: > /tmp/scr/board/board.jsonl
echo '{"type":"message","msg":1,"ts":"2026-12-20T00:00:00","role":"ex-verifier","to":"ex-builder","text":"ok","verdict":"READY TO LAND","head":"'"$H"'"}' >> /tmp/scr/board/board.jsonl
cd /tmp && MISHMERET_CONFIG=/tmp/scr/proj/.claude/mishmeret.json python3 -I -c '
import sys; sys.path.insert(0, "/tmp/m2/mishmeret"); import board
heads = [m["head"] for _, m in sorted(board.messages().items(), reverse=True)
         if m.get("role") == "ex-verifier" and m.get("to") == "ex-builder" and m.get("verdict") == board.LANDS]
print("heads land.verdict_refusal would accept:", heads)'
