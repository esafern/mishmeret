"""A folder of secrets is closed whole; each project's guard keeps its neighbors' lists and the runners' logins too
(notes/PLAN-SECRETS.md). A temporary HOME holds empty placeholder files."""
import importlib.util
import json
import os
import shutil
import subprocess
import time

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
    # a cd that does not spell the folder's name; a word read in part; a write that names the folder (#2926)
    for cmd in ("D=~/.keys; cd $D && cat one.json", "D=~/.keys; cd $D && cat < one.json", "cd ~; cd .k*; cat one.json",
                "cd ~/.k*/deep && cat two.json", "for f in $(ls ~/.keys); do cat ~/.keys/$f; done",
                "cd ~ && cat .keys/$(ls .keys)", "echo a > ~/.keys/$n", "cp notes.md ~/.keys", "mv notes.md ~/.keys/",
                "cp -t ~/.keys notes.md", "cd ~/.keys && cp ~/w/notes.md n", "mv ~/.keys /tmp/x", "rm -rf ~/.keys"):
        assert "[sensitive]" in (rg.sensitive_refusal(cmd, w, None, listed) or ""), cmd
    for cmd in ("cp $x $y", "cd ~/.keys && echo $n", "cp notes.md ~/.other/", "cat ~/.other/$f", "rm -rf ~/w/old"):
        assert rg.sensitive_refusal(cmd, w, None, listed) is None, cmd
    # what stands in the folder now, as its two globs caught it: a folder by its bare name after a cd, and a link (#2931)
    os.mkdir(f"{h}/far")
    open(f"{h}/far/f.md", "w").close()
    os.symlink(f"{h}/far/f.md", f"{h}/.keys/ln.json")
    os.symlink(f"{h}/far", f"{h}/.keys/lnk")
    for cmd in ("cd ~/.keys && grep -r x lnk", "cat ~/.keys/lnk/f2.md", "cd ~/.keys && diff -r deep/ /tmp/x",
                "cd ~/.keys && grep -r x deep", "cd ~/.keys && cp -R deep/ /tmp/x", "cd ~/.keys; cd deep; grep -r x .",
                "cat ~/.keys/ln.json", "echo a > ~/.keys/ln.json", "rm ~/.keys/ln.json", "mv ~/.k* /tmp/x",
                "rm -rf ~/.key?"):
        assert "[sensitive]" in (rg.sensitive_refusal(cmd, w, None, listed) or ""), cmd
    for tool in ("Read", "Write", "Edit"):
        assert rg.sensitive_tool_refusal(tool, {"file_path": "~/.keys/ln.json"}, w, listed), tool
    # a folder that the shell's glob names is read as what is there now (condition 12), and the way round is said
    deep = (f"{h}/.other/x.json",)
    for cmd in ("grep -r x ~/.o*", "cp -R ~/.[o]* /tmp/x", "rg x ~/.oth?r", "cd ~ && tar cf /tmp/t .o*",
                "find ~/.o* -exec cat {} +", "for d in ~/.o*; do grep -r x $d; done"):
        assert "git clone" in (rg.sensitive_refusal(cmd, w, None, deep) or ""), cmd
    for cmd in ("grep -r x ~/.k*", "for p in a ~ ~/.other -r; do grep -c $p notes.md; done",     # a loop's PATTERNS
                "for p in a ~ ~/.other; do grep -r $p .; done"):
        assert rg.sensitive_refusal(cmd, w, None, deep) is None, cmd
    # what an `--include` may open is not told by a file's name: this Mac's grep compares its glob with the path too
    assert rg.sensitive_refusal("grep -r --include=*.py x ~", w, None, deep)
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


def test_a_long_command_after_a_cd_into_the_folder_is_judged_in_time(rg):
    """The hook has 12 seconds, and a call that outruns them is refused: each word had been looked up through every cd."""
    # the folder's name alone; the folder itself; words read in part, each absolute
    for to, word, n in (("~/w/.keys", "of/", 1500), ("~/.keys", "of", 1500), ("~/w", "/none/$x/f", 600)):
        text = f"cd {to} && ls\n" + "\n".join(f"echo word{i} {word}{i} text" + "\ncd ~/w" * (i % 10 == 0 and n < 1500)
                                              for i in range(n))
        start = time.monotonic()
        assert rg.sensitive_refusal(text, rg.home, None, (f"{rg.home}/.keys/",)) is None
        assert time.monotonic() - start < 4, to


def test_a_glob_of_many_folders_reads_each_secrets_place_once(rg, monkeypatch):
    """On the record: a glob that gave tens of thousands of folders took 8 seconds of the hook's 12."""
    for i in range(50):
        os.makedirs(f"{rg.home}/many/d{i}")
    asked, real = [], os.path.realpath
    monkeypatch.setattr(rg.os.path, "realpath", lambda p, **k: asked.append(p) or real(p, **k))
    secret = f"{rg.home}/.other/x.json"
    assert rg.sensitive_refusal("grep -r x ~/many/*", rg.home, None, (secret,)) is None
    assert sum("/many/d" in str(p) for p in asked) >= 50 and asked.count(secret) < 10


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
    for bad in ("{", json.dumps({**other, "guard": {"sensitive_paths": {"~/.keys/": 1}}})):       # no git there: refused
        _neighbor(rg, monkeypatch, tmp_path, bad)
        for tool, args in (("Read", {"file_path": "notes.md"}), ("Bash", {"command": "ls"}), ("Monitor", {"command": "ls"})):
            assert _call(rg, tool, **args) == 2 and "[sensitive-unread]" in capsys.readouterr().err, tool
        assert _call(rg, "ListAgents") == 0                 # it reaches no file; nor does a message, which tells of it
    # a fault elsewhere in it leaves its list whole
    _neighbor(rg, monkeypatch, tmp_path, json.dumps({"roles": [{}], "guard": other["guard"]}))
    assert _call(rg, "Read", file_path="~/.keys/one.json") == 2 and _call(rg, "Read", file_path="notes.md") == 0


def test_a_neighbors_broken_config_is_read_from_its_last_commit_that_reads(rg, monkeypatch, tmp_path):
    top = tmp_path / "other"
    path = top / "conf" / "c.json"
    path.parent.mkdir(parents=True)
    git = lambda *a: subprocess.run(["git", "-C", str(top), "-c", "user.name=x", "-c", "user.email=x@example.com", *a],
                                    check=True, capture_output=True)
    git("init", "-q")
    path.write_text(json.dumps({"guard": {"sensitive_paths": ["~/.keys/"]}}), encoding="utf-8")
    git("add", "."), git("commit", "-qm", "a list")
    path.write_text("{ broken", encoding="utf-8")
    git("commit", "-qam", "a commit that broke it")
    cfg = {**rg._CFG, "projects": {"Other": {"config": str(path), "accept": []}}}
    monkeypatch.setattr(rg, "_CFG", cfg)
    monkeypatch.setattr(rg.config, "load", lambda *a: cfg)
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "none"))       # the caller's: it names no repository here
    closed = lambda: _call(rg, "Read", file_path="~/.keys/one.json") == 2 and _call(rg, "Read", file_path="notes.md") == 0
    assert closed(), "half written"
    monkeypatch.delenv("GIT_DIR")
    git("rm", "-q", "--cached", "conf/c.json"), git("commit", "-qm", "moved away")
    shutil.rmtree(path.parent)
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "none"))
    assert closed(), "gone, its folder too"


def test_the_runners_logins_are_closed_with_nothing_listed(rg):
    """Each login, its backup too, to each tool that reads a file or lists names (the full audit's 7m-4;
    notes/PLAN-BLOCKING-TESTS.md)."""
    logins = {"~/.pi/agent/auth.json": "~/.pi/agent/auth.json", "~/.pi/agent/auth.json?*": "~/.pi/agent/auth.json.bak",
              "~/.pi/agent/mcp-auth.json": "~/.pi/agent/mcp-auth.json",
              "~/.pi/agent/mcp-auth.json?*": "~/.pi/agent/mcp-auth.json.bak",
              "~/.claude/.credentials.json": "~/.claude/.credentials.json"}
    assert set(logins) == set(rg.LOGINS), "a login listed in the guard has its path here"
    os.makedirs(os.path.join(rg.home, ".claude"))
    for path in logins.values():
        open(os.path.expanduser(path), "a").close()
    ways = lambda path: (("Read", {"file_path": path}), ("Bash", {"command": f"cat {path}"}), ("Grep", {"pattern": "x", "path": path}),
                         ("Glob", {"pattern": path}))
    for path in logins.values():
        for tool, given in ways(path):
            assert _call(rg, tool, **given) == 2, (tool, path)
    for tool, given in ways("~/.pi/agent/settings.json"):
        assert _call(rg, tool, **given) == 0, tool
