"""The audit's smaller findings (notes/PLAN-AUDIT-LOWS.md): a listed path as the shell reads it, a tool that carries a
file, a call that cannot be read, a worktree's copy, and tmux's own commands on one line. Placeholders alone."""
import json
import os
import subprocess
import sys
import time

import pytest

from conftest import PKG, project_config
from test_secrets import _call, _neighbor, rg  # noqa: F401 (rg is a fixture: a home of empty placeholder files)
from test_trees_and_names import judged


def test_a_listed_path_is_read_as_the_shell_reads_its_word(rg):  # noqa: F811
    h, w = rg.home, rg.home + "/w"
    listed = (f"{h}/.keys/", f"{h}/.other/x.json")
    for cmd in (r"cat ~/.ot\her/x.json", r"cat ~/.k\eys/one.json", "cat ~/.other/{x,y}.json", "cat ~/{.other,w}/x.json",
                "cat ~/{w,.keys}/one.json", "cat ~/{w,{a,.keys}}/one.json", 'cat "$HOME"/{w,.keys}/one.json'):
        assert "[sensitive]" in (rg.sensitive_refusal(cmd, w, None, listed) or ""), cmd
    for cmd in (r"cat ~/.other/y\ x.json", "cat ~/.other/{y,z}.json", f"cat '{h}/{{w,.keys}}/one.json'"):    # quoted: a text
        assert rg.sensitive_refusal(cmd, w, None, listed) is None, cmd


def test_many_brace_lists_do_not_stop_the_guard(rg):  # noqa: F811
    """mishmeret-verifier's #2941: each list doubles the words, and a quoted JSON of 20 pairs had outrun the hook."""
    assert len(rg._braces("{a,b}" * 12, 4096)) == 4096 and rg._braces("{a,b}" * 13, 4096) == ["{a,b}" * 13]
    many = "/work/book" + "{,/.}" * 13              # a git command's folders have no such limit (#2944)
    for cmd in (f"cd {many}; git reset --hard", f"for t in {many}; do git -C $t reset --hard; done"):
        assert "[main-tree]" in judged(rg, cmd), cmd
    assert rg._braces("x{a,b}{c,d}") == ["xac", "xad", "xbc", "xbd"]
    pairs = ",".join('{"k%d":{"a":1,"b":2}}' % i for i in range(20))
    began = time.process_time()
    for cmd in (f"curl -d '[{pairs}]' http://127.0.0.1:1/", "echo " + "{a,b}" * 20):
        assert rg.sensitive_refusal(cmd, rg.home + "/w", None, (f"{rg.home}/.keys/",)) is None, cmd
    assert time.process_time() - began < 3


def test_a_tool_that_carries_a_file_is_asked_and_a_message_is_not(rg, monkeypatch, tmp_path, capsys):  # noqa: F811
    _neighbor(rg, monkeypatch, tmp_path, json.dumps({"guard": {"sensitive_paths": ["~/.keys/"]}}))
    monkeypatch.setattr(rg, "TOOLS", {"SendUserFile": ["*"]})
    for tool, args in (("Artifact", {"file_path": "~/.keys/one.json"}), ("Artifact", {"file_path": "way/one.json"}),
                       ("Artifact", {"files": [{"path": rg.home + "/.keys/one.json"}]}),
                       ("SendUserFile", {"files": ["~/.keys/new.json"]})):
        assert _call(rg, tool, **args) == 2 and f"[sensitive]: {tool} names" in capsys.readouterr().err, (tool, args)
    for tool, args in (("Artifact", {"file_path": "notes.md", "title": "of ~/.keys/one.json"}), ("Artifact", {}),
                       ("Artifact", {"file_path": "notes.md", "n": 1, "text": "~/.keys/one.json\nis closed"}),
                       ("Artifact", {"file_path": "x" * 5000}), ("ToolSearch", {"query": "~/.keys/one.json"})):
        assert _call(rg, tool, **args) == 0, (tool, capsys.readouterr().err)
    _neighbor(rg, monkeypatch, tmp_path, "{")           # its list not known: what carries a file stops, a message goes
    assert _call(rg, "Artifact", file_path="notes.md") == 2 and "[sensitive-unread]" in capsys.readouterr().err
    assert _call(rg, "ToolSearch", query="x") == 0


@pytest.mark.parametrize("sent", ["", '{"tool_name": "Bash", "tool_inp', "[" * 200000], ids=["empty", "cut", "deep"])
def test_a_call_that_cannot_be_read_is_refused(tmp_path, sent):
    path = tmp_path / "mishmeret.json"
    path.write_text(json.dumps(project_config(tmp_path)), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PROJECT_DIR", "MISHMERET_ROLE", "CLAUDE_CODE_AGENT")}
    out = subprocess.run([sys.executable, os.path.join(PKG, "role_guard.py")], input=sent, capture_output=True, text=True,
                         env={**env, "MISHMERET_CONFIG": str(path), "MISHMERET_CONFIG_BY_SHIM": str(path)})
    assert out.returncode == 2 and "[guard-fault]: the call could not be read" in out.stderr, out.stderr[-300:]


def test_a_worktree_is_not_copied_by_the_archive_flag(rg):  # noqa: F811
    tree = lambda p: p == "/work/book-builder"
    for cmd in ("cp -a /work/book-builder /tmp/c", "cp -pa /work/book-builder/ /tmp/c", "cp --archive /work/book-builder /tmp/c"):
        assert "[worktree-copy]" in (rg.copy_refusal(cmd, "/tmp", tree) or ""), cmd
    for cmd in ("cp -a /work/book /tmp/c", "cp -p /work/book-builder /tmp/c", "cp --attributes-only /work/book-builder /tmp/c"):
        assert rg.copy_refusal(cmd, "/tmp", tree) is None, cmd


def test_each_of_tmuxs_own_commands_on_a_line_is_read(rg, monkeypatch):  # noqa: F811
    monkeypatch.setattr(rg, "ROLES_SESSION", "ex")
    monkeypatch.delenv("TMUX", raising=False)
    for cmd in (r"tmux ls \; kill-server", r"tmux ls\; kill-server", "tmux ls ';' kill-server", 'tmux ls ";" kill-session -t ex',
                r"tmux kill-session -t other \; kill-server", r"tmux -L ex ls \; kill-session -t other",
                r"tmux \; kill-server", "tmux kill-server", "tmux kill-session -t '=ex:1'",
                "tmux ls \\; \\\n  kill-server", "tmux ls \\\n  \\; kill-server",            # a line goes on in the next
                "tmux kill-session -a -t other", "tmux kill-session -at other", "tmux kill-session -t other -a"):
        assert "[tmux-live]" in (rg.tmux_refusal(cmd, "/tmp") or ""), cmd
    for cmd in (r"tmux ls \; list-panes", "tmux send-keys -t ex 'kill-server' Enter", "tmux display -p kill-server",
                r"tmux new -d -s other \; kill-session -t other", r"tmux -S /tmp/own/s ls \; kill-server",
                "tmux ls | grep kill-server", "tmux kill-session -t 'other:1'", "tmux kill-session -t other-a",
                r"tmux display -p 'a\;' kill-server", "tmux kill-window -a -t other"):
        assert rg.tmux_refusal(cmd, "/tmp") is None, cmd
