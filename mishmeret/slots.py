#!/usr/bin/env python3
"""SLOTS FOR HEAVY JOBS (notes/PLAN-JOB-SLOTS.md; the reviewer's #68 A): a machine-wide count of the busy processes that
may run at once. A look at the CPU sees the moment a job starts, so two jobs that both see an idle machine start
together; a slot that one holds the other cannot take.

    python3 slots.py run [--take K] [--wait SECONDS] -- COMMAND [ARG ...]
    python3 slots.py who

`run` takes K slots (1), all or none, and runs COMMAND, no shell between; its exit is COMMAND's, as check.py gives it. K
is the number of processes that COMMAND keeps busy at once. With no K free within SECONDS (0) it says who holds them and
exits 75: the caller decides. `who` says each holder.

THE COUNT is the config's OPTIONAL `slots`, else the machine's cores less 6, at least 1: a landing's gate takes no slot,
since it holds main, and runs two suites side by side; two projects may land at once, so four cores are left for the
gates and two for the sessions and the Board.

A SLOT is a file in ~/.mishmeret/slots, locked by the kernel (flock), so nothing is left held by a process that ended.
COMMAND has the lock too: `run` killed, the slot is held until COMMAND ends. POSIX alone: Windows has no fcntl."""
import argparse
import contextlib
import datetime
import fcntl
import json
import os
import pwd
import re
import signal
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config  # noqa: E402

BUSY = 75               # EX_TEMPFAIL: no slot now, ask again
LESS = 6                # the cores that the default leaves (above)
TAKING = 5              # seconds that a take waits for another's to end; one lasts some milliseconds
WORD = 60


def folder():
    """The slots' folder, one for the user on this machine: by the account's home and never $HOME, or a job run with
    another would take slots that no one else counts. The tests alone name another (tests/conftest.py)."""
    home = pwd.getpwuid(os.getuid()).pw_dir
    return os.environ.get("MISHMERET_TEST_SLOTS") or os.path.join(home, ".mishmeret", "slots")


def count(cfg):
    return cfg.get("slots") or max(1, (os.cpu_count() or 1) - LESS)


def paths(cfg):
    return [os.path.join(folder(), f"slot-{n + 1}") for n in range(count(cfg))]


def make(cfg):
    """The folder and its files, for a role that cannot make them inside its fence (fence.py)."""
    os.makedirs(folder(), mode=0o700, exist_ok=True)
    for p in paths(cfg):
        os.close(_open(p))


def _open(path):
    # no link followed: one put in a slot's place would have a holder's words written where it leads
    return os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)


def _lock(fd):
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except BlockingIOError:
        return False


@contextlib.contextmanager
def one_at_a_time():
    """A look at the slots, no other going on: two jobs each taking half would both be told that there is no place. The
    lock is the folder's own, which a fenced role can take, though it may write no file there."""
    fd = os.open(folder(), os.O_RDONLY)
    try:
        end = time.monotonic() + TAKING
        while not _lock(fd):
            if time.monotonic() > end:
                raise TimeoutError(f"another take has gone on in {folder()} for {TAKING} s")
            time.sleep(0.02)
        yield
    finally:
        os.close(fd)


def look(cfg, k):
    """(the K slots taken, their descriptors, or None; the held slots' files; what is said of a slot that cannot be
    opened, which is gone without)."""
    free, held, gone = [], [], []
    with one_at_a_time():
        for p in paths(cfg):
            try:
                fd = _open(p)
            except OSError as e:
                gone.append(f"{p} cannot be opened, and is gone without: {e.strerror}")
                continue
            if len(free) < k and _lock(fd):
                free.append(fd)
                continue
            if not _lock(fd):
                held.append(p)
            os.close(fd)
        if len(free) == k:
            return free, held, gone
        for fd in free:
            os.close(fd)
    return None, held, gone


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        pass
    return True


def holder(path):
    """A held slot's line. Its words are its holder's own, whom nothing vouches for, and are read in another session:
    plain characters, each cut to WORD (as cpu_watch.busiest)."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            said = json.loads(fh.read(4096))
        said = said if isinstance(said, dict) else {}
    except (OSError, ValueError):               # taken this moment, its words not yet written
        said = {}
    word = lambda key: re.sub(r"[^A-Za-z0-9._:+-]+", "_", str(said[key]))[:WORD] if key in said else "?"
    run = said.get("run")
    gone = type(run) is int and 0 < run < 2 ** 31 and not alive(run)
    return (f"{os.path.basename(path)}: {word('role')}, {word('program')} (pid {word('pid')}), since {word('since')}, "
            + (f"its `run` ({run}) gone" if gone else f"by `run` {word('run')}"))


def others(cfg):
    """A line for each project whose config gives another count, so that the operators make them one."""
    for name in cfg.get("projects", {}):
        try:
            theirs = config.other_project(name)["slots"]
        except config.ConfigError:              # not this command's to say: a message there says it
            continue
        if theirs is not None and theirs != count(cfg):
            yield f"{name}'s config gives {theirs} slots, this project's {count(cfg)}: make them the same"


def run(cfg, k, wait, command):
    say = lambda *lines: print(*(f"slots.py: {ln}" for ln in lines), sep="\n", file=sys.stderr, flush=True)
    for line in others(cfg):
        say(line)
    if k < 1:
        say(f"--take {k}: a job takes 1 slot or more")
        return 2
    os.makedirs(folder(), mode=0o700, exist_ok=True)
    end, waits = time.monotonic() + wait, False
    while True:
        slots, held, gone = look(cfg, k)
        if gone and not waits:
            say(*gone)
        if slots:
            break
        if k > count(cfg) - len(gone):
            say(f"--take {k}: there are {count(cfg) - len(gone)} slots here")
            return 2
        if time.monotonic() >= end:
            say(f"no {k} of {count(cfg)} slots free:", *map(holder, held))
            return BUSY
        if not waits:
            say(f"waits for {k} of {count(cfg)} slots, held by:", *map(holder, held))
        waits = True
        time.sleep(min(1, max(0, end - time.monotonic())))
    for fd in slots:
        os.ftruncate(fd, 0)                     # the last holder's words
    try:
        job = subprocess.Popen(command, pass_fds=slots)
    except OSError as e:                        # as check.py: not found, or not runnable
        say(str(e))
        return 127 if isinstance(e, FileNotFoundError) else 126
    signal.signal(signal.SIGINT, signal.SIG_IGN)        # a Ctrl-C reaches COMMAND too, and its exit is awaited
    # not the command's own words, where a secret may stand: every project's sessions read this
    words = json.dumps({"role": config.session_role() or "no-role", "run": os.getpid(), "pid": job.pid,
                        "program": os.path.basename(command[0]),
                        "since": datetime.datetime.now().strftime("%Y-%m-%d_%H:%M:%S")}).encode()
    for fd in slots:
        os.pwrite(fd, words, 0)
    rc = job.wait()
    for fd in slots:                            # for every copy of the lock: what COMMAND left behind holds nothing
        fcntl.flock(fd, fcntl.LOCK_UN)
    return 128 - rc if rc < 0 else rc


def who(cfg):
    _, held, gone = look(cfg, 0) if os.path.isdir(folder()) else (None, [], [])
    print(*(map(holder, held) if held else [f"none of the {count(cfg)} slots is held"]), *gone, sep="\n")
    return 0


def main(argv):
    at = argv.index("--") if "--" in argv else len(argv)
    p = argparse.ArgumentParser(prog="slots.py", description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = p.add_subparsers(dest="do", required=True)
    r = sub.add_parser("run", usage="slots.py run [--take K] [--wait SECONDS] -- COMMAND [ARG ...]")
    r.add_argument("--take", type=int, default=1, metavar="K")
    r.add_argument("--wait", type=float, default=0, metavar="SECONDS")
    sub.add_parser("who")
    a = p.parse_args(argv[:at])
    command = argv[at + 1:]
    if (a.do == "run") != bool(command):
        (r if a.do == "run" else p).error("`run` takes a command after `--`, and `who` none")
    try:
        cfg = config.load()
        return run(cfg, a.take, a.wait, command) if a.do == "run" else who(cfg)
    except (config.ConfigError, OSError) as e:
        print(f"slots.py: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
