"""#104's prototype (Board #104 A, fail closed): the guard judges in a forked child and refuses a call it has not
judged by DEADLINE seconds, under the hook's 15. Usage: python3 patch.py COPY/role_guard.py"""
import sys

path = sys.argv[1]
src = open(path, encoding="utf-8").read()


def sub(old, new, count=1):
    global src
    assert src.count(old) == count, (old[:80], src.count(old))
    src = src.replace(old, new)


sub("def main(argv):\n",
    "# THE GUARD KEEPS ITS OWN DEADLINE (notes/PLAN-GUARD-TIMEOUT.md; Board #104 A, fail closed): past the hook's\n"
    "# `\"timeout\": 15` Claude Code runs the call unjudged, so the guard judges in a child process "
    "and refuses a call it\n"
    "# has not judged in DEADLINE seconds - a child, since a signal does not stop a long regex match.\n"
    "DEADLINE = 12\n\n\n"
    "def _judged_within(deadline, judge):\n"
    "    \"\"\"`judge()`'s exit status, run in a forked child; None when it has not answered in "
    "`deadline` seconds (the\n"
    "    child killed). Without fork (Windows) it runs here, with no deadline.\"\"\"\n"
    "    if not hasattr(os, \"fork\"):\n"
    "        return judge()\n"
    "    sys.stdout.flush()\n"
    "    sys.stderr.flush()\n"
    "    pid = os.fork()\n"
    "    if pid == 0:\n"
    "        code = 2\n"
    "        try:\n"
    "            code = judge()\n"
    "        finally:\n"
    "            sys.stdout.flush()\n"
    "            sys.stderr.flush()\n"
    "            os._exit(code if isinstance(code, int) else 0)\n"
    "    import threading\n"
    "    done = []\n"
    "    waiter = threading.Thread(target=lambda: done.append(os.waitpid(pid, 0)[1]), daemon=True)\n"
    "    waiter.start()\n"
    "    waiter.join(deadline)\n"
    "    if done:\n"
    "        return os.waitstatus_to_exitcode(done[0])\n"
    "    os.kill(pid, 9)\n"
    "    waiter.join()\n"
    "    return None\n\n\n"
    "def main(argv):\n")
sub("    try:\n        return check(event, argv)\n    except Exception as e:\n",
    "    def judge():\n"
    "        try:\n"
    "            return check(event, argv)\n"
    "        except Exception as e:\n"
    "            print(f\"refused by the role guard [guard-fault]: the guard itself failed "
    "({type(e).__name__}: {e}) - \"\n"
    "                  f\"nothing was checked, so nothing runs; tell {OPERATOR}, which owns the hooks\", "
    "file=sys.stderr)\n"
    "            return 2\n"
    "    code = _judged_within(DEADLINE, judge)\n"
    "    if code is None:\n"
    "        print(f\"refused by the role guard [too-long]: the guard could not judge this call in "
    "{DEADLINE} s, and past \"\n"
    "              \"the hook's limit it would run unjudged - write a big file with the Write tool, or split the \"\n"
    "              \"command\", file=sys.stderr)\n"
    "        return 2\n"
    "    return code\n"
    "    try:\n        return check(event, argv)\n    except Exception as e:\n")
open(path, "w", encoding="utf-8").write(src)
print("patched")
