"""#104's prototype, third: patch2 (mishmeret-verifier's #1291) and mishmeret-architect's #1294 conditions 1-7
(notes/design/guard-timeout-2026-12-18.md): the guard judges in a forked child in its own process group, killed as
one, and refuses a call it has not judged by DEADLINE seconds, each outcome kept on the Board; a heredoc's or
here-string's own text copied into a file by cat or tee is refused first, read on its statement by the guard's own
readers (_segments, HEREDOC, write_targets), naming Write for a new path and Edit for an existing one.
Usage: python3 patch3.py COPY/role_guard.py"""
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
    "            os.setpgid(0, 0)        # its own group, killed as one: no git it started outlives it\n"
    "            code = judge()\n"
    "        finally:\n"
    "            sys.stdout.flush()\n"
    "            sys.stderr.flush()\n"
    "            os._exit(code if isinstance(code, int) else 0)\n"
    "    try:\n"
    "        os.setpgid(pid, pid)        # set from both sides: whichever runs first, the group is there\n"
    "    except OSError:\n"
    "        pass\n"
    "    import threading\n"
    "    done = []\n"
    "    waiter = threading.Thread(target=lambda: done.append(os.waitpid(pid, 0)[1]), daemon=True)\n"
    "    waiter.start()\n"
    "    waiter.join(deadline)\n"
    "    if done:\n"
    "        return os.waitstatus_to_exitcode(done[0])\n"
    "    try:\n"
    "        os.killpg(pid, 9)\n"
    "    except (ProcessLookupError, PermissionError):  # the group gone, or not yet made: the child alone\n"
    "        os.kill(pid, 9)\n"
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
    "# A FILE IS WRITTEN WITH THE WRITE OR EDIT TOOL, NOT A HEREDOC (notes/PLAN-GUARD-TIMEOUT.md; the reviewer's "
    "word;\n"
    "# mishmeret-architect's conditions 4-7): a heredoc's or a here-string's own text copied into a file by cat or "
    "tee -\n"
    "# `cat > F <<W`, `cat <<W >> F`, `tee [-a] F <<W`, `cat <<< ... > F`. Read on the statement holding the marker,\n"
    "# by the guard's own readers (_segments, HEREDOC, write_targets), never its body; the session's own words alone,\n"
    "# never a script it runs. Not read: a program's own output (`python3 - <<W > F`: Write cannot stand in),\n"
    "# echo or printf into a file (README's Limits).\n"
    "HEREDOC_WRITERS = (\"cat\", \"tee\")\n"
    "PREFIX_AT = re.compile(PREFIX)\n\n\n"
    "def heredoc_write_refusal(command, cwd):\n"
    "    \"\"\"None, or the reason to refuse `command`: cat or tee copies a heredoc's or here-string's text into "
    "a file.\"\"\"\n"
    "    if \"<<\" not in command:\n"
    "        return None\n"
    "    masked = mask(command)\n"
    "    for start, at, end, _, _, _ in _segments(command, masked):\n"
    "        if not (HEREDOC.search(masked, start, end) or \"<<<\" in masked[start:end]):\n"
    "            continue\n"
    "        rest = masked[PREFIX_AT.match(masked, at).end():end].split()     # past PREFIX: the program\n"
    "        prog = os.path.basename(rest[0]) if rest else \"\"\n"
    "        if prog not in HEREDOC_WRITERS:\n"
    "            continue\n"
    "        here = _dir_before(command, masked, start, cwd)\n"
    "        for _, kind, path in write_targets(command[start:end], here):\n"
    "            if kind == CONTENT and not path.startswith(\"/dev/\"):\n"
    "                tool = (\"change it with the Edit tool\" if os.path.exists(path)\n"
    "                        else \"write it with the Write tool\")\n"
    "                return (f\"refused by the role guard [heredoc-write]: `{prog}` copies a heredoc into {path} - \"\n"
    "                        f\"{tool} (a big heredoc can also outrun the guard's time limit)\")\n"
    "    return None\n\n\n"
    "def check(event, argv):\n")
sub("    tool = \"Bash\" if tool in SHELL_TOOLS else tool\n",
    "    tool = \"Bash\" if tool in SHELL_TOOLS else tool\n"
    "    if tool == \"Bash\":\n"
    "        why = heredoc_write_refusal((event.get(\"tool_input\") or {}).get(\"command\") or \"\",\n"
    "                                    event.get(\"cwd\") or os.getcwd())\n"
    "        if why:\n"
    "            return refuse(why, event, role)\n")
open(path, "w", encoding="utf-8").write(src)
print("patched")
