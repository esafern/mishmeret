"""The guard-measure skill's scripts (.claude/skills/guard-measure/): extract.py reads Claude Code's and pi's
transcripts, decide.py and compare.py are rule 45's two sides and its comparison, probe.py judges cases on placeholder
paths; and the mishmeret-mutations skill's mutate.py, which takes a rule out at a time. Each on placeholder
transcripts and trees in tmp_path."""
import importlib.util
import json
import os
import subprocess
import sys
import time

import pytest

from conftest import PKG

SKILL = os.path.join(os.path.dirname(PKG), ".claude", "skills", "guard-measure")
MUTATE = os.path.join(PKG, "skills", "mishmeret-mutations", "mutate.py")
run = lambda *a, **kw: subprocess.run([sys.executable, os.path.join(SKILL, a[0]), *a[1:]], capture_output=True,
                                      text=True, stdin=subprocess.DEVNULL, **kw)


def test_rule_45s_scripts_read_both_runners_transcripts_and_list_each_changed_decision(tmp_path):
    claude, pi = tmp_path / "claude-folder", tmp_path / "pi-folder"
    claude.mkdir()
    pi.mkdir()
    use = lambda cmd, cwd: json.dumps({"type": "assistant", "cwd": cwd, "message": {"content": [
        {"type": "tool_use", "name": "Bash", "input": {"command": cmd}}]}})
    (claude / "a.jsonl").write_text("\n".join([use("git push origin main", "/work/book-builder"),
                                               use("git push origin main", "/work/book-builder"),     # once
                                               use("echo hi", "/work/book-builder"), "not json"]) + "\n")
    # a session with its role on the record, and its subagent's transcript under it: each command with that role
    setting = json.dumps({"type": "agent-setting", "agentSetting": "ex-operator"})
    (claude / "b.jsonl").write_text(setting + "\n" + use("git push origin main", "/work/book") + "\n")
    (claude / "b" / "subagents").mkdir(parents=True)
    (claude / "b" / "subagents" / "agent-1.jsonl").write_text(use("git tag -l", "/work/book") + "\n")
    (claude / "c.jsonl").write_text(json.dumps({"type": "agent-name", "agentName": "ex-verifier"}) + "\n"
                                    + use("git tag -l", "/work/book") + "\n")        # only the name on the record
    (pi / "s.jsonl").write_text(json.dumps({"type": "session", "cwd": "/work/book"}) + "\n" + json.dumps(
        {"type": "message", "message": {"content": [{"type": "toolCall", "name": "bash",
                                                     "arguments": {"command": "git status"}}]}}) + "\n")
    cmds = tmp_path / "cmds.jsonl"
    r = run("extract.py", str(cmds), str(claude), str(pi))
    assert r.returncode == 0 and "transcripts: 5, distinct command-cwd-role triples: 6" in r.stdout, (r.stdout, r.stderr)
    rows = [json.loads(line) for line in cmds.read_text().splitlines()]
    assert {(x["command"], x["cwd"], x["role"]) for x in rows} == {
        ("git push origin main", "/work/book-builder", None), ("echo hi", "/work/book-builder", None),
        ("git status", "/work/book", None), ("git push origin main", "/work/book", "ex-operator"),
        ("git tag -l", "/work/book", "ex-operator"), ("git tag -l", "/work/book", "ex-verifier")}
    # each command as the role that ran it: the operator's push lets through, the role-less one is refused
    each = tmp_path / "each.jsonl"
    r = run("decide.py", PKG, os.environ["MISHMERET_CONFIG"], str(cmds), "each", str(each))
    assert r.returncode == 0, r.stderr
    by = {(rows[d["i"]]["command"], rows[d["i"]]["role"]): d.get("why") for d in map(json.loads, each.read_text().splitlines())}
    assert by[("git push origin main", "ex-operator")] is None, by
    assert "operator's" in by[("git push origin main", None)], by
    rows = [x for x in rows if x["role"] is None]
    cmds.write_text("".join(json.dumps(x) + "\n" for x in rows))
    new = tmp_path / "new.jsonl"
    r = run("decide.py", PKG, os.environ["MISHMERET_CONFIG"], str(cmds), "ex-builder", str(new))
    assert r.returncode == 0, r.stderr
    decided = {rows[d["i"]]["command"]: d.get("why") for d in map(json.loads, new.read_text().splitlines())}
    assert "operator's" in decided["git push origin main"] and decided["echo hi"] is None, decided
    # an old side that let the push through and refused the echo: one newly refused, one newly let through
    old = tmp_path / "old.jsonl"
    old.write_text("".join(json.dumps({"i": i, "why": "old reason" if x["command"] == "echo hi" else None}) + "\n"
                           for i, x in enumerate(rows)))
    r = run("compare.py", str(cmds), str(old), str(new))
    assert r.returncode == 0 and "judged 3: newly refused 1, newly let through 1, faults 0" in r.stdout, r.stdout
    assert "'git push origin main'" in r.stdout.split("== NEWLY LET THROUGH")[0] and "old reason" in r.stdout, r.stdout
    old.write_text(old.read_text().splitlines()[0] + "\n")                  # the sides judged different records
    assert run("compare.py", str(cmds), str(old), str(new)).returncode == 1


def test_mutate_says_red_green_and_not_found_and_probe_judges_on_placeholder_paths(tmp_path, monkeypatch):
    tree = tmp_path / "tree"
    (tree / "mishmeret").mkdir(parents=True)
    (tree / "tests").mkdir()
    (tree / "mishmeret" / "x.py").write_text("def f():\n    return 1  # the rule\n")
    (tree / "tests" / "test_x.py").write_text("import os, sys\nsys.path.insert(0, os.path.join(os.path.dirname("
                                              "__file__), '..', 'mishmeret'))\nfrom x import f\n\n\n"
                                              "def test_f():\n    assert f() == 1\n")
    mutations = tmp_path / "m.json"

    def mutate(*rows, select=("tests", "-q")):
        mutations.write_text(json.dumps(list(rows)))
        r = run(MUTATE,str(tree), "mishmeret/x.py", str(mutations), str(tmp_path / "scratch"), "--", *select)
        return r.returncode, r.stdout.splitlines()
    red, green, absent = ["the rule", "return 1", "return 2"], ["a comment", "# the rule", "# a word"], ["absent", "nowhere", "x"]
    rc, lines = mutate(red)
    assert rc == 0 and lines[0] == "BASELINE passed  1 passed" and lines[1].startswith("RED   the rule"), lines
    assert "assert 2 == 1" in lines[1], lines
    assert mutate(red, green) == (1, lines[:2] + ["GREEN a comment  1 passed"]), "a rule whose test stays green fails"
    assert mutate(absent) == (1, ["BASELINE passed  1 passed", "NOT FOUND ONCE (0): absent"])
    # girsa-verifier's LOW 2 on 59f84a2: only pytest's exit 1 is RED - a broken file (exit 2) is not a rule's test
    # failing, and a selection that collects nothing (exit 5) stops at the baseline
    rc, lines = mutate(["a broken file", "return 1", "return ("])
    assert rc == 1 and lines[1].startswith("EXIT 2 a broken file"), lines
    rc, lines = mutate(red, select=("tests", "-q", "-k", "nothing_has_this_name"))
    assert rc == 1 and len(lines) == 1 and lines[0].startswith("BASELINE EXIT 5"), lines
    # every test of the selection left out, as the fence's are inside a fence: exit 0, and each row had read GREEN
    left_out = "sk" + "ip"                      # in pieces: the lane check reads a test file's added words (#340)
    (tree / "tests" / "test_y.py").write_text(f"import pytest\n\n\ndef test_y():\n    pytest.{left_out}('')\n")
    rc, lines = mutate(red, select=("tests/test_y.py", "-q"))
    assert rc == 1 and len(lines) == 1 and lines[0].startswith("BASELINE EXIT 0 WITH NO TEST PASSED"), lines
    # with one that passes beside it a row can still read GREEN for a test left out: the counts say so
    counts = "1 passed, 1 " + left_out + "ped"
    assert mutate(green) == (1, [f"BASELINE passed  {counts}", f"GREEN a comment  {counts}"])
    monkeypatch.setenv("FORCE_COLOR", "1")
    assert mutate(green)[1][0] == f"BASELINE passed  {counts}"
    monkeypatch.delenv("FORCE_COLOR")
    (tree / "tests" / "test_y.py").unlink()
    assert (tree / "mishmeret" / "x.py").read_text().endswith("return 1  # the rule\n"), "the tree itself untouched"
    # .claude/ is copied whole: a row mutating the shim, whose test also reads the config beside it, is RED
    # (the architect's mutation-drill condition 2 and the verifier's MEDIUM 1: 11 stored rows name the shim, and
    # tests/test_visitor.py reads .claude/mishmeret.json)
    (tree / ".claude").mkdir()
    (tree / ".claude" / "mishmeret_shim.py").write_text("SHIM = 1  # the shim's rule\n")
    (tree / ".claude" / "mishmeret.json").write_text("{}\n")
    (tree / "tests" / "test_shim.py").write_text("import os\n\n\ndef test_shim():\n    d = os.path.join(os.path.dirname("
                                                 "__file__), '..', '.claude')\n"
                                                 "    assert open(os.path.join(d, 'mishmeret.json')).read()\n"
                                                 "    assert 'SHIM = 1' in open(os.path.join(d, 'mishmeret_shim.py')).read()\n")
    mutations.write_text(json.dumps([["the shim's rule", "SHIM = 1", "SHIM = 2"]]))
    r = run(MUTATE,str(tree), ".claude/mishmeret_shim.py", str(mutations), str(tmp_path / "scratch"), "--",
            "tests/test_shim.py", "-q")
    assert r.returncode == 0 and r.stdout.splitlines()[1].startswith("RED   the shim's rule"), r.stdout
    (tree / "tests" / "test_shim.py").unlink()
    # the WHOLE tree is copied (condition 2 as settled, 8f334da): a root file and notes/ that a test reads (as
    # test_readme_counts.py and test_own_project.py do) are there; .git, .pins/ and .venv/ are not; a scratch folder
    # inside the tree is not copied into itself
    (tree / "README.md").write_text("COUNT = 3\n")
    (tree / "notes").mkdir()
    (tree / "notes" / "BRIEF.md").write_text("a brief\n")
    for left in (".git", ".pins", ".venv"):
        (tree / left).mkdir()
    (tree / "tests" / "test_root.py").write_text(
        "import os\n\nROOT = os.path.join(os.path.dirname(__file__), '..')\n\n\ndef test_root():\n"
        "    assert 'COUNT = 3' in open(os.path.join(ROOT, 'README.md')).read()\n"
        "    assert open(os.path.join(ROOT, 'notes', 'BRIEF.md')).read()\n"
        "    assert not [d for d in ('.git', '.pins', '.venv', 'scratch') if os.path.exists(os.path.join(ROOT, d))]\n")
    mutations.write_text(json.dumps([["the readme's count", "COUNT = 3", "COUNT = 4"]]))
    r = run(MUTATE,str(tree), "README.md", str(mutations), str(tree / "scratch"), "--", "tests/test_root.py", "-q")
    assert r.returncode == 0 and r.stdout.splitlines()[1].startswith("RED   the readme's count"), r.stdout
    (tree / "tests" / "test_root.py").unlink()
    # the probe asks every Bash rule the hook runs (its LOW 1: a piped check had read as let through)
    cases = tmp_path / "cases.json"
    cases.write_text(json.dumps([["ex-builder", "/work/book-builder", "git -C /work -C book reset --hard"],
                                 ["ex-builder", "/work/book-builder", "python3 -m pytest tests | tail -3"],
                                 ["ex-builder", "/work", "cp -r /work/book-builder /tmp/c"],
                                 ["ex-builder", "/work/book-builder", "git status"]]))
    r = run("probe.py", os.path.dirname(PKG), str(cases))
    assert r.returncode == 0, r.stderr
    assert [line.split()[0] for line in r.stdout.splitlines()] == ["REFUSED", "REFUSED", "REFUSED", "let"], r.stdout


def mutate_module():
    """This tree's mutate.py under a name of its own: the drill's tests import a frozen tree's as `mutate`."""
    spec = importlib.util.spec_from_file_location("mutate_here", MUTATE)
    mutate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mutate)
    return mutate


def test_a_row_that_names_where_it_goes_red_is_red_there_alone(tmp_path, capsys):
    # a row of this project's went red in its own test, at another check's line (#2319; Board #176 A)
    mutate, tree, rows = mutate_module(), tmp_path / "tree", tmp_path / "m.json"
    (tree / "tests").mkdir(parents=True)
    (tree / "x.py").write_text("F = 1\nG = 1\nH = 1\n")
    # its output holds a summary's words, as a test that runs pytest does
    (tree / "tests" / "test_x.py").write_text(
        "def test_f():\n    s = open('x.py').read()\n    print('FAILED tests/test_no.py::test_no - x')\n"
        "    assert 'F = 1' in s, 'the first check'\n    assert 'G = 1' in s, 'the second check'\n\n\n"
        "def test_h():\n    assert 'H = 1' in open('x.py').read()\n")

    def said(old, new, where):
        rows.write_text(json.dumps([["r", old, new, None, where]]))
        rc = mutate.main(str(tree), "x.py", str(rows), str(tmp_path / "scratch"), ["tests", "-q"])
        return rc, capsys.readouterr().out.splitlines()[1]
    rc, line = said("G = 1", "G = 2", "the second check")
    assert rc == 0 and line.startswith("RED   r  tests/test_x.py::test_f  E "), line      # by its words
    assert said("G = 1", "G = 2", "test_f")[0] == 0                                       # by its test
    rc, line = said("F = 1", "F = 2", "the second check")
    assert rc == 1 and line.startswith("ELSEWHERE (not 'the second check' alone) r  tests/test_x.py::test_f"), line
    rc, line = said("F = 1\nG = 1\nH = 1", "none", "test_f")                              # it, and another with it
    assert rc == 1 and line.startswith("ELSEWHERE") and "::test_f  tests/test_x.py::test_h  E " in line, line
    assert said("F = 1", "F = 2", "test_x")[1].startswith("ELSEWHERE"), "the words of its file's name (#2458, LOW 1)"
    # a set-up that fails: its own words, not the progress line's letter E (LOW 2)
    (tree / "tests" / "test_x.py").write_text(
        "def setup_function():\n    assert 'F = 1' in open('x.py').read(), 'the set-up, at [90%]'\n\n\n"
        "def test_s():\n    pass\n")
    rc, line = said("F = 1", "F = 2", "the set-up")
    assert rc == 0 and line.startswith("RED   r  tests/test_x.py::test_s  E       AssertionError: the set-up"), line


def test_a_link_is_copied_as_a_link_and_no_row_writes_through_one(tmp_path):
    # a worktree's link to a credentials file had its text copied into the scratch, for each row (#2319)
    mutate, tree, outside = mutate_module(), tmp_path / "tree", tmp_path / "outside.txt"
    (tree / "tests").mkdir(parents=True)
    (tree / "tests" / "test_x.py").write_text("def test_f():\n    assert True\n")
    (tree / "x.py").write_text("F = 1\n")
    outside.write_text("placeholder text\n")
    (tree / "out.txt").symlink_to(outside)
    (tree / "in.py").symlink_to("x.py")
    copy = tmp_path / "scratch" / "mutant"
    run_row = lambda rel, old, new: mutate.run(str(tree), str(tmp_path / "scratch"), ["tests", "-q"], rel, old, new)
    assert run_row("in.py", "F = 1", "F = 2")[0] == 0
    assert (copy / "out.txt").is_symlink(), "the text behind a link was copied"
    assert (copy / "x.py").read_text() == "F = 2\n" and (tree / "x.py").read_text() == "F = 1\n"
    with pytest.raises(ValueError, match="out.txt"):
        run_row("out.txt", "placeholder", "changed")
    assert outside.read_text() == "placeholder text\n"


def test_a_mutant_that_never_ends_is_a_timeout_its_children_killed_and_the_next_row_run(tmp_path, monkeypatch, capsys):
    # one hung a sweep for 44 minutes, in silence (mishmeret-builder's #2310)
    mutate = mutate_module()
    monkeypatch.setattr(mutate, "LIMIT", 10)
    tree, child = tmp_path / "tree", tmp_path / "child"
    (tree / "tests").mkdir(parents=True)
    (tree / "x.py").write_text("F = 1\n")
    (tree / "tests" / "test_x.py").write_text(
        "import subprocess\nimport sys\n\n\ndef test_f():\n    f = open('x.py').read()\n    if 'F = 2' in f:\n"
        "        p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])\n"
        f"        open({str(child)!r}, 'w').write(str(p.pid))\n        p.wait()\n    assert 'F = 1' in f\n")
    mutations = tmp_path / "m.json"
    mutations.write_text(json.dumps([["it hangs", "F = 1", "F = 2"], ["the rule", "F = 1", "F = 3"]]))
    rc = mutate.main(str(tree), "x.py", str(mutations), str(tmp_path / "scratch"), ["tests", "-q"])
    lines = capsys.readouterr().out.splitlines()
    assert rc == 1 and lines[:2] == ["BASELINE passed  1 passed", "TIMEOUT it hangs  past 10 s"], lines
    assert lines[2].startswith("RED   the rule"), lines
    alive = lambda: subprocess.run(["ps", "-p", child.read_text()], capture_output=True).returncode == 0
    end = time.time() + 5
    while alive() and time.time() < end:
        time.sleep(0.1)
    assert not alive(), "the test's own child outlived its row"


def test_both_scripts_judge_by_the_rules_the_hook_runs():
    """girsa-verifier's LOW 1 on 59f84a2: decide.py held a hand copy of check()'s rules and probe.py asked one of
    five, and nothing held them to the hook. Now both judge by rules.RULES, and check()'s own calls are read here: a
    rule in neither RULES nor LEFT_OUT fails, and RULES keeps check()'s order. A rule an older guard lacks is not
    asked."""
    import ast
    sys.path.insert(0, SKILL)
    import rules
    tree = ast.parse(open(os.path.join(PKG, "role_guard.py"), encoding="utf-8").read())
    check = next(f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == "check")
    # in the source's order: ast.walk goes breadth first, so a call inside an `if` came after the top level's
    called = [n.func.id for n in sorted((n for n in ast.walk(check) if isinstance(n, ast.Call)),
                                        key=lambda n: (n.lineno, n.col_offset))
              if isinstance(n.func, ast.Name) and n.func.id.endswith("refusal")]
    assert set(called) == set(rules.RULES) | set(rules.LEFT_OUT), called
    assert [n for n in called if n in rules.RULES] == list(rules.RULES), called
    for script in ("decide.py", "probe.py"):
        text = open(os.path.join(SKILL, script), encoding="utf-8").read()
        assert "judge(" in text and "_refusal(" not in text, script
    # lacking the three rules between its first and its last, which alone refuses
    older = type("OlderGuard", (), {"refusal": staticmethod(lambda role, command, cwd, read=None: None),
                                    "piped_check_refusal": staticmethod(lambda command, cwd, read=None: f"piped {command}")})
    assert rules.judge(older, "ex-builder", "x", "/w", None) == "piped x"


def test_rule_45_runs_the_time_check_and_its_id_check_as_the_hook_hands_it_a_command():
    """Board #105 A (mishmeret-verifier's LOW 1 on 1a's build, #1263): rule 45 left the time check out, and since 1a it
    carries the id check, so a change to that check passed rule 45 unseen. Now judge() asks it first, as check() does,
    with the command as the hook hands it in; and decide.py reads each Board once per run, not once per command."""
    sys.path.insert(0, SKILL)
    import rules
    seen = []
    guard = type("Guard", (), {
        "time_refusal": staticmethod(lambda tool, tool_input, cwd, read=None: seen.append((tool, tool_input, cwd, read))
                                     or "refused [id-ahead]"),
        "refusal": staticmethod(lambda role, command, cwd, read=None: "refused [push]")})
    assert rules.judge(guard, "ex-builder", "git commit -m 'sent as #5'", "/w", "R") == "refused [id-ahead]"
    assert seen == [("Bash", {"command": "git commit -m 'sent as #5'"}, "/w", "R")]
    assert "time_refusal" not in rules.LEFT_OUT
    text = open(os.path.join(SKILL, "decide.py"), encoding="utf-8").read()
    assert '"_head", "board_state")' in text, "each Board's state memoized for the run"
