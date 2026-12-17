"""Each command given, alone, through role_guard.py's own main() as the PreToolUse hook runs it (notes/PLAN-GUARD-TIMEOUT.md,
step 1; the method of mishmeret-verifier's hookrun.py, NOTE 3 of notes/reviews/check-wrapper-hole-2026-12-16.md): the
hook's input on stdin, the guard from MODDIR, the project's config, a scratch Board, one process at a time. One line
each: the command's index in CMDS, its length, the guard's exit status, its wall time.

Usage: python3 -I alone.py MODDIR CONFIG CMDS BOARD_DIR INDEX...   (CMDS: guard-measure's extract.py output)"""
import json
import os
import subprocess
import sys
import time

if len(sys.argv) < 6:
    sys.exit(__doc__)
moddir, cfg, cmds_file, board = sys.argv[1:5]
want = {int(a) for a in sys.argv[5:]}
cmds = {}
with open(cmds_file, encoding="utf-8") as fh:
    for i, line in enumerate(fh):
        if i in want:
            cmds[i] = json.loads(line)
env = dict(os.environ, MISHMERET_CONFIG=cfg, MISHMERET_CONFIG_BY_SHIM="1", MISHMERET_BOARD_DIR=board)
for k in ("MISHMERET_AS", "CLAUDE_PROJECT_DIR"):
    env.pop(k, None)
for i in sorted(cmds):
    c = cmds[i]
    inp = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": c["command"]},
           "cwd": c.get("cwd") or os.path.dirname(cfg), "agent_type": c.get("role") or "",
           "session_id": "probe", "transcript_path": ""}
    t0 = time.perf_counter()
    p = subprocess.run([sys.executable, os.path.join(moddir, "role_guard.py")], input=json.dumps(inp),
                       capture_output=True, text=True, env=env)
    print(i, "chars", len(c["command"]), "rc", p.returncode, "wall", round(time.perf_counter() - t0, 2), flush=True)
