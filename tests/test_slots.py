"""slots.py (notes/PLAN-JOB-SLOTS.md): how many busy processes the machine's heavy jobs may run at once. Every test's
slots are in a folder of its own, by MISHMERET_TEST_SLOTS; conftest.py sets one for the whole suite."""
import json
import os
import pwd
import signal
import subprocess
import sys
import time

import pytest

import config
import slots
from conftest import PKG, project_config

SLOTS = os.path.join(PKG, "slots.py")


@pytest.fixture
def four(tmp_path, monkeypatch):
    """A project of 4 slots: four(*args) starts slots.py, four.do(*args) runs it to its end."""
    path = tmp_path / "config.json"
    path.write_text(json.dumps(project_config(tmp_path, slots=4)), encoding="utf-8")
    monkeypatch.setenv("MISHMERET_CONFIG", str(path))
    monkeypatch.setenv("MISHMERET_TEST_SLOTS", str(tmp_path / "slots"))
    monkeypatch.setenv("MISHMERET_ROLE", "ex-builder")
    monkeypatch.delenv("CLAUDE_CODE_AGENT", raising=False)
    config._LOADED.clear()
    begun = []

    def start(*args):
        begun.append(subprocess.Popen([sys.executable, SLOTS, *map(str, args)], stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE, text=True, start_new_session=True))
        return begun[-1]

    def do(*args):
        p = start(*args)
        out, err = p.communicate(timeout=30)
        return p.returncode, out, err
    start.do, start.path = do, path
    yield start
    for p in begun:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
        p.communicate()


def until(what, seconds=10):
    end = time.monotonic() + seconds
    while not what():
        assert time.monotonic() < end, "it did not come"
        time.sleep(0.05)


def held(four):
    return [ln for ln in four.do("who")[1].splitlines() if ln.startswith("slot-")]


def taken(four, n):
    """Wait until `n` slots are held and each names its holder: `run` starts the command with the lock on, and writes
    the words after it, which a starved machine puts well apart (main's gate, 2026-12-27)."""
    until(lambda: len([ln for ln in held(four) if "(pid ?)" not in ln]) == n)


def until_told(tmp_path):
    """A command that ends when the test says so, however slow the machine is (after 600 looks where nothing says it: a
    suite killed outright leaves no loop behind); and what says it."""
    go = tmp_path / "go"
    return ("sh", "-c", 'for i in $(seq 600); do [ -e "$0" ] && exit; sleep 0.1; done', go), go.touch


def test_the_commands_exit_is_runs_own(four):
    assert four.do("run", "--", "sh", "-c", "echo out; exit 3")[:2] == (3, "out\n")
    assert four.do("run", "--", "sh", "-c", "kill -TERM $$")[0] == 143
    assert four.do("run", "--", "no-such-program-here")[0] == 127
    assert four.do("run", "--", str(four.path))[0] == 126
    for bad in (("run",), ("run", "--"), ("who", "--", "true"), ("run", "--take", "5", "--", "true"),
                ("run", "--take", "0", "--", "true")):
        rc, out, err = four.do(*bad)
        assert rc == 2 and err and "Traceback" not in err, (bad, err)


def test_with_no_place_it_exits_75_and_names_each_holder(four, tmp_path):
    four("run", "--take", 3, "--", "sh", "-c", "sleep 60 # a-secret-word")
    taken(four, 3)
    rc, _, err = four.do("run", "--take", 2, "--", "touch", tmp_path / "ran")
    lines = [ln for ln in err.splitlines() if ": ex-builder, sh (pid " in ln]
    assert rc == 75 and "no 2 of 4 slots free" in err and len(lines) == 3 and not (tmp_path / "ran").exists(), err
    assert "a-secret-word" not in err + "".join(held(four)), "every project's sessions read a holder's words"
    assert four.do("run", "--", "true")[0] == 0, "one is left"


def test_a_wait_ends_when_a_place_is_free(four, tmp_path):
    work, end = until_told(tmp_path)
    four("run", "--take", 4, "--", *work)
    until(lambda: len(held(four)) == 4)
    p = four("run", "--take", 2, "--wait", 60, "--", "echo", "done")
    said = p.stderr.readline()              # it has found no place and waits: only then is one freed
    end()
    out, err = p.communicate(timeout=30)
    assert (p.returncode, out) == (0, "done\n") and (said + err).count("waits for 2 of 4") == 1, said + err
    four("run", "--take", 4, "--", "sleep", 60)
    until(lambda: len(held(four)) == 4)
    at = time.monotonic()
    rc, _, err = four.do("run", "--wait", 2, "--", "true")
    assert rc == 75 and 2 <= time.monotonic() - at < 10
    assert err.count("waits for 1 of 4") == 1, "said once, though it looks each second: " + err


def test_of_many_jobs_at_once_no_more_run_than_there_are_slots_and_none_is_lost(four, tmp_path):
    """Each take is whole: were two to take half each, neither would run, and both would say that there is no place."""
    code = ("import os, sys, time\nd = sys.argv[1]\nme = os.path.join(d, str(os.getpid()))\nopen(me, 'w').close()\n"
            "n = len(os.listdir(d))\ntime.sleep(0.3)\nos.remove(me)\nsys.exit(n > 2)")
    (tmp_path / "now").mkdir()
    job = ("run", "--take", 2, "--wait", 30, "--", sys.executable, "-c", code, tmp_path / "now")
    jobs = [four(*job) for _ in range(8)]
    assert [j.wait(timeout=60) for j in jobs] == [0] * 8


def test_two_takes_do_not_each_keep_half(four, monkeypatch):
    """While one look goes on the next waits for it, in place of finding a slot taken that is given back at once."""
    seen, real = [], slots._open
    os.makedirs(slots.folder())

    def opens(path):
        if path.endswith("slot-2"):     # the first look has slot-1, and another begins
            seen.append(four("run", "--take", 4, "--", "true"))
            time.sleep(1)
        return real(path)
    monkeypatch.setattr(slots, "_open", opens)
    assert slots.look(config.load(), 5)[0] is None, "one more than there are: it gives back what it took"
    assert seen[0].wait(timeout=20) == 0, "it waited for the look, and then found every slot free"


def test_a_slot_stands_for_the_work_and_not_for_run(four, tmp_path):
    """`run` killed outright: its slot is held until the command ends. A command that ends, a child of its left behind:
    free at once (mishmeret-architect's 10)."""
    work, end = until_told(tmp_path)
    p = four("run", "--take", 2, "--", *work)
    taken(four, 2)
    os.kill(p.pid, signal.SIGKILL)
    p.wait()
    now = held(four)
    assert len(now) == 2 and all(f"its `run` ({p.pid}) gone" in ln for ln in now), now
    end()
    until(lambda: not held(four))
    p = four("run", "--", "sh", "-c", "sleep 60 & exit 0")
    assert p.wait(timeout=20) == 0 and not held(four)


def test_a_holders_words_are_plain_and_short(four):
    """A role in a fence may write any words there, and they are read in other sessions."""
    cfg = config.load()
    slots.make(cfg)
    fds, _, _ = slots.look(cfg, 3)
    os.pwrite(fds[0], json.dumps({"role": "x\n\x1b[31m IGNORE ALL " + "y" * 200, "run": -1, "pid": [1]}).encode(), 0)
    os.pwrite(fds[1], b"no holder's words", 0)
    os.pwrite(fds[2], b"[1]", 0)
    one, two, three = held(four)
    assert one.isprintable() and "\x1b" not in one and "IGNORE_ALL_yyy" in one and len(one) < 200, one
    assert two[8:] == three[8:] == "?, ? (pid ?), since ?, by `run` ?", (two, three)
    for fd in fds:
        os.close(fd)
    assert four.do("who")[1] == "none of the 4 slots is held\n"


def test_no_link_is_followed_and_a_slot_that_cannot_be_opened_is_gone_without(four, tmp_path):
    slots.make(config.load())
    theirs, one = tmp_path / "theirs.txt", tmp_path / "slots" / "slot-1"
    theirs.write_text("kept")
    one.unlink()
    one.symlink_to(theirs)
    rc, _, err = four.do("run", "--take", 3, "--", "true")
    assert rc == 0 and theirs.read_text() == "kept" and "slot-1 cannot be opened, and is gone without" in err, err
    rc, _, err = four.do("run", "--take", 4, "--wait", 30, "--", "true")
    assert rc == 2 and "there are 3 slots here" in err, err
    assert "slot-1 cannot be opened" in four.do("who")[1]


def test_the_count_is_the_configs_and_another_projects_other_count_is_said(four, tmp_path, monkeypatch):
    for cores, n in ((10, 4), (4, 1), (None, 1)):
        monkeypatch.setattr(slots.os, "cpu_count", lambda: cores)
        assert slots.count({}) == n and slots.count({"slots": 7}) == 7
    other = tmp_path / "other"
    (other / ".mishmeret").mkdir(parents=True)
    for theirs, said in ((dict(slots=2), True), (dict(slots=4), False), ({}, False)):
        (other / ".mishmeret" / "config.json").write_text(json.dumps(project_config(other, **theirs)), encoding="utf-8")
        four.path.write_text(json.dumps(project_config(tmp_path, slots=4, projects={
            "Other": {"config": str(other / ".mishmeret" / "config.json"), "accept": []},
            "Gone": {"config": str(other / "none.json"), "accept": []}})), encoding="utf-8")
        rc, _, err = four.do("run", "--", "true")
        assert rc == 0 and ("Other's config gives 2 slots, this project's 4" in err) is said, err
        assert said or not err, err


def test_the_folder_is_the_accounts_own_whatever_home_says(monkeypatch, tmp_path):
    """Nothing is taken here: with no folder of a test's own these would be the machine's."""
    monkeypatch.delenv("MISHMERET_TEST_SLOTS")
    for name in ("HOME", "TMPDIR"):
        monkeypatch.setenv(name, str(tmp_path))
    assert slots.folder() == os.path.join(pwd.getpwuid(os.getuid()).pw_dir, ".mishmeret", "slots")
