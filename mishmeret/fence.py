#!/usr/bin/env python3
"""A ROLE'S FENCE (notes/PLAN-FENCE.md, piece 2): macOS's sandbox round the role's whole session, for the roles that the
config's `fence.roles` names. Writes are closed but for a list, and the list names what is open, never what is closed;
reading and the network stay open but for the ways to a program that no fence holds. The guard judges a command's words;
the fence holds the act, whatever its spelling.

What another role, the watch, launchd or the reviewer's own programs run or read is in no role's list: the Board's
record and main are written by the hand (hand.py), which such a role asks by its door.

ITS OWN HOME (condition 22): the runner's folder is the role's, `<state_dir>/homes/<role>`, so what a session keeps
there reaches no other. The reviewer's own settings come into it by links (23).

usage:  python3 fence.py ROLE            the text of its fence
        python3 fence.py --start ROLE    makes its home and its fence, and prints the words that go before its runner"""
import json
import os
import re
import shlex
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import config  # noqa: E402

BOX = "/usr/bin/sandbox-exec"
TMP = ("/private/tmp", "/private/var/folders")          # scratch, each session's own by its name
# A runner's home: the variable that names it, the reviewer's own, what is linked from there, and the names that a
# session writes. No other is open: what pi loads at its start (an extension, a prompt) would be a word to the next one
HOMES = {"pi": ("PI_CODING_AGENT_DIR", "~/.pi/agent", ("AGENTS.md", "settings.json", "bin"),
                # pi locks settings.json to read it, and reads nothing without the lock
                r"((auth|trust|models-store|mcp-auth)\.json|settings\.json\.lock|mcp\.log|(sessions|tmp)(/|$))")}


def q(path):
    """A path as a string of the profile's language."""
    return '"' + path.replace("\\", "\\\\").replace('"', '\\"') + '"'


def rx(pattern):
    """A pattern as the profile's regex; a quote would end it."""
    if '"' in pattern:
        raise ValueError(f"a fence takes no path with a quote: {pattern}")
    return f'(regex #"{pattern}")'


def home_of(cfg, role):
    """The role's own runner's folder (condition 22)."""
    return os.path.join(config.expand(cfg["state_dir"], config.main_clone(config.root())), "homes", role)


def runner_home(cfg, role):
    """HOMES' row for the role's runner."""
    runner = next(r for r in cfg["roles"] if r["name"] == role).get("runner", "claude")
    if runner not in HOMES:
        raise ValueError(f"{role} runs {runner}, which has no home of its own yet: "
                         f"only {', '.join(HOMES)} can be fenced")
    return HOMES[runner]


def make_home(cfg, role):
    """The role's home, made or mended: the reviewer's settings linked, nothing of the role's own taken away."""
    _, theirs, links, _ = runner_home(cfg, role)
    home = home_of(cfg, role)
    os.makedirs(os.path.join(home, "sessions"), mode=0o700, exist_ok=True)
    for name in links:
        to, at = os.path.join(os.path.expanduser(theirs), name), os.path.join(home, name)
        if os.path.islink(at) and os.readlink(at) != to:
            os.unlink(at)
        if os.path.exists(at) and not os.path.islink(at):
            raise ValueError(f"{at} is no link to {to}: something wrote it there - look at it, then take it away")
        if not os.path.islink(at) and os.path.exists(to):
            os.symlink(to, at)
    return home


def start(cfg, role):
    """The words that go before the runner on `role`'s start line, its home and its fence made. A fence that macOS does
    not take is an error here, before anything starts."""
    home, state = make_home(cfg, role), os.path.dirname(os.path.dirname(home_of(cfg, role)))
    if not os.path.exists(os.path.join(state, "doors", f"{role}.sock")):
        raise ValueError(f"the hand has made no door for {role}, which could write nothing from inside a fence")
    os.makedirs(os.path.join(state, "closing", role), exist_ok=True)
    os.makedirs(os.path.join(state, "fences"), exist_ok=True)
    at = os.path.join(state, "fences", f"{role}.sb")
    with open(at + ".new", "w", encoding="utf-8") as fh:
        fh.write(profile(cfg, role))
    did = subprocess.run([BOX, "-f", at + ".new", "/usr/bin/true"], capture_output=True, text=True)
    if did.returncode:
        raise ValueError(f"macOS does not take {role}'s fence: {did.stderr.strip()}")
    os.replace(at + ".new", at)
    return f"{runner_home(cfg, role)[0]}={shlex.quote(home)} {BOX} -f {shlex.quote(at)} "


def ports(cfg):
    """The Boards' ports, this project's and those of the projects it names: a POST there is the reviewer's click. One
    that cannot be read is an error, not a port left open."""
    found = [cfg["board_port"]]
    for other in cfg.get("projects", {}).values():
        with open(os.path.expanduser(other["config"]), encoding="utf-8") as fh:
            found.append(json.load(fh)["board_port"])
    return sorted(set(found))


def profile(cfg, role):
    """The text of `role`'s fence, every path as macOS sees it, links followed."""
    from land import Where
    me = next(r for r in cfg["roles"] if r["name"] == role)
    real, e = os.path.realpath, re.escape
    main = real(config.main_clone(config.root()))
    git = f"{main}/.git"
    state, board = real(config.expand(cfg["state_dir"], main)), real(config.expand(cfg["board_dir"]))
    home, tmux = real(home_of(cfg, role)), f"/private/tmp/tmux-{os.getuid()}"
    trees = [real(os.path.expanduser(t)) for t in me.get("worktrees", ())]
    names = "|".join(e(b) for b in me.get("branches", [role]))
    allow = [f"(subpath {q(p)})" for p in (*trees, *TMP, f"{git}/objects", *(Where(t).git_dir for t in trees),
                                         f"{board}/sessions", f"{state}/closing/{role}")]
    allow += [f"(literal {q(git + '/packed-refs.lock')})", rx("^/dev/"), rx(f"^{e(home)}/{runner_home(cfg, role)[3]}"),
              rx(f"^{e(git)}/(logs/)?refs/heads/({names})[^/]*$"),
              rx(f"^{e(state)}/pi-sessions/{e(role)}\\.(json|request|answer)"),
              rx(f"^{e(board)}/(budget_told|usage)\\.json(\\.|$)")]
    # a settings file that would switch the role's guard off
    deny = [*(f"(literal {q(t + '/.claude/settings.local.json')})" for t in trees), f"(subpath {q(tmux)})"]
    sockets = [f"(literal {q('/private/var/run/mDNSResponder')})", f"(literal {q(f'{state}/doors/{role}.sock')})",
               f"(subpath {q(TMP[1])})", *(f"(subpath {q(t)})" for t in trees),
               rx(f"^/private/tmp/(mh-|claude-{os.getuid()}/)")]
    lines = ["(version 1)", "(allow default)", "(deny file-write*)",
             "(allow file-write*", *("  " + a for a in allow), ")", "(deny file-write*", *("  " + d for d in deny), ")",
             # a program outside is reached by none of these; a name is still looked up, a child still stopped
             "(deny signal)", "(allow signal (target same-sandbox))",
             "(deny network-outbound (remote unix-socket))",
             "(allow network-outbound", *("  " + s for s in sockets), ")",
             *(f'(deny network-outbound (remote tcp "localhost:{p}"))' for p in ports(cfg)),
             '(deny network-outbound (remote tcp "*:22"))',         # a profile names no one host but this one
             "(deny job-creation)", "(deny lsopen)", "(deny appleevent-send)",
             # both run as root, which no fence lets through otherwise
             *(f"(allow process-exec (literal {q(p)}) (with no-sandbox))" for p in ("/bin/ps", "/usr/bin/top"))]
    return "\n".join(lines) + "\n"


def main(argv):
    make = start if argv[:1] == ["--start"] else profile
    if len(argv) != 1 + (make is start):
        print("usage: fence.py [--start] ROLE", file=sys.stderr)
        return 2
    try:
        print(make(config.load(), argv[-1]), end="")
    except (ValueError, OSError, KeyError) as e:
        print(f"{type(e).__name__}: {e}" if not isinstance(e, ValueError) else e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
