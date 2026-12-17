"""#104's prototype, revised on mishmeret-verifier's #1291 (READY ONCE REVISED): the guard judges in a forked child
and refuses a call it has not judged by DEADLINE seconds, under the hook's 15, the refusal kept on the Board (LOW 1);
and a heredoc that writes a file through cat or tee is refused first, before any rule that grows with the command
(LOW 2, NOTE 1). Usage: python3 patch2.py COPY/role_guard.py"""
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
# the child's fault and the deadline each refused through refuse(), so each keeps its row on the Board (LOW 1)
sub("    try:\n        return check(event, argv)\n    except Exception as e:\n"
    "        print(f\"refused by the role guard [guard-fault]: the guard itself failed ({type(e).__name__}: {e}) "
    "- nothing was checked, so \"\n"
    "              f\"nothing runs; tell {OPERATOR}, which owns the hooks\", file=sys.stderr)\n"
    "        return 2\n",
    "    try:\n"
    "        role = role_of(event, argv)\n"
    "    except Exception:\n"
    "        role = NO_ROLE\n\n"
    "    def judge():\n"
    "        try:\n"
    "            return check(event, argv)\n"
    "        except Exception as e:\n"
    "            return refuse(f\"refused by the role guard [guard-fault]: the guard itself failed "
    "({type(e).__name__}: {e}) - \"\n"
    "                          f\"nothing was checked, so nothing runs; tell {OPERATOR}, which owns the hooks\", "
    "event, role)\n"
    "    code = _judged_within(DEADLINE, judge)\n"
    "    if code is None:\n"
    "        return refuse(f\"refused by the role guard [too-long]: the guard could not judge this call in "
    "{DEADLINE} s, and \"\n"
    "                      \"past the hook's limit it would run unjudged - write a big file with the Write tool, "
    "or \"\n"
    "                      \"split the command\", event, role)\n"
    "    return code\n")
# THE HEREDOC RULE, first among the Bash rules (NOTE 1)
sub("def check(event, argv):\n",
    "# A FILE IS WRITTEN WITH THE WRITE OR EDIT TOOL, NOT A HEREDOC (notes/PLAN-GUARD-TIMEOUT.md; "
    "the reviewer's word):\n"
    "# `cat > F <<W`, `cat >> F <<W`, `cat <<W > F`, `tee [-a] F <<W`. Not read: a program fed a heredoc "
    "writing its own\n"
    "# output, echo or printf into a file, a here-string (<<<).\n"
    "HEREDOC_WRITER = re.compile(BOUNDARY + PREFIX + r\"(?:\\S*/)?(cat|tee)(?![\\w.-])([^\\n;&|]*)\", re.M)\n\n\n"
    "def heredoc_write_refusal(command):\n"
    "    \"\"\"None, or the reason to refuse `command`: cat or tee writes a file from a heredoc.\"\"\"\n"
    "    masked = mask(command)\n"
    "    for m in HEREDOC_WRITER.finditer(masked):\n"
    "        rest = m.group(2)\n"
    "        if not re.search(r\"(?<!<)<<(?!<)\", rest):\n"
    "            continue\n"
    "        rest = re.sub(r\"<<-?\\s*(?:'[^']*'|\\\"[^\\\"]*\\\"|\\\\?\\S+)\", \" \", rest)     # the heredoc's word\n"
    "        if m.group(1) == \"cat\":\n"
    "            target = re.search(r\"(?<![\\d&<>])>>?\\s*(?!&)(\\S+)\", rest)\n"
    "        else:\n"
    "            target = re.search(r\"(?:^|\\s)(?!-)([^\\s<>]+)\", re.sub(r\"\\s-\\w+\", \" \", rest))\n"
    "        if target and target.group(1) != \"/dev/null\":\n"
    "            return (\"refused by the role guard [heredoc-write]: `\" + m.group(1) + \"` writes a file from a \"\n"
    "                    \"heredoc - write a new file with the Write tool, change an existing one with the Edit "
    "tool \"\n"
    "                    \"(a big heredoc can also outrun the guard's time limit)\")\n"
    "    return None\n\n\n"
    "def check(event, argv):\n")
sub("    tool = \"Bash\" if tool in SHELL_TOOLS else tool\n",
    "    tool = \"Bash\" if tool in SHELL_TOOLS else tool\n"
    "    if tool == \"Bash\":\n"
    "        why = heredoc_write_refusal((event.get(\"tool_input\") or {}).get(\"command\") or \"\")\n"
    "        if why:\n"
    "            return refuse(why, event, role)\n")
open(path, "w", encoding="utf-8").write(src)
print("patched")
