"""A role run by pi, on call (notes/PLAN-PI-FIRST-CLASS.md, piece 1; mishmeret-architect's conditions 1-19 and
mishmeret-verifier's review of the plan): its presence one of the running sessions, its end row from the message it
hands over, the ring, the verbs' pi form in --next, the watch and the night run, and `claude update` only for Claude
Code. Behind stubs: a placeholder project whose ex-architect runs pi; a stand-in pi process (a link named `pi` to
sleep, so `ps` reads it as pi); a stand-in for the guard extension's side of a request (Responder). pi itself, with its
real extension, is tests/test_pi_role.py's."""
import importlib.util
import json
import os
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta, timezone

import pytest

from conftest import PKG, TYPED, project_config, tty_of

PI_ROLE = "ex-architect"


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(PKG, f"{name}.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture
def proj(tmp_path, monkeypatch):
    """The project: its config (ex-architect run by pi, on call), its Board, its state folder, its transcripts."""
    cfg = project_config(tmp_path, state_dir=str(tmp_path / "state"))
    for r in cfg["roles"]:
        if r["name"] == PI_ROLE:
            r["runner"], r["on_call"] = "pi", {"idle": 60}
    cfg["transcripts"] = {"claude": cfg.pop("claude_projects"), "pi": str(tmp_path / "pi")}   # a folder each runner
    (tmp_path / ".claude").mkdir()
    path = tmp_path / ".claude" / "mishmeret.json"
    path.write_text(json.dumps(cfg), encoding="utf-8")
    for d in ("board", "projects", "state/pi-sessions", "tx"):
        (tmp_path / d).mkdir(parents=True)
    monkeypatch.setenv("MISHMERET_CONFIG", str(path))
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(tmp_path / "tx"))
    return tmp_path


@pytest.fixture
def fake_pi(tmp_path):
    """A process `ps` names pi (a link to sleep), started now: the role's pi session."""
    (tmp_path / "pibin").mkdir()
    os.symlink("/bin/sleep", tmp_path / "pibin" / "pi")
    p = subprocess.Popen([str(tmp_path / "pibin" / "pi"), "300"])
    time.sleep(0.3)
    yield p
    p.kill()
    p.wait()


def ms(minutes_ago=0):
    return int((time.time() - minutes_ago * 60) * 1000)


def presence(proj, pid, sid="s1", status="idle", idle_min=10, last="", started=None, role=PI_ROLE):
    """The guard extension's presence file for `role`, as pi_guard.ts writes it."""
    f = proj / "state" / "pi-sessions" / f"{role}.json"
    f.write_text(json.dumps({"role": role, "pid": pid, "sessionId": sid, "file": f"/x/{sid}.jsonl", "status": status,
                             "idleSince": ms(idle_min), "last": last, "context": 1234,
                             "started": ms() if started is None else started, "updated": ms()}), encoding="utf-8")
    return f


def board_rows(proj, *rows):
    with open(proj / "board" / "board.jsonl", "a", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")


def at(minutes_ago):
    return (datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)).astimezone().isoformat(timespec="seconds")


class Responder(threading.Thread):
    """The guard extension's side of a request (pi_guard.ts's take): each request in DIR/<role>.request answered once in
    DIR/<role>.answer.<its id> - `answer(request)` its word (None: no answer), `then(request, word)` after it."""
    def __init__(self, proj, answer="sent", then=None, delay=0.0, role=PI_ROLE):
        super().__init__(daemon=True)
        self.dir, self.role, self.answer, self.then, self.delay = proj / "state" / "pi-sessions", role, answer, then, delay
        self.seen, self.halt = [], threading.Event()

    def run(self):
        req, done = self.dir / f"{self.role}.request", set()
        while not self.halt.is_set():
            try:
                r = json.loads(req.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                time.sleep(0.02)
                continue
            if r["id"] not in done:
                done.add(r["id"])
                self.seen.append(r)
                time.sleep(self.delay)
                word = self.answer(r) if callable(self.answer) else self.answer
                if word is not None:
                    tmp = self.dir / f".answer.{r['id']}"
                    tmp.write_text(json.dumps({"id": r["id"], "answer": word}), encoding="utf-8")
                    os.replace(tmp, self.dir / f"{self.role}.answer.{r['id']}")
                    req.unlink()
                    if self.then:
                        self.then(r, word)
            time.sleep(0.02)

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *a):
        self.halt.set()
        self.join(5)


def bash(proj, script, stubs=None, timeout=60):
    """`script` run by bash with agents-lib.sh sourced, in the project, behind the suite's stubs and `stubs`."""
    env = dict(os.environ)
    if stubs:
        (proj / "bin").mkdir(exist_ok=True)
        for name, body in stubs.items():
            (proj / "bin" / name).write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
            (proj / "bin" / name).chmod(0o755)
        env["PATH"] = f"{proj / 'bin'}{os.pathsep}{env['PATH']}"
    return subprocess.run(["bash", "-c", f'. "{PKG}/agents-lib.sh"; {script}'], env=env, capture_output=True,
                          text=True, stdin=subprocess.DEVNULL, timeout=timeout)


# 1. THE PRESENCE IS A RUNNING SESSION (item 3; condition 1; the review's NOTE 1)

def test_a_pi_roles_presence_is_one_of_the_running_sessions(proj, fake_pi):
    rs = load("role_sessions")
    presence(proj, fake_pi.pid)
    rows = [r for r in rs.running() if r["name"] == PI_ROLE]
    assert rows == [{"name": PI_ROLE, "sessionId": "s1", "pid": fake_pi.pid, "status": "idle", "kind": "pi",
                     "idleSince": rows[0]["idleSince"], "last": "", "context": 1234, "file": "/x/s1.jsonl"}], rows
    out = subprocess.run([sys.executable, os.path.join(PKG, "role_sessions.py"), "--running", PI_ROLE],
                         capture_output=True, text=True)
    assert (out.returncode, out.stdout) == (0, f"idle s1 {fake_pi.pid}\n"), out
    # the Board's one reader and the page's, the watch's due(): a pi role idle past its limit is due its finish
    bd = load("board")
    assert [r["name"] for r in bd.live_agents()] == [PI_ROLE]
    board_rows(proj, {"type": "session", "event": "start", "ts": at(30), "role": PI_ROLE, "session": "s1",
                      "source": "startup", "limit": 60})
    assert bd.due() == [(PI_ROLE, "finish", "idle 10 min")]
    ru = load("role_usage")
    assert ru.turn_ended("s1") and abs(ru.last_work_end("s1").timestamp() - (time.time() - 600)) < 5
    presence(proj, fake_pi.pid, status="busy")
    assert not ru.turn_ended("s1") and ru.last_work_end("s1") is None and bd.due() == []


@pytest.mark.parametrize("case", ["its pid gone", "its pid not pi", "its pid reused since"])
def test_a_presence_whose_process_is_not_its_session_is_absent(proj, fake_pi, case):
    rs = load("role_sessions")
    if case == "its pid gone":
        fake_pi.kill()
        fake_pi.wait()
        presence(proj, fake_pi.pid)
    elif case == "its pid not pi":
        presence(proj, os.getpid())
    else:                   # the file written a minute before its process began: another pi on a reused pid
        presence(proj, fake_pi.pid, started=ms(1))
    assert [r for r in rs.running() if r["name"] == PI_ROLE] == []
    assert rs.role_info(PI_ROLE) == "absent - -"


def test_a_presence_that_cannot_be_read_is_never_absent(proj, fake_pi):
    rs = load("role_sessions")
    (proj / "state" / "pi-sessions" / f"{PI_ROLE}.json").write_text("{not json", encoding="utf-8")
    with pytest.raises(rs.Unreadable):
        rs.running()
    out = subprocess.run([sys.executable, os.path.join(PKG, "role_sessions.py"), "--running", PI_ROLE],
                         capture_output=True, text=True)
    assert (out.returncode, out.stdout) == (1, "unknown - -\n"), out


# 2. THE END ROW FROM THE MESSAGE pi HANDS OVER (item 2; the review's MEDIUM 4); the start row's runner

@pytest.mark.parametrize("message, said, last", [
    ("All landed.\nThe session is ready to clear and exit.", "exit", None),
    ("Still working on the plan.", None, "Still working on the plan.")])
def test_a_pi_sessions_end_row_reads_the_message_it_hands_over(proj, message, said, last):
    def hook(data):
        return subprocess.run([sys.executable, os.path.join(PKG, "board_hook.py")], input=json.dumps(data), text=True,
                              capture_output=True)
    hook({"hook_event_name": "SessionStart", "session_id": "s1", "agent_type": PI_ROLE, "source": "startup",
          "runner": "pi 1.8.0"})
    hook({"hook_event_name": "SessionEnd", "session_id": "s1", "agent_type": PI_ROLE, "reason": "quit",
          "transcript_path": str(proj / "pi-session.jsonl"), "last_assistant_message": message})
    rows = [json.loads(line) for line in (proj / "board" / "board.jsonl").read_text().splitlines()]
    start, end = [r for r in rows if r.get("type") == "session"]
    assert start["runner"] == "pi 1.8.0" and start["source"] == "startup"
    assert (end.get("said"), end.get("last"), end["reason"]) == (said, last, "quit"), end


# 3. THE RING (item 7; conditions 15-19; the review's MEDIUM 1 and NOTE 3)

def live(role, status="idle", sid="s1", kind="pi"):
    return {"name": role, "status": status, "sessionId": sid, "pid": 1, "kind": kind}


def test_a_message_to_an_idle_pi_role_is_rung_once(proj):
    bd = load("board")
    board_rows(proj, {"type": "session", "event": "start", "ts": at(30), "role": PI_ROLE, "session": "s1"},
               {"type": "message", "msg": 1, "ts": at(5), "role": "ex-builder", "to": PI_ROLE, "text": "q"})
    words = f"the watch (not the reviewer): message #1 for you - board.py inbox --role {PI_ROLE}"
    assert bd.rings(live=[live(PI_ROLE, "busy")]) == []                         # busy: rung only once idle
    assert bd.rings(live=[live(PI_ROLE)]) == [(PI_ROLE, "message #1", words)]
    bd.ring_event(PI_ROLE, "s1", "message #1")
    assert bd.rings(live=[live(PI_ROLE)]) == []                                 # once, over two passes
    assert load("board").rings(live=[live(PI_ROLE)]) == []                       # and after the watch's restart
    board_rows(proj, {"type": "message", "msg": 2, "ts": at(1), "role": "ex-operator", "to": PI_ROLE, "text": "q2"})
    assert [w for _, w, _ in bd.rings(live=[live(PI_ROLE)])] == ["message #2"]  # the next wake is rung


def test_an_answer_to_a_pi_roles_item_is_rung(proj):
    bd = load("board")
    board_rows(proj, {"type": "session", "event": "start", "ts": at(30), "role": PI_ROLE, "session": "s1"})
    n = bd.ask(PI_ROLE, "A question", "Body.")["id"]
    bd.answer(n, "A")
    assert bd.rings(live=[live(PI_ROLE)]) == [(PI_ROLE, f"#{n} answered",
                                               f"the watch (not the reviewer): #{n} answered for you - board.py wait {n}")]


def test_a_ring_passes_over_no_wake_it_did_not_ring(proj):
    """mishmeret-verifier's MEDIUM 1 on f9ce22e, its probe A: a ring row was the mark, so of two answers between passes
    the second was never rung. Now each wake is rung once in its session, the others still due."""
    bd = load("board")
    board_rows(proj, {"type": "session", "event": "start", "ts": at(30), "role": PI_ROLE, "session": "s1"})
    one, two = (bd.ask(PI_ROLE, f"Question {k}", "Body.")["id"] for k in (1, 2))
    bd.answer(one, "A")
    bd.answer(two, "B")
    assert [w for _, w, _ in bd.rings(live=[live(PI_ROLE)])] == [f"#{one} answered"]
    bd.ring_event(PI_ROLE, "s1", f"#{one} answered")
    assert [w for _, w, _ in bd.rings(live=[live(PI_ROLE)])] == [f"#{two} answered"]
    bd.ring_event(PI_ROLE, "s1", f"#{two} answered")
    assert bd.rings(live=[live(PI_ROLE)]) == []
    assert [w for _, w, _ in bd.rings(live=[live(PI_ROLE, sid="s2")])] == [f"#{one} answered"]   # another session's


def test_a_ring_row_never_stops_a_start_for_work_left_unacted(proj):
    """Its probe B: ex-operator (Claude Code, on call) left message #1 - between two Claude Code roles, never rung -
    unacted in a session where it was rung for a pi role's #2. Its session ended, it is due a start for message #1,
    as on main; the ring row changes nothing in due()."""
    cfg = json.loads((proj / ".claude" / "mishmeret.json").read_text())
    for r in cfg["roles"]:
        if r["name"] == "ex-operator":
            r["on_call"] = {"idle": 60}
    (proj / ".claude" / "mishmeret.json").write_text(json.dumps(cfg), encoding="utf-8")
    bd = load("board")
    board_rows(proj, {"type": "session", "event": "start", "ts": at(30), "role": "ex-operator", "session": "o1"},
               {"type": "message", "msg": 1, "ts": at(20), "role": "ex-builder", "to": "ex-operator", "text": "cc"},
               {"type": "message", "msg": 2, "ts": at(10), "role": PI_ROLE, "to": "ex-operator", "text": "pi"},
               {"type": "session", "event": "end", "ts": at(1), "role": "ex-operator", "session": "o1",
                "said": None, "last": "stopped"})
    before = [d for d in bd.due(live=[]) if d[0] == "ex-operator"]
    bd.ring_event("ex-operator", "o1", "message #2")
    assert before == [("ex-operator", "start", "message #1")]
    assert [d for d in bd.due(live=[]) if d[0] == "ex-operator"] == before


def test_every_message_rings_an_idle_role_whatever_runs_either_end(proj):
    """#124 (the reviewer: one text and one doorbell): a Claude Code role's message to a Claude Code role is rung too -
    before, only a message from or to a pi role, the rest left to a SendMessage copy by hand."""
    bd = load("board")
    (proj / "tx" / "o1.jsonl").write_text(json.dumps({"type": "system", "subtype": "turn_duration",
                                                      "timestamp": at(2)}) + "\n", encoding="utf-8")
    board_rows(proj, {"type": "session", "event": "start", "ts": at(30), "role": "ex-operator", "session": "o1"},
               {"type": "message", "msg": 1, "ts": at(5), "role": "ex-builder", "to": "ex-operator", "text": "cc"})
    claude = live("ex-operator", sid="o1", kind="interactive")
    assert [w for _, w, _ in bd.rings(live=[claude])] == ["message #1"]        # Claude Code to Claude Code: rung
    bd.ring_event("ex-operator", "o1", "message #1")
    board_rows(proj, {"type": "message", "msg": 2, "ts": at(4), "role": PI_ROLE, "to": "ex-operator", "text": "pi"})
    assert [w for _, w, _ in bd.rings(live=[claude])] == ["message #2"]
    n = bd.ask("ex-operator", "A placeholder question", "Body.")["id"]
    bd.answer(n, "A")
    bd.ring_event("ex-operator", "o1", "message #2")
    assert [w for _, w, _ in bd.rings(live=[claude])] == [f"#{n} answered"], "a Claude Code role's answer too"
    # busy only by a background task of its own, its turn ended (the review's MEDIUM 1): rung
    assert [w for _, w, _ in bd.rings(live=[dict(claude, status="busy")])] == [f"#{n} answered"]
    # truly busy (its transcript in a turn): not rung
    with open(proj / "tx" / "o1.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"type": "user", "message": {"content": "go on"}, "timestamp": at(1)}) + "\n")
    assert bd.rings(live=[dict(claude, status="busy")]) == []


def test_sends_words_follow_whether_the_watch_rings(proj, capsys):
    """#124, #126 and mishmeret-architect's conditions 5 and 8: where the watch rings (its rings.txt fresh), send says
    the ring is the doorbell - send nothing more, or for a text beginning "URGENT:" the pointer to SendMessage; where
    nothing rings (no rings.txt, or one older than RINGING_WITHIN; no sessions part), the copy by hand, a pi role's by
    the reviewer - never a ring that does not come (the citation normalizer's role waited for ever)."""
    import time as _time
    bd = load("board")
    rings = proj / "state" / "rings.txt"

    def said(text="hi"):
        text = f"{text} {len(bd.messages())}"
        assert bd.main(["send", "--role", "ex-builder", "--to", PI_ROLE, "--text", text]) == 0
        return capsys.readouterr().out
    assert not bd.ringing() and "no watch rings here: send it to" in said() and 'ask the reviewer to say "inbox"' in \
        said(), "no rings.txt"
    rings.parent.mkdir(parents=True, exist_ok=True)
    rings.write_text("", encoding="utf-8")
    assert bd.ringing()
    out = said()
    assert "send nothing more - the watch rings it" in out and "as well" not in out, out
    out = said("URGENT: stop the landing")
    n = [e for e in bd.read_events() if e.get("type") == "message"][-1]["msg"]
    assert f'SendMessage {PI_ROLE} "URGENT: message #{n}"' in out, out
    old = _time.time() - bd.RINGING_WITHIN - 1
    os.utime(rings, (old, old))
    assert not bd.ringing() and "no watch rings here" in said(), "a stale ring file: the watch is down"


def test_a_worktree_reads_the_main_clones_ring_file(proj, monkeypatch):
    """V98 NOTE 7, V103 LOW 2 (v1): a relative state_dir is the main clone's, where the watch writes rings.txt - so a
    session in a worktree, whose own state folder holds none, reads the watch as ringing."""
    bd = load("board")
    cfg = dict(bd.config.load(), state_dir="state")
    monkeypatch.setattr(bd.config, "load", lambda *a, **k: cfg)
    main = proj / "main"
    monkeypatch.setattr(bd.config, "main_clone", lambda repo: str(main))
    (main / "state").mkdir(parents=True)
    assert not bd.ringing()
    (main / "state" / "rings.txt").write_text("", encoding="utf-8")
    assert bd.ringing() and not os.path.exists(os.path.join(bd.config.root(), "state", "rings.txt"))


# 4. THE VERBS' pi FORM (item 4; condition 4; the review's LOW 1)

def test_one_request_at_a_time_a_second_writer_waits_and_never_replaces_the_first(proj, fake_pi):
    presence(proj, fake_pi.pid)
    with Responder(proj, delay=1.0) as ext:
        p1 = subprocess.Popen(["bash", "-c", f'. "{PKG}/agents-lib.sh"; pi_ask {PI_ROLE} command first'],
                              stdout=subprocess.PIPE, text=True)
        time.sleep(0.5)
        two = bash(proj, f"pi_ask {PI_ROLE} close")
        one = p1.communicate(timeout=30)[0]
    assert (one, two.stdout) == ("sent\n", "sent\n"), (one, two.stdout, two.stderr)
    assert [(r["kind"], r["text"]) for r in ext.seen] == [("command", "first"), ("close", "")], ext.seen
    assert {r["session"] for r in ext.seen} == {"s1"}


def test_a_second_request_answered_before_the_first_writer_reads_never_takes_its_answer(proj, fake_pi, tmp_path):
    """mishmeret-verifier's LOW 1 on f9ce22e: both writers read one <role>.answer, so a second request answered before
    the first writer looked replaced the first one's answer (2 of 30 with the real extension: the first printed "?").
    Here the order is made certain: the first writer's `sleep` (2 s) marks when it has looked once and found nothing;
    only then is its request answered; the second request, made meanwhile, is answered at once - before the first
    writer looks again. Each answer is in its own file, read by its own writer, none left."""
    presence(proj, fake_pi.pid)
    slow, looked = tmp_path / "slow", tmp_path / "first-looked"
    slow.mkdir()
    (slow / "sleep").write_text(f"#!/bin/sh\ntouch '{looked}'\nexec /bin/sleep 2\n", encoding="utf-8")
    (slow / "sleep").chmod(0o755)

    def answer(r):
        while r["text"] == "first" and not looked.exists():
            time.sleep(0.02)
        return "sent"
    with Responder(proj, answer=answer) as ext:
        p1 = subprocess.Popen(["bash", "-c", f'. "{PKG}/agents-lib.sh"; pi_ask {PI_ROLE} command first'],
                              stdout=subprocess.PIPE, text=True,
                              env=dict(os.environ, PATH=f"{slow}{os.pathsep}{os.environ['PATH']}"))
        time.sleep(0.2)
        two = bash(proj, f"pi_ask {PI_ROLE} close")
        one = p1.communicate(timeout=60)[0]          # the old shared file: "?" after its 20 looks, about 42 s
    assert [r["kind"] for r in ext.seen] == ["command", "close"], ext.seen
    assert (one, two.stdout) == ("sent\n", "sent\n"), (one, two.stdout, two.stderr)
    assert list((proj / "state" / "pi-sessions").glob(f"{PI_ROLE}.answer*")) == []


def test_a_request_with_no_answer_is_taken_back(proj, fake_pi):
    presence(proj, fake_pi.pid)
    with Responder(proj, answer=None):
        out = bash(proj, f"pi_ask {PI_ROLE} command hello")
    assert out.stdout == "?\n" and not (proj / "state" / "pi-sessions" / f"{PI_ROLE}.request").exists(), out


@pytest.mark.parametrize("word", ["sent", "words", "busy"])
def test_next_closes_a_pi_role_through_its_extension(proj, fake_pi, word):
    """--next: a pi role is closed by its extension, never typed into; words in its editor or a turn begun since: told,
    its Board row written, not closed."""
    presence(proj, fake_pi.pid, last="The session is ready to clear and exit.")
    typed = proj / "typed.txt"
    stubs = {"tmux": f"case \"$1\" in show-options) echo {PI_ROLE} ;; display-message) {tty_of('zsh', typed)} ;; "
                     f"send-keys) {TYPED} >> '{typed}' ;; esac", "sleep": "exit 0", "osascript": "exit 0"}
    with Responder(proj, answer=word) as ext:
        out = bash(proj, f'bash "{PKG}/agents.sh" --next {PI_ROLE} %1 exit', stubs)
    log = (proj / "state" / "next.log").read_text(encoding="utf-8")
    assert out.returncode == 0 and [r["kind"] for r in ext.seen] == ["close"], (out.stderr, log)
    assert not typed.exists(), typed.read_text()
    if word == "sent":
        assert "cleared and exited - not started again" in log, log
    else:
        rows = [json.loads(line) for line in (proj / "board" / "board.jsonl").read_text().splitlines()]
        assert [r["why"] for r in rows if r.get("event") == "not-started"] == [word], rows
        assert "not closed" in log, log


@pytest.mark.parametrize("case", ["a ring", "its finish", "a ring to a Claude Code role"])
def test_the_watch_reaches_a_pi_role_through_its_extension(proj, fake_pi, case):
    """The watch: a pi role's finish and its ring sent through its extension, never typed into its pane; a pi role's
    message to an idle Claude Code role typed into that role's empty prompt; the ring once, its row on the Board."""
    presence(proj, fake_pi.pid)
    claude = []
    rows = [{"type": "session", "event": "start", "ts": at(30), "role": PI_ROLE, "session": "s1", "limit": 60}]
    if case == "a ring":
        rows.append({"type": "message", "msg": 1, "ts": at(5), "role": "ex-builder", "to": PI_ROLE, "text": "q"})
    if case == "a ring to a Claude Code role":
        (proj / "tx" / "o1.jsonl").write_text(json.dumps({"type": "system", "subtype": "turn_duration",
                                                          "timestamp": at(2)}) + "\n", encoding="utf-8")
        rows += [{"type": "session", "event": "start", "ts": at(30), "role": "ex-operator", "session": "o1"},
                 {"type": "message", "msg": 1, "ts": at(5), "role": PI_ROLE, "to": "ex-operator", "text": "a"}]
        claude = [{"name": "ex-operator", "status": "idle", "sessionId": "o1", "pid": os.getpid(), "kind": "interactive"}]
    if case != "its finish":       # its idle limit not reached
        presence(proj, fake_pi.pid, idle_min=0)
    board_rows(proj, *rows)
    typed = proj / "typed.txt"
    # %1 runs the pi role (its process's parent: this one), %2 the Claude Code role (this process; its parent's)
    prompt = r"\033[39m\342\235\257\302\240\033[2mTry\033[0m\n"
    stubs = {"tmux": "case \"$1\" in\n"
                     f" list-panes) case \"$*\" in *pane_pid*) echo '{os.getpid()} %1'; echo '{os.getppid()} %2' ;;"
                     f" *) echo '%1 {PI_ROLE} node'; echo '%2 ex-operator node' ;; esac ;;\n"
                     f" show-options) case \"$*\" in *%1*@role*) echo {PI_ROLE} ;; *%2*@role*) echo ex-operator ;; esac ;;\n"
                     f" display-message) {tty_of('node')} ;;\n"
                     f" capture-pane) printf '{prompt}' ;;\n"
                     f" send-keys) {TYPED} >> '{typed}' ;;\n"
                     " has-session) exit 0 ;;\nesac",
             "claude": f"echo '{json.dumps(claude)}'", "sleep": "exit 0", "osascript": "exit 0"}
    with Responder(proj) as ext:
        out = bash(proj, f'bash "{PKG}/agents.sh" --watch', stubs)
        again = bash(proj, f'bash "{PKG}/agents.sh" --watch', stubs)
    log = (proj / "state" / "next.log").read_text(encoding="utf-8") if (proj / "state" / "next.log").exists() else ""
    assert out.returncode == 0 and again.returncode == 0, (out.stderr, log)
    sent = [(r["kind"], r["text"]) for r in ext.seen]
    keys = typed.read_text().splitlines() if typed.exists() else []
    if case == "a ring":
        assert sent == [("command", f"the watch (not the reviewer): message #1 for you - board.py inbox --role {PI_ROLE}")]
        assert not keys, keys
    elif case == "its finish":
        assert sent == [("command", "/done-and-out")] and not keys, (sent, keys, log)
        assert (proj / "state" / f"{PI_ROLE}.finish-typed").read_text().strip() == "s1"
    else:
        assert sent == [] and len(keys) == 1 and "message #1 for you - board.py inbox --role ex-operator" in keys[0], keys
    if case != "its finish":
        rings = [json.loads(line) for line in (proj / "board" / "board.jsonl").read_text().splitlines()
                 if '"ring"' in line]
        assert [r["what"] for r in rings] == ["message #1"], rings            # once, over two passes
        assert log.count("the watch: rang it (message #1)") == 1, log


# 5. THE NIGHT RUN (item 4; MEDIUM 3) AND `claude update` (item 5; condition 12)

def test_the_night_run_closes_a_pi_role_through_its_extension(proj, fake_pi):
    """A pi role whose last line is its closing sentence, idle past the run's quiet: closed by its extension (never /clear
    or /exit typed), then counted closed by this run. Every other role absent (stub claude lists none)."""
    import datetime as dt
    presence(proj, fake_pi.pid, idle_min=10, last="The session is ready to clear and exit.")
    night = proj / "state" / "night" / dt.date.today().isoformat()
    typed = proj / "typed.txt"

    def closed(request, word):          # its extension closes it: the session ends, its presence removed
        fake_pi.kill()
        (proj / "state" / "pi-sessions" / f"{PI_ROLE}.json").unlink()
    stubs = {"tmux": f"case \"$1\" in list-panes) case \"$*\" in *pane_pid*) echo '{os.getpid()} %1' ;; "
                     f"*) echo '%1 {PI_ROLE} node' ;; esac ;; send-keys) {TYPED} >> '{typed}' ;; esac",
             "claude": "echo '[]'", "sleep": "exit 0", "caffeinate": "exit 0", "osascript": "exit 0",
             "ioreg": "echo '\"HIDIdleTime\" = 99999000000000'"}
    with Responder(proj, then=closed) as ext:
        out = bash(proj, f'bash "{PKG}/agents-morning.sh" --night', stubs, timeout=120)
    log = (night / "log.txt").read_text(encoding="utf-8")
    assert out.returncode == 0, out.stderr + log
    assert [r["kind"] for r in ext.seen] == ["close"], ext.seen
    assert f"{PI_ROLE}: its last message says it is ready to clear" in log, log
    assert f"{PI_ROLE}: not running - closed by this run (cleared, then /exit)" in log, log
    assert not typed.exists(), typed.read_text()


def test_one_list_of_a_pi_lines_parts_for_agents_sh_and_setup(tmp_path):
    """mishmeret-verifier's NOTE 3 on f9ce22e: setup_project.py built its pi line from the shipped skills alone, with no
    presence; agents.sh's (pi_start.parts) adds the project's own skills and --presence. Now both take parts(): the
    shipped skills from the folder given (setup's pin), the project's own (not its mishmeret-* links), the presence from
    a relative state_dir under the tree given - not the config's root, which setup does not run in."""
    import pi_start
    root = tmp_path / "proj"
    (root / ".claude" / "skills" / "ours").mkdir(parents=True)
    os.symlink(tmp_path, root / ".claude" / "skills" / "mishmeret-linked")
    cfg = project_config(root, state_dir="scratch/state")
    _, _, skills, presence = pi_start.parts(cfg, str(root), "/pin/mishmeret/skills")
    shipped = [s for s in skills if s.startswith("/pin/mishmeret/skills/")]
    assert shipped and skills == shipped + [str(root / ".claude" / "skills" / "ours")], skills
    assert presence == str(root / "scratch" / "state" / "pi-sessions")
    setup = open(os.path.join(PKG, "setup_project.py"), encoding="utf-8").read()
    assert "pi_start.parts(cfg, root, shipped)" in setup and "presence=presence" in setup


@pytest.mark.parametrize("all_pi", [False, True])
def test_claude_update_runs_only_when_a_role_is_run_by_claude_code(proj, all_pi):
    if all_pi:
        cfg = json.loads((proj / ".claude" / "mishmeret.json").read_text())
        for r in cfg["roles"]:
            r["runner"] = "pi"
        (proj / ".claude" / "mishmeret.json").write_text(json.dumps(cfg), encoding="utf-8")
    out = bash(proj, "any_claude && echo claude || echo none")
    assert out.stdout == ("none\n" if all_pi else "claude\n"), out.stderr


# 6. A RUNNING SESSION'S RUNNER IS ITS OWN (the reviewer's Board #29 A; notes/PLAN-LIVE-RUNNER.md; mishmeret-verifier's
# V45 LOW 1 and its NOTE 1-2 on the plan): a role the config runs by pi while a Claude Code session runs under its name

def test_runner_of_reads_the_kind_of_the_session_running_under_a_name(monkeypatch, capsys):
    rs = load("role_sessions")
    cc, pi, other = live(PI_ROLE, kind="interactive"), live(PI_ROLE), live("ex-builder", kind="interactive")
    assert [rs.runner_of(PI_ROLE, rows) for rows in ([], [other], [cc], [pi], [pi, cc], [cc, pi])] == \
        ["absent", "absent", "claude", "pi", "claude", "claude"]          # NOTE 2: a Claude Code row wins
    for rows, want in (([cc, other], "claude"), ([pi], "pi"), ([], "absent")):
        monkeypatch.setattr(rs, "running", lambda rows=rows: rows)
        assert rs.main(["--runner", PI_ROLE]) == 0 and capsys.readouterr().out == want + "\n"

    def unreadable():
        raise rs.Unreadable("claude agents exited 1")
    monkeypatch.setattr(rs, "running", unreadable)
    assert rs.main(["--runner", PI_ROLE]) == 1 and capsys.readouterr().out == "unknown\n"
    assert rs.main(["--runner"]) == 2


@pytest.mark.parametrize("case, is_pi", [("its Claude Code session", False), ("both", False), ("its pi session", True),
                                         ("none running", True), ("unreadable", True)])
def test_is_pi_follows_the_running_session_of_a_role_the_config_runs_by_pi(proj, fake_pi, case, is_pi):
    if case in ("both", "its pi session"):
        presence(proj, fake_pi.pid)
    rows = [live(PI_ROLE, kind="interactive")] if case in ("its Claude Code session", "both") else []
    claude = "exit 1" if case == "unreadable" else f"echo '{json.dumps(rows)}'"
    out = bash(proj, f"is_pi {PI_ROLE}; echo rc=$?", {"claude": claude})
    assert out.stdout.strip() == f"rc={0 if is_pi else 1}", (out.stdout, out.stderr)


def test_is_pi_reads_no_running_session_for_a_role_the_config_runs_by_claude_code(proj, tmp_path):
    calls = tmp_path / "claude-calls"
    out = bash(proj, "is_pi ex-builder; echo rc=$?", {"claude": f"echo x >> '{calls}'; echo '[]'"})
    assert out.stdout.strip() == "rc=1" and not calls.exists(), out


def test_next_reaches_a_pi_roles_claude_code_session_by_typing(proj, fake_pi):
    """V45's case: the config switched ex-architect to pi while its Claude Code session still runs. --next types /clear
    and /exit into its pane, as Claude Code's; no request is written for an extension that is not there."""
    typed = proj / "typed.txt"
    prompt = r"\033[39m\342\235\257\302\240\033[2mTry\033[0m\n"
    rows = [live(PI_ROLE, kind="interactive")]
    stubs = {"tmux": f"case \"$1\" in show-options) echo {PI_ROLE} ;; display-message) {tty_of('zsh', typed)} ;; "
                     f"capture-pane) printf '{prompt}' ;; send-keys) {TYPED} >> '{typed}' ;; esac",
             "claude": f"echo '{json.dumps(rows)}'", "sleep": "exit 0", "osascript": "exit 0"}
    with Responder(proj) as ext:
        out = bash(proj, f'bash "{PKG}/agents.sh" --next {PI_ROLE} %1 exit', stubs)
    log = (proj / "state" / "next.log").read_text(encoding="utf-8")
    keys = typed.read_text().splitlines() if typed.exists() else []
    assert out.returncode == 0 and ext.seen == [], (out.stderr, log, ext.seen)
    assert [k for k in keys if "/clear" in k or "/exit" in k] and any("/exit" in k for k in keys), (keys, log)
    assert not (proj / "state" / "pi-sessions" / f"{PI_ROLE}.request").exists()


def test_a_pi_roles_claude_code_session_is_rung_as_its_pi_session_is(proj):
    """NOTE 1 on notes/PLAN-LIVE-RUNNER.md made the ring follow the session a message reaches; since #124 every session
    is rung, so a config-pi role's Claude Code session is rung as its pi session is."""
    bd = load("board")
    cc = live(PI_ROLE, kind="interactive")
    (proj / "tx" / "s1.jsonl").write_text(json.dumps({"type": "system", "subtype": "turn_duration",
                                                      "timestamp": at(2)}) + "\n", encoding="utf-8")
    board_rows(proj, {"type": "session", "event": "start", "ts": at(30), "role": PI_ROLE, "session": "s1"},
               {"type": "message", "msg": 1, "ts": at(5), "role": "ex-builder", "to": PI_ROLE, "text": "q"})
    assert [w for _, w, _ in bd.rings(live=[cc])] == ["message #1"]             # its Claude Code session: rung
    assert [w for _, w, _ in bd.rings(live=[live(PI_ROLE)])] == ["message #1"]  # its pi session: rung
