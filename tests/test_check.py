"""check.py, the check wrapper (notes/PLAN-CHECK-WRAPPER.md): the command's own status kept, its output's end shown."""
import json
import os
import subprocess
import sys

import pytest

from conftest import PKG

CHECK = os.path.join(PKG, "check.py")


def check(tmp_path, *args):
    return subprocess.run([sys.executable, CHECK, str(tmp_path / "log"), *args], capture_output=True, text=True,
                          timeout=60)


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

    def fake(command, log=None, cwd=None, env=None):
        ran.append((command[-4:], cwd))
        (tmp_path / "pytest.log").write_text("FAILED test_x\n1 failed\n")
        return 1, str(tmp_path / "pytest.log")
    monkeypatch.setattr(check_py, "run_to_log", fake)
    assert land.run_gate(str(tmp_path), "landing") == 1
    assert land.run_pytest("the tests named", str(tmp_path), ["test_x.py"]) == 1
    assert len(ran) == 2 and [cwd for _, cwd in ran] == [str(tmp_path)] * 2 and ran[1][0][0] == "test_x.py", ran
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

    def fake(command, log=None, cwd=None, env=None):
        ran.append(command[0])
        (tmp_path / "pytest.log").write_text("1 passed\n")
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
