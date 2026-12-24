#!/usr/bin/env python3
"""A role in one of Claude Code's background sessions, for term.sh's third form of each step (the config's OPTIONAL
`background`; notes/PLAN-BACKGROUND.md; the reviewer's Board #6). No terminal is needed: a script reads the session's
prompt and types into it by a visit - `claude attach` on a pseudo-terminal of its own - and never stops it for that.

    background.py screen ROLE          the line of its prompt, for agents.sh's in_prompt; nothing when unreadable
    background.py type ROLE TEXT       TEXT typed, then Enter in a write of its own, as term_send does in a pane; exit 3,
                                       nothing typed, when words stand in its prompt; 1 when no prompt was found
    background.py running ROLE         exit 0 while a session of the name runs, 1 when none does, 2 when unread
    background.py start ROLE [ARG...]  `claude --bg --agent ROLE --name ROLE` with ARG after it
    background.py resume ROLE SESSION PROMPT [ARG...]   its stopped SESSION gone on with, given PROMPT
    background.py stop ROLE            `claude stop`, and the wait till it is not listed
    background.py view ROLE            a pane's: attached to the role's session, and to its next, till the pane closes

NO ROLE'S SESSION STOPS OR TYPES INTO ANOTHER'S (Board #181 A; notes/PLAN-181.md): run from one, every step on another
role but `running` and `start` exits 4. The role guard reads the command typed; this holds a script's too.

ONE SESSION OF A NAME (the plan's item 4): a resume or a start beside a running session makes a second one of the role,
so a start is refused while any session of the name runs, or while the list cannot be read.

THE ENVIRONMENT IS CLAUDE CODE'S OWN PROCESS'S, shared by every background session of the user and taken from whoever
started the first: so a start clears the names of term.sh's TERM_DROP and the panes' variables, and gives each as "" in
the session's settings, which reach it."""
import fcntl
import json
import os
import pty
import re
import select
import signal
import struct
import subprocess
import sys
import termios
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config  # noqa: E402
import role_sessions  # noqa: E402

MARK = "\u276f\u00a0".encode()       # Claude Code's prompt, as agents.sh's in_prompt looks for it
SIZE = (50, 200)                     # rows and columns: a wide screen, so that a line is not wrapped
OPENED = 10                          # seconds for the prompt to be drawn
STOPPED = 60                         # and for a stopped session to leave the list, as --next waits for a pane's shell


def session(role):
    """The running background session named `role` (its row), or None. Raises role_sessions.Unreadable."""
    return next((r for r in role_sessions.running() if r.get("name") == role and r.get("kind") == "background"), None)


def _pull(fd, quiet, limit):
    """What comes from `fd` until `quiet` seconds of silence, `limit` seconds at most."""
    out, end = b"", time.monotonic() + limit
    while time.monotonic() < end and select.select([fd], [], [], quiet)[0]:
        try:
            got = os.read(fd, 65536)
        except OSError:              # its other end is closed: the attach has ended
            break
        if not got:
            break
        out += got
    return out


def _leave(pid, fd):
    """The attach ended, the session untouched. What it still writes is read meanwhile: one not read never ends."""
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.kill(pid, sig)
        except ProcessLookupError:
            pass
        end = time.monotonic() + 3
        while time.monotonic() < end:
            _pull(fd, 0.05, 0.1)
            if os.waitpid(pid, os.WNOHANG)[0]:
                os.close(fd)
                return
    os.close(fd)


def standing(out):
    """What stands in the prompt that `out` drew last, its colors kept: the box down to the rule under it, since a draft may
    begin with a blank line (mishmeret-verifier's LOW 1, #2404); with no rule drawn, that line alone, up to where the
    cursor leaves it. The moves along it are taken out: a redraw is full of them, and each read as a word typed there."""
    box, rule, _ = out.rsplit(MARK, 1)[1].partition("\u2500".encode())
    line = re.split(rb"\x1b\[[0-9;]*[AEFHdf]" if rule else rb"[\r\n]|\x1b\[[0-9;]*[ABEFHdf]", box)[0]
    return re.sub(rb"[\r\n]+", b" ", re.sub(rb"\x1b\[[0-9;?]*[A-Za-ln-z]", b"", line))


def words(out):
    """True when words stand in it: not empty, nor Claude Code's own suggestion, which is dim (as in_prompt reads it)."""
    rest = standing(out)
    return not rest.startswith(b"\x1b[2m") and bool(re.sub(rb"\x1b\[[0-9;]*m", b"", rest).strip())


def visit(ident, text=None):
    """What an attach to session `ident` shows at first, b"" when no prompt was drawn; `text` typed there, unless words
    stand in its prompt."""
    pid, fd = pty.fork()
    if pid == 0:
        os.environ["TERM"] = "xterm-256color"       # launchd's watch has none
        try:
            os.execvp("claude", ["claude", "attach", ident])
        finally:
            os._exit(127)
    try:
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", *SIZE, 0, 0))
        out, end = b"", time.monotonic() + OPENED
        while MARK not in out and time.monotonic() < end:
            out += _pull(fd, 0.2, 1)
        if MARK not in out:
            return b""
        out += _pull(fd, 0.5, 2)
        if text and not words(out):                 # looked at by the visit that types: nothing comes between
            os.write(fd, text.encode())
            _pull(fd, 0.5, 0.5)                     # Enter apart from its line: together they are read as a paste
            os.write(fd, b"\r")
            _pull(fd, 0.5, 1)
        return out
    finally:
        _leave(pid, fd)


def dropped():
    """The names that no session may take from the process they share: term.sh's TERM_DROP, its one home, and the panes'
    variables. CLAUDE_CODE_AGENT is left out: Claude Code sets each session's own."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "term.sh"), encoding="utf-8") as fh:
        names = re.search(r'^TERM_DROP="([^"]+)"$', fh.read(), re.M).group(1).split()
    return [n for n in names if n != "CLAUDE_CODE_AGENT"] + sorted(config.TERMINALS.values())


def start(role, args, sid=None, prompt=None):
    """The role's session started, or its stopped session `sid` resumed with `prompt`. -> (exit, what to say)."""
    info = role_sessions.role_info(role)
    if info.split()[0] != "absent":
        return 1, f"a session named {role} is running ({info})"
    env = {n: "" for n in dropped()}
    env.update({n: os.environ[n] for n in ("MISHMERET_WOKEN", "MISHMERET_DOOR") if os.environ.get(n)})
    own = ["--agent", role, "--name", role, "--settings", json.dumps({"env": env}), *args]
    if sid:        # a session with options of its own takes no others: given any, Claude Code makes a copy (measured)
        own = ["--resume", sid, *([] if role_sessions.was_background(sid) else own), "--", prompt]
    out = subprocess.run(["claude", "--bg", *own],
                         env={k: v for k, v in os.environ.items() if k not in env and k != "CLAUDE_CODE_AGENT"},
                         stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
    said = " ".join((out.stdout + " " + out.stderr).split())
    if "started a copy" in said:          # one began since the list was read: this second one is not left running
        ident = re.search(r"started a copy as (\w+)", said)
        if ident:
            subprocess.run(["claude", "stop", ident.group(1)], stdin=subprocess.DEVNULL, capture_output=True,
                           timeout=60)
        return 1, f"it was running already and Claude Code made a copy{', stopped' if ident else ' - stop it'}: {said}"
    return out.returncode, said


def stop(role):
    """The role's background session stopped, and gone from the list. -> (exit, what to say)."""
    row = session(role)
    if row is None:
        return 1, "that session is not running"
    out = subprocess.run(["claude", "stop", row["id"]], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                         timeout=60)
    if out.returncode:
        return 1, " ".join((out.stdout + " " + out.stderr).split())
    end = time.monotonic() + STOPPED
    while (now := session(role)) and now.get("sessionId") == row.get("sessionId"):
        if time.monotonic() > end:
            return 1, f"stopped, and still listed {STOPPED} s on"
        time.sleep(0.5)
    return 0, "stopped"


def view(role):
    """In a pane: the role's session shown and typed into, and the next one after it. Closing the pane ends the view."""
    waiting = False
    while True:
        row, why = None, "not running"
        try:
            row = session(role)
        except role_sessions.Unreadable as e:
            why = str(e)
        if row:
            waiting = False
            if sys.stdin.isatty():       # keys typed at a view that waited are not the next session's
                termios.tcflush(sys.stdin, termios.TCIFLUSH)
            subprocess.run(["claude", "attach", row["id"]])
            time.sleep(1)
            continue
        if not waiting:
            print(f"\r\n{role}: {why} - shown here when it starts. bash agents.sh {role} starts it.", flush=True)
            waiting = True
        time.sleep(10)                   # each look at the list is 0.17 s of CPU, for each waiting view


def main(argv):
    if len(argv) < 2 or argv[0] not in ("screen", "type", "running", "start", "resume", "stop", "view") \
            or (argv[0] == "resume" and len(argv) < 4):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    what, role, rest = argv[0], argv[1], argv[2:]
    me = config.session_role()
    if me and me != role and what not in ("running", "start"):
        print(f"background: this is {me}'s session: it does not stop, read or type into {role}'s. The watch, {role}'s own "
              "finish or the reviewer does, in a terminal of their own", file=sys.stderr)
        return 4
    try:
        if what == "view":
            return view(role)
        if what == "running":
            return 1 if role_sessions.role_info(role).split()[0] == "absent" else 0
        if what in ("start", "resume", "stop"):
            rc, said = (stop(role) if what == "stop" else start(role, rest) if what == "start" else
                        start(role, rest[2:], *rest[:2]))
            print(said, file=sys.stderr if rc else sys.stdout)
            return rc
        row = session(role)
        seen = visit(row["id"], *rest[:1]) if row else b""
        if what == "screen" and seen:
            sys.stdout.buffer.write(MARK + standing(seen) + b"\n")
        return 1 if not seen else 3 if what == "type" and words(seen) else 0
    except (role_sessions.Unreadable, ValueError, OSError, subprocess.SubprocessError) as e:
        print(f"background: {type(e).__name__}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:          # Ctrl-C while a view waits
        sys.exit(130)
