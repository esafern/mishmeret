"""The projects' shim on a machine with no guard to run (notes/PLAN-MISSING-PIN.md; Board #153 A): the checkout or the
pin missing, reads inside the clone pass and every other call is refused - in the shim as shipped, and in one that
differs and takes the block by the two steps its own comment gives. Each call goes through the guard's hook as Claude
Code runs it, in a placeholder clone whose config lists a secret outside it."""
import importlib.util
import json
import os
import subprocess
import sys

import pytest
from conftest import PKG

SHIPPED = open(os.path.join(PKG, "project_shim.py"), encoding="utf-8").read()
START, END, CALL = "# NO GUARD TO RUN", "def stand_in(", "        _without_guard(old, module, e)\n"
HOOK = ("import os\nimport sys\n\n"
        "sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '.mishmeret'))\n"
        "import mishmeret_shim\n\n"
        "mishmeret_shim.stand_in(__name__, '.claude/hooks/{0}.py', '{0}', '{1}')\n")


def differing():
    """A project's older shim, no block in it, that then takes it by the two steps."""
    block = SHIPPED[SHIPPED.index(START):SHIPPED.index(END)]
    older = SHIPPED.replace(block, "").replace(CALL, "").replace("import traceback\n", "import traceback\n\nOWN = 1\n")
    assert "_without_guard" not in older and "READS" not in older
    first = "    except Missing as e:\n"
    at = older.index(first) + len(first)
    return (older[:at] + CALL + older[at:]).replace(END, block + END)


@pytest.fixture(params=["shipped", "differing"])
def clone(request, tmp_path):
    c = tmp_path / "clone"
    (c / ".mishmeret").mkdir(parents=True)
    (c / ".claude" / "hooks").mkdir(parents=True)
    (c / ".mishmeret" / "mishmeret_shim.py").write_text(SHIPPED if request.param == "shipped" else differing())
    secret = tmp_path / "secret" / "token.txt"
    secret.parent.mkdir()
    secret.write_text("placeholder")
    config = {"mishmeret_commit": "0" * 40, "repository": "<URL>", "guard": {"sensitive_paths": [f"{secret.parent}/*"]}}
    (c / ".mishmeret" / "config.json").write_text(json.dumps(config))
    for name, kind in (("role_guard", "refuses"), ("ref_hook", "refuses"), ("board_hook", "reports")):
        (c / ".claude" / "hooks" / f"{name}.py").write_text(HOOK.format(name, kind))
    (c / "README.md").write_text("x")
    os.link(secret, c / "hard.txt")
    os.symlink(secret, c / "link.txt")
    (tmp_path / "empty").mkdir()
    return c


def ask(c, event, where="empty", hook="role_guard"):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MISHMERET_", "CLAUDE_"))}
    r = subprocess.run([sys.executable, str(c / ".claude" / "hooks" / f"{hook}.py")], text=True, capture_output=True,
                       input=event if isinstance(event, str) else json.dumps(dict(event, cwd=str(c))), timeout=30,
                       env=dict(env, MISHMERET_DIR=str(c.parent / where)))
    return r.returncode, r.stderr


def call(tool, **args):
    return {"tool_name": tool, "tool_input": args}


@pytest.mark.parametrize("where", ["none", "empty"])        # no checkout; a checkout with no pin
def test_with_no_guard_to_run_reads_inside_the_clone_pass_and_nothing_else(clone, where):
    for event in (call("Read", file_path="README.md"), call("Read", file_path=str(clone / "README.md")),
                  call("Grep", pattern="x"), call("Glob", pattern="**/*.md"), call("ToolSearch", query="x")):
        assert ask(clone, event, where) == (0, ""), event
    for event in (
            call("Read", file_path="/etc/hosts"), call("Read", file_path="../secret/token.txt"), call("Read"),
            call("Read", file_path="hard.txt"), call("Read", file_path="link.txt"), call("Grep", path="hard.txt"),
            call("Grep", path=".."), call("Glob", pattern="../*"), call("Glob", path="..", pattern="*"),
            call("Bash", command="ls"), call("Write", file_path="a", content="x"), call("Edit", file_path="README.md"),
            call("WebFetch", url="x"), call("Task", prompt="x")):
        rc, said = ask(clone, event, where)
        assert rc == 2 and said.startswith(f"This {event['tool_name']} is refused: "), (event, said)
        assert "This check failed" not in said, said


def test_the_refusal_says_what_passes_and_how_the_machine_is_set_up(clone):
    said = ask(clone, call("Bash", command="ls"))[1]
    assert f"Read, Grep and Glob inside {clone}, and ToolSearch, pass" in said, said
    assert "from a terminal on this machine, run\ngit -C " in said and "your own terminal" not in said, said
    said = ask(clone, call("Bash", command="ls"), "none")[1]
    assert "from a terminal on this machine, clone <URL> there" in said and "your own terminal" not in said, said


def test_a_fault_in_the_check_refuses_and_is_named(clone):
    """Uncaught under `except Missing` it would exit 1, which Claude Code lets through."""
    for event in ("not json", "[]", {"tool_name": "Read", "tool_input": {"file_path": 5}},
                  {"tool_name": "Read", "tool_input": "text"}):
        rc, said = ask(clone, event)
        assert rc == 2 and "(This check failed: " in said, (event, rc, said)


def test_a_secret_inside_the_clone_passes_nothing_but_a_query(clone):
    config = clone / ".mishmeret" / "config.json"
    config.write_text(json.dumps(dict(json.loads(config.read_text()),
                                      guard={"sensitive_paths": [str(clone / "keys" / "*")]})))
    assert ask(clone, call("Read", file_path="README.md"))[0] == 2
    assert ask(clone, call("ToolSearch", query="x"))[0] == 0


def test_the_other_hooks_do_not_take_the_rule(clone):
    """The ref hook's input is git's; a hook that only reports still says the pin is missing."""
    assert ask(clone, call("ToolSearch", query="x"), hook="ref_hook")[0] == 2
    assert ask(clone, call("ToolSearch", query="x"), hook="board_hook")[0] == 1


def test_the_shim_never_passes_what_the_guard_refuses(clone, monkeypatch):
    """ONE WAY, as test_visitor.py's for Mishmeret's own shim: the same calls and the same listed file through both."""
    import role_guard
    spec = importlib.util.spec_from_file_location("project_shim_rule", clone / ".mishmeret" / "mishmeret_shim.py")
    shim = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shim)
    secret = str(clone.parent / "secret" / "token.txt")
    refused = 0
    for tool, args in [("Read", {"file_path": secret}), ("Read", {"file_path": secret.upper()}),
                       ("Read", {"file_path": "link.txt"}), ("Read", {"file_path": "hard.txt"}),
                       ("Grep", {"path": "hard.txt"}), ("Grep", {"path": "link.txt"}), ("Grep", {"path": "../secret"}),
                       ("Glob", {"pattern": "../secret/*.txt"}), ("Read", {"file_path": "README.md"})]:
        guard = role_guard.sensitive_tool_refusal(tool, args, str(clone), listed=[secret])
        refused += bool(guard)
        ours = shim._reads_pass({"tool_name": tool, "tool_input": args, "cwd": str(clone)})
        assert not (guard and ours), (tool, args)
    assert refused >= 7


def test_the_shim_reads_a_folders_entry_as_the_guard_does_and_no_file_with_a_second_name(clone):
    """notes/PLAN-SHIM-READER.md. An entry that ends in `/` is a folder with all that stands under it: a file of it
    under another name in the clone is not read, nor anything while it links into the clone. A file with a second name
    is not read whatever it is, since the guard closes some that no config lists; one with a single name is."""
    config, deep = clone / ".mishmeret" / "config.json", clone.parent / "secret" / "a" / "deep.txt"
    config.write_text(json.dumps(dict(json.loads(config.read_text()),
                                      guard={"sensitive_paths": [f"{clone.parent}/secret/"]})))
    deep.parent.mkdir()
    deep.write_text("placeholder")
    os.link(deep, clone / "deep.txt")
    (clone.parent / "unlisted.txt").write_text("placeholder")
    os.link(clone.parent / "unlisted.txt", clone / "other.txt")
    for name in ("hard.txt", "deep.txt", "other.txt"):
        for event in (call("Read", file_path=name), call("Grep", pattern="x", path=name)):
            rc, said = ask(clone, event)
            assert rc == 2 and "This check failed" not in said, (event, said)
    for event in (call("Read", file_path="README.md"), call("Grep", pattern="x"), call("Glob", pattern="*.txt")):
        assert ask(clone, event) == (0, ""), event
    os.symlink(clone / "README.md", deep.parent / "into")       # the folder's own link: the file it names is a secret
    assert ask(clone, call("Read", file_path="README.md"))[0] == 2
