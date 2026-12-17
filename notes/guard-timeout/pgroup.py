"""mishmeret-architect's condition 2: `_judged_within` past its deadline kills the child's whole process group, so a
process the judging started (git, here `sleep`) does not outlive it. The judge starts `sleep 30`, writes its pid,
and hangs; after the deadline the sleep must be gone.
    python3 -I pgroup.py MODDIR CONFIG"""
import importlib.util
import os
import subprocess
import sys
import tempfile
import time

moddir, cfg = sys.argv[1:3]
os.environ["MISHMERET_CONFIG"] = cfg
sys.path.insert(0, moddir)
spec = importlib.util.spec_from_file_location("rg", os.path.join(moddir, "role_guard.py"))
rg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rg)
note = tempfile.mktemp()


def judge():
    p = subprocess.Popen(["sleep", "30"])
    with open(note, "w") as fh:
        fh.write(str(p.pid))
    time.sleep(60)
    return 0


began = time.time()
code = rg._judged_within(0.5, judge)
took = time.time() - began
time.sleep(0.3)
pid = int(open(note).read())
alive = subprocess.run(["ps", "-p", str(pid)], capture_output=True).returncode == 0
print(f"returned {code!r} in {took:.2f} s; the sleep it started {'STILL RUNS' if alive else 'is gone'}")
if alive:
    os.kill(pid, 9)
