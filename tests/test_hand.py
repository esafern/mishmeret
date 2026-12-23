"""The hand (notes/PLAN-FENCE.md, piece 1): one process outside every session writes the Board, asked by a door of each
role's own. A placeholder project, a hand in a process of its own, and an empty environment for each session."""
import ast
import json
import os
import socket
import subprocess
import sys
import tempfile
import time

import pytest

from conftest import PKG, project_config

BOARD, HAND = os.path.join(PKG, "board.py"), os.path.join(PKG, "hand.py")
A, B, V = "ex-architect", "ex-builder", "ex-verifier"
SHA = "a" * 40


class Hand:
    """A placeholder project and its hand: `ask` a door as any program can, `cli` a session's board.py."""

    def __init__(self, root):
        cfg = project_config(root)
        cfg.update(state_dir=os.path.join(root, "s"), fence={"hand": [A, B, V]})
        self.root, self.path = root, os.path.join(root, "config.json")
        with open(self.path, "w", encoding="utf-8") as fh:
            json.dump(cfg, fh)
        self.env = {"PATH": os.environ["PATH"], "HOME": root, "MISHMERET_CONFIG": self.path}
        self.record = os.path.join(root, "board", "board.jsonl")
        self.proc = None

    def start(self):
        self.proc = subprocess.Popen([sys.executable, HAND], cwd="/", env=self.env, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE, text=True)
        said = self.proc.stdout.readline()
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
