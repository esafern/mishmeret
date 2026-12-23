"""THE CPU WATCH (notes/PLAN-CPU-WATCH.md; the reviewer's #127 A, #129 B, #132 B): one CPU reading a run, outside any
session - launchd runs it every minute through the project's own `agents.sh --cpu-watch` (agents-morning.sh
--install-cpu-watch), so each run takes the pinned commit. LOW RESOURCE MODE goes on at two readings under LOW% idle,
off at two over HIGH%, each pair LEAST to MOST seconds apart. Each change is kept in its state, from which the hook
tells each session of this project once (board.cpu_notice; Board #148 A), and is a notice from "cpu-watch" to the
config's `cpu_watch.also` roles of other projects - rung into a running role, never starting one.
A failed read is no reading; at the FAILS-th in a row the operator is told once, by a message that starts it.

    python3 cpu_watch.py            one reading, and the change its pair calls for
    python3 cpu_watch.py --dry-run  the state it would keep and what it would send - nothing sent, nothing written
    python3 cpu_watch.py --status   the state as kept
    python3 cpu_watch.py --check    exit 0 when this project's config names the watch (`cpu_watch`), else 1

Its state, <board_dir>/cpu_watch.json, is read, changed and written under its .lock, as board.budget_notice's."""
import fcntl
import json
import os
import re
import shlex
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import board    # noqa: E402
import config   # noqa: E402
from setup_project import tilde   # noqa: E402  (home as `~`: one helper, not a copy - mishmeret-verifier's NIT 3)

LOW, HIGH = 15.0, 30.0      # idle %: on under LOW, off over HIGH (the machine-load rule; #129 B: two readings each way)
LEAST, MOST = 45, board.CPU_STALE   # seconds between a pair's readings: a hand run beside the job's pairs nothing (the
                                    # verifier's LOW 2 on the plan), nor a sleeping machine's gap
FAILS = 5
WORD = 60       # characters of a process's name, or its folder, in the ON's words


def read_idle():
    """(idle %, None) from top's second sample, or (None, why)."""
    try:
        r = subprocess.run(["top", "-l", "2", "-n", "0", "-s", "2"], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as e:
        return None, f"top: {e}"
    lines = [line for line in r.stdout.splitlines() if line.startswith("CPU usage")]
    m = re.search(r"([0-9.]+)% idle", lines[-1]) if r.returncode == 0 and lines else None
    return (float(m.group(1)), None) if m else (None, f"top exit {r.returncode}, no idle line: "
                                                      f"{(r.stderr or r.stdout).strip()[:200]!r}")


def busiest(n=3):
    """The n busiest processes, each "name (pcpu%, in its working folder)" - the folder tells whose job it is; a
    process whose folder cannot be read (a system one's) is named alone. Anyone names a process and a folder, and these
    go into every session's context: plain characters alone, each cut to WORD (Board #167 A)."""
    plain = lambda text: re.sub(r"[^A-Za-z0-9._/~+-]+", "_", text)[:WORD]
    try:
        rows = subprocess.run(["ps", "-Ao", "pid,pcpu,comm", "-r"], capture_output=True, text=True,
                              timeout=10).stdout.splitlines()[1:n + 1]
    except (OSError, subprocess.SubprocessError):
        return []
    out = []
    for row in rows:
        parts = row.split(None, 2)
        if len(parts) < 3:
            continue
        pid, pcpu, comm = parts
        try:
            cwd = next((line[1:] for line in subprocess.run(
                ["lsof", "-a", "-d", "cwd", "-p", pid, "-Fn"], capture_output=True, text=True, timeout=10
            ).stdout.splitlines() if line.startswith("n")), "")
        except (OSError, subprocess.SubprocessError):
            cwd = ""
        out.append(f"{plain(os.path.basename(comm.strip()))} ({pcpu}%" + (f", in {plain(tilde(cwd))})" if cwd else ")"))
    return out


def decide(state, idle, now):
    """(the new state, the change) for a reading: the new state None when the reading is not kept - under LEAST
    seconds after the last kept one; the change None, or ("on" | "off", the pair's first reading)."""
    last = state.get("last")
    if last and now - last["at"] < LEAST:
        return None, None
    new = dict(state, last={"at": now, "idle": idle}, fails=0, told=False)
    if not last or now - last["at"] > MOST:
        return new, None
    mode = state.get("mode", "off")
    if mode == "off" and idle < LOW and last["idle"] < LOW:
        return dict(new, mode="on"), ("on", last)
    if mode == "on" and idle > HIGH and last["idle"] > HIGH:
        return dict(new, mode="off"), ("off", last)
    return new, None


def _at(t):
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t))


def words(change, first, idle, now, busy):
    """The notice's text: its pair's readings, at their own times."""
    pair = f"CPU idle {first['idle']:g}% at {_at(first['at'])} and {idle:g}% at {_at(now)}"
    if change == "on":
        top = f" At the top: {'; '.join(busy)}." if busy else ""
        return (f"LOW RESOURCE MODE ON, from the CPU watch: {pair}, two readings under {LOW:g}%. No new long or heavy "
                f"job; a job already running may finish; quick jobs go on. Off when idle is over {HIGH:g}% on two "
                f"readings a minute apart.{top}")
    return (f"LOW RESOURCE MODE OFF, from the CPU watch: {pair}, two readings over {HIGH:g}%. Heavy jobs may start "
            f"again, each after its own CPU check.")


def _load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def run(dry=False, now=None):
    cfg = config.load()
    if "cpu_watch" not in cfg:
        print("the CPU watch: this project's config does not name it (`cpu_watch`) - nothing read", file=sys.stderr)
        return 1
    path = os.path.join(board.board_dir(), "cpu_watch.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    idle, why = read_idle()
    now = time.time() if now is None else now
    sends = []
    with open(path + ".lock", "w") as lock:     # one writer at a time, as board.budget_notice
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = _load(path)
        if idle is None:
            print(f"the CPU watch: no reading at {_at(now)} - {why}", file=sys.stderr)
            new = dict(state, last=None, fails=state.get("fails", 0) + 1)    # no reading breaks the pair
            if new["fails"] >= FAILS and not state.get("told"):
                new["told"] = True
                sends = [(cfg["operator"], f"The CPU watch cannot read the CPU: {new['fails']} reads in a row failed, "
                                           f"the last at {_at(now)} - {why}. LOW RESOURCE MODE is not called or ended "
                                           f"until a read succeeds; its log is the job's.", True)]
        else:
            new, change = decide(state, idle, now)
            if new is None:
                print(f"the CPU watch: {idle:g}% at {_at(now)} not kept - {now - state['last']['at']:.0f} s after the "
                      f"last, under {LEAST}")
                return 0
            if change:
                text = words(change[0], change[1], idle, now, busiest() if change[0] == "on" else [])
                sends = [(to, text, False) for to in cfg["cpu_watch"]["also"]]
                # no ring tells this project's roles of the end, so an ON says how held work wakes (the verifier's
                # MEDIUM 1, #2097); json.dump's own spacing is what the grep reads
                hold = (f" To hold work until it is off, in Claude Code: run in the background `until grep -q "
                        f"'\"mode\": \"off\"' {shlex.quote(path)}; do sleep 30; done`; its end wakes you."
                        if change[0] == "on" else "")
                new["change"] = {"at": now, "text": text + hold}
        if dry:
            print(json.dumps(new))
            for to, text, starts in sends:
                print(f"would send to {to}{'' if starts else ' (a notice)'}: {text}")
            return 0
        tmp = f"{path}.{os.getpid()}.tmp"          # whole or not at all
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(new, fh)
        os.replace(tmp, path)
    for to, text, starts in sends:
        try:
            m = board.notice(text, to, starts=starts)
            print(f"the CPU watch: message #{m['msg']} to {to}")
        except ValueError as e:                  # another project's Board refusing the watch: said, the rest sent
            print(f"the CPU watch: not sent to {to} - {e}", file=sys.stderr)
    return 0


def main(argv):
    if argv[:1] == ["--status"]:
        print(json.dumps(_load(os.path.join(board.board_dir(), "cpu_watch.json"))))
        return 0
    if argv[:1] == ["--check"]:
        named = "cpu_watch" in config.load()
        if not named:
            print("this project's config does not name the CPU watch (`cpu_watch`): one machine runs one watch, "
                  "installed by the project whose config names it", file=sys.stderr)
        return 0 if named else 1
    if argv and argv != ["--dry-run"]:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    return run(dry=argv == ["--dry-run"])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
