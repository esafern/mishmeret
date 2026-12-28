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
    """hook(tool, **input): (the hook's exit status, what it said)."""
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    rg = _fresh_guard()

    def run(tool, **given):
        event = {"tool_name": tool, "agent_type": "ex-builder", "cwd": str(tmp_path), "session_id": "s", "tool_input": given}
        monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(event)))
        return rg.main(["role_guard.py"]), capfd.readouterr().err
    run.rg = rg
    return run


@pytest.mark.parametrize("git", ["#!/bin/sh\nexec sleep 30\n", None])      # it never answers; there is none
def test_a_git_that_gives_no_answer_refuses_what_is_judged_by_it(hook, tmp_path, monkeypatch, git):
    main, stub, real = hook.rg.HOOK_REPO, tmp_path / "stub", subprocess.run
    stub.mkdir()
    # git's 10 s cut to 1 here alone: where a real git answers, a starved machine can start it later than that (#2984)
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: real(*a, **dict(k, timeout=min(k.get("timeout") or 1, 1))))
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


@pytest.mark.parametrize("ask", ["_refs_there", "_tracked", "_checked_out", "_head"])
def test_refs_or_a_tracked_file_that_git_does_not_tell_are_not_none(hook, monkeypatch, ask):
    """The worktrees' list and the branch checked out too: their None let the operator by, though `guard.refs` can give a
    ref to another role (#2984)."""
    for fault in (subprocess.TimeoutExpired("git", 10), FileNotFoundError("git")):
        def run(*a, **k):
            raise fault
        monkeypatch.setattr(subprocess, "run", run)
        with pytest.raises(type(fault)):
            getattr(hook.rg, ask)("/work/book/x")


def test_a_linked_worktree_is_read_from_its_files_as_git_answers(hook, tmp_path, monkeypatch):
    """A loop over many pins starts no git for each (#2992). Anything but a linked worktree's top is asked of git."""
    rg, book, real = hook.rg, tmp_path / "book", subprocess.run
    git = lambda *a, at=book: real(["git", "-C", str(at), "-c", "user.name=x", "-c", "user.email=x@x", *a], check=True,
                                   capture_output=True)
    book.mkdir()
    git("init", "-q")
    git("commit", "-q", "--allow-empty", "-m", "one")
    git("worktree", "add", "-q", "--detach", str(tmp_path / "pin"))
    git("worktree", "add", "-q", "-b", "side", str(tmp_path / "side"))
    (tmp_path / "side" / "sub").mkdir()
    (tmp_path / "link").symlink_to(tmp_path / "pin")
    asked = []
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: asked.append(a[0]) or real(*a, **k))
    for name in ("pin", "side", "link"):
        own = os.path.realpath(book / ".git" / "worktrees" / ("pin" if name == "link" else name))
        assert rg._git_dirs(str(tmp_path / name)) == (own, os.path.realpath(book / ".git")) and not asked, name
        said = real(["git", "-C", str(tmp_path / name), "rev-parse", "--path-format=absolute", "--git-dir", "--git-common-dir"],
                    capture_output=True, text=True).stdout.split()
        assert [os.path.realpath(s) for s in said] == list(rg._git_dirs(str(tmp_path / name))), name
    for name in ("book", "side/sub"):
        assert rg._git_dirs(str(tmp_path / name)) and len(asked) == 1, name
        asked.clear()
    for change in (lambda: os.rename(book / ".git" / "worktrees" / "pin", book / ".git" / "worktrees" / "gone"),
                   lambda: (tmp_path / "pin" / ".git").write_text("gitdir: nowhere\n")):
        rg._git_dirs.cache_clear()
        change()
        assert rg._git_dirs(str(tmp_path / "pin")) is None and len(asked) == 1, "git's own no"
        asked.clear()
    monkeypatch.setenv("GIT_DIR", str(book / ".git"))
    rg._git_dirs.cache_clear()
    assert rg._git_dirs(str(tmp_path / "side")) == (os.path.realpath(book / ".git"),) * 2 and len(asked) == 1


def test_a_folder_that_is_no_repository_is_still_none(hook, tmp_path):
    """git's own no, by its exit status: a clone and the first command in it, on one line, go on."""
    assert hook.rg._git_dirs(str(tmp_path / "new")) is None and hook.rg._git_dirs(str(tmp_path)) is None
    assert hook("Bash", command=f"git clone /work/x {tmp_path}/new && git -C {tmp_path}/new checkout -b y")[0] == 0
