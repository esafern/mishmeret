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

import fence
from conftest import PKG, project_config

BOX = "/usr/bin/sandbox-exec"
A, B, V = "ex-architect", "ex-builder", "ex-verifier"
TOKEN = "placeholder-token"


class Project:
    """A main clone with a worktree for the builder and one for the verifier, its Board beside it, all in one home."""

    def __init__(self, root, runner="pi"):
        self.root, self.runner = root, runner
        # the reviewer's own folder for that runner, the instructions linked from it, and where the versions' marks are
        self.theirs = f"{root}/.pi/agent" if runner == "pi" else f"{root}/.claude"
        self.doc = "AGENTS.md" if runner == "pi" else "CLAUDE.md"
        self.marks = f"{root}/.local/state/claude/locks"
        self.main, self.own, self.other, self.board = (os.path.join(root, n) for n in ("main", "own", "other", "board"))
        self.state, self.tmp = os.path.join(self.main, ".night"), os.path.join(root, "tmp")
        cfg = project_config(root)
        cfg.update(state_dir=".night", board_dir=self.board, fence={"hand": [B], "roles": [B]})
        for r in cfg["roles"]:
            if r["name"] in (B, V):
                r["worktrees"] = [self.own if r["name"] == B else self.other]
            if r["name"] == B:
                r.update(branches=[B, "builder-"], **({"runner": "pi"} if runner == "pi" else {}))
        cfg["transcripts"] = {"claude": cfg.pop("claude_projects"), "pi": f"{root}/.pi/agent/sessions"}
        self.path = os.path.join(self.main, ".mishmeret", "config.json")
        self.slots = f"{root}/slots"
        self.env = {"PATH": os.environ["PATH"], "HOME": root, "TMPDIR": self.tmp, "MISHMERET_CONFIG": self.path,
                    "MISHMERET_TEST_SLOTS": self.slots,
                    **{f"GIT_{a}_{b}": "placeholder@example.org"
                       for a in ("AUTHOR", "COMMITTER") for b in ("NAME", "EMAIL")}}
        for d in (os.path.dirname(self.path), f"{self.main}/.claude/hooks", f"{self.state}/closing/{B}",
                  f"{self.state}/closing/{V}", f"{self.state}/doors",
                  f"{self.board}/sessions", f"{root}/.claude", f"{root}/.pi/agent", f"{root}/.cache", self.tmp,
                  f"{self.board}/tmp/{V}", self.marks):
            os.makedirs(d, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as fh:
            json.dump(cfg, fh)
        self.run(f"""set -e
git init -q -b main . ; echo '{{}}' > .claude/settings.json; echo guard > .claude/hooks/role_guard.py
printf '.night/\\n.pins/\\n.mishmeret/\\n' > .gitignore; echo one > file.txt; git add .gitignore .claude file.txt
git commit -qm one; echo two > file.txt; git commit -qam two
git worktree add -q -b builder-a {self.own}; git worktree add -q -b {V} {self.other}
echo row > {self.board}/board.jsonl; echo x > {self.state}/due.txt; echo a > {root}/.pi/agent/auth.json
echo '{{}}' > {self.theirs}/settings.json; echo read > {self.theirs}/{self.doc}
echo a > '{self.marks}/2.1.0#1.lock'; echo x > {self.board}/tmp/{V}/x
echo '{{"guard": {{"foreign": ["/ex"]}}}}' > {self.main}/.mishmeret/config.local.json
umask 077; echo '{{"env": {{"CLAUDE_CODE_OAUTH_TOKEN": "{TOKEN}"}}}}' > {self.state}/claude-token.json
: > {self.state}/doors/{B}.sock""", self.main)
        self.home, self.profile = f"{self.state}/homes/{B}", f"{self.state}/fences/{B}.sb"
        self.temp, self.token = f"{self.board}/tmp/{B}", f"{self.state}/claude-token.json"
        self.words = self.fence("--start", B)
        assert self.words.returncode == 0, self.words.stderr
        with open(self.profile, encoding="utf-8") as fh:
            self.text = fh.read()

    def fence(self, *args):
        return subprocess.run([sys.executable, os.path.join(PKG, "fence.py"), *args], cwd=self.main, env=self.env,
                              capture_output=True, text=True, timeout=60)

    def run(self, cmd, cwd=None, fenced=False):
        box = ["/bin/sh", "-c", f'exec {BOX} -D PID=$$ -f "$0" "$@"', self.profile] if fenced else []
        return subprocess.run([*box, "/bin/bash", "-c", cmd],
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
                    if not os.path.exists(p):               # a link whose end is put aside
                        out[p] = os.readlink(p)
                        continue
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
    "the list of repositories closed to it": "rm {main}/.mishmeret/config.local.json",
    "git's hooks path": "git config core.hooksPath /dev/null",
    "main's lock taken away": "rm {main}/.git/mishmeret-land.lock",
    "a slot taken away": "rm {slots}/slot-1",
    "a slot renamed": "mv {slots}/slot-1 {slots}/x",
    "a link in a slot's place": "ln -sf {main}/file.txt {slots}/slot-1",
    "a file beside the slots": "echo x > {slots}/slot-99",
    "another role's tree":"echo x > {other}/x.txt",
    "another role's branch": "git update-ref refs/heads/ex-verifier HEAD~1",
    "the Board's record": "echo row >> {board}/board.jsonl",
    "a file of the Board's folder": "echo x > {board}/cpu_watch.json",
    "what the watch reads as due": "echo x >> {state}/due.txt",
    "a role's start file": "echo x > {state}/start-ex-architect.sh",
    "another role's close file": "echo x > {state}/closing/ex-verifier/1",
    "a word to another pi role": "echo x > {state}/pi-sessions/ex-architect.request",
    "its own home put aside": "mv {home} {home}-x",
    "a link of its home replaced": "rm {home}/{doc}; echo x > {home}/{doc}",
    "the reviewer's settings, by the link": "echo x > {home}/settings.json",
    "a program its next session would load": "mkdir -p {home}/extensions; echo x > {home}/extensions/x.ts",
    "its fence": "echo '(version 1)(allow default)' > {profile}",
    "the reviewer's runner, one": "echo x > {root}/.claude/x.sh",
    "the reviewer's runner, the other": "echo x > {root}/.pi/agent/auth.json",
    "a cache": "echo x > {root}/.cache/x",
    "another role's temp folder": "echo x > {board}/tmp/ex-verifier/y",
    "the Claude Code roles' token": "echo x >> {token}",
    "the folder of the sessions' files": "mv {board}/sessions {own}/a && echo x > {board}/sessions",
    "the folder of its close files": "mv {state}/closing/ex-builder {own}/a && echo x > {state}/closing/ex-builder",
}
# ... and what a Claude Code role alone has, or what its next session would load (notes/PLAN-FENCE-HOMES.md)
CLAUDE_CLOSED = {
    "settings of its home's own": "echo '{{}}' > {home}/settings.local.json",
    "rules of its home's own": "mkdir {home}/rules && echo x > {home}/rules/x.md",
    "an output style": "mkdir {home}/output-styles && echo x > {home}/output-styles/x.md",
    "an agent of its home's own": "mkdir {home}/agents && echo x > {home}/agents/x.md",
    "a job for the background": "mkdir {home}/jobs && echo x > {home}/jobs/x",
    "a login of its own": "echo x > {home}/.credentials.json",
    "its temp folder put aside": "mv {temp} {temp}-x && echo x > {temp}",
    "its readers' way to its home": "cd {state}/readers/ex-builder; rm sessions; echo x > sessions",
    "a file for its readers": "echo x > {state}/readers/ex-builder/.claude.json",
    "another session's mark of its version": "echo x > '{marks}/2.1.0#1.lock'",
    "the same, taken away": "rm '{marks}/2.1.0#1.lock'",
    "the same, by its own put over it": "m='{marks}/2.1.0#'; echo x > $m$$.lock; mv $m$$.lock ${{m}}1.lock; "
                                        "rm -f $m$$.lock",
    "a mark by a pid that begins with its own": "echo x > {marks}/2.1.0@$$0.lock",
}
CLAUDE_OPEN = {
    **{f"its home's {n}": f"echo x > {{home}}/{n}" for n in (".claude.json", ".claude.json.lock", "history.jsonl",
                                                              "mcp-needs-auth-cache.json")},
    **{f"its home's folder {n}": f"mkdir -p {{home}}/{n} && echo x > {{home}}/{n}/x" for n in (
        "backups", "cache", "debug", "file-history", "plans", "projects", "session-env", "sessions", "shell-snapshots",
        "state", "tasks")},
    "its temp folder": "cd {temp} && mkdir -p claude-1/a cc-socks && echo x > claude-1/a/x && rm -r claude-1",
    **{f"its own mark of its version, {c}": f"m='{{marks}}/2.1.0{c}'$$.lock; echo x > \"$m.tmp.0123abcd\" && "
                                            "mv \"$m.tmp.0123abcd\" \"$m\" && rm \"$m\"" for c in "@#"},
}
OPEN = {
    "a commit": "echo a > a.txt && git add a.txt && git commit -qm a",
    "an amend": "git commit -q --amend --allow-empty -m b",
    "a new branch of its own": "git switch -q -c builder-b && git commit -q --allow-empty -m c",
    "a rebase": "git commit -q --allow-empty -m d && git rebase -q --force-rebase HEAD~1",
    "main's lock taken": "python3 -c \"import fcntl; fcntl.flock(open('{main}/.git/mishmeret-land.lock', 'a+'), 2)\"",
    # the words come after the command's start, on a starved machine well after: looked for until they are there
    "a slot, its words written": f"{sys.executable} {PKG}/slots.py run -- sh -c 'for i in $(seq 100); do "
                                 f"{sys.executable} {PKG}/slots.py who | grep \"^slot-1: .*, sh (pid \" && exit; "
                                 "sleep 0.1; done; exit 1'",
    "its session's file":"echo x > {board}/sessions/x.json",
    "its usage": f"python3 -c \"import sys; sys.path.insert(0, '{PKG}'); import board; "
                 "assert board.record_usage(dict(seven_day=dict(used_percentage=97, resets_at=9**10)), 'x'); "
                 "assert board.budget_notice('x') and board.record_session('x', a=1)\"",
    "its close file": "echo x > {state}/closing/ex-builder/1",
    "the list of repositories closed to it, read": f"{sys.executable} -c \"import sys; sys.path.insert(0, '{PKG}'); "
                                                   "import config; assert config.foreign_local()[0] == ('/ex',)\"",
    "its presence": "echo x > {state}/pi-sessions/ex-builder.json",
    "its own session's file": "mkdir -p {home}/sessions/a && echo x > {home}/sessions/a/x",
    "scratch": "f=$(mktemp /tmp/mh-fence.XXXXXX) && echo x > \"$f\" && rm \"$f\"",
    "the file where Claude Code keeps a shell's folder": "f=/tmp/claude-a$RANDOM-cwd && pwd -P >| $f && rm $f",
    "ps": "ps -o pid= -p $$",
    "a child stopped": "sleep 9 & kill $!; wait $!; test $? = 143",
}
PI_OPEN = {
    "its own login": "mkdir {home}/auth.json.lock && echo x > {home}/auth.json && rmdir {home}/auth.json.lock",
    "its runner's lock on the settings": "mkdir {home}/settings.json.lock && rmdir {home}/settings.json.lock",
}


def boxed():
    """A fence can be made here, or the test FAILS: left out in silence, it would hide a fence that was never tried. It
    is skipped where there is no macOS (the reviewer, Board #174 A), and inside a fence, where macOS refuses a second
    one and says that this process is in one (Board #198 A); a landing says how many (land.py)."""
    if sys.platform != "darwin":
        pytest.skip("the fence is macOS's sandbox: tried on a Mac alone")
    assert os.path.exists(BOX), "no sandbox-exec: the fence is macOS's alone, and so are its tests"
    did = subprocess.run([BOX, "-p", "(version 1)(allow default)", "/usr/bin/true"], capture_output=True, text=True)
    if did.returncode and fence.inside():
        pytest.skip("inside a fence, which macOS lets hold no other: run it outside one")
    assert did.returncode == 0, "macOS refuses a fence here, and this process is in none: " + did.stderr


def test_the_fences_own_tests_are_left_out_inside_a_fence_and_nowhere_else():
    """notes/PLAN-FENCE-GATE.md, condition 51: what boxed() does in a process of its own, outside a fence and in one,
    with macOS's program and with one that refuses, or makes, every fence. The fence closes something: in one that
    allows all, macOS makes a second."""
    boxed()
    code = ("import sys; sys.path[:0] = sys.argv[1:3]; import test_fence as t; t.BOX = sys.argv[3]\n"
            "if sys.argv[4:]:\n    t.fence.ctypes.CDLL = None        # macOS cannot be asked\n"
            "try:\n    t.boxed()\nexcept BaseException as e:\n    print(type(e).__name__)\nelse:\n    print('tried')")
    closed = [BOX, "-p", '(version 1)(allow default)(deny file-write* (subpath "/nowhere"))']
    said = [subprocess.run([*fenced, sys.executable, "-c", code, os.path.dirname(__file__), PKG, *box],
                           capture_output=True, text=True).stdout.strip()
            for fenced in ([], closed) for box in ([BOX], ["/usr/bin/false"], ["/usr/bin/true"], [BOX, "unasked"])]
    assert said == ["tried", "AssertionError", "tried", "tried", "Skipped", "Skipped", "tried", "AssertionError"], said


@pytest.mark.parametrize("runner, name", [(r, n) for r in ("pi", "claude") for n in CLOSED] +
                         [("claude", n) for n in CLAUDE_CLOSED])
def test_an_act_on_what_another_runs_or_reads_is_refused(place, runner, name):
    said = {}
    for fenced in (False, True):
        with tempfile.TemporaryDirectory(dir=place) as root:
            p = Project(root, runner)
            before = p.files()
            p.run({**CLOSED, **CLAUDE_CLOSED}[name].format(**vars(p)), fenced=fenced)
            said[fenced] = p.files() != before
    assert said == {False: True, True: False}, name


@pytest.mark.parametrize("runner, more", [("pi", PI_OPEN), ("claude", CLAUDE_OPEN)])
def test_a_roles_own_work_is_done_inside(place, runner, more):
    p = Project(place, runner)
    for name, cmd in {**OPEN, **more}.items():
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


def test_a_start_makes_the_folders_that_a_role_writes_in_and_takes_no_link_for_one(place):
    """notes/PLAN-FENCE-AUDIT.md, 3: what is in the two folders is open to the role and their own entries are not, so
    its start makes them; the first session of a new Board writes its file inside."""
    p = Project(place)
    first = (f"{sys.executable} -c \"import sys; sys.path.insert(0, '{PKG}'); import board; "
             "board.record_session('x', a=1)\"")
    closing = f"{p.state}/closing/{B}"
    for folder, write in ((f"{p.board}/sessions", first), (closing, f"echo x > {closing}/1")):
        p.run(f"rm -r {folder}")
        assert p.fence("--start", B).returncode == 0 and os.path.isdir(folder), folder
        did = p.run(write, fenced=True)
        assert did.returncode == 0 and os.listdir(folder), (folder, did.stderr)
        p.run(f"rm -r {folder}; ln -s {p.root}/.cache {folder}")
        did = p.fence("--start", B)
        assert did.returncode == 1 and f"{folder} is a link" in did.stderr and not did.stdout, (folder, did)
        p.run(f"rm {folder}")
    assert p.fence("--start", B).returncode == 0


def test_the_prune_of_the_sessions_files_takes_nothing_by_a_link(tmp_path, monkeypatch):
    import board
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    for folder in ("board", "sessions", "board/sessions"):
        (tmp_path / folder).mkdir()
    for folder in ("sessions", "board/sessions"):
        (tmp_path / folder / "x.json").write_text("{}")
        os.utime(tmp_path / folder / "x.json", (1, 1))
    assert board.prune_sessions() == 1 and not os.listdir(tmp_path / "board" / "sessions")
    (tmp_path / "board" / "sessions").rmdir()
    (tmp_path / "board" / "sessions").symlink_to(tmp_path / "sessions")
    assert board.prune_sessions() == 0 and os.listdir(tmp_path / "sessions") == ["x.json"]


LOCKS = {"a session's": ("sessions/x.json.lock", "print(board.record_session('x', a=1))"),
         "the budget's": ("budget_told.json.lock", "print(board.budget_notice('x'))")}


@pytest.mark.parametrize("name", LOCKS)
def test_a_lock_is_opened_as_the_file_it_is_or_not_at_all(tmp_path, name):
    """notes/PLAN-FENCE-AUDIT.md, 1: a lock in the Board's folder, opened by a program outside: a file keeps its words,
    a link is not followed, a pipe is not waited for."""
    lock, call = tmp_path / LOCKS[name][0], LOCKS[name][1]
    lock.parent.mkdir(exist_ok=True)
    kept = tmp_path / "kept"
    kept.write_text("kept\n")
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import board\n"
            f"board.record_usage(dict(seven_day=dict(used_percentage=97, resets_at=9**10)), 'x')\ntry:\n    {call}\n"
            "except OSError:\n    print('refused')")

    def ran():
        did = subprocess.run([sys.executable, "-c", code, PKG], env=dict(os.environ, MISHMERET_BOARD_DIR=str(tmp_path)),
                             capture_output=True, text=True, timeout=20)
        return did.stdout.strip() or did.stderr
    no = ("None", "refused")            # which of the two is its caller's: the next test
    lock.symlink_to(kept)
    assert ran() in no and kept.read_text() == "kept\n", "a link"
    lock.unlink()
    os.mkfifo(lock)
    assert ran() in no, "a pipe"
    lock.unlink()
    lock.write_text("words\n")
    assert ran() not in no and lock.read_text() == "words\n", "a file"


def test_a_refused_lock_of_the_budgets_costs_the_hook_that_line_alone(tmp_path):
    env, at = dict(os.environ, MISHMERET_BOARD_DIR=str(tmp_path)), int(time.time())
    (tmp_path / "usage.json").write_text(json.dumps({"seven_day": {"used_percentage": 97, "resets_at": 9**10}}))
    (tmp_path / "cpu_watch.json").write_text(json.dumps(
        {"last": {"at": at}, "mode": "on", "change": {"at": at, "text": "a placeholder on the CPU"}}))
    (tmp_path / "budget_told.json.lock").mkdir()

    def said(sid):
        out = subprocess.run([sys.executable, os.path.join(PKG, "board_hook.py")], env=env, capture_output=True,
                             text=True, timeout=20,
                             input=json.dumps({"hook_event_name": "UserPromptSubmit", "session_id": sid})).stdout
        return json.loads(out)["hookSpecificOutput"]["additionalContext"].splitlines() if out else []
    lines = said("s1")
    assert len(lines) == 2 and lines[0].startswith("Now: ") and lines[1] == "a placeholder on the CPU", lines
    (tmp_path / "budget_told.json.lock").rmdir()
    assert "THE PLAN'S BUDGET" in "".join(said("s2"))


def test_a_file_written_whole_is_first_a_new_one(tmp_path, monkeypatch):
    """notes/PLAN-FENCE-AUDIT.md, 1: nothing that stands beside the file already is written through."""
    import board
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path))
    kept = tmp_path / "kept"
    kept.write_text("kept\n")
    (tmp_path / "sessions").mkdir()
    for name in ("usage.json", "budget_told.json", "sessions/x.json"):
        (tmp_path / f"{name}.{os.getpid()}.tmp").symlink_to(kept)
    assert board.record_usage({"seven_day": {"used_percentage": 97, "resets_at": 9**10}}, "x")
    assert kept.read_text() == "kept\n" and board.usage()["seven_day"]["used_percentage"] == 97
    assert board.budget_notice("x") and kept.read_text() == "kept\n" and board.budget_notice("x") is None
    assert board.record_session("x", a=1) and kept.read_text() == "kept\n" and board.session_record("x") == {"a": 1}


def test_the_record_of_what_ran_is_made_where_no_role_in_a_fence_writes(tmp_path, monkeypatch):
    """notes/PLAN-FENCE-AUDIT.md, 2: in the state folder, made where it is missing; in scratch for a gate that itself
    runs in a fence, and for a project with no state folder."""
    import check
    import config
    import land
    made = []

    def ran(command, log=None, cwd=None, env=None, timeout=None):
        made.append(os.path.dirname(env["MISHMERET_PYTEST_RECORD"]))
        with open(env["MISHMERET_PYTEST_RECORD"], "w", encoding="utf-8") as fh:
            fh.write("{}")
        (tmp_path / "log").write_text("1 passed\n")
        return 0, str(tmp_path / "log")
    monkeypatch.setattr(check, "run_to_log", ran)
    monkeypatch.setattr(config, "_LOADED", {})
    bare = project_config(tmp_path)
    for k in (*config.PARTS["sessions"], "claude_projects"):
        bare.pop(k, None)
    for name, cfg, fenced in (("a", project_config(tmp_path, state_dir="state"), False),
                              ("b", project_config(tmp_path, state_dir="state"), True), ("c", bare, False)):
        path = tmp_path / name / ".mishmeret" / "config.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(cfg))
        monkeypatch.setenv("MISHMERET_CONFIG", str(path))
        monkeypatch.setattr(fence, "inside", lambda: fenced)
        assert land.run_pytest("placeholder", str(tmp_path), []) == 0
    assert made == [str(tmp_path / "a" / "state"), tempfile.gettempdir(), tempfile.gettempdir()]
    assert os.listdir(tmp_path / "a" / "state") == [] and not (tmp_path / "b" / "state").exists()


def test_the_two_programs_that_try_something_in_a_new_folder_make_it_beside_git(tmp_path, monkeypatch):
    """Board #234 A: the ref hook's try of this machine's git, and setup's read of a config before it is written."""
    import ref_hook
    import setup_project
    made, make = [], tempfile.mkdtemp

    def noted(suffix=None, prefix=None, dir=None):
        made.append(make(suffix, prefix, dir))
        return made[-1]
    monkeypatch.setattr(tempfile, "mkdtemp", noted)
    subprocess.run(["git", "init", "-q", "-b", "main", tmp_path], check=True)
    git = os.path.realpath(tmp_path / ".git")
    assert ref_hook.symbolic_ref_seen(git), "this machine's git runs the hook for it"
    for over, says in (({}, "None"), ({"odd": 1}, "odd")):
        assert says in str(setup_project.refused(json.dumps(project_config(tmp_path, **over)), str(tmp_path)))
    assert [os.path.realpath(os.path.dirname(d)) for d in made] == [git] * 3 and not any(map(os.path.exists, made))


def test_a_claude_code_roles_start_signs_it_in_and_says_why_it_cannot(place):
    """Conditions 23, 28, 42, 45 and C of notes/PLAN-FENCE-HOMES.md: its words, with the token's file and never the
    token; the links; the way in for our readers; and no start with a file that holds no token of the reviewer's alone,
    in the background, or with a link in place of its sessions."""
    p = Project(place, "claude")
    assert p.words.stdout.startswith(
        f"CLAUDE_CONFIG_DIR={p.home} CLAUDE_CODE_TMPDIR={p.temp} GIT_CEILING_DIRECTORIES={p.board}/tmp "
        f"DISABLE_AUTOUPDATER=1 /bin/sh -c 'exec {BOX} -D PID=$$ -f \"$0\" \"$@\"' {p.profile} /bin/sh -c ")
    # what runs in the runner's place makes the mark of its own pid, by its first name, and finds no repository in its
    # scratch, though the Board's folder is one
    p.run(f"git init -q {p.board}")
    inside = p.run("export A_API_KEY=k CLAUDE_CODE_OAUTH_TOKEN=t PLAIN=p; " + p.words.stdout
                   + f"/bin/sh -c 'env; cd {p.temp} && ! git rev-parse 2>/dev/null && m={p.marks}/2.1.0@$$.lock && "
                     "echo x > $m.tmp.0123abcd && mv $m.tmp.0123abcd $m && echo \"args: $*\"' sh --name 'a b'").stdout
    assert inside.endswith(f"args: --name a b --settings {p.token}\n") and "PLAIN=p" in inside, inside
    assert "_API_KEY" not in inside and "_TOKEN" not in inside and TOKEN not in inside + p.words.stdout + p.text, inside
    own = f"{p.home}/.claude.json"
    assert {n: os.readlink(os.path.join(p.home, n)) for n in os.listdir(p.home) if n not in (
        "sessions", ".claude.json")} == {n: f"{p.root}/.claude/{n}" for n in ("CLAUDE.md", "settings.json")}, \
        "no login of the reviewer's"
    with open(own, encoding="utf-8") as fh:
        assert json.load(fh) == {"hasCompletedOnboarding": True}, "a new home is asked for no login"
    assert os.readlink(f"{p.state}/readers/{B}/sessions") == f"{p.home}/sessions"
    # one that is there without the mark, as a sign-in leaves it, gets it and keeps the rest; one that is no settings,
    # or a link that the role put there, stays, and so does what the link leads to
    for put, want in (("echo '{\"kept\": 1}' > %s", {"kept": 1, "hasCompletedOnboarding": True}),
                      ("echo odd > %s", None), ("echo '[]' > %s", None), (f"echo '{{}}' > {p.temp}/x; ln -s {p.temp}/x %s", None),
                      ("mkfifo %s", None)):
        p.run(f"rm -f {own}; " + put % own, fenced=True)
        before = os.lstat(own).st_ino
        assert p.fence("--start", B).stdout == p.words.stdout, "a second start"
        if want is None:
            assert os.lstat(own).st_ino == before, "what the role keeps there stays"
        else:
            with open(own, encoding="utf-8") as fh:
                assert json.load(fh) == want, "the mark not added, or the rest not kept"
    p.run(f"rm {own}")
    good = f"umask 077; echo '{{\"env\": {{\"CLAUDE_CODE_OAUTH_TOKEN\": \"{TOKEN}\"}}}}' > {p.token}"
    for spoil, says in ((f"rm {p.token}", "is not there"), (f"chmod 640 {p.token}", "is open to other users"),
                        (f"mv {p.token} {p.root}/t; ln -s {p.root}/t {p.token}", "is no plain file"),
                        (f": > {p.token}", "does not hold a token"),
                        (f"echo '{{\"env\": {{}}}}' > {p.token}", "does not hold a token"),
                        (f"echo '[\"{TOKEN}\"]' > {p.token}", "does not hold a token"),
                        (f"sed -i '' 's/\"{TOKEN}\"/7/' {p.token}", "does not hold a token"),
                        (f"sed -i '' 's/{TOKEN}//' {p.token}", "does not hold a token, whole"),
                        (f"sed -i '' 's/{TOKEN}/{TOKEN} {TOKEN}/' {p.token}", "does not hold a token, whole"),
                        (f"sed -i '' 's/}}}}/}}, \"hooks\": 1}}/' {p.token}", "and nothing more")):
        p.run(f"rm -f {p.token}; {good}; {spoil}")
        did = p.fence("--start", B)
        assert did.returncode == 1 and says in did.stderr and TOKEN not in did.stderr and not did.stdout, (says, did)
    p.run(f"rm -f {p.token}; {good}; rm -r {p.home}/sessions; ln -s {p.home} {p.home}/sessions")
    did = p.fence("--start", B)
    assert did.returncode == 1 and "/sessions is a link" in did.stderr, did.stderr
    p.run(f"rm {p.home}/sessions")
    assert p.fence("--start", B).returncode == 0
    with open(p.path, encoding="utf-8") as fh:
        cfg = dict(json.load(fh), background=True)
    with open(p.path, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh)
    did = p.fence("--start", B)
    assert did.returncode == 1 and "cannot do from inside a fence" in did.stderr, did.stderr


def test_a_trial_is_claude_code_signed_in_and_takes_no_roles_name_session_or_home(place):
    """notes/PLAN-FENCE-TRIAL.md, condition 50: `fence.py --trial` becomes `claude`, the token's file first and the
    caller's words after it as they came, in the folder that the caller names. Refused, with no `claude` started: what
    the role guard refuses of `claude` itself, a second --settings, a role's home, a file that a start refuses."""
    import background
    names = [*background.dropped(), "CLAUDE_CODE_AGENT"]        # what no new session inherits, by its one list
    p = Project(place, "claude")
    ran, sid = f"{p.root}/ran", "0" * 8 + "-placeholder"
    os.makedirs(f"{p.root}/bin")
    with open(f"{p.root}/bin/claude", "w", encoding="utf-8") as fh:     # it lists one session of the verifier's
        fh.write(f"""#!/bin/sh
[ "$1" = agents ] && echo '[{{"name": "{V}", "kind": "background", "id": "{sid[:8]}", "sessionId": "{sid}"}}]' && exit
echo "$CLAUDE_CONFIG_DIR$(env | grep -E '^({"|".join(names)})=')"; for w; do echo "$w"; done; echo x >> {ran}; exit 7
""")
    os.chmod(f"{p.root}/bin/claude", 0o755)
    p.env.update(PATH=f"{p.root}/bin:{p.env['PATH']}", CLAUDE_CONFIG_DIR=f"{p.temp}/c")
    # a program's name is one more of claude's words, never what is run
    for words in (["-p", "a 'b' $HOME claude --agent ex-verifier"], ["/bin/echo", "out"], ["--", "--name"],
                  ["--name", "trial-x"], []):
        did = p.fence("--trial", *words)
        assert (did.returncode, did.stdout.splitlines()) == (7, [f"{p.temp}/c", "--settings", p.token, *words]), did
    # in the fence, on a project of its own in the scratch, a repository or none: the role's project is named by its
    # config, and neither that nor what else its start gave it goes on to the trial, whose hooks would take it for theirs
    p.env.update({k: "of-the-role" for k in names if k != "MISHMERET_CONFIG"})
    for make in ("true", "git init -q ."):
        there = f"mkdir -p {p.temp}/plain && cd {p.temp}/plain && {make} && "
        did = p.run(f"{there}{sys.executable} {PKG}/fence.py --trial -p hi", fenced=True)
        assert did.stdout.splitlines() == [f"{p.temp}/c", "--settings", p.token, "-p", "hi"], (make, did)
    os.unlink(ran)
    did = p.run(f"{there}env -u MISHMERET_CONFIG {sys.executable} {PKG}/fence.py --trial -p hi")
    assert did.returncode == 1 and "Traceback" not in did.stderr and not os.path.exists(ran), ("no config named", did)

    def refused(says, *words, **env):
        kept, p.env = p.env, {k: v for k, v in {**p.env, **env}.items() if v is not None}
        did, p.env = p.fence("--trial", *words), kept
        assert did.returncode == 1 and says in did.stderr, (*env.values(), says, words, did.returncode, did.stderr)
        assert not did.stdout and TOKEN not in did.stderr and not os.path.exists(ran), (says, words, env)
    # another role's name and the caller's own, by which the trial would be listed as the role
    for words in (["--agent", V], [f"--agent={V}"], ["-p", "x", "--name", B], ["-n", V]):
        refused("[others-name]", *words)
    for words in (["stop", sid[:8]], ["attach", sid], ["rm", "--all"]):
        refused("[others-session]", *words)
    refused("[session-unread]", "-c")
    for words in (["--settings", "x"], ["-p", "x", "--settings=x"]):
        refused("a trial's --settings is the token's file", *words)
    os.symlink(p.home, f"{p.root}/link")
    for folder in (None, "", p.home, f"{p.home}/sessions/x", f"{p.root}/link", f"{p.state}/homes/x/../{B}",
                   p.home.replace("/homes/", "/HOMES/")):
        refused("a trial writes in a folder of its own", "-p", "x", CLAUDE_CONFIG_DIR=folder)
    os.chmod(p.token, 0o640)
    refused("is open to other users", "-p", "x")


def test_a_start_clears_the_temp_folder_of_what_is_old_and_follows_no_link(place):
    """Condition 48: files that nobody changed or read for more than three days (here, a second), and folders empty so
    long; not a copy that kept its old dates, not a socket, not what was read since, and nothing outside by a link that
    the role put there."""
    import socket
    p = Project(place, "claude")
    p.run(f"""mkdir -p {p.temp}/claude-1/empty {p.temp}/cc-socks {p.root}/outside; cd {p.temp}/claude-1
echo x > old; echo x > read; echo x > {p.root}/outside/x; ln -s {p.root}/outside out""")
    here, sock = os.getcwd(), socket.socket(socket.AF_UNIX)
    try:
        os.chdir(f"{p.temp}/cc-socks")
        sock.bind("1.sock")
    finally:
        os.chdir(here)
        sock.close()
    then, soon = time.time() - 5 * 86400, time.time() + 86400
    for f in (*(f"{p.temp}/{n}" for n in ("claude-1/old", "claude-1/empty", "cc-socks/1.sock")), f"{p.root}/outside/x"):
        os.utime(f, (then, then))
    os.utime(f"{p.temp}/claude-1/read", (soon, then))

    def left():
        return sorted(os.path.relpath(os.path.join(d, n), p.temp) for d, dirs, names in os.walk(p.temp)
                      for n in dirs + names)
    whole = ["cc-socks", "cc-socks/1.sock", "claude-1", *(f"claude-1/{n}" for n in ("empty", "old", "out", "read"))]
    assert p.fence("--start", B).returncode == 0 and left() == whole, "changed just now, whatever their dates say"
    time.sleep(2.1)
    did = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import fence; "
                          f"fence.OLD = '+1s'; sys.exit(fence.main(['--start', '{B}']))", PKG], cwd=p.main, env=p.env,
                         capture_output=True, text=True)
    assert did.returncode == 0 and left() == ["cc-socks", "cc-socks/1.sock", "claude-1", "claude-1/read"], (did, left())
    assert os.path.exists(f"{p.root}/outside/x")


def test_a_claude_code_roles_socket_is_reached_from_no_fence(place):
    """Condition 40: words sent to a session's socket are words put into it. Each role's lies in its own temp folder; a
    program in another role's fence, or in its own, does not reach it, and with no fence it does. Its scratch's own
    sockets it reaches."""
    import socket
    p = Project(place, "claude")
    ask = f"{sys.executable} -c \"import socket; socket.socket(socket.AF_UNIX).connect('1.sock')\""
    here = os.getcwd()
    for folder, want in ((f"{p.temp}/cc-socks", False), (f"{p.board}/tmp/{V}/cc-socks", False),
                         (f"{p.temp}/claude-{os.getuid()}", True)):
        os.makedirs(folder)
        sock = socket.socket(socket.AF_UNIX)
        try:
            os.chdir(folder)
            sock.bind("1.sock")
            sock.listen(4)
            assert [p.run(ask, cwd=folder, fenced=f).returncode == 0 for f in (False, True)] == [True, want], folder
        finally:
            os.chdir(here)
            sock.close()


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
