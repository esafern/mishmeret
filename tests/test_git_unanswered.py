"""A git that does not answer the guard, or cannot be started, is not "no repository here": the call is refused
(notes/PLAN-GIT-UNANSWERED.md). Through the hook's main(), with a stand-in git first on PATH and the wait cut short."""
import io
import json
import os
import subprocess
import sys

import pytest

from test_guard import _fresh_guard


@pytest.fixture
def hook(tmp_path, monkeypatch, capfd):
    """hook(tool, **input): (the hook's exit status, what it said), git's 10 s cut to 1."""
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    rg, real = _fresh_guard(), subprocess.run
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: real(*a, **dict(k, timeout=min(k.get("timeout") or 1, 1))))

    def run(tool, **given):
        event = {"tool_name": tool, "agent_type": "ex-builder", "cwd": str(tmp_path), "session_id": "s", "tool_input": given}
        monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(event)))
        return rg.main(["role_guard.py"]), capfd.readouterr().err
    run.rg = rg
    return run


@pytest.mark.parametrize("git", ["#!/bin/sh\nexec sleep 30\n", None])      # it never answers; there is none
def test_a_git_that_gives_no_answer_refuses_what_is_judged_by_it(hook, tmp_path, monkeypatch, git):
    main, stub = hook.rg.HOOK_REPO, tmp_path / "stub"
    stub.mkdir()
    if git:
        (stub / "git").write_text(git)
        (stub / "git").chmod(0o755)
    monkeypatch.setenv("PATH", f"{stub}:/bin" if git else str(stub))
    for tool, given in (("Bash", {"command": f"git -C {main} reset --hard"}),
                        ("Bash", {"command": f"cd {main} && git branch -f main HEAD"}),
                        ("Write", {"file_path": os.path.join(main, "f.txt"), "content": "x"})):
        rc, said = hook(tool, **given)
        assert rc == 2 and "[guard-fault]" in said and ("TimeoutExpired" if git else "FileNotFoundError") in said, (given, said)
    assert hook("Bash", command="ls")[0] == 0, "what asks git nothing runs"


@pytest.mark.parametrize("ask", ["_refs_there", "_tracked"])
def test_refs_or_a_tracked_file_that_git_does_not_tell_are_not_none(hook, monkeypatch, ask):
    def run(*a, **k):
        raise subprocess.TimeoutExpired("git", 10)
    monkeypatch.setattr(subprocess, "run", run)
    with pytest.raises(subprocess.TimeoutExpired):
        getattr(hook.rg, ask)("/work/book/x")


def test_a_folder_that_is_no_repository_is_still_none(hook, tmp_path):
    """git's own no, by its exit status: a clone and the first command in it, on one line, go on."""
    assert hook.rg._git_dirs(str(tmp_path / "new")) is None and hook.rg._git_dirs(str(tmp_path)) is None
    assert hook("Bash", command=f"git clone /work/x {tmp_path}/new && git -C {tmp_path}/new checkout -b y")[0] == 0
