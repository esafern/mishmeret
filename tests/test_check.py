"""check.py, the check wrapper (notes/PLAN-CHECK-WRAPPER.md): the command's own status kept, its output's end shown."""
import json
import os
import subprocess
import sys
import time

import pytest

from conftest import PKG

CHECK = os.path.join(PKG, "check.py")


def check(tmp_path, *args):
    return subprocess.run([sys.executable, CHECK, str(tmp_path / "log"), *args], capture_output=True, text=True,
                          timeout=60)


def gone(pid):
    """Whether `pid` is gone within 5 seconds: a killed orphan answers until launchd reaps it (9 of 60 at a first look,
    7 ms at the longest); one that was not killed sleeps 60."""
    end = time.monotonic() + 5
    while time.monotonic() < end:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        time.sleep(0.02)
    return False


def test_the_wrapper_exits_with_the_commands_own_status_and_prints_it_last(tmp_path):
    for code in (0, 1, 3):
        r = check(tmp_path, "--", "sh", "-c", f"echo out; echo err >&2; exit {code}")
        assert r.returncode == code, (code, r)
        assert r.stdout.splitlines()[-1].startswith(f"rc={code} "), r.stdout
        assert (tmp_path / "log").read_text() == "out\nerr\n"           # stderr to the log too
    r = check(tmp_path, "--", "sh", "-c", "kill -TERM $$")              # a signal reads as a shell gives it
    assert r.returncode == 143 and "rc=143" in r.stdout, r
    r = check(tmp_path, "--", "no-such-program-here")
    assert r.returncode == 127 and "rc=127" in r.stdout, r
    script = tmp_path / "no-shebang"                                     # mishmeret-verifier's NIT 2 on the build
    script.write_text("echo hi\n")
    script.chmod(0o755)
    r = check(tmp_path, "--", str(script))
    assert r.returncode == 126 and "rc=126" in r.stdout and "cannot write the log" not in r.stderr, r


def test_the_wrapper_prints_the_logs_last_lines(tmp_path):
    r = check(tmp_path, "--", "seq", "50")
    assert r.stdout.splitlines()[:-1] == [str(i) for i in range(31, 51)], r.stdout       # 20 by default
    r = check(tmp_path, "-n", "5", "--", "seq", "50")
    assert r.stdout.splitlines()[:-1] == ["46", "47", "48", "49", "50"], r.stdout
    r = check(tmp_path, "-n", "0", "--", "seq", "50")
    assert r.stdout.splitlines() == [f"rc=0  (all of it: {tmp_path / 'log'})"], r.stdout
    assert (tmp_path / "log").read_text().split() == [str(i) for i in range(1, 51)]


def test_with_no_log_named_each_run_writes_a_new_one_and_names_it():
    """mishmeret-architect's condition 1: the refusal's filled-in line names no LOG, and two checks never share one."""
    paths = []
    for _ in range(2):
        r = subprocess.run([sys.executable, CHECK, "-n", "2", "--", "seq", "5"], capture_output=True, text=True,
                           timeout=60)
        last = r.stdout.splitlines()[-1]
        assert r.returncode == 0 and r.stdout.splitlines()[:-1] == ["4", "5"] and last.startswith("rc=0 "), r
        paths.append(last.split("(all of it: ")[1].rstrip(")"))
        assert open(paths[-1]).read().split() == ["1", "2", "3", "4", "5"]
    assert paths[0] != paths[1], paths
    for p in paths:
        os.unlink(p)


def test_land_pys_gate_and_its_tests_named_run_through_the_one_function(tmp_path, monkeypatch, capsys):
    """mishmeret-architect's condition 2: check.run_to_log is the one function that runs a command to a log."""
    import check as check_py
    import land
    ran = []

    def fake(command, log=None, cwd=None, env=None, timeout=None):
        ran.append((command[-6:], cwd, timeout, env["PYTHONPATH"].split(os.pathsep)[0]))
        (tmp_path / "pytest.log").write_text("FAILED test_x\n1 failed\n")
        return 1, str(tmp_path / "pytest.log")
    monkeypatch.setattr(check_py, "run_to_log", fake)
    assert land.run_gate(str(tmp_path), "landing") == 1
    assert land.run_pytest("the tests named", str(tmp_path), ["test_x.py"]) == 1
    assert len(ran) == 2 and [r[1] for r in ran] == [str(tmp_path)] * 2 and ran[1][0][0] == "test_x.py", ran
    # the record's plugin, its folder alone first on the path (V162 LOW 1), and the time limit (items 1, 4)
    assert all(r[0][-2:] == ["-p", "pytest_record"] for r in ran), ran
    assert {r[3] for r in ran} == {land.RECORD_DIR}
    assert [f for f in os.listdir(land.RECORD_DIR) if f.endswith(".py")] == ["pytest_record.py"]
    assert {r[2] for r in ran} == {land.GATE_TIMEOUT}
    out = capsys.readouterr().out
    assert "gate (landing) in" in out and "exit 1: 1 failed" in out and "FAILED test_x" in out, out


def test_the_gate_runs_on_the_projects_python_from_the_main_clone(tmp_path, monkeypatch):
    """#102 (girsa-operator's record, 2026-12-08 09:11Z: `python3 tools/land.py commit` gated under a Python with no
    pytest, red; the same commit under venv/bin/python passed). The gate's Python is the config's `python`, taken from
    the main clone - here a worktree with no venv of its own; with none named, this process's own; one named but
    missing, refused, never a fall-back."""
    import config
    import check as check_py
    import land
    from conftest import write_project
    git = lambda cwd, *a: subprocess.run(["git", "-C", str(cwd), *a], check=True, capture_output=True, text=True)
    main, tree = tmp_path / "main", tmp_path / "tree"
    main.mkdir()
    git(main, "init", "-q", "-b", "main")
    git(main, "commit", "-q", "--allow-empty", "-m", "placeholder")
    git(main, "worktree", "add", "-q", "-b", "feature", str(tree))
    venv = main / "venv" / "bin" / "python"
    venv.parent.mkdir(parents=True)
    venv.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    venv.chmod(0o755)
    ran = []

    def fake(command, log=None, cwd=None, env=None, timeout=None):
        ran.append(command[0])
        (tmp_path / "pytest.log").write_text("1 passed\n")
        with open(env["MISHMERET_PYTEST_RECORD"], "w") as fh:          # what the plugin writes
            fh.write('{"test_x.py::test_x": "passed"}')
        return 0, str(tmp_path / "pytest.log")
    monkeypatch.setattr(check_py, "run_to_log", fake)
    for python, want in (("venv/bin/python", str(venv)), (None, sys.executable)):
        path = write_project(tree, python=python)
        if python is None:          # none named (Mishmeret's own config): the placeholder's own `python` taken out
            with open(path, encoding="utf-8") as fh:
                raw = json.load(fh)
            del raw["python"]
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(raw, fh)
        monkeypatch.setenv("MISHMERET_CONFIG", path)
        monkeypatch.setattr(config, "_LOADED", {})
        assert land.run_gate(str(tree), "landing") == 0 and ran[-1] == want, (python, ran)
    monkeypatch.setenv("MISHMERET_CONFIG", write_project(tree, python="venv/bin/gone"))
    monkeypatch.setattr(config, "_LOADED", {})
    with pytest.raises(land.Refused, match=r"the config's python is 'venv/bin/gone', and .*main/venv/bin/gone is not"):
        land.run_gate(str(tree), "landing")
    assert len(ran) == 2


def test_the_record_of_what_ran_holds_each_tests_outcome_and_a_run_that_wrote_none_is_refused(tmp_path):
    """notes/PLAN-TEST-AUDIT-CODE.md item 1 (mishmeret-architect's condition 8): the plugin pytest_record/ writes each
    test's outcome - passed, failed, skipped, xfailed, deselected - read by id, not from the summary line; a run that
    exits 0 and writes none (`--version`, the plugin turned off) is refused. Real pytest."""
    import land
    mark = lambda name: "@pytest.mark." + name + "\n"     # built in pieces: the lane check reads a test file's words
    (tmp_path / "test_x.py").write_text(
        "import pytest\n\n\ndef test_pass():\n    pass\n\n\ndef test_fail():\n    assert False\n\n\n"
        + mark("sk" + "ip") + "def test_out():\n    pass\n\n\n" + mark("xf" + "ail")
        + "def test_xf():\n    assert False\n\n\ndef test_other():\n    pass\n", encoding="utf-8")
    # V167 HIGH 1: a conftest that clears MISHMERET_* at import, as Mishmeret's own does; the plugin read its path first
    (tmp_path / "conftest.py").write_text("import os\n\nfor k in [k for k in os.environ if k.startswith('MISHMERET_')]:"
                                          "\n    del os.environ[k]\n", encoding="utf-8")
    ran = {}
    assert land.run_pytest("the tests named", str(tmp_path), ["test_x.py", "-k", "not other"], record=ran) == 1
    assert ran == {"test_x.py::test_pass": "passed", "test_x.py::test_fail": "failed", "test_x.py::test_out": "skipped",
                   "test_x.py::test_xf": "xfailed", "test_x.py::test_other": "deselected"}, ran
    with pytest.raises(land.Refused, match="exited 0 and wrote no record of what ran"):
        land.run_pytest("the tests named", str(tmp_path), ["--version"])
    ran.clear()         # the arguments cannot turn it off: land.py's own `-p pytest_record` comes after them
    assert land.run_pytest("the tests named", str(tmp_path), ["test_x.py", "-k", "pass", "-p", "no:pytest_record"],
                           record=ran) == 0
    assert ran["test_x.py::test_pass"] == "passed", ran


def test_a_check_past_its_time_limit_is_killed_with_its_process_group(tmp_path):
    """notes/PLAN-TEST-AUDIT-CODE.md item 4 (mishmeret-architect's condition 12; the audit's first run stalled in the
    gate): past `timeout` the command's whole process group is killed - a child it left running in the background too
    - exit 124, said in the log; within it, the command's own status."""
    import time
    import check as check_py
    kid = tmp_path / "kid"
    started = time.monotonic()
    rc, log = check_py.run_to_log(["sh", "-c", f"sleep 60 & echo $! > {kid}; sleep 60"], timeout=1)
    assert rc == 124 and time.monotonic() - started < 20, rc
    text = open(log, encoding="utf-8").read()
    assert "timed out after 1 s: its process group killed" in text and "SURVIVED" not in text, text
    assert gone(int(kid.read_text()))                       # the background child went with the group
    os.unlink(log)
    rc, log = check_py.run_to_log(["sh", "-c", "exit 3"], timeout=30)
    assert rc == 3
    os.unlink(log)


def test_a_kill_refused_eperm_by_an_exiting_group_is_no_126(tmp_path, monkeypatch):
    """The audit's finding 8 (#638; Board #82 A): on macOS killpg on a group whose members are exiting fails EPERM, not
    ESRCH. It had escaped to the `except OSError` meant for a command that cannot start, and a timed-out check read
    126 at random (the operator's landing gate, #635). A stub killpg refusing the SIGKILL and the survivor probe with
    PermissionError, as macOS does: still 124 and the time-out said; a stop's kill refused so is no 126 either; and a
    command that cannot start is still 126."""
    import signal
    import check as check_py
    real = os.killpg

    def refusing(pgid, sig):
        if sig in (signal.SIGKILL, 0):
            raise PermissionError(1, "Operation not permitted")
        return real(pgid, sig)
    monkeypatch.setattr(check_py.os, "killpg", refusing)
    rc, log = check_py.run_to_log(["sh", "-c", "sleep 60"], timeout=1)
    text = open(log, encoding="utf-8").read()
    assert rc == 124 and "timed out after 1 s" in text and "not permitted" not in text, (rc, text)
    os.unlink(log)
    monkeypatch.setattr(check_py, "STOPPING", [True])      # a stop before the group was live: its kill refused EPERM
    rc, log = check_py.run_to_log(["sh", "-c", "exit 0"], timeout=30)
    assert rc == 0, (rc, open(log, encoding="utf-8").read())
    os.unlink(log)
    script = tmp_path / "x.sh"
    script.write_text("echo never\n")                      # no execute bit: cannot start
    rc, log = check_py.run_to_log([str(script)], timeout=30)
    assert rc == 126, rc
    os.unlink(log)


def test_a_stop_kills_every_group_of_its_own_in_flight_and_any_started_after_it(tmp_path, monkeypatch):
    """V167 MEDIUM 1: a group of its own is out of reach of a stop's SIGTERM to land.py's group. check.stop_all(), from
    another thread, kills each group run_to_log waits on - a child left in the background too - and one that starts
    after it is killed as it starts (the gap the verifier's own fix left: a stop before main's gate had begun)."""
    import threading
    import time
    import check as check_py
    monkeypatch.setattr(check_py, "STOPPING", [])
    kid, done = tmp_path / "kid", {}
    run = lambda: done.setdefault("rc", check_py.run_to_log(["sh", "-c", f"sleep 60 & echo $! > {kid}; sleep 60"],
                                                             timeout=600)[0])
    beside = threading.Thread(target=run)
    beside.start()
    for _ in range(100):
        if kid.exists() and kid.read_text().strip():
            break
        time.sleep(0.05)
    started = time.monotonic()
    check_py.stop_all()
    beside.join(timeout=20)
    assert not beside.is_alive() and time.monotonic() - started < 5 and done["rc"] == 128 + 9, done
    assert gone(int(kid.read_text()))
    assert check_py.LIVE == set()
    started = time.monotonic()                  # after the stop: killed as it starts
    rc, log = check_py.run_to_log(["sleep", "60"], timeout=600)
    assert rc == 128 + 9 and time.monotonic() - started < 5, rc
    os.unlink(log)
    # the stop raised in run_to_log's own thread (land.py's handler raises SystemExit): the whole group, not its leader
    import signal
    monkeypatch.setattr(check_py, "STOPPING", [])
    kid.unlink()
    old = signal.signal(signal.SIGALRM, lambda *a: (_ for _ in ()).throw(SystemExit(128 + 15)))
    try:
        signal.setitimer(signal.ITIMER_REAL, 1.5)
        with pytest.raises(SystemExit):
            check_py.run_to_log(["sh", "-c", f"sleep 60 & echo $! > {kid}; sleep 60"], timeout=600)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)
    assert gone(int(kid.read_text()))


def test_a_log_it_cannot_write_is_said_and_nothing_runs(tmp_path):
    """mishmeret-verifier's NIT 3: a LOG in a missing folder is not a check's failure (rc 1); said, exit 2."""
    r = subprocess.run([sys.executable, CHECK, str(tmp_path / "no-such" / "log"), "--", "touch", str(tmp_path / "ran")],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 2 and "cannot write the log" in r.stderr and "Traceback" not in r.stderr, r
    assert not (tmp_path / "ran").exists()


def test_the_wrapper_refuses_a_line_it_cannot_read(tmp_path):
    for args in ((), ("seq", "3"), ("--",), ("-n", "x", "--", "seq", "3"), ("a", "b", "--", "seq", "3"),
                 ("-q", "--", "seq", "3")):
        r = subprocess.run([sys.executable, CHECK, *args], capture_output=True, text=True, timeout=60)
        assert r.returncode == 2 and r.stderr.startswith("usage:"), (args, r)
