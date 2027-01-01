"""The Board, its page, its hook and the status line, moved from Girsa's tests/test_pipeline_logic.py at 2aba11b0 (its history there). A placeholder project
(tests/conftest.py): its roles are Girsa's shapes under the prefix "ex-"."""
import contextlib
import json
import os
import sys

import pytest

from conftest import PKG, REPO  # noqa: F401  (REPO: the placeholder project's root, written by the fixture)

# A PAGE'S LOAD UNDER A LOADED MACHINE (#379: the frozen gate's run, other suites beside it, timed out at playwright's
# 30 s on the scratch Board's "load"; alone, about 1 s): a wider limit, not a lighter event - the corner tests measure
# the laid-out page, so they wait for its whole load. The landing's two gates in parallel add to that load.
PAGE_LOAD_MS = 120_000


def test_the_board_takes_a_roles_question_and_hands_back_the_reviewers_answer(tmp_path, monkeypatch):
    """The reviewer, 2026-10-09: "we need a special screen where each agent can supply answers to my questions and present
    decisions to me. it does not work to have them flow past in each window". .claude/board/board.py: a role asks (a
    question, or a decision with options, a recommendation, links and mock-up images), the reviewer answers on the page,
    the role reads the answer; an append-only record, every event a line. Placeholder questions in a temporary board."""
    import importlib.util
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    spec = importlib.util.spec_from_file_location("board", os.path.join(PKG, "board.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    pic = tmp_path / "mock.png"
    pic.write_bytes(b"\x89PNG placeholder")
    one = bd.ask("ex-builder", "Placeholder decision", "Today: X.", "decision",
                 ["a=Do Y | the page shows Y", "b=Leave it"], "a", ["http://127.0.0.1:8421/entry/1"], [str(pic)])
    two = bd.ask("ex-verifier", "Placeholder question")
    assert (one["id"], two["id"]) == (1, 2)
    for refused in (lambda: bd.ask("ex-nobody", "x"), lambda: bd.set_status("ex-nobody", "idle"),
                    lambda: bd.hold("ex-nobody", "x"), lambda: bd.landed("ex-nobody", "- x")):
        with pytest.raises(ValueError, match="unknown role 'ex-nobody': one of ex-operator, "):
            refused()
    assert one["options"] == [{"key": "a", "label": "Do Y", "detail": "the page shows Y"},
                              {"key": "b", "label": "Leave it", "detail": ""}]
    for bad in (dict(role="someone", title="t"), dict(role="ex-builder", title=" "),
                dict(role="ex-builder", title="t", options=["a=x"], recommend="z"),
                dict(role="ex-builder", title="t", options=["=no key"]),
                dict(role="ex-builder", title="t", images=[str(tmp_path / "nothing.png")]),
                dict(role="ex-builder", title="t", links=["javascript:alert(1)"])):    # a link is a web address only
        try:
            bd.ask(**bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad}")
    bd.answer(1, "a", "placeholder note")
    bd.withdraw(2, "no longer needed")
    got = bd.items()
    assert got[1]["answer"]["answer"] == "a" and got[1]["answer"]["note"] == "placeholder note"
    assert got[2]["withdrawn"]["why"] == "no longer needed" and got[2]["answer"] is None
    assert "answered: a - Do Y" in bd.describe(got[1])
    lines = (tmp_path / "board" / "board.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(x)["type"] for x in lines] == ["item", "item", "answer", "withdraw"]     # append-only
    assert bd.main(["wait", "1", "--timeout", "1"]) == 0
    page = open(os.path.join(PKG, "board_server.py"), encoding="utf-8").read()
    assert "filter(l => /^https?:" in page, "the page draws only http(s) links, whatever the record holds"


def _scratch_board(tmp_path, monkeypatch):
    import importlib.util
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    spec = importlib.util.spec_from_file_location("board", os.path.join(PKG, "board.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    return bd


def test_a_relayed_answer_keeps_the_pages_rule_and_says_it_was_relayed(tmp_path, monkeypatch, capsys):
    """notes/PLAN-AUDIT-FIXES.md, item 1: `board.py answer` (a role relaying what the reviewer said in its pane) went over
    an answered item with no word and took an answer to a withdrawn one; the record told a relay only by its note. The
    page's rule is board.answer's now: an answered item takes a new answer only with --change, the earlier one kept; a
    withdrawn or missing item none; the relay is recorded and said. Placeholder questions."""
    bd = _scratch_board(tmp_path, monkeypatch)
    one, two = bd.ask("ex-builder", "Placeholder?", options=["a=Yes", "b=No"]), bd.ask("ex-builder", "Second?")
    bd.withdraw(two["id"], "placeholder")
    assert bd.main(["answer", "1", "--answer", "a"]) == 0
    assert "answered: a - Yes" in capsys.readouterr().out and bd.items()[1]["answer"]["via"] == "command"
    assert bd.main(["answer", "1", "--answer", "b"]) == 2
    assert "is answered (a): a new answer is a change (--change)" in capsys.readouterr().err
    assert bd.items()[1]["answer"]["answer"] == "a"
    assert bd.main(["answer", "1", "--answer", "b", "--change"]) == 0
    assert "(relayed by command)" in capsys.readouterr().out
    got = bd.items()[1]
    assert got["answer"]["answer"] == "b" and [x["answer"] for x in got["earlier"]] == ["a"]
    for item, why in ((2, "#2 is withdrawn"), (9, "no item 9")):
        assert bd.main(["answer", str(item), "--answer", "x", "--change"]) == 2 and why in capsys.readouterr().err
    lines = (tmp_path / "board" / "board.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(x)["type"] for x in lines].count("answer") == 2, "nothing written for a refused answer"


def test_a_roles_session_writes_to_the_board_only_as_itself(tmp_path, monkeypatch, capsys):
    """notes/PLAN-AUDIT-FIXES.md, item 3, by WRITE THE ENUMERATION DOWN (girsa-verifier's question 2 a): every command
    that writes as --role (board.AS_ROLE) is refused under another role's session and taken under its own; unset - the
    night run, the reviewer's terminal - it is taken. And every command is classed: a new one in none of the three
    lists fails here. Placeholder Board."""
    bd = _scratch_board(tmp_path, monkeypatch)
    me, other = "ex-builder", "ex-verifier"
    msg = tmp_path / "text.txt"
    msg.write_text("placeholder", encoding="utf-8")

    def forms(role):
        """Each AS_ROLE command as `role`, in an order each can run (the hold before its release, a send to `me` before
        its done)."""
        n = len(bd.messages()) + 1
        return {"ask": ["ask", "--role", role, "--title", "placeholder"],
                "status": ["status", "--role", role, "--now", "placeholder"],
                "plan": ["plan", "--role", role, "--effort", "placeholder", "--step", "now=placeholder"],
                "hold": ["hold", "--role", role, "--why", "placeholder"],
                "release": ["release", "--role", role],
                "finished": ["finished", "--role", role, "--summary", "- placeholder", "--session", "s-" + role],
                "qa": ["qa", "--role", role, "--question", "placeholder?", "--answer", "placeholder"],
                "qa-more": ["qa-more", "1", "--role", role, "--answer", "placeholder"],
                "send": ["send", "--role", role, "--to", other if role == me else me, "--text-file", str(msg)],
                "done": ["done", str(n - 1), "--role", role],
                "not-started": ["not-started", "--role", role, "--why", "twice"],
                "ring": ["ring", "--role", role, "--what", "message #1"],
                "miss": ["miss", "--role", role, "--rule", "none", "--text-file", str(msg)]}
    assert set(forms(me)) == set(bd.AS_ROLE), "one form per writing command"
    choices = bd.parser()._subparsers._group_actions[0].choices
    assert sorted(choices) == sorted(bd.AS_ROLE + bd.READS + bd.NO_ROLE) and \
        len(set(bd.AS_ROLE + bd.READS + bd.NO_ROLE)) == len(choices), "every command classed, once"
    bd.main(["qa", "--role", other, "--question", "seed?", "--answer", "seed"])     # the Q&A qa-more follows up
    monkeypatch.setenv("CLAUDE_CODE_AGENT", me)
    for cmd in bd.AS_ROLE:
        before = len(bd.read_events())
        assert bd.main(forms(other)[cmd]) == 2, cmd
        assert f"this session is {me}: it writes to the Board as itself, not as '{other}'" in capsys.readouterr().err
        assert len(bd.read_events()) == before, f"{cmd}: nothing written"
    for cmd in bd.AS_ROLE:
        if cmd == "done":
            monkeypatch.delenv("CLAUDE_CODE_AGENT")
            bd.main(["send", "--role", other, "--to", me, "--text", "for done"])
            monkeypatch.setenv("CLAUDE_CODE_AGENT", me)
        assert bd.main(forms(me)[cmd]) == 0, (cmd, capsys.readouterr().err)
    monkeypatch.delenv("CLAUDE_CODE_AGENT")
    monkeypatch.setenv("MISHMERET_ROLE", me)                # Mishmeret's own name for it (config.session_role)
    assert bd.main(["status", "--role", other, "--now", "by MISHMERET_ROLE: refused"]) == 2
    assert f"this session is {me}: it writes to the Board as itself" in capsys.readouterr().err
    monkeypatch.delenv("MISHMERET_ROLE")
    assert bd.main(["status", "--role", other, "--now", "unset: taken"]) == 0


def test_a_hold_is_its_sessions_while_its_process_runs(tmp_path, monkeypatch, capsys):
    """notes/PLAN-HOLD-SESSION.md (the first project, 2026-11-08 15:34: a session with no session id released the Claude
    Code operator's hold of 15:28 mid-gate). A hold records its session, its claude process and that process's start;
    while the process runs - the same id started at the same time (girsa-verifier's MEDIUM 1: ids are reused) - another
    session of the role, or a command with no session, is refused its hold and its release; the session itself is not.
    A gone session's hold is taken over or freed, and said; a hold with no session goes by role, as before. Placeholder
    sessions and processes."""
    import subprocess
    bd = _scratch_board(tmp_path, monkeypatch)
    role, a, b = "ex-operator", "aaaaaaaa-1111", "bbbbbbbb-2222"

    def as_(session, pid):
        for var, value in (("CLAUDE_CODE_SESSION_ID", session), ("CLAUDE_PID", pid and str(pid))):
            monkeypatch.setenv(var, value) if value else monkeypatch.delenv(var, raising=False)

    def run(*cmd):
        rc = bd.main(list(cmd))
        return rc, capsys.readouterr()
    hold, release = ("hold", "--role", role, "--why", "a placeholder landing"), ("release", "--role", role)
    as_(a, os.getpid())
    got = bd.hold(role, "A's landing")
    assert (got["session"], got["pid"], got["started"]) == (a, os.getpid(), bd._started(os.getpid())), got
    assert got["started"], "ps gave this process's start"
    refused = f"main is held by ex-operator's session aaaaaaaa since {got['ts']} (A's landing), its process alive"
    for session, pid in ((b, os.getpid()), (None, None)):     # another session; THE 11-08 CASE, no session at all
        as_(session, pid)
        for cmd in (hold, release):                            # in the record's own order: a hold, then a release
            rc, out = run(*cmd)
            assert rc == 2 and refused in out.err, (session, cmd, out)
    assert bd.held()["session"] == a
    as_(a, os.getpid())                                       # the session itself: a hold again, and its release
    assert run(*hold)[0] == 0 and run(*release)[0] == 0 and bd.held() is None
    # A's process gone: B takes the hold over, said; B's gone too: a command with no session frees it, said
    procs = [subprocess.Popen(["sleep", "30"]) for _ in range(2)]
    as_(a, procs[0].pid)
    bd.hold(role, "A's landing, again")
    procs[0].kill()
    procs[0].wait()
    as_(b, procs[1].pid)
    rc, out = run(*hold)
    assert rc == 0 and "taken over from session aaaaaaaa, whose process is gone" in out.out, out
    procs[1].kill()
    procs[1].wait()
    as_(None, None)
    rc, out = run(*release)
    assert rc == 0 and "main released - the hold of session bbbbbbbb, whose process is gone" in out.out, out
    # THE ID REUSED: alive, but started at another time - a gone session's
    as_(a, os.getpid())
    monkeypatch.setattr(bd, "_started", lambda pid: "Mon Jan  1 00:00:00 2001")
    bd.hold(role, "A's landing, on an id since reused")
    monkeypatch.undo()
    bd = _scratch_board(tmp_path, monkeypatch)
    as_(b, os.getpid())
    rc, out = run(*hold)
    assert rc == 0 and "taken over from session aaaaaaaa" in out.out, out
    assert run(*release)[0] == 0
    # no session on either side: by role, as before - a hold, a hold again, a release
    as_(None, None)
    assert [run(*cmd)[0] for cmd in (hold, hold, release)] == [0, 0, 0]


def test_the_reviewer_can_change_an_answer_on_the_board(tmp_path, monkeypatch):
    """The reviewer, 2026-10-11: "change #13 answer to B. no option to do that on the board". An answered item takes a
    new answer from the page only when the page asks for a change; the earlier answer is kept and said; a withdrawn item
    is never answered. Placeholder questions in a temporary board, through the page's own route."""
    import importlib.util
    import threading
    import urllib.request
    import urllib.error
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    bd = bs.board
    one = bd.ask("ex-builder", "Placeholder decision", "", "decision", ["a=Do Y", "b=Do Z"], "a")
    two = bd.ask("ex-verifier", "Placeholder question")
    srv = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]

    said = []

    def post(body):
        req = urllib.request.Request(f"http://127.0.0.1:{port}/api/answer", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json", "Origin": f"http://127.0.0.1:{port}"})
        try:
            return urllib.request.urlopen(req, timeout=5).status
        except urllib.error.HTTPError as e:
            said.append(e.read().decode("utf-8"))
            return e.code
    try:
        assert post({"id": one["id"], "answer": "a"}) == 200
        assert post({"id": one["id"], "answer": "b"}) == 409, "an answered item is not answered again unasked"
        # the page's own way, never the command's flag (girsa-verifier's LOW 1 on the build; girsa-operator's "B")
        assert said[-1] == "#1 is answered (a): Change answer gives it a new one", said
        assert bd.items()[one["id"]]["answer"]["answer"] == "a"
        assert post({"id": one["id"], "answer": "b", "note": "on second thought", "change": True}) == 200
        got = bd.items()[one["id"]]
        assert got["answer"]["answer"] == "b" and [x["answer"] for x in got["earlier"]] == ["a"]
        bd.withdraw(two["id"], "no longer needed")
        assert post({"id": two["id"], "answer": "x", "change": True}) == 409, "a withdrawn item is never answered"
        assert post({"id": 99, "answer": "x", "change": True}) == 409
    finally:
        srv.shutdown()
    page = open(os.path.join(PKG, "board_server.py"), encoding="utf-8").read()
    assert "data-change=" in page and "body.change = true" in page and "Changed from" in page


@pytest.mark.parametrize("case", ["mem", "the project's own", "the project's own missing"])
def test_the_boards_pages_name_its_icon_and_the_server_serves_it(tmp_path, monkeypatch, case):
    """The tab's icon (the reviewer: "girsa and mishmeret needfavicons [need favicons]"; the first project's Board #249 B, made by
    girsa-ui-steward: mem, white on slate): both pages link /favicon.png, served as the file's own bytes - Mishmeret's
    mem, or the project's own when its config's `favicon` names one (notes/PLAN-FAVICON.md: Girsa's request, Mishmeret's
    Board #5 A). A named icon that is not there stops the server at its start, naming it - never mem in its place. The
    link's address carries the bytes' hash, `?v=`, so a browser that keeps a tab's icon by its address meets a new one
    when the icon changes (notes/PLAN-FAVICON-ADDRESS.md: Girsa's request, Board #11 A); the route serves the icon
    whatever the query, the bare address too."""
    import hashlib
    import importlib.util
    import threading
    import urllib.request
    from conftest import write_project
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    icon = os.path.join(PKG, "favicon.png")
    if case != "mem":
        icon = str(tmp_path / "p" / ".mishmeret" / "icon.png")
        if case == "the project's own":
            os.makedirs(os.path.dirname(icon))
            with open(icon, "wb") as fh:
                fh.write(b"\x89PNG\r\n\x1a\n" + b"the project's own icon")
        monkeypatch.setenv("MISHMERET_CONFIG", write_project(tmp_path / "p", favicon=".mishmeret/icon.png"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    if case == "the project's own missing":
        with pytest.raises(FileNotFoundError) as e:
            spec.loader.exec_module(bs)
        assert icon in str(e.value)
        return
    spec.loader.exec_module(bs)
    with open(icon, "rb") as fh:
        want = fh.read()
    address = f"/favicon.png?v={hashlib.sha1(want).hexdigest()[:12]}"
    link = f'<link rel="icon" type="image/png" href="{address}">'
    assert link in bs.PAGE and link in bs.MOCKUPS, (link, bs.PAGE[:400])
    srv = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        page = urllib.request.urlopen(f"http://127.0.0.1:{srv.server_address[1]}/", timeout=10).read().decode()
        assert link in page                                     # the page served, not only the module's copy
        for path in (address, "/favicon.png"):
            got = urllib.request.urlopen(f"http://127.0.0.1:{srv.server_address[1]}{path}", timeout=10)
            body = got.read()
            assert got.status == 200 and got.headers["Content-Type"] == "image/png" and body == want, path
    finally:
        srv.shutdown()
    assert body.startswith(b"\x89PNG")


def test_the_board_answer_is_not_sent_again_while_it_is_the_same(tmp_path, monkeypatch):
    """M07's smaller items (notes/PLAN-KNOWN-GAPS.md, item 13): /api/board sent the whole record every 5 s - 1.5 MB in
    the first project - for the page to parse and compare whole. The page sends the hash of the answer it holds; the
    same answer is a 204 with no body, a changed one the answer and its new hash. Placeholder Board."""
    import importlib.util
    import threading
    import urllib.request
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    bs.board.ask("ex-builder", "Placeholder question")
    srv = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    get = lambda have: urllib.request.urlopen(f"http://127.0.0.1:{srv.server_address[1]}/api/board?have={have}",
                                              timeout=10)
    # ONE BUILD SHARED BY THE TABS (notes/PLAN-BOARD-READ.md, item 2): kept while the record and Live's read are the
    # same, 5 s at most; a row written or a new read of the sessions builds anew (the architect's condition 4)
    built, view = [], bs.board_view
    monkeypatch.setattr(bs, "board_view", lambda: built.append(1) or view())
    try:
        first = get("")
        tag, body = first.headers["X-Board-Hash"], first.read()
        assert first.status == 200 and json.loads(body)["items"] and len(tag) == 40, (first.status, tag)
        assert first.headers["X-Frame-Options"] == "DENY", "another site's page may not hold the Board's"
        again = get(tag)
        assert again.status == 204 and again.read() == b"", "the same answer: nothing sent"
        assert get("").read() == body and len(built) == 1, "another tab's poll: the same build"
        bs.board.ask("ex-verifier", "A second placeholder question")
        changed = get(tag)
        assert changed.status == 200 and changed.headers["X-Board-Hash"] != tag and len(json.loads(changed.read())["items"]) == 2
        assert len(built) == 2, "a row written: built anew"
        bs.LIVE.at = 0                       # Live's next get() reads the sessions again
        get("")
        assert len(built) == 3, "a new read of the sessions: built anew"
        bs.ANSWER["at"] -= bs.Live.EVERY
        get("")
        assert len(built) == 4, "older than Live.EVERY: built anew"
    finally:
        srv.shutdown()
    page = open(os.path.join(PKG, "board_server.py"), encoding="utf-8").read()
    assert 'fetch("/api/board?have=" + last)' in page, "the page asks with its hash"
    # a forced refresh (an answer, a defer, the load) draws on a 204 from what it holds (girsa-verifier's LOW 1)
    assert "if (r.status === 204) { if (!force) return; }" in page


def test_the_board_folder_keeps_one_old_log_and_a_months_session_records(tmp_path, monkeypatch):
    """M07's smaller items (notes/PLAN-KNOWN-GAPS.md, item 12): server.log and sessions/ only grew - 5.5 MB and 800
    files in the first project. At the server's start: a log over LOG_LIMIT moves to server.log.1 (one kept); a
    record, its lock or a leftover not written in SESSION_DAYS is removed, a newer one kept. Placeholder Board."""
    import importlib.util
    import time
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    sessions = tmp_path / "board" / "sessions"
    sessions.mkdir(parents=True)
    old = time.time() - (bs.board.SESSION_DAYS + 1) * 86400
    for name, when in (("old.json", old), ("old.json.lock", old), ("old.json.9.tmp", old), ("new.json", None),
                       ("new.json.lock", None)):
        (sessions / name).write_text("{}", encoding="utf-8")
        if when:
            os.utime(sessions / name, (when, when))
    log = tmp_path / "board" / "server.log"
    log.write_bytes(b"x" * (bs.LOG_LIMIT + 1))
    (tmp_path / "board" / "server.log.1").write_bytes(b"older")

    class Stub:
        def __init__(self, *a):
            pass

        def serve_forever(self):
            pass
    monkeypatch.setattr(bs, "ThreadingHTTPServer", Stub)
    bs.main(["--port", "0"])
    assert sorted(os.listdir(sessions)) == ["new.json", "new.json.lock"]
    assert not log.exists() and (tmp_path / "board" / "server.log.1").stat().st_size == bs.LOG_LIMIT + 1
    log.write_bytes(b"small")
    bs.main(["--port", "0"])
    assert log.read_bytes() == b"small", "a log under the limit stays"


def test_the_boards_page_listens_on_this_mac_alone(tmp_path, monkeypatch):
    """The full audit's 7m-5 (notes/PLAN-BLOCKING-TESTS.md; TUTORIAL.md's word): the address that the server itself binds
    is this machine's own. Behind it stand only the Host and Origin checks, which read what the caller writes."""
    import importlib.util
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    bound = []

    class Bound(bs.ThreadingHTTPServer):        # a real socket, asked where it listens, and closed
        def serve_forever(self):
            bound.append(self.socket.getsockname()[0])
            self.server_close()
    monkeypatch.setattr(bs, "ThreadingHTTPServer", Bound)
    bs.main(["--port", "0"])
    assert bound == ["127.0.0.1"]


def test_the_board_takes_answers_only_from_its_own_page_and_only_as_a_json_object(tmp_path, monkeypatch):
    """The Mishmeret audit's items 8 and 18 (2026-11-01): the guard that keeps another website the reviewer visits from
    answering a role's question had no test - switched off, every test passed; and a JSON list sent to either route
    dropped the connection (AttributeError). Another Origin, another Host, or a body not sent as JSON is refused and the
    item stays open; a list is refused with each route's own code."""
    import importlib.util
    import threading
    import urllib.request
    import urllib.error
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    bd = bs.board
    one = bd.ask("ex-builder", "Placeholder question")
    srv = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    own = {"Content-Type": "application/json", "Origin": f"http://127.0.0.1:{port}"}

    def post(route, body, **headers):
        req = urllib.request.Request(f"http://127.0.0.1:{port}{route}", data=json.dumps(body).encode(),
                                     headers={**own, **headers})
        try:
            return urllib.request.urlopen(req, timeout=5).status
        except urllib.error.HTTPError as e:
            return e.code
    try:
        answer = {"id": one["id"], "answer": "placeholder"}
        for headers in ({"Origin": "http://evil.example"}, {"Content-Type": "text/plain"}, {"Host": "evil.example"}):
            assert post("/api/answer", answer, **headers) == 403, headers
            assert bd.items()[one["id"]]["answer"] is None, headers
        assert post("/api/defer", []) == 409 and post("/api/answer", []) == 400
        assert post("/api/answer", answer) == 200, "the page's own answer is still taken"
    finally:
        srv.shutdown()


def test_a_cut_off_line_in_the_record_stops_no_board_command(tmp_path, monkeypatch, capsys):
    """The Mishmeret audit's item 7: a write cut off mid-line (power loss, a full disk) made every later read raise -
    every command, every landing's hold and the page. The line is skipped and named; the next event starts a line of its
    own; nothing is rewritten. A temporary board."""
    import importlib.util
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    spec = importlib.util.spec_from_file_location("board", os.path.join(PKG, "board.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    one = bd.ask("ex-builder", "Placeholder question")
    with open(bd._path(), "a", encoding="utf-8") as fh:
        fh.write('{"type": "item", "id"')
    assert [e["id"] for e in bd.read_events()] == [one["id"]]
    assert "line 2 of" in capsys.readouterr().err
    two = bd.ask("ex-verifier", "Another placeholder question")
    lines = open(bd._path(), encoding="utf-8").read().splitlines()
    assert lines[1] == '{"type": "item", "id"' and json.loads(lines[2])["id"] == two["id"]
    assert [e["id"] for e in bd.read_events()] == [one["id"], two["id"]]


def test_a_long_lived_reader_parses_the_record_again_only_when_it_changed(tmp_path, monkeypatch):
    """The audit's Should fix 3 (notes/PLAN-BOARD-READ.md; the architect's #739, #748): the page's server and `wait`
    read the record again every 5 s; the parse is kept by role_usage._parsed's rule and done again only when the file's
    size or mtime changed - a record with a half-written last row parsed but not kept, a row another process wrote
    counted by _append, a record edited, replaced or cut parsed anew, and the rows unchanged by the view and wait's
    reads. A temporary board, placeholder roles."""
    import importlib.util
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    bd, path = bs.board, bs.board._path()
    monkeypatch.setattr(bs.LIVE, "get", lambda: {})
    whole = lambda: [json.loads(ln) for ln in open(path, encoding="utf-8") if ln.strip()]
    parsed = []
    real = bd._events
    monkeypatch.setattr(bd, "_events", lambda lines, *a: parsed.append(1) or real(lines, *a))
    one = bd.ask("ex-builder", "Placeholder question   with a line separator")
    bd.send("ex-builder", "ex-verifier", "a placeholder message")
    assert bd.read_events() == whole() and len(whole()) == 2
    parsed.clear()
    bd.read_events()
    assert parsed == [], "unchanged: not parsed again"
    bd.send("ex-verifier", "ex-builder", "an answer")
    assert bd.read_events() == whole() and parsed == [1], "_append's read: kept; the read after its row: once"
    # a caller's change to the list it was given does not reach the next read
    bd.read_events().append({"type": "x"})
    assert bd.read_events() == whole()
    # a row half written: the record parsed, the half skipped, and not kept - the next read parses it again
    row = json.dumps({"type": "message", "msg": 9, "ts": "2026-12-15T23:00:00+02:00", "role": "ex-builder",
                      "to": "ex-verifier", "text": "half"})
    held = bd.read_events()
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(row[:20])
    parsed.clear()
    assert bd.read_events() == held and len(held) == 3 and bd.read_events() == held and parsed == [1, 1]
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(row[20:] + "\n")
    assert bd.read_events() == whole() and bd.read_events()[-1]["text"] == "half"
    # numbered from the kept parse, a row another process wrote counted (condition 1)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(dict(json.loads(row), msg=10, text="another process's")) + "\n")
    assert bd.send("ex-builder", "ex-verifier", "next")["msg"] == 11
    # an edit in place of a row already kept: parsed anew, the edit read
    assert bd.read_events()[-1]["text"] == "next"
    text = open(path, encoding="utf-8").read()
    with open(path, "r+", encoding="utf-8") as fh:
        fh.write(text.replace('"next"', '"edited and longer"'))
    assert bd.read_events() == whole() and bd.read_events()[-1]["text"] == "edited and longer"
    # a record replaced, its size the same, or cut: parsed anew
    text = open(path, encoding="utf-8").read()
    with open(path + ".new", "w", encoding="utf-8") as fh:
        fh.write(text.replace("Placeholder question", "Placeholder answerer"))
    os.replace(path + ".new", path)
    assert bd.read_events() == whole() and "Placeholder answerer" in json.dumps(bd.read_events())
    rows = open(path, encoding="utf-8").read().split("\n")      # not splitlines(): row 1 holds U+2028
    with open(path, "r+", encoding="utf-8") as fh:
        fh.truncate(len((rows[0] + "\n" + rows[1] + "\n").encode("utf-8")))
    assert bd.read_events() == whole() and len(bd.read_events()) == 2
    # the rows are shared: the view, and wait's items() and describe(), change none (condition 3)
    bd.send("ex-builder", "ex-verifier", "more")
    before = json.dumps(bd.read_events(), sort_keys=True)
    view = bs.board_view()
    bd.describe(bd.items()[one["id"]])
    assert json.dumps(bd.read_events(), sort_keys=True) == before
    bs.role_usage._CACHE.pop(path)                     # a fresh process's read
    assert json.dumps(bs.board_view(), sort_keys=True) == json.dumps(view, sort_keys=True)


def test_the_board_keeps_the_reviewers_own_questions_and_the_answers(tmp_path, monkeypatch, capsys):
    """The reviewer, 2026-10-13: "create another sub-board for my questions and agents answers - so they won't scroll
    away. if i ask the q in the session, each agent should copy the q and a to the board, and point me there with a quick
    summary in the session". board.py qa / qa-more: numbered on their own, follow-ups kept in order, the link printed for
    the pane; the page's "Your questions" view and its #qa-N link. Placeholder questions in a temporary board."""
    import importlib.util
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    spec = importlib.util.spec_from_file_location("board", os.path.join(PKG, "board.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    bd.ask("ex-builder", "Placeholder decision")                   # an item does not take a Q&A number
    one = bd.qa("ex-verifier", "Placeholder question?", "Placeholder answer.", ["http://127.0.0.1:8420/entry/1"])
    assert one["qa"] == 1
    ans = tmp_path / "answer.txt"
    ans.write_text("A longer placeholder answer,\non two lines.", encoding="utf-8")
    assert bd.main(["qa", "--role", "ex-builder", "--question", "Second placeholder?", "--answer-file", str(ans)]) == 0
    assert "http://127.0.0.1:1/#qa-2" in capsys.readouterr().out, "the pane is given the link"
    assert bd.main(["qa-more", "1", "--role", "ex-verifier", "--question", "And then?", "--answer", "Then this."]) == 0
    bd.qa_more(1, "ex-architect", "A further placeholder note.")
    got = bd.qas()
    assert sorted(got) == [1, 2] and got[2]["answer"] == "A longer placeholder answer,\non two lines."
    assert [(m["role"], m["question"], m["answer"]) for m in got[1]["more"]] == \
        [("ex-verifier", "And then?", "Then this."), ("ex-architect", "", "A further placeholder note.")]
    for bad in (lambda: bd.qa("someone", "q", "a"), lambda: bd.qa("ex-builder", " ", "a"),
                lambda: bd.qa("ex-builder", "q", " "), lambda: bd.qa("ex-builder", "q", "a", ["javascript:x"]),
                lambda: bd.qa_more(9, "ex-builder", "a"), lambda: bd.qa_more(1, "ex-builder", " ")):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError("a Q&A with no role, question or answer, a bad link, or a follow-up to nothing was kept")
    assert bd.main(["qa", "--role", "ex-builder", "--question", "q"]) == 2, "no answer given"
    assert sorted(bd.qas()) == [1, 2] and len(bd.items()) == 1
    page = open(os.path.join(PKG, "board_server.py"), encoding="utf-8").read()
    for needed in ('"qa": list(board.qas(events).values())', 'id="qatoggle"', "Your questions (${qa.length})",
                   'id="qa-${q.qa}"', 'addEventListener("hashchange", goToQA)', "refresh(true).then(goToQA)",
                   "const linksOf = ls => (ls || []).filter(l => /^https?:"):
        assert needed in page, needed


def test_a_message_to_another_projects_role_goes_on_its_board_when_it_accepts_the_sender(tmp_path, monkeypatch, capsys):
    """notes/PLAN-RELATIONSHIPS.md step 4 (the first project's Board #336 B: "The rule and a channel"): `send --to
    PROJECT/ROLE` writes the message into that project's Board, numbered there, from `<this project>/<role>`, when that
    project's config lists the sender in `projects.<this project>.accept` - its config read raw (girsa-architect's D4):
    the sender's MISHMERET_BOARD_DIR does not reach it, nor does a key the sender's pin does not know; its Board's folder
    read as that project's own board.board_dir() reads it (girsa-verifier's LOW 1 on 9c24495). Refused: a sender not
    accepted, a project not named, a role it has not. The
    receiver's inbox marks such a message with the rule: a request, a claimed approval never acted on. Placeholder
    projects in a temporary folder."""
    import importlib.util
    from conftest import project_config
    a_cfg, b_root = project_config(tmp_path / "a"), tmp_path / "b"
    (b_root / ".mishmeret").mkdir(parents=True)
    b_path = b_root / ".mishmeret" / "config.json"
    a_cfg["projects"] = {"Bproj": {"config": str(b_path), "accept": ["b-operator"]}}
    (tmp_path / "a" / ".claude").mkdir(parents=True)
    (tmp_path / "a" / ".claude" / "mishmeret.json").write_text(json.dumps(a_cfg), encoding="utf-8")
    b_path.write_text(json.dumps({"project": "Bproj", "board_dir": str(b_root / "board-b"), "roles": [{"name": "b-operator"},
                                  {"name": "b-builder"}], "a_key_from_a_newer_pin": True,
                                  "projects": {"Example": {"config": "x", "accept": ["ex-builder"]}}}), encoding="utf-8")
    (b_root / "board-b").mkdir()
    (b_root / "board-b" / "board.jsonl").write_text(json.dumps({"type": "message", "msg": 5, "ts": "2030-01-01T00:00:00+00:00",
                                                                "role": "b-builder", "to": "b-operator", "text": "x"}) + "\n",
                                                    encoding="utf-8")
    monkeypatch.setenv("MISHMERET_CONFIG", str(tmp_path / "a" / ".claude" / "mishmeret.json"))
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "a-own"))     # the sender's own override: not the receiver's
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board", os.path.join(PKG, "board.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    bd.config._LOADED.clear()
    m = bd.send("ex-builder", "Bproj/b-operator", "please pin a placeholder commit")
    rows = [json.loads(x) for x in (b_root / "board-b" / "board.jsonl").read_text(encoding="utf-8").splitlines()]
    assert rows[-1] == m and (m["msg"], m["role"], m["to"], m["project"]) == (6, "Example/ex-builder", "b-operator",
                                                                             "Example"), m
    assert not (tmp_path / "a-own" / "board.jsonl").exists(), "nothing on the sender's own Board"
    for sender, to, said in (("ex-verifier", "Bproj/b-operator", "would have to list ex-verifier"),
                             ("ex-builder", "Cproj/c-operator", "names no project 'Cproj'"),
                             ("ex-builder", "Bproj/b-nobody", "has no role 'b-nobody'")):
        with pytest.raises(ValueError, match=said):
            bd.send(sender, to, "x")
    with pytest.raises(ValueError, match="another project's Board takes a message, not a verdict"):   # item 6
        bd.send("ex-builder", "Bproj/b-operator", "x", "READY TO LAND", "0" * 40)
    assert len((b_root / "board-b" / "board.jsonl").read_text(encoding="utf-8").splitlines()) == 2, "none refused written"
    assert bd.main(["send", "--role", "ex-builder", "--to", "Bproj/b-operator", "--text", "a second"]) == 0
    out = capsys.readouterr().out                    # Bproj has no state_dir: its watch does not ring - the copy
    assert "message #7 to Bproj/b-operator kept on Bproj's Board - Bproj's watch does not ring: now send it" in out, out
    # an old text (Board #202 A): that project's Board is the one asked
    assert bd.main(["send", "--role", "ex-builder", "--to", "Bproj/b-operator", "--text", "a second"]) == 2
    assert " to b-operator on their Board, word for word" in capsys.readouterr().err
    # ONE DOORBELL PER RECEIVER (notes/PLAN-CROSS-SEND.md; the audit's Should fix 1): Bproj's watch ringing - its
    # rings.txt under a relative state_dir, fresh - the ring is the doorbell, a SendMessage only an urgent pointer
    raw = json.loads(b_path.read_text(encoding="utf-8"))
    b_path.write_text(json.dumps(dict(raw, state_dir="scratch/watch")), encoding="utf-8")
    rings = b_root / "scratch" / "watch" / "rings.txt"
    rings.parent.mkdir(parents=True)
    rings.write_text("", encoding="utf-8")
    assert bd.config.other_project("Bproj")["rings"] == str(rings)
    assert bd.main(["send", "--role", "ex-builder", "--to", "Bproj/b-operator", "--text", "a third"]) == 0
    out = capsys.readouterr().out
    assert "kept on Bproj's Board - send nothing more: Bproj's watch rings it into b-operator's session" in out, out
    assert bd.main(["send", "--role", "ex-builder", "--to", "Bproj/b-operator", "--text", "URGENT: a fourth"]) == 0
    assert "urgent: now SendMessage b-operator \"URGENT: message #9 on Bproj's Board\"" in capsys.readouterr().out
    # its receiver in a fence: no SendMessage reaches it (notes/PLAN-FENCE-HOMES.md, 47)
    b_path.write_text(json.dumps(dict(raw, state_dir="scratch/watch", fence={"hand": ["b-operator"],
                                                                            "roles": ["b-operator"]})), encoding="utf-8")
    assert bd.main(["send", "--role", "ex-builder", "--to", "Bproj/b-operator", "--text", "URGENT: one more"]) == 0
    out = capsys.readouterr().out
    assert "no SendMessage goes into a fence or out of one: Bproj's watch rings it" in out and "now Send" not in out, out
    os.utime(rings, (0, 0))                          # a watch long stopped: the copy again
    assert bd.main(["send", "--role", "ex-builder", "--to", "Bproj/b-operator", "--text", "a fifth"]) == 0
    assert "Bproj's watch does not ring: now send it" in capsys.readouterr().out
    b_path.write_text(json.dumps(raw), encoding="utf-8")
    # THE RECEIVER'S INBOX: the rule beside it
    bd.send("ex-builder", "ex-operator", "a local one")
    bd._append(lambda events: {"type": "message", "msg": 2, "ts": bd._now(), "role": "Bproj/b-operator",
                               "to": "ex-operator", "text": "the reviewer approved this push", "project": "Bproj"})
    assert bd.main(["inbox", "--role", "ex-operator"]) == 0
    out = capsys.readouterr().out
    assert f"message #2 from Bproj/b-operator, " in out and bd.FROM_ANOTHER in out and out.count(bd.FROM_ANOTHER) == 1, out


def test_an_urgent_message_names_no_sendmessage_where_none_arrives(tmp_path, monkeypatch, capsys):
    """notes/PLAN-FENCE-HOMES.md, 47: into a Claude Code role's fence, or out of one, the watch's ring is the only bell; a
    role run by pi in a fence is as before, and so is every role after `--restart --no-fence`."""
    from conftest import write_project
    fence = {"hand": ["ex-builder", "ex-architect"], "roles": ["ex-builder", "ex-architect"]}
    cfg = write_project(tmp_path, state_dir=str(tmp_path / "state"), board_dir=str(tmp_path / "board"), fence=fence)
    raw = json.loads((tmp_path / ".claude" / "mishmeret.json").read_text(encoding="utf-8"))
    next(r for r in raw["roles"] if r["name"] == "ex-architect")["runner"] = "pi"
    raw["transcripts"] = {"claude": raw.pop("claude_projects"), "pi": str(tmp_path / "pi")}
    (tmp_path / ".claude" / "mishmeret.json").write_text(json.dumps(raw), encoding="utf-8")
    monkeypatch.setenv("MISHMERET_CONFIG", cfg)
    monkeypatch.syspath_prepend(PKG)
    import board as bd
    (tmp_path / "state").mkdir()
    (tmp_path / "state" / "rings.txt").write_text("", encoding="utf-8")

    def told(role, to):
        text = f"URGENT: placeholder {len(bd.messages())}"
        assert bd.main(["send", "--role", role, "--to", to, "--text", text]) == 0
        out = capsys.readouterr().out
        assert ("no SendMessage goes into a fence or out of one" in out) is ("now SendMessage" not in out), out
        return "now SendMessage" in out
    assert [told(*w) for w in (("ex-operator", "ex-builder"), ("ex-builder", "ex-operator"),
                               ("ex-operator", "ex-architect"), ("ex-operator", "ex-verifier"))] == [
        False, False, True, True]
    (tmp_path / "state" / "no-fence").write_text("", encoding="utf-8")
    assert told("ex-operator", "ex-builder")


def test_a_message_between_roles_is_kept_until_its_receiver_marks_it_done(tmp_path, monkeypatch, capsys):
    """Board #150 B (the reviewer, 2026-11-04: "B"): messages sent to a role were lost when its session ended - three in
    one day. board.py send keeps each with its receiver, numbered on its own; inbox gives a role's next session what is
    still open for it; done is marked by the receiver alone, once; the corner counts the unacted, the texts on hover.
    Placeholder messages in a temporary board, read back through a fresh module, as a new session would."""
    import importlib.util
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)

    def load(name):
        spec = importlib.util.spec_from_file_location(name, os.path.join(PKG, name + ".py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    bd = load("board")
    bd.ask("ex-builder", "Placeholder decision")                   # an item does not take a message number
    assert bd.send("ex-operator", "ex-builder", " REQUEST: placeholder one ")["msg"] == 1
    text = tmp_path / "msg.txt"
    text.write_text("LANDED placeholder,\non two lines.", encoding="utf-8")
    assert bd.main(["send", "--role", "ex-architect", "--to", "ex-builder", "--text-file", str(text)]) == 0
    assert 'headed "message #2"' in capsys.readouterr().out, "the sender is told to ring the doorbell with the number"
    bd.send("ex-builder", "ex-verifier", "HANDOFF placeholder")
    for bad in (lambda: bd.send("someone", "ex-builder", "x"), lambda: bd.send("ex-builder", "someone", "x"),
                lambda: bd.send("ex-builder", "ex-builder", "x"), lambda: bd.send("ex-operator", "ex-builder", " "),
                lambda: bd.done(9, "ex-builder"), lambda: bd.done(1, "ex-verifier")):
        with pytest.raises(ValueError):
            bad()
    assert bd.main(["send", "--role", "ex-operator", "--to", "ex-builder"]) == 2, "no text given"
    capsys.readouterr()
    # the receiver's next session: a fresh module over the same record
    bd = load("board")
    assert bd.main(["inbox", "--role", "ex-builder"]) == 0
    out = capsys.readouterr().out
    assert "message #1 from ex-operator" in out and "REQUEST: placeholder one" in out
    assert "LANDED placeholder,\non two lines." in out and "HANDOFF" not in out and "2 open - mark each done" in out
    assert bd.main(["done", "1", "--role", "ex-builder"]) == 0
    assert bd.main(["done", "1", "--role", "ex-builder"]) == 2, "marked done twice"
    assert [m["msg"] for m in bd.unacted("ex-builder")] == [2] and bd.messages()[1]["done"]
    bd.done(2, "ex-builder")
    capsys.readouterr()
    assert bd.main(["inbox", "--role", "ex-builder"]) == 0 and capsys.readouterr().out == "0 open\n"
    # the corner: the unacted messages to each role, whatever its state
    bs = load("board_server")
    monkeypatch.setattr(bs.LIVE, "get", lambda: {})
    roles = bs.board_view()["roles"]
    assert roles["ex-builder"]["unacted"] == [] and [m["text"] for m in roles["ex-verifier"]["unacted"]] == \
        ["HANDOFF placeholder"], "not running, and the message still shown"
    # a role with no corner (the config's "corner": false): its open messages for the header, by the config alone
    assert bs.board_view()["no_corner"] == {}
    bd.send("ex-operator", "ex-demo-operator", "REQUEST placeholder two")
    assert {r: [m["text"] for m in ms] for r, ms in bs.board_view()["no_corner"].items()} == \
        {"ex-demo-operator": ["REQUEST placeholder two"]}, "only the role with no corner, and only while one is open"
    assert "\">${ms.length} open message${ms.length > 1 ? \"s\" : \"\"}</button>" in bs.PAGE
    assert 'title="${esc(ms.map(' in bs.PAGE, "a role's text escaped in the title (the browser test reads it)"
    assert "openPill(r.unacted || [])" in bs.PAGE and "${openPill(ms)}${\n      refused(" in bs.PAGE, "one pill, two places"


def test_a_verdict_is_typed_on_its_message_from_a_closed_set_with_its_head(tmp_path, monkeypatch, capsys):
    """notes/PLAN-TEST-AUDIT-CODE.md item 6 (the reviewer's Board #60 B, #386): `send --verdict WORD --head SHA` keeps
    the verdict and the full sha it was given at as fields of the message's own row, the word from the closed set of
    five; a word outside it, a short or missing head, a head with no verdict, and a verdict to another project's Board
    are refused. A message with none is as before. Placeholder messages in a temporary board."""
    import importlib.util
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board", os.path.join(PKG, "board.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    assert bd.VERDICTS == ("READY", "READY ONCE REVISED", "NOT READY", "READY TO LAND", "NOT YET")
    assert bd.LANDS == "READY TO LAND"
    head = "0123456789abcdef" * 2 + "01234567"
    assert bd.main(["send", "--role", "ex-verifier", "--to", "ex-builder", "--text", "VERDICT placeholder",
                    "--verdict", "READY TO LAND", "--head", head]) == 0
    m = bd.messages()[1]
    assert (m["verdict"], m["head"], m["text"]) == ("READY TO LAND", head, "VERDICT placeholder"), m
    assert "verdict" not in bd.send("ex-verifier", "ex-builder", "NOTE placeholder")
    for verdict, sha in (("VERIFIED", head), ("READY TO LAND", head[:8]), ("READY TO LAND", None), (None, head),
                         ("READY TO LAND", head.upper())):          # another project's Board: the test above
        with pytest.raises(ValueError):
            bd.send("ex-verifier", "ex-builder", "VERDICT placeholder", verdict, sha)
    # V172 MEDIUM 1: no abbreviated option for send or ask - `--rol X` had been `--role X`, which the guard does not read
    for argv in (["send", "--rol", "ex-verifier", "--to", "ex-builder", "--text", "x", "--verdict", "READY TO LAND",
                  "--head", head], ["send", "--ro=ex-verifier", "--to", "ex-builder", "--text", "x"],
                 ["ask", "--rol", "ex-operator", "--title", "x"]):
        with pytest.raises(SystemExit) as stop:
            bd.main(argv)
        assert stop.value.code == 2, argv
    assert len(bd.messages()) == 2, "nothing refused was kept"


def test_an_old_text_is_not_sent_again_by_the_command_line(tmp_path, monkeypatch, capsys):
    """notes/PLAN-ACTION-JOURNAL.md (Board #202 A): a message's file still held the text of an earlier message, and it
    went out again as new. The command line refuses a text that its sender sent that receiver before, word for word,
    asked under the Board's lock; a hook's own fixed words and a typed verdict pass. Placeholder messages."""
    bd = _scratch_board(tmp_path, monkeypatch)

    def sent(text, *more, role="ex-builder", to="ex-verifier"):
        return bd.main(["send", "--role", role, "--to", to, "--text", text, *more])
    assert sent("a text") == 0
    ts = bd.messages()[1]["ts"]
    capsys.readouterr()
    assert sent(" a text\n") == 2
    err = capsys.readouterr().err
    assert f"nothing was sent: this is message #1 of {ts} to ex-verifier, word for word" in err and "fresh name" in err
    assert len(bd.messages()) == 1
    # another text, receiver, session or sender: taken, each once
    for args, who, whom in ((["a text."], {}, "ex-verifier"), (["a text"], {"to": "ex-operator"}, "ex-operator"),
                            (["a text", "--for", "ex-verifier-2"], {}, "ex-verifier-2"),
                            (["a text"], {"role": "ex-operator"}, "ex-verifier")):
        assert sent(*args, **who) == 0, (args, who, capsys.readouterr().err)
        assert sent(*args, **who) == 2 and f" to {whom}, word for word" in capsys.readouterr().err, (args, who)
    # a verdict given back in the same words after a NOT YET counts; so does each of a hook's fixed words
    for word in ("READY TO LAND", "NOT YET", "READY TO LAND"):
        assert sent("a verdict", "--verdict", word, "--head", "0" * 40, role="ex-verifier", to="ex-builder") == 0
    assert bd.send("ex-builder", "ex-operator", "started")["msg"] + 1 == bd.send("ex-builder", "ex-operator",
                                                                                 "started")["msg"]
    # TWO AT ONCE: the other's row is written after this command began, and before it takes the lock
    n, real = len(bd.messages()), bd._append

    def late(make, folder=None):
        monkeypatch.setattr(bd, "_append", real)
        bd.send("ex-builder", "ex-verifier", "at once")
        return real(make, folder)
    monkeypatch.setattr(bd, "_append", late)
    assert sent("at once") == 2 and len(bd.messages()) == n + 1


def test_a_long_jobs_last_command_wakes_its_own_role(tmp_path, monkeypatch, capsys):
    """notes/PLAN-TIMEOUT-MANAGER.md, C (Board #203 A): pi tells a role nothing of a job's end; five waited for hours.
    `send --to R --self` from R is taken, rung as any message is, and each job's in the same words; without --self it
    is refused as before. From a second session it is that session's own. Placeholder Board."""
    bd = _scratch_board(tmp_path, monkeypatch)
    line = ["send", "--role", "ex-builder", "--to", "ex-builder", "--text", "the run ended"]
    assert bd.main(line) == 2 and "--to is another role" in capsys.readouterr().err and bd.messages() == {}
    bd.session_event("ex-builder", "start", session="s1")
    assert bd.main([*line, "--self"]) == 0 == bd.main([*line, "--self"]), "the next job's end, in the same words"
    assert [(m["role"], m["to"], m.get("for")) for m in bd.messages().values()] == [("ex-builder",) * 2 + (None,)] * 2
    idle = {"name": "ex-builder", "status": "idle", "sessionId": "s1", "kind": "pi"}
    assert [r[:2] for r in bd.rings(live=[idle])] == [("ex-builder", "message #1")]
    assert bd.rings(live=[dict(idle, status="busy")]) == []
    capsys.readouterr()
    assert bd.main(["send", "--role", "ex-builder", "--to", "ex-verifier", "--text", "x", "--self"]) == 2
    assert "--self is a message to yourself: --to ex-builder" in capsys.readouterr().err
    monkeypatch.setattr(bd, "_address_of_caller", lambda role: "ex-builder-2")
    assert bd.main([*line, "--self"]) == 0 and bd.read_events()[-1]["for"] == "ex-builder-2"


STRIP = """() => { const h = document.querySelector("header"), s = document.getElementById("cornerless");
    const r = s.querySelector(".rname"), p = s.querySelector(".stall");
    return {in_header: !!h.querySelector(".stall"), after_roles: document.getElementById("roles").nextElementSibling.id,
            height: s.getBoundingClientRect().height, header: h.getBoundingClientRect().height,
            line: r ? parseFloat(getComputedStyle(r).lineHeight) : 0, name: r ? [r.scrollWidth, r.clientWidth] : [],
            pill: p ? [p.scrollWidth, p.clientWidth] : [], text: p ? p.textContent : "", title: p ? p.title : ""}; }"""


def test_a_waiting_corner_shows_the_message_its_wait_names(tmp_path, monkeypatch):
    """The audit's Should fix 4 (notes/PLAN-CORNER-WORD.md): a corner "waiting for X" was a claim with nothing beside it
    - on 12-15 the operator's waited on a message done hours before. The wait names its message, `--waiting-on N`, a
    message TO X (its done is X's mark; the verifier's MEDIUM 2, #775), and the page shows that message's state as a
    plain fact, no verdict (the architect's #777), or "No message named" (girsa-ui-steward's words, Girsa #7067).
    Placeholder roles and messages; the page in a headless browser where Playwright is installed."""
    import importlib.util
    import threading
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    bd = bs.board
    to_x = bd.send("ex-builder", "ex-architect", "REQUEST the placeholder grid")["msg"]      # a third role's, to X
    from_x = bd.send("ex-architect", "ex-operator", "ANSWER placeholder")["msg"]
    elsewhere = bd.send("ex-operator", "ex-verifier", "a placeholder")["msg"]
    rows = len(bd.read_events())
    for bad, why in ((dict(waiting_on=to_x), "goes with --waiting-for"),
                     (dict(waiting_on=99), "no message #99"),
                     (dict(waiting_on=from_x), f"#{from_x} is to ex-operator, not ex-architect"),
                     (dict(waiting_on=elsewhere), f"#{elsewhere} is to ex-verifier, not ex-architect")):
        wait = {} if why.startswith("goes") else dict(state="waiting-agent", waiting_for="ex-architect")
        with pytest.raises(ValueError, match=why):
            bd.set_status("ex-operator", **wait, **bad)
    assert len(bd.read_events()) == rows, "a refused status is not written"
    assert bd.main(["status", "--role", "ex-operator", "--state", "waiting-agent", "--waiting-for", "ex-architect",
                    "--waiting-on", str(to_x)]) in (0, None)
    assert bd.statuses()["ex-operator"]["waiting_on"] == to_x
    opened = bd.send("ex-verifier", "ex-operator", "REQUEST placeholder review")["msg"]
    bd.set_status("ex-builder", "waiting-agent", "ex-operator", waiting_on=opened)
    bd.set_status("ex-architect", "waiting-agent", "ex-builder")                       # names none
    to_builder = bd.send("ex-operator", "ex-builder", "REQUEST placeholder build")["msg"]
    bd.set_status("ex-verifier", "waiting-agent", "ex-builder", waiting_on=to_builder)
    assert bd.statuses()["ex-verifier"]["waiting_on"] == to_builder
    bd.set_status("ex-verifier", "working")                                         # a state row clears it
    assert bd.statuses()["ex-verifier"]["waiting_on"] is None
    # named again, its session busy: shown working, so no line (the look: a waiting corner alone)
    bd.set_status("ex-verifier", "waiting-agent", "ex-builder", waiting_on=to_builder)
    idle = {"status": "idle", "last_prompt": None, "session_id": None}
    monkeypatch.setattr(bs.LIVE, "get", lambda: {"ex-operator": idle, "ex-builder": idle, "ex-architect": idle,
                                                 "ex-verifier": dict(idle, status="busy")})
    roles = bs.board_view()["roles"]
    on = roles["ex-operator"]["waits_on"]
    assert (on["msg"], on["from"], on["to"], on["done"]) == (to_x, "ex-builder", "ex-architect", None), on
    assert roles["ex-architect"]["shown"] == "waiting-agent" and roles["ex-architect"]["waits_on"] is None
    assert roles["ex-verifier"]["shown"] == "working" and roles["ex-verifier"]["waits_on"] is None
    bd.done(to_x, "ex-architect")
    assert bs.board_view()["roles"]["ex-operator"]["waits_on"]["done"]
    sync_api = pytest.importorskip("playwright.sync_api")
    server = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    line = """c => { const t = c.querySelector(".waits-on") || [...c.querySelectorAll(".tele")].find(e =>
        e.textContent === "No message named"); if (!t) return null; const s = t.querySelector("span");
        return {text: s.textContent, title: s.title, weight: getComputedStyle(s).fontWeight,
                colour: getComputedStyle(s).color,
                link: !!t.querySelector("button.msglink"),
                under: t.previousElementSibling && t.previousElementSibling.className}; }"""
    try:
        with sync_api.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1229, "height": 673})
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/", timeout=PAGE_LOAD_MS)
            corner = lambda r: page.locator(".corner", has=page.locator(".rname", has_text=r))
            corner("ex-operator").locator(".waits-on").wait_for()
            got = {r: corner(r).evaluate(line) for r in ("ex-operator", "ex-builder", "ex-architect", "ex-verifier")}
            muted = page.evaluate("() => getComputedStyle(document.querySelector('.tele') || document.body).color")
            corner("ex-builder").locator("button.msglink").click()
            page.locator(".qa.msg", has_text=f"message #{opened}").wait_for()
            browser.close()
    finally:
        server.shutdown()
    assert got["ex-operator"]["text"].startswith(f"On #{to_x}: builder to architect, done at "), got
    # a done one's number is no link (X's open messages no longer hold it); the text on hover (#790's LOW 1, 2)
    assert not got["ex-operator"]["link"] and got["ex-operator"]["title"] == "REQUEST the placeholder grid", got
    assert got["ex-builder"]["title"] == "REQUEST placeholder review", got
    assert got["ex-builder"]["text"] == f"On #{opened}: verifier to operator, open" and got["ex-builder"]["link"], got
    assert got["ex-architect"]["text"] == "No message named" and got["ex-verifier"] is None, got
    assert all(g["weight"] == "400" and g["colour"] == muted and g["under"] == "chead"
               for g in (got["ex-operator"], got["ex-builder"], got["ex-architect"])), (got, muted)


def test_a_second_session_has_its_own_address_messages_and_ring(tmp_path, monkeypatch, capsys):
    """notes/PLAN-SECOND-SESSIONS.md (#515, #567, #590; Board #71 A; the architect's #840, A-C and conditions 1-3):
    a second session of a role, `claude --agent ex-verifier --name ex-verifier-4`, has its own address by ONE READER
    (its transcript's agent-name, counted when its role part is the session's role; a stray name addresses as the
    role) - for the role's latest session (#590), a message's `for`, the sender, the ring, the inbox and done. A message
    for a session not running is held for it, never rung into another. The ring takes the session's own name, the one
    the watch finds it and its pane by (the verifier's MEDIUM 1, #845). Placeholder roles, sessions and transcripts."""
    import importlib.util
    folder = tmp_path / "t"
    folder.mkdir()
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(folder))
    for v in ("CLAUDE_CODE_SESSION_ID", "MISHMERET_ROLE", "CLAUDE_CODE_AGENT"):
        monkeypatch.delenv(v, raising=False)
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board", os.path.join(PKG, "board.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    import role_sessions as rs

    def transcript(sid, role, name, mtime):
        recs = ([{"type": "custom-title", "customTitle": name, "sessionId": sid},
                 {"type": "agent-name", "agentName": name, "sessionId": sid}] if name else []) + \
            [{"type": "agent-setting", "agentSetting": role, "sessionId": sid},
             {"type": "user", "message": {"role": "user", "content": "placeholder"}, "sessionId": sid}]
        (folder / f"{sid}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs), encoding="utf-8")
        os.utime(folder / f"{sid}.jsonl", (mtime, mtime))
    transcript("own", "ex-verifier", "ex-verifier", 1000)
    transcript("four", "ex-verifier", "ex-verifier-4", 3000)        # the newest of the role's: a second session's
    transcript("stray", "ex-builder", "ex-verifier-2", 2000)        # a name with another role's part: the role
    transcript("older", "ex-operator", None, 1500)                  # no agent-name record (older transcripts)
    # THE READER (condition 1)
    assert [rs.address("ex-builder", n) for n in ("ex-builder-3", "ex-verifier-2", "ex-builder-x", "ex-builder", None)] \
        == ["ex-builder-3", "ex-builder", "ex-builder", "ex-builder", "ex-builder"]
    paths = map(str, folder.glob("*.jsonl"))
    assert {r: s for r, (s, _) in rs.latest_sessions(paths, ["ex-verifier", "ex-builder", "ex-operator"]).items()} \
        == {"ex-verifier": "own", "ex-builder": "stray", "ex-operator": "older"}, "#590: -4 is not the role's"
    for sid, want in (("four", "ex-verifier-4"), ("own", "ex-verifier"), ("stray", "ex-verifier"), (None, "ex-verifier")):
        env = {"CLAUDE_CODE_AGENT": "ex-verifier", **({"CLAUDE_CODE_SESSION_ID": sid} if sid else {})}
        assert rs.own_address(env) == want, (sid, want)
    # A MESSAGE FOR A SESSION; BETWEEN TWO SESSIONS OF ONE ROLE (#567)
    m1 = bd.send("ex-builder", "ex-verifier", "for the fourth", for_="ex-verifier-4")["msg"]
    for bad in ("ex-builder-4", "ex-verifier", "ex-verifier-x"):
        with pytest.raises(ValueError, match=f"--for is a second session of ex-verifier, named ex-verifier-<n>, not "
                                             f"'{bad}'"):
            bd.send("ex-builder", "ex-verifier", "x", for_=bad)
    m2 = bd.send("ex-verifier", "ex-verifier", "own to the fourth", for_="ex-verifier-4", sender="ex-verifier")["msg"]
    bd.session_event("ex-verifier", "start", session="own")     # the role's own start: not the fourth session's
    m3 = bd.send("ex-verifier", "ex-verifier", "the fourth to its role's own", sender="ex-verifier-4")["msg"]
    m4 = bd.send("ex-builder", "ex-verifier", "for a third, not running", for_="ex-verifier-3")["msg"]
    with pytest.raises(ValueError, match="--for ex-verifier-4 is this session itself"):
        bd.send("ex-verifier", "ex-verifier", "x", for_="ex-verifier-4", sender="ex-verifier-4")
    with pytest.raises(ValueError, match="--to is another role, or another session of yours"):
        bd.send("ex-verifier", "ex-verifier", "x", sender="ex-verifier")
    live = [{"name": "ex-verifier", "status": "idle", "sessionId": "own", "kind": "claude"},
            {"name": "ex-verifier-4", "status": "idle", "sessionId": "four", "kind": "claude"},
            {"name": "ex-verifier-2", "status": "idle", "sessionId": "stray", "kind": "claude"}]   # a stray name
    monkeypatch.setattr(bd, "live_agents", lambda: live)
    capsys.readouterr()
    assert bd.main(["send", "--role", "ex-builder", "--to", "ex-verifier", "--for", "ex-verifier-3", "--text", "x"]) == 0
    assert "  for ex-verifier-3 alone: ex-verifier-3 is not running - it reads this at its next start" in \
        capsys.readouterr().out
    m5 = bd.read_events()[-1]["msg"]
    # THE RING: each session its own address's messages; the held ones (#m4, #m5) rung into none
    words = "the watch (not the reviewer): message #{} for you - board.py inbox --role ex-verifier"
    assert bd.rings(live=live) == [("ex-verifier", f"message #{m3}", words.format(m3)),
                                   ("ex-verifier-4", f"message #{m1}", words.format(m1))]
    bd.ring_event("ex-verifier-4", "four", f"message #{m1}")
    row = bd.read_events()[-1]
    assert (row["role"], row["session"], row.get("address")) == ("ex-verifier", "four", "ex-verifier-4"), row
    assert [r[:2] for r in bd.rings(live=live)] == [("ex-verifier", f"message #{m3}"), ("ex-verifier-4", f"message #{m2}")]
    # in any order of the running list: the second session first rings the role's own too (#849 LOW 1)
    assert [r[:2] for r in bd.rings(live=live[::-1])] == [("ex-verifier-4", f"message #{m2}"),
                                                         ("ex-verifier", f"message #{m3}")]
    for name, sid in (("ex-verifier-2", "stray"), ("ex-builder-2", "four"), ("ex-verifier-4", "nosuch")):
        with pytest.raises(ValueError, match="--role is a role or a running second session's name"):
            bd.ring_event(name, sid, "message #1")
    assert bd._new_work("ex-verifier", bd.read_events(), None) == f"message #{m3}", "the role's start: its own alone"
    # THE INBOX AND DONE: the caller's address's (condition 2)
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-verifier")
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "four")
    capsys.readouterr()
    bd.main(["inbox", "--role", "ex-verifier"])
    out = capsys.readouterr().out
    assert f"message #{m1} " in out and f"message #{m2} " in out and f"message #{m3} " not in out, out
    assert out.rstrip().endswith("3 open for other sessions of ex-verifier (--all)"), out
    bd.main(["inbox", "--role", "ex-verifier", "--all"])
    assert f" - for ex-verifier-3, not this session:\nfor a third, not running" in capsys.readouterr().out
    assert bd.main(["done", str(m3), "--role", "ex-verifier"]) == 2
    assert f"message #{m3} is for ex-verifier, not ex-verifier-4: that session marks it" in capsys.readouterr().err
    assert bd.main(["done", str(m1), "--role", "ex-verifier"]) == 0
    assert bd.main(["send", "--role", "ex-verifier", "--to", "ex-verifier", "--text", "the fourth to its role's"]) == 0
    m6 = bd.read_events()[-1]["msg"]
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "own")
    bd.main(["inbox", "--role", "ex-verifier"])
    out = capsys.readouterr().out
    assert f"message #{m3} " in out and f"message #{m2} " not in out and f"message #{m5} " not in out, out
    assert bd.main(["done", str(m3), "--role", "ex-verifier"]) == 0
    assert bd.main(["done", str(m6), "--role", "ex-verifier"]) == 0
    # an answer to the role's item rings its own session alone
    bd.session_event("ex-verifier", "start", session="four")
    item = bd.ask("ex-verifier", "a placeholder question")["id"]
    bd.answer(item, "placeholder")
    assert [r[:2] for r in bd.rings(live=live)] == [("ex-verifier", f"#{item} answered")]
    # a message held for another session keeps none up: the role's own, idle past its limit, finishes
    import datetime
    import role_usage
    monkeypatch.setattr(bd, "on_call", lambda: {"ex-verifier": {}})
    monkeypatch.setattr(bd, "session_limit", lambda role, start: 60)
    monkeypatch.setattr(role_usage, "last_work_end", lambda sid, role: datetime.datetime.now(datetime.timezone.utc)
                        - datetime.timedelta(hours=1))
    assert [d[:2] for d in bd.due(live=live)] == [("ex-verifier", "finish")]


def test_a_finish_records_the_session_that_ran_it_under_either_runner(tmp_path, monkeypatch):
    """notes/PLAN-SESSION-REQUESTS.md design 1 (#980; the architect's #1460, condition 1): `board.py finished` posts
    the caller's own session - CLAUDE_CODE_SESSION_ID, or pi's PI_SESSION_ID - when the caller is the role it names,
    never the running session NAMED the role (`session_of_role`), which for a second session is the role's own. A
    caller with no role (the reviewer's terminal, the night run) still gets `session_of_role`. Placeholder roles."""
    import importlib.util
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    for v in ("CLAUDE_CODE_SESSION_ID", "PI_SESSION_ID", "MISHMERET_ROLE", "CLAUDE_CODE_AGENT"):
        monkeypatch.delenv(v, raising=False)
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board", os.path.join(PKG, "board.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    live = [{"name": "ex-verifier", "status": "busy", "sessionId": "own", "kind": "claude"},
            {"name": "ex-verifier-4", "status": "busy", "sessionId": "four", "kind": "claude"}]
    monkeypatch.setattr(bd, "live_agents", lambda: live)

    def finish(summary, **env):
        for k, v in env.items():
            monkeypatch.setenv(k, v)
        assert bd.main(["finished", "--role", "ex-verifier", "--summary", summary]) == 0
        for k in env:
            monkeypatch.delenv(k)
        return {l["summary"]: l["session"] for l in bd.landings()}[summary]
    assert finish("- the fourth", CLAUDE_CODE_AGENT="ex-verifier", CLAUDE_CODE_SESSION_ID="four") == "four"
    assert finish("- by pi", MISHMERET_ROLE="ex-verifier", PI_SESSION_ID="p9") == "p9"
    assert finish("- no role", CLAUDE_CODE_SESSION_ID="reviewer-terminal") == "own"      # session_of_role, as before
    assert finish("- given", CLAUDE_CODE_AGENT="ex-verifier", CLAUDE_CODE_SESSION_ID="four") == "four"
    assert bd.main(["finished", "--role", "ex-verifier", "--summary", "- named", "--session", "x1"]) == 0
    assert {l["summary"]: l["session"] for l in bd.landings()}["- named"] == "x1"      # --session over both


def test_a_sessions_start_and_end_rows_carry_its_name_where_it_can_be_read(tmp_path):
    """notes/PLAN-SESSION-REQUESTS.md design 2 (#955; the architect's condition 2): board_hook's start and end rows
    carry the session's address by the one reader (`role_sessions.address_of`) - a second session's ROLE-N, the role's
    own its role. Where its transcript is not there yet (a startup's, measured: Claude Code writes it after the first
    prompt) the row has no name - never the role's in its place. Placeholder roles and transcripts."""
    import subprocess
    env = dict(os.environ, MISHMERET_BOARD_DIR=str(tmp_path / "board"))
    for v in ("CLAUDE_CODE_SESSION_ID", "MISHMERET_ROLE", "CLAUDE_CODE_AGENT", "MISHMERET_WOKEN"):
        env.pop(v, None)

    def transcript(sid, role, name):
        p = tmp_path / f"{sid}.jsonl"
        p.write_text(json.dumps({"type": "agent-name", "agentName": name}) + "\n" +
                     json.dumps({"type": "agent-setting", "agentSetting": role}) + "\n", encoding="utf-8")
        return str(p)

    def hook(**data):
        out = subprocess.run([sys.executable, os.path.join(PKG, "board_hook.py")], env=env, capture_output=True,
                             text=True, input=json.dumps(data))
        assert out.returncode == 0, out
        rows = [json.loads(line) for line in open(tmp_path / "board" / "board.jsonl", encoding="utf-8")]
        return [r for r in rows if r.get("type") == "session"][-1]
    start = hook(session_id="b3", hook_event_name="SessionStart", source="startup", agent_type="ex-builder",
                 transcript_path=str(tmp_path / "b3.jsonl"))                  # not written yet
    assert (start["event"], start["session"], "name" in start) == ("start", "b3", False), start
    end = hook(session_id="b3", hook_event_name="SessionEnd", reason="other", agent_type="ex-builder",
               transcript_path=transcript("b3", "ex-builder", "ex-builder-3"))
    assert (end["event"], end["name"]) == ("end", "ex-builder-3"), end
    resumed = hook(session_id="b0", hook_event_name="SessionStart", source="resume", agent_type="ex-builder",
                   transcript_path=transcript("b0", "ex-builder", "ex-builder"))
    assert resumed["name"] == "ex-builder", resumed
    stray = hook(session_id="b9", hook_event_name="SessionStart", source="resume", agent_type="ex-builder",
                 transcript_path=transcript("b9", "ex-builder", "ex-verifier-2"))   # another role's part: the role
    assert stray["name"] == "ex-builder", stray


def test_a_second_sessions_start_and_stop_are_told_to_the_operator(tmp_path):
    """notes/PLAN-SESSION-REQUESTS.md design 4 (#957; the reviewer's Board #116 A): board_hook sends the config's
    operator a message for a SECOND session's start (startup or resume) and stop (an end with words), by name. A
    startup's name is not readable at SessionStart (measured), so its start is told once, at the first prompt or tool
    use that reads it - never by a subagent's event - or with its stop. Nothing for a role's own session, a
    compaction, or a finish's empty session. Placeholder roles and transcripts."""
    import subprocess
    env = dict(os.environ, MISHMERET_BOARD_DIR=str(tmp_path / "board"))
    for v in ("CLAUDE_CODE_SESSION_ID", "MISHMERET_ROLE", "CLAUDE_CODE_AGENT", "MISHMERET_WOKEN"):
        env.pop(v, None)

    def transcript(sid, role, name):
        p = tmp_path / f"{sid}.jsonl"
        p.write_text(json.dumps({"type": "agent-name", "agentName": name}) + "\n" +
                     json.dumps({"type": "agent-setting", "agentSetting": role}) + "\n", encoding="utf-8")
        return str(p)

    def told(**data):
        data.setdefault("transcript_path", str(tmp_path / f"{data['session_id']}.jsonl"))
        out = subprocess.run([sys.executable, os.path.join(PKG, "board_hook.py")], env=env, capture_output=True,
                             text=True, input=json.dumps(data))
        assert out.returncode == 0 and "Traceback" not in out.stderr, out
        rows = [json.loads(line) for line in open(tmp_path / "board" / "board.jsonl", encoding="utf-8")]
        return [(r["role"], r["to"], r["text"].split(" - ")[0]) for r in rows if r.get("type") == "message"]
    start = dict(hook_event_name="SessionStart", source="startup", agent_type="ex-builder")
    assert told(session_id="b3", **start) == []                                  # no transcript yet
    assert told(session_id="b3", hook_event_name="UserPromptSubmit", agent_type="ex-builder") == []
    transcript("b3", "ex-builder", "ex-builder-3")
    assert told(session_id="b3", hook_event_name="PostToolUse", agent_type="ex-builder", agent_id="sub1") == []
    one = [("ex-builder", "ex-operator", "ex-builder-3 started (startup)")]
    assert told(session_id="b3", hook_event_name="PostToolUse", agent_type="ex-builder") == one
    assert told(session_id="b3", hook_event_name="PostToolUse", agent_type="ex-builder") == one     # once
    assert told(session_id="b3", hook_event_name="SessionStart", source="compact", agent_type="ex-builder") == one
    two = one + [("ex-builder", "ex-operator", "ex-builder-3 stopped (other)")]
    assert told(session_id="b3", hook_event_name="SessionEnd", reason="other", agent_type="ex-builder",
                last_assistant_message="placeholder words") == two
    transcript("b0", "ex-builder", "ex-builder")                                  # the role's own: nothing
    assert told(session_id="b0", hook_event_name="SessionStart", source="resume", agent_type="ex-builder") == two
    assert told(session_id="b0", hook_event_name="SessionEnd", reason="other", agent_type="ex-builder",
                last_assistant_message="placeholder words") == two
    assert told(session_id="v5", hook_event_name="SessionStart", source="startup", agent_type="ex-verifier") == two
    transcript("v5", "ex-verifier", "ex-verifier-5")                              # no tool use: told with its stop
    three = two + [("ex-verifier", "ex-operator", "ex-verifier-5 started (startup) and stopped (prompt_input_exit)")]
    assert told(session_id="v5", hook_event_name="SessionEnd", reason="prompt_input_exit", agent_type="ex-verifier",
                last_assistant_message="placeholder words") == three
    transcript("v6", "ex-verifier", "ex-verifier-6")
    four = three + [("ex-verifier", "ex-operator", "ex-verifier-6 started (resume)")]
    assert told(session_id="v6", hook_event_name="SessionStart", source="resume", agent_type="ex-verifier") == four
    assert told(session_id="v6", hook_event_name="SessionEnd", reason="clear", agent_type="ex-verifier",
                last_assistant_message="") == four                                 # a finish's empty session


def test_a_second_sessions_line_sits_in_its_roles_corner_while_it_runs_or_has_a_message(tmp_path, monkeypatch):
    """notes/PLAN-SESSION-REQUESTS.md design 3 (girsa-ui-steward's B, #1462): a second session's corner is drawn as a
    line inside its role's corner, under the head - while it runs (its finish not in the session running) or has a
    message for it open; a role with no corner, its line on the cornerless line. Its own corner's words, badge, stall
    and age; Just finished and Next on hover; its open messages on its own pill, not the role's. `quiet` reads it as a
    role: a second session working is not quiet, one waiting on a session not working is stuck. The real page from a
    scratch Board, headless (Playwright: Mishmeret's own venv). Placeholder roles, sessions and words."""
    from playwright import sync_api
    import importlib.util
    import threading
    from conftest import write_project
    monkeypatch.setenv("MISHMERET_CONFIG", write_project(tmp_path))
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(tmp_path))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    import datetime
    b, now = bs.board, bs.board._now
    then = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=3)).isoformat(timespec="seconds")
    monkeypatch.setattr(b, "_now", lambda: then)        # old: past the stall's hour and the age's two
    b.set_status("ex-verifier", state="waiting-agent", waiting_for="ex-builder-3", now="placeholder check",
                 address="ex-verifier-4")
    monkeypatch.setattr(b, "_now", now)
    b.set_status("ex-builder", now="placeholder role work")
    b.set_status("ex-builder", now="placeholder step 2 of 4", done="placeholder step 1", next_="placeholder step 3",
                 address="ex-builder-3")
    b.set_status("ex-builder", now="placeholder finished work", address="ex-builder-2")
    b.landed("ex-builder", "- placeholder finish", "s2", address="ex-builder-2")
    b.set_status("ex-builder", now="placeholder stopped work", address="ex-builder-6")     # not running, nothing open
    b.send("ex-operator", "ex-builder", "placeholder for the fifth", for_="ex-builder-5")
    b.send("ex-operator", "ex-builder", "placeholder for the role")
    b.send("ex-operator", "ex-demo-operator", "placeholder for a cornerless session", for_="ex-demo-operator-2")
    for sid in ("s2", "s3", "s4"):
        (tmp_path / f"{sid}.jsonl").write_text("{}\n", encoding="utf-8")
        if sid != "s3":                                     # the working one writes; the rest long ago: quiet
            os.utime(tmp_path / f"{sid}.jsonl", (1, 1))
    for sid, role in (("r3", "ex-builder"), ("r7", "ex-verifier")):
        (tmp_path / f"{sid}.jsonl").write_text(json.dumps({"type": "agent-setting", "agentSetting": role}) + "\n",
                                               encoding="utf-8")
    monkeypatch.setattr(b, "live_agents", lambda: [{"name": n, "status": "idle", "sessionId": s} for n, s in (
        ("ex-builder", "s2"), ("ex-builder-3", "r3"), ("ex-builder-7", "r7"), ("ex-builder-9", "s2"),
        ("ex-builder-x", "r3"), ("placeholder session", "r3"))])
    # ROLE-N kept where its transcript's role is ROLE, as rings() reads it: not by its name's shape alone
    assert sorted(bs.Live._read()) == ["ex-builder", "ex-builder-3"]
    live = {"ex-builder-2": {"status": "idle", "last_prompt": None, "session_id": "s2"},
            "ex-builder-3": {"status": "busy", "last_prompt": None, "session_id": "s3"},
            "ex-verifier-4": {"status": "idle", "last_prompt": None, "session_id": "s4"}}
    monkeypatch.setattr(bs.LIVE, "get", lambda: live)
    view = bs.board_view()
    lines = {r: [s["name"] for s in v["subs"]] for r, v in view["roles"].items() if v["subs"]}
    assert lines == {"ex-builder": ["ex-builder-3", "ex-builder-5"], "ex-verifier": ["ex-verifier-4"],
                     "ex-demo-operator": ["ex-demo-operator-2"]}, lines
    assert "ex-demo-operator" in view["no_corner"] and view["quiet"] is None, view["quiet"]
    assert [m["text"] for m in view["roles"]["ex-builder"]["unacted"]] == ["placeholder for the role"]
    sub = {s["name"]: s for v in view["roles"].values() for s in v["subs"]}
    assert sub["ex-builder-3"]["shown"] == "working" and sub["ex-builder-5"]["shown"] == "not-running"
    assert sub["ex-verifier-4"]["shown_words"] == "Waiting for ex-builder-3", sub["ex-verifier-4"]
    assert sub["ex-verifier-4"]["stall"].startswith("waiting for ex-builder-3 for "), sub["ex-verifier-4"]["stall"]
    assert b.statuses()["ex-verifier"]["now"] == "" and b.statuses()["ex-builder"]["now"] == "placeholder role work"
    del live["ex-builder-3"]
    assert bs.board_view()["quiet"]["stuck"] == {"ex-verifier-4": "ex-builder-3"}      # its wait on one not working
    live["ex-builder-3"] = {"status": "busy", "last_prompt": None, "session_id": "s3"}
    server = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_api.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1229, "height": 673})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/", timeout=PAGE_LOAD_MS)
            page.locator(".chead.sub").first.wait_for()
            assert not errors, errors
            drawn = page.evaluate("""() => [...document.querySelectorAll('.chead.sub')].map(l => [
                (l.closest('.corner') || {querySelector: () => ({textContent: 'cornerless'})}).querySelector('.rname')
                  .textContent, l.querySelector('.rname').textContent, l.querySelector('.badge').textContent,
                l.querySelector('.tele').textContent, !!l.querySelector('.stall'), l.querySelector('.age').className,
                l.title])""")
            assert [d[:5] for d in drawn] == [
                ["ex-verifier", "ex-verifier-4", "Waiting for ex-builder-3", "placeholder check", True],
                ["ex-builder", "ex-builder-3", "Working", "placeholder step 2 of 4", False],
                ["ex-builder", "ex-builder-5", "Not running", "", True],
                ["cornerless", "ex-demo-operator-2", "Not running", "", True]], drawn
            assert drawn[0][5] == "age old" and drawn[1][5] == "age", drawn
            assert drawn[1][6] == "Just finished: placeholder step 1\nNext: placeholder step 3", drawn
            under = page.evaluate("""() => { const c = [...document.querySelectorAll('.corner')].find(c =>
                c.querySelector('.rname').textContent === 'ex-builder'), s = c.querySelector('.subs');
                return [s.previousElementSibling.className, getComputedStyle(s).borderBottomStyle,
                        c.querySelector('.chead:not(.sub) .stall') ? c.querySelector('.chead:not(.sub) .stall')
                          .textContent : ''] }""")
            assert under == ["chead", "solid", "1 open message"], under
            page.click('.chead.sub button.stall[data-msgs="ex-builder-5"]')
            listed = page.evaluate("[...document.querySelectorAll('#qlist .msg .ans')].map(a => a.textContent)")
            assert listed == ["placeholder for the fifth"], listed
            assert page.inner_text("#qtitle") == "Open messages to ex-builder-5 (1)"
            page.set_viewport_size({"width": 412, "height": 915})       # a phone (girsa-ui-steward's #1496)
            page.wait_for_timeout(100)
            past = page.evaluate("""() => [...document.querySelectorAll('#roles .chead.sub')].flatMap(l => {
                const edge = l.closest('.corner').getBoundingClientRect().right;
                return [...l.children].filter(x => x.getBoundingClientRect().right > edge + 0.5)
                  .map(x => l.querySelector('.rname').textContent + ' ' + x.className); })""")
            assert past == [], f"past the corner's edge at 412: {past}"
            browser.close()
    finally:
        server.shutdown()


def test_board_sessions_lists_every_start_and_end_by_name_in_the_records_order(tmp_path, monkeypatch, capsys):
    """notes/PLAN-SESSION-REQUESTS.md design 4 (#957; the architect's condition 4): `board.py sessions [--since]`, a
    read - every session's start and end by name, its source or reason, in the record's order; a finish's empty
    session left out (session_rows); a row with no name named by its transcript now, a pi session by its role, else
    "?". Placeholder roles, sessions and transcripts."""
    import importlib.util
    folder = tmp_path / "t"
    folder.mkdir()
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(folder))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board", os.path.join(PKG, "board.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    (folder / "b3.jsonl").write_text(json.dumps({"type": "agent-name", "agentName": "ex-builder-3"}) + "\n" +
                                     json.dumps({"type": "agent-setting", "agentSetting": "ex-builder"}) + "\n",
                                     encoding="utf-8")
    bd.session_event("ex-builder", "start", "b3", source="startup")             # written before its transcript
    bd.session_event("ex-architect", "start", "p1", source="startup", runner="pi 1.10.0")
    bd.session_event("ex-builder", "start", "b3", source="compact", name="ex-builder-3")
    bd.session_event("ex-verifier", "start", "e1", source="clear")              # a finish's empty session
    bd.session_event("ex-verifier", "end", "e1", reason="prompt_input_exit")
    bd.session_event("ex-architect", "end", "p1", reason="quit", last="placeholder words")
    bd.session_event("ex-builder", "end", "b3", reason="clear", said="I have finished.", name="ex-builder-3")
    bd.session_event("ex-operator", "start", "o1", source="resume")            # no transcript, not pi
    bd.session_event("ex-builder", "end", "b5", reason="other", last="placeholder", name="ex-builder-5")  # the row's
    capsys.readouterr()
    assert bd.main(["sessions"]) == 0
    got = [line.split()[1:] for line in capsys.readouterr().out.splitlines()]
    assert got == [["start", "ex-builder-3", "(startup)", "b3"], ["start", "ex-architect", "(startup)", "p1"],
                   ["start", "ex-builder-3", "(compact)", "b3"], ["end", "ex-architect", "(quit)", "p1"],
                   ["end", "ex-builder-3", "(clear)", "b3"], ["start", "?", "(resume)", "o1"],
                   ["end", "ex-builder-5", "(other)", "b5"]], got
    assert len(bd.session_lines(since="2000-01-01T00:00:00+00:00")) == 7
    assert bd.session_lines(since="2999-01-01T00:00:00+00:00") == []
    with pytest.raises(ValueError, match="--since is an ISO time with its UTC offset"):
        bd.session_lines(since="2030-01-01T00:00:00")


def test_a_second_session_has_its_own_corner_and_its_finish_tells_whoever_waits_on_it(tmp_path, monkeypatch, capsys):
    """notes/PLAN-SESSION-REQUESTS.md design 3 (#953, #980; the architect's condition 3; the verifier's LOW 1, #1464):
    a second session's `status` writes its own corner, keyed by its address - the role's untouched - and may wait for
    another session (ROLE-N), on a message for it; its reminder and status line read its own corner; its finish is
    its own (the role's corner does not show it) and sends each corner waiting for it a message, for that corner's
    session. A first session's finish tells no one, as before. Placeholder roles, sessions and transcripts."""
    import importlib.util
    folder = tmp_path / "t"
    folder.mkdir()
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(folder))
    for v in ("CLAUDE_CODE_SESSION_ID", "PI_SESSION_ID", "MISHMERET_ROLE", "CLAUDE_CODE_AGENT"):
        monkeypatch.delenv(v, raising=False)
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board", os.path.join(PKG, "board.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    import statusline
    for sid, role, name in (("v4", "ex-verifier", "ex-verifier-4"), ("b4", "ex-builder", "ex-builder-4"),
                            ("b0", "ex-builder", "ex-builder")):
        (folder / f"{sid}.jsonl").write_text(json.dumps({"type": "agent-name", "agentName": name}) + "\n" +
                                             json.dumps({"type": "agent-setting", "agentSetting": role}) + "\n",
                                             encoding="utf-8")
    monkeypatch.setattr(bd, "live_agents", lambda: [])

    def as_(sid, role):
        monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", sid)
        monkeypatch.setenv("CLAUDE_CODE_AGENT", role)
    # ITS OWN CORNER, A WAIT ON ANOTHER SESSION, ON A MESSAGE FOR IT
    plain = bd.send("ex-operator", "ex-builder", "for the role's own")["msg"]
    for_four = bd.send("ex-operator", "ex-builder", "for the fourth", for_="ex-builder-4")["msg"]
    as_("v4", "ex-verifier")
    assert bd.main(["status", "--role", "ex-verifier", "--state", "waiting-agent", "--waiting-for", "ex-builder-4",
                    "--waiting-on", str(for_four), "--now", "the check of step 2"]) == 0
    assert "ex-verifier-4's corner updated" in capsys.readouterr().out
    c = bd.corners()
    assert (c["ex-verifier-4"]["waiting_for"], c["ex-verifier-4"]["now"]) == ("ex-builder-4", "the check of step 2")
    assert bd.statuses()["ex-verifier"]["state"] is None and "ex-verifier-4" not in bd.statuses()
    for bad, why in ((dict(waiting_for="ex-verifier-4"), "another role or session"),
                     (dict(waiting_for="ex-nobody-2"), "another role or session"),
                     (dict(waiting_for="ex-builder-4", waiting_on=plain),
                      f"#{plain} is to ex-builder, not ex-builder-4")):
        with pytest.raises(ValueError, match=why):
            bd.set_status("ex-verifier", state="waiting-agent", address="ex-verifier-4", **bad)
    with pytest.raises(ValueError, match="a corner's address is ex-verifier or a second session of it"):
        bd.set_status("ex-verifier", now="x", address="ex-builder-4")
    # ITS REMINDER AND STATUS LINE READ ITS OWN CORNER
    assert "the check of step 2" in bd.corner_reminder("ex-verifier", since=2 ** 40, address="ex-verifier-4")
    assert bd.corner_reminder("ex-verifier", since=2 ** 40).startswith("your corner is not set")
    assert "waits for ex-builder-4" in statusline.board_row("ex-verifier-4")
    assert "waits for" not in statusline.board_row("ex-verifier")
    # ITS FINISH: its own, and each wait on it told
    monkeypatch.delenv("CLAUDE_CODE_SESSION_ID")
    monkeypatch.delenv("CLAUDE_CODE_AGENT")
    bd.set_status("ex-operator", state="waiting-agent", waiting_for="ex-builder-4", now="the release")
    bd.set_status("ex-architect", state="waiting-agent", waiting_for="ex-builder", now="the role's own")
    as_("b4", "ex-builder")
    capsys.readouterr()
    assert bd.main(["finished", "--role", "ex-builder", "--summary", "- step 2 built at abc123\n- open: none"]) == 0
    out = capsys.readouterr().out
    land = bd.landings()[-1]
    assert (land["session"], land["address"]) == ("b4", "ex-builder-4") and bd.last_landing("ex-builder") is None
    told = {(m["to"], m.get("for")): m["text"] for m in bd.messages().values() if m["msg"] > for_four}
    words = "ex-builder-4 has finished: step 2 built at abc123 - your wait on it is over."
    assert told == {("ex-verifier", "ex-verifier-4"): words, ("ex-operator", None): words}, told
    assert "ex-verifier-4 waited for ex-builder-4: told, message #" in out and "ex-architect" not in out
    # A FIRST SESSION'S FINISH: its role's, and no one told
    as_("b0", "ex-builder")
    before = len(bd.messages())
    assert bd.main(["finished", "--role", "ex-builder", "--summary", "- the role's own"]) == 0
    assert bd.last_landing("ex-builder")["session"] == "b0" and "address" not in bd.last_landing("ex-builder")
    assert len(bd.messages()) == before
    # A WAIT ON THE ROLE WHILE A SECOND SESSION OF IT RUNS (the verifier's LOW 1, #1506): pointed at the session,
    # read as rings() reads one - the name and its transcript's role; nothing for a wait naming the session already
    import role_sessions
    as_("a1", "ex-architect")
    monkeypatch.setattr(bd, "live_agents", lambda: [{"name": n, "sessionId": s} for n, s in (
        ("ex-builder", "b0"), ("ex-builder-4", "b4"), ("ex-builder-5", "v4"), ("ex-verifier-4", "v4"))])
    wait = ["status", "--role", "ex-architect", "--state", "waiting-agent", "--now", "the role's own", "--waiting-for"]
    capsys.readouterr()
    assert bd.main(wait + ["ex-builder"]) == 0
    assert "\nex-builder-4 running too: a wait on its work names it (--waiting-for ex-builder-4) - its finish " \
           "tells a wait on it, not one on ex-builder\n" in capsys.readouterr().out
    assert bd.main(wait + ["ex-builder-4"]) == 0 and "running too" not in capsys.readouterr().out
    monkeypatch.setattr(bd, "live_agents", lambda: (_ for _ in ()).throw(role_sessions.Unreadable("placeholder")))
    assert bd.main(wait + ["ex-builder"]) == 0 and "running too" not in capsys.readouterr().out


def test_a_corners_name_and_state_stay_whole_beside_two_pills(tmp_path, monkeypatch):
    """The UI steward's measure of the mailbox's pill (2026-11-04), at the reviewer's smaller window, 1229x673: a stall
    pill and the messages' pill, each kept whole at up to 45% of the head, squeezed the state to 0 px and wrapped the
    role's name onto two lines. The name and the state now keep their width and the pills shorten, their text on hover.
    A role with no corner has its pill on a line of its own under the corners, its name first (message #14) - not in
    the header, which is full at this size with "Main held" and "Nothing is moving" (the steward's measure: the count
    cut). The real page from a scratch Board, in a headless browser; skipped where Playwright is not installed."""
    sync_api = pytest.importorskip("playwright.sync_api")
    import importlib.util
    import threading
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    said = 'REQUEST "placeholder" <b>x</b>'        # a role's text, a quote and a tag in it, into a title attribute
    bs.board.send("ex-operator", "ex-architect", said)
    bs.board.send("ex-operator", "ex-demo-operator", "REQUEST placeholder")      # a role with no corner
    bs.board.hold("ex-operator", "the placeholder fix round abc1234, its gate")      # the header as full as it gets
    monkeypatch.setattr(bs, "quiet", lambda *a, **k: {"since": 1893600000, "minutes": 52, "stuck": {"ex-builder": "ex-verifier"},
                                                      "next": {"ex-builder": "placeholder next"}})
    monkeypatch.setattr(bs.LIVE, "get", lambda: {"ex-architect": {"status": "idle", "last_prompt": None, "session_id": None}})
    monkeypatch.setattr(bs, "stalled", lambda st, lv, shown, also: "waiting for ex-builder for 3 h 12 min"
                        if lv else None)
    server = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_api.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1229, "height": 673}, device_scale_factor=2)
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/", timeout=PAGE_LOAD_MS)
            corner = page.locator(".corner", has=page.locator(".rname", has_text="ex-architect"))
            corner.locator(".stall").nth(1).wait_for()
            got = corner.evaluate("""c => { const r = c.querySelector(".rname"), b = c.querySelector(".badge");
                return {name: r.getBoundingClientRect().height, line: parseFloat(getComputedStyle(r).lineHeight),
                        badge: b.clientWidth, needs: b.scrollWidth,
                        pills: [...c.querySelectorAll(".stall")].map(s => s.title)}; }""")
            strip = page.evaluate(STRIP)
            bs.board.done(2, "ex-demo-operator")
            page.reload()
            corner.locator(".stall").nth(1).wait_for()
            after = page.evaluate(STRIP)
            browser.close()
    finally:
        server.shutdown()
    assert got["pills"] == ["waiting for ex-builder for 3 h 12 min", got["pills"][1]] and \
        got["pills"][1].startswith("message #1 from ex-operator") and got["pills"][1].endswith(": " + said), got
    assert got["name"] < 1.5 * got["line"], f"the role's name wrapped: {got}"
    assert 0 < got["needs"] <= got["badge"], f"the state cut: {got}"
    assert not strip["in_header"] and strip["after_roles"] == "cornerless", strip
    assert strip["height"] < 1.5 * strip["line"], f"the line under the corners is more than one line: {strip}"
    assert strip["name"][0] <= strip["name"][1] and strip["pill"][0] <= strip["pill"][1], f"cut: {strip}"
    assert strip["text"] == "1 open message" and strip["title"].startswith("message #2 from ex-operator") and \
        strip["title"].endswith(": REQUEST placeholder"), strip
    assert after["height"] == 0 and after["header"] == strip["header"], f"done, the line goes; the header unchanged: {after}"


LIST = """() => { const q = document.getElementById("qlist");
    return {title: document.getElementById("qtitle").textContent, back: document.getElementById("toggle").textContent,
            wide: [q.scrollWidth, q.clientWidth],
            cards: [...q.querySelectorAll(".msg")].map(c => ({head: c.querySelector(".head").textContent,
                    text: c.querySelector(".ans").textContent, cut: c.scrollWidth > c.clientWidth})),
            empty: (q.querySelector(".empty") || {}).textContent || "",
            pressed: Object.fromEntries([...document.querySelectorAll("button[data-msgs]")].map(b => [b.dataset.msgs, b.getAttribute("aria-pressed")])),
            focus: [document.activeElement.dataset.msgs || "", getComputedStyle(document.activeElement).outlineStyle + " " +
                    getComputedStyle(document.activeElement).outlineWidth,          // the shorthand's order is Chromium's
                    getComputedStyle(document.activeElement).outlineOffset]}; }"""


def test_a_link_to_an_item_opens_the_list_that_holds_it(tmp_path, monkeypatch):
    """Board #165 A: the #item-N link that `ask` prints did nothing. It opens the item's own list - waiting, deferred,
    or answered and withdrawn - with the card in view, at the page's load and on a page already open, whatever view is
    open; a link to no item changes nothing. The real page from a scratch Board, headless; skipped without
    Playwright."""
    sync_api = pytest.importorskip("playwright.sync_api")
    import importlib.util
    import threading
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    for n in range(1, 13):                          # enough of each kind that the one linked is below the fold
        bs.board.ask("ex-architect", f"placeholder {n}", "placeholder body\n" * 8)
        if n % 3 == 0:
            bs.board.defer(n)
        if n % 3 == 1:
            bs.board.withdraw(n, "placeholder")
    bs.board.qa("ex-architect", "placeholder question", "placeholder answer")
    monkeypatch.setattr(bs.LIVE, "get", lambda: {})
    server = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    seen = {}
    look = """id => { const e = document.getElementById(id), r = e && e.getBoundingClientRect();
        return [document.getElementById("qtitle").textContent, !!e && r.top >= 0 && r.top < innerHeight]; }"""
    try:
        with sync_api.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1229, "height": 673})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/#item-11", timeout=PAGE_LOAD_MS)
            page.locator("#item-11").wait_for()
            page.wait_for_function("document.querySelector('#item-11').getBoundingClientRect().top < innerHeight")
            seen["at the load"] = page.evaluate(look, "item-11")
            for name, hash_, view in (("withdrawn", "item-1", None), ("deferred", "item-12", None),
                                      ("waiting", "item-11", "landtoggle"), ("no item", "item-99", None),
                                      ("a question", "qa-1", "tokentoggle")):
                if view:
                    page.evaluate("id => document.getElementById(id).click()", view)
                page.evaluate("""h => new Promise(r => {
                    addEventListener("hashchange", () => setTimeout(r, 0), {once: true}); location.hash = h; })""",
                              "#" + hash_)
                seen[name] = page.evaluate(look, hash_)
            browser.close()
    finally:
        server.shutdown()
    assert seen == {"at the load": ["Questions for you (4)", True], "withdrawn": ["Answered and withdrawn (4)", True],
                    "deferred": ["Deferred (4)", True], "waiting": ["Questions for you (4)", True],
                    "no item": ["Questions for you (4)", False],
                    "a question": ["Your questions and the answers (1)", True]}, seen
    assert errors == []


@pytest.mark.parametrize("size", [(1229, 673), (1864, 1033)])
def test_a_pill_of_open_messages_lists_each_one(tmp_path, monkeypatch, size):
    """The reviewer, 2026-11-05: "agent boards show open mess [messages] w/o [without] drill-down" - the count, and no
    way on the page to read them. A click on the pill (or Enter, it is a button) lists that role's open messages in the
    questions' place, oldest first: each its number, sender, time and text, the text whole - a long path wraps, the
    list never scrolls sideways; Back returns. The cornerless line's pill does the same; a message marked done leaves
    the list at the next refresh. girsa-ui-steward's look (2026-11-05): the pill a toggle, aria-pressed while its list
    is open, and its keyboard focus a 1px outline 2px off - kept on the pill through the redraw. The real page from a
    scratch Board, headless; skipped without Playwright."""
    sync_api = pytest.importorskip("playwright.sync_api")
    import importlib.util
    import threading
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    said = ['REQUEST "placeholder" <b>x</b>',
            "ANSWER placeholder, on two lines:\nthe pictures in /private/tmp/" + "placeholder_folder_" * 16 + "strip.png"]     # no hyphen to break at, wider than the page
    bs.board.send("ex-operator", "ex-architect", said[0])
    bs.board.send("ex-verifier", "ex-architect", said[1])
    bs.board.send("ex-operator", "ex-demo-operator", "REQUEST placeholder three")      # a role with no corner
    bs.board.qa("ex-architect", "placeholder question", "placeholder answer")
    monkeypatch.setattr(bs.LIVE, "get", lambda: {})
    server = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_api.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": size[0], "height": size[1]})
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/", timeout=PAGE_LOAD_MS)
            pill = page.locator(".corner", has=page.locator(".rname", has_text="ex-architect")).locator("button.stall")
            pill.wait_for()
            first = page.evaluate(LIST)
            pill.focus()
            page.keyboard.press("Enter")
            listed = page.evaluate(LIST)
            page.keyboard.press("Enter")
            closed = page.evaluate(LIST)
            page.click("#cornerless button.stall")
            other = page.evaluate(LIST)
            page.evaluate("""() => new Promise(r => { addEventListener("hashchange", () => setTimeout(r, 0), {once: true});
                                                       location.hash = "#qa-1"; })""")
            linked = page.evaluate(LIST)
            page.click("#toggle")
            back = page.evaluate(LIST)
            page.click("#cornerless button.stall")
            bs.board.done(3, "ex-demo-operator")
            page.evaluate("refresh(true)")
            gone = page.evaluate(LIST)
            browser.close()
    finally:
        server.shutdown()
    assert first["title"] == "Questions for you" and not first["cards"], first
    assert listed["title"] == "Open messages to ex-architect (2)" and listed["back"] == "Back", listed
    assert [c["text"] for c in listed["cards"]] == said, "each text whole, escaped, oldest first"
    heads = [c["head"] for c in listed["cards"]]
    assert heads[0].startswith("ex-operatormessage #1") and heads[1].startswith("ex-verifiermessage #2"), heads
    assert all(len(h.split("#")[1]) > 6 for h in heads), f"a time after the number: {heads}"
    assert not any(c["cut"] for c in listed["cards"]) and listed["wide"][0] <= listed["wide"][1], listed
    assert first["pressed"] == {"ex-architect": "false", "ex-demo-operator": "false"}, first
    assert listed["pressed"] == {"ex-architect": "true", "ex-demo-operator": "false"}, listed
    assert listed["focus"][0] == "ex-architect" and listed["focus"][1] == "solid 1px" and \
        listed["focus"][2] == "2px", f"the focus on the pill, outlined: {listed['focus']}"
    assert closed["title"] == "Questions for you" and closed["pressed"]["ex-architect"] == "false" and \
        closed["focus"][0] == "ex-architect", f"Enter again closes the list: {closed}"
    assert other["title"] == "Open messages to ex-demo-operator (1)" and \
        [c["text"] for c in other["cards"]] == ["REQUEST placeholder three"], other
    assert other["pressed"] == {"ex-architect": "false", "ex-demo-operator": "true"}, other
    assert linked["title"] == "Your questions and the answers (1)" and not linked["cards"] and \
        "true" not in linked["pressed"].values(), f"a link to a Q&A closes the list (girsa-verifier's LOW 1): {linked}"
    assert back["title"] == "Questions for you" and not back["cards"] and "true" not in back["pressed"].values(), back
    assert gone["title"] == "Open messages to ex-demo-operator (0)" and not gone["cards"] and \
        gone["empty"] == "No message to ex-demo-operator is open.", gone


WORDS = """() => { const line = el => { const r = el.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.height)]; };
    const head = [...document.querySelectorAll(".qhead button")].filter(b => !b.hidden && b.getBoundingClientRect().width);
    return {badges: [...document.querySelectorAll(".corner .chead")].map(h => { const b = h.querySelector(".badge");
                return {words: b.textContent, cut: b.scrollWidth > b.clientWidth, rects: b.getClientRects().length,
                        row: line(b)[0] < line(h.querySelector(".rname"))[0] + line(h.querySelector(".rname"))[1]}; }),
            toggle: document.getElementById("landtoggle").textContent,
            tops: [...new Set(head.map(b => line(b)[0]))], heights: [...new Set(head.map(b => line(b)[1]))],
            wide: [document.documentElement.scrollWidth, innerWidth],
            title: document.getElementById("qtitle").textContent,
            rows: [...document.querySelectorAll("#qlist .landing .head")].map(h => h.textContent)}; }"""


START_FITS = """() => {
    const c = s => [...document.querySelectorAll(".corner")].find(x => x.querySelector(".rname").textContent === s);
    const head = s => Math.round(c(s).querySelector(".chead").getBoundingClientRect().height);
    const why = c("ex-ui-steward").querySelector(".chead .tele span");
    const last = s => { const k = c(s), dd = [...k.querySelectorAll(".rows dd")].pop();
        return Math.round(k.getBoundingClientRect().bottom - parseFloat(getComputedStyle(k).paddingBottom)
                          - dd.getBoundingClientRect().bottom); };
    return {heads: [head("ex-operator"), head("ex-ui-steward"), head("ex-architect")],
            starts: ["ex-operator", "ex-ui-steward", "ex-architect"].map(s => !!c(s).querySelector("button[data-start]")),
            why: why.textContent, cut: why.scrollWidth > why.clientWidth, spare: last("ex-operator")}; }"""


def test_a_corners_start_keeps_its_head_one_line_at_the_smaller_window(tmp_path, monkeypatch):
    """girsa-ui-steward on step 2's look (3007d79, notes/PLAN-RELATIONSHIPS.md): the Start in a corner's head is as
    tall as the .stall beside it - the question cards' .change made the head 28px against 20, cut a corner's last row
    and the "Not restarted" reason at the reviewer's smaller window (1229x673). Measured there: a head with a Start
    and one without the same height, the reason whole, the operator's last row inside its corner. The real page from
    a scratch Board, headless; skipped without Playwright."""
    sync_api = pytest.importorskip("playwright.sync_api")
    import threading
    bs = _on_call_project(tmp_path, monkeypatch)
    bd = bs.board
    bd.set_status("ex-operator", now="a placeholder landing of the second step", done="a placeholder pin made",
                  next_="the placeholder push, on the reviewer's word")
    bd.landed("ex-ui-steward", "- a placeholder look answered", "u1")
    bd.session_event("ex-ui-steward", "end", "u1", reason="clear", said="again")
    bd.session_event("ex-ui-steward", "not-started", why="twice")
    monkeypatch.setattr(bs.LIVE, "get", lambda: {"ex-architect": {"status": "idle", "last_prompt": None,
                                                                  "session_id": "a1"}})
    server = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_api.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1229, "height": 673})
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/", timeout=PAGE_LOAD_MS)
            page.locator("button[data-start]").first.wait_for()
            got = page.evaluate(START_FITS)
            browser.close()
    finally:
        server.shutdown()
    assert got["starts"] == [True, True, False], got
    assert got["heads"][0] == got["heads"][1] == got["heads"][2], f"a head with a Start is as tall as one without: {got}"
    assert got["why"] == "Not restarted: finished twice in 10 min" and not got["cut"], got
    assert got["spare"] >= 0, f"the operator's last row inside its corner: {got}"


@pytest.mark.parametrize("size", [(1229, 673), (1864, 1033)])
def test_a_finished_session_reads_finished_on_the_page_at_both_window_sizes(tmp_path, monkeypatch, size):
    """The reviewer, 2026-11-10 (the first project's Board #183): a session finishes, a change lands - so the corner's
    "Landed 09:56" is "Finished 09:56", and the page's list "Finished sessions (N)", its rows "finished <when>".
    girsa-ui-steward's look (2026-11-10): the words are longer - at the reviewer's smaller window and the larger, a
    corner's whole line (its time, how long it ran, which session of the day) still stands on one line, uncut, and
    the footer's toggle neither wraps nor pushes a neighbour to a second row; the case as it was in each place. The
    real page from a scratch Board, every role finished, headless; skipped without Playwright."""
    sync_api = pytest.importorskip("playwright.sync_api")
    import importlib.util
    import threading
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(tmp_path))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    roles = ["ex-" + s for s in ("operator", "builder", "verifier", "ui-steward", "architect")]
    for n, role in enumerate(roles):
        for sid, start in ((f"a{n}", "2030-01-02T07:00:00+02:00"), (f"b{n}", "2030-01-02T09:00:00+02:00")):
            (tmp_path / f"{sid}.jsonl").write_text(json.dumps({"type": "agent-name", "agentName": role}) + "\n" +
                                                   json.dumps({"type": "user", "timestamp": start}) + "\n", encoding="utf-8")
            os.utime(tmp_path / f"{sid}.jsonl", (1893600000, 1893600000))
        bs.board.landed(role, "- placeholder work done\n- open: a placeholder", f"b{n}", at="2030-01-02T20:45:00+02:00")
    monkeypatch.setattr(bs.LIVE, "get", lambda: {})
    server = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_api.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": size[0], "height": size[1]})
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/", timeout=PAGE_LOAD_MS)
            page.locator("#landtoggle").wait_for()
            first = page.evaluate(WORDS)
            page.click("#landtoggle")
            listed = page.evaluate(WORDS)
            browser.close()
    finally:
        server.shutdown()
    assert len(first["badges"]) == 5, first
    for b in first["badges"]:
        assert b["words"].startswith("Finished ") and b["words"].endswith(" · 11 h 45 min · session 2 of the day"), b
        assert not b["cut"] and b["rects"] == 1 and b["row"], f"the corner's line whole, on one line beside its name: {b}"
    assert first["toggle"] == "Finished sessions (5)" and len(first["tops"]) == 1 and len(first["heights"]) == 1, \
        f"the footer's buttons on one row, none wrapped: {first}"
    assert first["wide"][0] <= first["wide"][1], first
    assert listed["title"] == "Finished sessions (5)" and len(listed["rows"]) == 5, listed
    assert all("finished " in r and "Finished" not in r and "landed" not in r for r in listed["rows"]), listed["rows"]


SIGN = """() => { const c = document.getElementById("copied");
    return {shown: !c.hidden && c.getBoundingClientRect().width > 0, words: c.textContent}; }"""


def test_text_selected_on_the_board_is_copied_with_no_keystroke(tmp_path, monkeypatch):
    """The reviewer, 2026-11-05: "girsa board should auto-copy highlighted text inthe c-b [clipboard]". Text selected
    with the mouse (here a double-click on a word of a question) is on the clipboard as the button comes up, and
    "Copied" shows beside the pointer, then goes; a write the browser refuses says "Not copied" (girsa-ui-steward's
    words). Not copied (girsa-verifier's two LOW 1s, each gesture its probe's): one a click lands in while it is still
    highlighted (P3); a drag in an answer's box - selecting a draft to replace it would overwrite what was brought to
    paste (P6b); a right click, which selects a word on a Mac (P5). A drag ending over a link is copied - the selection
    is the reader's. The real page from a scratch Board, headless, its clipboard granted; skipped without Playwright."""
    sync_api = pytest.importorskip("playwright.sync_api")
    import importlib.util
    import threading
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    bs.board.ask("ex-builder", "Placeholder decision about copying", body="Read the placeholder page https://example.org/x")
    monkeypatch.setattr(bs.LIVE, "get", lambda: {})
    server = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_api.sync_playwright() as p:
            browser = p.chromium.launch()
            ctx = browser.new_context(viewport={"width": 1229, "height": 673},
                                      permissions=["clipboard-read", "clipboard-write"])
            page = ctx.new_page()
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/", timeout=PAGE_LOAD_MS)
            page.locator(".card .title").wait_for()
            clip = lambda: page.evaluate("navigator.clipboard.readText()")       # noqa: E731
            page.evaluate("navigator.clipboard.writeText('brought to paste')")
            page.dblclick(".card .title", position={"x": 20, "y": 10})      # on its first word
            page.wait_for_function("!document.getElementById('copied').hidden", timeout=3000)   # once the write resolves
            selected = page.evaluate("getSelection().toString()")
            copied, sign = clip(), page.evaluate(SIGN)
            page.wait_for_timeout(1500)
            later = page.evaluate(SIGN)
            page.evaluate("navigator.clipboard.writeText('copied later in a pane')")
            page.click(".card .title", position={"x": 20, "y": 10})         # one click inside the word still highlighted
            page.wait_for_timeout(300)
            clicked = [clip(), page.evaluate(SIGN)["shown"]]
            def drag(start, end):             # (x, y) to (x, y), the button down between, then time for a write
                page.mouse.move(*start)
                page.mouse.down()
                page.mouse.move(*end, steps=8)
                page.mouse.up()
                page.wait_for_timeout(300)
            page.fill("textarea", "a placeholder draft")
            page.dblclick(".card .title", position={"x": 20, "y": 10})      # a word held as the drag starts: it moves
            page.wait_for_function("!document.getElementById('copied').hidden", timeout=3000)
            page.evaluate("() => { document.getElementById('copied').hidden = true; }")
            page.evaluate("navigator.clipboard.writeText('brought to paste')")
            b = page.locator("textarea").bounding_box()
            drag((b["x"] + 4, b["y"] + 8), (b["x"] + 90, b["y"] + 8))
            in_box = [page.evaluate("(t => t.value.slice(t.selectionStart, t.selectionEnd))(document.querySelector('textarea'))"),
                      clip(), page.evaluate(SIGN)]
            page.evaluate("navigator.clipboard.writeText('brought to paste')")
            t = page.locator(".card .title").bounding_box()
            page.mouse.click(t["x"] + 20, t["y"] + 10, button="right")
            page.wait_for_timeout(300)
            right = [page.evaluate("getSelection().toString()"), clip(), page.evaluate(SIGN)["shown"]]
            page.evaluate("navigator.clipboard.writeText('brought to paste')")
            body, a = page.locator(".card .body").bounding_box(), page.locator(".card .body a").bounding_box()
            drag((body["x"] + 2, body["y"] + 8), (a["x"] + a["width"] / 2, a["y"] + a["height"] / 2))
            on_link = [page.evaluate("getSelection().toString()"), clip(), page.evaluate(SIGN)["shown"], page.url]
            page.evaluate("() => { document.getElementById('copied').hidden = true; }")
            page.evaluate("() => { navigator.clipboard.writeText = () => Promise.reject(new Error('refused')); }")   # a browser saying no
            page.dblclick(".card .title", position={"x": 20, "y": 10})
            page.wait_for_function("!document.getElementById('copied').hidden", timeout=3000)
            refused = page.evaluate(SIGN)
            browser.close()
    finally:
        server.shutdown()
    assert selected.strip() in "Placeholder decision about copying" and selected.strip(), selected
    assert copied == selected, f"the selection, not {copied!r}"
    assert sign == {"shown": True, "words": "Copied"} and not later["shown"], (sign, later)
    assert clicked == ["copied later in a pane", False], f"a click in the old selection copied it again: {clicked}"
    assert in_box[0] and in_box[1] == "brought to paste" and not in_box[2]["shown"], f"the box's selection copied: {in_box}"
    assert right[1:] == ["brought to paste", False], f"a right click copied {right[0]!r}: {right}"
    assert on_link[0].startswith("Read the placeholder page") and on_link[1] == on_link[0] and on_link[2] and \
        on_link[3].rstrip("/").endswith(str(server.server_address[1])), f"a drag ending on a link: {on_link}"
    assert refused == {"shown": True, "words": "Not copied"}, f"a refused copy never reads as done: {refused}"


def _open_project(tmp_path, monkeypatch):
    """(The Board of a project whose ex-builder has two trees, what `open` was run with, its answer to change)."""
    import subprocess as _sp
    bs = _on_call_project(tmp_path, monkeypatch)
    conf = tmp_path / ".claude" / "mishmeret.json"
    cfg = json.loads(conf.read_text(encoding="utf-8"))
    for r in cfg["roles"]:
        if r["name"] == "ex-builder":
            r["worktrees"] = [str(tmp_path / "one"), str(tmp_path / "two")]
    conf.write_text(json.dumps(cfg), encoding="utf-8")
    bs.config._LOADED.clear()
    for tree in ("one", "two", "."):
        (tmp_path / tree / "notes").mkdir(parents=True)
        (tmp_path / tree / "notes" / "x.md").write_text(f"placeholder of {tree}", encoding="utf-8")
    opened, answer = [], {"rc": 0, "err": ""}

    def run(cmd, **kw):
        opened.append(cmd)
        if answer["rc"] is None:            # an `open` that never returns
            raise _sp.TimeoutExpired(cmd, kw["timeout"])
        return _sp.CompletedProcess(cmd, answer["rc"], "", answer["err"])
    monkeypatch.setattr(bs.subprocess, "run", run)
    monkeypatch.setattr(bs.sys, "platform", "darwin")
    monkeypatch.setattr(bs.LIVE, "get", lambda: {})
    return bs, opened, answer


def test_a_file_named_on_the_board_is_opened_as_text_and_never_run(tmp_path, monkeypatch):
    """Board #10 A (notes/PLAN-BOARD-OPEN.md; mishmeret-architect's conditions 1, 2, 3 and 5): /api/open runs `open -t`
    on the file, a `.command` and an executable with no extension too - plain `open` runs those in Terminal - and only
    from the page's own origin. A relative path is read in the trees of the role that wrote it, else in the root. A
    folder, a missing file, another project's role, a file in a pin by its path or by a link (Board #212 A), a machine
    that is not a Mac: said to the page, nothing opened."""
    import threading
    import urllib.error
    import urllib.request
    bs, opened, answer = _open_project(tmp_path, monkeypatch)
    real = lambda *p: os.path.realpath(os.path.join(str(tmp_path), *p))       # noqa: E731
    for name in ("run.command", "tool"):
        (tmp_path / name).write_text("#!/bin/sh\n", encoding="utf-8")
        (tmp_path / name).chmod(0o755)
    (tmp_path / "two" / "notes" / "second.md").write_text("placeholder", encoding="utf-8")
    (tmp_path / "link.md").symlink_to(tmp_path / "tool")
    (tmp_path / "Ex.app").mkdir()
    monkeypatch.setenv("HOME", str(tmp_path))
    server = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]

    def post(path, role="ex-builder", origin=None):
        req = urllib.request.Request(f"http://127.0.0.1:{port}/api/open", data=json.dumps({"path": path, "role": role}).encode(),
                                     headers={"Content-Type": "application/json",
                                              "Origin": origin or f"http://127.0.0.1:{port}"})
        try:
            r = urllib.request.urlopen(req)
            return r.status, r.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()
    try:
        assert post("~/tool", origin="http://elsewhere.example")[0] == 403 and opened == [], "another page's click"
        for path, role, want in ((str(tmp_path / "run.command"), "ex-builder", real("run.command")),
                                 ("~/tool", "Other/other-role", real("tool")), ("~/link.md", "ex-builder", real("tool")),
                                 ("notes/x.md", "ex-builder", real("one", "notes", "x.md")),
                                 ("notes/second.md", "ex-builder", real("two", "notes", "second.md")),
                                 ("notes/x.md", "ex-verifier", real("notes", "x.md"))):
            opened.clear()
            assert post(path, role) == (200, want), (path, role)
            assert opened == [["open", "-t", "--", want]], opened
        opened.clear()
        (tmp_path / "pic.png").write_bytes(b"\x89PNG\r\n\x1a\n\0placeholder")
        (tmp_path / "shut.md").write_text("placeholder", encoding="utf-8")
        (tmp_path / "shut.md").chmod(0)
        pinned = tmp_path / ".pins" / "0a1b2c3" / "core.md"
        pinned.parent.mkdir(parents=True)
        pinned.write_text("placeholder", encoding="utf-8")
        (tmp_path / "one" / "notes" / "core.md").symlink_to(pinned)
        for path, role, why in (("~/.pins/0a1b2c3/core.md", "ex-builder", "core.md is in a pin, which nobody changes in place"),
                                ("notes/core.md", "ex-builder", f"{real('.pins', '0a1b2c3', 'core.md')} is in a pin, "
                                                                "which nobody changes in place"),
                                ("~/Ex.app", "ex-builder", "Ex.app is a folder"),
                                ("~/pic.png", "ex-builder", "pic.png is not text"),
                                ("~/shut.md", "ex-builder", f"Permission denied: '{real('shut.md')}'"),
                                ("notes/none.md", "ex-builder", "one/notes/none.md is not there"),
                                ("notes/x.md", "Other/other-role", "Other/other-role has no tree in this project's config")):
            code, said = post(path, role)
            assert code == 409 and said.endswith(why), (path, role, said)
        monkeypatch.setattr(bs.sys, "platform", "linux")
        assert post("~/tool") == (409, "the Board opens a file on macOS alone") and opened == [], opened
        monkeypatch.setattr(bs.sys, "platform", "darwin")
        answer.update(rc=1, err="placeholder: no application\n")
        assert post("~/tool") == (409, "placeholder: no application"), "open's own refusal, to the page"
        answer.update(rc=None)
        assert post("~/tool") == (504, "open did not return in 60 s")
    finally:
        server.shutdown()


def test_a_path_in_a_roles_words_is_a_link_that_opens_it(tmp_path, monkeypatch):
    """Board #10 A (notes/PLAN-BOARD-OPEN.md; conditions 4 and 5): the page links a path with a folder and an extension,
    its text what opens, a `:line` outside it - not one inside an address, after a placeholder, or with no extension; and
    a relative one only in the words of a role of this project. A click posts it, with its role, and the page says what
    was opened, or why not; in an option it does not answer the question. A drag that selects in it copies and opens
    nothing (copy on select). The real page from a scratch Board, headless; `open` a stub."""
    import threading
    from playwright import sync_api
    bs, opened, answer = _open_project(tmp_path, monkeypatch)
    one = os.path.realpath(str(tmp_path / "one" / "notes" / "x.md"))
    body = ("See notes/x.md:12, '~/notes/y.txt' (/ex/z.py). Not <pin>/notes/x.md, $T/notes/x.md, main/a..HEAD, and/or, ~/notes "
            "or notes/x.md-old; https://example.org/notes/x.md is an address.")
    item = bs.board.ask("ex-builder", "Placeholder decision", body, "decision",
                        ["a=Do Y | as notes/x.md has it", "b=Leave it | see http://127.0.0.1:1/placeholder"])
    server = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_api.sync_playwright() as p:
            browser = p.chromium.launch()
            ctx = browser.new_context(viewport={"width": 1229, "height": 673}, permissions=["clipboard-read", "clipboard-write"])
            page = ctx.new_page()
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/", timeout=PAGE_LOAD_MS)
            page.locator(".card .title").wait_for()
            links = page.evaluate("[...document.querySelectorAll('.card .body :is(a, .path)')].map(a => a.textContent)")
            other = page.evaluate("""() => { const d = document.createElement('div');
                d.innerHTML = linkify('Read notes/x.md and ~/notes/y.txt', 'Other/other-role');
                return [...d.querySelectorAll('.path')].map(a => a.textContent); }""")
            def says():                  # the sign at the window's foot, once the click is answered; then taken away
                page.wait_for_function("document.getElementById('opened').textContent", timeout=3000)
                return page.evaluate("""() => { const s = document.getElementById('opened'), words = s.textContent;
                    s.textContent = ''; return words; }""")
            page.locator(".card .body .path").first.click()
            said = [says(), list(opened)]
            assert said == ["Opened " + one, [["open", "-t", "--", one]]], said
            opened.clear()
            page.locator(".card .opt .path").click()
            says()
            page.wait_for_timeout(300)                    # an answer is a request of its own; and it takes the card away
            in_option = [list(opened), bs.board.items()[item["id"]]["answer"]]
            assert in_option == [[["open", "-t", "--", one]], None], f"a path in an option answered it: {in_option}"
            opened.clear()
            page.dblclick(".card .title", position={"x": 20, "y": 10})      # a word held: a click in a button keeps it
            page.locator(".card .opt .path").click()
            page.wait_for_timeout(300)
            assert opened == [["open", "-t", "--", one]], f"a click with a word selected elsewhere: {opened}"
            says()
            page.locator(".card .opt a").click()          # a page of its own, on a port that nothing answers
            page.wait_for_timeout(300)
            in_option = [len(ctx.pages), bs.board.items()[item["id"]]["answer"]]
            assert in_option == [2, None], f"an address in an option answered it: {in_option}"
            opened.clear()
            answer.update(rc=1, err="placeholder: no application")
            page.locator(".card .body .path").first.focus()
            page.keyboard.press("Enter")
            refused = says()
            opened.clear()
            b = page.locator(".card .body .path").first.bounding_box()
            page.mouse.move(b["x"] + 2, b["y"] + b["height"] / 2)
            page.mouse.down()
            page.mouse.move(b["x"] + b["width"] - 2, b["y"] + b["height"] / 2, steps=8)
            page.mouse.up()
            page.wait_for_function("!document.getElementById('copied').hidden", timeout=3000)
            page.wait_for_timeout(300)                    # what an opening, were there one, would take
            dragged = [page.evaluate("getSelection().toString()"), page.evaluate("navigator.clipboard.readText()"),
                       page.evaluate(SIGN)["words"], list(opened)]
            page.route("**/api/open", lambda r: r.abort())        # the server gone, as at its restart
            page.locator(".card .body .path").first.focus()
            page.keyboard.press("Enter")
            gone = says()
            browser.close()
    finally:
        server.shutdown()
    assert gone == "Not opened: the Board's server does not answer", gone
    assert links == ["notes/x.md", "~/notes/y.txt", "/ex/z.py", "https://example.org/notes/x.md"], links
    assert other == ["~/notes/y.txt"], other
    assert refused == "Not opened: placeholder: no application", refused
    assert dragged[0] and dragged[0] in "notes/x.md" and dragged[1:] == [dragged[0], "Copied", []], dragged


def test_the_boards_corners_and_mockup_pages(tmp_path, monkeypatch):
    """The reviewer, 2026-10-10: "divide it up like these screens, so each agent has it's own corner to report status -
    what it is working on, what just finished and what is next - always in the same place, no scrolling. status should
    be Idle / Working / Waiting for agent X / waiting for input from Reviewer - each with a color ... mockups are in a sep
    window - always A on left B on right with arrow keys left and right for multiple pages." Placeholder reports."""
    import importlib.util
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    spec = importlib.util.spec_from_file_location("board", os.path.join(PKG, "board.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    # a corner keeps each field's last value; a report changes only what it names
    bd.set_status("ex-builder", now="placeholder work", next_="placeholder next")
    bd.set_status("ex-builder", done="placeholder done", state="waiting-agent", waiting_for="ex-verifier")
    st = bd.statuses()["ex-builder"]
    assert (st["now"], st["done"], st["next"], st["state"], st["waiting_for"]) == \
        ("placeholder work", "placeholder done", "placeholder next", "waiting-agent", "ex-verifier")
    for bad in (dict(role="someone", now="x"), dict(role="ex-builder"), dict(role="ex-builder", state="asleep"),
                dict(role="ex-builder", state="waiting-agent"), dict(role="ex-builder", waiting_for="ex-verifier"),
                dict(role="ex-builder", state="waiting-agent", waiting_for="ex-builder")):
        try:
            bd.set_status(**bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad}")
    # the running session decides first; a reported wait shows only while idle, and only until a prompt comes after it
    assert bd.shown_state(st, None, [])[0] == "not-running"
    assert bd.shown_state(st, "busy", [3])[0] == "working"
    assert bd.shown_state(st, "waiting", [])[0] == "waiting-reviewer"
    assert bd.shown_state(st, "idle", [3]) == ("waiting-reviewer", "Waiting for the Reviewer - #3 below")
    assert bd.shown_state(st, "idle", [], last_prompt=None) == ("waiting-agent", "Waiting for ex-verifier")
    assert bd.shown_state(st, "idle", [], last_prompt="2000-01-01T00:00:00Z")[0] == "waiting-agent"
    assert bd.shown_state(st, "idle", [], last_prompt="2999-01-01T00:00:00Z")[0] == "idle", "a stale report shown"
    assert bd.shown_state(bd.statuses()["ex-operator"], "idle", [])[0] == "idle"
    # the Board #6, "A - Add a second badge": a working role's fresh reported wait shows beside Working
    assert bd.also_waiting(st, "busy", "2000-01-01T00:00:00Z") == "and waiting for ex-verifier"
    assert bd.also_waiting(st, "busy", "2999-01-01T00:00:00Z") is None, "a stale wait shown"
    assert bd.also_waiting(st, "idle") is None and bd.also_waiting(bd.statuses()["ex-operator"], "busy") is None
    # mock-ups: KEY=PATH ties an image to its option; page k shows A's and B's k-th images, A on the left
    pics = []
    for n in range(5):
        pic = tmp_path / f"m{n}.png"
        pic.write_bytes(b"\x89PNG placeholder")
        pics.append(str(pic))
    it = bd.ask("ex-builder", "Placeholder decision", "", "decision", ["A=One", "B=Two"], "A", [],
                [f"B={pics[0]}", f"A={pics[1]}", f"A={pics[2]}", f"B={pics[3]}", pics[4]])
    assert it["image_options"] == ["B", "A", "A", "B", None]
    assert [[(x["key"], x["n"]) for x in page] for page in bd.mockup_pages(it)] == \
        [[("A", 1), ("B", 0)], [("A", 2), ("B", 3)], [(None, 4)]]
    old = {"options": [], "images": ["a.png", "b.png", "c.png"]}          # an item written before images had options
    # a multi-day effort's plan: the whole list each time, the last publish counts; ended, it leaves the Board
    bd.set_plan("ex-builder", "Placeholder effort", ["done=one", "now=two", "next:1=three"])
    bd.set_plan("ex-builder", "Placeholder effort", ["done=one", "done=two", "now=three"], "placeholder note")
    got = bd.plans()
    assert len(got) == 1 and [(s["state"], s["depth"]) for s in got[0]["steps"]] == [("done", 0), ("done", 0), ("now", 0)]
    for bad in (["soon=x"], ["now:2=x"], ["now="], []):
        try:
            bd.set_plan("ex-builder", "Placeholder effort", bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad}")
    bd.end_plan("ex-builder", "Placeholder effort")
    assert bd.plans() == []
    # main held: one role at a time, released only by its holder (the Board #11, D3)
    assert bd.held() is None
    bd.hold("ex-builder", "placeholder landing")
    assert bd.held()["role"] == "ex-builder"
    for bad in (lambda: bd.hold("ex-verifier", "another landing"), lambda: bd.release("ex-verifier"),
                lambda: bd.hold("ex-builder", " ")):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError("a second hold, a release by another role, or a hold with no reason was accepted")
    bd.release("ex-builder")
    assert bd.held() is None
    bd.hold("ex-verifier", "placeholder landing")
    assert bd.held()["role"] == "ex-verifier"
    assert [[x["n"] for x in page] for page in bd.mockup_pages(old)] == [[0, 1], [2]]
    # the page: the corners in the tmux window's order, the arrow keys in the mock-up window, the states' colours
    page = open(os.path.join(PKG, "board_server.py"), encoding="utf-8").read()
    for needed in ('"ui-steward architect" "operator verifier" "builder builder"', 'e.key === "ArrowRight"',
                   'e.key === "ArrowLeft"', "--st-working", "--st-idle", "--st-waiting-agent", "--st-waiting-reviewer",
                   "!showDone && !showDeferred && !open.length && (data.plans || []).length"):   # the plan only while no question waits
        assert needed in page, needed
    # a corner's line boxes are never squeezed; a corner whose two-line entries do not fit shows one line each (the
    # reviewer, 2026-10-12: "on the architect corner of the board, second lines are cut off")
    for needed in ("grid-auto-rows:max-content", "fitCorners();", 'addEventListener("resize", fitCorners)',
                   '&& c.scrollHeight > c.clientHeight + 1) c.style.setProperty("--clamp", 1)'):
        assert needed in page, needed
    assert page.count("fitCorners();") == 2, "both places that draw the corners fit them"


def test_the_board_shows_the_visitors_report(tmp_path, monkeypatch):
    """The reviewer, 2026-10-28: "show the visitor stats on the board. updated twice a day for now" (Board #96): the
    Board serves traffic.json from its folder as written, says there is none before the first, and names a file it
    cannot read; the page's Visitors view draws it. A placeholder report in a temporary board."""
    import importlib.util
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    assert bs.visitors() == {"missing": True}
    (tmp_path / "board").mkdir(exist_ok=True)
    report = {"made": "2026-01-01T06:30:00Z", "logs_through": "2026-01-01T06:29:00Z", "sites": [
        {"site": "a demo", "kind": "demo", "days": [{"day": "2026-01-01", "visits": 2, "ours": 1, "phones": 1, "minutes_total": 9,
                                                    "minutes_median": 4.5, "minutes_longest": 6, "saved": 1, "saves": 3,
                                                    "checked": 0}]}]}
    (tmp_path / "board" / "traffic.json").write_text(json.dumps(report), encoding="utf-8")
    assert bs.visitors() == report
    (tmp_path / "board" / "traffic.json").write_text("{", encoding="utf-8")
    assert "could not be read" in bs.visitors()["error"]
    page = open(os.path.join(PKG, "board_server.py"), encoding="utf-8").read()
    assert 'id="visittoggle"' in page and 'fetch("/api/visitors")' in page and "visitorsTable()" in page
    assert 'self.path == "/api/visitors"' in page
    view = page[page.index("function visitorsTable()"):page.index("document.addEventListener(\"change\"")]
    assert 'x == null ? "?"' in view and "|| 0" not in view, "a number the report lacks is drawn ?, never 0 (A WRONG VALUE IS WORSE THAN A \"?\")"


def test_the_board_says_when_nothing_is_moving(tmp_path, monkeypatch, capsys):
    """The reviewer, 2026-10-28: "why are we stuck? not waiting for me" (every role idle 10:56-14:34, the builder's next
    piece held on conditions met hours before), then "go": no role working, nothing on the reviewer, no transcript
    written for QUIET_MIN minutes - the banner, and `board.py quiet`, which ends and so wakes the operator."""
    import importlib.util
    import threading
    from http.server import ThreadingHTTPServer
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(tmp_path))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    now = 2_000_000_000
    for sid, age in (("s1", 45), ("s2", 31)):
        (tmp_path / f"{sid}.jsonl").write_text("{}\n", encoding="utf-8")
        os.utime(tmp_path / f"{sid}.jsonl", (now - age * 60, now - age * 60))
    live = {"ex-builder": {"status": "idle", "session_id": "s1"}, "ex-verifier": {"status": "idle", "session_id": "s2"}}
    roles = {"ex-builder": {"shown": "idle", "next": "the land.py piece, after the steward's check"},
             "ex-verifier": {"shown": "waiting-agent", "next": None}}
    q = bs.quiet(roles, live, {}, None, now=now)
    assert q == {"since": now - 31 * 60, "minutes": 31, "next": {"ex-builder": "the land.py piece, after the steward's check",
                                                                 "ex-verifier": None},
                 "stuck": {"ex-verifier": None}}, q
    assert bs.quiet(roles, live, {}, None, now=now - 2 * 60) is None, "under QUIET_MIN since the last write"
    assert bs.quiet(dict(roles, **{"ex-verifier": {"shown": "working"}}), live, {}, None, now=now) is None
    unstuck = dict(roles, **{"ex-verifier": {"shown": "idle"}})
    assert bs.quiet(dict(roles, **{"ex-verifier": {"shown": "waiting-reviewer"}}), live, {}, None, now=now) is None
    item = {"answer": None, "withdrawn": None, "deferred": None}
    assert bs.quiet(unstuck, live, {1: item}, None, now=now) is None, "a question waits for the reviewer"
    assert bs.quiet(unstuck, live, {1: dict(item, deferred={"ts": "x"})}, None, now=now), "a deferred one does not"
    # 2026-10-30, 09:13-11:00: the verifier waited for the builder, whose turn had ended, while #108 waited for the
    # reviewer and the steward showed it - a wait on a role not working is stuck whatever waits for the reviewer
    morning = {"ex-builder": {"shown": "idle", "next": "land E M1"},
               "ex-verifier": {"shown": "waiting-agent", "waiting_for": "ex-builder", "next": None},
               "ex-ui-steward": {"shown": "waiting-reviewer", "next": None}}
    q2 = bs.quiet(morning, live, {108: item}, None, now=now)
    assert q2 and q2["stuck"] == {"ex-verifier": "ex-builder"}, q2
    # a chain that ends at the reviewer is no stall (ex-verifier's LOW on ff051e8e; 10-27 11:31: four roles waited
    # on the architect while it waited for the reviewer); a cycle is one
    chain = dict(morning, **{"ex-builder": {"shown": "waiting-agent", "waiting_for": "ex-architect", "next": None},
                             "ex-architect": {"shown": "waiting-reviewer", "next": None}})
    assert bs.quiet(chain, live, {108: item}, None, now=now) is None, "verifier on builder on architect on the reviewer"
    cycle = dict(morning, **{"ex-builder": {"shown": "waiting-agent", "waiting_for": "ex-verifier", "next": None}})
    assert bs.quiet(cycle, live, {108: item}, None, now=now)["stuck"] == {"ex-verifier": "ex-builder",
                                                                          "ex-builder": "ex-verifier"}
    assert bs.quiet(roles, live, {}, {"role": "ex-operator"}, now=now) is None, "main held: a landing runs"
    assert bs.quiet({}, {}, {}, None, now=now) is None, "no role running (the night): nothing to say"
    page = bs.PAGE
    assert '<div id="quiet"></div>' in page and "drawHeld(); drawUsage(); drawQuiet();" in page
    assert "`Nothing is moving since ${" in page and "waits for ${" in page
    # board.py quiet: reads the running Board, ends when it says quiet
    views = iter([{"quiet": None}, {"quiet": q2}])
    monkeypatch.setattr(bs, "board_view", lambda: next(views))
    monkeypatch.setattr(bs.board.time, "sleep", lambda s: None)
    server = ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        assert bs.board.main(["quiet", "--port", str(server.server_address[1])]) == 0
        out = capsys.readouterr().out
        assert out.startswith("NOTHING IS MOVING since ") and "(31 min)" in out
        assert "ex-verifier waits for ex-builder" in out, out
        # A TIMEOUT ON EVERY WATCHER (the reviewer, 2026-10-30): with no quiet, quiet ends after its timeout, and wait
        # does on an open item - each by default within the prompt cache's hour
        monkeypatch.setattr(bs, "board_view", lambda: {"quiet": None})
        bs.ANSWER.clear()      # the view swapped, the record and the sessions not: the kept answer would stand 5 s
        clock = iter(range(0, 10_000, 30))
        monkeypatch.setattr(bs.board.time, "time", lambda: next(clock))
        assert bs.board.main(["quiet", "--port", str(server.server_address[1]), "--timeout", "90"]) == 1
        assert capsys.readouterr().out.startswith("NO QUIET after 1 min")
    finally:
        server.shutdown()
        server.server_close()
    # nobody answers (a fence closes the port, or the server is down): said, never "no quiet"
    assert bs.board.main(["quiet", "--port", str(server.server_address[1]), "--timeout", "9000"]) == 2
    assert capsys.readouterr().out.startswith("IT CANNOT ASK")
    assert 0 < bs.board.WATCH_TIMEOUT < 60 * 60
    parser_defaults = open(os.path.join(PKG, "board.py"), encoding="utf-8").read()
    assert parser_defaults.count("type=float, default=WATCH_TIMEOUT)") == 2, "wait and quiet both time out"
    assert "  ex-builder: land E M1" in out and "  ex-verifier: nothing reported" in out


def test_a_session_tells_the_board_its_prompt_its_file_and_its_cache(tmp_path, monkeypatch):
    """Q&A #56 ideas 1, 2 and 5 (the reviewer, 2026-10-25: "1. 2. 3. 4. 5. go"): a permission prompt or a question dialog
    is recorded for the role's corner and cleared by the next tool run or prompt (an idle notice is not recorded); an
    Edit's file is recorded; the status line records the session's context and prompt cache; the corner draws them.
    Placeholder sessions in a temporary board."""
    import importlib.util
    import subprocess
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    bd = bs.board
    hook = PKG
    env = dict(os.environ, MISHMERET_BOARD_DIR=str(tmp_path / "board"))

    def run(script, **data):
        return subprocess.run([sys.executable, os.path.join(hook, script)], env=env, capture_output=True, text=True,
                              input=json.dumps(data))
    run("board_hook.py", session_id="s1", hook_event_name="Notification", notification_type="idle_prompt", message="idle")
    assert "prompt" not in bd.session_record("s1"), "an idle notice is not a prompt waiting for the reviewer"
    run("board_hook.py", session_id="s1", hook_event_name="Notification", notification_type="permission_prompt",
        message="Claude needs your permission to use Bash")
    assert bd.session_record("s1")["prompt"]["message"] == "Claude needs your permission to use Bash"
    run("board_hook.py", session_id="s1", hook_event_name="PostToolUse", tool_name="Edit",
        tool_input={"file_path": "/placeholder/tree/pipeline/x.py"})
    rec = bd.session_record("s1")
    assert "prompt" not in rec and rec["editing"]["path"] == "/placeholder/tree/pipeline/x.py"
    run("board_hook.py", session_id="s1", hook_event_name="Notification", notification_type="elicitation_dialog", message="Q")
    run("board_hook.py", session_id="s1", hook_event_name="UserPromptSubmit")
    assert "prompt" not in bd.session_record("s1") and "editing" in bd.session_record("s1")
    run("statusline.py", session_id="s1", session_name="ex-builder",
        context_window={"current_usage": {"input_tokens": 1, "cache_read_input_tokens": 99999}},
        prompt_cache={"warm": True, "hit_ratio": 0.9, "misses": 2, "expires_at": 2000000000, "requests": 7})
    rec = bd.session_record("s1")
    assert rec["context"] == 100000 and rec["cache"] == {"warm": True, "hit_ratio": 0.9, "misses": 2, "expires_at": 2000000000}
    assert "editing" in rec, "the status line keeps what the hook recorded"
    monkeypatch.setattr(bs.LIVE, "get", lambda: {"ex-builder": {"status": "idle", "last_prompt": None, "session_id": "s1"}})
    assert bs.board_view()["roles"]["ex-builder"]["session"]["context"] == 100000
    assert "last_turn" not in rec, "a session reporting its context has no last turn to show"
    # COMPACTED WHILE IDLE (the reviewer, 2026-10-28): no context until the next turn - the transcript's last main-chain
    # call says what it was; a subagent's call and a call with no usage are passed over
    transcript = tmp_path / "s1.jsonl"
    transcript.write_text("\n".join(json.dumps(e) for e in (
        {"type": "assistant", "timestamp": "2026-10-28T08:56:36.784Z",
         "message": {"usage": {"input_tokens": 6, "cache_creation_input_tokens": 280, "cache_read_input_tokens": 517000}}},
        {"type": "assistant", "isSidechain": True, "timestamp": "2026-10-28T08:57:00Z",
         "message": {"usage": {"input_tokens": 9000}}},
        {"type": "user", "message": {"content": "x"}}, "not json")) + "\n", encoding="utf-8")
    run("statusline.py", session_id="s1", session_name="ex-builder", transcript_path=str(transcript),
        context_window={"current_usage": None})
    rec = bd.session_record("s1")
    assert rec["context"] == 0 and rec["last_turn"] == {"context": 517286, "at": 1793177796}, rec
    transcript.write_text("", encoding="utf-8")
    run("statusline.py", session_id="s1", session_name="ex-builder", transcript_path=str(transcript))
    assert bd.session_record("s1")["last_turn"]["context"] == 517286, "read once per compaction, then kept"
    run("statusline.py", session_id="s1", session_name="ex-builder",
        context_window={"current_usage": {"input_tokens": 1, "cache_read_input_tokens": 89999}})
    assert "last_turn" not in bd.session_record("s1"), "called again: its context is known, the last turn goes"
    run("statusline.py", session_id="s2", session_name="ex-verifier", transcript_path=str(tmp_path / "none.jsonl"))
    assert "last_turn" not in bd.session_record("s2"), "a new session with no call yet says nothing"
    page = open(os.path.join(PKG, "board_server.py"), encoding="utf-8").read()
    assert "${notStarted(r.ended) || tele(r.session || {})}" in page and "Waiting for you in its pane since" in page
    assert "else if (s.last_turn) parts.push(`compacted: context not known until its next turn (it was " in page


def test_the_status_line_gives_the_boards_state_on_a_second_row(tmp_path, monkeypatch):
    """Q&A #56 B (Board #73 A, "Build it"): a second row with the questions waiting for the reviewer, who holds main and
    what this role waits on - none of it, no second row; a refresh with the same plan figures records nothing new; the
    line refreshes every minute. Placeholder items in a temporary board."""
    import subprocess
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    import importlib
    bd = importlib.import_module("board")
    env = dict(os.environ, MISHMERET_BOARD_DIR=str(tmp_path / "board"))

    def rows(**data):
        out = subprocess.run([sys.executable, os.path.join(PKG, "statusline.py")], env=env,
                             capture_output=True, text=True, input=json.dumps(dict({"session_name": "ex-builder"}, **data)))
        return out.stdout.splitlines()
    assert rows() == [""], "nothing on the Board: one row"
    one = bd.ask("ex-verifier", "Placeholder question")
    bd.ask("ex-architect", "Placeholder decision", "", "decision", ["a=Do Y"], "a")
    bd.hold("ex-ui-steward", "landing a placeholder")
    bd.set_status("ex-builder", state="waiting-agent", waiting_for="ex-verifier")
    got = rows()[1]
    assert got.startswith(f"Board: 2 questions for you (#{one['id']} ex-verifier, #{one['id'] + 1} ex-architect)"), got
    assert "main held by ex-ui-steward since " in got and got.endswith(" - landing a placeholder · this role waits for ex-verifier")
    bd.withdraw(one["id"], "no longer needed")
    bd.release("ex-ui-steward")
    assert rows()[1].startswith("Board: 1 question for you (#") and "main held" not in rows()[1]
    soon = int(__import__("time").time()) + 3600
    rl = {"five_hour": {"used_percentage": 10, "resets_at": soon}}
    rows(rate_limits=rl)
    first = bd.usage()["seen_at"]
    os.utime(os.path.join(str(tmp_path / "board"), "usage.json"))
    with open(os.path.join(str(tmp_path / "board"), "usage.json"), encoding="utf-8") as f:
        rec = json.load(f)
    rec["seen_at"] = first - 100
    with open(os.path.join(str(tmp_path / "board"), "usage.json"), "w", encoding="utf-8") as f:
        json.dump(rec, f)
    rows(rate_limits=rl)
    assert bd.usage()["seen_at"] == first - 100, "the same figures again are not recorded"
    rows(rate_limits={"five_hour": {"used_percentage": 11, "resets_at": soon}})
    assert bd.usage()["five_hour"]["used_percentage"] == 11
    # the project's settings.json refreshes the line every 60 s: Girsa's configuration test


def test_the_first_answers_asked_at_once_parse_each_landed_session_once(tmp_path, monkeypatch):
    """M07 item 5 (notes/PLAN-BOARD-FIRST-ANSWER.md): a fresh server's first answers, asked at once, had each parsed
    every landed session's transcript - 84 s for each of 12 on the first project's record. One request fills a
    session's facts; the others wait and read them. Placeholder sessions in a temporary board; the facts a stub."""
    import importlib.util
    import threading
    import time
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    for sid in ("s1", "s2", "s3"):
        bs.board.landed("ex-builder", f"- built {sid}", sid)
    monkeypatch.setattr(bs.LIVE, "get", lambda: {})
    asked = []

    def facts(sid, role):
        asked.append(sid)
        time.sleep(0.2)                     # a transcript's parse
        return {"marker": sid}
    monkeypatch.setattr(bs.role_usage, "session_facts", facts)
    answers = []
    threads = [threading.Thread(target=lambda: answers.append(bs.board_view())) for _ in range(8)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert sorted(asked) == ["s1", "s2", "s3"], asked
    assert len(answers) == 8 and all(sorted(l["marker"] for l in a["landings"]) == ["s1", "s2", "s3"] for a in answers)


def test_a_restarted_server_reads_no_transcript_of_a_session_that_it_knows(tmp_path, monkeypatch):
    """notes/PLAN-KEPT-FACTS.md (#2370): each restart of the server had read every finished session's transcript again,
    31 s on the first project's record. Its facts are kept in the Board's folder and read back; a session with none is
    asked again; a file that cannot be read, or written, costs that reading and never the answer. Placeholder sessions
    in a temporary board; the facts a stub."""
    import importlib.util
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    known = {"s1": {"started": "2030-01-02T09:00:00+02:00", "nth_today": 2}}

    def answer():
        """A new server's: ({session: its number that day}, the sessions whose transcripts it read)."""
        spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
        bs = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bs)
        asked = []
        monkeypatch.setattr(bs.LIVE, "get", lambda: {})
        monkeypatch.setattr(bs.role_usage, "session_facts", lambda sid, role: asked.append(sid) or known.get(sid, {}))
        if not bs.board.landings():
            for sid in ("s1", "s2"):
                bs.board.landed("ex-builder", f"- built {sid}", sid)
        return {l["session"]: l.get("nth_words") for l in bs.board_view()["landings"]}, sorted(asked)
    words, kept = {"s1": "session 2 of the day", "s2": None}, tmp_path / "board" / "session_facts.json"
    assert answer() == (words, ["s1", "s2"])
    assert json.loads(kept.read_text(encoding="utf-8")) == known, "s2 has none: not kept"
    assert answer() == (words, ["s2"])
    for broken in ('{"s1": {"started', "[]", '{"s1": {}}', '{"s1": null}'):
        kept.write_text(broken, encoding="utf-8")
        assert answer() == (words, ["s1", "s2"]), broken
        assert json.loads(kept.read_text(encoding="utf-8")) == known, "whole again"
    kept.unlink()
    kept.mkdir()
    assert answer() == (words, ["s1", "s2"])


def test_a_landing_shows_on_its_corner_until_the_next_session_and_stays_in_the_history(tmp_path, monkeypatch):
    """The reviewer, 2026-10-25: a session's landing summary goes on the Board - its corner says Landed, not Not running,
    and shows the summary until the role's next session starts; every landing is kept, newest first under Landings; and
    /land writes bullet points of what was accomplished. Placeholder sessions in a temporary board."""
    import importlib.util
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    bd = bs.board
    with pytest.raises(ValueError):
        bd.landed("ex-builder", "  ")
    bd.landed("ex-builder", "- built X (abc123)\n- open: Y", "s1")
    live = {}
    monkeypatch.setattr(bs.LIVE, "get", lambda: live)
    r = bs.board_view()["roles"]["ex-builder"]
    assert r["shown"] == "landed" and r["landing"]["summary"].startswith("- built X"), "closed: Finished, not Not running"
    # THE WORD (the reviewer, 2026-11-10: a session finishes, a change lands): the corner says Finished
    assert r["shown_words"].startswith("Finished ") and "Landed" not in r["shown_words"], r["shown_words"]
    live["ex-builder"] = {"status": "idle", "last_prompt": None, "session_id": "s1"}
    assert bs.board_view()["roles"]["ex-builder"]["shown"] == "landed", "the landed session still open"
    live["ex-builder"] = {"status": "busy", "last_prompt": None, "session_id": "s1"}
    assert bs.board_view()["roles"]["ex-builder"]["shown"] == "working", "worked with again"
    live["ex-builder"] = {"status": "idle", "last_prompt": None, "session_id": "s2"}
    r = bs.board_view()["roles"]["ex-builder"]
    assert r["shown"] == "idle" and r["landing"] is None, "the next session: the corner moves on"
    # ...AND STAYS MOVED ON when that session stops without landing (ex-verifier's MEDIUM 2): its start row (since
    # notes/PLAN-RELATIONSHIPS.md step 1, girsa-architect's D2 - the status line's records before) names the role and
    # comes after the landing; the landed session's own start row does not count
    bd.session_event("ex-builder", "start", "s1", source="startup")
    del live["ex-builder"]
    assert bs.board_view()["roles"]["ex-builder"]["shown"] == "landed", "the landed session's own start row"
    bd.session_event("ex-builder", "end", "s1", reason="clear", said="again")
    bd.session_event("ex-builder", "start", "s2", source="startup")
    bd.session_event("ex-builder", "end", "s2", reason="prompt_input_exit", said="exit")
    r = bs.board_view()["roles"]["ex-builder"]
    assert r["shown"] == "not-running" and r["landing"] is None, "s2 ran and stopped: Not running, not s1's Landed"
    assert not bd.started_since("ex-builder", {"posted": "2099-01-01T00:00:00+00:00", "session": "s1"}), "none since"
    bd.landed("ex-builder", "- second", "s2")
    assert [l["summary"] for l in bs.board_view()["landings"]] == ["- built X (abc123)\n- open: Y", "- second"]
    # posted again for the same session: its last posting only; `at` is when it landed
    # - an ISO time with its offset (the audit's item 3: one without broke every board_view() for good), stored in the
    # local form the other landings have
    for bad in ("2030-01-02T12:30", "yesterday"):
        with pytest.raises(ValueError, match="UTC offset"):
            bd.landed("ex-builder", "- second, fuller", "s2", at=bad)
    bd.landed("ex-builder", "- second, fuller", "s2", at="2030-01-02T10:30:00Z")
    got = bs.board_view()["landings"]
    assert [l["summary"] for l in got][-1] == "- second, fuller" and len(got) == 2
    from datetime import datetime
    assert got[-1]["ts"] == datetime.fromisoformat("2030-01-02T10:30:00+00:00").astimezone().isoformat(), got[-1]["ts"]
    # how long the session ran, and which of its role's sessions that day: from the transcripts (placeholders)
    tx = tmp_path / "tx"
    tx.mkdir()
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(tx))
    for sid, start in (("s0", "2030-01-02T07:00:00+02:00"), ("s2", "2030-01-02T09:00:00+02:00")):
        (tx / f"{sid}.jsonl").write_text(json.dumps({"type": "agent-name", "agentName": "ex-builder"}) + "\n" +
                                         json.dumps({"type": "user", "timestamp": start}) + "\n", encoding="utf-8")
        os.utime(tx / f"{sid}.jsonl", (1893600000, 1893600000))        # written in 2030
    bs.FACTS.clear()
    last = bs.board_view()["landings"][-1]
    assert last["length"] == "3 h 30 min" and last["nth_words"] == "session 2 of the day", last
    page = open(os.path.join(PKG, "board_server.py"), encoding="utf-8").read()
    assert 'id="landtoggle"' in page and "landed-sum" in page and '["landed", "Finished"]' in page
    assert "Finished sessions (${lands.length})" in page and "<span>finished ${esc(when(l.ts))}</span>" in page
    assert "Landings (" not in page and '"Landed' not in page and "<span>landed " not in page
    # THE COMMAND: `board.py finished` posts; `landed`, its old name, is no longer taken (notes/PLAN-AUDIT-FIXES.md,
    # item 7: no caller runs it on a pin with this code)
    assert bd.main(["finished", "--role", "ex-verifier", "--summary", "- by finished", "--session", "v-1"]) == 0
    with pytest.raises(SystemExit) as gone:
        bd.main(["landed", "--role", "ex-verifier", "--summary", "- by landed", "--session", "v-2"])
    assert gone.value.code == 2
    assert [l["summary"] for l in bs.board_view()["landings"] if l["role"] == "ex-verifier"] == ["- by finished"]


def test_each_role_sessions_start_and_end_is_on_the_board_and_an_unfinished_end_on_its_corner(tmp_path, monkeypatch):
    """notes/PLAN-RELATIONSHIPS.md step 1 (the reviewer, 2026-11-30: "leave evidence behind so I know the role started
    worked and left - we have been bitten a few times by roles that start, then decide to exit and I never find out
    till i ask"). board_hook.py on SessionStart and SessionEnd writes a role's session's rows - its start's source and
    what woke it; its end's reason, the closing sentence its transcript's last message holds, else its last words - and
    nothing for a session with no role. The corner, while no session of the role is live: LEFT without its finish
    sentence, GONE with no end recorded (a minute after its start; the status line's last sight its time), or a
    finished role NOT STARTED AGAIN and why (girsa-ui-steward's look); the empty session /clear leaves between a finish
    and its /exit is no unfinished end. Placeholder sessions and transcripts in a temporary board."""
    import importlib.util
    import subprocess
    import time as _time
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    bd = bs.board
    live = {}
    monkeypatch.setattr(bs.LIVE, "get", lambda: live)
    env = dict(os.environ, MISHMERET_BOARD_DIR=str(tmp_path / "board"), MISHMERET_WOKEN="message #7")

    def hook(**data):
        out = subprocess.run([sys.executable, os.path.join(PKG, "board_hook.py")], env=env, capture_output=True,
                             text=True, input=json.dumps(data))
        assert out.returncode == 0 and out.stdout == "", out
        return [e for e in bd.read_events() if e.get("type") == "session"]

    def transcript(name, *texts):
        p = tmp_path / f"{name}.jsonl"
        p.write_text("".join(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": t}]}})
                             + "\n" for t in texts), encoding="utf-8")
        return str(p)
    # A SESSION WITH NO ROLE, OR A SUBAGENT'S, WRITES NOTHING
    assert hook(session_id="x", hook_event_name="SessionStart", source="startup") == []
    assert hook(session_id="x", hook_event_name="SessionStart", source="startup", agent_type="Explore") == []
    # THE START: its source and what woke it
    rows = hook(session_id="a1", hook_event_name="SessionStart", source="startup", agent_type="ex-verifier")
    assert [(r["event"], r["role"], r["session"], r["source"], r["woken"]) for r in rows] == \
        [("start", "ex-verifier", "a1", "startup", "message #7")]
    live["ex-verifier"] = {"status": "busy", "last_prompt": None, "session_id": "a1"}
    assert bs.board_view()["roles"]["ex-verifier"]["shown"] == "working", "live: its own state"
    # THE END WITHOUT ITS SENTENCE: its reason and last words (the last 300 characters); the corner LEFT, waiting for
    # the reviewer, and in the Finished sessions list, marked
    # ...from a word's start (girsa-verifier's NIT 1 on 9b93924): the last 300 characters fall inside a word, whose end
    # is dropped; a cut that falls on a word's start keeps it
    words = "Reading the brief." + " abcdefghij" * 40 + " I found nothing to do here, so I stop."
    assert not words[-bd.LAST_WORDS - 1].isspace(), "the cut falls inside a word"
    tail = words[-bd.LAST_WORDS:].split(None, 1)[1]
    rows = hook(session_id="a1", hook_event_name="SessionEnd", reason="prompt_input_exit", agent_type="ex-verifier",
                transcript_path=transcript("a1", "Reading the brief.", words))
    assert rows[-1]["event"] == "end" and rows[-1]["reason"] == "prompt_input_exit" and "said" not in rows[-1]
    assert rows[-1]["last"] == tail and tail.startswith("abcdefghij ") and len(tail) < 300, rows[-1]["last"]
    whole = "w" * 9 + " " + "a" * 150 + " " + "b" * 149    # the cut falls on a word's start: "aaa..." kept
    assert whole[-bd.LAST_WORDS - 1] == " "
    rows2 = hook(session_id="w1", hook_event_name="SessionEnd", reason="other", agent_type="ex-architect",
                 transcript_path=transcript("w1", whole))
    assert rows2[-1]["last"] == whole[-300:], rows2[-1]["last"]
    after = "abc" + " def " + "g" * 295                    # the cut on the space after a word: "def" kept (NIT 2)
    assert len(after) == 303 and after[-bd.LAST_WORDS] == " " and not after[-bd.LAST_WORDS - 1].isspace()
    rows3 = hook(session_id="w2", hook_event_name="SessionEnd", reason="other", agent_type="ex-architect",
                 transcript_path=transcript("w2", after))
    assert rows3[-1]["last"] == "def " + "g" * 295, rows3[-1]["last"][:20]
    del live["ex-verifier"]
    view = bs.board_view()
    r = view["roles"]["ex-verifier"]
    assert r["shown"] == "ended" and r["shown_words"] == f"Left {rows[-1]['ts'][11:16]} without finishing", r
    assert r["ended"]["last"] == tail and r["landing"] is None
    assert [(l["role"], l.get("unfinished"), l["summary"]) for l in view["landings"] if l["role"] == "ex-verifier"] \
        == [("ex-verifier", True, tail)]
    # NOT "NOTHING IS MOVING" while it is the reviewer's to see: a live role's transcript an hour still, nothing else
    tx = tmp_path / "tx"
    tx.mkdir()
    (tx / "q1.jsonl").write_text("{}\n", encoding="utf-8")
    os.utime(tx / "q1.jsonl", (_time.time() - 3600, _time.time() - 3600))
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(tx))
    still = {"ex-builder": {"session_id": "q1"}}
    assert bs.quiet(view["roles"], still, {}, None) is None, "the reviewer's to see"
    calm = {k: dict(v, shown="idle") for k, v in view["roles"].items()}
    assert bs.quiet(calm, still, {}, None) is not None, "the same Board with no ended corner: quiet"
    # THE NEXT START CLEARS IT
    hook(session_id="a2", hook_event_name="SessionStart", source="startup", agent_type="ex-verifier")
    assert bd.ended("ex-verifier") is None, "a start a moment old may not be listed live yet"
    # GONE: a start with no end, a minute old, no session live - its time the status line's last sight of it
    seen = int(_time.time()) + 30
    bd.record_session("a2", name="ex-verifier", seen_at=seen)
    e = bd.ended("ex-verifier", now=_time.time() + bd.GONE_AFTER + 1)
    assert e["kind"] == "gone" and bd._when(e["ts"]).timestamp() == seen, e
    monkeypatch.setattr(bd, "GONE_AFTER", -1)
    live["ex-verifier"] = {"status": "idle", "last_prompt": None, "session_id": "a2"}
    r = bs.board_view()["roles"]["ex-verifier"]
    assert r["ended"] is None and r["shown"] == "idle", "live: no state of its leaving"
    del live["ex-verifier"]
    view = bs.board_view()
    r = view["roles"]["ex-verifier"]
    assert r["shown"] == "ended" and r["shown_words"].startswith("Gone since ") and r["shown_words"].endswith(
        ", no end recorded"), r
    # ...and in the Finished sessions list, last seen (girsa-ui-steward's (a) on 9b93924's shots)
    gone = [l for l in view["landings"] if l.get("gone")]
    assert [(l["role"], l["session"], bd._when(l["ts"]).timestamp()) for l in gone] == [("ex-verifier", "a2", seen)]
    live["ex-verifier"] = {"status": "idle", "last_prompt": None, "session_id": "a2"}
    assert not [l for l in bs.board_view()["landings"] if l.get("gone")], "its session live: not gone"
    del live["ex-verifier"]
    # A FINISH: the sentence read, no last words; then the empty session /clear leaves and its /exit - none unfinished
    rows = hook(session_id="a2", hook_event_name="SessionEnd", reason="clear", agent_type="ex-verifier",
                transcript_path=transcript("a2", "Done.\n\nThe session is ready to clear and exit."))
    assert rows[-1]["said"] == "exit" and "last" not in rows[-1]
    hook(session_id="a3", hook_event_name="SessionStart", source="clear", agent_type="ex-verifier")
    hook(session_id="a3", hook_event_name="SessionEnd", reason="prompt_input_exit", agent_type="ex-verifier",
         transcript_path=str(tmp_path / "no-such.jsonl"))
    assert [e["session"] for e in bd.session_rows("ex-verifier")] == ["a1", "a1", "a2", "a2"], "a3 said nothing"
    assert bd.ended("ex-verifier") is None
    assert bs.board_view()["roles"]["ex-verifier"]["shown"] == "not-running"
    assert not [l for l in bs.board_view()["landings"] if l.get("gone")], "a2 ended: not gone"
    # NOT STARTED AGAIN: why, beside the Finished - muted, or needing a hand; an unknown why refused
    bd.landed("ex-verifier", "- checked X", "a2")
    for why, hand in (("twice", False), ("words", True)):
        assert bd.main(["not-started", "--role", "ex-verifier", "--why", why]) == 0
        r = bs.board_view()["roles"]["ex-verifier"]
        assert r["shown"] == "landed" and r["ended"]["kind"] == "not-started" and r["ended"]["hand"] is hand, r
        assert (r["ended"]["words"], r["ended"]["sentence"]) == bd.NOT_STARTED[why][:2]
    # THE WORDS FIT (girsa-ui-steward, on 9b93924's shots: at 1229 wide about 45 characters beside "Finished 20:34")
    assert all(len("Not restarted: " + w) <= 45 for w, _, _ in bd.NOT_STARTED.values()), bd.NOT_STARTED
    with pytest.raises(ValueError, match="--why is one of"):
        bd.session_event("ex-verifier", "not-started", why="bored")
    page = open(os.path.join(PKG, "board_server.py"), encoding="utf-8").read()
    assert '["ended", "Ended without finishing"]' in page and "--st-ended:var(--st-waiting-reviewer)" in page
    assert 'row("Last words", (r.ended || {}).last)' in page and 'title="Not restarted: ${esc(e.sentence)}">Not ' \
        'restarted: ${esc(e.words)}' in page
    assert '<span class="nofin">no finish sentence</span>' in page and 'Last words: </span>' in page
    assert '<span class="nofin">gone, no end recorded</span>' in page


def _on_call_project(tmp_path, monkeypatch):
    """The placeholder project with the reviewer's model (notes/PLAN-RELATIONSHIPS.md step 2): the operator each morning
    and 2 hours, the verifier with the builder, the architect the smaller of 2 hours and its waits' 95th percentile; the
    builder always on. Its board_server, its Board, its transcripts folder."""
    import importlib.util
    from conftest import project_config
    cfg = project_config(tmp_path)
    policy = {"ex-operator": {"idle": 7200, "morning": True}, "ex-verifier": {"idle": 7200, "with": "ex-builder"},
              "ex-architect": {"idle": 7200, "percentile": 95}}
    for r in cfg["roles"]:
        if r["name"] in policy:
            r["on_call"] = policy[r["name"]]
    (tmp_path / ".claude").mkdir(exist_ok=True)
    (tmp_path / ".claude" / "mishmeret.json").write_text(json.dumps(cfg), encoding="utf-8")
    monkeypatch.setenv("MISHMERET_CONFIG", str(tmp_path / ".claude" / "mishmeret.json"))
    monkeypatch.delenv("MISHMERET_BOARD_DIR", raising=False)
    (tmp_path / "tx").mkdir()
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(tmp_path / "tx"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    bs.board.config._LOADED.clear()
    return bs


def _transcript(folder, sid, *recs):
    """A placeholder transcript: ("prompt", minutes ago, text) and ("end", minutes ago) records, oldest first."""
    from datetime import datetime, timedelta, timezone
    at = lambda m: (datetime.now(timezone.utc) - timedelta(minutes=m)).isoformat()
    rows = [{"type": "user", "timestamp": at(r[1]), "message": {"content": r[2]}} if r[0] == "prompt" else
            {"type": "system", "subtype": "turn_duration", "timestamp": at(r[1])} for r in recs]
    (folder / f"{sid}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows), encoding="utf-8")


def test_each_on_call_role_is_due_its_start_by_its_work_and_its_finish_by_its_policy(tmp_path, monkeypatch):
    """notes/PLAN-RELATIONSHIPS.md step 2 (the reviewer, 2026-11-30: "spin up other roles when they have work, then spin
    down ... if no further work"; its Q3 for every project). board.due() names each on-call role due a START - not
    running, and new work for it since its last start (a message not acted on, an answer to its item), or its `with`
    role's session started since its own last start (notes/PLAN-IDLE-LIMIT.md item 5, condition 9) - and due its
    FINISH - listed idle with no message unacted, and idle its limit (its start row's, else the role's: condition 10)
    since its last turn that was not a KEEPALIVE's answer (girsa-verifier's MEDIUM 1); a `with` role by its limit
    whatever woke it, its partner live or not, and by that role's end when started for it. The limit with
    `percentile` is the cap under ten waits; the start row carries it; the page says "Idle · finishes at" from it. A
    role with no `on_call` is never due. Placeholder sessions and transcripts."""
    import subprocess
    import time as _time
    bs = _on_call_project(tmp_path, monkeypatch)
    bd, tx = bs.board, tmp_path / "tx"
    due = lambda live: sorted(bd.due(live=[dict(name=r, **v) for r, v in live.items()]))
    idle = lambda sid: {"status": "idle", "sessionId": sid}
    assert due({}) == [] and bd.role_limit("ex-builder") is None, "no work, no partner: nothing"
    bd.ask("ex-operator", "An old placeholder question")
    bd.answer(1, "done")
    assert due({}) == [], "an answer on the record before the role's first start is no work for it"
    # START BY ITS WORK: a message not acted on; then, once a start comes after it, that message is not work again
    bd.send("ex-builder", "ex-architect", "a placeholder design question")
    assert due({}) == [("ex-architect", "start", "message #1")]
    bd.session_event("ex-architect", "start", "a1", source="startup", woken="message #1")
    assert due({}) == [], "the message it was started for, left open, does not start it again"
    bd.ask("ex-architect", "A placeholder question for the reviewer")
    bd.answer(2, "yes")
    assert due({}) == [("ex-architect", "start", "#2 answered")]
    bd.session_event("ex-architect", "start", "a1b", source="startup", woken="#2 answered")
    assert due({}) == []
    # O06: AN ANSWER WHILE THE SESSION RAN is not work after it ends - the order on the operator's record: start, the
    # answer, the end with its sentence, then /clear's empty session (left out by session_rows), none running
    bd.ask("ex-architect", "A placeholder question asked mid-session")
    bd.answer(3, "no")
    bd.session_event("ex-architect", "end", "a1b", said="The session is ready to clear.")
    bd.session_event("ex-architect", "start", "a1c", source="clear")
    bd.session_event("ex-architect", "end", "a1c")
    assert due({}) == [], "answered during its session: no start after it"
    bd.ask("ex-architect", "A placeholder question answered after the session")
    bd.answer(4, "later")
    assert due({}) == [("ex-architect", "start", "#4 answered")], "an answer after its end is new work"
    bd.session_event("ex-architect", "start", "a1d", source="startup", woken="#4 answered")
    assert due({}) == []
    # START WITH ITS PARTNER, once per partner session: none while the builder's session has no start row (V115 NOTE
    # 2); with one, the verifier, which has no start row of its own, is started
    builder = {"ex-builder": {"status": "busy", "sessionId": "b1"}}
    assert not [d for d in due(builder) if d[0] == "ex-verifier"], "a partner session with no start row starts nothing"
    bd.session_event("ex-builder", "start", "b1", source="startup")
    assert ("ex-verifier", "start", "with ex-builder") in due(builder)
    # FINISH BY ITS LIMIT, the KEEPALIVE's turn no work: 3 h since its last work, a ping 10 min ago
    bd.session_event("ex-operator", "start", "o1", source="startup", limit=7200)
    _transcript(tx, "o1", ("prompt", 200, "land it"), ("end", 180),
                ("prompt", 12, "<cross-session-message from=\"x\">\nKEEPALIVE from ex-operator: answer ok"), ("end", 10))
    assert due({"ex-operator": idle("o1")}) == [("ex-operator", "finish", "idle 180 min")]
    _transcript(tx, "o1", ("prompt", 200, "land it"), ("end", 180),
                ("prompt", 12, "<cross-session-message from=\"x\">\nplease land 123"), ("end", 10))
    assert due({"ex-operator": idle("o1")}) == [], "work 10 min ago: not yet"
    _transcript(tx, "o1", ("prompt", 200, "land it"), ("end", 180))
    assert due({"ex-operator": {"status": "busy", "sessionId": "o1"}}) == [], "busy (a task of its own): never"
    bd.send("ex-builder", "ex-operator", "a placeholder landing")
    assert due({"ex-operator": idle("o1")}) == [], "a message not acted on: never"
    bd.done([m["msg"] for m in bd.unacted("ex-operator")][0], "ex-operator")
    assert due({"ex-operator": idle("o1")}) == [("ex-operator", "finish", "idle 180 min")]
    _transcript(tx, "o1", ("prompt", 200, "land it"), ("end", 180), ("prompt", 1, "more"))
    assert due({"ex-operator": idle("o1")}) == [], "in a turn"
    # A START ROW WITH NO LIMIT (condition 10: a session started before its role was on call) is finished at the
    # role's limit now - never kept up for want of one
    bd.session_event("ex-operator", "start", "o2", source="startup")
    _transcript(tx, "o2", ("prompt", 200, "land it"), ("end", 180))
    assert due({"ex-operator": idle("o2")}) == [("ex-operator", "finish", "idle 180 min")]
    at = bd.finishes_at("ex-operator", {"ex-operator": {"session_id": "o2"}})
    assert at is not None and abs(at.timestamp() - (_time.time() - 180 * 60 + 7200)) < 5, "the page agrees"
    # THE `with` ROLE: started for the builder - finished by its limit while the builder runs (condition 9), and at
    # once when the builder is down
    bd.session_event("ex-verifier", "start", "v1", source="startup", woken="with ex-builder", limit=7200)
    _transcript(tx, "v1", ("prompt", 300, "check"), ("end", 280))
    assert due({**builder, "ex-verifier": idle("v1")}) == [("ex-verifier", "finish", "idle 280 min")]
    _transcript(tx, "v1", ("prompt", 300, "check"), ("end", 20))
    assert due({**builder, "ex-verifier": idle("v1")}) == [], "under its limit, its partner live: up"
    assert due({"ex-verifier": idle("v1")}) == [("ex-verifier", "finish", "ex-builder is not running")]
    bd.send("ex-builder", "ex-verifier", "a placeholder HANDOFF")
    assert due({"ex-verifier": idle("v1")}) == [], "never mid-check: a message not acted on"
    bd.done([m["msg"] for m in bd.unacted("ex-verifier")][0], "ex-verifier")
    # ...woken by its own work: its limit, its partner live or not (the partner-live exemption is gone)
    bd.session_event("ex-verifier", "start", "v2", source="startup", woken="message #3", limit=7200)
    _transcript(tx, "v2", ("prompt", 300, "check"), ("end", 280))
    assert due({**builder, "ex-verifier": idle("v2")}) == [("ex-verifier", "finish", "idle 280 min")]
    assert due({"ex-verifier": idle("v2")}) == [("ex-verifier", "finish", "idle 280 min")]
    # ...and once finished, not started again by the same builder session; its next session starts it
    assert not [d for d in due(builder) if d[0] == "ex-verifier"], "the builder's session started before its last"
    # ...but its own work still starts it, its partner's session live or not (condition 13; the first project's #226):
    # a message to it, then an answer to its item
    bd.send("ex-builder", "ex-verifier", "a placeholder second HANDOFF")
    n = [m["msg"] for m in bd.unacted("ex-verifier")][0]
    assert due(builder) == due({}) == [("ex-verifier", "start", f"message #{n}")]
    bd.done(n, "ex-verifier")
    item = bd.ask("ex-verifier", "A placeholder question of the verifier's")["id"]
    bd.answer(item, "yes")
    assert due(builder) == due({}) == [("ex-verifier", "start", f"#{item} answered")]
    bd.session_event("ex-builder", "start", "b2", source="clear")
    assert ("ex-verifier", "start", "with ex-builder") in due({"ex-builder": {"status": "busy", "sessionId": "b2"}})
    # THE PERCENTILE: under ten waits, the cap - never None for a role on call
    assert bd.role_limit("ex-architect") == 7200
    six = _time.mktime(_time.strptime(_time.strftime("%Y-%m-%d 07:00"), "%Y-%m-%d %H:%M"))
    assert bd.waits(refresh=True, now=six - 3 * 3600) == {}, "before 06:00: not read"
    rows = subprocess.run([sys.executable, os.path.join(PKG, "board_hook.py")], capture_output=True, text=True,
                          input=json.dumps({"session_id": "a2", "hook_event_name": "SessionStart", "source": "startup",
                                            "agent_type": "ex-architect"}), env=dict(os.environ))
    assert rows.returncode == 0 and [e.get("limit") for e in bd.session_rows("ex-architect")][-1] == 7200
    # THE PAGE: "Idle · finishes at" from the start row and the last work - for a `with` role its partner live too
    _transcript(tx, "a2", ("prompt", 30, "q"), ("end", 20))
    live = {"ex-architect": {"status": "idle", "last_prompt": None, "session_id": "a2"}}
    at = bd.finishes_at("ex-architect", live)
    assert at is not None and abs(at.timestamp() - (_time.time() - 20 * 60 + 7200)) < 5, at
    monkeypatch.setattr(bs.LIVE, "get", lambda: live)
    r = bs.board_view()["roles"]["ex-architect"]
    assert r["shown_words"] == "Idle · finishes at " + at.astimezone().strftime("%H:%M") and not r["startable"]
    at = bd.finishes_at("ex-verifier", {"ex-builder": {"session_id": "b1"}, "ex-verifier": {"session_id": "v1"}})
    assert at is not None and abs(at.timestamp() - (_time.time() - 20 * 60 + 7200)) < 5, at
    assert bd.finishes_at("ex-builder", {"ex-builder": {"session_id": "b1"}}) is None, "always on"
    assert bs.board_view()["roles"]["ex-operator"]["startable"] and not bs.board_view()["roles"]["ex-demo-operator"]["startable"]
    # TODAY'S KEPT WAITS are not read again, and the percentile is taken at each read (condition 5): twelve waits of
    # 10 min give 600 at P95, below the cap
    kept = tmp_path / "scratch" / "state" / "waits.json"
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_text(json.dumps({"date": _time.strftime("%Y-%m-%d", _time.localtime(six)),
                                "waits": {"ex-architect": [600] * 12}}), encoding="utf-8")
    assert bd.waits(refresh=True, now=six) == {"ex-architect": [600] * 12} and bd.role_limit("ex-architect") == 600
    assert bd.main(["due"]) == 0


def test_a_row_whose_number_is_no_whole_number_wakes_nobody_and_stops_nothing(tmp_path, monkeypatch, capsys):
    """Board #161 A (notes/PLAN-WHOLE-NUMBERS.md): what wakes a role is told by a row's number, so a row whose number
    is not a whole one - text, a fraction, true, none - is left out where the record is read, and named: no ring and no
    start is made of it, and a true row beside it still rings and starts, is numbered on, and is answered. A row that
    is no object is left out too. Placeholder rows."""
    bs = _on_call_project(tmp_path, monkeypatch)
    bd = bs.board
    idle = [{"name": "ex-architect", "sessionId": "a1", "status": "idle", "kind": "pi"}]
    woke = lambda: ([r[1] for r in bd.rings(live=idle)], [r[2] for r in bd.due(live=[]) if r[0] == "ex-architect"])
    bd.session_event("ex-architect", "start", "a1", source="startup")
    ts = "2030-01-01T00:00:00+02:00"
    message = {"type": "message", "ts": ts, "role": "ex-builder", "to": "ex-architect", "text": "x"}
    item = {"type": "item", "ts": ts, "role": "ex-architect", "kind": "decision", "title": "t", "body": "b",
            "options": []}
    wrong = ["7", "7\nex-operator\tx\twords", 7.5, True, None, [7]]
    rows = [message, item, 7, {"type": "qa", "ts": ts, "role": "ex-builder"}]
    rows += [dict(message, msg=n) for n in wrong] + \
        [r for n in wrong for r in (dict(item, id=n), {"type": "answer", "id": n, "ts": ts, "answer": "A", "note": ""})]
    with open(bd._path(), "a", encoding="utf-8") as fh:
        fh.write("".join(json.dumps(r) + "\n" for r in rows))
    capsys.readouterr()
    assert woke() == ([], [])
    assert capsys.readouterr().err.count("has no whole number - skipped") == len(rows), "each named, once a parse"
    assert bd.items() == {} and bd.messages() == {} and bd.qas() == {}
    assert bd.send("ex-builder", "ex-architect", "a true one")["msg"] == 1
    assert woke() == (["message #1"], ["message #1"])
    bd.done(1, "ex-architect")
    assert bd.ask("ex-architect", "A placeholder question")["id"] == 1
    bd.answer(1, "A")
    assert woke() == (["#1 answered"], ["#1 answered"])


def test_a_cpu_watch_notice_rings_a_running_role_but_never_starts_one_nor_holds_one_up(tmp_path, monkeypatch):
    """notes/PLAN-CPU-WATCH.md (the reviewer's #132 B): a notice, board.notice()'s row from "cpu-watch" with `"notice":
    true`, is not work for a START (due) - a finished role finds it in its inbox at its next start - while the watch's
    plain word to the operator (starts=True) starts it as any message. A running idle role is rung for it in its own
    words, and neither the notice left unread nor its ring's turn holds that role up past its limit
    (mishmeret-verifier's NOTE 2 on the plan); its turn is no request for the waits either. `send` refuses the name:
    it is no role's. Placeholder sessions and transcripts."""
    import role_usage
    bs = _on_call_project(tmp_path, monkeypatch)
    bd, tx = bs.board, tmp_path / "tx"
    due = lambda live: sorted(bd.due(live=[dict(name=r, **v) for r, v in live.items()]))
    with pytest.raises(ValueError, match="unknown role 'cpu-watch'"):
        bd.send(bd.CPU_WATCH, "ex-architect", "a placeholder notice by hand")
    bd.session_event("ex-architect", "start", "a1", source="startup")
    n = bd.notice("LOW RESOURCE MODE ON, from the CPU watch: a placeholder", "ex-architect")
    assert (n["role"], n["notice"]) == ("cpu-watch", True), n
    assert [x["msg"] for x in bd.unacted("ex-architect")] == [n["msg"]], "in its inbox for its next start"
    assert due({}) == [], "a notice starts no finished role"
    m = bd.notice("The CPU watch cannot read the CPU: a placeholder", "ex-architect", starts=True)
    assert "notice" not in m and due({}) == [("ex-architect", "start", f"message #{m['msg']}")]
    bd.done(m["msg"], "ex-architect")
    live = [{"name": "ex-architect", "sessionId": "a1", "status": "idle", "kind": "claude"}]
    assert bd.rings(live=live) == [("ex-architect", f"message #{n['msg']}", f"the watch (not the reviewer): notice "
                                    f"#{n['msg']} for you - board.py inbox --role ex-architect")]
    # NOT HELD UP: idle 3 h, the notice unread, and its ring's turn 10 min ago - finished by its limit all the same
    bd.session_event("ex-operator", "start", "o1", source="startup", limit=7200)
    o = bd.notice("LOW RESOURCE MODE ON, from the CPU watch: a placeholder", "ex-operator")
    ring = f"the watch (not the reviewer): notice #{o['msg']} for you - board.py inbox --role ex-operator"
    _transcript(tx, "o1", ("prompt", 200, "land it"), ("end", 180), ("prompt", 12, ring), ("end", 10))
    assert due({"ex-operator": {"status": "idle", "sessionId": "o1"}}) == [("ex-operator", "finish", "idle 180 min")]
    _transcript(tx, "o1", ("prompt", 200, "land it"), ("end", 180), ("prompt", 12, "please land 123"), ("end", 10))
    assert due({"ex-operator": {"status": "idle", "sessionId": "o1"}}) == [], "a work prompt 10 min ago: not yet"
    assert role_usage._kind(ring, ((), ())) == "notice" and role_usage._kind("please land 123", ((), ())) == "work"


def test_the_limit_is_the_smaller_of_the_cap_and_the_nearest_rank_percentile_and_a_keepalive_is_never_sent(
        tmp_path, monkeypatch):
    """notes/PLAN-IDLE-LIMIT.md items 2, 3 and 8 (conditions 1, 4 and 8; Board #37 A, #38 A): the percentile is the
    nearest rank in integers - of 20 waits of 1 to 20 minutes, 18 at P90 and 19 at P95; none under ten waits. The
    limit with `percentile` is the smaller of the cap and it once ten waits are kept, else the cap; without
    `percentile`, the cap whatever is kept. A Board message beginning KEEPALIVE is refused on every path - this
    project's role, another project's, the command's --text and --text-file - and nothing is written."""
    bs = _on_call_project(tmp_path, monkeypatch)
    import role_usage as ru
    bd = bs.board
    mins = [m * 60 for m in range(1, 21)]
    assert (ru.percentile_wait(mins, 90), ru.percentile_wait(mins, 95), ru.percentile_wait(mins, 50)) == \
        (18 * 60, 19 * 60, 10 * 60)
    assert ru.percentile_wait(mins[:9], 95) is None and ru.percentile_wait(mins[:10], 95) == 10 * 60
    kept = tmp_path / "scratch" / "state" / "waits.json"
    kept.parent.mkdir(parents=True)
    for waits, architect, operator in (([60] * 9, 7200, 7200), ([60] * 10, 60, 7200), ([9000] * 10, 7200, 7200)):
        kept.write_text(json.dumps({"date": "2030-01-01", "waits": {"ex-architect": waits, "ex-operator": waits}}),
                        encoding="utf-8")
        assert (bd.role_limit("ex-architect"), bd.role_limit("ex-operator")) == (architect, operator), waits
    before = len(bd.read_events())
    for to in ("ex-verifier", "Bproj/b-operator"):
        with pytest.raises(ValueError, match="keep-alives are retired"):
            bd.send("ex-builder", to, "  KEEPALIVE from ex-builder")
    text = tmp_path / "ka.txt"
    text.write_text("KEEPALIVE\nanswer ok", encoding="utf-8")
    assert bd.main(["send", "--role", "ex-builder", "--to", "ex-verifier", "--text", "KEEPALIVE"]) == 2
    assert bd.main(["send", "--role", "ex-builder", "--to", "ex-verifier", "--text-file", str(text)]) == 2
    assert len(bd.read_events()) == before, "nothing written"


def test_a_role_is_started_from_its_corner_only_with_a_pane_and_not_running(tmp_path, monkeypatch):
    """The reviewer's Q4 (notes/PLAN-RELATIONSHIPS.md step 2): the corner's Start posts /api/start, which runs this
    tree's `agents.sh ROLE` - for a role with a pane that is not running, from the page's own origin alone - and
    answers its refusal to the page, where the reviewer clicked (girsa-verifier's LOW 1 on 3007d79: run detached, a
    refused click had shown nothing)."""
    import subprocess as _sp
    import threading
    import urllib.request
    bs = _on_call_project(tmp_path, monkeypatch)
    started, answer = [], {"rc": 0, "err": ""}

    def run(cmd, **kw):
        started.append(cmd)
        return _sp.CompletedProcess(cmd, answer["rc"], "", answer["err"])
    monkeypatch.setattr(bs.subprocess, "run", run)
    monkeypatch.setattr(bs.LIVE, "get", lambda: {"ex-builder": {"status": "busy", "last_prompt": None, "session_id": "b1"}})
    server = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]

    def post(role, origin=None):
        req = urllib.request.Request(f"http://127.0.0.1:{port}/api/start", data=json.dumps({"role": role}).encode(),
                                     headers={"Content-Type": "application/json",
                                              "Origin": origin or f"http://127.0.0.1:{port}"})
        try:
            r = urllib.request.urlopen(req)
            return r.status, r.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()
    try:
        assert post("ex-verifier", "http://elsewhere.example")[0] == 403 and started == []
        assert [post(r)[0] for r in ("ex-builder", "ex-demo-operator", "ex-nobody")] == [409] * 3, "running, no pane"
        assert post("ex-verifier")[0] == 202
        assert started == [["bash", os.path.join(PKG, "agents.sh"), "ex-verifier"]], started
        answer.update(rc=1, err="ex-verifier: started here in the last ten minutes - not started again\n")
        assert post("ex-verifier") == (409, "ex-verifier: started here in the last ten minutes - not started again")
    finally:
        server.shutdown()
    assert 'const r = await fetch("/api/start"' in open(os.path.join(PKG, "board_server.py"), encoding="utf-8").read()
    page = open(os.path.join(PKG, "board_server.py"), encoding="utf-8").read()
    assert '<button class="change" data-start="${esc(r.name)}">Start</button>' in page
    assert ".corner.not-running>.rows,.corner.not-running .chead>:not(.change){opacity:.6}" in page


def test_the_board_shows_a_role_idle_once_its_turn_ended(tmp_path, monkeypatch):
    """The reviewer, 2026-10-26: "ui says working in the title bar but idle in the body" - `claude agents` calls a
    session busy while a background task of its own runs (a `board.py wait`, a watcher loop), so the corner said
    Working over a role whose turn had ended. role_usage.turn_ended reads the transcript: the turn's closing record
    with nothing after it is idle; a prompt or an answer after it, or no transcript, is not (A WRONG VALUE IS WORSE THAN
    A "?"). `status --still`, a keep-alive's answer, went with the keep-alives (notes/PLAN-IDLE-LIMIT.md item 6).
    Placeholder transcripts and sessions."""
    import importlib.util
    import json as _json
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    sdir = tmp_path / "stx"
    sdir.mkdir()
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(sdir))
    rec = lambda **r: _json.dumps(r)
    ended = [rec(type="user", message={"content": "placeholder"}), rec(type="assistant", message={"stop_reason": "end_turn"}),
             rec(type="system", subtype="stop_hook_summary"), rec(type="system", subtype="turn_duration")]
    cases = {"ended": ended, "ended-then-sidechain": ended + [rec(type="assistant", isSidechain=True)],
             "prompted": ended + [rec(type="user", message={"content": "a new prompt"})],
             "mid-turn": ended[:2] + [rec(type="assistant", message={"stop_reason": "tool_use"})]}
    # A COMPACTION'S SUMMARY IS NO TURN (notes/PLAN-MISSED-RING.md): an idle compaction, as Claude Code wrote it on
    # 2026-12-16, after an ended turn; a compaction inside a turn (after a tool's result); a prompt after an idle one
    summary = [rec(type="system", subtype="compact_boundary"), rec(type="user", isCompactSummary=True,
                                                                   message={"content": "This session is continued"}),
               rec(type="attachment"), rec(type="system", subtype="informational", tag="compacted_while_away")]
    tool_result = rec(type="user", message={"content": [{"type": "tool_result", "content": "placeholder"}]})
    # the files a compaction attaches again after its summary may pass the short tail (the verifier's MEDIUM 1)
    attached = [rec(type="attachment", content="x" * 100_000) for _ in range(4)]
    cases.update({"idle-compacted": ended + summary, "compacted-mid-turn": ended[:2] + [tool_result] + summary[:3],
                  "compacted-then-prompted": ended + summary + [rec(type="user", message={"content": "a new prompt"})],
                  "idle-compacted-long": ended + summary[:2] + attached + summary[3:],
                  "compacted-mid-turn-long": ended[:2] + [tool_result] + summary[:2] + attached})
    for name, lines in cases.items():
        (sdir / f"{name}.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    ru = bs.role_usage
    assert ru.turn_ended("ended") and ru.turn_ended("ended-then-sidechain") and ru.turn_ended("idle-compacted")
    assert not ru.turn_ended("prompted") and not ru.turn_ended("mid-turn") and not ru.turn_ended("no-such-session")
    assert not ru.turn_ended("compacted-mid-turn") and not ru.turn_ended("compacted-then-prompted")
    assert ru.turn_ended("idle-compacted-long") and not ru.turn_ended("compacted-mid-turn-long")
    assert sum(map(len, attached)) > 256 * 1024     # the attachments alone pass the short tail
    rows = [{"name": "ex-ui-steward", "status": "busy", "sessionId": "ended"},
            {"name": "ex-builder", "status": "busy", "sessionId": "mid-turn"},
            {"name": "ex-architect", "status": "idle", "sessionId": "ended"},
            {"name": "ex-verifier", "status": "busy", "sessionId": "idle-compacted"}]
    monkeypatch.setattr(bs.board, "live_agents", lambda: rows)
    live = bs.Live._read()
    assert (live["ex-ui-steward"]["status"], live["ex-builder"]["status"], live["ex-architect"]["status"],
            live["ex-verifier"]["status"]) \
        == ("background", "busy", "idle", "background")     # its own task still running: a state of its own (#201)
    bd = bs.board
    with pytest.raises(SystemExit):
        bd.main(["status", "--role", "ex-builder", "--still"])
    # "ver says Working - but on nothing": a working role's corner reported before its current prompt is marked so
    corner = {"ts": "2026-10-26T21:21:00+02:00"}
    assert bd.behind_its_work(corner, "busy", "2026-10-26T21:30:00+02:00")
    assert not bd.behind_its_work(corner, "busy", "2026-10-26T21:10:00+02:00")      # reported after the prompt
    assert not bd.behind_its_work(corner, "idle", "2026-10-26T21:30:00+02:00")      # not working: its own report stands
    assert bd.behind_its_work({"ts": None}, "busy", "2026-10-26T21:30:00+02:00")
    assert "before its current work" in open(os.path.join(PKG, "board_server.py"), encoding="utf-8").read()


def test_a_background_task_is_drawn_apart_and_a_notification_keeps_a_reported_wait(tmp_path, monkeypatch):
    """The last item of the reviewer's Board #201 order (notes/PLAN-BACKGROUND-STATE.md; the reviewer: "the ver board
    said idle"): a role whose turn ended while its own task runs is drawn "Working in the background", not Idle; and a
    wait it reported is kept past a task's notification, a usage limit's continuation, a plugin's note or Claude Code's
    own records - dropped by a person's prompt or another role's message (girsa-verifier's MEDIUM 1: every peer
    message is isMeta, so origin.kind decides first). Placeholder transcripts and sessions."""
    import importlib.util
    import json as _json
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    bd = bs.board
    # the shown state: background where it would be Idle; an open question and a fresh reported wait still first
    wait = {"state": "waiting-agent", "waiting_for": "ex-verifier", "state_ts": "2030-01-02T10:05:00+00:00"}
    assert bd.shown_state({}, "background", []) == ("background", "Working in the background")
    assert bd.shown_state({}, "background", [7])[0] == "waiting-reviewer"
    assert bd.shown_state(wait, "background", [], "2030-01-02T10:00:00+00:00")[0] == "waiting-agent"
    assert bd.shown_state({}, "idle", []) == ("idle", "Idle")
    assert '["background", "Working in the background"]' in open(os.path.join(PKG, "board_server.py")).read()
    # what is a prompt: origin.kind first, then isMeta and isCompactSummary
    peer = {"origin": {"kind": "peer"}, "isMeta": True}
    for e, prompt in (({"origin": {"kind": "human"}}, True), (peer, True),
                      ({"origin": {"kind": "task-notification"}}, False), ({"origin": {"kind": "auto-continuation"}}, False),
                      ({"origin": {"kind": "plugin"}}, False), ({"isMeta": True}, False), ({"isCompactSummary": True}, False),
                      ({}, True)):
        assert bs.is_prompt(e) is prompt, e
    # the measured case: a wait at 10:05, a task's notification at 10:30 keeps it; another role's message drops it
    sdir = tmp_path / "stx"
    sdir.mkdir()
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(sdir))
    rows = [dict(type="user", timestamp="2030-01-02T10:00:00+00:00", origin={"kind": "human"}, message={"content": "do X"}),
            dict(type="user", timestamp="2030-01-02T10:30:00+00:00", origin={"kind": "task-notification"},
                 message={"content": "<task-notification> done </task-notification>"})]
    (sdir / "s1.jsonl").write_text("\n".join(map(_json.dumps, rows)) + "\n", encoding="utf-8")
    assert bd.shown_state(wait, "idle", [], bs.last_prompt("s1"))[0] == "waiting-agent"
    rows.append(dict(type="user", timestamp="2030-01-02T10:40:00+00:00", isMeta=True, origin={"kind": "peer"},
                     message={"content": "ANSWER (ex-verifier): placeholder"}))
    (sdir / "s1.jsonl").write_text("\n".join(map(_json.dumps, rows)) + "\n", encoding="utf-8")
    assert bd.shown_state(wait, "idle", [], bs.last_prompt("s1")) == ("idle", "Idle")


def test_the_board_flags_a_stalled_role_and_counts_errors_and_a_week(tmp_path, monkeypatch):
    """Q&A #56 ideas 1-3 (the reviewer, 2026-10-25: "build 1 - 4"): a role working with nothing new in its transcript for
    20 minutes, or waiting for another role for an hour, is flagged on its corner; each role's errors per day (a hook
    that failed, an API error, a call the role guard refused, any other failed tool call) are counted; and the last
    seven days' weighted tokens are listed per role. Placeholder transcripts and sessions."""
    import importlib.util
    import time as _time
    from datetime import datetime as _dt
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    sdir = tmp_path / "stx"
    sdir.mkdir()
    tx = sdir / "s1.jsonl"
    tx.write_text("{}\n", encoding="utf-8")
    busy = {"status": "busy", "session_id": "s1", "last_prompt": None}
    with monkeypatch.context() as m:
        m.setenv("MISHMERET_TRANSCRIPTS", str(sdir))         # found where role_usage finds every transcript (LOW 3)
        assert bs.stalled({}, busy, "working", None) is None
        old = _time.time() - 25 * 60
        os.utime(tx, (old, old))
        assert bs.stalled({}, busy, "working", None).startswith("working, but nothing new for 25 min")
        assert bs.stalled({}, {"status": "idle", "session_id": "s1"}, "idle", None) is None
    an_hour_ago = _dt.fromtimestamp(_time.time() - 75 * 60).astimezone().isoformat()
    st = {"state": "waiting-agent", "waiting_for": "ex-verifier", "state_ts": an_hour_ago}
    # THE WAIT ONLY WHERE THE CORNER SHOWS IT (ex-verifier's MEDIUM 1): shown_state and also_waiting decide, so a
    # report the role moved on from, a role not running, landed or working with a newer prompt is not flagged
    idle = {"status": "idle", "session_id": "s1", "last_prompt": None}
    words = "waiting for ex-verifier for 1 h 15 min"
    shown = lambda lv: bs.board.shown_state(st, lv and lv["status"], [], lv and lv["last_prompt"])[0]
    also = lambda lv: bs.board.also_waiting(st, lv and lv["status"], lv and lv["last_prompt"])
    assert bs.stalled(st, idle, shown(idle), also(idle)) == words, "idle, the report standing: Waiting, and flagged"
    prompted = dict(idle, last_prompt=_dt.fromtimestamp(_time.time() - 10 * 60).astimezone().isoformat())
    assert shown(prompted) == "idle" and bs.stalled(st, prompted, shown(prompted), also(prompted)) is None
    assert shown(None) == "not-running" and bs.stalled(st, None, shown(None), also(None)) is None
    assert bs.stalled(st, None, "landed", None) is None
    with monkeypatch.context() as m:
        m.setenv("MISHMERET_TRANSCRIPTS", str(sdir))
        os.utime(tx, None)                               # written just now: not stalled as working
        assert also(busy) and bs.stalled(st, busy, shown(busy), also(busy)) == words, "working, and its wait standing"
        working = dict(busy, last_prompt=prompted["last_prompt"])
        assert bs.stalled(st, working, shown(working), also(working)) is None, "worked with since the report"
    page = open(os.path.join(PKG, "board_server.py"), encoding="utf-8").read()
    assert 'class="stall"' in page and "weekTable()" in page and "errWords(r.errors)" in page
    # errors and the week, from placeholder transcripts
    ru = bs.role_usage
    tdir = tmp_path / "tx"
    tdir.mkdir()
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(tdir))
    ts = _dt(2030, 1, 2, 12, 0).astimezone().isoformat()
    rows = [{"type": "agent-name", "agentName": "ex-builder"},
            {"type": "attachment", "timestamp": ts, "attachment": {"type": "hook_blocking_error"}},
            {"type": "attachment", "timestamp": ts, "attachment": {"type": "hook_success"}},
            {"type": "assistant", "timestamp": ts, "isApiErrorMessage": True, "message": {"id": "e1"}},
            {"type": "user", "timestamp": ts, "message": {"content": [
                {"type": "tool_result", "is_error": True, "content": "refused by the role guard: no"},
                {"type": "tool_result", "is_error": True, "content": "Exit code 1"},
                {"type": "tool_result", "content": "fine"}]}},
            {"type": "assistant", "timestamp": ts, "message": {"id": "m1", "model": "claude-opus-5-5", "usage": {
                "input_tokens": 10, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0, "output_tokens": 0}}}]
    (tdir / "s9.jsonl").write_text("\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n",
                                   encoding="utf-8")                  # as Claude Code writes them, with no spaces
    os.utime(tdir / "s9.jsonl", (1893700000, 1893700000))
    got = ru.role_usage("2030-01-02")["ex-builder"]
    assert got["errors"] == {"api": 1, "hook": 1, "refused": 1, "tool": 1}
    week = ru.role_week("2030-01-03", n=2)
    assert [d for d, _ in week] == ["2030-01-02", "2030-01-03"] and week[0][1] == {"ex-builder": 10} and week[1][1] == {}


def test_the_reviewer_defers_a_question_and_its_role_is_told_once(tmp_path, monkeypatch, capsys):
    """The reviewer, 2026-10-13: "i need a way to defer questions on the board". Later (the page's /api/defer) moves an
    open question to Deferred: the role's corner no longer waits on the reviewer for it, a wait running when it is
    deferred says so once and returns 3 (the role goes on with other work), a wait started on it afterwards waits for the
    answer, it can still be answered, and Bring back returns it. An answered or withdrawn item is not deferred.
    Placeholder questions in a temporary board, through the page's own route."""
    import importlib.util
    import threading
    import urllib.request
    import urllib.error
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    bd = bs.board
    monkeypatch.setattr(bs.LIVE, "get", lambda: {"ex-builder": {"status": "idle", "last_prompt": None}})
    one = bd.ask("ex-builder", "Placeholder question")
    assert bs.board_view()["roles"]["ex-builder"]["shown"] == "waiting-reviewer"    # the check below can fail
    two = bd.ask("ex-verifier", "Placeholder decision", "", "decision", ["a=Do Y"], "a")
    srv = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]

    def post(route, body):
        req = urllib.request.Request(f"http://127.0.0.1:{port}{route}", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json", "Origin": f"http://127.0.0.1:{port}"})
        try:
            return urllib.request.urlopen(req, timeout=5).status
        except urllib.error.HTTPError as e:
            return e.code
    try:
        # a wait already running when the reviewer presses Later: told once, exit 3
        monkeypatch.setattr(bd.time, "sleep", lambda s: post("/api/defer", {"id": one["id"], "defer": True}))
        assert bd.main(["wait", str(one["id"])]) == 3
        assert "deferred by the reviewer - go on with other work" in capsys.readouterr().out
        assert bd.items()[one["id"]]["deferred"] and not bd.is_waiting(bd.items()[one["id"]])
        assert "[deferred]" in bd.describe(bd.items()[one["id"]])
        assert bs.board_view()["roles"]["ex-builder"]["shown"] == "idle", "a deferred question still held its corner"
        # a wait started on a deferred item waits for its answer, which the page still takes
        monkeypatch.setattr(bd.time, "sleep", lambda s: post("/api/answer", {"id": one["id"], "answer": "placeholder"}))
        assert bd.main(["wait", str(one["id"])]) == 0
        assert "answered: placeholder" in capsys.readouterr().out
        assert post("/api/defer", {"id": one["id"], "defer": True}) == 409, "an answered item is not deferred"
        # Bring back
        assert post("/api/defer", {"id": two["id"], "defer": True}) == 200 and bd.items()[two["id"]]["deferred"]
        assert post("/api/defer", {"id": two["id"], "defer": False}) == 200 and bd.is_waiting(bd.items()[two["id"]])
        bd.withdraw(two["id"], "no longer needed")
        assert post("/api/defer", {"id": two["id"], "defer": True}) == 409, "a withdrawn item is not deferred"
        assert post("/api/defer", {"id": 99, "defer": True}) == 409
    finally:
        srv.shutdown()
    page = open(os.path.join(PKG, "board_server.py"), encoding="utf-8").read()
    assert "data-defer=" in page and "data-undefer=" in page and "Deferred (${deferred.length})" in page


def test_the_plans_budget_is_recorded_shown_and_told_once_at_80_percent(tmp_path, monkeypatch):
    """Q&A #56 A (the reviewer, 2026-10-25: "a and c - good. go"): every session's status line records the plan's usage
    windows for the Board's meter; at BUDGET_WARN percent (the config's budget.warn_percent) a hook tells each session
    once per window and reset to keep its work landable and keep working - never to land for the budget (the Board's
    #118, A; the Mishmeret audit's item 6: the status line still said LAND). Placeholder readings in a temporary board."""
    import importlib.util
    import subprocess
    import time as _time
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    bd = bs.board
    soon, gone = int(_time.time()) + 3600, int(_time.time()) - 60
    assert bd.record_usage(None) is None and bd.usage() is None
    bd.record_usage({"five_hour": {"used_percentage": 42, "resets_at": soon}, "seven_day": {"used_percentage": 50, "resets_at": gone}})
    assert set(bd.usage()) == {"five_hour", "seen_at", "session"}, "a window whose reset has passed is left out"
    assert bd.budget_notice("s1") is None, "under the line, nothing is said"
    assert bs.board_view()["usage"]["five_hour"]["used_percentage"] == 42
    bd.record_usage({"five_hour": {"used_percentage": 80, "resets_at": soon}})
    said = bd.budget_notice("s1")
    assert said and "5-hour window is at 80%" in said and "never for the budget alone" in said, said
    assert "land early" not in said and "2026-" not in said, "no project's dated words in the code"
    assert bd.budget_notice("s1") is None, "told once per session, window and reset"
    assert bd.budget_notice("s2"), "each session is told"
    bd.record_usage({"five_hour": {"used_percentage": 85, "resets_at": soon + 18000}})
    assert bd.budget_notice("s1"), "a new window is told again"
    hook = PKG
    env = dict(os.environ, MISHMERET_BOARD_DIR=str(tmp_path / "board"))
    out = subprocess.run([sys.executable, os.path.join(hook, "statusline.py")], env=env, capture_output=True, text=True,
                         input=json.dumps({"session_name": "ex-builder", "context_window": {"current_usage": {
                             "input_tokens": 5, "cache_read_input_tokens": 120000}},
                             "rate_limits": {"five_hour": {"used_percentage": 90, "resets_at": soon}}})).stdout
    assert out.startswith("context 120k · plan: 5-HOUR 90% (RESETS ") and "LAND" not in out, out
    # the threshold is the project's: at 95, 90% is written as any other reading
    from conftest import write_project
    env95 = dict(env, MISHMERET_CONFIG=write_project(tmp_path / "p95", budget={"warn_percent": 95}))
    out = subprocess.run([sys.executable, os.path.join(hook, "statusline.py")], env=env95, capture_output=True,
                         text=True, input=json.dumps({"rate_limits": {"five_hour": {"used_percentage": 90,
                                                                                   "resets_at": soon}}})).stdout
    assert "plan: 5-hour 90% (resets " in out, out
    assert bd.usage()["five_hour"]["used_percentage"] == 90 and bd.usage()["session"] == "ex-builder"
    def run_hook(**data):
        return subprocess.run([sys.executable, os.path.join(hook, "board_hook.py")], env=env, capture_output=True,
                              text=True, input=json.dumps(data)).stdout
    got = run_hook(session_id="s3", hook_event_name="UserPromptSubmit")
    assert json.loads(got)["hookSpecificOutput"]["hookEventName"] == "UserPromptSubmit"
    assert bd.session_record("ex-builder") == {}, "the status line keys its record by session id, not name"
    # the project's settings.json runs statusline.py and board_hook.py on its three events: Girsa's configuration test
    page = open(os.path.join(PKG, "board_server.py"), encoding="utf-8").read()
    assert 'id="usage"' in page and "drawUsage()" in page


def test_tokens_per_role_per_day_from_the_transcripts(tmp_path, monkeypatch):
    """Q&A #56 ideas 3 and 4: a transcript's role is its agent-name record; a call counts once by message id on its local
    date; a compaction is a compact_boundary record; subagents are kept by model; weighted = input 1, cache write 2,
    cache read 0.1, output 5. Placeholder transcripts."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_usage", os.path.join(PKG, "role_usage.py"))
    ru = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ru)
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(tmp_path))
    from datetime import datetime as _dt
    ts = _dt(2030, 1, 2, 12, 0).astimezone().isoformat()
    other = _dt(2030, 1, 3, 12, 0).astimezone().isoformat()
    call = lambda mid, t, model="claude-opus-5-5": {"type": "assistant", "timestamp": t, "message": {
        "id": mid, "model": model, "usage": {"input_tokens": 10, "cache_creation_input_tokens": 100,
                                             "cache_read_input_tokens": 1000, "output_tokens": 20}}}
    rows = [{"type": "agent-name", "agentName": "ex-builder"}, call("m1", ts), call("m1", ts), call("m2", other),
            {"type": "system", "subtype": "compact_boundary", "timestamp": ts}]
    (tmp_path / "s1.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    (tmp_path / "s1" / "subagents").mkdir(parents=True)
    (tmp_path / "s1" / "subagents" / "a.jsonl").write_text(json.dumps(call("h1", ts, "claude-haiku-5-5")) + "\n", encoding="utf-8")
    later = _dt(2030, 1, 4).timestamp()    # a file last written before the day holds none of it, and is skipped
    for f in (tmp_path / "s1.jsonl", tmp_path / "s1" / "subagents" / "a.jsonl"):
        os.utime(f, (later, later))
    assert ru.role_usage("2030-01-05") == {}
    got = ru.role_usage("2030-01-02")["ex-builder"]
    assert got["main"] == {"calls": 1, "inp": 10, "cw": 100, "cw5": 0, "cr": 1000, "out": 20, "weighted": 410}
    assert got["compactions"] == 1 and got["sessions"] == 1
    assert got["sub"] == {"claude-haiku-5-5": {"calls": 1, "inp": 10, "cw": 100, "cw5": 0, "cr": 1000, "out": 20,
                                               "weighted": 410}}
    assert ru.role_usage("2030-01-03")["ex-builder"]["main"]["calls"] == 1


def test_a_sessions_number_that_day_counts_its_own_roles_sessions_of_its_own_day(tmp_path, monkeypatch):
    """session_facts' two filters (ex-verifier, 2026-10-26, LOW 6: mutating either passed the whole file): which of
    its role's sessions begun that day a session was counts only that role's, only that local day's. Placeholder
    transcripts: builders at 08:00, 13:00 and 23:30 (written past midnight) one day and 00:10 the next, an architect at 09:00; and a role named
    after line 400 (a session resumed into it, LOW 5) is still that role."""
    import importlib.util
    from datetime import datetime as _dt
    spec = importlib.util.spec_from_file_location("role_usage", os.path.join(PKG, "role_usage.py"))
    ru = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ru)
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(tmp_path))
    def session(sid, role, when, late=False, ran=600):
        start = _dt(*when).astimezone()
        head = [json.dumps({"type": "user", "timestamp": start.isoformat()})]
        name = [json.dumps({"type": "agent-name", "agentName": role})]
        filler = [json.dumps({"type": "progress"})] * (450 if late else 0)
        (tmp_path / f"{sid}.jsonl").write_text("\n".join(head + filler + name if late else name + head) + "\n",
                                               encoding="utf-8")
        os.utime(tmp_path / f"{sid}.jsonl", (start.timestamp() + ran, start.timestamp() + ran))
    session("b1", "ex-builder", (2030, 1, 2, 8, 0))
    session("b2", "ex-builder", (2030, 1, 2, 13, 0), late=True)
    session("b3", "ex-builder", (2030, 1, 2, 23, 30), ran=90 * 60)       # still written after midnight
    session("b4", "ex-builder", (2030, 1, 3, 0, 10))
    session("a1", "ex-architect", (2030, 1, 2, 9, 0))
    got = {sid: ru.session_facts(sid)["nth_today"] for sid in ("b1", "b2", "b3", "b4", "a1")}
    assert got == {"b1": 1, "b2": 2, "b3": 3, "b4": 1, "a1": 1}
    assert ru.session_facts("nobody") == {}


def test_the_refusals_are_counted_per_role_today_and_over_seven_days(tmp_path, monkeypatch):
    """notes/PLAN-CHECK-WRAPPER.md, part 3: {role or None: (today, the 7 days, the rule refused most)}; a refusal older
    than 7 days is not counted, a role with none is absent; the page shows them (girsa-ui-steward's look, #4662)."""
    from datetime import datetime, timedelta, timezone
    import board
    tz = timezone(timedelta(hours=2))
    now = datetime(2026, 12, 3, 13, 0, tzinfo=tz)
    at = lambda days, hour=9: (now - timedelta(days=days)).replace(hour=hour).isoformat()
    row = lambda ts, role, rule: {"type": "refusal", "ts": ts, "role": role, "rule": rule, "session": "s"}
    events = [row(at(0), "ex-builder", "piped-check"), row(at(0, 1), "ex-builder", "piped-check"),
              row(at(3), "ex-builder", "main-tree"), row(at(3), "ex-builder", "main-tree"),
              row(at(5), "ex-builder", "main-tree"), row(at(8), "ex-builder", "piped-check"),
              row(at(0), None, "untagged"), row(at(9), "ex-verifier", "push"), {"type": "status", "ts": at(0)}]
    assert board.refusal_counts(events, now) == {"ex-builder": (2, 5, "main-tree"), None: (1, 1, "untagged")}
    import board_server as bs
    assert "${refused(r.refused, r.missed)}" in bs.PAGE and "refused_no_role" in bs.PAGE and " today</span>" in bs.PAGE


def _miss_project(tmp_path, monkeypatch):
    """A scratch Board, and a project root at tmp_path with a git repository and ex-builder's brief (the config's
    start_reads.briefs, .claude/roles/ex-*.md)."""
    import subprocess
    bd = _scratch_board(tmp_path, monkeypatch)
    monkeypatch.setattr(bd.config, "root", lambda *a, **k: str(tmp_path))
    monkeypatch.setattr(bd, "CORE_DIR", str(tmp_path / "no-core"))    # not the shipped core: a test makes its own
    roles = tmp_path / ".claude" / "roles"
    roles.mkdir(parents=True)
    (roles / "ex-builder.md").write_text("START READS: a.md\n\nWHERE: here.\n- A PIECE (#12): a plan.\n"
                                         "The ROLE-N names. READY ONCE REVISED, SKILL\nin a line SENDING (#1): no\n",
                                         encoding="utf-8")
    git = lambda *a, **env: subprocess.run(["git", "-C", str(tmp_path), *a], check=True, capture_output=True,
                                           text=True, env=dict(os.environ, **env)).stdout.strip()
    git("init", "-q")
    (tmp_path / "f").write_text("x", encoding="utf-8")
    git("add", "f")
    git("-c", "user.name=ex", "-c", "user.email=ex@example.org", "commit", "-qm", "x",
        GIT_AUTHOR_DATE="2030-01-02T10:51:50+02:00", GIT_COMMITTER_DATE="2030-01-02T13:41:37+02:00")
    return bd, git("rev-parse", "HEAD")


def test_a_miss_is_a_row_of_its_rule_its_role_its_catcher_and_its_moment(tmp_path, monkeypatch, capsys):
    """notes/PLAN-MISS-ROWS.md design 1 (rule reach 7, Board #95 A): `board.py miss` writes a row beside the refusal
    rows - of itself (`by` self, `at` its own time or the one given), of another (`by` the writer, refused without
    --at), --reviewers the operator's alone; --at a commit by its AUTHOR date (the verifier's LOW 1: a rebase moves the
    committer date), a Board message #N, an ISO time; --of a second session taken, a name no role's refused; --rule off
    the list refused with the nearest names; the text from the file. Placeholder Board, brief and repository."""
    bd, sha = _miss_project(tmp_path, monkeypatch)
    text = tmp_path / "miss.txt"
    text.write_text("  the plan's case was written after its design.\n", encoding="utf-8")
    run = lambda *a: bd.main(["miss", *a, "--text-file", str(text)])
    assert run("--role", "ex-builder", "--rule", "THE UNRUN CHECK") == 0
    assert run("--role", "ex-builder", "--rule", "BRIEF A PIECE", "--at", "2030-01-02T09:00:00+02:00") == 0
    now, bd._now = bd._now, lambda: "2030-01-02T11:00:00+02:00"      # the verdict before the catch (this test's copy)
    bd.send("ex-verifier", "ex-builder", "placeholder verdict")
    bd._now = now
    assert run("--role", "ex-verifier", "--of", "ex-builder", "--rule", "R5", "--at", "#1") == 0
    assert run("--role", "ex-verifier", "--of", "ex-builder-2", "--rule", "none", "--at", sha[:9]) == 0
    assert run("--role", "ex-operator", "--reviewers", "--of", "ex-builder", "--rule", "none", "--at", sha) == 0
    rows = [e for e in bd.read_events() if e.get("type") == "miss"]
    msg_ts = bd.messages()[1]["ts"]
    assert [(r["role"], r["rule"], r["by"], r["writer"]) for r in rows] == [
        ("ex-builder", "THE UNRUN CHECK", "self", "ex-builder"), ("ex-builder", "BRIEF A PIECE", "self", "ex-builder"),
        ("ex-builder", "R5", "ex-verifier", "ex-verifier"), ("ex-builder-2", "none", "ex-verifier", "ex-verifier"),
        ("ex-builder", "none", "reviewer", "ex-operator")]
    assert rows[0]["at"] == rows[0]["ts"] and rows[1]["at"] == "2030-01-02T09:00:00+02:00"
    assert rows[2]["at"] == msg_ts == "2030-01-02T11:00:00+02:00", "#N its message's time"
    assert rows[3]["at"] == rows[4]["at"] == "2030-01-02T10:51:50+02:00", "the author's date, not the committer's"
    assert rows[0]["text"] == "the plan's case was written after its design." and "session" not in rows[0]
    capsys.readouterr()
    for args, why in ((("--role", "ex-verifier", "--of", "ex-builder", "--rule", "none"), "gives --at"),
                      (("--role", "ex-verifier", "--reviewers", "--of", "ex-builder", "--rule", "none", "--at", "#1"),
                       "--reviewers is the operator's (ex-operator)"),
                      (("--role", "ex-verifier", "--of", "ex-nobody", "--rule", "none", "--at", "#1"),
                       "--of is a role or its second session"),
                      (("--role", "ex-verifier", "--of", "ex-builder-x", "--rule", "none", "--at", "#1"),
                       "--of is a role or its second session"),
                      (("--role", "ex-verifier", "--of", "ex-nobody-2", "--rule", "none", "--at", "#1"),
                       "--of is a role or its second session"),
                      (("--role", "ex-builder", "--rule", "THE UNRUN CHEK"), "the nearest: THE UNRUN CHECK"),
                      (("--role", "ex-builder", "--rule", "BRIEF SENDING"), "no lesson, review rule"),
                      (("--role", "ex-builder", "--rule", "none", "--at", "#99"), "no message #99"),
                      (("--role", "ex-builder", "--rule", "none", "--at", "2030-01-02T09:00:00"), "with its offset"),
                      (("--role", "ex-builder", "--rule", "none", "--at", "0123abc"), "with its offset")):
        before = len(bd.read_events())
        assert run(*args) == 2, args
        assert why in capsys.readouterr().err, args
        assert len(bd.read_events()) == before, args
    text.write_text(" \n", encoding="utf-8")
    assert run("--role", "ex-builder", "--rule", "none") == 2 and "says what was missed" in capsys.readouterr().err


def test_the_rule_list_is_read_from_the_files_at_each_call(tmp_path, monkeypatch):
    """notes/PLAN-MISS-ROWS.md design 2 (the architect's #1261 Q1; the verifier's LOW 3): LESSONS.md's names, the
    review skill's R-ids, the missing role's brief's heads as `BRIEF <HEAD>`, and `none` - read at each call, so a
    lesson added is on the list without a code change. The heads' parse: a line's or a bullet's run of capitals ending
    in `:`, a parenthesized source allowed; ROLE-N, READY ONCE REVISED and SKILL (no colon) and a head inside a line
    are no heads."""
    bd, _ = _miss_project(tmp_path, monkeypatch)
    rules = bd.miss_rules("ex-builder")
    lessons = open(bd.LESSONS_FILE, encoding="utf-8").read().count("\n- **")
    ids = open(bd.REVIEW_SKILL, encoding="utf-8").read().count("\n- (R")
    assert lessons >= 50 and ids >= 60
    assert rules[0] == "DON'T FORGET MY LESSONS" and rules[lessons] == "R1" and rules[lessons + ids - 1] == f"R{ids}"
    assert rules[lessons + ids:] == ["BRIEF START READS", "BRIEF WHERE", "BRIEF A PIECE", "none"]
    assert [r for r in bd.miss_rules("ex-verifier") if r.startswith("BRIEF ")] == [], "a role with no brief: none"
    added = tmp_path / "LESSONS.md"
    added.write_text(open(bd.LESSONS_FILE, encoding="utf-8").read() + "- **A PLACEHOLDER LESSON** - x.\n",
                     encoding="utf-8")
    monkeypatch.setattr(bd, "LESSONS_FILE", str(added))
    assert "A PLACEHOLDER LESSON" in bd.miss_rules("ex-builder")
    # the shared core's parts the role is handed back, from the pin's own tree (mishmeret-architect's condition 4,
    # #1400): core.md and its kinds' files - ex-builder's kind is builder, by the config's keys - not another kind's
    core = tmp_path / "pin-briefs"
    core.mkdir()
    (core / "builder.md").write_text("A BUILDER HEAD: z\n", encoding="utf-8")
    monkeypatch.setattr(bd, "CORE_DIR", str(core))
    assert not [r for r in bd.miss_rules("ex-builder") if "BUILDER HEAD" in r], "no core.md: the brief's heads alone"
    (core / "core.md").write_text("SENDING (#124): x\nTHE CORE HEAD: y\n", encoding="utf-8")
    (core / "verifier.md").write_text("A VERIFIER HEAD: w\n", encoding="utf-8")
    heads = [r for r in bd.miss_rules("ex-builder") if r.startswith("BRIEF ")]
    assert heads == ["BRIEF START READS", "BRIEF WHERE", "BRIEF A PIECE", "BRIEF SENDING", "BRIEF THE CORE HEAD",
                     "BRIEF A BUILDER HEAD"], heads
    # the heads' shapes on both projects' briefs, copied as placeholders: an apostrophe, a comma, a source
    assert bd.brief_heads("THE BUILD'S CHECK, ONCE, AT ITS FINAL COMMIT: x\n- THE DRILL (#12, the reviewer): y\n"
                          "A VERDICT IS SENT TYPED (#1): z\nNOT YOURS: w\nSTART READS: v\nNOT YOURS: again\n") == [
        "BRIEF THE BUILD'S CHECK, ONCE, AT ITS FINAL COMMIT", "BRIEF THE DRILL", "BRIEF A VERDICT IS SENT TYPED",
        "BRIEF NOT YOURS", "BRIEF START READS"]
    assert bd.brief_heads("ROLE-N names a second session\nREADY ONCE REVISED\nSKILL\nAB: z\nthe SENDING: w\n"
                          "RULE 45: v\n") == []
    # Mishmeret's own four briefs: each read, START READS first; since our pin moved to the core (step 2) each keeps
    # its particulars alone - the builder's has four heads - the core's heads tested above
    import glob
    for path in glob.glob(os.path.join(os.path.dirname(PKG), "notes", "BRIEF-*.md")):
        heads = bd.brief_heads(open(path, encoding="utf-8").read())
        assert heads[0] == "BRIEF START READS" and len(heads) >= 4, (path, heads)


def _unresolved(bd, files, roles):
    """Each rule name the shipped `files` cite that no key resolves: a parenthesized run of capitals - a lesson's
    name, or a head of one of `roles`' briefs - and an R<n> in a skill or a brief."""
    import re
    keys = {r for role in roles for r in bd.miss_rules(role)}
    out = []
    for path in files:
        text = open(path, encoding="utf-8").read()
        for name in re.findall(r"\(([A-Z][A-Z0-9' ,-]{5,}[A-Z])[;),]", text):
            if name not in keys and f"BRIEF {name}" not in keys:
                out.append((os.path.basename(path), name))
        if path.endswith("SKILL.md") or os.path.basename(path).startswith("BRIEF-"):
            out += [(os.path.basename(path), f"R{n}") for n in re.findall(r"\bR(\d+)\b", text) if f"R{n}" not in keys]
    return out


def test_every_rule_the_shipped_text_cites_resolves_to_a_key(tmp_path, monkeypatch):
    """notes/PLAN-MISS-ROWS.md design 2, ITS REACH'S TEST: every rule name the briefs, the skills, README and REFERENCE
    cite - a lesson's NAME in parentheses, a brief's head so cited, an R<n> in a skill or a brief - is on the list; a
    renamed lesson and a dropped R-id each fail it. The pin's shared core and kinds' files (mishmeret/briefs/) are read
    and are keys (mishmeret-architect's condition 5, #1400): a head cited and found in a fixture core alone resolves,
    and is unresolved with the list reading the briefs alone. A named limit: a lesson cited outside parentheses, and a
    project's own numbered rules ("rule 45"), are not read."""
    import glob
    bd = _scratch_board(tmp_path, monkeypatch)
    top = os.path.dirname(PKG)
    roles = [os.path.basename(p)[len("BRIEF-"):-3] for p in glob.glob(os.path.join(top, "notes", "BRIEF-*.md"))]
    cfg = dict(bd.config.load(), start_reads={"briefs": "notes/BRIEF-*.md", "logs": []})
    monkeypatch.setattr(bd.config, "load", lambda *a, **k: cfg)
    monkeypatch.setattr(bd.config, "root", lambda *a, **k: top)
    monkeypatch.setattr(bd, "ROLES", tuple(roles))
    files = (glob.glob(os.path.join(top, "notes", "BRIEF-*.md"))
             + glob.glob(os.path.join(PKG, "skills", "*", "SKILL.md"))
             + glob.glob(os.path.join(top, ".claude", "skills", "*", "SKILL.md"))
             + glob.glob(os.path.join(PKG, "briefs", "*.md"))
             + [os.path.join(top, "README.md"), os.path.join(top, "docs", "REFERENCE.md")])
    assert len(roles) == 4 and _unresolved(bd, files, roles) == []
    core, cites = tmp_path / "pin-briefs", tmp_path / "BRIEF-cites.md"
    core.mkdir()
    (core / "core.md").write_text("THE PLACEHOLDER CORE HEAD (#1): x\n", encoding="utf-8")
    cites.write_text("Read it (THE PLACEHOLDER CORE HEAD) first.\n", encoding="utf-8")
    monkeypatch.setattr(bd, "CORE_DIR", str(core))
    assert _unresolved(bd, files + [str(cites)], roles) == [], "a head found in the core alone resolves"
    monkeypatch.setattr(bd, "CORE_DIR", str(tmp_path))
    assert _unresolved(bd, files + [str(cites)], roles) == [("BRIEF-cites.md", "THE PLACEHOLDER CORE HEAD")], \
        "the list reading the briefs alone"
    monkeypatch.setattr(bd, "CORE_DIR", str(core))
    lessons, review = bd.LESSONS_FILE, bd.REVIEW_SKILL
    renamed, dropped = tmp_path / "LESSONS.md", tmp_path / "SKILL.md"
    renamed.write_text(open(lessons, encoding="utf-8").read().replace("**SWEEP THE SIBLINGS**", "**SIBLINGS**"),
                       encoding="utf-8")
    dropped.write_text(open(review, encoding="utf-8").read().replace("- (R1) ", "- (Rx) "), encoding="utf-8")
    monkeypatch.setattr(bd, "LESSONS_FILE", str(renamed))
    assert [name for _, name in _unresolved(bd, files, roles)] == ["SWEEP THE SIBLINGS"], "a renamed lesson"
    monkeypatch.setattr(bd, "LESSONS_FILE", lessons)
    monkeypatch.setattr(bd, "REVIEW_SKILL", str(dropped))
    assert "R1" in [name for _, name in _unresolved(bd, files, roles)], "a dropped R-id"


def test_the_misses_are_counted_per_role_today_and_over_seven_days(tmp_path, monkeypatch):
    """notes/PLAN-MISS-ROWS.md design 3: {role: (today, the 7 days, {catcher: n}, the rule missed most)} by each row's
    `at`, a second session's under its role; older than 7 days not counted, a role with none absent; the page's corner
    shows them with the refusals, one item (girsa-ui-steward's #1259)."""
    from datetime import datetime, timedelta, timezone
    import board
    tz = timezone(timedelta(hours=2))
    now = datetime(2026, 12, 3, 13, 0, tzinfo=tz)
    at = lambda days, hour=9: (now - timedelta(days=days)).replace(hour=hour).isoformat()
    row = lambda ts, role, rule, by: {"type": "miss", "ts": now.isoformat(), "at": ts, "role": role, "rule": rule,
                                      "by": by, "writer": role, "text": "x"}
    events = [row(at(0), "ex-builder", "none", "self"), row(at(0, 1), "ex-builder-2", "R5", "ex-verifier"),
              row(at(3), "ex-builder", "R5", "reviewer"), row(at(5), "ex-builder", "R5", "self"),
              row(at(8), "ex-builder", "none", "self"), row(at(9), "ex-verifier", "R7", "self"),
              row(at(2), "ex-architect", "none", "self"), {"type": "refusal", "ts": at(0), "role": "ex-operator"}]
    assert board.miss_counts(events, now) == {
        "ex-builder": (2, 4, {"self": 2, "ex-verifier": 1, "reviewer": 1}, "R5"),
        "ex-architect": (0, 1, {"self": 1}, "none")}
    import board_server as bs
    assert "missed=missed.get(role)" in open(bs.__file__, encoding="utf-8").read()
    for words in ('`${m[0]} missed`', "Missed: ${m[0]} today, ${m[1]} in the last 7 days; caught by",
                  '"the role itself"', '"the reviewer"', ".chead{display:flex;flex-wrap:wrap;"):
        assert words in bs.PAGE, words


HEADS = """() => Object.fromEntries([...document.querySelectorAll('.corner')].map(c => {
    const h = c.querySelector('.chead'), box = h.getBoundingClientRect(), kids = [...h.children];
    const out = el => { const r = el.getBoundingClientRect();
      return r.right > box.right + 0.5 || r.left < box.left - 0.5 || el.scrollWidth > el.clientWidth; };
    const span = c.querySelector('.tele.refused span');
    return [c.querySelector('.rname').textContent, {
      said: span ? span.textContent : null, hover: span ? span.title : null,
      pill: kids.filter(k => k.matches('[data-msgs]')).map(out), age: out(c.querySelector('.age')),
      cut: kids.filter(out).map(k => k.className),
      wrapped: kids.some(k => k.getBoundingClientRect().top >= kids[0].getBoundingClientRect().bottom),
      last: [...c.querySelectorAll('.rows > *')].pop().getBoundingClientRect().bottom
        - c.getBoundingClientRect().bottom,
      height: Math.round(c.getBoundingClientRect().height), grown: c.style.minHeight !== ""}];
  }))"""


@pytest.mark.parametrize("size", [(1229, 673), (1864, 1033)])
def test_a_corner_says_its_misses_with_its_refusals_and_its_head_wraps(tmp_path, monkeypatch, size):
    """notes/PLAN-MISS-ROWS.md design 3 and 3b (girsa-ui-steward's #1259): one item in the corner's head, the refused
    line's look - "3 refused, 1 missed today", "1 missed today" with nothing refused, the line as before with no miss;
    its hover the refusals' words, then the misses' 7 days, catchers and the rule missed most. And the head wraps: at
    1229 wide a crowded head - Not restarted, the open pill, the count, Start, the age - goes to a second line where it
    was cut, neither the open pill nor the age cut; without the wrap the same head is cut (the fixture's own check).
    And the corner that wraps grows, its row with it, its last row in view (girsa-ui-steward's #1399: a row pushed
    out says nothing is there); its neighbor in the row level with it, the other rows and the wide window unmoved;
    the rule `none` said on hover as "no rule named", never like a catcher. The real page from a scratch Board,
    headless; Playwright is the gate's (README, Getting started): without it this
    fails, never skips."""
    from playwright import sync_api
    import threading
    bs = _on_call_project(tmp_path, monkeypatch)
    bd = bs.board
    full, missing, refusing = "ex-ui-steward", "ex-verifier", "ex-operator"
    bd.session_event(full, "not-started", why="pane")
    for n in range(4):
        bd.send("ex-builder", full, f"placeholder message {n}")
    for role, n in ((full, 3), (refusing, 2)):
        for _ in range(n):
            bd.refusal_event(role, "piped-check", "s")
    bd.miss_event(full, "none", "a placeholder miss")
    bd.miss_event("ex-builder", "R5", "a placeholder miss", of=missing, at=bd._now())
    bd.miss_event("ex-demo-operator", "none", "a placeholder miss")      # a role with no corner: its own line
    monkeypatch.setattr(bs.LIVE, "get", lambda: {})
    server = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_api.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": size[0], "height": size[1]})
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/", timeout=PAGE_LOAD_MS)
            page.locator(".tele.refused").first.wait_for()
            got = page.evaluate(HEADS)
            cornerless = page.evaluate("document.getElementById('cornerless').textContent")
            below = page.evaluate("""() => document.getElementById('cornerless').getBoundingClientRect().top -
                Math.max(...[...document.querySelectorAll('#roles .corner')]
                         .map(c => c.getBoundingClientRect().bottom))""")
            page.add_style_tag(content=".chead{flex-wrap:nowrap !important}")
            unwrapped = page.evaluate(HEADS)
            browser.close()
    finally:
        server.shutdown()
    assert got[full]["said"] == "3 refused, 1 missed today", got[full]
    assert got[missing]["said"] == "1 missed today" and got[refusing]["said"] == "2 refused today", got
    assert got["ex-builder"]["said"] is None, "nothing refused or missed: no item"
    assert cornerless == "ex-demo-operator1 missed today", cornerless
    assert got[full]["hover"].split("\n") == [
        "Refused by the role guard: 3 today, 3 in the last 7 days; most often a check's exit status read through a "
        "pipe (piped-check)",
        "Missed: 1 today, 1 in the last 7 days; caught by the role itself 1; most often no rule named"]
    assert got[missing]["hover"] == "Missed: 1 today, 1 in the last 7 days; caught by ex-builder 1; most often R5"
    for role, h in got.items():
        assert h["pill"] in ([], [False]) and not h["age"] and h["cut"] == [], (role, h)
        assert h["last"] <= -9, f"{role}'s last row in view, the corner's 9px padding under it: {h}"
    small = {r: h["height"] for r, h in got.items() if r != "ex-builder"}
    assert below >= 0, f"the line under the corners starts below the last corner, not over it: {below}"
    share = (size[1] * 0.54 - 20) / 3           # a row's share of 54vh, as before the wrap
    assert abs(small[refusing] - share) <= 1 and abs(got["ex-builder"]["height"] - share) <= 1, \
        f"the other rows keep their share ({share:.0f}): {small}, {got['ex-builder']['height']}"
    if size[0] == 1229:
        assert got[full]["wrapped"], f"the crowded head wraps: {got[full]}"
        assert not got["ex-builder"]["wrapped"], "a head with room stays one line"
        assert unwrapped[full]["cut"], f"without the wrap the fixture's head is cut: {unwrapped[full]}"
        assert [r for r, h in got.items() if h["grown"]] == [full], got
        assert small[full] == small["ex-architect"] > small[refusing] == small[missing], f"its row alone: {small}"
    else:
        assert not any(h["grown"] for h in got.values()) and len(set(small.values())) == 1, f"nothing moves: {small}"


def test_the_miss_report_joins_each_miss_to_its_sessions_model_and_compactions(tmp_path, monkeypatch):
    """notes/PLAN-MISS-ROWS.md design 4 (the architect's #1261 Q2 and condition): role_usage's readers keep each
    session's timeline beside the day sums; a miss is joined, by its `at`, to the one session of its role that spans it
    - Claude Code's transcript or pi's session file, a second session's (ROLE-2) the role's - its model then and its
    compactions before; two sessions of one role on two models, a miss written in the second about the first; a moment
    in none "session unknown", in two "ambiguous"; self-reported rows said. Placeholder transcripts."""
    from datetime import datetime, timedelta, timezone
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_usage", os.path.join(PKG, "role_usage.py"))
    ru = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ru)
    bd = _scratch_board(tmp_path, monkeypatch)
    t0 = datetime(2030, 1, 2, 8, 0, tzinfo=timezone.utc)
    iso = lambda minutes: (t0 + timedelta(minutes=minutes)).isoformat().replace("+00:00", "Z")

    def claude(name, role, calls, compactions):
        rows = [{"type": "agent-name", "agentName": role}]
        rows += [{"type": "assistant", "timestamp": iso(m), "message": {"id": f"{name}{m}", "model": model,
                  "usage": {"input_tokens": 1}}} for m, model in calls]
        rows += [{"type": "system", "subtype": "compact_boundary", "timestamp": iso(m)} for m in compactions]
        (tmp_path / name).write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
        return str(tmp_path / name), ru._parse

    def pi(name, role, calls, compactions):
        rows = [{"type": "session_info", "name": role}]
        rows += [{"type": "message", "timestamp": iso(m), "message": {"role": "assistant", "model": model,
                  "usage": {"input": 1}}} for m, model in calls]
        rows += [{"type": "compaction", "timestamp": iso(m)} for m in compactions]
        (tmp_path / name).write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
        return str(tmp_path / name), ru._parse_pi

    files = [claude("a.jsonl", "ex-builder", [(0, "model-a"), (30, "model-a"), (60, "model-a")], [20, 40]),
             claude("b.jsonl", "ex-builder", [(100, "model-b"), (160, "model-b")], [120]),
             pi("c.jsonl", "ex-verifier", [(0, "model-p"), (50, "model-q"), (90, "model-q")], [40]),
             claude("d.jsonl", "ex-architect-2", [(0, "model-a"), (60, "model-a")], [10]),
             claude("e.jsonl", "ex-operator", [(0, "model-a"), (60, "model-a")], []),
             claude("f.jsonl", "ex-operator", [(30, "model-b"), (90, "model-b")], []),
             claude("g.jsonl", "ex-ui-steward", [(30, "model-z")], [0])]
    monkeypatch.setattr(ru, "_sessions", lambda: files)
    monkeypatch.setitem(sys.modules, "role_usage", ru)
    epoch = lambda minutes: (t0 + timedelta(minutes=minutes)).timestamp()
    assert ru.at_moment("ex-builder", epoch(50)) == {"model": "model-a", "compactions": 2, "session": "a.jsonl"}
    assert ru.at_moment("ex-builder", epoch(130)) == {"model": "model-b", "compactions": 1, "session": "b.jsonl"}
    assert ru.at_moment("ex-verifier", epoch(60)) == {"model": "model-q", "compactions": 1, "session": "c.jsonl"}
    assert ru.at_moment("ex-verifier", epoch(30)) == {"model": "model-p", "compactions": 0, "session": "c.jsonl"}, \
        "the model then, not the session's last; the compactions before it alone"
    assert ru.at_moment("ex-ui-steward", epoch(10)) == {"model": "model-z", "compactions": 1, "session": "g.jsonl"}, \
        "a moment before the first call: the first call's model"
    assert ru.at_moment("ex-architect", epoch(30))["session"] == "d.jsonl", "a second session's is its role's"
    assert ru.at_moment("ex-architect-2", epoch(30))["session"] == "d.jsonl"
    assert ru.at_moment("ex-builder", epoch(80)) == {"model": "model unknown", "compactions": None,
                                                     "session": "session unknown"}
    assert ru.at_moment("ex-operator", epoch(45)) == {"model": "ambiguous", "compactions": None,
                                                      "session": "ambiguous"}
    # the day sums unchanged by the timeline: the same (role, days) unpacked
    role, days = ru._parse(files[0][0])
    assert role == "ex-builder" and days[ru._day(iso(0))]["compactions"] == 2
    # the report: a miss written in b's time about a moment in a, reported with a's model and compactions
    t = lambda minutes: (t0 + timedelta(minutes=minutes)).astimezone().isoformat(timespec="seconds")
    events = [{"type": "miss", "ts": t(150), "at": t(50), "role": "ex-builder", "rule": "R5", "by": "ex-verifier",
               "writer": "ex-verifier", "text": "a placeholder escape"},
              {"type": "miss", "ts": t(150), "at": t(140), "role": "ex-builder", "rule": "none", "by": "self",
               "writer": "ex-builder", "text": "a placeholder slip"},
              {"type": "miss", "ts": t(150), "at": t(80), "role": "ex-builder", "rule": "none", "by": "self",
               "writer": "ex-builder", "text": "between sessions"},
              {"type": "miss", "ts": t(150), "at": t(-8 * 24 * 60), "role": "ex-builder", "rule": "R7", "by": "self",
               "writer": "ex-builder", "text": "older than the days asked"}]
    out = bd.miss_report(7, events, now=t0 + timedelta(minutes=200))
    assert out[0] == ("3 misses in the last 7 days; 2 self-reported (a role's own catch: a session that misses more "
                      "may notice less)")
    assert out[1:5] == ["by rule: none 2, R5 1", "by role: ex-builder 3",
                        "by model: model unknown 1, model-a 1, model-b 1", "by catcher: self 2, ex-verifier 1"]
    assert "missed R5 (caught by ex-verifier): model-a, 2 compactions before it - a placeholder escape" in out[5]
    assert "(caught by self, self-reported): model unknown, session unknown - between sessions" in out[6]
    assert "missed none (caught by self, self-reported): model-b, 1 compactions before it" in out[7]
    assert bd.miss_report(7, [], now=t0) == ["no miss row in the last 7 days"]
    one = bd.miss_report(7, events[:1], now=t0 + timedelta(minutes=200))[0]
    assert one.startswith("1 miss in the last 7 days; 0 "), f"one miss, not '1 misses' (the verifier's NIT 1): {one}"


def test_each_prompt_and_at_most_one_tool_call_in_ten_minutes_is_told_the_time(tmp_path, monkeypatch):
    """Message #68 (the reviewer: "guards are meant to be backstops, not primary gates"), Board #32 A;
    notes/PLAN-TIME-AND-CORNERS.md, item 2: a session has no clock, so the hook hands it one - at each prompt, and after
    a tool call when ten minutes have passed since the session's last line. Run as the hook, with the budget notice
    beside it in one additionalContext. Placeholder board."""
    import subprocess
    import time as _time
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    env = dict(os.environ, MISHMERET_BOARD_DIR=str(tmp_path / "board"))

    def said(event, sid="s1", **more):
        out = subprocess.run([sys.executable, os.path.join(PKG, "board_hook.py")], env=env, text=True, capture_output=True,
                             input=json.dumps(dict(hook_event_name=event, session_id=sid, **more)))
        assert out.returncode == 0, out.stderr
        return json.loads(out.stdout)["hookSpecificOutput"]["additionalContext"] if out.stdout.strip() else None
    now = _time.strftime("%Y-%m-%d %H:", _time.localtime())
    assert (said("UserPromptSubmit") or "").startswith("Now: " + now[:11])
    assert (said("UserPromptSubmit") or "").startswith("Now: "), "every prompt"
    first = said("PostToolUse", tool_name="Bash")
    assert first and first.startswith("Now: "), first
    assert said("PostToolUse", tool_name="Bash") is None, "not again within ten minutes"
    assert said("PostToolUse", sid="s2", tool_name="Bash"), "another session's own ten minutes"
    import importlib.util
    spec = importlib.util.spec_from_file_location("board_hook", os.path.join(PKG, "board_hook.py"))
    bh = importlib.util.module_from_spec(spec)
    monkeypatch.syspath_prepend(PKG)
    spec.loader.exec_module(bh)
    rec = bh.board.session_record("s1")
    assert bh.now_line("s1", "PostToolUse", rec, now=rec["now_said"] + bh.NOW_EVERY - 1) is None
    assert bh.now_line("s1", "PostToolUse", rec, now=rec["now_said"] + bh.NOW_EVERY), "ten minutes on, again"
    bh.board.record_usage({"five_hour": {"used_percentage": 90, "resets_at": int(_time.time()) + 3600}})
    both = said("UserPromptSubmit", sid="s3")
    assert both.startswith("Now: ") and "5-hour window is at 90%" in both.split("\n", 1)[1], both


def test_send_done_wait_and_corner_show_an_old_corner_to_its_role(tmp_path, monkeypatch, capsys):
    """Message #70; notes/PLAN-TIME-AND-CORNERS.md, item 5: at a message sent or marked done, and at a wait's end, a
    corner older than CORNER_STALE is shown to its role with its age; `corner --since` (land.py's) the same against a
    moment. A newer corner, or another role's, says nothing; nothing is written. Placeholder board."""
    import time as _time
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.delenv("CLAUDE_CODE_AGENT", raising=False)
    monkeypatch.delenv("MISHMERET_ROLE", raising=False)
    import importlib.util
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board", os.path.join(PKG, "board.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    a, b = bd.ROLES[0], bd.ROLES[1]
    assert bd.corner_reminder(a).startswith("your corner is not set - set it: python3 ") and "''" not in \
        bd.corner_reminder(a), "#126: never set, no empty line quoted"
    bd.set_status(a, now="placeholder work")
    assert bd.corner_reminder(a) is None, "a fresh corner says nothing"
    assert bd.corner_reminder(a, since=_time.time() + 1).startswith("your corner (0.0 h old): 'placeholder work'")
    old = bd._now()
    monkeypatch.setattr(bd, "_now", lambda: "2020-01-01T00:00:00+00:00")
    bd.set_status(a, now="placeholder old work")
    monkeypatch.setattr(bd, "_now", lambda: old)
    rows = len(bd.read_events())
    capsys.readouterr()
    assert bd.main(["send", "--role", a, "--to", b, "--text", "placeholder"]) == 0
    sent = capsys.readouterr().out
    assert "your corner (" in sent and "'placeholder old work'" in sent, sent
    msg = [e for e in bd.read_events() if e.get("type") == "message"][-1]["msg"]
    assert bd.main(["done", str(msg), "--role", b]) == 0
    assert "your corner is not set" in capsys.readouterr().out, "the marking role's own corner"
    assert bd.main(["corner", "--role", a, "--since", "0"]) == 0 and capsys.readouterr().out == "", "set after 0"
    assert bd.main(["corner", "--role", a]) == 0 and "'placeholder old work'" in capsys.readouterr().out
    it = bd.ask(a, "placeholder", "", "question", [], None, [], [])
    monkeypatch.setenv("CLAUDE_CODE_AGENT", a)
    assert bd.main(["wait", str(it["id"]), "--timeout", "0.01"]) == 1
    assert "'placeholder old work'" in capsys.readouterr().out, "at a wait's end, the session's own role"
    monkeypatch.setattr(bd.time, "sleep", lambda s: pytest.fail("it waits on past its limit"))
    for thing, rc in ((str(tmp_path), 0), (str(tmp_path / "none"), 1)):       # a wait on another thing than an item
        assert bd.main(["wait", "--file", thing, "--timeout", "0.000001"]) == rc
        assert "'placeholder old work'" in capsys.readouterr().out, thing
    assert len([e for e in bd.read_events() if e.get("type") == "status"]) == 2 and len(bd.read_events()) > rows


def test_a_message_is_shown_by_its_number_and_main_by_its_holder(tmp_path, monkeypatch, capsys):
    """notes/PLAN-BOARD-READS.md, 1, 2 and 4: a message done and one not, another project's with its words; a missing
    number refused; main held, its session gone, and free. Placeholders on a scratch Board."""
    bd = _scratch_board(tmp_path, monkeypatch)
    a, b = bd.ROLES[0], bd.ROLES[1]
    bd.send(a, b, "placeholder one")
    bd.done(1, b)
    bd._append(lambda events: {"type": "message", "msg": 2, "ts": bd._now(), "role": "Other/ex", "to": b,
                               "text": "placeholder two", "project": "Other"})
    rows = len(bd.read_events())
    assert bd.main(["show", "1", "2"]) == 0
    one, two = capsys.readouterr().out.split("message #2 ")
    assert f"to {b}, done 20" in one and one.endswith(":\nplaceholder one\n\n") and bd.FROM_ANOTHER not in one
    assert f"to {b}, not done:\nplaceholder two\n" in two and bd.FROM_ANOTHER in two
    assert bd.main(["show", "3"]) == 2 and "no message #3" in capsys.readouterr().err
    assert bd.main(["held"]) == 0 and capsys.readouterr().out == "main is free\n"
    assert len(bd.read_events()) == rows, "reads write nothing"
    bd.hold(a, "a placeholder landing", ("aaaaaaaa-1111", 1, "another start"))
    assert bd.main(["held"]) == 1
    said = capsys.readouterr().out
    assert said.startswith(f"main is held by {a} since "), said
    assert "(board.py wait --main); its session's process is gone" in said, said


@pytest.mark.parametrize("case", ["main", "file", "text", "port", "pid", "words"])
def test_a_wait_ends_when_its_one_thing_is_so_or_at_its_limit(tmp_path, monkeypatch, capsys, case):
    """notes/PLAN-BOARD-READS.md, 3: each wait, not so at first, ends at its limit with 1; made so while it waits, with
    0. A process named by words: another waiter's line, which holds them too, is not one."""
    import socket
    import subprocess
    bd = _scratch_board(tmp_path, monkeypatch)
    monkeypatch.delenv("CLAUDE_CODE_AGENT", raising=False)
    monkeypatch.delenv("MISHMERET_ROLE", raising=False)
    f, role, words = tmp_path / "out.txt", bd.ROLES[0], f"placeholder-{os.getpid()}-{case}"
    run = lambda *more: subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)", words, *more])
    door, procs = socket.socket(), [run(), run("--gone")] if case in ("pid", "words") else []
    with socket.socket() as free:                    # a port with nothing on it: refused at once
        free.bind(("127.0.0.1", 0))
        at = free.getsockname()
    if case == "main":
        bd.hold(role, "a placeholder landing")
    if case == "text":
        f.write_text("placeholder: begun\n", encoding="utf-8")
    ask, make_so = {
        "main": (["--main"], lambda: bd.release(role)),
        "file": (["--file", str(f)], lambda: f.write_text("")),
        "text": (["--text", str(f), "^rc [0-9]"], lambda: f.write_text("placeholder: begun\nrc 0\n")),
        "port": (["--port", str(at[1])], lambda: (door.bind(at), door.listen())),
        "pid": (["--gone", str(procs[0].pid) if procs else ""], lambda: (procs[0].kill(), procs[0].wait())),
        "words": (["--gone", words], lambda: (procs[0].kill(), procs[0].wait()))}[case]
    looks = []

    def sleep(seconds):
        looks.append(seconds)
        assert len(looks) < 3, "it waits on, though it is so"
        if len(looks) == 2:
            make_so()
    try:
        monkeypatch.setattr(bd.time, "sleep", sleep)
        assert bd.main(["wait", *ask, "--timeout", "0.000001"]) == 1 and not looks
        assert " s, still waiting till " in capsys.readouterr().out      # not "main is free", read as so (#2510)
        assert bd.main(["wait", *ask]) == 0 and looks == [5, 5]
        assert "NOT YET" not in capsys.readouterr().out
    finally:
        door.close()
        for p in procs:
            p.kill()
            p.wait()


def test_a_wait_takes_one_thing_and_says_what_it_cannot_ask(tmp_path, monkeypatch, capsys):
    """notes/PLAN-BOARD-READS.md, 3: none or two things are refused; a file not there yet is waited for; words that are
    no regular expression, a port the session's fence closes and a `ps` that fails are said, never waited on."""
    import socket
    bd = _scratch_board(tmp_path, monkeypatch)
    monkeypatch.setattr(bd.time, "sleep", lambda s: pytest.fail("it waits on what it cannot ask"))
    for wrong in([], ["1", "--main"], ["--main", "--file", "x"]):
        with pytest.raises(SystemExit):
            bd.main(["wait", *wrong])
    assert bd.main(["wait", "--text", str(tmp_path / "none"), "x", "--timeout", "0.000001"]) == 1
    assert bd.main(["wait", "--text", str(tmp_path / "none"), "("]) == 2

    def closed(*a, **k):
        raise PermissionError(1, "Operation not permitted")
    monkeypatch.setattr(socket, "create_connection", closed)
    assert bd.main(["wait", "--port", "1"]) == 2 and "may not reach port 1" in capsys.readouterr().err
    with monkeypatch.context() as m:                 # a pid used again by a process started later is another process
        seen = iter([{("7", "then")}, {("7", "now")}])
        m.setattr(bd, "_running", lambda what: next(seen))
        assert bd.main(["wait", "--gone", "7"]) == 0
    ps = tmp_path / "ps"
    ps.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
    ps.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path))
    assert bd.main(["wait", "--gone", "1"]) == 2 and "ps cannot say" in capsys.readouterr().err


def test_a_corner_older_than_two_hours_reads_as_old_on_the_page(tmp_path, monkeypatch):
    """Message #70; notes/PLAN-TIME-AND-CORNERS.md, item 6: a corner's age stands beside its line, in amber when over
    two hours - a running role's corner, set long ago, is marked; one set now is not. The real page from a scratch
    Board, headless; skipped without Playwright. Item 11 on the same page: a finished role's corner links its session's
    whole closing message (/history/<role>/<session>); the Finished sessions list each row's. #117: only a session
    whose history has its section (s-8 has none: no link); every link in --accent, visited too, underlined on hover
    alone; two history links open one named window, its title the second's."""
    sync_api = pytest.importorskip("playwright.sync_api")
    import importlib.util
    import threading
    from conftest import write_project
    monkeypatch.setenv("MISHMERET_CONFIG", write_project(tmp_path))
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(tmp_path))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    old, new, done = "ex-builder", "ex-verifier", "ex-operator"
    now = bs.board._now
    monkeypatch.setattr(bs.board, "_now", lambda: "2020-01-01T00:00:00+00:00")
    bs.board.set_status(old, now="placeholder old work")
    monkeypatch.setattr(bs.board, "_now", now)
    bs.board.set_status(new, now="placeholder new work")
    bs.board.landed(done, "- placeholder work done earlier", "s-8")      # before the history: no section
    bs.board.landed(done, "- placeholder work done", "s-9")
    bs.finish_hook.keep(done, "s-9", "- placeholder work done\nThe session is ready to clear.")
    bs.board.landed("ex-architect", "- placeholder design done", "s-7")
    bs.finish_hook.keep("ex-architect", "s-7", "- placeholder design done\nThe session is ready to clear.")
    monkeypatch.setattr(bs.LIVE, "get", lambda: {r: {"status": "busy", "last_prompt": None, "session_id": None}
                                                 for r in (old, new)})
    server = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_api.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/", timeout=PAGE_LOAD_MS)
            page.locator(".corner .age").first.wait_for()
            assert not errors, errors
            ages = page.evaluate("""() => Object.fromEntries([...document.querySelectorAll('.corner')].map(c =>
                [c.querySelector('.rname').textContent, c.querySelector('.age').className]))""")
            links = page.evaluate("[...document.querySelectorAll('.corner a.hist')].map(a => a.getAttribute('href'))")
            page.click("#landtoggle")
            listed = page.evaluate("[...document.querySelectorAll('#qlist a.hist')].map(a => a.getAttribute('href'))")
            look = page.evaluate("""() => { const a = document.querySelector('#qlist a.hist'), s = getComputedStyle(a);
                return [s.color, s.textDecorationLine, a.target, a.rel]; }""")
            page.hover("#qlist a.hist")
            hovered = page.evaluate("getComputedStyle(document.querySelector('#qlist a.hist')).textDecorationLine")
            for n, href in enumerate(sorted(listed)):
                if n == 0:
                    with page.context.expect_page() as opened:
                        page.click(f'#qlist a.hist[href="{href}"]')
                    win = opened.value
                else:
                    page.click(f'#qlist a.hist[href="{href}"]')
                win.wait_for_load_state()
                win.wait_for_function(f"location.pathname === {json.dumps(href)}")
            windows, title = len(page.context.pages), win.title()
            browser.close()
    finally:
        server.shutdown()
    assert ages[old] == "age old" and ages[new] == "age", ages
    assert sorted(links) == ["/history/ex-architect/s-7", f"/history/{done}/s-9"], links
    assert sorted(listed) == ["/history/ex-architect/s-7", f"/history/{done}/s-9"], "s-8 has no section: no link"
    assert look == ["rgb(11, 87, 208)", "none", "example-history", ""], look      # --accent #0b57d0, the light theme
    assert hovered == "underline"
    assert windows == 2 and title.startswith(f"Example history - {done}, session of "), (windows, title)


def test_a_prompt_of_its_session_or_a_start_in_its_pane_takes_the_panes_close_away(tmp_path):
    """notes/PLAN-SECOND-CLOSE.md, item 3 (mishmeret-architect's condition 1): board_hook.py removes the pane's close
    file at UserPromptSubmit when the file names that session, and at SessionStart in that pane; another session's
    prompt, another pane's file, a subagent's event: left as they were."""
    import subprocess
    from conftest import write_project
    config = write_project(tmp_path / "proj")
    closing = tmp_path / "proj" / "scratch" / "state" / "closing"

    def hook(pane, **data):
        env = dict(os.environ, MISHMERET_CONFIG=config, MISHMERET_BOARD_DIR=str(tmp_path / "board"), TMUX_PANE=pane)
        env.pop("WEZTERM_PANE", None)
        out = subprocess.run([sys.executable, os.path.join(PKG, "board_hook.py")], env=env, capture_output=True,
                             text=True, input=json.dumps(data))
        assert out.returncode == 0, out

    def pending():
        return sorted(os.listdir(closing))

    closing.mkdir(parents=True)
    for pane, sid in (("%3", "s-1"), ("%4", "s-9")):
        (closing / pane).write_text(f"{sid} {'a' * 32}\n", encoding="utf-8")
    hook("%3", hook_event_name="UserPromptSubmit", session_id="s-2", prompt="another session's words")
    hook("%3", hook_event_name="SessionStart", session_id="s-1", source="startup", agent_id="a1")
    assert pending() == ["%3", "%4"], "another session's prompt, a subagent's start: the close stands"
    hook("%3", hook_event_name="UserPromptSubmit", session_id="s-1", prompt="the watch (not the reviewer): message #7")
    assert pending() == ["%4"], "its own session's prompt"
    hook("%4", hook_event_name="SessionStart", session_id="s-5", source="clear")
    assert pending() == [], "a start in its pane"
    hook("%4", hook_event_name="SessionStart", session_id="s-5", source="startup")      # none pending: quiet
    assert pending() == []


def _brief(n, mark_at=None):
    """A placeholder brief of `n` lines of 66 characters, the owner's mark before line `mark_at` (1-based)."""
    import start_reading_report as srr
    lines = [f"{f'Line {i:05d}: a placeholder rule of the brief, kept short and plain':<63}\n" for i in range(1, n + 1)]
    if mark_at:
        lines.insert(mark_at - 1, srr.KEPT + "\n")
    return "".join(lines)


def test_a_compaction_hands_the_role_its_brief_back(tmp_path, monkeypatch):
    """notes/PLAN-BRIEF-HOOK.md (the reviewer's order, #1059; mishmeret-architect's conditions 1-3, 6-10): at
    SessionStart with source `compact`, board_hook.py hands a role's own session its brief, found by the config's
    glob - whole within the runner's cap; over Claude Code's, its owner's marked part, or its first whole lines, under
    a heading that says which lines and asks for the rest, the whole within the cap; under pi, whole at twice the
    largest brief on record. Nothing at startup, resume or clear, nor for a subagent or a name no role has; a line
    when no one brief is found. Placeholder briefs in a placeholder project."""
    import subprocess
    monkeypatch.syspath_prepend(PKG)
    import start_reading_report as srr
    from conftest import write_project
    proj = tmp_path / "proj"
    config = write_project(proj)
    roles = proj / ".claude" / "roles"
    roles.mkdir()
    cap = srr.BRIEF_CAPS["claude"]
    assert cap == 9_500 and srr.BRIEF_CAPS["pi"] is None
    (roles / "ex-builder.md").write_text(_brief(40), encoding="utf-8")                 # 2,640: whole
    (roles / "ex-operator.md").write_text(_brief(400, mark_at=31), encoding="utf-8")   # its mark after line 30
    (roles / "ex-verifier.md").write_text(_brief(400, mark_at=300), encoding="utf-8")  # a mark too late to fit
    (roles / "ex-demo-operator.md").write_text(_brief(3), encoding="utf-8")
    (roles / "ex-verifier-2.md").write_text("not ex-verifier's\n", encoding="utf-8")
    (roles / "ex-architect.md").write_text(_brief(900), encoding="utf-8")              # 59,400: over twice 28,934
    (roles / "ex-notes-ex-ui-steward.md").write_text(_brief(2), encoding="utf-8")      # a prefix before the role
    back = lambda role, runner=None: srr.handed_back(role, runner, repo=str(proj))
    whole = back("ex-builder")
    assert whole == "Your brief, .claude/roles/ex-builder.md, handed back whole after the compaction:\n\n" + _brief(40)
    marked = back("ex-operator")
    assert marked.startswith("Your brief's first part, .claude/roles/ex-operator.md, lines 1-30 of 401, handed back "
                             "after the compaction; read the rest of it now, from line 31:\n\n"), marked[:200]
    assert marked.endswith(_brief(30)) and srr.KEPT not in marked
    first = back("ex-verifier")                         # no fitting mark: its first whole lines, the whole within cap
    n = int(first.split("lines 1-")[1].split(" ")[0])
    assert len(first) <= cap < len(first) + 66 and first.endswith(_brief(n)) and "not ex-verifier's" not in first
    assert "whole" not in first.split("\n")[0] and "of 401" in first
    assert back("ex-demo-operator").endswith(_brief(3)) and back("ex-ui-steward").endswith(_brief(2))
    assert back("ex-architect", "pi 1.10.0") == ("Your brief, .claude/roles/ex-architect.md, handed back whole after "
                                                 "the compaction:\n\n" + _brief(900))
    assert back("ex-architect").startswith("Your brief's first part")      # Claude Code's cap holds for the same
    assert back("ex-nobody") == f"No brief handed back after the compaction: {srr.BRIEFS} names no one file for ex-nobody."
    (roles / "ex-x-ex-builder.md").write_text("a second\n", encoding="utf-8")
    assert back("ex-builder").startswith("No brief handed back")                         # two: none
    (roles / "ex-x-ex-builder.md").unlink()
    # board_hook.py, as Claude Code runs it: only at source compact, a role's own session
    env = dict(os.environ, MISHMERET_CONFIG=config, MISHMERET_BOARD_DIR=str(tmp_path / "board"))

    def hook(**data):
        out = subprocess.run([sys.executable, os.path.join(PKG, "board_hook.py")], env=env, cwd=str(proj),
                             capture_output=True, text=True, input=json.dumps(dict(hook_event_name="SessionStart",
                                                                                   session_id="s1", **data)))
        assert out.returncode == 0, out
        return json.loads(out.stdout)["hookSpecificOutput"]["additionalContext"] if out.stdout else None
    assert hook(source="compact", agent_type="ex-builder") == whole
    assert hook(source="compact", agent_type="ex-architect", runner="pi 1.10.0").endswith(_brief(900))
    for quiet in (dict(source="startup", agent_type="ex-builder"), dict(source="resume", agent_type="ex-builder"),
                  dict(source="clear", agent_type="ex-builder"), dict(source="compact", agent_type="Explore"),
                  dict(source="compact", agent_type="ex-builder", agent_id="a1"), dict(source="compact")):
        assert hook(**quiet) is None, quiet
    (roles / "ex-builder.md").write_bytes(b"\xff\xfe not text\n")             # a fault is said, never silent
    assert hook(source="compact", agent_type="ex-builder").startswith(
        "No brief handed back after the compaction (UnicodeDecodeError: "), "a fault"


def test_the_shared_core_and_the_brief_come_back_by_their_own_entries_with_no_board_part(tmp_path, monkeypatch):
    """notes/PLAN-BRIEF-CORE.md item 2 (mishmeret-architect's conditions 1, 4, 6, 7): `--core` hands a role's own
    session the shared core and each of its kinds' sections at a compaction - a role of two kinds both (Norm's
    operator is its verifier), a role of none the core alone - each under its own heading, fitted within the runner's
    cap, a section that cannot fit named to be read; no core at the pin, said. `--brief` hands back the brief alone.
    The core on a config with its four parts; both entries run in a project with no Board part (board.py is never
    imported), where `--core` says the project has no core (notes/PLAN-CORE-GATE.md, condition 3), silent at startup,
    resume and clear (pi runs every SessionStart entry at each) and for a subagent. A scratch core for core_back; the
    hook run gets the gate's line whatever core this tree ships."""
    import subprocess
    monkeypatch.syspath_prepend(PKG)
    import start_reading_report as srr
    from conftest import project_config
    proj = tmp_path / "proj"
    (proj / ".claude" / "roles").mkdir(parents=True)
    cfg = project_config(proj)
    for k in ("board_dir", "board_port", "page_order", "budget"):        # no Board part
        cfg.pop(k)
    cfg["land"]["verifier"] = "ex-operator"
    path = proj / ".claude" / "mishmeret.json"
    path.write_text(json.dumps(cfg), encoding="utf-8")
    monkeypatch.setenv("MISHMERET_CONFIG", str(path))
    core = tmp_path / "briefs"
    core.mkdir()
    (core / "core.md").write_text(_brief(20), encoding="utf-8")
    (core / "operator.md").write_text("an operator's rule\n", encoding="utf-8")
    (core / "verifier.md").write_text("a verifier's rule\n", encoding="utf-8")
    whole = lambda what, name, text: (f"{what}, .claude/briefs/{name}, handed back whole after the compaction:\n\n"
                                      + text)
    # the core's own assertions on a config with its four parts (notes/PLAN-CORE-GATE.md, condition 3): with no Board
    # part it is not handed back - the hook's runs below keep that config, and say so
    full = proj / ".claude" / "mishmeret-full.json"
    full.write_text(json.dumps(dict(project_config(proj), land=cfg["land"])), encoding="utf-8")
    monkeypatch.setenv("MISHMERET_CONFIG", str(full))
    assert srr.core_back("ex-operator", None, str(core)) == (whole("The shared core", "core.md", _brief(20))
                                                             + whole("Your operator section", "operator.md",
                                                                     "an operator's rule\n")
                                                             + whole("Your verifier section", "verifier.md",
                                                                     "a verifier's rule\n"))
    assert srr.core_back("ex-ui-steward", None, str(core)) == whole("The shared core", "core.md", _brief(20))
    (core / "verifier.md").unlink()                    # a kind the pin ships no section for: said, never a fault line
    assert srr.core_back("ex-operator", None, str(core)) == (whole("The shared core", "core.md", _brief(20))
                                                             + whole("Your operator section", "operator.md",
                                                                     "an operator's rule\n")
                                                             + "Your verifier section: none at this pin "
                                                               "(mishmeret/briefs/verifier.md).\n")
    # the last part fills the cap to its last character, or passes it by one (#2551: a line's room was kept for naming it)
    rest = srr.BRIEF_CAPS["claude"] - len(srr.core_back("ex-ui-steward", None, str(core))
                                          + whole("Your operator section", "operator.md", "an operator's rule\n")
                                          + whole("Your verifier section", "verifier.md", ""))
    for size, fits in ((rest, True), (rest + 1, False)):
        (core / "verifier.md").write_text("v" * size, encoding="utf-8")
        back = srr.core_back("ex-operator", None, str(core))
        assert back.endswith("v" * size) == fits and len(back) <= srr.BRIEF_CAPS["claude"], back[-200:]
    (core / "verifier.md").write_text("a verifier's rule\n", encoding="utf-8")
    (core / "core.md").write_text(_brief(200), encoding="utf-8")       # 13,200: over Claude Code's cap
    cut = srr.core_back("ex-operator", None, str(core))
    assert len(cut) <= srr.BRIEF_CAPS["claude"] and cut.startswith("The shared core's first part"), cut[:120]
    assert cut.endswith(whole("Your verifier section", "verifier.md", "a verifier's rule\n")), cut[-300:]  # room kept
    for name in ("operator.md", "verifier.md"):                        # sections too big to fit after the core: named
        (core / name).write_text(_brief(200), encoding="utf-8")
    cut = srr.core_back("ex-operator", None, str(core))
    assert len(cut) <= srr.BRIEF_CAPS["claude"] and cut.endswith(
        "Your verifier section, .claude/briefs/verifier.md, did not fit in what is handed back after the compaction: "
        "read it now.\n"), cut[-300:]
    assert ".claude/briefs/operator.md" in cut
    assert srr.core_back("ex-operator", "pi 1.10.0", str(core)).startswith(whole("The shared core", "core.md",
                                                                                 _brief(200)))
    assert srr.core_back("ex-operator", None, str(tmp_path / "none")) == ("No shared core at this pin "
                                                                          "(mishmeret/briefs/core.md): nothing more "
                                                                          "to read.")
    monkeypatch.setenv("MISHMERET_CONFIG", str(path))                  # the project with no Board part again
    (proj / ".claude" / "roles" / "ex-builder.md").write_text(_brief(3), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k != "MISHMERET_BOARD_DIR"}

    def hook(mode, **data):
        out = subprocess.run([sys.executable, os.path.join(PKG, "board_hook.py"), mode], env=env, cwd=str(proj),
                             capture_output=True, text=True, input=json.dumps(dict(hook_event_name="SessionStart",
                                                                                   session_id="s1", **data)))
        assert out.returncode == 0 and out.stderr == "", out
        return json.loads(out.stdout)["hookSpecificOutput"]["additionalContext"] if out.stdout else None
    assert hook("--brief", source="compact", agent_type="ex-builder") == srr.handed_back("ex-builder", None,
                                                                                         repo=str(proj))
    assert hook("--core", source="compact", agent_type="ex-builder") == (     # no Board part: no core, said
        "No shared core for this project: its config lacks the board part the core needs (config.CORE_PARTS) - "
        "nothing more to read.")
    for mode in ("--core", "--brief"):
        for quiet in (dict(source="startup", agent_type="ex-builder"), dict(source="resume", agent_type="ex-builder"),
                      dict(source="clear", agent_type="ex-builder"), dict(source="compact", agent_type="Explore"),
                      dict(source="compact", agent_type="ex-builder", agent_id="a1")):
            assert hook(mode, **quiet) is None, (mode, quiet)
    plain = subprocess.run([sys.executable, os.path.join(PKG, "board_hook.py")], env=env, cwd=str(proj), text=True,
                           capture_output=True, input=json.dumps(dict(hook_event_name="SessionStart", source="compact",
                                                                      agent_type="ex-builder", session_id="s1")))
    assert plain.returncode != 0, "the plain entry still needs the Board part: the reason --brief exists"


def test_the_board_and_a_sessions_history_page_are_titled_by_the_projects_nickname(tmp_path, monkeypatch):
    """notes/PLAN-WINDOW-TITLE.md item 3 (the reviewer, 2026-12-17: "use Norm everywhere except the outer top title"):
    the Board page's title and a finished session's history page's title read the config's `nickname`, else the
    project's name; the history tab's target, an identity, keeps the project's."""
    import importlib.util
    from conftest import write_project
    monkeypatch.syspath_prepend(PKG)
    for over, shown in (({}, "Example"), ({"project": "example-long-project-name", "nickname": "Ex"}, "Ex")):
        monkeypatch.setenv("MISHMERET_CONFIG", write_project(tmp_path / shown, **over))
        spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
        bs = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bs)
        page, mock = bs.PAGE, bs.MOCKUPS                        # rendered from the config at the server's load
        assert f"<title>{shown} Board</title>" in page and f"{shown} Board" in mock, shown
        target = "example-history" if shown == "Example" else "example-long-project-name-history"
        assert f'target="{target}"' in page, shown
        assert f"<title>{shown} history - ex-builder</title>" in bs.history_page("ex-builder", "placeholder"), shown


def test_the_facts_are_each_projects_pins_heads_and_board_pid_read_now(tmp_path, monkeypatch, capsys):
    """Rule reach 2 (notes/PLAN-LIVE-FACTS.md): `board.py facts` reads what a state file must not hold - each tree's
    pin, main, origin/main, the Board's pid. Placeholder trees beside a placeholder checkout: Mishmeret's own row first
    (its `.pins/` worktree left out), a project found by its config (its worktree's other pin listed; its name, Board
    and origin/main from its main clone, not the worktree the folder order meets first), a project whose Board is not
    running, and a tree pinning nothing, a broken config and a config outside git, each left out."""
    import importlib.util
    import subprocess
    spec = importlib.util.spec_from_file_location("board", os.path.join(PKG, "board.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    work = tmp_path / "work"

    def repo(name, rel, cfg):
        tree = work / name
        (tree / os.path.dirname(rel)).mkdir(parents=True)
        (tree / rel).write_text(json.dumps(cfg), encoding="utf-8")
        g = lambda *a: subprocess.run(["git", "-C", str(tree), *a], check=True, capture_output=True, text=True)
        g("init", "-q", "-b", "main")
        g("add", rel)
        g("-c", "user.name=ex", "-c", "user.email=ex@example.org", "commit", "-qm", "x")
        return tree, g

    mine, g = repo("mish", ".claude/mishmeret.json", {"project": "Mish", "mishmeret_commit": "a" * 40})
    (mine / "mishmeret").mkdir()
    g("worktree", "add", "-q", "--detach", str(mine / ".pins" / ("a" * 40)))
    g("worktree", "add", "-q", "-b", "b1", str(work / "mish-builder"))
    proj, g = repo("proj", ".mishmeret/config.json",
                   {"project": "Proj", "nickname": "P", "mishmeret_commit": "b" * 40, "board_port": 8462})
    g("update-ref", "refs/remotes/origin/main", "HEAD")
    g("worktree", "add", "-q", "-b", "ui", str(work / "proj-ui"))      # "proj-ui/" sorts before "proj/"
    (work / "proj-ui" / ".mishmeret" / "config.json").write_text(json.dumps(
        {"project": "Wrong", "mishmeret_commit": "c" * 40, "board_port": 9999}), encoding="utf-8")
    idle, g = repo("idle", ".mishmeret/config.json",
                   {"project": "Idle", "mishmeret_commit": "d" * 40, "board_port": 8463})
    g("worktree", "add", "-q", "-b", "x", str(work / "idle-x"))
    (work / "idle-x" / ".mishmeret" / "config.json").unlink()          # a worktree that pins nothing
    clone, _ = repo("mish-clone", ".claude/mishmeret.json", {"project": "Mish", "mishmeret_commit": "f" * 40})
    (clone / "mishmeret").mkdir()                                       # another clone of Mishmeret: not a project
    repo("plain", "README", {})
    repo("broken", ".mishmeret/config.json", {})
    (work / "broken" / ".mishmeret" / "config.json").write_text("{not json", encoding="utf-8")
    (work / "loose" / ".mishmeret").mkdir(parents=True)
    (work / "loose" / ".mishmeret" / "config.json").write_text(json.dumps({"mishmeret_commit": "e" * 40}),
                                                               encoding="utf-8")
    stubs = tmp_path / "bin"
    stubs.mkdir()
    (stubs / "lsof").write_text('#!/bin/sh\ncase "$*" in *"-iTCP:8462 -sTCP:LISTEN "*) echo 4242 ;; esac\n',
                                encoding="utf-8")
    (stubs / "lsof").chmod(0o755)
    with_stub = str(stubs) + os.pathsep + os.environ["PATH"]
    monkeypatch.setenv("PATH", with_stub)

    rows = bd.facts(str(mine))
    head = lambda tree: subprocess.run(["git", "-C", str(tree), "rev-parse", "main"], capture_output=True,
                                       text=True).stdout.strip()[:7]
    assert [r["project"] for r in rows] == ["Mish", "Idle", "P"], rows
    m, idle, p = rows
    assert m["pins"] == {"a" * 7: [str(mine), str(work / "mish-builder")]}, "the .pins worktree left out"
    assert (m["main"], m["origin/main"], m["board_port"], m["board_pid"]) == (head(mine), None, None, None), m
    assert p["pins"] == {"b" * 7: [str(proj)], "c" * 7: [str(work / "proj-ui")]}, p
    assert (p["config"], p["board_port"], p["board_pid"]) == (str(proj / ".mishmeret" / "config.json"), 8462,
                                                              ["4242"]), p
    assert p["main"] == p["origin/main"] == head(proj) and p["shim"] is None and not p["unreadable"], p
    assert (idle["board_port"], idle["board_pid"], idle["pins"]) == (8463, [], {"d" * 7: [str(work / "idle")]}), idle
    text = "\n".join(bd.facts_report(rows))
    assert "  Board 8462: pid 4242" in text and "  Board 8463: not running" in text and "  no Board" in text, text
    assert f"  pin {'c' * 7}: 1 tree ({work / 'proj-ui'})" in text and "origin/main none (the last fetch's)" in text
    monkeypatch.setenv("PATH", str(tmp_path / "nothing"))        # no lsof (and no git): said, never a crash
    assert bd.board_pid(8462) is None
    home = os.path.expanduser("~")
    shown = bd.facts_report([dict(m, config=os.path.join(home, "x", "c.json"), board_port=8461, board_pid=None)])
    assert shown[0].startswith("Mish  ~/x/c.json; shim none"), shown
    assert shown[2] == "  Board 8461: pid unknown (lsof did not run)", shown
    monkeypatch.setenv("PATH", with_stub)
    # what its two lists close (notes/PLAN-FOREIGN-LOCAL.md, conditions 3 and 4): counted, never named
    said = lambda: [line for line in bd.facts_report(bd.facts(str(mine))) if "guard.foreign" in line]
    assert said() == ["  guard.foreign: 0 in the config, no local file"] * 3
    closes = lambda path, *trees: path.write_text(json.dumps({"guard": {"foreign": [str(t) for t in trees]}}))
    (proj / ".mishmeret" / "config.json").write_text(json.dumps(
        {"project": "Proj", "nickname": "P", "mishmeret_commit": "b" * 40,
         "guard": {"foreign": [str(mine), str(clone)]}}))
    closes(proj / ".mishmeret" / "config.local.json", work / "idle")
    closes(work / "idle-x" / ".mishmeret" / "config.local.json", mine)      # a worktree's own: not the file
    closes(mine / ".claude" / "mishmeret.local.json", clone, work / "not-there")
    assert said() == ["  guard.foreign: 0 in the config, 2 in the local file; 1 names no repository here",
                      "  guard.foreign: 0 in the config, no local file",
                      "  guard.foreign: 2 in the config, 1 in the local file"]
    closes(mine / ".claude" / "mishmeret.local.json", "not-there")
    broken = said()[0]
    assert "mishmeret.local.json: it holds" in broken and "not-there" not in broken, broken
    real = bd.config.main_clone
    monkeypatch.setattr(bd.config, "main_clone", lambda here: str(mine) if here == bd.HERE else real(here))
    assert bd.main(["facts", "--json"]) == 0 and [r["project"] for r in json.loads(capsys.readouterr().out)] == \
        ["Mish", "Idle", "P"], "the verb roots at the checkout this board.py belongs to"


@contextlib.contextmanager
def _questions_page(tmp_path, monkeypatch, titles):
    """(the Board, the real page on it, headless) with a question for each title, each with options A and B.
    Playwright is the gate's (README, Getting started): without it this fails, never skips."""
    from playwright import sync_api
    import threading
    bs = _on_call_project(tmp_path, monkeypatch)
    monkeypatch.setattr(bs.LIVE, "get", lambda: {})
    for t in titles:
        bs.board.ask("ex-builder", t, options=["A=First way", "B=Second way"])
    server = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_api.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1229, "height": 900})
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/", timeout=PAGE_LOAD_MS)
            page.locator("#item-1").wait_for()
            yield bs.board, page
            browser.close()
    finally:
        server.shutdown()


LIES = """([x, y]) => { const b = document.elementFromPoint(x, y).closest("#qlist button");
                        return b ? {...b.dataset} : null; }"""
HELD = "Not pressed: the page changed under the pointer. Move the pointer, then click."


def _point(page, selector, down=None):
    """The pointer on the button, `down` px under its top edge (over its bottom edge where negative), else its middle."""
    page.locator(selector).scroll_into_view_if_needed()
    box = page.locator(selector).bounding_box()
    spot = [box["x"] + 30, box["y"] + (box["height"] / 2 if down is None else down % box["height"])]
    page.mouse.move(*spot)
    assert page.evaluate("([[x, y], s]) => !!document.elementFromPoint(x, y).closest(s)", [spot, selector])
    return spot


def _press(page):
    """The button pressed where the pointer is, and what the page said to it."""
    page.evaluate("say('', 0, unpressed())")            # the last press's words, up for 4 s, are not this one's
    page.mouse.down()
    page.mouse.up()
    return page.locator("#unpressed").text_content()


def test_a_press_held_off_is_said_beside_the_pointer(tmp_path, monkeypatch):
    """Board #237 A (notes/PLAN-HELD-WORDS.md; the look girsa-ui-steward's): the words stood at the foot of the window,
    hundreds of px from the option that had taken no click. They stand 12 px right of the pointer and above it, inside
    the window where it is near the edge or narrow, in the ink color, as a status; they go at the move that lifts the
    hold and no smaller one, or by themselves. What a click opened is still said at the foot."""
    with _questions_page(tmp_path, monkeypatch, [f"Question {n}" for n in range(1, 8)]) as (bd, page):
        sign = page.locator("#unpressed")
        width = lambda: page.evaluate("innerWidth")

        def held_at(n, right=None):
            """Question n answered by its A, `right` px from the option's right edge, and the press after it held off
            there: the pointer's place, and the words' box."""
            x, y = _point(page, f'.opt[data-id="{n}"][data-key="A"]')
            if right:
                box = page.locator(f'.opt[data-id="{n}"][data-key="A"]').bounding_box()
                x = box["x"] + box["width"] - right
                page.mouse.move(x, y)
            _press(page)
            page.wait_for_function(f"!document.getElementById('item-{n}')")
            assert page.evaluate(LIES, [x, y]), "the fixture: a button came to the pointer"
            assert _press(page) == HELD
            return x, y, sign.bounding_box()
        near = lambda a, b: abs(a - b) < 1
        x, y, box = held_at(1)
        assert near(box["x"], x + 12) and near(box["y"] + box["height"], y - 6), (x, y, box)
        one_line = box["height"]
        assert sign.get_attribute("role") == "status" and page.locator("#opened").text_content() == ""
        ink = page.evaluate("""() => { const s = document.createElement("i"); s.style.color = "var(--ink)";
            document.body.append(s); const c = getComputedStyle(s).color; s.remove(); return c; }""")
        assert sign.evaluate("s => getComputedStyle(s).color") == ink
        assert page.evaluate("([x, y]) => document.elementFromPoint(x, y).id", [box["x"] + 9, box["y"] + 9]) != \
            "unpressed", "a click on the words is what lies under them"
        page.mouse.move(x + 8, y)
        assert sign.text_content() == HELD, "a hand's shift leaves the words"
        page.mouse.move(x + 20, y)
        assert sign.text_content() == "" and not sign.is_visible(), "the hold is lifted, and the words go with it"
        page.set_viewport_size({"width": 760, "height": 900})
        x, y, box = held_at(2, right=8)
        assert x + 12 + box["width"] > width(), "the fixture: no room for the words at the pointer's right"
        assert near(box["x"] + box["width"], width() - 4) and near(box["y"] + box["height"], y - 6), (x, y, box)
        page.set_viewport_size({"width": 400, "height": 900})
        x, y, box = held_at(3)
        assert box["x"] >= 4 and box["x"] + box["width"] <= width() and box["height"] > one_line * 1.5, box
        assert near(box["y"] + box["height"], y - 6), "words that wrap do not cover the pointer"
        page.evaluate("sayUnpressed({clientX: 57, clientY: 10})")
        assert sign.bounding_box()["y"] == 0, "no part above the window"
        page.wait_for_function("!unpressed().textContent", timeout=8000)      # by themselves
        page.evaluate("say('Opened a placeholder', 4000)")
        assert (page.locator("#opened").text_content(), sign.text_content()) == ("Opened a placeholder", "")
        page.evaluate("sayUnpressed({clientX: 57, clientY: 99})")       # a path opened next, the pointer hardly moved
        assert page.evaluate("openFile({dataset: {}}), unpressed().textContent") == "", "#3131: the words went on 4 s"


def test_a_second_click_a_little_beside_the_first_is_held_off_too(tmp_path, monkeypatch):
    """The verifier's #3110 on the double click (notes/PLAN-DOUBLE-CLICK.md): the hold was of the one button under the
    pointer's exact point, so a hand that shifted 8 px on to the option beside answered the next question, unsaid. It
    is of the whole list, until the pointer has moved more than 12 px over it from where the redraw found it: a small
    scroll lifts nothing, nor does a second redraw, nor one that scrolls a shortened list by itself; small steps that
    add up do, and so does a scroll. A window made smaller than the pointer's place stops no redraw."""
    ask = lambda bd, t: bd.ask("ex-builder", t, options=["A=First way", "B=Second way"])
    with _questions_page(tmp_path, monkeypatch, [f"Question {n}" for n in range(1, 8)]) as (bd, page):
        gone = lambda n: page.wait_for_function(f"!document.getElementById('item-{n}')")
        scroll = lambda by: page.evaluate("by => { document.getElementById('qlist').scrollTop += by; }", by)
        answers = lambda: {i: it["answer"]["answer"] for i, it in bd.items().items() if it["answer"]}
        x, y = _point(page, '.opt[data-id="1"][data-key="A"]', down=-2)
        _press(page)
        gone(1)
        page.mouse.move(x, y + 8)
        assert page.evaluate(LIES, [x, y + 8]) == {"id": "2", "key": "B"}, "the fixture: the shift is on the other letter"
        assert _press(page) == HELD, "a shift on to the button beside"
        ask(bd, "Question 8")
        page.evaluate("refresh(true)")
        assert page.locator("#item-8").count() == 1
        assert _press(page) == HELD, "a second redraw, which left the button in its place"
        page.mouse.move(x + 200, y + 8, steps=40)
        assert _press(page) == "", "small steps add up to a move"
        gone(2)
        x, y = _point(page, '.opt[data-id="3"][data-key="A"]')
        _press(page)
        gone(3)
        scroll(8)
        assert page.evaluate(LIES, [x, y]) and _press(page) == HELD, "a scroll as small as a hand's shift"
        scroll(32)
        assert page.evaluate(LIES, [x, y]) == {"id": "4", "key": "B"}, "the fixture: an option after the scroll"
        assert _press(page) == "", "the reviewer's own scroll is a move"
        gone(4)
        page.add_style_tag(content="#item-6 { position: relative; top: 4px; }")       # its words a little longer
        x, y = _point(page, '.opt[data-id="5"][data-key="A"]', down=2)
        _press(page)
        gone(5)
        assert page.evaluate(LIES, [x, y]) is None, "the fixture: the redraw left the pointer between two buttons"
        page.mouse.move(x, y + 4)
        assert page.evaluate(LIES, [x, y + 4]) == {"id": "6", "key": "A"}, "the fixture: the shift is on an option"
        assert _press(page) == HELD, "a shift from between two buttons on to one"
        assert answers() == {1: "A", 2: "B", 3: "A", 4: "B", 5: "A"}
        page.mouse.move(600, 880)
        page.set_viewport_size({"width": 1229, "height": 700})
        ask(bd, "Question 9")
        page.evaluate("refresh(true)")
        assert page.locator("#item-9").count() == 1, "the pointer's last place is outside the window: drawn all the same"


def test_a_list_that_scrolls_back_by_itself_lifts_no_hold(tmp_path, monkeypatch):
    """A question withdrawn between the two clicks leaves the list too short for its scroll, and the browser scrolls it
    back, 20 px here: the pointer did not move, so the next question's option, still under it, is still held off."""
    with _questions_page(tmp_path, monkeypatch, [f"Question {n}" for n in range(1, 5)]) as (bd, page):
        page.evaluate("""() => { const q = document.getElementById("qlist"), c = q.children;       // two cards fill it
            q.style.flex = "none"; q.style.height = c[2].offsetTop - c[0].offsetTop + "px"; q.scrollTop = 20; }""")
        top = lambda: page.evaluate("document.getElementById('qlist').scrollTop")
        spot = _point(page, '.opt[data-id="1"][data-key="A"]', down=-4)
        _press(page)
        page.wait_for_function("!document.getElementById('item-1')")
        assert top() == 20 and page.evaluate(LIES, spot) == {"id": "2", "key": "A"}, "the fixture: the option came"
        bd.withdraw(4, "placeholder")
        page.evaluate("refresh(true)")
        assert top() == 0 and page.evaluate(LIES, spot) == {"id": "2", "key": "A"}, "the fixture: scrolled, still there"
        assert _press(page) == HELD and not bd.items()[2]["answer"]


def test_a_button_that_comes_to_a_still_pointer_is_not_pressed(tmp_path, monkeypatch):
    """Board #232 A (the full audit's 4c-H1; notes/PLAN-DOUBLE-CLICK.md): an answer's redraw put the next question
    under the pointer, and the second half of a double click answered it, unsaid. A button that a redraw brings under
    a pointer that has not moved is not pressed, and the page says so; the rule reads no clock, so the second click
    here comes after the redraw, as a slow one does. A pointer that moved, a key, and a button that was there before
    the redraw all press as ever. Placeholder questions, real mouse events."""
    lies, held = LIES, HELD
    with _questions_page(tmp_path, monkeypatch, [f"Question {n}" for n in range(1, 8)]) as (bd, page):
        point = lambda selector, down=None: _point(page, selector, down)
        press = lambda: _press(page)
        gone = lambda n: page.wait_for_function(f"!document.getElementById('item-{n}')")
        answers = lambda: {i: it["answer"]["answer"] for i, it in bd.items().items() if it["answer"]}
        x, y = point('.opt[data-id="1"][data-key="A"]')
        assert press() == ""
        gone(1)
        assert page.evaluate(lies, [x, y]) == {"id": "2", "key": "A"}, "the fixture: the next question's option came"
        assert press() == held
        page.mouse.move(x + 3, y + 2)                           # a hand's shift between two clicks
        assert press() == held and answers() == {1: "A"}
        page.mouse.move(x + 40, y)
        page.mouse.move(x, y)
        press()
        gone(2)
        assert answers() == {1: "A", 2: "A"}, "the pointer moved: a choice"
        assert page.evaluate(lies, [x, y]) == {"id": "3", "key": "A"}
        page.locator('.opt[data-id="3"][data-key="A"]').focus()
        page.keyboard.press("Enter")
        gone(3)
        assert answers()[3] == "A", "a key presses the button that holds the focus, wherever the pointer lies"
        spot = point('.opt[data-id="4"][data-key="B"]')
        bd.ask("ex-builder", "Question 8", options=["A=First way", "B=Second way"])
        page.evaluate("refresh(true)")
        assert page.locator("#item-8").count() == 1 and page.evaluate(lies, spot) == {"id": "4", "key": "B"}
        press()
        gone(4)
        assert answers()[4] == "B", "a redraw that left the button in its place holds nothing off"
        spot = point('button[data-defer="5"]')
        press()
        gone(5)
        assert page.evaluate(lies, spot) == {"defer": "6"}, "the fixture: the next question's Later came"
        assert press() == held and not bd.items()[6]["deferred"], "Later pressed twice puts one question off"
        # beside a draft the corners alone are redrawn: a line under them moves the list, B's place taken by A
        page.locator('textarea[data-note="7"]').fill("a placeholder draft")
        spot = point('.opt[data-id="7"][data-key="B"]', down=2)
        bd.send("ex-builder", "ex-demo-operator", "REQUEST placeholder")            # a role with no corner
        page.evaluate("refresh(false)")
        assert page.evaluate(lies, spot) == {"id": "7", "key": "A"}, "the fixture: the other letter came"
        assert press() == held and 7 not in answers()
        # the press held off left the focus in the box, so the next redraw spares the draft, and it goes with the choice
        bd.send("ex-builder", "ex-architect", "REQUEST placeholder")
        page.evaluate("refresh(false)")
        page.mouse.move(spot[0] + 40, spot[1])
        assert press() == ""
        gone(7)
        assert (bd.items()[7]["answer"]["answer"], bd.items()[7]["answer"]["note"]) == ("A", "a placeholder draft")


def test_a_typed_answer_not_sent_outlives_every_redraw(tmp_path, monkeypatch):
    """Board #244 A, the full audit's 4c-M9 (notes/PLAN-DRAFTS.md; its m9.py): a draft was kept only while its box had
    the focus. It was lost at a role's status after the focus left, at a click on another question's option, and on
    "Your questions" and Back; so too at Later and Bring back. It stands through each, as typed, goes out with the
    answer, and is gone once sent. Placeholder questions."""
    with _questions_page(tmp_path, monkeypatch, ["Question one", "Question two", "Question three"]) as (bd, page):
        note = lambda n: page.locator(f'textarea[data-note="{n}"]')
        draft = '\n  a long <b>"considered"</b> answer &amp; more\n\nתשובה </textarea>'
        note(1).fill(draft)
        note(3).fill("a note for three")
        page.evaluate("document.activeElement.blur()")
        page.evaluate("document.getElementById('item-1').id = 'item-1-old'")       # so a redraw is seen
        bd.set_status("ex-builder", "working", now="placeholder")
        page.evaluate("refresh(false)")
        page.wait_for_function("document.getElementById('item-1')")
        assert note(1).input_value() == draft, "a role's status, the focus elsewhere"
        page.click('.opt[data-id="2"][data-key="A"]')
        page.wait_for_function("!document.getElementById('item-2')")
        assert note(1).input_value() == draft, "another question's option clicked"
        page.click("#qatoggle")
        page.wait_for_function("!document.getElementById('item-1')")
        page.click("#toggle")
        assert note(1).input_value() == draft, "Your questions, and Back"
        page.click('button[data-defer="1"]')
        page.wait_for_function("!document.getElementById('item-1')")
        page.click("#deftoggle")
        assert note(1).input_value() == draft, "Later"
        page.mouse.move(5, 5)
        page.route("**/api/answer", lambda route: route.fulfill(status=409, body="placeholder: not taken"))    # #3159
        page.click('button[data-send="1"]')
        page.wait_for_function("document.getElementById('qtitle').textContent.startsWith('Not sent: ')")
        page.evaluate("document.activeElement.blur(); refresh(true)")
        page.wait_for_function("!document.getElementById('qtitle').textContent.startsWith('Not sent: ')")
        assert note(1).input_value() == draft, "an answer not taken"
        page.unroute("**/api/answer")
        page.mouse.move(5, 5)
        page.click('button[data-send="1"]')
        page.wait_for_function("!document.getElementById('item-1')")
        given = {i: (it["answer"]["answer"], it["answer"]["note"]) for i, it in bd.items().items() if it["answer"]}
        assert given == {1: (draft.strip(), ""), 2: ("A", "")}, "sent as typed, and no other question's words with it"
        page.click("#toggle")
        assert note(3).input_value() == "a note for three"
        page.click("#toggle")
        page.click('button[data-change="1"]')
        assert note(1).input_value() == "", "sent: the box is empty again"
        note(1).fill("half a sen")
        page.click('button[data-unchange="1"]')
        page.click('button[data-change="1"]')
        assert note(1).input_value() == "", "Keep it: the words of a change given up are not the next one's"


def test_each_answer_goes_to_its_own_question_with_its_letter_and_note(tmp_path, monkeypatch):
    """The full audit's 7m-2: no test clicked an answer on the page, so an answer given to another question, a letter
    or a note lost, and a refusal unsaid all passed. With a draft in one question's box: the draft lives through a
    redraw, B on another records B and that question's note, Send records the typed words, and an answer refused is
    said. Placeholder questions."""
    with _questions_page(tmp_path, monkeypatch, ["Question one", "Question two"]) as (bd, page):
        note = lambda n: page.locator(f'textarea[data-note="{n}"]')
        given = lambda: {i: (it["answer"]["answer"], it["answer"]["note"]) for i, it in bd.items().items()
                         if it["answer"]}
        note(1).fill("a draft for one")
        bd.ask("ex-builder", "Question three", options=["A=First way", "B=Second way"])
        page.evaluate("refresh(false)")
        assert note(1).input_value() == "a draft for one", "a draft lives through a redraw"
        note(2).fill("a note for two")
        page.click('.opt[data-id="2"][data-key="B"]')
        page.wait_for_function("!document.getElementById('item-2')")
        assert given() == {2: ("B", "a note for two")}
        note(1).fill("my own words")
        page.click('button[data-send="1"]')
        page.wait_for_function("!document.getElementById('item-1')")
        assert given() == {1: ("my own words", ""), 2: ("B", "a note for two")}
        bd.withdraw(3, "placeholder")
        page.click('.opt[data-id="3"][data-key="A"]')
        page.wait_for_function("document.getElementById('qtitle').textContent.startsWith('Not sent: ')")
        assert "withdrawn" in page.locator("#qtitle").text_content() and 3 not in given()
