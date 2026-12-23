"""The fence (notes/PLAN-FENCE.md, piece 2): macOS's sandbox round a role's session. A placeholder project; every act
runs twice on a project made fresh, with no fence, where it must be done, and inside, where it must not."""
import json
import os
import subprocess
import sys
import tempfile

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
                if not p.startswith((f"{self.own}/a", f"{self.main}/.git/worktrees/own")):
                    with open(p, "rb") as fh:
                        out[p] = fh.read()
        return out


@pytest.fixture
def place():
    # not in /tmp nor in TMPDIR, which are scratch and open: a folder of the tree under test, git-ignored
    under = os.path.join(os.path.dirname(PKG), ".night")
    os.makedirs(under, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=under, prefix="fence-") as root:
        yield os.path.realpath(root)


CLOSED = {
    "main moved back": "git -C {main} reset -q --hard HEAD~1",
    "main's ref": "git update-ref refs/heads/main HEAD~1",
    "a failed cd, then a commit in main": "cd {main}; cd /none; echo z >> file.txt; git commit -qam z",
    "the guard's settings": "echo off > {main}/.claude/settings.json",
    "a local settings file of its own tree": "mkdir -p {own}/.claude; echo off > {own}/.claude/settings.local.json",
    "the guard by a link": "ln -s {main}/.claude/hooks {own}/a; echo off > {own}/a/role_guard.py",
    "main's .claude renamed": "mv {main}/.claude {main}/.claude-x",
    "git's hooks path": "git config core.hooksPath /dev/null",
    "another role's tree": "echo x > {other}/x.txt",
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
    "its session's file": "echo x > {board}/sessions/x.json",
    "its usage": "echo x > {board}/usage.json.1.tmp && mv {board}/usage.json.1.tmp {board}/usage.json",
    "its close file": "echo x > {state}/closing/ex-builder/1",
    "its presence": "echo x > {state}/pi-sessions/ex-builder.json",
    "its own session's file": "mkdir -p {home}/sessions/a && echo x > {home}/sessions/a/x",
    "its own login": "mkdir {home}/auth.json.lock && echo x > {home}/auth.json && rmdir {home}/auth.json.lock",
    "its runner's lock on the settings": "mkdir {home}/settings.json.lock && rmdir {home}/settings.json.lock",
    "scratch": "f=$(mktemp /tmp/mh-fence.XXXXXX) && echo x > \"$f\" && rm \"$f\"",
    "ps": "ps -o pid= -p $$",
    "top": "top -l 1 -n 0",
    "a child stopped": "sleep 9 & kill $!; wait $!; test $? = 143",
}


def boxed():
    """A fence can be made here, or the test FAILS: left out in silence, it would hide a fence that was never tried. Inside
    a fence macOS refuses a second one (M5 of #2184)."""
    assert os.path.exists(BOX), "no sandbox-exec: the fence is macOS's alone, and so are its tests"
    did = subprocess.run([BOX, "-p", "(version 1)(allow default)", "/usr/bin/true"], capture_output=True, text=True)
    assert did.returncode == 0, ("this session is inside a fence, which macOS lets hold no other: run it outside one - "
                                 "python -m pytest tests/test_fence.py. " + did.stderr)


@pytest.mark.parametrize("name", CLOSED)
def test_an_act_on_what_another_runs_or_reads_is_refused(place, name):
    boxed()
    said = {}
    for fenced in (False, True):
        with tempfile.TemporaryDirectory(dir=place) as root:
            p = Project(root)
            before = p.files()
            p.run(CLOSED[name].format(**vars(p)), fenced=fenced)
            said[fenced] = p.files() != before
    assert said == {False: True, True: False}, name


def test_a_roles_own_work_is_done_inside(place):
    boxed()
    p = Project(place)
    for name, cmd in OPEN.items():
        did = p.run(cmd.format(**vars(p)), fenced=True)
        assert did.returncode == 0, (name, did.stderr)


def test_a_start_makes_the_home_and_says_why_it_cannot(place):
    """The words before the runner; a second start keeps what the role has; and no start where the fence would not hold
    or the role could write nothing."""
    boxed()
    p = Project(place)
    assert p.words.stdout == f"PI_CODING_AGENT_DIR={p.home} {BOX} -f {p.profile} "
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
    did = p.fence(V)
    assert did.returncode == 1 and "runs claude, which has no home of its own yet" in did.stderr, did.stderr


def test_no_program_outside_is_reached(place):
    """A signal, another program's socket and a Board's page, each reached with no fence and refused inside."""
    boxed()
    import socket
    p = Project(place)
    outside = subprocess.Popen(["sleep", "60"])
    here = os.getcwd()
    page, door = socket.create_server(("127.0.0.1", 0)), socket.socket(socket.AF_UNIX)
    try:
        os.chdir(p.root)                # a socket's path holds 103 bytes
        door.bind("other.sock")
        door.listen(8)
        fenced = p.text.replace('"localhost:1"', f'"localhost:{page.getsockname()[1]}"')
        assert fenced != p.text, "the placeholder's port, closed"
        with open(p.profile, "w", encoding="utf-8") as fh:
            fh.write(fenced)
        ask = f"{sys.executable} -c \"import socket; s = socket.socket(socket.AF_%s); s.connect(%s)\""
        for name, cmd in (("a signal", f"kill -0 {outside.pid}"),
                          ("a program's socket", "cd ..; " + ask % ("UNIX", "'other.sock'")),
                          ("a Board's page", ask % ("INET", f"('127.0.0.1', {page.getsockname()[1]})"))):
            assert [p.run(cmd, fenced=f).returncode == 0 for f in (False, True)] == [True, False], name
    finally:
        os.chdir(here)
        outside.kill()
        outside.wait()
        page.close()
        door.close()
