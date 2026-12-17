"""mishmeret-architect's condition 5, both ways, through MODDIR's role_guard.py main() as a hook runs it: a script that
writes its file with `cat > "$PLIST" <<PLIST_END` (agents-morning.sh's way) run by the session is let through; the
same line typed by the session is refused [heredoc-write]. A scratch folder holds the script.
    python3 -I script.py MODDIR CONFIG BOARD_DIR"""
import json
import os
import subprocess
import sys
import tempfile

moddir, cfg, board = sys.argv[1:4]
here = tempfile.mkdtemp()
line = 'PLIST="$HOME/x.plist"\ncat > "$PLIST" <<PLIST_END\n<plist/>\nPLIST_END\n'
with open(os.path.join(here, "morning.sh"), "w", encoding="utf-8") as fh:
    fh.write("#!/bin/bash\n" + line)
env = dict(os.environ, MISHMERET_CONFIG=cfg, MISHMERET_CONFIG_BY_SHIM="1", MISHMERET_BOARD_DIR=board)
for k in ("MISHMERET_AS", "CLAUDE_PROJECT_DIR"):
    env.pop(k, None)
for want, command in (("let through", f"bash {here}/morning.sh"), ("let through", f"source {here}/morning.sh"),
                      ("REFUSED", line)):
    inp = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": command}, "cwd": here,
           "agent_type": "mishmeret-operator", "session_id": "probe", "transcript_path": ""}
    p = subprocess.run([sys.executable, os.path.join(moddir, "role_guard.py")], input=json.dumps(inp),
                       capture_output=True, text=True, env=env)
    got = "REFUSED" if p.returncode == 2 else "let through" if p.returncode == 0 else f"rc {p.returncode}"
    print("ok " if got == want else "BAD", got.ljust(11), repr(command.split("\n")[0])[:60], p.stderr.strip()[:90])
