#!/usr/bin/env python3
"""A check run with its own exit status kept (notes/PLAN-CHECK-WRAPPER.md; the first project's request, Mishmeret's
message #25): COMMAND runs with its output and errors to a log; the log's last N lines are printed, then `rc=<its
status>` and the log's path, and this exits with that status - the end of a long output, as `| tail` gives it, without
the pipe that hides a failure.

    python3 check.py [LOG] [-n N] -- COMMAND [ARG ...]   # LOG: a new temporary file when absent; N: 20, 0 the status alone

No shell runs COMMAND: a pipeline or a redirect is `-- bash -c '...'`. A command killed by a signal reads 128 + the
signal's number, as a shell gives it; one that cannot be started, 127 (not found) or 126 (not runnable).
`run_to_log` is the one function that runs a command to a log, for this and for land.py's gate and `commit --tests`
(mishmeret-architect's condition 2, notes/design/check-wrapper-2026-12-03.md)."""
import collections
import subprocess
import sys
import tempfile

USAGE = "usage: check.py [LOG] [-n N] -- COMMAND [ARG ...]"


def run_to_log(command, log=None, cwd=None, env=None):
    """Run `command` with its output and errors to the file `log` (a new temporary file when None): (status, path)."""
    out = open(log, "wb") if log else tempfile.NamedTemporaryFile(prefix="check-", suffix=".log", delete=False)
    with out:
        try:
            rc = subprocess.call(command, cwd=cwd, env=env, stdout=out, stderr=subprocess.STDOUT,
                                 stdin=subprocess.DEVNULL)
        except FileNotFoundError as e:
            out.write(f"check.py: {e}\n".encode())
            rc = 127
        except OSError as e:        # not runnable: a permission, a file with no shebang (mishmeret-verifier's NIT 2)
            out.write(f"check.py: {e}\n".encode())
            rc = 126
    return (128 - rc if rc < 0 else rc), out.name


def tail(log, n):
    """The last `n` lines of the file `log`, as one string."""
    with open(log, encoding="utf-8", errors="replace") as fh:
        return "".join(collections.deque(fh, maxlen=n)) if n else ""


def main(argv):
    args = argv[1:]
    if "--" not in args:
        print(USAGE, file=sys.stderr)
        return 2
    at = args.index("--")
    head, command, n = args[:at], args[at + 1:], 20
    if len(head) >= 2 and head[-2] == "-n" and head[-1].isdigit():
        head, n = head[:-2], int(head[-1])
    if len(head) > 1 or any(h.startswith("-") for h in head) or not command:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        rc, log = run_to_log(command, head[0] if head else None)
    except OSError as e:            # the LOG cannot be written: said, and nothing run (mishmeret-verifier's NIT 3)
        print(f"check.py: cannot write the log - {e}; nothing was run", file=sys.stderr)
        return 2
    sys.stdout.write(tail(log, n))
    print(f"rc={rc}  (all of it: {log})", flush=True)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
