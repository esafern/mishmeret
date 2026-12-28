"""The guard compiles a pattern at its first use, and passes over a text that holds none of the words the pattern needs
(notes/PLAN-HOOK-COST.md). Placeholder commands."""
import os
import re

import pytest

from test_guard import _fresh_guard

PROGRAM = r"(?:\S*/)?"          # each pattern with `needs` names its programs right after this, PREFIX before it


@pytest.fixture
def rg():
    return _fresh_guard()


def patterns(rg):
    """Every pattern of the module's own by its name, one in a tuple or a dict too."""
    out = {}

    def look(name, v):
        if isinstance(v, rg.re.compile):
            out[name] = v
        elif isinstance(v, (tuple, list)):
            for i, x in enumerate(v):
                look(f"{name}[{i}]", x)
        elif isinstance(v, dict):
            for k, x in v.items():
                look(f"{name}[{k}]", x)
    for name, v in vars(rg).items():
        look(name, v)
    return out


def made(rg):
    return {n for n, p in patterns(rg).items() if "_made" in vars(p)}


def programs(pattern):
    """The programs a pattern names, each as the letters it always has: `e?grep` is grep, `python[\\d.]*` python."""
    rest = pattern[pattern.rindex(PROGRAM) + len(PROGRAM):]
    group = re.match(r"\((?:\?:)?([^()]*)\)", rest)
    names = group.group(1).split("|") if group else [re.match(r"[a-z]+(?:\\s\+[a-z]+)?", rest).group(0)]
    return [re.sub(r"\[[^\]]*\]\*|\w\?", "", n) for n in names]


def test_every_pattern_compiles_and_none_does_at_the_start(rg):
    """A fault in one would otherwise show only when a command first needs it."""
    assert len(patterns(rg)) > 80 and len(made(rg)) < 5, made(rg)
    for name, p in patterns(rg).items():
        assert p.finditer and isinstance(p._made, re.Pattern), name


def test_each_program_that_a_pattern_names_holds_one_of_its_words(rg):
    with_needs = {n: p for n, p in patterns(rg).items() if p.needs}
    assert len(with_needs) == 10, sorted(with_needs)
    for name, p in with_needs.items():
        named = programs(p.pattern)
        assert named and all(any(w in n for w in p.needs) for n in named), (name, named, p.needs)
        assert all(any(w in n for n in named) for w in p.needs), (name, "a word of no program", p.needs)
    assert programs(with_needs["HANDOVER_PROG"].pattern)[-3:] == ["truncate", "find", "dd"]
    assert programs(with_needs["READS_UNDER"].pattern)[:3] == ["grep", "fgrep", "rg"]


def test_a_plain_call_compiles_no_long_pattern_it_cannot_need(rg, tmp_path):
    ev = {"agent_type": "ex-builder", "cwd": str(tmp_path), "session_id": "s"}
    assert rg.check(dict(ev, tool_name="Read", tool_input={"file_path": str(tmp_path / "x")}), [""]) == 0
    long = {n for n, p in patterns(rg).items() if len(p.pattern) > 5000}
    assert len(long) > 15 and not made(rg) & long, made(rg) & long
    assert rg.check(dict(ev, tool_name="Bash", tool_input={"command": "ls -la"}), [""]) == 0
    assert made(rg) & long <= {"RUNS"}, made(rg) & long


def test_a_pattern_is_asked_where_its_word_stands(rg):
    for name, command in (("GIT", "/x/git status"), ("CP", "nohup cp a b"), ("HANDOVER_PROG", "gsed -i x f"),
                          ("INTERPRETER", "python3.12 x.py"), ("READS_UNDER", "fgrep x f"), ("CLAUDE_MCP", "claude mcp get x"),
                          ("TMUX_KILL", "tmux kill-server"), ("PKILL", "killall x"), ("CLAUDE", "pi --role x")):
        for form in (command, f"echo $({command})", f"X=1 {command}"):
            assert rg._found(getattr(rg, name), form, rg.mask(form)), (name, form)
        assert not rg._found(getattr(rg, name), "ls -la", "ls -la"), name


def test_a_script_is_read_however_its_name_is_quoted(rg):
    for form in ("bash x.sh", 'bash "x.s"h', "bash x.s\\h", "bash x'.sh'", "nohup ./x.sh a"):
        assert [os.path.basename(p) for _, p, _ in rg.scripts_run(form, rg.mask(form))] == ["x.sh"], form
    fresh = _fresh_guard()
    assert not list(fresh.scripts_run("ls", "ls")) and "SCRIPT" not in made(fresh)
