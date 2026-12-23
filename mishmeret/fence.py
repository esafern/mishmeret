#!/usr/bin/env python3
"""A ROLE'S FENCE (notes/PLAN-FENCE.md, piece 2): macOS's sandbox round the role's whole session, for the roles that the
config's `fence.roles` names. Writes are closed but for a list, and the list names what is open, never what is closed;
reading and the network stay open but for the ways to a program that no fence holds. The guard judges a command's words;
the fence holds the act, whatever its spelling.

What another role, the watch, launchd or the reviewer's own programs run or read is in no role's list: the Board's
record and main are written by the hand (hand.py), which such a role asks by its door."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import config  # noqa: E402

TMP = ("/private/tmp", "/private/var/folders")          # scratch, each session's own by its name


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
                                         f"{board}/sessions", f"{state}/closing/{role}", home)]
    allow += [f"(literal {q(git + '/packed-refs.lock')})", rx("^/dev/"),
              rx(f"^{e(git)}/(logs/)?refs/heads/({names})[^/]*$"),
              rx(f"^{e(state)}/pi-sessions/{e(role)}\\.(json|request|answer)"),
              rx(f"^{e(board)}/(budget_told|usage)\\.json(\\.|$)")]
    # the home's own entry, and a settings file that would switch the role's guard off (condition 23)
    deny = [f"(literal {q(home)})", *(f"(literal {q(t + '/.claude/settings.local.json')})" for t in trees),
            f"(subpath {q(tmux)})"]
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
    if len(argv) != 1:
        print("usage: fence.py ROLE", file=sys.stderr)
        return 2
    print(profile(config.load(), argv[0]), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
