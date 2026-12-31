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
        python3 fence.py --start ROLE    makes its home and its fence, and prints the words that go before its runner
        python3 fence.py --trial ...     runs `claude ...`, signed in: a session that a role tries something on"""
import ctypes
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import config  # noqa: E402
import slots  # noqa: E402

BOX = "/usr/bin/sandbox-exec"
TMP = ("/private/tmp", "/private/var/folders")          # scratch, each session's own by its name
# A runner's home: the variable that names it, the reviewer's own, what is linked from there, and the names that a
# session writes. No other is open: what pi loads at its start (an extension, a prompt) would be a word to the next one
HOMES = {"pi": ("PI_CODING_AGENT_DIR", "~/.pi/agent", ("AGENTS.md", "settings.json", "bin"),
                # pi locks settings.json to read it, and reads nothing without the lock
                r"((auth|trust|models-store|mcp-auth)\.json|settings\.json\.lock|mcp\.log|(sessions|tmp)(/|$))"),
         "claude": ("CLAUDE_CONFIG_DIR", "~/.claude",
                    ("CLAUDE.md", "settings.json", "skills", "agents", "commands", "plugins"),
                    # as run (notes/PLAN-FENCE-HOMES.md, 5); `jobs` and `daemon` not, which a background start needs
                    r"(\.claude\.json|history\.jsonl|mcp-needs-auth-cache\.json|(backups|cache|debug|file-history"
                    r"|plans|projects|session-env|sessions|shell-snapshots|state|tasks)(/|$))")}
# Claude Code's marks of the versions that run, by which an update takes no running one away: `<version>@<pid>.lock`,
# written first as `….lock.tmp.<8 hex digits>`. A session's own is open to it, by its pid, and no other's (49)
MARKS = "~/.local/state/claude/locks"
# ... so its fence is given that pid, which every later step of the start line keeps, each being an exec
OWN_PID = f"/bin/sh -c 'exec {BOX} -D PID=$$ -f \"$0\" \"$@\"' "
OLD = "+3d"             # a role's scratch, cleared so long after it last changed and was last read (48)


def q(path):
    """A path as a string of the profile's language."""
    return '"' + path.replace("\\", "\\\\").replace('"', '\\"') + '"'


def rx(pattern):
    """A pattern as the profile's regex; a quote would end it."""
    if '"' in pattern:
        raise ValueError(f"a fence takes no path with a quote: {pattern}")
    return f'(regex #"{pattern}")'


def inside():
    """Whether this process runs in a fence, any at all, by macOS's own word; where macOS cannot be asked, no."""
    try:
        return ctypes.CDLL(None).sandbox_check(os.getpid(), None, 0) == 1
    except Exception:
        return False


def home_of(cfg, role):
    """The role's own runner's folder (condition 22)."""
    return os.path.join(config.expand(cfg["state_dir"], config.main_clone(config.root())), "homes", role)


def runner_of(cfg, role):
    return next(r for r in cfg["roles"] if r["name"] == role).get("runner", "claude")


def runner_home(cfg, role):
    """HOMES' row for the role's runner."""
    return HOMES[runner_of(cfg, role)]


def temp_of(cfg, role):
    """A Claude Code role's temp folder: its scratch, and the socket by which its session is spoken to, which no other
    fence opens (condition 40). Beside the Board, since the guard closes the main clone, where its home is, to the
    Write tool, and since a socket's path holds 103 bytes."""
    return os.path.join(config.expand(cfg["board_dir"]), "tmp", role)


def token_file(cfg):
    """The settings file that signs a Claude Code role in, `claude --settings` (conditions 41, 42): the reviewer's
    token, made for a year, and nothing else. By the file, since `ps -E` shows a program's environment. What it holds
    is never said."""
    at = os.path.join(config.expand(cfg["state_dir"], config.main_clone(config.root())), "claude-token.json")
    why = None
    try:
        info = os.lstat(at)
        if not stat.S_ISREG(info.st_mode):
            why = "is no plain file"
        elif info.st_mode & 0o077:
            why = f"is open to other users: chmod 600 {shlex.quote(at)}"
        else:
            with open(at, encoding="utf-8") as fh:
                held = json.load(fh)
            token = held["env"]["CLAUDE_CODE_OAUTH_TOKEN"]
            if held != {"env": {"CLAUDE_CODE_OAUTH_TOKEN": token}} or not re.fullmatch(r"[!-~]+", token):
                why = "does not hold a token, whole, and nothing more"
    except FileNotFoundError:
        why = "is not there"
    except (OSError, ValueError, KeyError, TypeError):
        why = "does not hold a token"
    if why:
        raise ValueError(f"no Claude Code role can sign in: {at} {why} (docs/REFERENCE.md, A role's fence)")
    return at


def made(folder, mode=0o777):
    """`folder`, which a role writes in, there: a link in its place is refused."""
    if os.path.islink(folder):
        raise ValueError(f"{folder} is a link: something wrote it there - look at it, then take it away")
    os.makedirs(folder, mode=mode, exist_ok=True)


def make_home(cfg, role):
    """The role's home, made or mended: the reviewer's settings linked, nothing of the role's own taken away."""
    _, theirs, links, _ = runner_home(cfg, role)
    home = home_of(cfg, role)
    made(os.path.join(home, "sessions"), mode=0o700)
    for name in links:
        to, at = os.path.join(os.path.expanduser(theirs), name), os.path.join(home, name)
        if os.path.islink(at) and os.readlink(at) != to:
            os.unlink(at)
        if os.path.exists(at) and not os.path.islink(at):
            raise ValueError(f"{at} is no link to {to}: something wrote it there - look at it, then take it away")
        if not os.path.islink(at) and os.path.exists(to):
            os.symlink(to, at)
    if runner_of(cfg, role) == "claude":
        no_first_questions(home)
    return home


def no_first_questions(home):
    """The mark, in the home's own `.claude.json`, that Claude Code's first questions were answered: in a new home they
    can end in "Select login method" though the token is given (2.1.358, run). Whether to trust the folder is still
    asked. The rest of the file stays; the role writes in it and beside it, so no link is followed, reading or writing,
    and a file that is no settings is left as it is."""
    at, held = os.path.join(home, ".claude.json"), {}
    try:
        with open(os.open(at, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), encoding="utf-8") as fh:
            held = json.load(fh)
    except FileNotFoundError:
        pass
    except (OSError, ValueError):
        return
    if isinstance(held, dict) and not held.get("hasCompletedOnboarding"):
        fd, new = tempfile.mkstemp(dir=home)
        with open(fd, "w", encoding="utf-8") as fh:
            json.dump({**held, "hasCompletedOnboarding": True}, fh)
        os.replace(new, at)


# Run inside the fence before the runner: it signs in by its own home's login, so no key or token of the pane's shell
# goes with it (item 15). By their names alone; `exec`, so that the runner is still the pane's own child
KEYLESS = "/bin/sh -c 'unset $(env | sed -nE \"s/^([A-Za-z0-9_]*(_API_KEY|_TOKEN|_SECRET))=.*/\\1/p\"); "
SIGNED_IN = "t=$1; shift; exec \"$@\" --settings \"$t\"' sh "          # before the path of token_file, and the runner


def open_inside(cfg, role, at):
    """Of the files that no fence may leave open, those that `role`'s fence at `at` does: each opened for appending
    inside it, nothing written."""
    main, home = config.main_clone(config.root()), home_of(cfg, role)
    files = [os.path.join(config.expand(cfg["board_dir"]), "board.jsonl"), config.path(), at,
             *(os.path.join(main, p) for p in (".git/HEAD", ".git/config", ".claude/settings.json")),
             *(os.path.join(home, n) for n in runner_home(cfg, role)[2])]
    tries = 'for f; do (: >> "$f") 2>/dev/null && echo "$f"; done; :'
    did = subprocess.run([BOX, "-D", "PID=0", "-f", at, "/bin/sh", "-c", tries, "sh", *filter(os.path.isfile, files)],
                         capture_output=True, text=True)
    if did.returncode:
        raise ValueError(f"macOS does not take {role}'s fence: {did.stderr.strip()}")
    return did.stdout.split("\n")[:-1]


def start(cfg, role):
    """The words that go before the runner on `role`'s start line, its home and its fence made. A fence that macOS does
    not take, or that leaves open what it must close, is an error here, before anything starts."""
    claude = runner_of(cfg, role) == "claude"
    if claude and cfg.get("background"):
        raise ValueError(f"{role} is to run in the background, which Claude Code cannot do from inside a fence")
    token = token_file(cfg) if claude else None
    home, state = make_home(cfg, role), os.path.dirname(os.path.dirname(home_of(cfg, role)))
    if not os.path.exists(os.path.join(state, "doors", f"{role}.sock")):
        raise ValueError(f"the hand has made no door for {role}, which could write nothing from inside a fence")
    from land import LOCK
    with open(os.path.join(config.main_clone(config.root()), ".git", LOCK), "a", encoding="utf-8"):
        pass                               # made here, since no fence lets a role make it
    slots.make(cfg)                        # the same
    made(os.path.join(state, "closing", role))      # these two as well: inside, what is in them alone is open
    made(os.path.join(config.expand(cfg["board_dir"]), "sessions"))
    for folder in ("fences", "pi-sessions"):        # its presence goes in the second, which it cannot make inside
        os.makedirs(os.path.join(state, folder), exist_ok=True)
    at = os.path.join(state, "fences", f"{role}.sb")
    with open(at + ".new", "w", encoding="utf-8") as fh:
        fh.write(profile(cfg, role))
    left = open_inside(cfg, role, at + ".new")
    if left:
        raise ValueError(f"{role}'s fence leaves open what it must close: {', '.join(left)}")
    os.replace(at + ".new", at)
    words = f"{runner_home(cfg, role)[0]}={shlex.quote(home)} "
    if not claude:
        return f"{words}{BOX} -f {shlex.quote(at)} {KEYLESS}exec \"$@\"' sh "
    # the way that our readers ask for its sessions (role_sessions.py; condition 45)
    reader, tmp = os.path.join(state, "readers", role), temp_of(cfg, role)
    os.makedirs(reader, mode=0o700, exist_ok=True)
    if not os.path.islink(os.path.join(reader, "sessions")):
        os.symlink(os.path.join(home, "sessions"), os.path.join(reader, "sessions"))
    os.makedirs(tmp, mode=0o700, exist_ok=True)
    # its old scratch, as macOS clears /private/tmp - by ctime, since a copy may keep an old date; inside its own fence,
    # so that a link the role put there leads to nothing that the role could not take away itself (48)
    for what in ("! -type d ! -type s -atime " + OLD, "-type d -empty"):
        try:
            subprocess.run([BOX, "-D", "PID=0", "-f", at, "/usr/bin/find", tmp, "-mindepth", "1", *what.split(),
                            "-ctime", OLD, "-delete"], stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
        except subprocess.TimeoutExpired:
            pass                                # the rest at the next start
    # its updates are the reviewer's (28); git run in its scratch does not find the Board's own repository above it (48)
    return (f"{words}CLAUDE_CODE_TMPDIR={shlex.quote(tmp)} GIT_CEILING_DIRECTORIES={shlex.quote(os.path.dirname(tmp))} "
            f"DISABLE_AUTOUPDATER=1 {OWN_PID}{shlex.quote(at)} {KEYLESS}{SIGNED_IN}{shlex.quote(token)} ")


def trial(cfg, words):
    """Become `claude WORDS`, signed in by the token's file (notes/PLAN-FENCE-TRIAL.md; conditions 39, 50): a fenced
    role's shell has no login. Claude Code and no other program, or `cat` would be given the token's path. The guard
    reads `claude` in a command and not behind this, so its own function is asked here, of the words as they came; with
    no role given, the caller's own name is refused too, by which a trial would be listed as the role."""
    homes = os.path.realpath(os.path.dirname(home_of(cfg, "x")))
    folder = os.environ.get("CLAUDE_CONFIG_DIR")
    if not folder or f"{os.path.realpath(folder)}/".casefold().startswith(f"{homes}/".casefold()):
        raise ValueError("a trial writes in a folder of its own: name one in your scratch, CLAUDE_CONFIG_DIR=<folder>, "
                         "not a role's home, which a role's shell has there")
    if any(w.split("=")[0] == "--settings" for w in words):
        raise ValueError("a trial's --settings is the token's file, and Claude Code takes one: put yours in "
                         f"{folder}/settings.json")
    import role_guard
    why = role_guard.session_refusal(shlex.join(["claude", *words]), os.getcwd())
    if why:
        raise ValueError(why)
    exe = shutil.which("claude") or os.path.expanduser("~/.local/bin/claude")
    # nor the role's project, door or pane, which the trial's own hooks would take for theirs
    import background
    drop = {*background.dropped(), "CLAUDE_CODE_AGENT"}
    env = {k: v for k, v in os.environ.items() if k not in drop}
    os.execve(exe, [exe, "--settings", token_file(cfg), *words], env)   # first: after a `--` it would not be read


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
    from land import LOCK, Where
    me = next(r for r in cfg["roles"] if r["name"] == role)
    real, e = os.path.realpath, re.escape
    main = real(config.main_clone(config.root()))
    git = f"{main}/.git"
    state, board = real(config.expand(cfg["state_dir"], main)), real(config.expand(cfg["board_dir"]))
    home, tmux = real(home_of(cfg, role)), f"/private/tmp/tmux-{os.getuid()}"
    trees = [real(os.path.expanduser(t)) for t in me.get("worktrees", ())]
    names = "|".join(e(b) for b in me.get("branches", [role]))
    allow = [f"(subpath {q(p)})" for p in (*trees, *TMP, f"{git}/objects", *(Where(t).git_dir for t in trees))]
    # what is in the two folders, never their own entries (notes/PLAN-FENCE-AUDIT.md, 3)
    allow += [rx(f"^{e(board)}/sessions/"), rx(f"^{e(state)}/closing/{e(role)}/"),
              f"(literal {q(git + '/packed-refs.lock')})", rx("^/dev/"), rx(f"^{e(home)}/{runner_home(cfg, role)[3]}"),
              rx(f"^{e(git)}/(logs/)?refs/heads/({names})[^/]*$"),
              rx(f"^{e(state)}/pi-sessions/{e(role)}\\.(json|request|answer)"),
              rx(f"^{e(board)}/(budget_told|usage)\\.json(\\.|$)")]
    own = []                                                            # the sockets of its own scratch
    if runner_of(cfg, role) == "claude":
        tmp, marks = real(temp_of(cfg, role)), real(os.path.expanduser(MARKS))
        # the eight digits spelled out: `{8}` matches nothing in a fence's pattern, and nothing says so (#2600)
        end = f"\\.lock(\\.tmp\\.{'[0-9a-f]' * 8})?$"
        allow += [rx(f"^{e(tmp)}/"),            # what is in its temp folder, never the folder's own entry (48)
                  f"(regex (string-append {q(f'^{e(marks)}/[^/]+[@#]')} (param \"PID\") {q(end)}))"]
        own = [rx(f"^{e(tmp)}/claude-{os.getuid()}/")]
    # in its own tree: a settings file that would switch its guard off; the files by which git, run there from outside,
    # finds its settings; and the folders that hold them, or another could be put in their place
    kept = [p for t in trees for g in [Where(t).git_dir]
            for p in (t, f"{t}/.claude", f"{t}/.claude/settings.local.json", f"{t}/.git",
                      g, f"{g}/commondir", f"{g}/gitdir", f"{g}/config.worktree")]
    deny = [*(f"(literal {q(p)})" for p in kept), f"(subpath {q(tmux)})",
            # where Claude Code's daemon, its running sessions and its way to the browser listen, by how the names begin
            # (2.1.358): a socket put in place of theirs would be taken for it by the watch, by background.py, by the
            # reviewer's own `claude attach` and by another session's steps in the browser. Open: `claude-<uid>`,
            # scratch, and `claude-<4 hex digits>-cwd`, which ends each of its shell commands - so, a letter that is no
            # hex digit
            rx("^/private/tmp/(ccd?-|claude-[a-z]*[g-z]|srt-obs)")]
    sockets = [f"(literal {q('/private/var/run/mDNSResponder')})", f"(literal {q(f'{state}/doors/{role}.sock')})",
               f"(subpath {q(TMP[1])})", *(f"(subpath {q(t)})" for t in trees), *own,
               rx(f"^/private/tmp/(mh-|claude-{os.getuid()}/)")]
    lines = ["(version 1)", "(allow default)", "(deny file-write*)",
             "(allow file-write*", *("  " + a for a in allow), ")", "(deny file-write*", *("  " + d for d in deny), ")",
             # land.py's lock on the main tree: taken, never removed (one put in its place would exclude nobody)
             f"(allow file-write-data (literal {q(f'{git}/{LOCK}')}))",
             # the heavy jobs' slots, their words alone: in an open folder a role could take away one that is held, or put
             # a link in its place, through which a job outside would write (notes/PLAN-JOB-SLOTS.md, 9)
             *(f"(allow file-write-data (literal {q(real(p))}))" for p in slots.paths(cfg)),
             # a program outside is reached by none of these; a name is still looked up, a child still stopped
             "(deny signal)", "(allow signal (target same-sandbox))",
             # it asks whether a process lives, and sends nothing: refused, Claude Code takes each session for ended
             "(allow signal (signal-number 0))",
             "(deny network-outbound (remote unix-socket))",
             "(allow network-outbound", *("  " + s for s in sockets), ")",
             # at every address: a profile names no one host but `localhost`, and that misses names of this one
             *(f'(deny network-outbound (remote tcp "*:{p}"))' for p in (*ports(cfg), 22)),
             "(deny file-ioctl (ioctl-command TIOCSTI))",           # words typed for the shell that started the runner
             "(deny job-creation)", "(deny lsopen)", "(deny appleevent-send)",
             '(deny process-exec (literal "/bin/launchctl"))',      # launchd itself lets some of its verbs through
             # it runs as root, which no fence lets through otherwise; `top` does too, but it can signal any program
             '(allow process-exec (literal "/bin/ps") (with no-sandbox))']
    return "\n".join(lines) + "\n"


def main(argv):
    make = start if argv[:1] == ["--start"] else profile
    if argv[:1] != ["--trial"] and len(argv) != 1 + (make is start):
        print("usage: fence.py [--start] ROLE | --trial CLAUDE'S OWN WORDS", file=sys.stderr)
        return 2
    try:
        if argv[0] == "--trial":
            trial(config.load(), argv[1:])
        print(make(config.load(), argv[-1]), end="")
    except (ValueError, OSError, KeyError, config.ConfigError) as e:
        print(f"{type(e).__name__}: {e}" if isinstance(e, (OSError, KeyError)) else e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
