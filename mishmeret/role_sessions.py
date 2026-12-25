#!/usr/bin/env python3
"""Each role's most recent Claude Code session in a clone, for `bash agents.sh --resume`.

The reviewer, 2026-10-11: "build the agents.sh resume option" - after the roles' tmux server stopped at 17:51 that
day and all five sessions ended mid-work, none landed. Their transcripts stay on disk, so each can be resumed
(`claude --resume <id>`) with its context; this finds which transcript is each role's latest.

A role's sessions are the transcripts Claude Code keeps for the project's tree, where the roles start
(`role_usage.claude_files()`: `<claude_projects>/<the tree's path, every character but a letter or digit made
"-">/<session id>.jsonl`, and the same under a role's own home), whose `agent-setting` record names the role
(`claude --agent <role>` writes it near the top). The latest is the one written last. A role whose latest session is
still running (`claude agents --json` lists it) is marked live: agents.sh never starts a second copy of it, and never
falls back to an older session of a role that is running.

usage:  python3 role_sessions.py ROLE...
prints one line per ROLE, tab-separated:
  ROLE  SESSION_ID  LAST_WRITTEN       its latest session, not running - the one to resume
  ROLE  live  SESSION_ID               its latest session is running
  ROLE  none                           no session of this role in the clone
When the running sessions cannot be read, nothing is printed, the reason goes to stderr, and the exit is 3: agents.sh
then starts nothing (mishmeret-architect's condition 6).

usage:  python3 role_sessions.py --running ROLE      (agents-lib.sh's role_info)
prints `status sessionId pid` of the running session named ROLE, or `absent - -`; when the running sessions cannot
be read, `unknown - -` and exit 1.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config  # noqa: E402
import role_usage  # noqa: E402

HEAD_LINES = 200        # the agent-setting record is among a transcript's first lines


def _head(path):
    """named(path), with no role where the file lies in another role's home (role_usage.whose)."""
    role, name = named(path)
    return role_usage.whose(path, role), name


def named(path):
    """(the `agent-setting` record's role, the `agent-name` record's name) of a transcript's first lines; None where
    a record is absent or the file cannot be read."""
    found = {}
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for n, line in enumerate(fh):
                if n >= HEAD_LINES or len(found) == 2:
                    break
                for kind, key in (("agent-setting", "agentSetting"), ("agent-name", "agentName")):
                    if kind in found or f'"{kind}"' not in line:
                        continue
                    try:
                        rec = json.loads(line)
                    except ValueError:
                        continue
                    if isinstance(rec, dict) and rec.get("type") == kind and isinstance(rec.get(key), str):
                        found[kind] = rec[key]
    except OSError:
        pass
    return found.get("agent-setting"), found.get("agent-name")


def role_of(path):
    """The role a transcript's `agent-setting` record names, or None."""
    return _head(path)[0]


# ONE ADDRESS READER (notes/PLAN-SECOND-SESSIONS.md; mishmeret-architect's notes/design/second-sessions-2026-12-16.md,
# A and C, condition 1): a session's address is the name it runs under (`claude --name`, its transcript's `agent-name`)
# when that is its role and a number, `girsa-builder-3` for a session run `--agent girsa-builder`; any other name, or
# none, addresses as the role itself - a stray name harmless, no config list. Under pi: the role (no second pi session
# runs; not read).
def address(role, name):
    """ROLE-<n> when NAME is that, else ROLE (None stays None)."""
    return name if role and name and re.fullmatch(re.escape(role) + r"-\d+", name) else role


def address_of(path):
    """A transcript's session's address, or None where it names no role."""
    return address(*_head(path))


def own_address(env=None):
    """The address of the session this runs in: its transcript's, by CLAUDE_CODE_SESSION_ID; else its role's
    (config.session_role)."""
    env = os.environ if env is None else env
    role = config.session_role(env)
    path = role_usage.transcript(env.get("CLAUDE_CODE_SESSION_ID"), role)
    if not path:
        return role
    setting, name = _head(path)
    return address(role, name) if setting in (None, role) else role


# ONE READER OF THE RUNNING SESSIONS (the reviewer, 2026-12-06: "4 places read which sess are runn - should be factored
# into one"; mishmeret-architect's notes/design/one-live-reader-2026-12-06.md, conditions 1-5): every reader in
# Mishmeret calls running(), the shell through `role_sessions.py --running ROLE`. No `--all`: it adds completed
# background sessions, one named as a role, which would read as running. A list it cannot read raises, never "none";
# each caller says what that does. The kind filter and the busy correction stay with the callers that apply them.
AGENTS_TIMEOUT = 15     # seconds; one call takes about 0.1 s


class Unreadable(RuntimeError):
    """`claude agents --json`, or a pi role's presence, could not be run or read."""


# A ROLE RUN BY PI IS ONE OF THEM (notes/PLAN-PI-FIRST-CLASS.md, item 3; mishmeret-architect's condition 1): pi_guard.ts
# writes <state_dir>/pi-sessions/<role>.json while its session runs - its pid, session id and file, busy or idle, idle
# since, its last line, its context - and removes it at the session's end. A file whose pid is gone, is not pi, or is a
# process started after the file was first written (another pi on a reused pid: mishmeret-verifier's NOTE 1) is no
# session. Its row has `claude agents`' keys, `kind` "pi", so every reader reads a pi role unchanged.
def presence_dir():
    """The folder pi roles' presence files are in, or None: the config has no state_dir (no sessions part)."""
    import config
    try:
        cfg = config.load()
    except config.ConfigError as e:
        raise Unreadable(f"pi's presence: the config: {e}") from e
    # `in`, not get(): a part's absent field raises on get() (config.Config; #83's demo, a Board with no sessions part)
    return os.path.join(config.expand(cfg["state_dir"]), "pi-sessions") if "state_dir" in cfg and cfg["state_dir"] \
        else None


def _pi_alive(pid, started):
    """True when `pid` is a pi process that was running by `started` (ms since the epoch)."""
    try:
        r = subprocess.run(["ps", "-o", "lstart=", "-o", "comm=", "-p", str(int(pid))], capture_output=True, text=True,
                           timeout=5, env=dict(os.environ, LC_ALL="C"))
        words = r.stdout.split()
        if r.returncode or len(words) < 6 or os.path.basename(words[5]) != "pi":
            return False
        began = time.mktime(time.strptime(" ".join(words[:5]), "%a %b %d %H:%M:%S %Y"))
        return began <= float(started) / 1000 + 1          # lstart is to the second
    except (OSError, ValueError, TypeError, subprocess.SubprocessError):
        return False


def pi_rows():
    """A row for each pi session running now. Raises Unreadable when the folder or a file in it cannot be read."""
    folder = presence_dir()
    if not folder or not os.path.isdir(folder):
        return []
    try:
        names = sorted(n for n in os.listdir(folder) if n.endswith(".json"))
    except OSError as e:
        raise Unreadable(f"pi's presence: {e}") from e
    rows = []
    for name in names:
        try:
            with open(os.path.join(folder, name), encoding="utf-8") as fh:
                p = json.load(fh)
        except FileNotFoundError:
            continue                                          # its session ended since the folder was listed
        except (OSError, ValueError) as e:
            raise Unreadable(f"pi's presence {name}: {type(e).__name__}: {e}") from e
        if isinstance(p, dict) and p.get("role") and _pi_alive(p.get("pid"), p.get("started")):
            rows.append({"name": p["role"], "sessionId": p.get("sessionId"), "pid": p.get("pid"),
                         "status": p.get("status"), "kind": "pi", "idleSince": p.get("idleSince"),
                         "last": p.get("last"), "context": p.get("context"), "file": p.get("file")})
    return rows


def pi_row(session_id):
    """The running pi session `session_id`'s row, or None (not pi's, or not running)."""
    return next((r for r in pi_rows() if session_id and r.get("sessionId") == session_id), None)


def running():
    """The sessions running now, `claude agents --json`'s rows (each a dict: name, sessionId, pid, status, kind ...)
    and a pi role's (pi_rows). Raises Unreadable when either cannot be read."""
    return _claude_rows() + pi_rows()


# A ROLE WITH A HOME OF ITS OWN (notes/PLAN-FENCE-HOMES.md, B; mishmeret-architect's conditions 45, 46): `claude agents`
# lists the sessions of the folder it is given, and writes in it. So a home is never given to it: fence.py makes each
# role a reader's folder, whose one link leads to the home's `sessions`. What a role writes there speaks for that role
# alone, and stops no reader of the others: a list that cannot be read is a row of its role's, its status unknown. A
# home that is gone, taken away by the reviewer to begin again, is not asked: its role would never be started again.
def _folders():
    """[(None, the reviewer's own folder)] and (role, its reader's folder) for each role that has one, as the
    CLAUDE_CONFIG_DIR to ask with; None: as it stands."""
    try:
        homes = role_usage._homes()
        names = [r["name"] for r in config.load()["roles"]] if homes else []
    except config.ConfigError as e:
        raise Unreadable(f"the roles' homes: the config: {e}") from e
    readers = os.path.join(os.path.dirname(homes or ""), "readers")
    return [(None, None)] + [(n, os.path.join(readers, n)) for n in names
                             if os.path.isdir(os.path.join(readers, n)) and os.path.isdir(os.path.join(homes, n))]


def _claude_rows(*more, timeout=AGENTS_TIMEOUT):      # more: `--all`, for `was_background` and the role guard alone
    exe = shutil.which("claude") or os.path.expanduser("~/.local/bin/claude")
    out = []
    for role, folder in _folders():
        env = dict(os.environ)
        if folder:
            env["CLAUDE_CONFIG_DIR"] = folder
        elif role_usage.home_role(env.get("CLAUDE_CONFIG_DIR", "")):      # asked from inside a role's own session
            del env["CLAUDE_CONFIG_DIR"]
        try:
            theirs = folder and os.path.join(role_usage._homes(), role, "sessions")
            if folder and (os.path.islink(theirs) or not os.path.isdir(theirs)):
                raise Unreadable("its home has no folder `sessions` of its own")
            r = subprocess.run([exe, "agents", "--json", *more], capture_output=True, text=True, timeout=timeout,
                               stdin=subprocess.DEVNULL, env=env)
            if r.returncode:
                raise Unreadable(f"claude agents exited {r.returncode}: {r.stderr.strip()[:200]}")
            rows = json.loads(r.stdout)
            if not isinstance(rows, list):
                raise Unreadable(f"claude agents --json gave a {type(rows).__name__}, not a list")
        except (OSError, ValueError, subprocess.SubprocessError, Unreadable) as e:
            said = str(e) if isinstance(e, Unreadable) else f"claude agents: {type(e).__name__}: {e}"
            if role is None:
                raise Unreadable(said) from e
            print(f"role_sessions: {role}: {said}", file=sys.stderr)
            rows = [{"name": role, "kind": "interactive", "status": "unknown"}]
        rows = [x for x in rows if isinstance(x, dict)]
        out += rows if role is None else [x for x in rows if str(x.get("name")) == address(role, str(x.get("name")))]
    return out


def live_sessions():
    """The ids of the sessions running now, and the name of a role whose home could not be asked, which may run; None
    when the list cannot be read (main says so and exits 3)."""
    try:
        return {r.get("sessionId") or r.get("name") for r in running()
                if r.get("sessionId") or r.get("status") == "unknown"}
    except Unreadable:
        return None


def role_info(role):
    """`status sessionId pid` of the running session named `role`, or `absent - -`. Raises Unreadable."""
    a = next((x for x in running() if x.get("name") == role), None)
    # three words of plain characters: the scripts split them at spaces and put them in lines a shell reads
    plain = lambda word: re.sub(r"[^A-Za-z0-9_-]", "", str(word)) or "-"
    return "absent - -" if a is None else " ".join(plain(w) for w in (a.get("status"), a.get("sessionId") or "-",
                                                                      a.get("pid") or "-"))


def kind_of(role):
    """The `kind` of the running session role_info reads - "interactive", "background", "pi" - or "absent"."""
    return next((str(r.get("kind")) for r in running() if r.get("name") == role), "absent")


def was_background(sid):
    """True when session `sid`, not running, was in the background before: Claude Code keeps such a one's own options.
    Raises Unreadable."""
    return any(r.get("sessionId") == sid and r.get("kind") == "background" for r in _claude_rows("--all"))


# A RUNNING SESSION'S RUNNER IS ITS OWN (the reviewer's Board #29 A; notes/PLAN-LIVE-RUNNER.md): a role the config
# switched to pi while its Claude Code session still runs is that session's - the scripts type into it, the watch rings
# it as Claude Code. Any Claude Code row under the name wins over a pi row (mishmeret-verifier's NOTE 2): it is the one
# a script can always reach. The other way round (a pi session still running for a role switched back) is not read.
def runner_of(role, rows):
    """`claude`, `pi` or `absent`: the runner of the session running under `role`, by its rows' kinds."""
    kinds = {r.get("kind") for r in rows if r.get("name") == role}
    return "absent" if not kinds else "pi" if kinds == {"pi"} else "claude"


def latest_sessions(paths, roles):
    """{role: (session id, mtime)} of each role's latest transcript among `paths`. A file is a transcript when its name
    is a session's id - plain characters, no dash first: agents.sh --resume types it after `claude --resume`."""
    found = {}
    paths = [p for p in paths if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*\.jsonl", os.path.basename(p))]
    for path in sorted(paths, key=os.path.getmtime, reverse=True):
        if len(found) == len(roles):
            break
        role = role_of(path)
        if role in roles and role not in found and address_of(path) == role:      # not a second session's (#590)
            found[role] = (os.path.basename(path)[:-len(".jsonl")], os.path.getmtime(path))
    return found


def resumable(paths, roles):
    """latest_sessions for `claude --resume`, which looks in the one folder that a role is started with: the reviewer's,
    or a fenced role's home, where its last session is the one that the Board's rows name, never the newest file, which
    the role writes (notes/PLAN-FENCE.md, item 14)."""
    import board
    fenced = roles & board.fenced_claude()
    found = latest_sessions([p for p in paths if role_usage.home_role(p) is None], roles - fenced)
    for role in fenced:
        started = [e.get("session") for e in board.session_rows(role) if e["event"] == "start"]
        found.update(latest_sessions([p for p in paths if started and role_usage.home_role(p) == role
                                      and os.path.basename(p) == f"{started[-1]}.jsonl"], {role}))
    files = {os.path.basename(p)[:-len(".jsonl")]: p for p in paths}
    return {role: s for role, s in found.items() if not went_on(files[s[0]])}


def went_on(path):
    """True when a transcript's session went on in another (`continued-in`) and had no turn of its own since: the copy
    left behind, which nobody resumes. One on the record was gone back to, 4,900 lines after."""
    return next((r["type"] == "continued-in" for r in role_usage.tail_records(path, 256 * 1024)
                 if r.get("type") in ("continued-in", "user", "assistant")), False)


def pi_fact(session_id, what, now=None):
    """What the night run reads of a pi session (notes/PLAN-PI-FIRST-CLASS.md, item 4), from its presence: `quiet` -
    seconds idle (0 when busy or not found, as quiet_for reads a missing transcript); `context` - its tokens (0 when not
    read); `said` - its last line's closing sentence (role_usage.closing: "again" or "exit"), or ""."""
    row = pi_row(session_id) or {}
    if what == "quiet":
        since = row.get("idleSince")
        ok = row.get("status") == "idle" and isinstance(since, (int, float))
        return str(max(0, int((now or time.time()) - since / 1000))) if ok else "0"
    if what == "context":
        return str(row.get("context") or 0)
    if what == "said":
        return role_usage.closing(row.get("last") or "") or ""
    raise ValueError(f"a pi fact is quiet, context or said, not {what!r}")


def main(argv):
    if argv[:1] == ["--pi"]:          # agents-morning.sh's reads of a pi session: --pi SESSION quiet|context|said
        if len(argv) != 3 or argv[2] not in ("quiet", "context", "said"):
            print("usage: role_sessions.py --pi SESSION quiet|context|said", file=sys.stderr)
            return 2
        try:
            print(pi_fact(argv[1], argv[2]))
        except Unreadable as e:
            print(f"role_sessions: could not read pi's presence - {e}", file=sys.stderr)
            return 1
        return 0
    if argv[:1] == ["--runner"]:     # agents-lib.sh's is_pi: claude, pi, absent; unknown and status 1 when unreadable
        if len(argv) != 2:
            print("usage: role_sessions.py --runner ROLE", file=sys.stderr)
            return 2
        try:
            print(runner_of(argv[1], running()))
        except Unreadable as e:
            print("unknown")
            print(f"role_sessions: could not read the running sessions - {e}", file=sys.stderr)
            return 1
        return 0
    if argv[:1] in (["--running"], ["--kind"]):       # --kind: agents-lib.sh's place_of
        if len(argv) != 2:
            print(f"usage: role_sessions.py {argv[0]} ROLE", file=sys.stderr)
            return 2
        try:
            print(role_info(argv[1]) if argv[0] == "--running" else kind_of(argv[1]))
        except Unreadable as e:
            print("unknown - -")
            print(f"role_sessions: could not read the running sessions - {e}", file=sys.stderr)
            return 1
        return 0
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("roles", nargs="+")
    args = ap.parse_args(argv)
    paths, roles = role_usage.claude_files(), set(args.roles)
    # the latest wherever it is, so that one that runs is never started twice
    latest, found = latest_sessions(paths, roles), resumable(paths, roles)
    live = live_sessions()
    if live is None:
        print("role_sessions: could not read the running sessions", file=sys.stderr)
        return 3
    for role in args.roles:
        runs = next((sid for sid in (role, *(s[role][0] for s in (latest, found) if role in s)) if sid in live), None)
        if runs:
            print(f"{role}\tlive\t{runs}")
        elif role not in found:
            print(f"{role}\tnone" + ("\tno record of its last session where it starts now: started fresh"
                                     if role in latest else ""))
        else:
            sid, mtime = found[role]
            print(f"{role}\t{sid}\t{time.strftime('%Y-%m-%d %H:%M', time.localtime(mtime))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
