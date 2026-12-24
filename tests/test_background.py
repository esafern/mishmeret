"""Roles in Claude Code's background sessions (notes/PLAN-BACKGROUND.md; the reviewer's Board #6): background.py, term.sh's
third form, and agents.sh's flows with the config's `background`. A placeholder project (tests/conftest.py); `claude` is a
stand-in that keeps its sessions in a file, draws a prompt on the terminal an attach gives it as Claude Code 2.1.358 did
(measured), and writes down what is typed there. No Claude Code, no tmux and no real session is reached."""
import io
import json
import os
import re
import subprocess
import sys
import time

import pytest

from conftest import PKG, TYPED, tty_of, write_project

CLAUDE = r'''#!%(python)s
import json, os, signal, sys, time, tty
HOME = %(home)r
a = sys.argv[1:]
def rows(): return json.load(open(HOME + "/sessions.json"))
def write(r):
    with open(HOME + "/sessions.tmp", "w") as fh: json.dump(r, fh)
    os.replace(HOME + "/sessions.tmp", HOME + "/sessions.json")
def note(*w):
    with open(HOME + "/calls", "a") as fh: fh.write(json.dumps(w) + "\n")
def opt(name): return a[a.index(name) + 1] if name in a else None
if os.path.exists(HOME + "/unread") and a[:1] == ["agents"]: sys.exit("not logged in")
if a[:1] == ["agents"]:
    print(json.dumps([r for r in rows() if r.get("pid") or "--all" in a]))
elif a[:1] == ["--bg"]:
    note("bg", a, {k: v for k, v in os.environ.items() if k.startswith(("MISHMERET", "TMUX", "WEZTERM", "CLAUDE_CODE"))}, os.getcwd())
    if os.path.exists(HOME + "/refuse"): sys.exit("Workspace not trusted.")
    if os.path.exists(HOME + "/copy"): print("backgrounded"); sys.exit(print("note: session x is already running in the background, so this started a copy as c0c0c0c0.", file=sys.stderr))
    sid = opt("--resume"); r = rows(); n = "%%08x" %% (len(r) + 1)
    old = next((x for x in r if x["sessionId"] == sid), None)
    if old: old.update(pid=os.getppid(), status="idle")
    else: r.append({"id": n, "sessionId": sid or n + "-s", "name": opt("--name"), "kind": "background", "pid": os.getppid(), "status": "idle"})
    write(r)
elif a[:1] == ["stop"]:
    note("stop", a[1]); r = rows()
    for x in r:
        if x.get("id") == a[1] and not os.path.exists(HOME + "/deaf"): x.update(pid=None, status=None)
    write(r)
elif a[:1] == ["attach"]:
    note("attach", a[1])
    draft = open(HOME + "/draft").read() if os.path.exists(HOME + "/draft") else ""
    tty.setraw(0)
    out = lambda s: (sys.stdout.write(s), sys.stdout.flush())
    out("\x1b[H\u276f \x1b[38;5;231mwords sent before\x1b[39m\r\x1b[2B\u23fa\x1b[3GThe\x1b[7Gsession\x1b[15Gis\x1b[18Gready\x1b[24Gto\x1b[27Gclear.\r\x1b[1B")
    if os.path.exists(HOME + "/redraw"): out("\u276f\u00a0" + draft + "\x1b[39m\x1b[K\x1b[12;1H\x1b[?25hmedium \u00b7 /effort")
    elif not os.path.exists(HOME + "/blank"): out("\u276f\u00a0" + draft + "\r\x1b[1B\x1b[38;5;244m" + "\u2500" * 40)
    signal.signal(signal.SIGTERM, signal.SIG_IGN if os.path.exists(HOME + "/stubborn") else signal.SIG_DFL)
    while True:
        got = os.read(0, 4096)
        if not got: break
        note("typed", a[1], got.decode())
'''


class Project:
    """A placeholder project whose roles run in the background, its `claude` the stand-in."""

    def __init__(self, tmp, **over):
        self.tmp = tmp
        self.cfg = write_project(tmp, **{"background": True, **over})
        self.state = tmp / "scratch" / "state"
        self.state.mkdir(parents=True)
        self.bin = tmp / "bin"
        self.bin.mkdir()
        self.stub("claude", CLAUDE % {"python": sys.executable, "home": str(tmp)})
        self.stub("osascript", f"#!/bin/sh\nfor a in \"$@\"; do printf '%s\\n' \"$a\"; done >> '{tmp}/shown'\n")
        self.stub("tmux", f"#!/bin/sh\necho \"$*\" >> '{tmp}/tmux'\ncase \"$1\" in has-session) exit 1 ;; esac\n")
        self.sessions()
        (tmp / "tx").mkdir()

    def stub(self, name, body):
        (self.bin / name).write_text(body, encoding="utf-8")
        (self.bin / name).chmod(0o755)

    def sessions(self, *rows):
        (self.tmp / "sessions.json").write_text(json.dumps(list(rows)), encoding="utf-8")

    def running(self):
        return [r["sessionId"] for r in json.loads((self.tmp / "sessions.json").read_text()) if r["pid"]]

    def env(self, **more):
        env = dict(os.environ, MISHMERET_CONFIG=self.cfg, MISHMERET_TRANSCRIPTS=str(self.tmp / "projects" / "x"),
                   PATH=f"{self.bin}{os.pathsep}{os.environ['PATH']}", **more)
        for n in ("TMUX_PANE", "WEZTERM_PANE", "TERM"):
            if n not in more:
                env.pop(n, None)                      # as launchd's watch: no terminal
        return env

    def run(self, *args, script="agents.sh", **env):
        how = ["bash"] if script.endswith(".sh") else [sys.executable]
        return subprocess.run([*how, os.path.join(PKG, script), *args], env=self.env(**env), text=True,
                              stdin=subprocess.DEVNULL, capture_output=True, timeout=60)

    def calls(self, what=None):
        path = self.tmp / "calls"
        rows = [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []
        return [r[1:] for r in rows if r[0] == what] if what else rows

    def text(self, name):
        path = self.tmp / name
        return path.read_text(encoding="utf-8") if path.exists() else ""

    @property
    def log(self):
        return self.text("scratch/state/next.log")


def bg(name="ex-builder", ident="aaaa0001", pid=None, **more):
    return dict({"id": ident, "sessionId": ident + "-s", "name": name, "kind": "background", "pid": pid or os.getpid(),
                 "status": "idle"}, **more)


@pytest.fixture
def p(tmp_path):
    return Project(tmp_path)


def test_a_line_is_typed_into_a_running_session_and_enter_in_a_write_of_its_own(p):
    """Item 2: `type` gives the line and then Enter, to the role's session alone, which goes on running: never stopped,
    never resumed. No session, or no prompt drawn: said by its exit, nothing typed."""
    p.sessions(bg(), bg("ex-verifier", "bbbb0002"))
    out = p.run("type", "ex-builder", "/done-and-out", script="background.py")
    assert out.returncode == 0, out.stderr
    assert p.calls() == [["attach", "aaaa0001"], ["typed", "aaaa0001", "/done-and-out"], ["typed", "aaaa0001", "\r"]]
    assert p.running() == ["aaaa0001-s", "bbbb0002-s"]
    assert p.run("type", "ex-architect", "x", script="background.py").returncode == 1 and len(p.calls()) == 3
    p.sessions(bg(kind="interactive"))
    assert p.run("type", "ex-builder", "x", script="background.py").returncode == 1 and len(p.calls()) == 3


@pytest.mark.parametrize("drawn", ["at first", "redraw"])
@pytest.mark.parametrize("draft, stands", [("", ""), ("\x1b[2mTry \"fix it\"\x1b[22m", ""), ("my\x1b[6Ghalf\x1b[11Gtyped", "myhalftyped"),
                                           ("\x1b[38;5;231m/\x1b[39m", "/")])
def test_nothing_is_typed_over_words_and_a_redraw_is_no_word(p, drawn, draft, stands):
    """mishmeret-verifier's LOWs 2 and 4 (#2362): the visit that types reads the prompt itself, so words typed after an
    earlier look are not sent with the line; a redraw's cursor moves, and what it draws elsewhere, are no words, nor is
    Claude Code's own dim suggestion. `screen` gives in_prompt the prompt's line alone."""
    p.sessions(bg())
    (p.tmp / "draft").write_text(draft, encoding="utf-8")
    if drawn == "redraw":
        (p.tmp / "redraw").touch()
    out = p.run("type", "ex-builder", "line", script="background.py")
    assert out.returncode == (3 if stands else 0), out.stderr
    assert [t[1] for t in p.calls("typed")] == ([] if stands else ["line", "\r"])
    line = p.run("screen", "ex-builder", script="background.py").stdout
    assert line.startswith("\u276f\u00a0") and line.count("\n") == 1 and "effort" not in line, repr(line)
    assert re.sub(r"\x1b\[[0-9;]*m", "", line[2:]).strip() == (stands or ("Try \"fix it\"" if draft else ""))


def test_a_visit_ends_though_no_prompt_comes_or_the_attach_does_not_heed_its_end(p, monkeypatch):
    """Measure 8: an attach that is not read, or not ended, never ends - the first probes hung there. A session that
    draws no prompt is given OPENED seconds, and one that ignores TERM is killed."""
    import background
    monkeypatch.setenv("PATH", str(p.bin) + os.pathsep + os.environ["PATH"])
    monkeypatch.setattr(background, "OPENED", 1)
    (p.tmp / "blank").touch()
    began = time.monotonic()
    assert background.visit("aaaa0001", "never typed") == b"" and p.calls("typed") == []
    (p.tmp / "blank").unlink()
    (p.tmp / "stubborn").touch()
    assert background.MARK in background.visit("aaaa0001")
    assert time.monotonic() - began < 20
    with pytest.raises(ChildProcessError):
        os.waitpid(-1, os.WNOHANG)                    # no attach is left behind


def test_a_start_clears_what_the_shared_process_may_hold_and_gives_its_own(p):
    """Item 4: a background session has the environment of whoever started the process that all of them share. The names
    of term.sh's TERM_DROP and each terminal's pane variable are "" in the session's settings and gone from the start's
    own; what woke it is given; CLAUDE_CODE_AGENT is Claude Code's to set. Run in the project's root, by agents.sh ROLE,
    with no tmux at all."""
    out = p.run("ex-builder", TMUX_PANE="%7", MISHMERET_ROLE="ex-verifier", MISHMERET_DOOR="/another/door",
                CLAUDE_CODE_AGENT="ex-operator", MISHMERET_AS="x")
    assert out.returncode == 0 and "ex-builder: started in bg.ex-builder" in out.stdout, (out, p.log)
    (args, env, cwd), = p.calls("bg")
    assert args[:5] == ["--bg", "--agent", "ex-builder", "--name", "ex-builder"] and "--resume" not in args
    given = json.loads(args[args.index("--settings") + 1])["env"]
    assert given == {"MISHMERET_CONFIG": "", "MISHMERET_CONFIG_BY_SHIM": "", "MISHMERET_AS": "", "MISHMERET_ROLE": "",
                     "MISHMERET_WOKEN": "by hand", "MISHMERET_DOOR": "", "TMUX_PANE": "", "WEZTERM_PANE": ""}
    assert not set(env) & (set(given) | {"CLAUDE_CODE_AGENT"}), env
    assert os.path.realpath(cwd) == os.path.realpath(p.tmp) and p.text("tmux") == ""


@pytest.mark.parametrize("case", ["running in the background", "running in a terminal", "unread", "a copy", "refused"])
def test_a_role_is_never_started_beside_its_running_session(p, case):
    """The one rule (item 4; Q&A #10's 7): while a session of the name runs, whatever its kind, or while the list cannot
    be read, nothing is started. A copy Claude Code makes all the same is stopped and said; a refusal is said whole."""
    if case.startswith("running"):
        p.sessions(bg(kind="background" if "background" in case else "interactive"))
    elif case != "refused":
        (p.tmp / {"unread": "unread", "a copy": "copy"}[case]).touch()
    else:
        (p.tmp / "refuse").touch()
    out = p.run("start", "ex-builder", script="background.py", MISHMERET_WOKEN="x")
    said = {"a copy": "made a copy, stopped", "unread": "could not", "refused": "Workspace not trusted."}
    assert out.returncode in (1, 2) and p.running() == (["aaaa0001-s"] if case.startswith("running") else [])
    if case == "a copy":
        assert p.calls("stop") == [["c0c0c0c0"]] and said[case] in out.stderr, out.stderr
    elif case == "refused":
        assert said[case] in out.stderr and p.run("ex-builder").stderr.strip().endswith(said[case])
        assert "not started - Workspace not trusted." in p.log, p.log
    else:
        assert p.calls("bg") == [], p.calls()


def test_a_session_with_options_of_its_own_is_resumed_without_others(p):
    """Item 7, measured: a session that was in the background keeps its own options, and given any others Claude Code
    makes a copy of it; one that ran in a pane has none kept, and is given them."""
    (p.tmp / "sessions.json").write_text(json.dumps([bg(pid=0, status=None) | {"pid": None}]), encoding="utf-8")
    for sid, own in (("aaaa0001-s", False), ("of-a-pane", True)):
        out = p.run("resume", "ex-builder", sid, "go on", "--effort", "high", script="background.py")
        assert out.returncode == 0, out.stderr
        args = p.calls("bg")[-1][0]
        assert args[:3] == ["--bg", "--resume", sid] and args[-2:] == ["--", "go on"]
        assert ("--agent" in args, "--settings" in args, "--effort" in args) == (own, own, own), args
        p.run("stop", "ex-builder", script="background.py")


@pytest.mark.parametrize("case", ["again", "exit", "words left there", "another session since", "a prompt since",
                                  "at work again", "a prompt at the last look", "its stop not heeded"])
def test_next_stops_the_finished_session_and_starts_a_fresh_one(p, case):
    """Item 5: agents.sh --next for `bg.<role>`: after the pause the session that said the sentence is stopped, and a
    fresh one started - never a resume; with `exit`, none. Words standing in its prompt, a prompt since the sentence (its
    close file gone, as late as while its prompt is read), a turn going, or another session of the role: nothing stopped.
    One still listed a minute on: not started."""
    p.sessions(bg(ident="cccc0003") if case == "another session since" else
               bg(status="busy" if case == "at work again" else "idle"))
    p.stub("sleep", "#!/bin/sh\nexit 0\n")
    token = "f" * 32
    (p.state / "closing").mkdir()
    if case != "a prompt since":
        (p.state / "closing" / "bg.ex-builder").write_text(f"aaaa0001-s {token}\n", encoding="utf-8")
    if case == "a prompt at the last look":        # the attach that reads the prompt is where it is taken away
        body = (p.bin / "claude").read_text(encoding="utf-8")
        p.stub("claude", body.replace('    note("attach", a[1])\n', '    note("attach", a[1])\n    os.remove('
                                      f'"{p.state}/closing/bg.ex-builder")\n'))
    if case == "words left there":
        (p.tmp / "draft").write_text("my\x1b[6Ghalf\x1b[11Gtyped", encoding="utf-8")
    script = "agents.sh"
    if case == "its stop not heeded":     # its minute cut to a second, and --next's 60 looks to 2, in a copy
        import shutil
        (p.tmp / "deaf").touch()
        pkg = p.tmp / "m"
        shutil.copytree(PKG, pkg, ignore=shutil.ignore_patterns("__pycache__"))
        for name, old, new in (("background.py", "STOPPED = 60", "STOPPED = 1"), ("agents.sh", '"$n" -le 60', '"$n" -le 2')):
            src = (pkg / name).read_text(encoding="utf-8")
            assert src.count(old) == 1, name
            (pkg / name).write_text(src.replace(old, new), encoding="utf-8")
        script = str(pkg / "agents.sh")
    out = p.run("--next", "ex-builder", "bg.ex-builder", *(["exit"] if case == "exit" else []), script=script,
                MM_CLOSE_TOKEN=token, CLAUDE_CODE_AGENT="ex-builder", MISHMERET_WOKEN="message #1")
    assert out.returncode == 0, out
    stops, starts = p.calls("stop"), p.calls("bg")
    if case == "again":
        assert stops == [["aaaa0001"]] and len(starts) == 1 and "--resume" not in starts[0][0], p.calls()
        assert json.loads(starts[0][0][starts[0][0].index("--settings") + 1])["env"]["MISHMERET_WOKEN"] == "again"
        assert "cleared, exited and started again in bg.ex-builder" in p.log and p.text("shown") == "", p.log
        assert len(p.calls("attach")) == 1, "its prompt read once, before the stop, not each second of the pause"
    elif case == "exit":
        assert stops == [["aaaa0001"]] and starts == [] and "not started again (its sentence asked" in p.log, p.log
    elif case == "its stop not heeded":
        assert stops == [["aaaa0001"]] and starts == [] and "not started again" in p.text("shown"), p.text("shown")
    else:
        assert stops == [] and starts == [] and p.calls("typed") == [], (p.calls(), p.log)
        if case == "words left there":
            assert "words are standing in its prompt" in p.text("shown") and "claude attach ex-builder" in p.text("shown")
        elif case == "at work again":
            assert "it is working again" in p.text("shown"), p.text("shown")
        else:
            assert "took it over - nothing typed" in p.log, p.log


def test_the_watch_starts_rings_and_finishes_a_background_role_with_no_terminal(p):
    """Items 3 to 5 through `agents.sh --watch`: a role due a start is started, one idle with a message is rung, one
    idle its limit is given the finish command, each by the board's own answer and with no tmux call; a hung terminal
    can hold none of them."""
    from datetime import datetime, timedelta, timezone
    cfg = json.loads(open(p.cfg, encoding="utf-8").read())
    for r in cfg["roles"]:
        if r["name"] in ("ex-operator", "ex-architect"):
            r["on_call"] = {"idle": 60}
    with open(p.cfg, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh)
    at = lambda m: (datetime.now(timezone.utc) - timedelta(minutes=m)).astimezone().isoformat(timespec="seconds")
    rows = [{"type": "session", "event": "start", "ts": at(30), "role": "ex-operator", "session": "aaaa0001-s",
             "source": "startup", "limit": 60},
            {"type": "message", "msg": 1, "ts": at(5), "role": "ex-verifier", "to": "ex-architect", "text": "q"},
            {"type": "message", "msg": 2, "ts": at(5), "role": "ex-verifier", "to": "ex-builder", "text": "q"}]
    (p.tmp / "board").mkdir()
    (p.tmp / "board" / "board.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    for sid in ("aaaa0001-s", "bbbb0002-s"):
        (p.tmp / "tx" / f"{sid}.jsonl").write_text(json.dumps(
            {"type": "system", "subtype": "turn_duration", "timestamp": at(10)}) + "\n", encoding="utf-8")
    p.sessions(bg("ex-operator"), bg("ex-builder", "bbbb0002"))
    out = p.run("--watch")
    assert out.returncode == 0, out
    assert [c[0][2] for c in p.calls("bg")] == ["ex-architect"], (p.calls(), p.log)
    typed = {}
    for ident, what in p.calls("typed"):
        typed[ident] = typed.get(ident, "") + what
    assert typed["aaaa0001"] == "/done-and-out\r" and "#2" in typed["bbbb0002"], (typed, p.log)
    assert set(typed) == {"aaaa0001", "bbbb0002"}, "a role is not rung in the pass that started it (LOW 1, #2362)"
    assert "ex-architect: the watch: started in bg.ex-architect (message #1)" in p.log, p.log
    assert p.text("tmux") == "" and p.calls("stop") == [], p.text("tmux")


@pytest.mark.parametrize("case", ["words", "no prompt"])
def test_a_ring_that_was_not_typed_is_no_ring(p, case):
    """LOW 6 of #2362: words standing in the prompt, or none drawn: nothing typed, said, and no ring's row on the Board, so
    the next pass rings again. One visit, not a look and then another."""
    (p.tmp / "board").mkdir()
    (p.tmp / "board" / "board.jsonl").write_text(json.dumps(
        {"type": "message", "msg": 1, "ts": "2026-01-01T10:00:00+00:00", "role": "ex-verifier", "to": "ex-builder",
         "text": "q"}) + "\n", encoding="utf-8")
    p.sessions(bg())
    (p.tmp / "tx" / "aaaa0001-s.jsonl").write_text(json.dumps(
        {"type": "system", "subtype": "turn_duration", "timestamp": "2026-01-01T09:00:00Z"}) + "\n", encoding="utf-8")
    if case == "words":
        (p.tmp / "draft").write_text("half a line", encoding="utf-8")
    else:
        (p.tmp / "blank").touch()
    p.run("--watch")
    assert f"not typed ({'words' if case == 'words' else '?'}) - the next pass looks again" in p.log, p.log
    assert p.calls("typed") == [] and len(p.calls("attach")) == 1, p.calls()
    assert '"ring"' not in p.text("board/board.jsonl")
    for f in ("draft", "blank"):
        (p.tmp / f).unlink(missing_ok=True)
    p.run("--watch")
    assert "rang it" in p.log and '"ring"' in p.text("board/board.jsonl"), p.log


def test_a_window_that_still_stands_starts_the_roles_that_do_not_run_and_none_on_call(p):
    """LOW 6 of #2362: `bash agents.sh` with the window open: a view left at its shell is given again, one that stands is
    not; each role that does not run is started, but one on call is left to its work."""
    cfg = json.loads(open(p.cfg, encoding="utf-8").read())
    next(r for r in cfg["roles"] if r["name"] == "ex-architect")["on_call"] = {"idle": 60}
    with open(p.cfg, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh)
    p.sessions(bg())
    p.stub("tmux", f"#!/bin/sh\ncase \"$1\" in list-panes) printf '%%1 ex-builder\\n%%2 ex-verifier\\n%%3 ex-architect\\n' ;;\n"
                   f" display-message) case \"$4\" in %2) {tty_of('node')} ;; *) {tty_of('zsh')} ;; esac ;;\n"
                   f" send-keys) {TYPED} >> '{p.tmp}/tmux' ;; kill-session) echo killed >> '{p.tmp}/tmux' ;; esac\n")
    out = p.run()
    views = [x.split("' view ")[1].split()[0] for x in p.text("tmux").splitlines() if "' view " in x]
    started = [c[0][2] for c in p.calls("bg")]
    assert "is already running" in out.stdout and "killed" not in p.text("tmux"), out
    assert started == ["ex-verifier"] and sorted(views) == ["ex-architect", "ex-builder"], (started, views, out)


def test_restart_names_a_role_that_did_not_stop(p):
    """LOW 3 of #2362: ten seconds after --restart's stop a role still listed is left, and said by name."""
    p.sessions(bg())
    (p.tmp / "tx" / "aaaa0001-s.jsonl").write_text(json.dumps(
        {"type": "agent-setting", "agentSetting": "ex-builder"}) + "\n", encoding="utf-8")
    (p.tmp / "deaf").touch()
    p.stub("sleep", "#!/bin/sh\nexit 0\n")
    pkg = p.tmp / "m"           # background.py's own minute cut to a second, in a copy
    import shutil
    shutil.copytree(PKG, pkg, ignore=shutil.ignore_patterns("__pycache__"))
    src = (pkg / "background.py").read_text(encoding="utf-8")
    assert src.count("STOPPED = 60") == 1
    (pkg / "background.py").write_text(src.replace("STOPPED = 60", "STOPPED = 1"), encoding="utf-8")
    out = p.run("--restart", script=str(pkg / "agents.sh"))
    assert "each left as it is, with its old config: ex-builder. End it" in out.stderr, out
    assert "ex-builder" not in [c[0][2] for c in p.calls("bg")]


@pytest.mark.parametrize("args", [[], ["--restart"]])
def test_the_window_shows_each_role_and_restart_stops_them(p, args):
    """Item 6: `bash agents.sh` makes its panes, each a view of its role, and starts each that does not run; one that runs
    is left as it is, as when a closed window is opened again. --restart stops the running one first, and starts it."""
    p.sessions(bg())
    p.stub("tmux", f"#!/bin/sh\ncase \"$1\" in has-session) exit 1 ;; new-session|split-window) echo %9 ;;\n"
                   f" send-keys) {TYPED} >> '{p.tmp}/tmux' ;; display-message) {tty_of('zsh')} ;; esac\n")
    out = p.run(*args)
    roles = ["ex-operator", "ex-builder", "ex-verifier", "ex-ui-steward", "ex-architect"]
    views = [x for x in p.text("tmux").splitlines() if "background.py' view " in x]
    assert sorted(v.split("' view ")[1].split()[0] for v in views) == sorted(roles), (out, p.text("tmux"))
    assert all(f"MISHMERET_CONFIG='{p.cfg}'" in v and len(v) < 1024 for v in views), views
    started = sorted(c[0][2] for c in p.calls("bg"))
    assert started == sorted(roles if args else [r for r in roles if r != "ex-builder"]), (started, out)
    assert p.calls("typed") == [], "the scripts' own words are never typed into a session (MEDIUM 1, #2347)"
    assert p.calls("stop") == ([["aaaa0001"]] if args else [])


def test_resume_goes_on_with_a_roles_last_session_in_the_background(p):
    """Item 7: `agents.sh --resume` hands background.py the role's last session and the whole of its one prompt; a role
    with no session is started fresh."""
    (p.tmp / "tx" / "b1.jsonl").write_text(json.dumps({"type": "agent-setting", "agentSetting": "ex-builder"}) + "\n",
                                           encoding="utf-8")
    p.stub("tmux", f"#!/bin/sh\ncase \"$1\" in has-session) exit 1 ;; new-session|split-window) echo %9 ;;\n"
                   f" display-message) {tty_of('zsh')} ;; esac\n")
    out = p.run("--resume")
    resumed = [c[0] for c in p.calls("bg") if "--resume" in c[0]]
    assert len(resumed) == 1 and resumed[0][:3] == ["--bg", "--resume", "b1"], (p.calls("bg"), out)
    assert resumed[0][-2] == "--" and resumed[0][-1].startswith("agents.sh --resume: this session stopped without")
    assert resumed[0][-1].endswith("before you go on.") and len(p.calls("bg")) == 5, resumed


def test_restart_starts_the_roles_that_were_running_in_their_panes(tmp_path):
    """Item 8, on main before this piece: the running sessions were read before the kill, so --restart killed a running
    role and then left it, "still running elsewhere". Panes, no `background`."""
    p = Project(tmp_path, background=False)
    (tmp_path / "tx" / "b1.jsonl").write_text(json.dumps({"type": "agent-setting", "agentSetting": "ex-builder"}) + "\n")
    gone, row = tmp_path / "gone", json.dumps([bg(sessionId="b1", kind="interactive")])
    p.stub("claude", f"#!/bin/sh\nif [ -e '{gone}' ]; then echo '[]'; else echo '{row}'; fi\n")
    p.stub("tmux", f"#!/bin/sh\ncase \"$1\" in has-session) [ ! -e '{gone}' ] ;; kill-session) touch '{gone}' ;;\n"
                   f" new-session|split-window) echo %9 ;; send-keys) {TYPED} >> '{tmp_path}/tmux' ;;\n"
                   f" display-message) {tty_of('zsh')} ;; esac\n")
    p.run("--restart")
    assert gone.exists() and "claude --agent ex-builder --name ex-builder" in p.text("tmux"), p.text("tmux")
    assert "still running elsewhere" not in p.text("tmux")


@pytest.mark.parametrize("case", ["background", "interactive", "a second session", "unread", "no key"])
def test_the_stop_hook_finds_a_background_session_by_its_kind(tmp_path, monkeypatch, case):
    """Item 5 (mishmeret-architect's 3.3): the close goes to `bg.<role>` for a background session, whatever pane variable
    it holds - its daemon's starter's, another role's; to its pane for one in a terminal; a second session's to neither.
    With no `background` in the config the pane is all that is looked at, and the sessions are not listed."""
    import finish_hook
    import role_sessions
    p = Project(tmp_path, background=case != "no key")
    monkeypatch.setenv("MISHMERET_CONFIG", p.cfg)
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-builder")
    monkeypatch.setenv("TMUX_PANE", "%3")
    row = bg("ex-builder-2" if case == "a second session" else "ex-builder",
             kind="interactive" if case == "interactive" else "background")

    def rows():
        if case in ("unread", "no key"):
            raise role_sessions.Unreadable("not read")
        return [row]
    monkeypatch.setattr(role_sessions, "running", rows)
    closes = []
    monkeypatch.setattr(finish_hook, "start_close", lambda role, pane, token, said: closes.append((role, pane, said)))
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(
        {"session_id": "aaaa0001-s", "last_assistant_message": "Done.\nThe session is ready to clear."})))
    finish_hook.main()
    want = {"background": "bg.ex-builder", "interactive": "%3", "no key": "%3"}.get(case)
    assert closes == ([("ex-builder", want, "again")] if want else []), closes
    assert sorted(os.listdir(p.state / "closing")) == [want] if want else not (p.state / "closing").exists()
    assert ("could not be found" in p.log) == (case == "unread"), p.log


def test_a_prompt_of_a_background_session_takes_its_close_away(p):
    """Item 5: board_hook removes `closing/bg.<role>` at a prompt of the session it names; not at another session's
    prompt or start, a second session of the role among them."""
    path = p.state / "closing" / "bg.ex-builder"
    path.parent.mkdir()
    path.write_text("aaaa0001-s " + "f" * 32 + "\n", encoding="utf-8")

    def hook(**data):
        out = subprocess.run([sys.executable, os.path.join(PKG, "board_hook.py")], input=json.dumps(data), text=True,
                             env=p.env(CLAUDE_CODE_AGENT="ex-builder"), capture_output=True, timeout=60)
        assert out.returncode == 0, out.stderr
        return path.exists()
    assert hook(hook_event_name="SessionStart", session_id="dddd0004-s", source="startup")
    assert hook(hook_event_name="UserPromptSubmit", session_id="dddd0004-s", prompt="x")
    assert not hook(hook_event_name="UserPromptSubmit", session_id="aaaa0001-s", prompt="x")


def test_the_night_run_stops_a_background_role_that_said_its_sentence_once_it_is_idle(p):
    """Item 5, and mishmeret-verifier's MEDIUMs 2 and 3 (#2347): the sentence is read in its transcript - an attach's words
    are placed by column, and it is in no line there - and the stop, which cuts a turn, waits till the role is idle.
    Nothing is typed and nothing started. A whole night run behind stubs; its first sleep ends the role's turn."""
    said = {"type": "assistant", "message": {"content": [{"type": "text", "text": "The session is ready to clear."}]}}
    tx = p.tmp / "projects" / "x"
    tx.mkdir(parents=True)
    (tx / "aaaa0001-s.jsonl").write_text(json.dumps(said) + "\n", encoding="utf-8")
    os.utime(tx / "aaaa0001-s.jsonl", (time.time() - 1200,) * 2)
    p.sessions(bg(status="busy"))
    (p.tmp / "idle.json").write_text(json.dumps([bg()]), encoding="utf-8")
    p.stub("sleep", f"#!/bin/sh\n[ ! -e '{p.tmp}/idle.json' ] || mv '{p.tmp}/idle.json' '{p.tmp}/sessions.json'\n")
    p.stub("ioreg", "#!/bin/sh\necho '  \"HIDIdleTime\" = 9000000000000'\n")
    p.stub("caffeinate", "#!/bin/sh\nexit 0\n")
    out = p.run("--night", script="agents-morning.sh")
    said = out.stdout + out.stderr + "".join(f.read_text(encoding="utf-8") for f in p.state.rglob("log.txt"))
    assert p.calls("stop") == [["aaaa0001"]] and p.calls("typed") == [] and p.calls("bg") == [], (p.calls(), said)
    assert said.index("ex-builder: at work again") < said.index("ex-builder: not running - closed by this run"), said


@pytest.mark.parametrize("sends_it", [False, True])
def test_the_night_run_types_over_no_words_and_goes_on_when_they_are_gone(p, sends_it):
    """LOW 4 of #2362 at night: words standing in a background role's prompt are not sent with the finish command: said
    once, the role left open. Gone by the next look, the command is typed, and the run waits for the role again."""
    tx = p.tmp / "projects" / "x"
    tx.mkdir(parents=True)
    rows = [{"type": "assistant", "message": {"content": [{"type": "text", "text": "Done."}]}}]
    (tx / "aaaa0001-s.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    os.utime(tx / "aaaa0001-s.jsonl", (time.time() - 3600,) * 2)
    p.sessions(bg())
    (p.tmp / "draft").write_text("half a line", encoding="utf-8")
    p.stub("sleep", f"#!/bin/sh\n[ ! -e '{p.tmp}/draft' ] || {'rm' if sends_it else ':'} '{p.tmp}/draft'\n")
    p.stub("ioreg", "#!/bin/sh\necho '  \"HIDIdleTime\" = 9000000000000'\n")
    p.stub("caffeinate", "#!/bin/sh\nexit 0\n")
    out = p.run("--night", script="agents-morning.sh")
    said = out.stdout + out.stderr + "".join(f.read_text(encoding="utf-8") for f in p.state.rglob("log.txt"))
    assert said.count("words are standing in its prompt, or none was found; left open for you") == 1, said
    typed = [t[1] for t in p.calls("typed")]
    if sends_it:
        assert typed[:2] == ["/done-and-out", "\r"] and "it did not reach the session" in said, (typed, said)
    else:
        assert typed == [] and "1 left open for you" in said, (typed, said)


def test_a_role_left_open_is_taken_off_the_nights_count_once(p):
    """mishmeret-verifier's LOW 2 (#2404): at the plan's limit a role left open for its words, which is off the count, was
    taken off it again, and the run ended while another role was at work."""
    tx = p.tmp / "projects" / "x"
    tx.mkdir(parents=True)
    said = {"type": "assistant", "message": {"content": [{"type": "text", "text": "Done."}]}}
    for sid in ("aaaa0001-s", "bbbb0002-s"):
        (tx / (sid + ".jsonl")).write_text(json.dumps(said) + "\n", encoding="utf-8")
        os.utime(tx / (sid + ".jsonl"), (time.time() - 3600,) * 2)
    p.sessions(bg(), bg("ex-verifier", "bbbb0002", status="busy"))
    (p.tmp / "draft").write_text("half a line", encoding="utf-8")
    (p.tmp / "board").mkdir(exist_ok=True)
    (p.tmp / "full.json").write_text(json.dumps({"seven_day": {"used_percentage": 100, "resets_at": time.time() + 9000}}))
    # the window fills after the first pass; ex-verifier ends after the third
    p.stub("sleep", f"#!/bin/sh\necho x >> '{p.tmp}/slept'\n[ ! -e '{p.tmp}/full.json' ] || mv '{p.tmp}/full.json' "
           f"'{p.tmp}/board/usage.json'\n[ $(wc -l < '{p.tmp}/slept') -lt 3 ] || echo '[]' > '{p.tmp}/sessions.json'\n")
    p.stub("ioreg", "#!/bin/sh\necho '  \"HIDIdleTime\" = 9000000000000'\n")
    p.stub("caffeinate", "#!/bin/sh\nexit 0\n")
    p.run("--night", script="agents-morning.sh")
    log = "".join(f.read_text(encoding="utf-8") for f in p.state.rglob("log.txt"))
    assert "not finished - limit" in log and p.text("slept").count("x") == 3, (p.text("slept"), log)


def test_a_draft_that_begins_with_a_blank_line_is_words(p):
    """mishmeret-verifier's LOW 1 (#2404): a blank line and then words, drawn under the prompt's own line and above the rule
    (measured), were read as an empty prompt, in the background and in a pane, and sent with the line typed after them."""
    p.sessions(bg())
    (p.tmp / "draft").write_text("\r\x1b[2C\x1b[1Bmy\x1b[6Ghalf", encoding="utf-8")
    assert p.run("type", "ex-builder", "line", script="background.py").returncode == 3 and p.calls("typed") == []
    assert "myhalf" in p.run("screen", "ex-builder", script="background.py").stdout
    text = open(os.path.join(PKG, "agents.sh"), encoding="utf-8").read()
    reader = text[text.index("in_prompt() {"):text.index("\nCLOSE_IT=")]
    rule = "\u2500" * 9
    for shown, stands in ((f"\u276f\u00a0\n  my half\n{rule}\n  medium", "my half"), (f"\u276f\u00a0\n{rule}\n  medium", ""),
                          (f"\u276f\u00a0one\n{rule}\n", "one"), (f"\u276f sent\n{rule}\n", "?"),
                          (f"\u276f\u00a0\x1b[2mTry this\x1b[22m\n{rule}\n", "")):
        out = subprocess.run(["bash", "-c", 'pane=x; term_capture() { printf %s "$SHOWN"; }\n' + reader + "\nin_prompt"],
                             env=dict(os.environ, SHOWN=shown), capture_output=True, text=True, timeout=30)
        assert out.stdout.strip() == stands, (shown, out)


def test_the_guard_asks_the_list_in_time(p, monkeypatch):
    """mishmeret-verifier's LOW 3 (#2406): a `claude` that hangs is a list not read, said inside the hook's own time."""
    import role_sessions
    p.stub("claude", "#!/bin/sh\nexec sleep 30\n")
    monkeypatch.setenv("PATH", f"{p.bin}{os.pathsep}{os.environ['PATH']}")
    began = time.monotonic()
    with pytest.raises(role_sessions.Unreadable, match="TimeoutExpired"):
        role_sessions._claude_rows("--all", timeout=1)
    assert time.monotonic() - began < 8


def test_no_roles_session_stops_or_types_into_anothers(p):
    """Board #181 A: background.py refuses by itself, whatever script called it, each step on another role's session; the
    scripts that would act on one say so and do nothing. A role's own finish, a start, and a run from no role's go on."""
    p.sessions(bg(), bg("ex-verifier", "bbbb0002"))
    step = lambda *a, me="ex-verifier", **env: p.run(*a, script="background.py", CLAUDE_CODE_AGENT=me, **env)
    for args in (("stop", "ex-builder"), ("type", "ex-builder", "x"), ("screen", "ex-builder"), ("view", "ex-builder"),
                 ("resume", "ex-architect", "s1", "go on")):
        out = step(*args)
        assert out.returncode == 4 and "ex-verifier's session" in out.stderr and p.calls() == [], (args, out)
    assert step("running", "ex-builder").returncode == 0
    assert step("start", "ex-architect").returncode == 0 and p.calls("bg")
    assert step("stop", "ex-verifier").returncode == 0 and p.calls("stop") == [["bbbb0002"]]
    (p.tmp / "calls").unlink()
    p.sessions(bg(), bg("ex-verifier", "bbbb0002"))
    for args, script in ((["--restart"], "agents.sh"), (["--resume"], "agents.sh"), (["--watch"], "agents.sh"),
                         (["--next", "ex-builder", "bg.ex-builder"], "agents.sh"), (["--night"], "agents-morning.sh"),
                         ([], "agents-morning.sh")):
        out = p.run(*args, script=script, CLAUDE_CODE_AGENT="ex-verifier")
        assert out.returncode == 1 and "this is ex-verifier's session, and ex-" in out.stderr, (args, out)
        assert p.calls() == [] and "words" not in out.stderr + p.log + p.text("shown"), (args, p.calls())
    assert "this is" not in p.run("--next", "ex-verifier", "bg.ex-verifier", CLAUDE_CODE_AGENT="ex-verifier").stderr


def test_the_morning_run_says_sent_only_when_it_was_typed(p):
    """LOW 5 of #2362: a role whose prompt holds words is not told to finish, and the morning says so."""
    p.sessions(bg(), bg("ex-verifier", "bbbb0002"))
    body = (p.bin / "claude").read_text(encoding="utf-8")
    p.stub("claude", body.replace('if os.path.exists(HOME + "/draft") else ""',
                                  'if os.path.exists(HOME + "/draft") and a[1] == "aaaa0001" else ""'))
    (p.tmp / "draft").write_text("half a line", encoding="utf-8")
    p.stub("sleep", "#!/bin/sh\nexit 0\n")
    out = subprocess.run(["bash", os.path.join(PKG, "agents-morning.sh")], env=p.env(), input="yes\n", text=True,
                         capture_output=True, timeout=60)
    assert "sent to ex-verifier (bg.ex-verifier)" in out.stdout and "sent to ex-builder" not in out.stdout, out
    assert "ex-builder: /done-for-now was not typed - words are standing" in out.stdout, out.stdout
    assert {t[0] for t in p.calls("typed")} == {"bbbb0002"}, p.calls("typed")


def test_a_view_shows_the_role_and_then_its_next_session(p, monkeypatch, capsys):
    """Item 6: a pane's view attaches to the role's session by its id, says once that none runs, and attaches to the next
    one: a role that finishes and starts again is followed."""
    import background
    seen, turns = [], [bg(), None, None, bg(ident="eeee0005")]

    def session(role):
        if not turns:
            raise KeyboardInterrupt
        return turns.pop(0)
    monkeypatch.setattr(background, "session", session)
    monkeypatch.setattr(background.subprocess, "run", lambda args, **kw: seen.append(args))
    monkeypatch.setattr(background.time, "sleep", lambda s: None)
    # keys typed while it waited are dropped before each attach: they answer no later session (LOW 1, #2347)
    monkeypatch.setattr(sys, "stdin", type("Tty", (), {"isatty": lambda self: True})())
    monkeypatch.setattr(background.termios, "tcflush", lambda fd, what: seen.append("dropped"))
    with pytest.raises(KeyboardInterrupt):
        background.view("ex-builder")
    assert seen == ["dropped", ["claude", "attach", "aaaa0001"], "dropped", ["claude", "attach", "eeee0005"]]
    assert capsys.readouterr().out.count("ex-builder: not running - shown here when it starts") == 1
