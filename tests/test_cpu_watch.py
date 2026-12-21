"""The CPU watch (notes/PLAN-CPU-WATCH.md; the reviewer's #127 A, #129 B, #132 B): one reading a run, the mode on at
two readings under 15% and off at two over 30%, a pair 45-150 s apart; its notices to every role and to `also`'s roles
of another project; a failed read no reading. Placeholder projects, and stand-in `top`, `ps` and `lsof` first on
PATH."""
import importlib.util
import json
import os
import subprocess

import pytest

from conftest import PKG, project_config


def _watch(tmp_path, monkeypatch, cpu_watch=True):
    """(the cpu_watch module, this project's Board file, the other project's, the file `top` reads its idle from)."""
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    idle = tmp_path / "idle.txt"
    (bin_ / "top").write_text(f"#!/bin/sh\nv=$(cat '{idle}')\n[ \"$v\" = fail ] && exit 1\n"
                              "echo \"CPU usage: 1% user, 1% sys, 50.0% idle\"\n"
                              "echo \"CPU usage: 1% user, 1% sys, $v% idle\"\n", encoding="utf-8")
    (bin_ / "ps").write_text("#!/bin/sh\necho '  PID  %CPU COMM'\necho '  101  96.0 /opt/x/bin/Python'\n"
                             "echo '  102  90.0 /System/Library/fseventsd'\n", encoding="utf-8")
    (bin_ / "lsof").write_text("#!/bin/sh\n"            # `lsof -a -d cwd -p PID -Fn`: $5 the pid
                               "[ \"$5\" = 101 ] && printf 'p101\\nfcwd\\nn%s/work/ex-builder\\n' \"$HOME\"\nexit 0\n",
                               encoding="utf-8")
    for f in ("top", "ps", "lsof"):
        (bin_ / f).chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_}{os.pathsep}{os.environ['PATH']}")
    b_root = tmp_path / "b"
    (b_root / ".mishmeret").mkdir(parents=True)
    b_cfg = b_root / ".mishmeret" / "config.json"
    b_cfg.write_text(json.dumps({"project": "Bproj", "board_dir": str(b_root / "board"),
                                 "roles": [{"name": "b-operator"}],
                                 "projects": {"Example": {"config": "x", "accept": ["cpu-watch"]}}}), encoding="utf-8")
    cfg = project_config(tmp_path / "a")
    cfg["projects"] = {"Bproj": {"config": str(b_cfg), "accept": []}}
    if cpu_watch:
        cfg["cpu_watch"] = {"also": ["Bproj/b-operator"]}
    (tmp_path / "a").mkdir(exist_ok=True)
    (tmp_path / "a" / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
    monkeypatch.setenv("MISHMERET_CONFIG", str(tmp_path / "a" / "config.json"))
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("cpu_watch", os.path.join(PKG, "cpu_watch.py"))
    cw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cw)
    cw.config._LOADED.clear()
    return cw, tmp_path / "a" / "board" / "board.jsonl", b_root / "board" / "board.jsonl", idle


def _rows(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def test_the_mode_goes_on_and_off_by_a_pair_and_each_change_is_a_notice_to_every_role(tmp_path, monkeypatch, capsys):
    """On at two readings under 15% and not at one; a reading under 45 s after the last not kept, its state as it was
    (mishmeret-verifier's LOW 2: a hand run beside the job's paired nothing); off at two over 30%, and a pair over 150 s
    apart is none. Each change is one notice from "cpu-watch" to each role of the config, `"notice": true`, and one on
    the other project's Board for `also`'s role, from "Example/cpu-watch" with the same mark (NOTE 1); the ON names the
    busiest processes, each with its working folder, home as `~` (NOTE 3)."""
    cw, own, other, idle = _watch(tmp_path, monkeypatch)
    state = tmp_path / "a" / "board" / "cpu_watch.json"
    t = 1_900_000_000

    def read(v, at):
        idle.write_text(v, encoding="utf-8")
        assert cw.run(now=at) == 0
        return json.loads(state.read_text(encoding="utf-8"))

    read("20", t - 60)
    assert read("10", t).get("mode", "off") == "off" and _rows(own) == [], "one reading under 15%: no notice"
    kept = state.read_text(encoding="utf-8")
    read("5", t + 20)
    assert state.read_text(encoding="utf-8") == kept and "not kept - 20 s after the last" in capsys.readouterr().out
    assert read("12", t + 60)["mode"] == "on"
    on = _rows(own)
    assert [r["to"] for r in on] == list(cw.board.ROLES), on
    assert all((r["role"], r["notice"]) == ("cpu-watch", True) for r in on), on
    assert on[0]["text"].startswith("LOW RESOURCE MODE ON, from the CPU watch: CPU idle 10% at ") and \
        " and 12% at " in on[0]["text"], on[0]["text"]
    assert "At the top: Python (96.0%, in ~/work/ex-builder); fseventsd (90.0%)." in on[0]["text"], on[0]["text"]
    out = _rows(other)
    assert [(r["role"], r["to"], r["notice"]) for r in out] == [("Example/cpu-watch", "b-operator", True)], out
    assert read("40", t + 120)["mode"] == "on" and len(_rows(own)) == len(on), "one reading over 30%: still on"
    assert read("50", t + 400)["mode"] == "on", "280 s after the last: no pair"
    assert read("35", t + 460)["mode"] == "off"
    off = _rows(own)[len(on):]
    assert len(off) == len(on) and off[0]["text"].startswith("LOW RESOURCE MODE OFF, from the CPU watch: CPU idle "
                                                             "50% at "), off
    assert len(_rows(other)) == 2


def test_another_project_refusing_the_watch_is_said_and_the_rest_are_sent(tmp_path, monkeypatch, capsys):
    """mishmeret-verifier's NOTE 1 on the build: an `also` project whose Board does not accept "cpu-watch" (Girsa's,
    until its accept list names it) is said in the job's log; the run still ends 0, its own notices and state written,
    and the next `also` project gets its copy."""
    cw, own, other, idle = _watch(tmp_path, monkeypatch)
    c_cfg = tmp_path / "c" / "config.json"
    c_cfg.parent.mkdir()
    c_cfg.write_text(json.dumps({"project": "Cproj", "board_dir": str(tmp_path / "c" / "board"),
                                 "roles": [{"name": "c-operator"}], "projects": {"Example": {"config": "x",
                                                                                            "accept": []}}}),
                     encoding="utf-8")
    raw = json.loads((tmp_path / "a" / "config.json").read_text(encoding="utf-8"))
    raw["projects"]["Cproj"] = {"config": str(c_cfg), "accept": []}
    raw["cpu_watch"] = {"also": ["Cproj/c-operator", "Bproj/b-operator"]}
    (tmp_path / "a" / "config.json").write_text(json.dumps(raw), encoding="utf-8")
    cw.config._LOADED.clear()
    for at, v in ((1_900_000_000, "10"), (1_900_000_060, "12")):
        idle.write_text(v, encoding="utf-8")
        assert cw.run(now=at) == 0
    assert "the CPU watch: not sent to Cproj/c-operator - Cproj does not take messages from Example/cpu-watch" in \
        capsys.readouterr().err
    assert len(_rows(own)) == len(cw.board.ROLES) and len(_rows(other)) == 1, "the rest sent"
    assert json.loads((tmp_path / "a" / "board" / "cpu_watch.json").read_text(encoding="utf-8"))["mode"] == "on"
    assert not (tmp_path / "c" / "board" / "board.jsonl").exists()


def test_a_failed_read_is_no_reading_and_the_fifth_in_a_row_tells_the_operator_once(tmp_path, monkeypatch):
    """A read that fails is never idle: it breaks the pair; at the fifth in a row one message to the operator, not a
    notice - it starts a finished operator (NOTE 5) - and no more until a read succeeds."""
    cw, own, _, idle = _watch(tmp_path, monkeypatch)
    t = 1_900_000_000
    for at, v in ((t - 120, "10"), (t - 60, "fail"), (t, "10")):     # a failure between two lows, 120 s apart
        idle.write_text(v, encoding="utf-8")
        cw.run(now=at)
    assert _rows(own) == [], "a failed read breaks the pair"
    idle.write_text("fail", encoding="utf-8")
    for i in range(1, 7):
        cw.run(now=t + 60 * i)
    told = _rows(own)
    assert [(r["role"], r["to"], "notice" in r) for r in told] == [("cpu-watch", "ex-operator", False)], told
    assert told[0]["text"].startswith("The CPU watch cannot read the CPU: 5 reads in a row failed"), told[0]["text"]
    idle.write_text("10", encoding="utf-8")
    cw.run(now=t + 420)
    assert len(_rows(own)) == 1, "the reading after the failures pairs with nothing before them"
    idle.write_text("fail", encoding="utf-8")
    for i in range(1, 6):
        cw.run(now=t + 420 + 60 * i)
    assert len(_rows(own)) == 2, "a read that succeeded: the next five tell again"


def test_a_dry_run_writes_nothing_and_a_project_not_naming_the_watch_reads_nothing(tmp_path, monkeypatch, capsys):
    """--dry-run says what it would send and writes neither state nor Board; a config without `cpu_watch` refuses the
    run and --check (the install's gate: one machine, one watch); the config refuses an `also` outside `projects`."""
    cw, own, _, idle = _watch(tmp_path, monkeypatch)
    state = tmp_path / "a" / "board" / "cpu_watch.json"
    idle.write_text("10", encoding="utf-8")
    cw.run(now=1_900_000_000)
    before = state.read_text(encoding="utf-8")
    capsys.readouterr()
    assert cw.run(dry=True, now=1_900_000_060) == 0
    assert "would send to ex-operator (a notice): LOW RESOURCE MODE ON" in capsys.readouterr().out
    assert state.read_text(encoding="utf-8") == before and _rows(own) == []
    raw = json.loads((tmp_path / "a" / "config.json").read_text(encoding="utf-8"))
    for bad in ({"also": ["Cproj/c-operator"]}, {"also": "Bproj/b-operator"}, {"also": [], "x": 1}):
        (tmp_path / "a" / "config.json").write_text(json.dumps(dict(raw, cpu_watch=bad)), encoding="utf-8")
        cw.config._LOADED.clear()
        with pytest.raises(cw.config.ConfigError, match="cpu_watch is"):
            cw.config.load()
    del raw["cpu_watch"]
    (tmp_path / "a" / "config.json").write_text(json.dumps(raw), encoding="utf-8")
    cw.config._LOADED.clear()
    assert cw.run(now=1_900_000_120) == 1 and cw.main(["--check"]) == 1
    assert "does not name the CPU watch" in capsys.readouterr().err


def test_the_install_runs_the_projects_own_agents_sh_and_an_unknown_option_is_refused(tmp_path, monkeypatch):
    """agents-morning.sh --install-cpu-watch writes a plist whose command is the project's own `agents.sh --cpu-watch`
    (its shim: each run the pinned commit's - mishmeret-verifier's LOW 1), only where the config names the watch; an
    option the script does not know is refused before the morning run (a pin without the flag took it as step 1).
    HOME a placeholder folder; launchctl the suite's stub."""
    cw, _, _, _ = _watch(tmp_path, monkeypatch)
    env = dict(os.environ, HOME=str(tmp_path / "home"))
    run = lambda *a: subprocess.run(["bash", os.path.join(PKG, "agents-morning.sh"), *a], env=env, capture_output=True,
                                    text=True, encoding="utf-8", timeout=60)
    r = run("--install-cpu-watch")
    assert r.returncode == 0, r.stdout + r.stderr
    # its closing line names the state's command a session can run - never agents.sh (Board #136 A) - and it runs as
    # printed: its config its own, not this run's environment's, from a folder in no git tree (the verifier's LOW 1)
    said = r.stdout.splitlines()[-1].strip()
    assert "agents.sh" not in said and said.endswith("/cpu_watch.py --status"), r.stdout
    bare = {k: v for k, v in env.items() if k not in ("MISHMERET_CONFIG", "CLAUDE_PROJECT_DIR")}
    state = subprocess.run(said, shell=True, env=bare, cwd=tmp_path, capture_output=True, text=True, encoding="utf-8",
                           timeout=60)
    assert (state.returncode, state.stdout) == (0, "{}\n"), state.stdout + state.stderr
    plist = (tmp_path / "home" / "Library" / "LaunchAgents" / "org.example.cpu-watch.plist").read_text(encoding="utf-8")
    root = os.path.dirname(os.path.dirname(str(tmp_path / "a" / "config.json")))     # config.root(): the project's
    assert f"<string>/bin/bash</string><string>{root}/agents.sh</string><string>--cpu-watch</string>" in plist, plist
    assert "<key>StartInterval</key><integer>60</integer>" in plist
    r = subprocess.run(["bash", os.path.join(PKG, "agents.sh"), "--cpu-watch", "--status"], env=env,
                       capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert (r.returncode, r.stdout) == (0, "{}\n"), r.stdout + r.stderr       # agents.sh hands it to cpu_watch.py
    assert run("--remove-cpu-watch").returncode == 0 and not (tmp_path / "home" / "Library" / "LaunchAgents" /
                                                               "org.example.cpu-watch.plist").exists()
    r = run("--no-such-option")
    assert r.returncode == 2 and "no option --no-such-option here" in r.stderr, r.stdout + r.stderr
    assert "Step 1" not in r.stdout, r.stdout        # the morning run's first words (NIT 1: its own case)
    raw = json.loads((tmp_path / "a" / "config.json").read_text(encoding="utf-8"))
    del raw["cpu_watch"]
    (tmp_path / "a" / "config.json").write_text(json.dumps(raw), encoding="utf-8")
    r = run("--install-cpu-watch")
    assert r.returncode == 1 and "does not name the CPU watch" in r.stderr, r.stdout + r.stderr
