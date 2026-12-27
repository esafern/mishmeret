"""A folder of secrets is closed whole; each project's guard keeps its neighbors' lists and the runners' logins too
(notes/PLAN-SECRETS.md). A temporary HOME holds empty placeholder files."""
import importlib.util
import json
import os

import pytest

from conftest import PKG


@pytest.fixture
def rg(tmp_path, monkeypatch):
    home = os.path.join(os.path.realpath(tmp_path), "home")
    for d in (".keys/deep", ".other", "w", ".pi/agent"):
        os.makedirs(os.path.join(home, d))
    for f in (".keys/one.json", ".keys/deep/two.json", ".other/x.json", ".pi/agent/auth.json", ".pi/agent/auth.json.bak",
              ".pi/agent/settings.json", "w/notes.md"):
        open(os.path.join(home, f), "w").close()
    os.symlink(os.path.join(home, ".keys"), os.path.join(home, "w", "way"))
    monkeypatch.setenv("HOME", home)
    spec = importlib.util.spec_from_file_location("role_guard_secrets", os.path.join(PKG, "role_guard.py"))
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    guard.home = home
    return guard


def test_a_folder_entry_closes_every_path_under_it_there_or_not(rg):
    h, w = rg.home, rg.home + "/w"
    listed = (f"{h}/.keys/", f"{h}/.absent/")
    for cmd in ("cat ~/.keys/one.json", "cat ~/.keys/deep/two.json", "cat ~/.KEYS/one.json", "cat ~/w/way/one.json",
                "echo x > ~/.keys/new.json", "cat notes.md > ~/w/way/new.json", "cd ~/.keys && cat one.json", "cd ~ && cat .keys/one.json",
                "cd ~/.keys && echo x > new.json", "cd ~/.keys && cat *.json", "cat ~/.absent/a.json", "cat ~/.ABSENT/a.json",
                "grep -r x ~/.keys", "grep -r x ~", "cp -R ~/.keys /tmp/x", "python3 -c \"open('" + h + "/.keys/one.json')\""):
        assert "[sensitive]" in (rg.sensitive_refusal(cmd, w, "ex-builder", listed) or ""), cmd
    assert rg.sensitive_refusal("cat one.json", h + "/.keys", None, listed)
    for cmd in ("ls ~/.keys", "ls -la ~/.keys/", "cd ~/.keys && ls", "cat ~/.other/x.json", "cat notes.md", "grep -r x .",
                "cd ~/.keys && cd ~/w && cat notes.md", "find ~/.keys -name '*.json'", "cat ~/.keys2/one.json"):
        assert rg.sensitive_refusal(cmd, w, "ex-builder", listed) is None, cmd
    assert rg.sensitive_refusal("grep -r x ~", w, None, (f"{h}/.absent/", f"{h}/.absent.json")) is None     # none there
    # a recursive grep whose `--include` globs match no listed file's name opens none; a folder's files have any name
    one = (f"{h}/.pi/agent/auth.json",)
    for cmd in ("grep -rn --include=*.py x ~", "grep -rn --include '*.py' x ~", "grep -r --include=*.{py,md} --exclude-dir=w x ~"):
        assert rg.sensitive_refusal(cmd, w, None, one) is None, cmd
        assert rg.sensitive_refusal(cmd, w, None, listed), cmd
    for cmd in ("grep -rn --include=*.json x ~", "grep -rn --include=*.py --include=AUTH* x ~", "grep -r --include=*.{py,json} x ~",
                "grep -r --include=[a-b]* x ~", "grep -r --include=$G x ~", "grep -r --include=agent/a* x ~", "grep -r --exclude=*.py x ~",
                "grep -r --include=*.py -g '*.json' x ~", "grep -r --include=*.py --include-from=l x ~", "rg --include=*.py x ~"):
        assert rg.sensitive_refusal(cmd, w, None, one), cmd
    t = rg.sensitive_tool_refusal
    for tool, args in (("Read", {"file_path": "~/.keys/deep/two.json"}), ("Write", {"file_path": f"{h}/.keys/new.json"}),
                       ("Write", {"file_path": f"{h}/.keys/no/new.json"}), ("Edit", {"file_path": f"{w}/way/one.json"}),
                       ("Grep", {"pattern": "x", "path": f"{h}/.keys"}), ("Grep", {"pattern": "x", "path": f"{h}/.keys/deep"}),
                       ("Grep", {"pattern": "x", "path": h}), ("Glob", {"pattern": "**/*.json", "path": h}),
                       ("Glob", {"pattern": "*", "path": f"{h}/.keys"})):
        assert t(tool, args, w, listed), (tool, args)
    for tool, args in (("Read", {"file_path": f"{h}/.other/x.json"}), ("Grep", {"pattern": "x", "path": w}),
                       ("Glob", {"pattern": "*.md", "path": w})):
        assert t(tool, args, w, listed) is None, (tool, args)


def _neighbor(rg, monkeypatch, tmp_path, text):
    path = tmp_path / "neighbor.json"
    path.write_text(text, encoding="utf-8")
    cfg = {**rg._CFG, "projects": {"Other": {"config": str(path), "accept": []}}}
    monkeypatch.setattr(rg, "_CFG", cfg)
    monkeypatch.setattr(rg.config, "load", lambda *a: cfg)


def _call(rg, tool, **args):
    return rg.check({"tool_name": tool, "tool_input": args, "cwd": rg.home + "/w"}, [])


def test_a_neighbors_secrets_are_closed_here_too_and_its_config_unread_stops_the_call(rg, monkeypatch, tmp_path, capsys):
    other = {"board_dir": "x", "roles": [{"name": "o-operator"}], "guard": {"sensitive_paths": ["~/.keys/", "~/.claude.json"]}}
    assert _call(rg, "Read", file_path="~/.keys/one.json") == 0
    _neighbor(rg, monkeypatch, tmp_path, json.dumps(other))
    assert _call(rg, "Read", file_path="~/.keys/one.json") == 2 and "[sensitive]" in capsys.readouterr().err
    assert _call(rg, "Bash", command="cat ~/.keys/one.json") == 2
    assert _call(rg, "Read", file_path="~/.claude.json") == 0          # Board #216: not taken over from a neighbor yet
    assert _call(rg, "Read", file_path="notes.md") == 0
    capsys.readouterr()
    for bad in ("{", json.dumps({**other, "guard": {"sensitive_paths": "~/.keys/"}})):
        _neighbor(rg, monkeypatch, tmp_path, bad)
        assert _call(rg, "Read", file_path="notes.md") == 2 and "[sensitive-unread]" in capsys.readouterr().err


def test_the_runners_logins_are_closed_with_nothing_listed(rg):
    for path in ("~/.pi/agent/auth.json", "~/.pi/agent/auth.json.bak", "~/.claude/.credentials.json"):
        assert _call(rg, "Read", file_path=path) == 2, path
        assert _call(rg, "Bash", command=f"cat {path}") == 2, path
    assert _call(rg, "Read", file_path="~/.pi/agent/settings.json") == 0
