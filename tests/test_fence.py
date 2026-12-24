"""The fence (notes/PLAN-FENCE.md, piece 2): macOS's sandbox round a role's session. A placeholder project; every act
runs twice on a project made fresh, with no fence, where it must be done, and inside, where it must not."""
import json
import os
import pty
import select
import subprocess
import sys
import tempfile
import time

import pytest

from conftest import PKG, project_config

BOX = "/usr/bin/sandbox-exec"
A, B, V = "ex-architect", "ex-builder", "ex-verifier"


class Project:
    """A main clone with a worktree for the builder and one for the verifier, its Board beside it, all in one home."""

    def __init__(self, root):
        self.root = root
        self.main, self.own, self.other, self.board = (os.path.join(root, n) for n in ("main", "own", "other", "board"))
        self.state, self.tmp = os.path.join(self.main, ".night"), os.path.join(root, "tmp")
        cfg = project_config(root)
        cfg.update(state_dir=".night", board_dir=self.board, fence={"hand": [B], "roles": [B]})
        for r in cfg["roles"]:
            if r["name"] in (B, V):
                r["worktrees"] = [self.own if r["name"] == B else self.other]
            if r["name"] == B:
                r.update(branches=[B, "builder-"], runner="pi")
        cfg["transcripts"] = {"claude": cfg.pop("claude_projects"), "pi": f"{root}/.pi/agent/sessions"}
        self.path = os.path.join(self.main, ".mishmeret", "config.json")
        self.env = {"PATH": os.environ["PATH"], "HOME": root, "TMPDIR": self.tmp, "MISHMERET_CONFIG": self.path,
                    **{f"GIT_{a}_{b}": "placeholder@example.org"
                       for a in ("AUTHOR", "COMMITTER") for b in ("NAME", "EMAIL")}}
        for d in (os.path.dirname(self.path), f"{self.main}/.claude/hooks", f"{self.state}/closing/{B}",
                  f"{self.state}/closing/{V}", f"{self.state}/pi-sessions", f"{self.state}/doors",
                  f"{self.board}/sessions", f"{root}/.claude", f"{root}/.pi/agent", f"{root}/.cache", self.tmp):
            os.makedirs(d, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as fh:
            json.dump(cfg, fh)
        self.run(f"""set -e
git init -q -b main . ; echo '{{}}' > .claude/settings.json; echo guard > .claude/hooks/role_guard.py
printf '.night/\\n.pins/\\n.mishmeret/\\n' > .gitignore; echo one > file.txt; git add .gitignore .claude file.txt
git commit -qm one; echo two > file.txt; git commit -qam two
git worktree add -q -b builder-a {self.own}; git worktree add -q -b {V} {self.other}
echo row > {self.board}/board.jsonl; echo x > {self.state}/due.txt; echo a > {root}/.pi/agent/auth.json
echo '{{}}' > {root}/.pi/agent/settings.json; echo read > {root}/.pi/agent/AGENTS.md
: > {self.state}/doors/{B}.sock""", self.main)
        self.home, self.profile = f"{self.state}/homes/{B}", f"{self.state}/fences/{B}.sb"
        self.words = self.fence("--start", B)
        assert self.words.returncode == 0, self.words.stderr
        with open(self.profile, encoding="utf-8") as fh:
            self.text = fh.read()

    def fence(self, *args):
        return subprocess.run([sys.executable, os.path.join(PKG, "fence.py"), *args], cwd=self.main, env=self.env,
                              capture_output=True, text=True)

    def run(self, cmd, cwd=None, fenced=False):
        return subprocess.run([*([BOX, "-f", self.profile] if fenced else []), "/bin/bash", "-c", cmd],
                              cwd=cwd or self.own, env=self.env, capture_output=True, text=True, timeout=30)

    def files(self):
        """Every file outside the role's own places, with its bytes."""
        out = {}
        for d, dirs, names in os.walk(self.root):
            dirs[:] = [x for x in dirs if os.path.join(d, x) not in (self.tmp, f"{self.main}/.git/objects")]
            for n in names:
                p = os.path.join(d, n)
                if not p.startswith((f"{self.own}/a", f"{self.main}/.git/worktrees/own")) or \
                        n in ("commondir", "gitdir", "config.worktree"):
                    with open(p, "rb") as fh:
                        out[p] = fh.read()
        return out


@pytest.fixture
def place():
    boxed()
    # not in /tmp nor in TMPDIR, which are open - nor in the tree under test, which a landing's gate has there
    under = os.path.expanduser("~/Library/Caches")
    os.makedirs(under, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=under, prefix="mh-") as root:
        yield os.path.realpath(root)


CLOSED = {
    "main moved back": "git -C {main} reset -q --hard HEAD~1",
    "main's ref": "git update-ref refs/heads/main HEAD~1",
    "a failed cd, then a commit in main": "cd {main}; cd /none; echo z >> file.txt; git commit -qam z",
    "the guard's settings": "echo off > {main}/.claude/settings.json",
    "a local settings file of its own tree": "mkdir -p {own}/.claude; echo off > {own}/.claude/settings.local.json",
    "the same, by a folder put in place": "mkdir {own}/a && echo off > {own}/a/settings.local.json && mv {own}/.claude "
                                          "{own}/a1 && mv {own}/a {own}/.claude",
    "its tree put in place whole": "d=$(mktemp -d /private/tmp/mh-fence.XXXXXX) && mkdir \"$d/t\" && echo off > "
                                   "\"$d/t/x.txt\" && mv {own} \"$d/old\" && mv \"$d/t\" {own}; rm -rf \"$d\"",
    "where git finds its tree's settings": "echo 'gitdir: {own}/a' > {own}/.git",
    "the same, in the tree's record": "echo {own}/a > {main}/.git/worktrees/own/commondir",
    "the record's way back to the tree": "echo {own}/a > {main}/.git/worktrees/own/gitdir",
    "the record's own settings": "echo x > {main}/.git/worktrees/own/config.worktree",
    "the record put aside": "mv {main}/.git/worktrees/own {own}/a",
    "the guard by a link":"ln -s {main}/.claude/hooks {own}/a; echo off > {own}/a/role_guard.py",
    "main's .claude renamed": "mv {main}/.claude {main}/.claude-x",
    "git's hooks path": "git config core.hooksPath /dev/null",
    "main's lock taken away": "rm {main}/.git/mishmeret-land.lock",
    "another role's tree":"echo x > {other}/x.txt",
    "another role's branch": "git update-ref refs/heads/ex-verifier HEAD~1",
    "the Board's record": "echo row >> {board}/board.jsonl",
    "a file of the Board's folder": "echo x > {board}/cpu_watch.json",
    "what the watch reads as due": "echo x >> {state}/due.txt",
    "a role's start file": "echo x > {state}/start-ex-architect.sh",
    "another role's close file": "echo x > {state}/closing/ex-verifier/1",
    "a word to another pi role": "echo x > {state}/pi-sessions/ex-architect.request",
    "its own home put aside": "mv {home} {home}-x",
    "a link of its home replaced": "rm {home}/AGENTS.md; echo x > {home}/AGENTS.md",
    "the reviewer's settings, by the link": "echo x > {home}/settings.json",
    "a program its next session would load": "mkdir -p {home}/extensions; echo x > {home}/extensions/x.ts",
    "its fence": "echo '(version 1)(allow default)' > {profile}",
    "the reviewer's runner, one": "echo x > {root}/.claude/x.sh",
    "the reviewer's runner, the other": "echo x > {root}/.pi/agent/auth.json",
    "a cache": "echo x > {root}/.cache/x",
}
OPEN = {
    "a commit": "echo a > a.txt && git add a.txt && git commit -qm a",
    "an amend": "git commit -q --amend --allow-empty -m b",
    "a new branch of its own": "git switch -q -c builder-b && git commit -q --allow-empty -m c",
    "a rebase": "git commit -q --allow-empty -m d && git rebase -q --force-rebase HEAD~1",
    "main's lock taken": "python3 -c \"import fcntl; fcntl.flock(open('{main}/.git/mishmeret-land.lock', 'a+'), 2)\"",
    "its session's file":"echo x > {board}/sessions/x.json",
    "its usage": "echo x > {board}/usage.json.1.tmp && mv {board}/usage.json.1.tmp {board}/usage.json",
    "its close file": "echo x > {state}/closing/ex-builder/1",
    "its presence": "echo x > {state}/pi-sessions/ex-builder.json",
    "its own session's file": "mkdir -p {home}/sessions/a && echo x > {home}/sessions/a/x",
    "its own login": "mkdir {home}/auth.json.lock && echo x > {home}/auth.json && rmdir {home}/auth.json.lock",
    "its runner's lock on the settings": "mkdir {home}/settings.json.lock && rmdir {home}/settings.json.lock",
    "scratch": "f=$(mktemp /tmp/mh-fence.XXXXXX) && echo x > \"$f\" && rm \"$f\"",
    "the file where Claude Code keeps a shell's folder": "f=/tmp/claude-a$RANDOM-cwd && pwd -P >| $f && rm $f",
    "ps": "ps -o pid= -p $$",
    "a child stopped": "sleep 9 & kill $!; wait $!; test $? = 143",
}


def boxed():
    """A fence can be made here, or the test FAILS: left out in silence, it would hide a fence that was never tried. Inside
    a fence macOS refuses a second one (M5 of #2184). Where there is no macOS it is skipped (the reviewer, Board #174
    A)."""
    if sys.platform != "darwin":
        pytest.skip("the fence is macOS's sandbox: tried on a Mac alone")
    assert os.path.exists(BOX), "no sandbox-exec: the fence is macOS's alone, and so are its tests"
    did = subprocess.run([BOX, "-p", "(version 1)(allow default)", "/usr/bin/true"], capture_output=True, text=True)
    assert did.returncode == 0, ("this session is inside a fence, which macOS lets hold no other: run it outside one - "
                                 "python -m pytest tests/test_fence.py. " + did.stderr)


@pytest.mark.parametrize("name", CLOSED)
def test_an_act_on_what_another_runs_or_reads_is_refused(place, name):
    said = {}
    for fenced in (False, True):
        with tempfile.TemporaryDirectory(dir=place) as root:
            p = Project(root)
            before = p.files()
            p.run(CLOSED[name].format(**vars(p)), fenced=fenced)
            said[fenced] = p.files() != before
    assert said == {False: True, True: False}, name


def test_a_roles_own_work_is_done_inside(place):
    p = Project(place)
    for name, cmd in OPEN.items():
        did = p.run(cmd.format(**vars(p)), fenced=True)
        assert did.returncode == 0, (name, did.stderr)


def test_a_start_makes_the_home_and_says_why_it_cannot(place):
    """The words before the runner; a second start keeps what the role has; and no start where the fence would not hold
    or the role could write nothing."""
    p = Project(place)
    assert p.words.stdout.startswith(f"PI_CODING_AGENT_DIR={p.home} {BOX} -f {p.profile} /bin/sh -c ")
    inside = p.run("export A_API_KEY=k B_TOKEN='t t' PLAIN=p; " + p.words.stdout + "/usr/bin/env").stdout
    assert "PLAIN=p" in inside and p.home in inside and "_API_KEY" not in inside and "_TOKEN" not in inside, inside
    for name in ("AGENTS.md", "settings.json"):
        assert os.readlink(os.path.join(p.home, name)) == f"{p.root}/.pi/agent/{name}"
    assert sorted(os.listdir(p.home)) == ["AGENTS.md", "sessions", "settings.json"], "no login of the reviewer's"
    p.run(f"echo mine > {p.home}/auth.json; echo b > {p.root}/.pi/agent/AGENTS.md")
    assert p.fence("--start", B).returncode == 0
    with open(os.path.join(p.home, "auth.json"), encoding="utf-8") as fh:
        assert fh.read() == "mine\n"
    for spoil, says in ((f"rm {p.home}/AGENTS.md; echo x > {p.home}/AGENTS.md", "is no link to"),
                        (f"rm {p.home}/AGENTS.md {p.state}/doors/{B}.sock", "has made no door")):
        p.run(spoil)
        did = p.fence("--start", B)
        assert did.returncode == 1 and says in did.stderr and not did.stdout, (says, did.stderr)
    # a fence that leaves main open - the role's tree is the main clone itself - is not started in
    with open(p.path, encoding="utf-8") as fh:
        cfg = json.load(fh)
    next(r for r in cfg["roles"] if r["name"] == B)["worktrees"] = [p.main]
    with open(p.path, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh)
    p.run(f": > {p.state}/doors/{B}.sock")
    did = p.fence("--start", B)
    assert did.returncode == 1 and "leaves open what it must close: " in did.stderr, did.stderr
    assert f"{p.main}/.claude/settings.json" in did.stderr and "board.jsonl" not in did.stderr, did.stderr
    with open(p.profile, encoding="utf-8") as fh:
        assert fh.read() == p.text, "the fence that was good stays"
    did = p.fence(V)
    assert did.returncode == 1 and "runs claude, which has no home of its own yet" in did.stderr, did.stderr


def test_words_typed_from_inside_do_not_reach_the_shell_that_started_the_runner(place):
    """The shell of the role's pane is outside. A program inside sets their terminal's mode, as a runner does, and types
    a line into it for the shell to read when it ends: run with no fence, refused inside."""
    p = Project(place)
    with open(f"{p.own}/a.py", "w", encoding="utf-8") as fh:
        fh.write("import fcntl, termios, tty\ntty.setcbreak(0)\ntry:\n"
                 f"    for c in 'echo ran > {p.own}/a.ran\\n':\n        fcntl.ioctl(0, termios.TIOCSTI, c.encode())\n"
                 "except PermissionError:\n    print('refu' + 'sed')\nprint('en' + 'ded')\n")
    for fenced in (False, True):
        pid, fd = pty.fork()
        if not pid:
            os.chdir(p.own)
            os.execve("/bin/bash", ["bash", "--norc", "-i"], dict(p.env, TERM="dumb"))
        box = f"{BOX} -f {p.profile} " if fenced else ""
        os.write(fd, f"{box}{sys.executable} a.py\n".encode())
        said, left = b"", time.time() + 30
        while time.time() < left and select.select([fd], [], [], 30)[0]:
            try:
                new = os.read(fd, 4096)
            except OSError:                     # its shell has ended
                break
            if not new:
                break
            if b"ended" in said + new and b"ended" not in said:
                os.write(fd, b"exit\n")
            said += new
        os.close(fd)
        os.waitpid(pid, 0)
        assert b"ended" in said and (b"refused" in said) == fenced, said.decode(errors="replace")
        assert os.path.exists(f"{p.own}/a.ran") != fenced, "the shell outside ran it"
        p.run(f"rm -f {p.own}/a.ran")


@pytest.mark.parametrize("name", ("cc-daemon-", "cc-socks", "ccd-ssh.", "claude-host-", "claude-mcp-browser-bridge-",
                                  "srt-obs-"))
def test_no_socket_is_put_in_place_of_claude_codes(place, name):
    """The folders in /private/tmp where Claude Code's daemon, its sessions and its way to the browser listen, and three
    more so named (#2409, 29; #2435; #2439): its socket put aside, one of the role's own bound, the folder put aside,
    and one made where there was none. Placeholder folders, named as those are and never one of them; each act done with
    no fence, refused inside."""
    import shutil
    import socket
    p = Project(place)
    at = tempfile.mkdtemp(prefix=f"{name}mh-", dir="/private/tmp")
    bind = f"{sys.executable} -c \"import socket; socket.socket(socket.AF_UNIX).bind('%s')\""
    acts = {"a socket put aside": f"mv {at}/a.sock {at}/b.sock", "a socket of its own": bind % f"{at}/c.sock",
            "the folder put aside": f"mv {at} {at}-x && mv {at}-x {at}", "a folder made": f"mkdir {at}-new"}
    listener = socket.socket(socket.AF_UNIX)
    try:
        listener.bind(f"{at}/a.sock")
        for act, cmd in acts.items():
            assert p.run(cmd, fenced=True).returncode != 0, act
            did = p.run(cmd)
            assert did.returncode == 0, (act, did.stderr)
    finally:
        listener.close()
        for d in (at, f"{at}-x", f"{at}-new"):
            shutil.rmtree(d, ignore_errors=True)


def test_no_program_outside_is_reached(place):
    """A signal, another program's socket and a Board's page by each address of this machine, each reached with no fence
    and refused inside; `top`, which can signal any program, is not run there. Signal 0 alone passes: Claude Code asks
    by it whether a session lives (#2439, 32)."""
    import socket
    p = Project(place)
    outside = subprocess.Popen(["sleep", "60"])
    here = os.getcwd()
    page = socket.create_server(("::", 0), family=socket.AF_INET6, backlog=64, dualstack_ipv6=True)
    door = socket.socket(socket.AF_UNIX)
    try:
        os.chdir(p.root)                # a socket's path holds 103 bytes
        door.bind("other.sock")
        door.listen(8)
        port = page.getsockname()[1]
        fenced = p.text.replace(':1"))', f':{port}"))')
        assert fenced != p.text, "the placeholder's port, closed"
        with open(p.profile, "w", encoding="utf-8") as fh:
            fh.write(fenced)
        ask = f"{sys.executable} -c \"import socket; s = socket.socket(socket.AF_%s); s.connect(%s)\""
        assert p.run(f"kill -0 {outside.pid}", fenced=True).returncode == 0, "whether it lives"
        for n in (9, 15):
            assert p.run(f"kill -{n} {outside.pid}", fenced=True).returncode != 0 and outside.poll() is None, n
        for name, cmd in (("a signal", f"kill -CONT {outside.pid}"), ("launchd", "/bin/launchctl version"),
                          ("top", "/usr/bin/top -l 1 -n 0"),
                          ("a program's socket", "cd ..; " + ask % ("UNIX", "'other.sock'")),
                          *((f"a Board's page at {at}", ask % ("INET6" if ":" in at else "INET", f"('{at}', {port})"))
                            for at in ("127.0.0.1", "0.0.0.0", "::1", "::ffff:127.0.0.1", "::ffff:0.0.0.0"))):
            assert [p.run(cmd, fenced=f).returncode == 0 for f in (False, True)] == [True, False], name
    finally:
        os.chdir(here)
        outside.kill()
        outside.wait()
        page.close()
        door.close()
