"""The hand (notes/PLAN-FENCE.md, piece 1): one process outside every session writes the Board, asked by a door of each
role's own. A placeholder project, a hand in a process of its own, and an empty environment for each session."""
import ast
import fcntl
import json
import os
import plistlib
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time

import pytest

from conftest import PKG, project_config
from test_fence import place  # noqa: F401 (a fixture)

BOARD, HAND = os.path.join(PKG, "board.py"), os.path.join(PKG, "hand.py")
A, B, V = "ex-architect", "ex-builder", "ex-verifier"
SHA = "a" * 40


class Hand:
    """A placeholder project and its hand: `ask` a door as any program can, `cli` a session's board.py."""

    def __init__(self, root, at="config.json"):
        cfg = project_config(root)
        cfg.update(state_dir=os.path.join(root, "s"), fence={"hand": [A, B, V]})
        cfg["land"]["verdict"], cfg["guard"]["main"] = True, "main"
        self.root, self.path = root, os.path.join(root, at)
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as fh:
            json.dump(cfg, fh)
        self.env = {"PATH": os.environ["PATH"], "HOME": root, "MISHMERET_CONFIG": self.path,
                    "MISHMERET_TEST_SLOTS": f"{root}/slots"}
        self.record = os.path.join(root, "board", "board.jsonl")
        self.proc = None

    def start(self):
        self.proc = subprocess.Popen([sys.executable, HAND], cwd="/", env=self.env, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE, text=True)
        # its first line of its own: a caller that waited for its door may be written of before it (#2269)
        said = next((line for line in iter(self.proc.stdout.readline, "") if line.startswith("hand: ")), "")
        assert said == "hand: 3 doors open\n", said or self.proc.stderr.read()
        return self

    def stop(self):
        if self.proc:
            self.proc.kill()
            self.proc.communicate()
            self.proc = None

    def door(self, role):
        return os.path.join(self.root, "s", "doors", role + ".sock")

    def raw(self, role, line):
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
            s.settimeout(20)
            s.connect(self.door(role))
            s.sendall(line)
            return json.loads(s.makefile("rb").readline())

    def ask(self, door, what, /, **given):
        return self.raw(door,(json.dumps({"do": what, "with": given}) + "\n").encode())

    def cli(self, role, *args, **env):
        return subprocess.run([sys.executable, BOARD, *args], cwd=self.root, capture_output=True, text=True, timeout=60,
                              env=dict(self.env, MISHMERET_DOOR=self.door(role), **env))

    def rows(self):
        if not os.path.exists(self.record):
            return []
        with open(self.record, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh]


@pytest.fixture
def hand():
    with tempfile.TemporaryDirectory(dir="/tmp", prefix="mh-") as root:     # short: a socket's path holds 103 bytes
        h = Hand(os.path.realpath(root))
        try:
            yield h.start()
        finally:
            h.stop()


def test_every_function_that_appends_is_on_the_list_or_named_with_its_reason():
    """Condition 13, from the class: a new function of board.py that appends to the record is placed, or this fails."""
    import board
    with open(BOARD, encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    appends = {f.name for f in tree.body if isinstance(f, ast.FunctionDef) and f.name != "_append" and any(
        isinstance(n, ast.Call) and getattr(n.func, "id", "") == "_append" for n in ast.walk(f))}
    assert appends == set(board.BY_DOOR) | set(board.OUTSIDE) and not set(board.BY_DOOR) & set(board.OUTSIDE)
    assert all(hasattr(getattr(board, n), "__wrapped__") for n in board.BY_DOOR), "each by the one way in"
    assert all(board.OUTSIDE.values())


def test_a_role_writes_as_itself_alone_and_only_what_is_on_the_list(hand):
    """Conditions 12-14: who asks is the door's role. Each refusal beside the same request rightly made."""
    said = hand.ask(A, "send", to=B, text="placeholder")
    assert said["row"]["role"] == A and said["row"]["msg"] == 1, said
    refused = {
        "another's name": hand.ask(B, "send", role=V, to=A, text="placeholder"),
        "another's session": hand.ask(B, "landed", summary="placeholder", address=V + "-2"),
        "a verdict by another": hand.ask(B, "send", to=A, text="placeholder", verdict="READY TO LAND", head=SHA),
        "the watch's row": hand.ask(B, "ring_event", role=A, session="s", what="message #1"),
        "the reviewer's": hand.ask(B, "defer", item_id=1),
        "an inner function": hand.ask(B, "_append", make="x"),
        "a field it has not": hand.ask(B, "send", to=A, text="placeholder", loud=True),
        "a row's own field": hand.ask(B, "session_event", event="start", type="message"),
        "an object": hand.ask(B, "session_event", event="end", said={"a": 1}),
        "a list for a finish's session": hand.ask(B, "landed", summary="placeholder", session=["s"]),
        "a number for a session": hand.ask(B, "session_event", event="start", session=1),
        "a list for a rule": hand.ask(B, "refusal_event", rule=["pin"]),
        "no request": hand.raw(B, b"[]\n"),
        "no JSON": hand.raw(B, b"placeholder\n"),
        "too deep": hand.raw(B, b"[" * 200000 + b"\n"),
        "too long": hand.raw(B, b'"' + b"x" * (1 << 20) + b'"\n'),
    }
    assert all(set(r) >= {"no"} for r in refused.values()), refused
    assert "takes nothing as 'ex-verifier'" in refused["another's name"]["no"]
    assert "ex-verifier's word" in refused["a verdict by another"]["no"]
    assert "take main" in refused["a field it has not"]["no"] and "at most" in refused["too long"]["no"]
    assert all("no request" in refused[k]["no"] for k in ("the watch's row", "the reviewer's", "an inner function"))
    assert len(hand.rows()) == 1, "nothing refused was written"
    assert hand.ask(V, "send", to=B, text="placeholder", verdict="READY TO LAND", head=SHA)["row"]["verdict"] == \
        "READY TO LAND"
    assert hand.ask(B, "set_status", now="x", address=B + "-2")["row"]["address"] == B + "-2"
    assert hand.ask(B, "session_event", event="start", session="s", source="startup")["row"]["type"] == "session"


def test_boards_own_commands_go_through_the_door_and_read_as_before(hand):
    """Conditions 15, 16 and 19: the commands' words and results are the same; what only the caller knows (its session,
    an image's full path) is sent; an answer relayed and a withdrawal carry their role."""
    pic = os.path.join(hand.root, "one.png")
    open(pic, "w").close()
    out = [hand.cli(A, "ask", "--role", A, "--title", "t", "--option", "A=yes", "--option", "B=no",
                    "--image", "A=one.png", "--image", "one.png"),
           hand.cli(B, "hold", "--role", B, "--why", "placeholder", CLAUDE_CODE_SESSION_ID="sid-1"),
           hand.cli(B, "release", "--role", B, CLAUDE_CODE_SESSION_ID="sid-1"),
           hand.cli(B, "answer", "1", "--answer", "A"), hand.cli(B, "answer", "1", "--answer", "B"),
           hand.cli(A, "withdraw", "1", "--why", "placeholder")]
    assert [r.returncode for r in out] == [0, 0, 0, 0, 2, 0], [(r.stdout, r.stderr) for r in out]
    assert out[0].stdout.startswith("#1 on the Board") and "a new answer is a change (--change)" in out[4].stderr
    asked, held, freed, answered, withdrawn = hand.rows()
    assert asked["images"] == [pic, pic] and asked["image_options"] == ["A", None], asked
    assert held["session"] == "sid-1" and freed["type"] == "release" and "gone" not in freed, (held, freed)
    assert answered["via"] == B and withdrawn["by"] == A
    # an old text sent as new is refused by the hand too (Board #202 A)
    send = "send", "--role", A, "--to", B, "--text", "placeholder"
    assert hand.cli(A, *send).returncode == 0
    again = hand.cli(A, *send)
    assert again.returncode == 2 and "this is message #1 of " in again.stderr and len(hand.rows()) == 6, again.stderr


def test_a_door_is_the_door_of_its_own_record_alone(hand):
    """M2 of #2248: a command that names a scratch Board, or another project's config, writes there, door or none."""
    scratch, other = (os.path.join(hand.root, n) for n in ("scratch", "other"))
    for at, env in ((scratch, {"MISHMERET_BOARD_DIR": scratch}), (os.path.join(other, "board"), {
            "MISHMERET_CONFIG": Hand(other).path})):
        did = hand.cli(B, "status", "--role", B, "--now", "a probe", **env)
        assert did.returncode == 0, did.stderr
        with open(os.path.join(at, "board.jsonl"), encoding="utf-8") as fh:
            assert "a probe" in fh.read()
    assert hand.rows() == []
    assert hand.cli(B, "status", "--role", B, "--now", "true").returncode == 0 and len(hand.rows()) == 1


def test_a_hand_that_is_down_is_said_and_a_counted_row_never_waited_for(hand):
    """Condition 17 and the verifier's LOW 1 on the plan: a command tries for some seconds, then says that nothing was
    written, and is written when the hand comes back meanwhile; a refusal's row is not waited for."""
    hand.stop()
    code = ("import sys, time; sys.path.insert(0, sys.argv[1]); import board; t = time.monotonic()\n"
            "try: board.refusal_event('ex-builder', 'pin', 's')\n"
            "except ValueError as e: print(time.monotonic() - t < 1, e)")
    quick = subprocess.run([sys.executable, "-c", code, PKG], cwd=hand.root, capture_output=True, text=True,
                           env=dict(hand.env, MISHMERET_DOOR=hand.door(B)), timeout=60)
    assert quick.stdout.startswith("True the hand"), quick
    started = time.monotonic()
    down = hand.cli(B, "status", "--role", B, "--now", "one")
    assert down.returncode == 2 and "nothing was written" in down.stderr and 4 < time.monotonic() - started < 20, down
    late = subprocess.Popen([sys.executable, BOARD, "status", "--role", B, "--now", "two"], cwd=hand.root,
                            env=dict(hand.env, MISHMERET_DOOR=hand.door(B)), stdout=subprocess.PIPE, text=True)
    time.sleep(1)
    hand.start()
    assert late.wait(timeout=30) == 0
    late.stdout.close()
    assert [r["now"] for r in hand.rows()] == ["two"]


def test_a_request_that_was_sent_is_never_sent_again(hand):
    """Condition 17: a door that takes the request and says nothing back."""
    hand.stop()
    os.unlink(hand.door(B))
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as mute:
        mute.bind(hand.door(B))
        mute.listen(4)
        p = subprocess.Popen([sys.executable, BOARD, "status", "--role", B, "--now", "one"], cwd=hand.root, text=True,
                             env=dict(hand.env, MISHMERET_DOOR=hand.door(B)), stderr=subprocess.PIPE)
        caller, _ = mute.accept()
        assert b'"do": "set_status"' in caller.recv(4096)
        caller.close()
        said = p.communicate(timeout=30)[1]
        mute.settimeout(0.5)
        with pytest.raises(TimeoutError):
            mute.accept()
    assert p.returncode == 2 and "it may have been written" in said, said


def test_a_starts_row_waits_less_than_its_hooks_limit(tmp_path, monkeypatch):
    """LOW 3 of #2248: a hand that took the row and said nothing cost a compacted session its brief - its hook is ended
    at 10 seconds, and the row waited 30."""
    import board
    assert board.DOOR_TRY + board.SOONER["session_event"] < 10
    monkeypatch.setitem(board.SOONER, "session_event", 0.2)
    with tempfile.TemporaryDirectory(dir="/tmp", prefix="mh-") as at, \
            socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as mute:
        mute.bind(os.path.join(at, "d.sock"))
        mute.listen(1)
        began = time.monotonic()
        with pytest.raises(ValueError, match="gave no reply"):
            board._ask_hand(os.path.join(at, "d.sock"), "session_event", {}, reply=5)
        assert time.monotonic() - began < 3


def test_doors_and_direct_writes_at_once_lose_no_row_and_repeat_no_number(hand):
    """Condition 6's order of moving over: some roles by their doors, others and the page writing directly. A caller
    that connects and says nothing holds no one up."""
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import board\n"
            "for n in range(15): board.send(sys.argv[2], 'ex-operator', f'placeholder {n}')")
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as silent:
        silent.connect(hand.door(A))
        runs = [subprocess.Popen([sys.executable, "-c", code, PKG, role], cwd=hand.root, stderr=subprocess.PIPE,
                                 env=dict(hand.env, **door)) for role, door in (
            *((r, {"MISHMERET_DOOR": hand.door(r)}) for r in (A, B, V)), ("ex-ui-steward", {}), (B, {}))]
        assert [(r.communicate(timeout=60)[1], r.returncode) for r in runs] == [(b"", 0)] * 5
    assert sorted(r["msg"] for r in hand.rows()) == list(range(1, 76))


LANES = '''"""A stand-in lane check: ex-builder's lane is lib/ and notes/; a plan's first section is the case; a file under
lib/ named for a test takes the reviewer's words for the tests."""
import os, subprocess, sys
a = sys.argv[1:]
of = lambda flag: a[a.index(flag) + 1] if flag in a else None
names = subprocess.run(["git", "diff", "--name-only", of("--range")], capture_output=True, text=True).stdout.split()
bad = [n for n in names if not n.startswith(("lib/", "notes/")) and not of("--because")]
bad += [n for n in names if n.startswith("lib/test") and not os.environ.get("MISHMERET_BECAUSE_TESTS")]
bad += [n for n in names if "--doc-only" in a and not n.endswith(".md")]
bad += [] if not of("--plan") or "## The case" in open(of("--plan")).read() else ["the plan"]
if os.path.exists("s/meanwhile"):           # what goes on beside the landing while it is judged
    subprocess.run(["/bin/sh", "s/meanwhile"], check=True)
print("LANES", bad, of("--plan"))
sys.exit(bool(bad))
'''


@pytest.fixture
def repo(hand):
    """The hand's project as a repository: main, and `work`, ex-builder's branch, in a worktree of its own."""
    hand.stop()
    top = os.path.join(hand.root, "main")
    h = Hand(top, ".mishmeret/config.json")
    h.env.update({f"GIT_{who}_{k}": v for who in ("AUTHOR", "COMMITTER")
                  for k, v in (("NAME", "placeholder"), ("EMAIL", "placeholder@example.org"))}, HOME=hand.root)
    h.tree = os.path.join(hand.root, "tree")

    def git(*args, at=None):
        return subprocess.run(["git", "-C", at or h.tree, *args], check=True, capture_output=True, text=True,
                              env=h.env).stdout.strip()

    def commit(name, text, message="placeholder", at=None):
        path = os.path.join(at or h.tree, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        git("add", name, at=at)
        git("commit", "-q", "-m", message, at=at)
        return git("rev-parse", "HEAD", at=at)
    h.git, h.commit = git, commit
    git("init", "-q", "-b", "main", at=top)
    commit(".gitignore", "s/\nboard/\n.mishmeret/\n", at=top)
    commit("tools/lanes.py", LANES, at=top)
    commit("lib/a.py", "one = 1\n" * 9, at=top)
    git("worktree", "add", "-q", "-b", "work", h.tree, at=top)
    h.main = lambda: git("rev-parse", "main", at=top)
    h.land = lambda door=B, **given: h.ask(door, "land", **{"branch": "work", "sha": git("rev-parse", "work"),
                                                            "kind": "code", "plan": "notes/PLAN.md", **given})
    h.verdict = lambda sha, word="READY TO LAND": h.ask(V, "send", to=B, text="placeholder", verdict=word, head=sha)
    try:
        yield h.start()
    finally:
        h.stop()


def test_a_landing_is_made_when_each_question_has_its_answer(repo):
    """Item 4: the verdict's head, rebased onto a main that moved, a document after it; main and its files move, and a
    landing of notes needs no verdict."""
    repo.commit("notes/PLAN.md", "# A plan\n\n## The case\n")
    checked = repo.commit("lib/a.py", "one = 1\n" * 8 + "two = 2\n")
    assert "row" in repo.verdict(checked)
    repo.commit("lib/b.py", "other = 1\n", at=repo.root)
    repo.git("rebase", "-q", "main")
    head = repo.commit("notes/LOG.md", "after the verdict\n")
    old = repo.main()
    assert repo.land()["row"] == {"landed": [old, head]} and repo.main() == head
    assert os.path.exists(os.path.join(repo.root, "notes", "LOG.md")), "the main clone's files too"
    head = repo.commit("notes/LOG.md", "a note\n")
    assert "row" in repo.land(kind="notes", plan=None) and repo.main() == head


def test_a_landing_that_no_one_waits_for_any_more_is_not_made(repo):
    """NOTE 1 of #2248: land.py gave up while main's lock was held, and released its hold; main moved after, no gate on
    it."""
    import land
    old, head = repo.main(), repo.commit("notes/LOG.md", "a note\n")
    ask = json.dumps({"do": "land", "with": {"branch": "work", "sha": head, "kind": "notes"}}).encode() + b"\n"
    with open(os.path.join(repo.root, ".git", land.LOCK), "a+", encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as caller:
            caller.connect(repo.door(B))
            caller.sendall(ask)
            time.sleep(0.5)
    line = next(ln for ln in iter(repo.proc.stdout.readline, "") if "asked land" in ln)
    assert "stopped waiting" in line and repo.main() == old, line
    assert "row" in repo.land(kind="notes", plan=None) and repo.main() == head


def test_each_question_of_a_landing_refuses_alone(repo):
    """Item 4: main does not move for any of these, each one thing away from the landing at the end."""
    repo.commit("notes/PLAN.md", "# A plan\n\n## The case\n")
    repo.commit("notes/NONE.md", "# A plan\n\n## Design\n")
    head = repo.commit("lib/a.py", "one = 1\n" * 8 + "two = 2\n")
    old, no = repo.main(), {}
    no["no verdict"] = repo.land()
    repo.verdict(head, "NOT YET")
    no["not yet"] = repo.land()
    repo.verdict(head)
    repo.verdict(head, "NOT YET")
    no["taken back"] = repo.land()
    repo.verdict(head)
    no["another role's branch"] = repo.land(door=A)
    no["no plan"] = repo.land(plan=None)
    no["a plan that is not there"] = repo.land(plan="notes/OTHER.md")
    no["a plan with no case"] = repo.land(plan="notes/NONE.md")
    no["another sha"] = repo.land(sha=repo.git("rev-parse", "HEAD~1"))
    no["main itself"] = repo.land(branch="main", sha=old)
    no["code as notes"] = repo.land(kind="notes")
    no["no kind"] = repo.land(kind="other")
    code = repo.commit("lib/a.py", "one = 1\n" * 8 + "two = 3\n")
    no["code after the verdict"] = repo.land()
    repo.git("reset", "-q", "--hard", head)
    repo.ask(A, "hold", why="placeholder", session=["s-1", None, None])
    no["main held"] = repo.land()
    repo.ask(A, "release", session=["s-1", None, None])
    moved = repo.commit("lib/c.py", "other = 1\n", at=repo.root)
    no["main moved"] = repo.land()
    repo.git("reset", "-q", "--hard", old, at=repo.root)
    repo.git("switch", "-q", "-c", "aside", at=repo.root)
    repo.commit("lib/d.py", "aside = 1\n", at=repo.root)
    no["another branch checked out"] = repo.land(branch="work")
    repo.git("switch", "-q", "main", at=repo.root)
    assert all("no" in r for r in no.values()), no
    for name, words in (("no verdict", "no READY TO LAND"), ("not yet", "no READY TO LAND"),
                        ("taken back", "no READY TO LAND"), ("another role's branch", "to ex-architect covers"),
                        ("no plan", "names its plan"), ("a plan with no case", "['the plan']"),
                        ("another sha", "no branch 'work' is at"), ("main itself", "no branch 'main' is at"),
                        ("code as notes", "['lib/a.py']"), ("no kind", "not 'other'"),
                        ("code after the verdict", f"covers {code[:8]}"), ("main held", "main is held by ex-architect"),
                        ("main moved", f"at {moved[:8]}"), ("another branch checked out", "has aside checked out")):
        assert words in no[name]["no"], (name, no[name])
    # its copy of the plan is made where no role in a fence writes (notes/PLAN-FENCE-AUDIT.md, 2)
    assert f"['the plan'] {repo.root}/s/" in no["a plan with no case"]["no"], no["a plan with no case"]
    assert repo.main() == old, "and not one of them moved it"
    assert "row" in repo.land() and repo.main() == head


def test_a_merge_that_git_refuses_is_not_told_as_landed(repo):
    """The full audit's 7m-1 (notes/PLAN-BLOCKING-TESTS.md): main's tree holds an unsaved edit of a file the landing
    changes, so git refuses the merge; the hand says so and never "landed", main and the edit as they were."""
    head = repo.commit("notes/LOG.md", "a note\n")
    assert "row" in repo.land(kind="notes", plan=None) and repo.main() == head
    repo.commit("notes/LOG.md", "another note\n")
    edited = os.path.join(repo.root, "notes", "LOG.md")
    with open(edited, "w", encoding="utf-8") as fh:
        fh.write("an edit not committed\n")
    answer = repo.land(kind="notes", plan=None)
    assert "git merge --ff-only refused" in answer.get("no", "") and repo.main() == head, answer
    with open(edited, encoding="utf-8") as fh:
        assert fh.read() == "an edit not committed\n"


def test_an_object_that_git_does_not_find_sound_is_neither_landed_nor_pinned(repo):
    """notes/PLAN-FENCE-AUDIT.md, 4: a file of the landing whose bytes are not those that its name was made from - all
    the time, until the lane check has run, or only since then. Main does not move, and it lands once the bytes are
    right, beside a file in refs/ that is no ref and another worktree's branch at a commit that is not there."""
    head, old = repo.commit("notes/LOG.md", "a note\n"), repo.main()
    blob, other = (os.path.join(repo.root, ".git", "objects", sha[:2], sha[2:]) for sha in (
        repo.git("rev-parse", name) for name in (f"{head}:notes/LOG.md", "main:lib/a.py")))
    good, bad, meanwhile = (os.path.join(repo.root, "s", n) for n in ("good", "bad", "meanwhile"))
    shutil.copy(blob, good)
    shutil.copy(other, bad)

    def put(which):
        shutil.copy(which, blob + ".new")
        os.replace(blob + ".new", blob)
    for first, then in ((bad, bad), (bad, good), (good, bad)):
        put(first)
        with open(meanwhile, "w", encoding="utf-8") as fh:
            fh.write(f"cp {then} {blob}.new && mv -f {blob}.new {blob}\n")
        said = repo.land(kind="notes", plan=None)
        assert "git fsck" in said.get("no", "") and repo.main() == old, (first, then, said)
    os.unlink(meanwhile)
    put(good)
    repo.git("worktree", "add", "-q", "-b", "gone", os.path.join(repo.root, "s", "gone"), at=repo.root)
    for name, text in (("refs/.DS_Store", "no ref"), ("refs/heads/gone", "d" * 40 + "\n")):
        with open(os.path.join(repo.root, ".git", name), "w", encoding="utf-8") as fh:
            fh.write(text)
    said = repo.land(kind="notes", plan=None)
    assert "row" in said and repo.main() == head, said
    pins = os.path.join(repo.root, ".pins")
    os.makedirs(pins)
    put(bad)
    assert "git fsck" in repo.ask(B, "pin", sha=head).get("no", "") and os.listdir(pins) == []
    put(good)
    assert repo.ask(B, "pin", sha=head)["row"] == {"pinned": head}


def test_git_is_asked_of_the_objects_once_more_and_waited_for_so_long_and_no_longer(repo, monkeypatch, tmp_path):
    """#3098: a git that gives no answer is a refusal, and the next request is served; one that finds a fault while a
    pack is put in another's place is asked again; an object that is not there is a fault as one with other bytes is."""
    import hand as hand_py
    import land  # noqa: F401  (by the suite's own config: loaded first by this one's, it kept its verdict rule, #3152)
    repo.stop()
    monkeypatch.setenv("MISHMERET_CONFIG", repo.path)
    head, real, once = repo.commit("notes/LOG.md", "a note\n"), shutil.which("git"), tmp_path / "once"
    repo.git("branch", "done", "main", at=repo.root)
    stand_in = tmp_path / "bin" / "git"
    stand_in.parent.mkdir()
    stand_in.write_text(f"#!/bin/sh\ncase \" $* \" in *' fsck '*) rm '{once}' 2>/dev/null && exit 2 ;; esac\n"
                        f"exec '{real}' \"$@\"\n")
    stand_in.chmod(0o755)
    monkeypatch.setenv("PATH", f"{stand_in.parent}:{os.environ['PATH']}")
    once.touch()
    hand_py._sound(repo.root, head)
    assert not once.exists(), "it was asked twice"
    silent = os.path.join(repo.root, ".git", "objects", "00", "0" * 38)
    os.makedirs(os.path.dirname(silent), exist_ok=True)
    os.mkfifo(silent)

    def let_go():               # a hand that waits for ever ends here, with other words
        fd = os.open(silent, os.O_RDWR)
        os.unlink(silent)
        time.sleep(1)
        os.close(fd)
    late = threading.Timer(20, let_go)
    late.start()
    monkeypatch.setattr(hand_py, "FSCK", 1)
    ends = socket.socketpair()              # a caller who waits for the landing
    monkeypatch.setattr(hand_py.CALLER, "end", ends[0], raising=False)
    try:
        with pytest.raises(ValueError, match="gave no answer in 1 s"):
            hand_py.run(B, {"do": "land", "with": {"branch": "work", "sha": head, "kind": "notes"}})
        assert hand_py.run(B, {"do": "drop", "with": {"branch": "done"}})["dropped"] == "done"
    finally:
        late.cancel()
        for end in ends:
            end.close()
    os.unlink(silent)
    monkeypatch.setattr(hand_py, "FSCK", 80)
    blob = repo.git("rev-parse", f"{head}:notes/LOG.md")
    os.unlink(os.path.join(repo.root, ".git", "objects", blob[:2], blob[2:]))
    with pytest.raises(ValueError, match=r"unsound \(exit 2\)"):
        hand_py._sound(repo.root, head)


def test_a_door_that_is_no_roles_is_given_nothing(tmp_path, monkeypatch):
    """notes/PLAN-FENCE-AUDIT.md, 5: `--check` opens such a door, and asks there for what the hand never does."""
    import board
    import hand as hand_py
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path))
    board.ask(A, "t", options=["A=yes", "B=no"])
    for what, given in (("answer", {"item_id": 1, "text": "A"}), *((n, {}) for n in (*board.BY_DOOR, *hand_py.OWN))):
        with pytest.raises(ValueError, match="no role's"):
            hand_py.run("", {"do": what, "with": given})
    with pytest.raises(ValueError, match="no request 'check'"):
        hand_py.run("", {"do": "check", "with": {}})
    assert not board.items()[1].get("answer")


def test_a_verdict_taken_back_under_another_sha_does_not_land(repo):
    """Board #180 A: of the verifier's words on one change the newest counts, whatever sha each names - the same change
    committed again, or a document after it; a NOT YET on other code does not count."""
    repo.commit("notes/PLAN.md", "# A plan\n\n## The case\n")
    first = repo.commit("lib/a.py", "one = 1\n" * 8 + "two = 2\n")
    repo.verdict(first)
    repo.git("commit", "-q", "--amend", "-m", "placeholder: the same change, a new sha")
    again = repo.git("rev-parse", "HEAD")
    noted, old = repo.commit("notes/LOG.md", "a note\n"), repo.main()
    assert first != again
    for taken in (again, noted):
        repo.verdict(taken, "NOT YET")
        assert f"is NOT YET, on {taken[:8]}" in repo.land()["no"] and repo.main() == old
        repo.verdict(first)
    other = repo.commit("lib/a.py", "one = 1\n" * 8 + "two = 3\n")
    repo.verdict(other, "NOT YET")
    repo.git("reset", "-q", "--hard", noted)
    assert "row" in repo.land() and repo.main() == noted


def test_the_reviewers_word_is_an_answer_on_the_page(repo):
    """Item 4e: `because` names an answered item and its answer. One not answered, answered otherwise, or relayed by a
    role is refused; so is a commit outside the lane that does not carry the words. It stands for no verdict."""
    repo.commit("notes/PLAN.md", "# A plan\n\n## The case\n")
    head = repo.commit("tools/other.py", "x = 1\n", "placeholder\n\nThe reviewer's words: Board #1 A")
    repo.ask(A, "ask", title="t", options=["A=yes", "B=no"])
    no = {"not answered": repo.land(because="Board #1 A")}
    repo.ask(B, "answer", item_id=1, text="A")
    no["relayed"] = repo.land(because="Board #1 A")
    page = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import board; "
                           "board.answer(1, 'A', change=True)", PKG], env=repo.env, capture_output=True, text=True)
    assert page.returncode == 0, page.stderr
    no["another answer"] = repo.land(because="Board #1 B")
    no["words alone"] = repo.land(because="yes, go ahead")
    no["no verdict"] = repo.land(because="Board #1 A")
    repo.verdict(head)
    no["outside the lane"] = repo.land()
    bare = repo.commit("tools/more.py", "x = 1\n")
    repo.verdict(bare)
    no["a commit without them"] = repo.land(because="Board #1 A")
    repo.git("reset", "-q", "--hard", head)
    assert all("no" in r for r in no.values()), no
    unanswered = ("not answered", "relayed", "another answer", "words alone")
    assert all("names no answer" in no[k]["no"] for k in unanswered), no
    assert "no READY TO LAND" in no["no verdict"]["no"] and "tools/other.py" in no["outside the lane"]["no"]
    assert f"without the words 'Board #1 A': {bare[:8]}" in no["a commit without them"]["no"]
    assert "row" in repo.land(because="Board #1 A") and repo.main() == head
    # a word for the tests is asked the same, and is a word of its own (Board #197 A)
    tested = repo.commit("lib/test_a.py", "x = 1\n", "placeholder\n\nThe reviewer's words on the tests: Board #1 A")
    repo.verdict(tested)
    for given, says in (({}, "lib/test_a.py"), ({"because": "Board #1 A"}, f"words 'Board #1 A': {tested[:8]}"),
                        ({"because_tests": "Board #1 B"}, "'Board #1 B' names no answer")):
        assert says in repo.land(**given)["no"], given
    assert "row" in repo.land(because_tests="Board #1 A") and repo.main() == tested
    bare = repo.commit("lib/test_b.py", "x = 1\n")
    repo.verdict(bare)
    assert f"without the words 'Board #1 A': {bare[:8]}" in repo.land(because_tests="Board #1 A")["no"]
    # nor does it stand for the reviewer's answer to the verifier's own code (mishmeret-verifier's #2702, m3)
    assert "names the reviewer's answer" in repo.land(door=V, plan=None, because_tests="Board #1 A")["no"]


def test_the_verifiers_own_code_takes_the_reviewers_answer(repo):
    head = repo.commit("lib/a.py", "one = 2\n")
    assert "names the reviewer's answer" in repo.land(door=V, plan=None)["no"] and repo.main() != head


def _aged(repo, *shas):
    """These pins, made long enough ago for the prune."""
    for sha in shas:
        made = os.path.join(repo.root, ".pins", sha, ".git")
        os.utime(made, (time.time() - 30 * 86400,) * 2)


def test_a_pin_is_a_commit_of_main_and_the_prune_keeps_what_is_named_running_or_new(repo):
    """Item 5: a landing of code pins its head where the project keeps pins; prune takes an old pin that no config names
    and leaves each other one; a config that cannot be read stops it whole."""
    shas = [repo.commit("lib/a.py", f"one = {n}\n", at=repo.root) for n in range(6)]
    assert "keeps no pins" in repo.ask(B, "pin", sha=shas[0])["no"]
    os.makedirs(os.path.join(repo.root, ".pins"))
    assert all("row" in repo.ask(B, "pin", sha=s) for s in shas)
    assert "row" in repo.ask(B, "pin", sha=shas[0]), "a pin that is there is no fault"
    aside = repo.commit("lib/x.py", "x = 1\n")
    assert all("a commit on main" in repo.ask(B, "pin", sha=s)["no"] for s in (aside, "main", shas[0][:9], 7))
    old, new, ours, theirs, runs, dirty = shas
    _aged(repo, old, ours, theirs, runs, dirty)
    beside = os.path.join(os.path.dirname(repo.root), "beside", ".mishmeret")
    os.makedirs(beside)
    far = os.path.join(os.path.dirname(repo.root), "far", "tree")       # a worktree that is no folder beside main's
    repo.git("worktree", "add", "-q", "-b", "far", far, at=repo.root)
    for path, sha in ((os.path.join(far, ".mishmeret"), ours), (beside, theirs)):
        os.makedirs(path, exist_ok=True)
        with open(os.path.join(path, "config.json"), "w", encoding="utf-8") as fh:
            json.dump({"mishmeret_commit": sha}, fh)
    with open(os.path.join(repo.root, ".pins", dirty, "mine.txt"), "w", encoding="utf-8") as fh:
        fh.write("a file of its own\n")
    running = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)",
                                os.path.join(repo.root, ".pins", runs)])
    try:
        with open(os.path.join(beside, "config.json"), "a", encoding="utf-8") as fh:
            fh.write("no json")
        assert "cannot be read" in repo.ask(B, "prune")["no"]
        assert len(os.listdir(os.path.join(repo.root, ".pins"))) == 6
        with open(os.path.join(beside, "config.json"), "w", encoding="utf-8") as fh:
            json.dump({"mishmeret_commit": theirs}, fh)
        assert repo.ask(B, "prune")["row"] == {"removed": [old], "git kept": [dirty]}
    finally:
        running.kill()
        running.wait()
    assert sorted(os.listdir(os.path.join(repo.root, ".pins"))) == sorted([new, ours, theirs, runs, dirty])
    repo.commit("notes/PLAN.md", "# A plan\n\n## The case\n")
    repo.git("rebase", "-q", "main")
    head = repo.git("rev-parse", "HEAD")
    repo.verdict(head)
    assert repo.land()["row"]["pinned"] == head and os.path.isdir(os.path.join(repo.root, ".pins", head))


def test_a_branch_is_dropped_once_main_holds_it_whole(repo):
    repo.git("branch", "done", "main", at=repo.root)
    repo.commit("lib/a.py", "one = 2\n")
    no = [repo.ask(B, "drop", branch=b) for b in ("work", "main", "nothing")]
    assert all("holds in full" in r["no"] for r in no), no
    repo.git("switch", "-q", "done")
    assert "git branch -d" in repo.ask(B, "drop", branch="done")["no"], "a worktree has it checked out"
    repo.git("switch", "-q", "work")
    assert repo.ask(B, "drop", branch="done")["row"]["was"] == repo.main()
    assert repo.git("branch", "--list", "--format=%(refname:short)").split() == ["main", "work"]


def _listening(port):
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex(("127.0.0.1", port)) == 0


def test_the_boards_server_is_started_again_and_another_program_is_left_alone(repo, tmp_path):
    """Item 5: `serve` stops the Board's server alone, never another listener on its port, nor another project's Board
    there (the operator's #2243: a probe on a config that held a live port stopped that project's)."""
    repo.stop()
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    with open(repo.path, encoding="utf-8") as fh:
        cfg = json.load(fh)
    with open(repo.path, "w", encoding="utf-8") as fh:
        json.dump(dict(cfg, board_port=port), fh)
    repo.start()
    listen = ("import socket, sys, time; s = socket.create_server(('127.0.0.1', int(sys.argv[1]))); "
              "print('up', flush=True); time.sleep(120)")
    other = subprocess.Popen([sys.executable, "-c", listen, str(port)], stdout=subprocess.PIPE, text=True)
    elsewhere = tmp_path / "another-project"
    elsewhere.mkdir()
    (elsewhere / "board_server.py").write_text(listen, encoding="utf-8")
    pids = lambda: subprocess.run(["lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-t"], capture_output=True,
                                  text=True).stdout.split()
    try:
        assert other.stdout.readline() == "up\n"
        assert "held by another program" in repo.ask(B, "serve")["no"] and other.poll() is None
        other.kill()
        other.communicate()
        other = subprocess.Popen([sys.executable, "board_server.py", str(port)], cwd=elsewhere, stdout=subprocess.PIPE,
                                 text=True)
        assert other.stdout.readline() == "up\n"
        no = repo.ask(B, "serve")["no"]
        assert "another-project" in no and "nothing was stopped" in no and other.poll() is None, no
        other.kill()
        other.wait()
        assert "row" in repo.ask(B, "serve") and _listening(port)
        first = pids()
        assert "row" in repo.ask(B, "serve") and _listening(port)
        assert len(first) == len(pids()) == 1 and first != pids()
    finally:
        other.kill()
        other.communicate()
        for p in pids():        # the server detaches itself: no parent ends it
            os.kill(int(p), 15)
        repo.stop()


def test_a_new_pin_is_checked_before_the_hand_gives_way(tmp_path, monkeypatch):
    """Item 7 (M6): the config's pin runs its own check; one that fails stays out, and the operator is told once; one
    that passes ends this hand, which launchd starts again."""
    import board
    import config
    import hand as hand_py
    pins = tmp_path / ".pins"
    for name, text in (("old", ""), ("good", ""),
                       # its words differ at each look, as a check's that names its own temporary folder (#2269)
                       ("bad", "import os, sys; sys.exit(f'placeholder fault {os.getpid()}')")):
        (pins / name / "mishmeret").mkdir(parents=True)
        (pins / name / "mishmeret" / "hand.py").write_text(text, encoding="utf-8")
    named = tmp_path / "named.json"
    monkeypatch.setattr(config, "path", lambda: str(named))
    name = lambda sha: named.write_text(json.dumps({"mishmeret_commit": sha}), encoding="utf-8")
    old = str(pins / "old")
    name("old")
    was = named.read_text(encoding="utf-8")
    then = lambda: hand_py.successor(str(tmp_path), old, was)
    assert then() == (None, None)
    # the same pin, and another role in `fence.hand` (M3 of #2248): it has no door until the hand starts again
    named.write_text(json.dumps({"mishmeret_commit": "old", "fence": {"hand": [A]}}), encoding="utf-8")
    assert then() == (old, None)
    name("good")
    assert then() == (str(pins / "good"), None)
    name("gone")
    assert "hand.py" in then()[1]
    named.write_text("no json", encoding="utf-8")
    assert "JSONDecodeError" in then()[1]
    monkeypatch.setattr(config, "load", lambda: {"operator": "ex-operator"})
    name("bad")
    new, why = then()
    assert new == str(pins / "bad") and why.startswith("placeholder fault") and then()[1] != why
    told, looks = [], []

    class Ended(Exception):
        pass

    def look(seconds):
        looks.append(len(told))
        if len(looks) == 4:
            name("good")
        if len(looks) == 9:
            raise Ended("it never gave way")

    def end(code):
        raise Ended(code)
    monkeypatch.setattr(hand_py.time, "sleep", look)
    monkeypatch.setattr(hand_py.os, "_exit", end)
    monkeypatch.setattr(board, "notice", lambda text, to, starts: told.append((to, text)))
    with pytest.raises(Ended):
        hand_py.keep_up(str(tmp_path), old, was)
    assert looks == [0, 1, 1, 1] and "placeholder fault" in told[0][1] and told[0][0] == "ex-operator"


def test_the_check_of_a_pin_reads_the_config_and_opens_a_door(hand):
    run = lambda: subprocess.run([sys.executable, HAND, "--check"], cwd="/", env=hand.env, capture_output=True,
                                 text=True)
    doors = sorted(os.listdir(os.path.join(hand.root, "s", "doors")))
    did = run()
    assert (did.returncode, did.stderr) == (0, "")
    assert sorted(os.listdir(os.path.join(hand.root, "s", "doors"))) == doors
    with open(hand.path, encoding="utf-8") as fh:
        cfg = json.load(fh)
    with open(hand.path, "w", encoding="utf-8") as fh:
        json.dump(dict(cfg, a_key_of_tomorrow=1), fh)
    assert run().returncode and "a_key_of_tomorrow" in run().stderr


@pytest.mark.parametrize("broken", ["land.py", "ref_hook.py", "role_guard.py"])
def test_the_check_of_a_pin_loads_what_the_hand_loads_later(hand, broken):
    """LOW 1 of #2248: such a pin passed, and the hand started from it ended at once, each time."""
    pin = os.path.join(hand.root, "pin")
    shutil.copytree(PKG, pin, ignore=shutil.ignore_patterns("__pycache__"))
    with open(os.path.join(pin, broken), "w", encoding="utf-8") as fh:
        fh.write("raise SystemExit('placeholder fault')\n")
    did = subprocess.run([sys.executable, os.path.join(pin, "hand.py"), "--check"], cwd="/", env=hand.env,
                         capture_output=True, text=True)
    assert did.returncode and "placeholder fault" in did.stderr, did


def test_a_role_just_named_is_no_hand_that_is_down(hand):
    """M3 of #2248: the watch asks at the doors that the hand made; a role added since gets its own when it restarts."""
    ask = lambda: subprocess.run([sys.executable, HAND, "--ask"], cwd=hand.root, env=hand.env, capture_output=True,
                                 text=True)
    with open(hand.path, encoding="utf-8") as fh:
        cfg = json.load(fh)
    with open(hand.path, "w", encoding="utf-8") as fh:
        json.dump(dict(cfg, fence={"hand": [A, B, V, "ex-operator"]}), fh)
    assert ask().returncode == 0, ask()
    for role in (A, B, V):
        os.unlink(hand.door(role))
    assert ask().returncode == 2 and "made no door" in ask().stderr


def test_the_git_hooks_are_installed_again_by_their_own_shim(repo, monkeypatch, capsys):
    """Item 5: at a new pin the hooks' own install runs and a changed text is said; a project with none gets none."""
    import hand as hand_py
    monkeypatch.setattr(hand_py, "_server", lambda: ([], []))
    hooks = os.path.join(repo.root, ".git", "hooks")
    hook = os.path.join(hooks, "reference-transaction")
    if os.path.exists(hook):
        os.unlink(hook)
    hand_py.settle(repo.root)
    assert not os.path.exists(hook) and capsys.readouterr().out == ""
    import ref_hook
    shim = os.path.join(repo.root, "shim.py")
    text = f"#!/bin/sh\n# placeholder{ref_hook.MARKER}\ns={shim}\nexit 0\n"
    with open(shim, "w", encoding="utf-8") as fh:
        fh.write(f"import sys\nassert sys.argv[1:] == ['--install']\nopen({hook!r}, 'w').write({text + '# new'!r})\n")
    os.makedirs(hooks, exist_ok=True)
    for old, says in ((text, "their text changed"), (text + "# new", "their text as it was")):
        with open(hook, "w", encoding="utf-8") as fh:
            fh.write(old)
        hand_py.settle(repo.root)
        assert says in capsys.readouterr().out
        with open(hook, encoding="utf-8") as fh:
            assert fh.read() == text + "# new"
    # one that fails is told to the operator, by a message that starts it, and does not keep the other from its turn
    import board
    import config
    told = []
    monkeypatch.setattr(board, "notice", lambda text, to, starts: told.append((to, starts, text)))
    monkeypatch.setattr(config, "load", lambda: {"operator": "ex-operator"})
    monkeypatch.setattr(hand_py, "_server", lambda: (["1"], ["another's board_server.py"]))
    monkeypatch.setattr(hand_py, "serve", lambda role: (_ for _ in ()).throw(ValueError("NO SERVER RUNS NOW")))
    with open(shim, "w", encoding="utf-8") as fh:
        fh.write("import sys\nsys.exit('placeholder fault')\n")
    hand_py.settle(repo.root)
    assert [t[:2] for t in told] == [("ex-operator", True)] * 2
    assert "placeholder fault" in told[0][2] and "NO SERVER RUNS NOW" in told[1][2]


def test_the_hands_log_shows_each_board_write_by_its_door(hand):
    """The first day's question (the operator's #2229): whose writes come through. Not the rows of every tool call."""
    hand.ask(B, "ask", title="placeholder words", options=["A=yes", "B=no"])
    hand.ask(A, "session_event", event="start", session="s-1")
    hand.ask(A, "set_status", state="idle")
    hand.proc.kill()
    lines = [line.split(" ", 2)[2] for line in hand.proc.communicate()[0].splitlines()]
    hand.proc = None
    assert lines == [f"{B}: ask", f"{A}: set_status"], lines


def _scripts(hand, listed="exit 1"):
    """agents.sh and its kin run on `hand`'s project behind stubs, what is typed and what is notified in files."""
    stub, typed, told = (os.path.join(hand.root, n) for n in ("bin", "typed", "told"))
    os.makedirs(stub, exist_ok=True)
    bodies = {"tmux": f"case \"$1\" in has-session) {listed} ;; new-session|split-window) echo %1 ;; "
                      f"send-keys) echo \"$*\" >> '{typed}' ;; esac", "sleep": "exit 0", "claude": "echo '[]'",
              "osascript": f"echo \"$*\" >> '{told}'", "launchctl": "exit 0"}
    for name, body in bodies.items():
        with open(os.path.join(stub, name), "w", encoding="utf-8") as fh:
            fh.write(f"#!/bin/sh\n{body}\n")
        os.chmod(os.path.join(stub, name), 0o755)
    env = dict(hand.env, PATH=stub + os.pathsep + hand.env["PATH"], TERM="dumb")

    def run(script, *args):
        for path in (typed, told):
            if os.path.exists(path):
                os.unlink(path)
        did = subprocess.run(["bash", os.path.join(PKG, script), *args], cwd=hand.root, env=env, capture_output=True,
                             text=True, stdin=subprocess.DEVNULL, timeout=60)
        out = []
        for path in (typed, told):
            if os.path.exists(path):
                with open(path, encoding="utf-8") as fh:
                    out.append(fh.read())
            else:
                out.append("")
        return did, *out
    return run


def test_a_roles_start_line_gives_its_door_and_the_way_back_gives_none(hand):
    """Item 7: each role of `fence.hand` gets its own door, no other role gets one; `--restart --no-fence` needs no
    hand, and holds for the roles started after it, until a --restart without it."""
    run = _scripts(hand)
    door = lambda role: f"MISHMERET_DOOR='{hand.door(role)}' claude --agent {role} "
    starts = run("agents.sh")[1]
    assert all(door(r) in starts for r in (A, B, V)) and starts.count("MISHMERET_DOOR=") == 3, starts
    assert " claude --agent ex-operator " in starts
    # a role taken off the list, its door's file still there
    with open(hand.path, encoding="utf-8") as fh:
        cfg = json.load(fh)
    for listed, doors in (([A, B], 2), ([A, B, V], 3)):
        with open(hand.path, "w", encoding="utf-8") as fh:
            json.dump(dict(cfg, fence={"hand": listed}), fh)
        assert run("agents.sh")[1].count("MISHMERET_DOOR=") == doors and os.path.exists(hand.door(V)), listed
    hand.stop()
    did, starts, _ = run("agents.sh", "--restart", "--no-fence")
    assert did.returncode == 0 and starts.count("claude --agent") == 5 and "MISHMERET_DOOR" not in starts, starts
    assert "MISHMERET_DOOR" not in run("agents.sh")[1], "a later start has none either"
    did, starts, _ = run("agents.sh", "--restart", "--no-fense")
    assert did.returncode == 2 and not starts and "MISHMERET_DOOR" not in run("agents.sh")[1]
    assert run("agents.sh", "--restart")[1].count("MISHMERET_DOOR=") == 3
    # the config names the roles and no hand was ever installed, or it was removed: written as before, nothing told
    assert run("agents-morning.sh", "--remove-hand")[0].returncode == 0
    assert "MISHMERET_DOOR" not in run("agents.sh")[1] and run("agents.sh", "--watch")[2] == ""


def test_a_fenced_role_starts_inside_its_fence_or_not_at_all(place):
    """Items 8 and 16: the words of fence.py stand right before the runner; a role whose fence cannot be made is not
    started, and its pane says why; `--no-fence` starts it with none; another role's line is as it was."""
    subprocess.run(["git", "init", "-q", place], check=True)
    hand = Hand(place, at=".mishmeret/config.json")          # the project's root is the place itself
    try:
        _fenced_starts(hand.start())
    finally:
        hand.stop()


def _fenced_starts(hand):
    run = _scripts(hand)
    with open(hand.path, encoding="utf-8") as fh:
        cfg = json.load(fh)
    cfg["transcripts"] = {"claude": cfg.pop("claude_projects"), "pi": f"{hand.root}/.pi/agent/sessions"}
    os.makedirs(os.path.join(hand.root, ".claude", "agents"))
    with open(os.path.join(hand.root, ".claude", "agents", f"{B}.md"), "w", encoding="utf-8") as fh:
        fh.write(f"---\nname: {B}\ndescription: placeholder\n---\nplaceholder\n")
    s = f"{hand.root}/s"
    own = f"PI_CODING_AGENT_DIR={s}/homes/{B} /usr/bin/sandbox-exec -f {s}/fences/{B}.sb /bin/sh -c '"

    def started(runner):
        for r in cfg["roles"]:
            if r["name"] == B:
                r["runner"] = runner
        with open(hand.path, "w", encoding="utf-8") as fh:
            json.dump(dict(cfg, fence={"hand": [A, B, V], "roles": [B]}), fh)
        typed = run("agents.sh")[1]
        with open(os.path.join(hand.root, "s", f"start-{B}.sh"), encoding="utf-8") as fh:
            return typed, fh.read()
    typed, line = started("pi")
    assert own in line and "\"$@\"' sh pi " in line and f"MISHMERET_DOOR='{hand.door(B)}' " in line, (typed, line)
    assert "sandbox-exec" not in typed and f"claude --agent {A} " in typed
    typed, _ = started("claude")
    assert f"{B}: not started - its fence could not be made: no Claude Code role can sign in: " in typed, typed
    assert f"claude --agent {B} " not in typed and f"claude --agent {A} " in typed
    assert f"start-{B}.sh" not in typed, "nor its line read from a file"
    with open(f"{s}/claude-token.json", "w", encoding="utf-8") as fh:
        json.dump({"env": {"CLAUDE_CODE_OAUTH_TOKEN": "placeholder-token"}}, fh)
    os.chmod(f"{s}/claude-token.json", 0o600)
    # its line is read from a file as well: typed, it would be cut at 1,024 bytes
    typed, line = started("claude")
    assert f"claude --agent {B} " not in typed and f". '{s}/start-{B}.sh'" in typed, typed
    assert f"CLAUDE_CONFIG_DIR={s}/homes/{B} " in line and f"sh {s}/claude-token.json claude --agent {B} --name {B}" in line
    assert f"MISHMERET_DOOR='{hand.door(B)}' " in line and "placeholder-token" not in line, line
    os.unlink(hand.door(B))
    assert "not started - its fence could not be made: the hand has made no door" in started("pi")[1]
    assert run("agents.sh", "--restart", "--no-fence")[0].returncode == 0
    line = started("pi")[1]
    assert " pi " in line and "sandbox-exec" not in line, line


def test_the_watch_tells_the_reviewer_once_that_the_hand_is_down(hand):
    run = _scripts(hand)
    assert run("agents.sh", "--watch")[2] == ""
    hand.stop()
    told = run("agents.sh", "--watch")[2]
    assert "The hand does not answer" in told and "--restart --no-fence" in told, told
    assert run("agents.sh", "--watch")[2] == ""
    hand.start()
    assert run("agents.sh", "--watch")[2] == ""
    hand.stop()
    assert "The hand does not answer" in run("agents.sh", "--watch")[2], "down again, told again"
    run("agents.sh", "--restart", "--no-fence")
    os.unlink(os.path.join(hand.root, "s", "hand-down-said"))
    assert run("agents.sh", "--watch")[2] == "", "no role has a door"


def test_the_hands_job_is_kept_running_by_the_projects_own_agents_sh(hand):
    """--install-hand: KeepAlive, through the project's agents.sh; refused where the config gives no door."""
    run = _scripts(hand)
    plist = os.path.join(hand.root, "Library", "LaunchAgents", "org.example.hand.plist")
    did = run("agents-morning.sh", "--install-hand")[0]
    assert did.returncode == 0, did.stdout + did.stderr
    with open(plist, "rb") as fh:
        job = plistlib.load(fh)
    top = os.path.dirname(os.path.dirname(hand.path))
    assert job["ProgramArguments"] == ["/bin/bash", os.path.join(top, "agents.sh"), "--hand"]
    assert (job["KeepAlive"], job["RunAtLoad"], job["Label"]) == (True, True, "org.example.hand")
    assert run("agents-morning.sh", "--remove-hand")[0].returncode == 0 and not os.path.exists(plist)
    with open(hand.path, encoding="utf-8") as fh:
        cfg = json.load(fh)
    del cfg["fence"]
    with open(hand.path, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh)
    did = run("agents-morning.sh", "--install-hand")[0]
    assert did.returncode == 1 and "nothing to install" in did.stderr and not os.path.exists(plist)


def test_agents_sh_runs_the_hand(hand):
    """`agents.sh --hand` is the hand itself, its options after it: launchd's line, and the watch's question."""
    ask = lambda: subprocess.run(["bash", os.path.join(PKG, "agents.sh"), "--hand", "--ask"], cwd=hand.root,
                                 env=hand.env, capture_output=True, text=True, timeout=60)
    assert ask().returncode == 0
    hand.stop()
    did = ask()
    assert did.returncode == 2 and "does not answer" in did.stderr, did.stderr


def test_land_pys_hand_verb_asks_through_the_door(repo):
    """`land.py hand`: with a door it asks and prints; with none, or a word missing, it says so."""
    repo.git("branch", "done", "main", at=repo.root)
    run = lambda *args, **env: subprocess.run([sys.executable, os.path.join(PKG, "land.py"), "hand", *args],
                                              cwd=repo.tree, env=dict(repo.env, **env), capture_output=True, text=True)
    door = {"MISHMERET_DOOR": repo.door(B)}
    did = run("drop", "done", **door)
    assert did.returncode == 0 and "dropped: done" in did.stdout, did.stdout + did.stderr
    for args, env, says in ((("drop", "done"), door, "holds in full"), (("drop",), door, "takes a branch"),
                            (("prune", "x"), door, "takes nothing more"),
                            (("drop", "done"), {}, "no door to the hand"),
                            # a Board of its own, as a scratch project's: its door is another project's (M2 of #2248)
                            (("drop", "done"), dict(door, MISHMERET_BOARD_DIR=repo.root), "no door to the hand")):
        did = run(*args, **env)
        assert did.returncode == 2 and says in did.stdout, (args, did.stdout, did.stderr)


def test_land_py_asks_the_hand_and_reads_main_when_no_reply_comes(tmp_path, monkeypatch):
    """land.py's side: refused, it says so and main has not moved; no reply, and main at the head, it is landed."""
    import board
    import land
    asked, at = [], {"main": "old"}
    monkeypatch.setattr(board, "my_door", lambda: "/placeholder.sock")
    monkeypatch.setattr(land, "said", lambda cwd, *args: at["main"])
    where = type("Where", (), {"main_tree": str(tmp_path), "main_branch": "main"})

    def hand(door, what, given, reply):
        asked.append((door, what, given["sha"], given["plan"], given["because"], given["kind"],
                      *([given["because_tests"]] if "because_tests" in given else [])))
        if at.get("no"):
            raise ValueError(at["no"])
        return {"landed": ["old", sha_of(given)]}
    sha_of = lambda given: given["sha"]
    monkeypatch.setattr(board, "_ask_hand", hand)
    land._merge_by_the_hand(where, "code", "work", "new", "notes/PLAN.md", "Board #1 A")
    assert asked == [("/placeholder.sock", "land", "new", "notes/PLAN.md", "Board #1 A", "code")]
    land._merge_by_the_hand(where, "code", "work", "new", None, None, "Board #2 A")
    assert asked[1][-3:] == (None, "code", "Board #2 A"), "sent only where it is given"
    at["no"] = "placeholder reason"
    with pytest.raises(land.Refused, match="main is not at new: placeholder reason"):
        land._merge_by_the_hand(where, "code", "work", "new", None, None)
    at["main"] = "new"
    land._merge_by_the_hand(where, "code", "work", "new", None, None)


@pytest.mark.parametrize("bad", [{"hand": ["ex-nobody"]}, {"hand": A}, {"hand": [A], "on": True}, {}, [A],
                                 {"hand": [[A]]}])
def test_a_config_whose_fence_names_no_roles_of_its_own_is_refused(tmp_path, monkeypatch, bad):
    import config
    path = tmp_path / "config.json"
    path.write_text(json.dumps(project_config(tmp_path, fence=bad)), encoding="utf-8")
    with pytest.raises(config.ConfigError, match="fence (is|must be) "):
        config.load(str(path))


def test_a_door_whose_path_is_too_long_is_said_at_the_start(tmp_path):
    root = tmp_path / ("x" * 90)
    root.mkdir()
    h = Hand(str(root))
    r = subprocess.run([sys.executable, HAND], cwd=h.root, env=h.env, capture_output=True, text=True, timeout=30)
    assert r.returncode == 2 and "a door's path is at most 103 bytes" in r.stderr and str(root) in r.stderr, r
