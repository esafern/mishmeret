"""One command of CMDS through MODDIR's role_guard.py as alone.py runs it; its exit status and stderr.
    python3 -I one.py MODDIR CONFIG CMDS BOARD_DIR INDEX"""
import json
import os
import subprocess
import sys

moddir, cfg, cmds_file, board, want = sys.argv[1:6]
with open(cmds_file, encoding="utf-8") as fh:
    c = next(json.loads(line) for i, line in enumerate(fh) if i == int(want))
env = dict(os.environ, MISHMERET_CONFIG=cfg, MISHMERET_CONFIG_BY_SHIM="1", MISHMERET_BOARD_DIR=board)
for k in ("MISHMERET_AS", "CLAUDE_PROJECT_DIR"):
    env.pop(k, None)
inp = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": c["command"]},
       "cwd": c.get("cwd") or os.path.dirname(cfg), "agent_type": c.get("role") or "",
       "session_id": "probe", "transcript_path": ""}
p = subprocess.run([sys.executable, os.path.join(moddir, "role_guard.py")], input=json.dumps(inp),
                   capture_output=True, text=True, env=env)
print("rc", p.returncode, "| stdout", p.stdout[:300], "| stderr", p.stderr[:600])
