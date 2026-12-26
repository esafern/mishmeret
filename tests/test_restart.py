"""A role that was killed comes back with its work (notes/PLAN-TMUX-SERVERS.md, step 1): board.py's reader of it, and what
the watch and agents.sh do. A placeholder project; tmux is a stub that keeps its panes in a file, claude one that lists
what `live.json` holds."""
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta

import pytest

import board
import config
import role_sessions
from conftest import PKG, project_config

A, B, O, V = "ex-architect", "ex-builder", "ex-operator", "ex-verifier"
ROLES = ["ex-operator", "ex-builder", "ex-verifier", "ex-ui-steward", "ex-architect"]

TMUX = r'''#!%s
import json, os, sys
D, a = %r, sys.argv[1:]
with open(D + "/calls", "a") as fh:
    fh.write(json.dumps(a) + "\n")
F = D + "/panes.json"
panes = json.load(open(F)) if os.path.exists(F) else {}
def keep():
    with open(F, "w") as fh:
        json.dump(panes, fh)
to = a[a.index("-t") + 1] if "-t" in a else ""
to = to or next(iter(panes), "")          # an empty target is the active pane, as tmux has it
once = os.path.exists(D + "/once") and open(D + "/once").read() == a[0]
if once or a[0] in os.environ.get("BAD", "").split():
    how = "is cut" if once else os.environ["HOW"]
    once and os.remove(D + "/once")
    # cut at its limit, as term.sh says it. Never a real wait (test_term.py has it): with a limit of a second, a busy
    # Mac cut the calls that were well
    sys.exit({"fails": 1, "says nothing": 0, "is cut": 142}[how])
if a[0] == "has-session":
    sys.exit(0 if panes else 1)
elif a[0] == "kill-session":
    os.path.exists(F) and os.remove(F)
elif a[0] in ("new-session", "split-window"):
    p = "%%" + str(1 + max([int(k[1:]) for k in panes], default=0))
    panes[p] = {}
    keep()
    print(p)
elif a[0] == "set-option" and "-p" in a:
    panes[to][a[-2].lstrip("@")] = a[-1]
    keep()
elif a[0] == "show-options":
    print(panes.get(to, {}).get(a[-1].lstrip("@"), ""))
elif a[0] == "list-panes" and "pane_pid" not in a[-1]:
    for p, t in panes.items():
        print(p, t.get("role", ""))
elif a[0] == "list-panes":
    print(os.environ.get("SHELLS", ""))
elif a[0] == "capture-pane":
    print(os.environ.get("SCREEN", "\u276f\u00a0"))
elif a[0] == "send-keys" and "-l" in a:
    said = a[-1]
    if said == "/exit":
        open(D + "/live.json", "w").write("[]")
    panes[to]["ran"] = open(said[3:-1]).read() if said.startswith(". '") else said      # a line read from its file
    keep()
elif a[0] == "display-message":
    print("/dev/stub-" + ("node" if "claude --" in panes.get(to, {}).get("ran", "") else "zsh"))
'''


class Project:
    def __init__(self, tmp):
        self.tmp, self.state = tmp, tmp / "scratch" / "state"
        cfg = project_config(tmp)
        for r in cfg["roles"]:
            if r["name"] in (A, B, V):
                r["on_call"] = {"idle": 7200}
        self.cfg = tmp / ".claude" / "mishmeret.json"
        for d in (self.cfg.parent, self.state, tmp / "board", tmp / "tx", tmp / "bin"):
            d.mkdir(parents=True, exist_ok=True)
        self.cfg.write_text(json.dumps(cfg), encoding="utf-8")
        self.stub("tmux", TMUX % (sys.executable, str(tmp)))
        self.stub("claude", f"#!/bin/sh\ncat '{tmp}/live.json'\n")
        self.stub("sleep", "#!/bin/sh\nexit 0\n")
        self.stub("osascript", f"#!/bin/sh\necho \"$*\" >> '{tmp}/alerts'\n")
        (tmp / "live.json").write_text("[]", encoding="utf-8")
        self.env = dict(os.environ, MISHMERET_CONFIG=str(self.cfg), MISHMERET_TRANSCRIPTS=str(tmp / "tx"),
                        PATH=f"{tmp / 'bin'}{os.pathsep}{os.environ['PATH']}", TERM="dumb")
        self.env.pop("MISHMERET_BOARD_DIR", None)

    def stub(self, name, text):
        (self.tmp / "bin" / name).write_text(text, encoding="utf-8")
        (self.tmp / "bin" / name).chmod(0o755)

    def row(self, role, event, sid, minutes, **more):
        at = (datetime.now().astimezone() - timedelta(minutes=minutes)).isoformat(timespec="seconds")
        kind = {"type": "message", "msg": sid, "to": role, "role": "ex-ui-steward", "text": "q"} if event == "message" \
            else {"type": "session", "event": event, "role": role, "session": sid}
        with open(self.tmp / "board" / "board.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(dict(kind, ts=at, **more)) + "\n")

    def session(self, role, sid, *more, turn="ended"):
        """Its transcript, its last turn ended or not, and any records after."""
        recs = [{"type": "agent-setting", "agentSetting": role}, {"type": "user", "message": {"content": "work"}}]
        recs += [{"type": "system", "subtype": "turn_duration"}] if turn == "ended" else []
        (self.tmp / "tx" / f"{sid}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in [*recs, *more]),
                                                      encoding="utf-8")

    def killed(self, role, sid="k1", minutes=5, turn="ended", **more):
        self.session(role, sid, turn=turn)
        self.row(role, "start", sid, minutes + 30, source="startup")
        self.row(role, "end", sid, minutes, **dict({"reason": "other", "last": "half a word"}, **more))

    def run(self, *args):
        """agents.sh -> {role: the line typed into its pane}."""
        self.did = subprocess.run(["bash", os.path.join(PKG, "agents.sh"), *args], env=self.env, text=True, timeout=60,
                                  stdin=subprocess.DEVNULL, capture_output=True)
        return {t["role"]: t["ran"] for t in self.panes().values() if "ran" in t}

    def tmux(self, *verbs, how="is cut"):
        """From now on these calls go wrong so; none given, tmux is well again. -> the calls made before."""
        self.env.update(BAD=" ".join(verbs), HOW=how)
        calls = [json.loads(c) for c in self.text("calls").splitlines()]
        (self.tmp / "calls").unlink(missing_ok=True)
        return calls

    def panes(self):
        path = self.tmp / "panes.json"
        return json.loads(path.read_text()) if path.exists() else {}

    def open(self):
        """The roles' session there, each pane at its shell."""
        (self.tmp / "panes.json").write_text(json.dumps(
            {f"%{i}": {"role": r, "colour": "#fff"} for i, r in enumerate(ROLES, 1)}), encoding="utf-8")

    def text(self, path):
        path = self.tmp / path
        return path.read_text(encoding="utf-8") if path.exists() else ""

    @property
    def log(self):
        return self.text("scratch/state/next.log")


@pytest.fixture
def p(tmp_path, monkeypatch):
    made = Project(tmp_path)
    for name in ("MISHMERET_CONFIG", "MISHMERET_TRANSCRIPTS"):
        monkeypatch.setenv(name, made.env[name])
    monkeypatch.delenv("MISHMERET_BOARD_DIR", raising=False)
    config._LOADED.clear()
    yield made
    config._LOADED.clear()


due = lambda: board.due(live=[])


def test_a_kill_is_told_from_an_end_that_someone_chose(p):
    """By the role's own last row: ended with words, no closing sentence, the reason "other"."""
    assert board.killed(B) is None and board.comes_back(B) is None, "no row"
    p.killed(B)
    assert (board.killed(B)["session"], board.killed(B)["times"], board.comes_back(B)) == ("k1", 1, "k1")
    p.row(B, "start", "k1", 4, source="resume")
    assert board.killed(B) is None, "it goes on"
    for i, chosen in enumerate((dict(reason="prompt_input_exit"), dict(reason="quit"), dict(reason="clear"),
                                dict(said="exit", last=None))):
        p.killed(B, f"c{i}", 3, **chosen)
        assert board.killed(B) is None and board.comes_back(B) is None, chosen
    p.killed(V, "gone")
    p.row(V, "start", "g2", 3, source="startup")
    assert board.comes_back(V) is None and board.comes_back(V, unfinished=True) == "g2", "a start with no end"


def test_a_second_sessions_end_hides_no_kill(p):
    """The verifier's LOW 2 (#2768): on 12-14 four sessions of one role ended in one second, a second one's row last."""
    p.killed(B, "own")
    p.row(B, "end", "second", 5, reason="other", last="its words", name=f"{B}-2")
    assert board.comes_back(B) == "own" == board.comes_back(B, unfinished=True)


def test_after_a_restart_nothing_that_ended_before_it_is_a_kill(p):
    p.killed(B)
    (p.state / "restarted").touch()
    assert board.killed(B) is None and board.comes_back(B) is None
    os.utime(p.state / "restarted", (time.time() - 3600,) * 2)
    assert board.comes_back(B) == "k1", "one an hour before the kill"


@pytest.mark.parametrize("late", [0, 3])
def test_what_restart_itself_ends_is_no_kill(p, late):
    """LOW 1 of #2774: a role leaves the list of running sessions before its end hook has written its row, here `late`
    seconds after the kill."""
    p.session(B, "k1", turn="cut")
    p.row(B, "start", "k1", 30, source="startup")
    kill = 'elif a[0] == "kill-session":\n'
    p.stub("tmux", (TMUX % (sys.executable, str(p.tmp))).replace(kill, kill + (
        "    import datetime\n"
        f"    at = (datetime.datetime.now().astimezone() + datetime.timedelta(seconds={late})).isoformat(timespec='seconds')\n"
        f"    open({str(p.tmp / 'board' / 'board.jsonl')!r}, 'a').write(json.dumps(dict(type='session', event='end', "
        f"role={B!r}, session='k1', reason='other', last='half', ts=at)) + chr(10))\n")))
    p.open()
    typed = p.run("--restart")
    assert "half" in p.text("board/board.jsonl") and B not in typed and board.killed(B) is None


def test_restart_leaves_its_file_though_the_sessions_cannot_be_read_again(p):
    """The exit between the kill and the start: what it ended was ended to start anew all the same."""
    p.stub("claude", f"#!/bin/sh\n[ -e '{p.tmp}/panes.json' ] || exit 1\ncat '{p.tmp}/live.json'\n")
    p.open()
    p.run("--restart")
    assert p.did.returncode == 1 and "could not be read again" in p.did.stderr and (p.state / "restarted").exists()


def newer(p, role):
    """A later session of the role's name, whose rows never reached the Board."""
    p.session(role, "newer")
    os.utime(p.tmp / "tx" / "newer.jsonl", (time.time() + 5,) * 2)


@pytest.mark.parametrize("args", [["--watch"], [B]])
def test_a_newer_session_of_the_role_is_not_resumed_for_the_killed_one(p, args):
    p.killed(B)
    newer(p, B)
    p.row(B, "message", 1, 1)
    p.open()
    assert "--resume" not in p.run(*args)[B]


def test_a_role_on_call_with_a_newer_session_is_left_at_a_start(p):
    p.killed(B)
    newer(p, B)
    p.open()
    assert B not in p.run()

def test_a_role_killed_in_a_turn_is_due_and_one_that_had_ended_it_waits(p):
    p.killed(B, turn="cut")
    p.killed(V, "v1")
    p.row(A, "end", "no-file", 5, reason="other", last="words")
    assert due() == [(B, "start", "killed in a turn")], "the architect's transcript is not there: not known"
    p.row(V, "message", 1, 1)
    assert (V, "start", "message #1") in due()


def test_the_third_kill_in_a_day_is_told_and_not_resumed(p):
    """The architect's 16: a session that dies of its own work does not come back for ever, nor the next day."""
    p.killed(B, "old", 26 * 60, turn="cut")
    p.killed(B, "k1", 100, turn="cut")
    p.killed(B, "k2", 60, turn="cut")
    assert board.comes_back(B) == "k2" and due() == [(B, "start", "killed in a turn")], "two in a day, one before"
    p.killed(B, "k3", 5, turn="cut")
    assert board.comes_back(B) is None
    (role, what, why), = due()
    assert (role, what) == (B, "stopped") and why.startswith("killed 3 times in a day, the last at ")
    p.row(B, "message", 1, 1)
    assert due() == [(B, "stopped", why), (B, "start", "message #1")]
    p.open()
    typed = p.run("--watch")
    assert "claude --agent" in typed[B] and "--resume" not in typed[B], typed
    assert p.text("alerts").count("not resumed again") == 1 and "not resumed again" in p.log
    (p.tmp / "panes.json").unlink()
    p.open()
    p.run("--watch")
    assert p.text("alerts").count("not resumed again") == 1, "told once"


def test_a_role_stopped_at_its_third_kill_is_so_the_next_day(p):
    for i, m in enumerate((26 * 60, 25 * 60, 24 * 60)):
        p.killed(B, f"k{i}", m, turn="cut")
    assert board.comes_back(B) is None and [d[1] for d in due()] == ["stopped"]


def test_the_copy_of_a_session_that_went_on_elsewhere_is_not_resumed(p):
    """LOW 1 (#2768); and one that was gone back to is."""
    went = {"type": "continued-in", "continuedInSessionId": "other"}
    found = lambda: role_sessions.resumable([str(f) for f in (p.tmp / "tx").glob("*.jsonl")], {B})
    p.session(B, "k1", went, {"type": "system", "subtype": "x"})
    assert found() == {}
    p.session(B, "k1", went, {"type": "user", "message": {"content": "back"}})
    assert found()[B][0] == "k1"


@pytest.mark.parametrize("args, does", [(["--watch"], "message #1"), ([B], "by hand"), ([], None)])
def test_whatever_starts_a_killed_role_resumes_it(p, args, does):
    p.killed(B)
    p.killed(O, "o1", reason="prompt_input_exit")
    p.row(B, "message", 1, 1)
    p.open()
    typed = p.run(*args)
    line = typed[B]
    assert " claude --resume k1 --agent ex-builder --name ex-builder " in line and "is resumed here with its context" in line
    assert "this session was killed" in line and (does is None or f"started again ({does.replace(':', '')})" in line), line
    assert does is None or f"MISHMERET_WOKEN='{does}'" in line, line
    assert ["send-keys", "-t", "%2", "-l", f". '{p.state}/start-ex-builder.sh'"] in \
        [json.loads(c) for c in p.text("calls").splitlines()], "from a file: typed, a long line is cut at 1,024 bytes"
    if not args:
        assert "--resume" not in typed[O] and V not in typed, "an exit by hand: fresh; on call with nothing cut: left"


@pytest.mark.parametrize("there", [True, False])
@pytest.mark.parametrize("args", [[], ["--resume"], ["--restart"]])
def test_agents_sh_starts_a_role_on_call_that_was_cut(p, args, there):
    """#424: --resume passed over every role on call. A killed one is started by any start but --restart, one that is
    gone or left by --resume alone, one that finished by none; in a new session and in a running one."""
    p.killed(B, turn="cut")
    p.killed(V, "v1", reason="prompt_input_exit")
    p.killed(A, "a1", said="again", last=None)
    if there:
        p.open()
    typed = p.run(*args)
    assert sorted(t["role"] for t in p.panes().values()) == sorted(ROLES), p.did
    cut = {r for r in (A, B, V) if r in typed}
    assert cut == {"--resume": {B, V}, "--restart": set()}.get((args or [""])[0], {B}), (typed, p.did)
    assert all("--resume" in typed[r] for r in cut)
    assert (p.state / "restarted").exists() == (args == ["--restart"])
    assert not (p.state / "starting").exists()


def test_the_watch_makes_the_whole_session_and_says_so(p):
    """#426: the watch's own had one pane under another, no label and no pane for the rest."""
    p.killed(B, turn="cut")
    p.killed(V, "v1", reason="quit")
    p.row(V, "message", 1, 1)
    p.run("--watch")
    did, page = [json.loads(c) for c in p.text("calls").splitlines()], [t["role"] for t in p.panes().values()]
    assert page == ["ex-ui-steward", A, O, V, B], "the page's order"
    assert [c[1] for c in did if c[0] == "split-window"] == ["-h", "-v", "-h", "-v"]
    assert any("pane-border-status" in c for c in did) and any(c[0] == "select-layout" for c in did)
    told, = p.text("alerts").splitlines()
    assert "session was gone and is made again - resumed: ex-builder; started fresh: ex-verifier; not started: " in told
    assert all(r in told.split("not started: ")[1] for r in (O, "ex-ui-steward", A)), told
    assert not (p.state / "starting").exists()
    p.run("--watch")
    assert len(p.text("alerts").splitlines()) == 1, "there now"


def test_two_starts_never_go_at_once(p):
    """The architect's 14: a pass between the session's making and a role's tag would start it a second time."""
    p.killed(B, turn="cut")
    lock = p.state / "starting"
    lock.mkdir()
    (lock / "pid").write_text(f"{os.getpid()}\n")
    assert p.run("--watch") == {} and p.panes() == {} and "a start of the roles is going" in p.log
    assert p.run(B) == {} and p.did.returncode == 1 and "a start of the roles is going" in p.did.stderr
    assert p.run() == {} and p.did.returncode == 1 and "nothing started" in p.did.stderr
    assert lock.exists(), "another's lock is not taken away"
    os.utime(lock, (time.time() - 3600,) * 2)
    assert B in p.run("--watch"), "an hour old: no lock"
    (p.tmp / "panes.json").unlink()
    (p.state / f"{B}.next-started").unlink()
    lock.mkdir()
    (lock / "pid").write_text("99999999\n")
    assert B in p.run("--watch") and not lock.exists(), "its script gone: no lock"


def part(start, end, script, *env):
    """`script` run by bash after agents.sh's own lines from `start` to `end`."""
    with open(os.path.join(PKG, "agents.sh"), encoding="utf-8") as fh:
        src = fh.read()
    return subprocess.run(["env", *env, "bash", "-c", f"{src[src.index(start):src.index(end)]}\n{script}"],
                          capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)


def test_of_two_takers_in_one_instant_one_has_the_lock(p):
    """Note 1 of #2774: looked at first and made after, the second's `rm -rf` took the first's away, 7 of 80 rounds. Here
    another takes it in the instant of the look."""
    lock = p.state / "starting"
    part("take_start() {", "release_start() {", "release_start() { :; }\ngoing_start() {\n"
         "  mkdir \"$STARTING\" && echo another > \"$STARTING/pid\" && touch \"$STARTING.others\"; return 1\n}\ntake_start",
         f"STARTING={lock}")
    others = (p.state / "starting.others").exists()
    assert (lock / "pid").read_text().strip().isdigit() and not others, "both have it"


def test_a_start_by_hand_waits_for_the_watchs_and_goes_on(p):
    p.killed(B)
    lock = p.state / "starting"
    lock.mkdir()
    (lock / "pid").write_text(f"{os.getpid()}\n")
    p.stub("sleep", f"#!/bin/sh\nrm -rf '{lock}'\nexit 0\n")
    assert B in p.run()


def test_the_words_a_shell_reads_are_plain():
    out = part("resumed_words() {", "view_in() {", "resumed_words", "MODE=--watch", "WOKEN=a'b; $(x) #1").stdout
    assert "'" not in out and "$" not in out and "ab x #1" in out, out


def test_a_role_that_runs_elsewhere_is_not_said_to_be_down(p):
    p.killed(B, turn="cut")
    (p.tmp / "live.json").write_text(json.dumps([{"name": O, "sessionId": "o9", "status": "idle", "kind": "interactive",
                                                  "pid": 1}]))
    p.session(O, "o9")
    p.run("--watch")
    assert O not in p.text("alerts").split("not started: ")[1]


def test_a_start_by_name_says_nothing_of_a_broken_pipe(p):
    """#2507: the role's pane the first of five, the list left there, and its writer said so in the reviewer's terminal,
    three times. Seen where SIGPIPE is ignored, as there."""
    p.open()
    out = subprocess.run(["bash", os.path.join(PKG, "agents.sh"), O], env=p.env, text=True, timeout=60,
                         stdin=subprocess.DEVNULL, capture_output=True, restore_signals=False)
    assert out.returncode == 0 and "started in %1" in out.stdout and "write error" not in out.stderr, out


def test_the_lock_is_let_go_before_the_attach(p):
    """`exec tmux attach-session` keeps agents.sh's process id while the window is open, and runs no EXIT trap."""
    p.stub("tmux", (TMUX % (sys.executable, str(p.tmp))).replace("import json, os, sys\n", (
        "import json, os, sys\nif sys.argv[1] in ('attach-session', 'new-session', 'kill-session'):\n"
        f"    open({str(p.tmp)!r} + '/held', 'a').write(sys.argv[1] + str(os.path.isdir({str(p.state)!r} + '/starting')) + ' ')\n"), 1))
    p.run()
    assert p.text("held") == "new-sessionTrue attach-sessionFalse "
    p.run("--restart")
    assert p.text("held").endswith(" attach-sessionFalse kill-sessionTrue new-sessionTrue attach-sessionFalse ")
    p.run()
    assert p.text("held").endswith("new-sessionTrue attach-sessionFalse attach-sessionFalse "), "a running session too"


# A CALL TO TMUX THAT WAS CUT IS NOT TAKEN FOR ONE THAT WORKED (notes/PLAN-TIMEOUT-MANAGER.md, B; Board #203 A)
@pytest.mark.parametrize("there", [True, False])
@pytest.mark.parametrize("how", ["fails", "says nothing", "is cut"])
def test_a_role_with_no_pane_made_is_started_in_no_others(p, how, there):
    """An empty pane's id is, to tmux, the active pane: the role's tag was written over another's, and its line typed
    there. Its own pane, in the session there or in a new one; the next pass makes it."""
    p.killed(B, turn="cut")
    if there:
        p.open()
        (p.tmp / "panes.json").write_text(json.dumps({k: v for k, v in p.panes().items() if v["role"] != B}))
    before = p.panes()
    p.tmux("split-window", how=how)
    assert p.run("--watch") == {} and "no pane for it - nothing done" in p.log, p.did
    after = p.panes()
    assert after == before if there else [t["role"] for t in after.values()] == ["ex-ui-steward"], after
    if not there:
        assert f"no pane could be made for {A}" in p.did.stderr, p.did
    p.tmux()
    assert list(p.run("--watch")) == [B] and {k: v for k, v in p.panes().items() if k in after} == after, p.panes()


@pytest.mark.parametrize("runner", ["claude", "pi"])
def test_a_start_that_was_cut_off_is_typed_with_no_enter_and_tried_at_the_next_pass(p, runner):
    """Its stamp stood for ten minutes, though nothing was started."""
    if runner == "pi":
        cfg = json.loads(p.cfg.read_text(encoding="utf-8"))
        next(r for r in cfg["roles"] if r["name"] == B)["runner"] = "pi"
        cfg["transcripts"] = {"claude": cfg.pop("claude_projects"), "pi": str(p.tmp / "pi")}
        p.cfg.write_text(json.dumps(cfg), encoding="utf-8")
        p.row(B, "message", 1, 1)
    p.killed(B, turn="cut")
    p.open()
    p.tmux("send-keys")
    p.run("--watch")
    assert "typed, but its pane is still at its shell" in p.log, (p.log, p.did)
    assert [c[3] for c in p.tmux() if c[0] == "send-keys"] == ["-l"], "the text alone, no Enter"
    assert B in p.run("--watch"), p.log


@pytest.mark.parametrize("args", [["--watch"], [B], [], ["--restart"]])
def test_no_answer_is_not_no_session(p, args):
    """A second session beside the one there, or a restart that ended nothing and started all."""
    p.killed(B, turn="cut")
    p.open()
    p.tmux("has-session")
    assert p.run(*args) == {}
    assert {c[0] for c in p.tmux()} == {"has-session"}, p.did
    assert "tmux gave no answer" in (p.log if args == ["--watch"] else p.did.stderr), (p.log, p.did)
    assert p.did.returncode == (args != ["--watch"]) and not (p.state / "starting").exists()


def test_panes_that_were_not_listed_are_there_all_the_same(p):
    """A role with a pane was given a second one, split from whichever was active."""
    p.killed(B, turn="cut")
    p.open()
    p.tmux("list-panes")
    assert p.run("--watch") == {} and "no pane for it" in p.log, p.did
    assert "split-window" not in {c[0] for c in p.tmux()} and len(p.panes()) == 5


@pytest.mark.parametrize("cut", ["send-keys", "capture-pane", "list-panes"])
def test_a_ring_that_was_cut_off_is_no_ring(p, cut):
    """Not logged as rung, so the next pass rings it; with no screen read, or no pane found, nothing is typed."""
    p.session(B, "s1")
    p.row(B, "start", "s1", 30, source="startup")
    p.row(B, "message", 1, 1)
    p.open()
    (p.tmp / "live.json").write_text(json.dumps([{"name": B, "status": "idle", "sessionId": "s1", "pid": os.getpid(),
                                                  "kind": "interactive"}]), encoding="utf-8")
    p.env["SHELLS"] = f"{os.getppid()} %2"
    p.tmux(cut)
    p.run("--watch")
    assert "rang it" not in p.log and '"ring"' not in p.text("board/board.jsonl"), p.log
    assert [c[3] for c in p.tmux() if c[0] == "send-keys"] == (["-l"] if cut == "send-keys" else [])
    assert "message #1 for you" in p.run("--watch").get(B, "") and "rang it (message #1)" in p.log, (p.log, p.did)


def test_a_finish_that_was_not_typed_is_told(p):
    """--next: a /clear cut off is followed by no /exit and no start, and the reviewer is told."""
    cfg = json.loads(p.cfg.read_text(encoding="utf-8"))
    cfg["night"]["finish_pause"] = 0
    p.cfg.write_text(json.dumps(cfg), encoding="utf-8")
    p.open()
    p.tmux("send-keys")
    p.run("--next", B, "%2")
    assert [c[-1] for c in p.tmux() if c[0] == "send-keys"] == ["/clear"], p.log
    assert "/clear was not typed: the terminal did not take it" in p.text("alerts"), p.log
    p.tmux("show-options")
    p.run("--next", B, "%2")
    assert "send-keys" not in {c[0] for c in p.tmux()} and "was not given to it" not in p.log, p.log
    assert "tmux gave no answer, so nothing was typed" in p.text("alerts"), p.log


# THE CALLERS THAT READ A SILENCE AS AN ANSWER (mishmeret-verifier's MEDIUM 1-2 and LOW 1 on #2803)
def in_its_pane(p, minutes, *said, **night):
    """The builder live and idle in %2, its last turn `minutes` ago with these words."""
    cfg = json.loads(p.cfg.read_text(encoding="utf-8"))
    cfg["night"].update({"finish_pause": 0, "finish_exit_command": "/done-and-out"}, **night)
    p.cfg.write_text(json.dumps(cfg), encoding="utf-8")
    at = lambda m: (datetime.now().astimezone() - timedelta(minutes=m)).isoformat(timespec="seconds")
    words = "\n\n".join(("All landed.", *said))
    recs = [{"type": "agent-setting", "agentSetting": B},
            {"type": "user", "timestamp": at(minutes + 1), "message": {"role": "user", "content": "work"}},
            {"type": "assistant", "timestamp": at(minutes), "message": {
                "model": "placeholder-model", "content": [{"type": "text", "text": words}],
                "usage": {"input_tokens": 10, "output_tokens": 5}}},
            {"type": "system", "subtype": "turn_duration", "timestamp": at(minutes)}]
    path = p.tmp / "tx" / "s1.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in recs), encoding="utf-8")
    os.utime(path, (time.time() - minutes * 60,) * 2)
    p.row(B, "start", "s1", minutes + 30, source="startup")
    p.open()
    (p.tmp / "live.json").write_text(json.dumps([{"name": B, "status": "idle", "sessionId": "s1", "pid": os.getpid(),
                                                  "kind": "interactive"}]), encoding="utf-8")
    p.env["SHELLS"] = f"{os.getppid()} %2"


typed = lambda calls: [(c[2], c[-1]) for c in calls if c[0] == "send-keys" and "-l" in c]
READY = "The session is ready to clear and exit."


@pytest.mark.parametrize("cut, said, sent", [
    ("list-panes", [READY], ["/clear", "/exit"]), ("capture-pane", [], ["/clear", "/exit"]),
    ("send-keys", [READY], ["/clear", "/clear", "/exit"]), ("send-keys", [], ["Has this session finished"]),
    ("send-keys", None, ["/done-and-out"])])
def test_a_night_run_asks_nothing_for_a_silence(p, cut, said, sent):
    """One call cut in the night: a role that had said it is ready was asked to report back, in another role's pane or
    in its own; a /clear cut off was followed by /exit. Words typed with no Enter are not typed over: left open, told."""
    in_its_pane(p, 10 if said is not None else 6000, *(said or []))
    night = p.state / "night" / datetime.now().date().isoformat()
    night.mkdir(parents=True)
    if said is not None:
        (night / "ex-builder.land-sent").touch()
        os.utime(night / "ex-builder.land-sent", (time.time() - 1200,) * 2)
    p.stub("ioreg", "#!/bin/sh\necho '  \"HIDIdleTime\" = 9000000000000'\n")
    p.stub("caffeinate", "#!/bin/sh\nexit 0\n")
    p.env.update({"SCREEN": READY} if cut == "capture-pane" else {})
    p.tmux()
    (p.tmp / "once").write_text(cut, encoding="utf-8")
    subprocess.run(["bash", os.path.join(PKG, "agents-morning.sh"), "--night"], env=p.env, timeout=120,
                   stdin=subprocess.DEVNULL, capture_output=True)
    log, got = (night / "log.txt").read_text(encoding="utf-8"), typed(p.tmux())
    assert not (p.tmp / "once").exists() and {pane for pane, _ in got} == {"%2"}, (got, log)
    assert [w[:len(s)] for (_, w), s in zip(got, sent)] == sent and len(got) == len(sent), (got, log)
    if sent[-1] == "/exit":
        assert "tmux gave no answer - looked at again next pass" in log, log
        assert "ex-builder: not running - closed " in log, log
    else:
        assert "not typed - the terminal did not take it; left open for you" in p.text("alerts"), log


def test_a_fenced_roles_finish_waits_for_the_pass_that_finds_its_pane(p):
    """Its close file, taken once, was taken with no pane found: the role was never closed, and no word said so."""
    in_its_pane(p, 5, READY)
    cfg = json.loads(p.cfg.read_text(encoding="utf-8"))
    p.cfg.write_text(json.dumps(dict(cfg, fence={"hand": [B], "roles": [B]})), encoding="utf-8")
    (p.state / "closing" / B).mkdir(parents=True)
    (p.state / "closing" / B / "%2").write_text(f"s1 {'a' * 32}\n{READY}", encoding="utf-8")
    p.tmux("list-panes")
    p.run("--watch")
    assert not (p.state / "closing" / f"{B}.taken").exists() and not typed(p.tmux()), p.log
    p.run("--watch")
    until = time.time() + 30
    while time.time() < until and "/exit" not in p.text("calls"):
        time.sleep(0.2)
    assert ("%2", "/clear") in typed(p.tmux()), p.log


@pytest.mark.parametrize("cut", ["list-panes", "show-options"])
def test_a_role_due_its_finish_is_not_said_to_run_elsewhere_for_a_silence(p, cut):
    in_its_pane(p, 400)
    p.tmux(cut)
    p.run("--watch")
    assert "due its finish" in p.log and "tmux gave no answer - the next pass looks again" in p.log, p.log
    assert not typed(p.tmux()) and "outside its pane" not in p.text("alerts"), p.log
    p.run("--watch")
    assert typed(p.tmux()) == [("%2", "/done-and-out")], p.log


def test_a_start_by_hand_says_that_the_panes_were_not_listed(p):
    p.open()
    p.tmux("list-panes")
    p.run()
    assert "tmux did not list the panes" in p.did.stderr and "every role in it" not in p.did.stdout, p.did
