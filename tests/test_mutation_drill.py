"""The mutation drill (notes/PLAN-MUTATION-DRILL.md; notes/design/mutation-drill-2026-12-15.md): every stored mutation
run again on a frozen head, through mishmeret-mutations' mutate.py run(); its result kept and compared with the
last. On a placeholder tree in tmp_path, never Mishmeret's own; and the manifest held to the
stored files (condition 4)."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time

import pytest
from conftest import PKG

ROOT = os.path.dirname(PKG)
SKILL = (".claude", "skills", "mutation-drill")       # Board #80 A
ID = ["-c", "user.name=placeholder", "-c", "user.email=placeholder@example.org"]


def drill_module():
    spec = importlib.util.spec_from_file_location("drill", os.path.join(ROOT, *SKILL, "drill.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def put(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text if isinstance(text, str) else json.dumps(text))


def test_the_drill_runs_each_row_on_the_frozen_head_and_compares_with_the_last(tmp_path, monkeypatch, capsys):
    """A rule its test sees is RED; one no test sees is GREEN, a finding - but only once the whole suite stays green on
    it too: one its selection misses and another test sees is RED, said (the verifier's HIGH 1, #656); a row whose
    `old` is gone, one marked not run here, a retired one and one whose selection fails unmutated are listed apart,
    never counted GREEN (conditions 2, 6; #630), and the last fails the run; the copy holds the tree's root files
    (#656: README.md, agents.sh); a row that faults is said and the run goes on (#656 LOW 1); a re-pointed row runs its
    new text; a script's own lines are read (condition 3); the result names main's sha and the versions (condition 5);
    and a row GREEN now that was RED in the earlier result is named."""
    for k in ("MISHMERET_CONFIG", "MISHMERET_AS", "CLAUDE_PROJECT_DIR"):
        monkeypatch.delenv(k, raising=False)
    frozen = str(tmp_path / "frozen")
    put(frozen, "mishmeret/m.py", "def f(x):\n    return x + 1\n\n\ndef g(x):\n    return x * 2\n\n\n"
        "def k(x):\n    return x - 7\n\n\ndef v():\n    return 'v'\n\n\ndef w():\n    return 'w'\n")
    imp = "import os\nimport sys\n\nsys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'mishmeret'))\n" \
          "import m  # noqa: E402\n\n\n"
    # a1's failure prints the home folder, as a venv's path or pytest's temporary folder does (#705 LOW 3)
    # a passing test before it: with -x the report lists it first, and the failing one is named (#767 LOW 2)
    put(frozen, "tests/test_m.py", imp + "def test_e():\n    assert m.w()\n\n\n"
        "def test_f():\n    assert m.f(1) == 2, os.path.expanduser('~')\n\n\n"
        "def test_w():\n    assert m.w()\n")
    # a test that needs the repository's git, as the demo needs a clone: CLONE's, run once on a clone (#665 (a))
    put(frozen, "tests/test_git.py", "import os\nimport subprocess\n\n\ndef test_git():\n    head = subprocess.run(["
        "'git', 'show', 'HEAD:mishmeret/m.py'], cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "
        "capture_output=True, text=True).stdout\n    assert \"return 'v'\" in head\n")
    put(frozen, "tests/test_g.py", imp + "def test_g():\n    assert m.g(2) == 4\n")     # outside a2's selection
    put(frozen, "README.md", "THE ROOT\n")
    put(frozen, "tests/test_readme.py", "import os\n\n\ndef test_readme():\n    assert 'ROOT' in open(os.path.join("
        "os.path.dirname(__file__), '..', 'README.md')).read()\n")
    skill = os.path.join("mishmeret", "skills", "mishmeret-mutations")
    os.makedirs(os.path.join(frozen, skill))
    shutil.copy(os.path.join(ROOT, skill, "mutate.py"), os.path.join(frozen, skill, "mutate.py"))
    put(frozen, "notes/a/mutations.json", [["a1 f's step", "x + 1", "x + 2", None, "test_f"],
["a2 g's factor", "x * 2", "x * 3"],
                                           ["a3 gone", "x - 1", "x"], ["a4 apart", "x + 1", "x"],
                                           ["a5 moved", "x + 9", "x"], ["a6 retired", "x + 1", "x + 5"],
                                           ["a7 k's step", "x - 7", "x - 8"],
                                           ["a8 outside the copy", "Unnamed repository", "x", ".git/description"],
                                           ["a9 the root's file", "THE ROOT", "THE LEAF", "README.md"],
                                           ["a10 v's word", "return 'v'", "return 'u'"],
                                           ["a11 w loops", "return 'w'", "while True:\n        pass"]])
    # a script given the frozen tree as its TREE (condition 3: bare, it would test the builder's live worktree)
    # its rest the failure's words, the home folder among them, as check-wrapper's mutations.sh prints (#767 LOW 1)
    put(frozen, "notes/b/mutations.sh", '[ -d "$3/notes" ] && rc=1 || rc=0\necho "s1: rc=$rc FAILED x | E boom $HOME"\n'
        'echo "s2: NOT APPLIED"\n')
    put(frozen, "mishmeret/n.py", "def h():\n    return 1\n")
    put(frozen, "extra/test_n.py", "def test_h():\n    assert False\n")          # red unmutated, outside tests/
    put(frozen, "notes/c/mutations.json", [["c1 h's one", "return 1", "return 2", "mishmeret/n.py"]])
    put(frozen, ".claude/skills/mutation-drill/manifest.json", [
        {"file": "notes/a/mutations.json", "default": "mishmeret/m.py",
         "selection": {"mishmeret/m.py": ["tests/test_m.py"], ".git/description": ["tests/test_m.py"],
                       "README.md": ["tests/test_readme.py"]}, "not_run_here": {"a4": "its test needs a clone"}},
        {"file": "notes/b/mutations.sh", "script": True},
        {"file": "notes/c/mutations.json", "default": None, "selection": {"mishmeret/n.py": ["extra/test_n.py"]}},
        {"file": "notes/e/mutations.json", "default": "mishmeret/m.py", "selection": {"mishmeret/m.py": ["clone"]}}])
    put(frozen, "notes/e/mutations.json", [["e1 v's word", "return 'v'", "return 'u'"]])        # #2729, MEDIUM 1
    put(frozen, ".claude/skills/mutation-drill/overrides.json", {"notes/a/mutations.json": {
        "a5": {"old": "return x + 1", "new": "return x - 1"}, "a6": {"retired": "another row takes it out"}}})
    subprocess.run(["git", "init", "-q", frozen], check=True)
    subprocess.run(["git", "-C", frozen, "add", "-A"], check=True)
    subprocess.run(["git", "-C", frozen, *ID, "commit", "-q", "-m", "a head"], check=True)
    sha = subprocess.run(["git", "-C", frozen, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    runs = tmp_path / "runs"
    drill = drill_module()
    for day in ("2026-10-01", "2026-11-01"):         # the newest is the last (mishmeret-verifier's #2715, LOW 1)
        put(str(runs), day + "-0000000.md", drill.written(
            {"main": "0" * 40, "date": day, "python": "x", "pytest": "x", "rows": [
                {"file": "notes/a/mutations.json", "name": "a7 k's step", "result": "RED", "line": "t"}]}, None))
    monkeypatch.setattr(drill, "CLONE", ["tests/test_git.py"])
    monkeypatch.setattr(drill, "LIMIT", 10)                          # a11's loop: TIMEOUT, never GREEN (#665 (b))
    record, last, out = drill.drill(frozen, str(runs), str(tmp_path / "scratch"), workers=2)
    printed = capsys.readouterr().out
    assert printed.startswith(f"to be compared with {runs / '2026-11-01-0000000.md'}\n"), printed      # #2709 NOTE 2
    assert last["date"] == "2026-11-01", last
    got = {r["name"]: (r["result"], r["line"]) for r in record["rows"]}
    assert {n: g[0] for n, g in got.items()} == {
        "a1 f's step": "RED", "a2 g's factor": "RED", "a3 gone": "APART", "a4 apart": "APART", "a5 moved": "RED",
        "a6 retired": "APART", "a7 k's step": "GREEN", "a8 outside the copy": "FAULT", "a9 the root's file": "RED",
        "a10 v's word": "RED", "a11 w loops": "TIMEOUT", "s1": "RED", "s2": "APART", "c1 h's one": "APART",
        "e1 v's word": "RED"}, got
    assert got["e1 v's word"][1] == "tests/test_git.py::test_git", got["e1 v's word"]
    assert got["a2 g's factor"][1].startswith("only the whole suite sees it: "), got["a2 g's factor"]
    assert got["a10 v's word"][1].startswith("only a clone's tests see it: "), got["a10 v's word"]
    assert got["a11 w loops"][1] == "past 10 s", got["a11 w loops"]
    assert got["a8 outside the copy"][1] == "FileNotFoundError", got["a8 outside the copy"]
    # the result keeps the failing test's node id, never a failure's words: the file passes the lane check's scan
    # of a commit's added lines (#705 LOW 3, the architect's #707); the words go to the scratch's said.txt alone
    assert got["a1 f's step"][1] == "tests/test_m.py::test_f", got["a1 f's step"]
    assert got["a2 g's factor"][1] == "only the whole suite sees it: tests/test_g.py::test_g", got["a2 g's factor"]
    spec = importlib.util.spec_from_file_location("lane_check_here", os.path.join(ROOT, ".claude", "lane_check.py"))
    lane_check = importlib.util.module_from_spec(spec)      # sys.path and sys.modules untouched (#667 NOTE 2)
    spec.loader.exec_module(lane_check)
    # forbidden() finds the main clone's roster by git: in a copy without .git (mutate.py's, the drill's), the frozen
    # placeholder's git - no roster, so the home folder and the login alone are checked there
    monkeypatch.chdir(ROOT if os.path.exists(os.path.join(ROOT, ".git")) else frozen)
    pattern, _ = lane_check.forbidden()
    carried = [ln for ln in open(out, encoding="utf-8") if pattern.search(ln) or [
        a for a in lane_check.PERSONAL_ADDRESS.findall(ln) if not lane_check.NOT_PERSONAL.search(a)]]
    assert carried == [] and os.path.expanduser("~") in open(tmp_path / "scratch" / "said.txt").read(), carried
    assert got["a3 gone"][1] == "not found once (found 0)" and got["a4 apart"][1].startswith("not run here")
    assert got["c1 h's one"][1].startswith("its selection fails unmutated (exit 1)"), got["c1 h's one"]
    assert got["a6 retired"][1] == "retired: another row takes it out"
    assert record["main"] == sha and record["python"] == sys.version.split()[0] and "pytest" in record["pytest"]
    assert os.path.basename(out) == f"{record['date']}-{sha[:7]}.md" and drill.read(out) == record
    said = drill.report(record, last)
    assert all("    " + ln in open(out, encoding="utf-8").read().split("\n") for ln in said.split("\n")), said
    # the step that was never run (notes/PLAN-DRILL-RECORD.md): a notes landing's own lane check on the staged record
    rel = "notes/reviews/mutation-drill/" + os.path.basename(out)
    os.makedirs(os.path.dirname(os.path.join(frozen, rel)))
    shutil.copy(out, os.path.join(frozen, rel))
    for f in ("size_report.py", "config.py"):       # what the lane check loads from the committing tree
        shutil.copy(os.path.join(PKG, f), os.path.join(frozen, "mishmeret", f))
    subprocess.run(["git", "-C", frozen, "add", rel], check=True)
    lane = subprocess.run([sys.executable, os.path.join(ROOT, ".claude", "lane_check.py"), "mishmeret-verifier",
                           "--doc-only"], cwd=frozen, capture_output=True, text=True,
                          env=dict(os.environ, MISHMERET_CONFIG=os.path.join(ROOT, ".claude", "mishmeret.json")))
    assert lane.returncode == 0 and "1 path staged" in lane.stdout, lane.stdout + lane.stderr
    subprocess.run(["git", "-C", frozen, "rm", "-q", "-f", rel], check=True)
    assert "rows 15: RED 7, GREEN 1, apart 5, EXIT 0, faults 1, timeouts 1" in said, said
    assert "GREEN    notes/a/mutations.json | a7 k's step" in said, said
    assert "seen only by the whole suite or a clone (2)" in said, said
    assert "RED -> GREEN  notes/a/mutations.json | a7 k's step" in said, said
    # condition 2's check: each selection, the whole suite and the clone's tests unmutated, the red one said, exit 1
    assert drill.main([frozen, str(runs), str(tmp_path / "scratch"), "--workers", "2", "--baselines"]) == 1
    printed = capsys.readouterr().out
    assert "EXIT 1   extra/test_n.py -q -x" in printed and \
        "passed   " + " ".join(drill.wide()) in printed and "passed   clone tests/test_git.py" in printed \
        and "selections 5 (the whole suite and the clone's among them), red 1" in printed, printed
    # a selection red unmutated fails the run though no row is GREEN
    assert drill.main([frozen, str(runs), str(tmp_path / "scratch-c"), "--only", "notes/c/mutations.json"]) == 1
    os.remove(tmp_path / "scratch" / "kept.jsonl")              # the whole drill's baselines: another --only follows
    # the whole suite red unmutated: no GREEN is checked on it, and that is said
    put(frozen, "tests/test_red.py", "def test_red():\n    assert False\n")
    record, last, _ = drill.drill(frozen, str(runs), str(tmp_path / "scratch"), 2, ["notes/a/mutations.json"])
    assert last["date"] == "2026-11-01", "the run's own file, written again, is not the last"
    got = {r["name"]: (r["result"], r["line"]) for r in record["rows"]}
    assert got["a2 g's factor"][0] == "GREEN" and got["WIDE"][0] == "FAULT" and \
        got["WIDE"][1].startswith("fails unmutated, so no GREEN was checked on it"), got
    # a script entry past SCRIPT_LIMIT is TIMEOUT, its own runs killed with it (#697 LOW 1)
    late = tmp_path / "late"
    put(frozen, "notes/d/mutations.sh", f'(sleep 3; touch "{late}") &\necho "d1: rc=1"\nwait\n')
    put(frozen, ".claude/skills/mutation-drill/manifest.json", [{"file": "notes/d/mutations.sh", "script": True}])
    with pytest.raises(ValueError, match="is edited, so it is no head's copy: M .*manifest.json"):     # (20)
        drill.drill(frozen, str(runs), str(tmp_path / "scratch"), 2, ["notes/d/mutations.sh"])
    subprocess.run(["git", "-C", frozen, *ID, "commit", "-q", "-am", "another head"], check=True)
    monkeypatch.setattr(drill, "SCRIPT_LIMIT", 1)
    record, _, _ = drill.drill(frozen, str(runs), str(tmp_path / "scratch"), 2, ["notes/d/mutations.sh"])
    time.sleep(4)
    got = {r["name"]: (r["result"], r["line"]) for r in record["rows"]}
    assert got["(the script)"] == ("TIMEOUT", "past 1 s") and not late.exists(), got


def test_the_record_is_a_document_that_reads_back_as_it_was(tmp_path):
    """notes/PLAN-DRILL-RECORD.md: every row written and read back is the same row, whatever its name holds."""
    drill = drill_module()
    names = ["a1 x | y", "a2 `a` && b", "a3 a \"quote\" and a \\", "a4 two\nlines" + drill.ROWS + "### b",
             "a5 – é", "a6 \u2028 and \u0085"]
    rows = [{"file": "notes/a/mutations.json", "name": n, "result": "RED", "line": "t.py::t[a | b]"} for n in names]
    rows += [{"file": "notes/b/mutations.sh", "name": "s1", "result": "GREEN", "line": ""},
             {"file": "notes/b/mutations.sh", "name": "s2", "result": "RED", "line": "only", "wide": True}]
    rows[3]["result"] = "GREEN"          # so the report, before the rows, holds that name too
    record = {"main": "1" * 40, "date": "2026-11-01", "python": "3", "pytest": "pytest 9", "rows": rows}
    put(str(tmp_path), "r.md", drill.written(record, None))
    assert drill.read(tmp_path / "r.md") == record
    # what is no whole record is refused, before a run that would be compared with it (#2715 MEDIUM 1)
    whole = drill.written(record, None)
    for text in ("", "# What this folder holds\n", whole.split(drill.ROWS)[0], whole.replace("- date: ", "")):
        put(str(tmp_path), "no.md", text)
        with pytest.raises(ValueError, match="no.md is no record of the drill"):
            drill.read(tmp_path / "no.md")
    # a letter stays a letter: the lane check looks for names in this public file, and passes over an escape (#2709)
    assert "\"a5 – é\"" in (tmp_path / "r.md").read_text(encoding="utf-8")
    # a run made in parts, each a record of its own, joined by the same pair (#2709 LOW 1)
    parts = []
    for n, some in enumerate((rows[:2], rows[2:7], rows[7:])):
        put(str(tmp_path), f"part{n}.md", drill.written(dict(record, rows=some), None))
        parts += drill.read(tmp_path / f"part{n}.md")["rows"]
    put(str(tmp_path), "joined.md", drill.written(dict(record, rows=parts), None))
    assert drill.read(tmp_path / "joined.md") == record
    # a run's own order, a file's rows apart, and the two fields that the record leaves out
    mixed = [dict(r, target="x", selection=["y"]) for r in (rows[-1], *rows[:-1])]
    put(str(tmp_path), "r.md", drill.written(dict(record, rows=mixed), None))
    assert drill.read(tmp_path / "r.md")["rows"] == [*rows[:-2], rows[-1], rows[-2]]


T = "tests/t.py::"


@pytest.fixture
def night(tmp_path, monkeypatch):
    """drill() with pytest stood in for: `sees` names the test that sees each row, `alone` the tests that fail when run
    alone unmutated, `loaded` the unmutated runs that fail once each, `slow_runs` the runs that time out, `scripted`
    the results of a script entry's row, one for each of its starts, which `started` lists; night.go(rows, last), a row
    its name and selection, gives {row: (result, line)}, night.calls the runs made: (row or None, tests)."""
    drill = drill_module()

    class Night:
        sees, alone, slow_runs, loaded, calls, places, module, stop = {}, set(), [], [], [], set(), drill, None
        scratch, runs, scripted, started = str(tmp_path / "s"), str(tmp_path / "runs"), [], []

        def script(self, frozen, entry, work):
            self.started.append(work)
            return [{"file": "s.sh", "name": "s1", "target": None, "selection": None, "line": "", "said": "",
                     "result": self.scripted[len(self.started) - 1]}]

        def run(self, work, selection, rel=None, old=None, new=None):
            tests = [a for a in selection if a.startswith(T) or a in ("sel", "sel2", "tests", "clone")]
            if old == self.stop is not None:
                raise InterruptedError
            self.calls.append((old, tests))
            self.places.add(os.path.dirname(work))
            if old is None:
                red = set(tests) & self.alone or tests in self.loaded and not self.loaded.remove(tests)
                return (1, "", "") if red else (0, "", "")
            if (old, tests) in self.slow_runs:
                return "TIMEOUT", "past", ""
            inside = {"sel": [T + "t1", T + "t2"], "sel2": [T + "t2"], "tests": [T + "t1", T + "t2", T + "t9"],
                      "clone": [T + "tc"]}
            seen = [t for a in tests for t in inside.get(a, [a]) if self.sees[old] == t or a in self.alone]
            return (1, seen[0], "E words") if seen else (0, "", "")

        def go(self, rows, last=(), **kw):
            jobs = [({"file": "f", "name": n, "target": "m.py", "selection": [s]}, "m.py", n, "x",
                     [s, *drill.CLONE] if s == "clone" else [s, "-q", "-x"]) for n, s in rows]
            entries = [{"file": "s.sh"}] if self.scripted else []
            monkeypatch.setattr(drill, "planned", lambda frozen, only: (self.run, [], jobs, entries))
            monkeypatch.setattr(drill, "run_script", self.script)
            if last:
                put(self.runs, "2026-11-01-0000000.md", drill.written(
                    {"main": "0" * 40, "date": "2026-11-01", "python": "x", "pytest": "x", "rows": [dict(
                        {"file": "f", "name": n, "result": "RED", "line": ln}, **w) for n, ln, w in last]}, None))
            record, self.last, self.out = drill.drill(str(tmp_path), self.runs, self.scratch, 1, **kw)
            return {r["name"]: (r["result"], r["line"]) for r in record["rows"]}

        def of(self, row):
            return [tests for old, tests in self.calls if old == row]
    return Night()


def test_the_test_that_caught_a_row_runs_first_and_only_its_red_counts(night):
    """notes/PLAN-DRILL-FASTER.md, the architect's 14-18: no GREEN comes but by the long way, the drill's own."""
    t1, t2, t3, t9 = (T + n for n in ("t1", "t2", "t3", "t9"))
    night.sees = {"same": t1, "moved": t2, "unseen": None, "late": t1, "bad": t2, "wide": t9, "new": t2, "other": t2,
                  "other2": t2}
    night.alone = {T + "bad"}
    night.slow_runs = [("late", [t1])]
    got = night.go([(n, "sel") for n in ("same", "moved", "unseen", "late", "bad", "wide", "new")] +
                   [("other", "sel2"), ("other2", "sel2")],
                   [("same", t1, {}), ("moved", t3, {}), ("unseen", t1, {}), ("late", t1, {}), ("bad", T + "bad", {}),
                    ("wide", "only the whole suite sees it: " + t9, {"wide": True})])
    assert got == {"same": ("RED", t1), "moved": ("RED", t2), "unseen": ("GREEN", ""), "late": ("RED", t1),
                   "bad": ("RED", t2), "wide": ("RED", "only the whole suite sees it: " + t9), "new": ("RED", t2),
                   "other": ("RED", t2), "other2": ("RED", t2)}
    assert night.of("same") == [[t1]]                                   # its own test, alone
    assert night.of("moved") == [[t3], ["sel"]]                         # which no longer sees it: the long way
    assert night.of("unseen") == [[t1], ["sel"], ["tests"], ["clone"]]  # GREEN by the long way alone
    assert night.of("late") == [[t1], ["sel"]]                          # a time-out is no RED
    assert night.of("bad") == [["sel"]]                                 # its test fails unmutated: not used
    assert night.of("wide") == [["sel"], ["tests"]]                     # as before
    assert night.of("new") == [[t1, t2, t3]]    # no record: those that caught a row of its selection, t2 in this run
    assert night.of("other") == [["sel2"]] and night.of("other2") == [[t2]]           # never another selection's
    assert sorted(t for t in night.of(None) if t[0].startswith(T)) == [[T + "bad"], [t1], [t2], [t3]]     # once each


def test_a_row_whose_selection_is_the_clones_runs_there(night):
    """mishmeret-verifier's #2729, MEDIUM 1: what CLONE's tests alone see is no `wide` row, and is not run on the whole
    suite first."""
    night.sees, night.alone = {"shown": T + "tc", "unseen": None, "wide": T + "t9"}, {T + "tc"}  # skips in a copy
    got = night.go([("shown", "clone"), ("unseen", "clone"), ("wide", "clone")])
    assert got == {"shown": ("RED", T + "tc"), "unseen": ("GREEN", ""),
                   "wide": ("RED", "only the whole suite sees it: " + T + "t9")}
    assert night.of("shown") == [["clone"]] and night.of("wide") == [["clone"], ["tests"]]


def test_a_baseline_red_beside_the_others_runs_again_alone(night):
    """mishmeret-verifier's #2729, MEDIUM 2: a red one under load would set all its rows apart; one red twice does."""
    night.sees, night.loaded = {"a": T + "t1", "b": T + "t2"}, [["sel"], ["tests"], ["sel2"], ["sel2"]]
    got = night.go([("a", "sel"), ("b", "sel2")])
    assert got == {"a": ("RED", T + "t1"), "b": ("APART", "its selection fails unmutated (exit 1): ")}
    assert night.of(None) == [["clone"], ["sel"], ["sel2"], ["tests"], ["sel"], ["sel2"], ["tests"]]


def test_a_run_that_was_stopped_goes_on_where_it_was(night, monkeypatch):
    """Each row is kept as it comes; begun again in the same scratch, the run makes no row twice, and its record is
    whole and of the day it began. A kept line cut short runs again. A red baseline is not kept, nor a row's time-out,
    exit or fault: whatever stops a run may end a row's pytest so (mishmeret-verifier's #2729, LOW 1)."""
    night.sees, night.loaded = dict.fromkeys("abcd", T + "t1"), [["sel2"], ["sel2"]]
    night.slow_runs = [("d", [T + "t1"]), ("d", ["sel"])]
    rows, night.stop = [("a", "sel"), ("d", "sel"), ("b", "sel"), ("c", "sel"), ("e", "sel2")], "c"
    with pytest.raises(InterruptedError):
        night.go(rows)
    kept = os.path.join(night.scratch, "kept.jsonl")
    lines = open(kept, encoding="utf-8").read().replace(time.strftime('"%Y-%m-%d"'), '"2026-12-01"').split("\n")
    assert [ln for ln in lines if '"b"' in ln] and not [ln for ln in lines if '"c"' in ln or '"d"' in ln], lines
    put(night.scratch, "kept.jsonl", "\n".join(lines)[:-9])             # b's line cut
    night.calls.clear()
    night.slow_runs, night.sees["e"] = [], T + "t2"
    with pytest.raises(InterruptedError):                              # stopped again at c
        night.go(rows)
    assert not night.of("a") and night.of("b") and night.of("d") and night.of(None) == [["sel2"]], night.calls
    night.stop = None
    night.calls.clear()
    assert set(night.go(rows)) == set("abcde") and os.path.basename(night.out).startswith("2026-12-01-")
    assert {old for old, _ in night.calls} == {"c"}, night.calls        # what followed the cut line was kept whole
    assert not os.path.exists(kept), "a finished run leaves nothing to go on from"
    assert len(night.places) == 3, "each start has folders of its own (the architect's 21)"


@pytest.mark.parametrize("red, first", [("tests", "GREEN"), ("clone", "APART")])
def test_a_row_judged_without_the_whole_suite_or_the_clone_is_asked_again_with_it(night, red, first):
    """mishmeret-verifier's #2733, LOW 1: kept from a start whose whole suite, or whose clone's tests, failed unmutated,
    a GREEN no one checked stood in the record of a later start where they pass."""
    night.sees, night.stop, night.loaded = {"a": None, "b": T + "t1"}, "b", [[red], [red]]
    rows = [("a", "sel"), ("b", "sel")]
    with pytest.raises(InterruptedError):
        night.go(rows)
    with open(os.path.join(night.scratch, "kept.jsonl"), encoding="utf-8") as fh:
        assert [json.loads(ln)[1]["result"] for ln in fh if ln.startswith('[["row"')] == [first]
    night.stop = None
    night.calls.clear()
    assert night.go(rows)["a"] == ("GREEN", "") and night.of("a") == [["sel"], ["tests"], ["clone"]], night.calls


def test_a_kept_row_is_on_the_disk_before_the_next_begins(night, monkeypatch):
    """A run killed outright loses no row that ended (mishmeret-verifier's #2733, LOW 2)."""
    night.sees, seen, run = {"a": T + "t1", "b": T + "t1"}, [], night.run

    def reads(work, selection, rel=None, old=None, new=None):
        if old == "b":
            with open(os.path.join(night.scratch, "kept.jsonl"), encoding="utf-8") as fh:
                seen.append('"a"' in fh.read())
        return run(work, selection, rel, old, new)
    monkeypatch.setattr(night, "run", reads)
    night.go([("a", "sel"), ("b", "sel")])
    assert seen and all(seen)


def test_a_scripts_time_out_is_not_kept_and_its_red_is(night):
    night.sees, night.stop, night.scripted = {"a": T + "t1"}, "a", ["TIMEOUT", "RED"]
    for _ in range(3):
        with pytest.raises(InterruptedError):
            night.go([("a", "sel")])
    assert len(night.started) == 2, "again after its time-out, not after its RED"


def test_what_was_kept_is_used_for_the_same_question_alone(night):
    """The architect's 20: another head, --only or drill.py is refused, and the refusal says which; the record that the
    run is compared with is the one it began with, though a newer one lies there by then."""
    night.sees, night.stop = {"a": T + "t1", "b": T + "t1"}, "b"
    rows, last = [("a", "sel"), ("b", "sel")], [("a", T + "t1", {})]
    put(night.runs, "README.md", "# This folder\n")           # no record: refused, and not kept as the last
    with pytest.raises(ValueError, match="README.md is no record"):
        night.go(rows, last)
    os.remove(os.path.join(night.runs, "README.md"))
    with pytest.raises(InterruptedError):
        night.go(rows, last)
    kept = os.path.join(night.scratch, "kept.jsonl")
    whole = open(kept, encoding="utf-8").read()
    for name, was, now in (("main", '"main": ""', '"main": "1"'), ("drill.py", '"drill.py": "', '"drill.py": "0')):
        assert was in whole, whole
        put(night.scratch, "kept.jsonl", whole.replace(was, now))
        with pytest.raises(ValueError, match=f"was kept for another {name}: "):
            night.go(rows, last)
    put(night.scratch, "kept.jsonl", whole)
    with pytest.raises(ValueError, match="was kept for another --only: "):
        night.go(rows, last, only=["f"])
    put(night.runs, "2026-11-30-2222222.md", night.module.written(
        {"main": "2" * 40, "date": "2026-11-30", "python": "x", "pytest": "x", "rows": []}, None))
    night.stop = None
    assert set(night.go(rows, last)) == {"a", "b"} and night.last["date"] == "2026-11-01"


def test_a_second_run_in_a_scratch_is_refused_while_the_first_goes_on(night, tmp_path):
    """The architect's 21: two runs would share what is kept."""
    night.sees = {"a": T + "t1"}
    with night.module.begun(str(tmp_path), night.scratch, None):
        with pytest.raises(ValueError, match="a run goes on in "):
            night.go([("a", "sel")])
    assert not night.calls and night.go([("a", "sel")])["a"][0] == "RED"
    # the baselines run by themselves first (the skill's step 3) are the run's
    assert night.module.main([str(tmp_path), night.runs, night.scratch, "--baselines"]) == 0
    night.calls.clear()
    assert night.go([("a", "sel")])["a"][0] == "RED" and night.of(None) == [], night.calls


def test_no_run_begins_while_the_hold_fails_and_a_wait_says_why_once(night, monkeypatch, tmp_path, capsys):
    night.sees, waited, why = {"a": T + "t1"}, [], tmp_path / "why"
    words = ["main is held", "main is held", "the clock"]
    why.write_text(words.pop(0))

    def sleep(seconds):
        waited.append(len(night.calls))
        why.write_text(words.pop(0)) if words else why.unlink()
    monkeypatch.setattr(night.module.time, "sleep", sleep)
    assert night.go([("a", "sel")], hold=f"! cat '{why}' 2>/dev/null")["a"][0] == "RED" and waited == [0, 0, 0]
    said = [ln[6:] for ln in capsys.readouterr().out.splitlines() if ln[2:3] == ":"]
    assert said == ["waits: main is held", "waits: the clock", "goes on"], said


def test_the_hold_is_asked_before_each_run(night, tmp_path):
    """A script's, the clone's and the baselines' by themselves among them (mishmeret-verifier's #2733, LOW 2)."""
    night.sees, night.scripted, asked = {"a": None}, ["RED"], tmp_path / "asked"
    hold = f"echo x >> '{asked}'"
    assert night.go([("a", "sel")], hold=hold)["a"][0] == "GREEN" and night.of("a")[-1] == ["clone"]
    assert len(asked.read_text().split()) == len(night.calls) + len(night.started), night.calls
    asked.unlink()
    night.calls.clear()
    assert night.module.main([str(tmp_path), night.runs, night.scratch, "--baselines", "--hold", hold]) == 0
    assert len(asked.read_text().split()) == len(night.calls) > 0


def test_every_stored_row_finds_its_text_once():
    """A piece that moves a line another piece's row names re-points that row in overrides.json, with it (76 had gone
    unseen between two monthly drills, mishmeret-verifier's #2207). Not on the drill's mutated copies, which have no
    .git: the row under test is not found there, and every GREEN would read RED."""
    if not os.path.exists(os.path.join(ROOT, ".git")):
        pytest.skip("a copy without .git: the drill's, mutated")
    _, apart, jobs, _ = drill_module().planned(ROOT, None)
    stale = [(r["file"], r["name"], r["line"]) for r in apart if r["line"].startswith("not found once")]
    assert jobs and not stale, stale


def test_the_manifest_names_every_stored_mutations_file(tmp_path):
    """Condition 4: an enumeration with a test - every tracked notes/*/mutations* file has an entry, and every entry's
    file exists; a JSON entry names a selection for each target its rows name. A skill's self-check.json is one too
    (Board #107 A: guard-measure's went stale unseen from 6bcddce to beabc29, mishmeret-verifier's LOW 2, #1286)."""
    ls = subprocess.run(["git", "-C", ROOT, "ls-files", "notes/*mutations*", ".claude/skills/*/self-check.json"],
                        capture_output=True, text=True)
    listed = ls.stdout.split()
    # without .git an empty list would pass (#656 LOW 2)
    assert ls.returncode == 0 and listed, (ls.returncode, ls.stderr)
    manifest = json.load(open(os.path.join(ROOT, *SKILL, "manifest.json"), encoding="utf-8"))
    files = [e["file"] for e in manifest]
    assert sorted(files) == sorted(set(files)) and set(listed) <= set(files), set(listed) - set(files)
    for e in manifest:
        assert os.path.exists(os.path.join(ROOT, e["file"])), e["file"]
        if e.get("script"):
            continue
        targets = {(r + [None])[3] or e["default"] for r in json.load(open(os.path.join(ROOT, e["file"])))}
        assert None not in targets and targets <= set(e["selection"]), (e["file"], targets - set(e["selection"]))
