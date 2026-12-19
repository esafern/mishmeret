"""Feed one tool call to the snapshot's role guard as the hook does; print ALLOW/DENY and the reason.
usage: g.py ROLE CWD 'command'   (Bash)   or   g.py ROLE CWD --tool NAME '{json input}'"""
import json, os, subprocess, sys
GUARD = os.environ.get("M2_GUARD", "/tmp/m2/mishmeret/role_guard.py")
def run(role, cwd, tool, inp, agent_id=None):
    ev = {"tool_name": tool, "tool_input": inp, "cwd": cwd, "session_id": "probe", "agent_type": role}
    if agent_id: ev["agent_id"] = agent_id
    env = dict(os.environ, MISHMERET_CONFIG="/tmp/scr/proj/.claude/mishmeret.json", HOME="/tmp/scr/home")
    p = subprocess.run([sys.executable, GUARD], input=json.dumps(ev), capture_output=True, text=True, env=env, cwd=cwd)
    return p.returncode, p.stderr.strip().splitlines()[0][:160] if p.stderr.strip() else ""
if __name__ == "__main__":
    role, cwd = sys.argv[1], sys.argv[2]
    if sys.argv[3] == "--tool":
        rc, why = run(role, cwd, sys.argv[4], json.loads(sys.argv[5]))
    else:
        rc, why = run(role, cwd, "Bash", {"command": sys.argv[3]})
    print(("ALLOW" if rc == 0 else "DENY" if rc == 2 else f"RC{rc}"), why)
