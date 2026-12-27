"""The skills Mishmeret ships (mishmeret/skills/; notes/PLAN-SHIPPED-SKILLS.md), kept true to the code they describe
(THE SECOND COPY OF THE TRUTH; girsa-architect's Q3): each name a skill uses in backticks - a land.py or board.py
subcommand, an option of land.py, board.py or agents.sh, a config field, a script - exists in the code. Each says it is
Mishmeret's general procedure (Q1). And, reported without failing, a skill whose named scripts changed after it last
did, for a pin bump's operator to re-read."""
import ast
import os
import re
import subprocess
import warnings

import config
from conftest import PKG

SKILLS = os.path.join(PKG, "skills")
TABLES = {"night": config.NIGHT, "sizes": config.SIZES, "start_reads": config.START_READS, "land": config.LAND,
          "guard": config.GUARD, "budget": config.BUDGET, "drafts": config.DRAFTS}


def read(name):
    return open(os.path.join(PKG, name), encoding="utf-8").read()


def parsers(name):
    """The subcommand names a script's argparse defines (`add_parser("x")`)."""
    return {n.args[0].value for n in ast.walk(ast.parse(read(name))) if isinstance(n, ast.Call)
            and getattr(n.func, "attr", "") == "add_parser" and n.args and isinstance(n.args[0], ast.Constant)}


def shipped():
    return sorted(d for d in os.listdir(SKILLS) if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md")))


def misnamed(text):
    """Each name `text` uses in backticks that the code lacks."""
    subs = {"land.py": parsers("land.py"), "board.py": parsers("board.py")}
    bad = []
    for span in re.findall(r"`([^`]+)`", text):
        for script in ("land.py", "board.py", "agents.sh"):
            if re.search(r"(?<![\w-])" + re.escape(script) + r"\b", span):
                after = re.search(re.escape(script) + r"\s+([a-z][\w-]*)", span)
                if script in subs and after and after.group(1) not in subs[script]:
                    bad.append(f"{script} {after.group(1)}")
                bad += [f"{script} {o}" for o in re.findall(r"(?<![\w-])(--[a-z][\w-]*)", span)
                        if o != "--help" and o not in read(script)]          # --help is argparse's own
        for token in re.findall(r"(?<![\w./-])([a-z_]+)\.([a-z_]+)(?![\w./-])", span):
            if token[0] in TABLES and token[1] not in TABLES[token[0]] and token[1] not in ("py", "sh", "ts", "md"):
                bad.append(".".join(token))
        for script in re.findall(r"(?<![\w-])([a-z][\w-]*\.(?:py|sh|ts))\b", span):
            if not any(os.path.exists(os.path.join(PKG, d, script)) for d in ("", "skills/mishmeret-mutations")):
                bad.append(script)
    return bad


def test_each_shipped_skill_names_only_what_the_code_has_and_says_it_is_mishmerets():
    names = shipped()
    assert names == ["mishmeret-landing", "mishmeret-mutations", "mishmeret-push-and-pin", "mishmeret-review",
                     "mishmeret-sessions", "mishmeret-status-report"]
    for name in names:
        text = open(os.path.join(SKILLS, name, "SKILL.md"), encoding="utf-8").read()
        head = text.split("---")[1]
        assert re.search(r"^name: " + re.escape(name) + "$", head, re.M), name
        description = re.search(r"^description: (.*)$", head, re.M).group(1)
        assert "Mishmeret's general procedure" in description and "the project's own skill" in description, name
        assert misnamed(text) == [], (name, misnamed(text))


def unnamed_lessons(text):
    """Each lesson `text` cites that LESSONS.md lacks - a bold all-capitals run is a lesson's name - and each lesson
    cited by a number, which is one project's and means nothing in another (the first project's #346, condition 4)."""
    names = set(re.findall(r"^- \*\*(.+?)\*\*", open(os.path.join(os.path.dirname(PKG), "LESSONS.md"),
                                                       encoding="utf-8").read(), re.M))
    cited = [" ".join(n.split()) for n in re.findall(r"\*\*([^*a-z]+)\*\*", text)]
    return [n for n in cited if n not in names] + re.findall(r"\b[Ll]essons? \d+", text)


def test_each_shipped_skill_cites_lessons_by_a_name_lessons_md_has():
    for name in shipped():
        text = open(os.path.join(SKILLS, name, "SKILL.md"), encoding="utf-8").read()
        assert unnamed_lessons(text) == [], (name, unnamed_lessons(text))
    assert unnamed_lessons("**DON'T REINVENT THE\n  WHEEL**, **THE UNRUN CHECK**") == []
    for wrong in ("**NO SUCH LESSON**", "Lesson 60", "lesson 63", "Lessons 60"):   # A SIGNAL THAT CANNOT DISAGREE
        assert unnamed_lessons(wrong), wrong


def landing_only(text):
    """The review skill's R-ids that name `land.py` or a gate but are missing from its line of the rules whose parts
    naming land.py or its gate are skipped where a project does not land through it (mishmeret-architect's condition
    3, #27, narrowed by mishmeret-verifier's MEDIUM 1), and the ids that line names that are no rule of the skill or
    a rule naming neither."""
    rules = dict(re.findall(r"^- \(R(\d+)\)(.*?)(?=^- \(R|^## |\Z)", text, re.M | re.S))
    line = re.search(r"^Where the project does not land through `land\.py`, the parts of\s+(R\d+(?:,\s+R\d+)* and\s+"
                     r"R\d+) that\s+name it or its gate are skipped", text, re.M)
    listed = set(re.findall(r"R(\d+)", line.group(1))) if line else set()
    names = {n for n, rule in rules.items() if re.search(r"land\.py|\bgate\b", rule)}
    return sorted(names - listed) + sorted(listed - names)


def test_the_review_skill_names_each_rule_that_holds_only_with_land_py():
    text = open(os.path.join(SKILLS, "mishmeret-review", "SKILL.md"), encoding="utf-8").read()
    assert landing_only(text) == [], landing_only(text)
    line = ("Where the project does not land through `land.py`, the parts of R1 and R2 that name it or its gate are "
            "skipped.\n\n")
    assert landing_only(line + "- (R1) `land.py`\n- (R2) the gate\n- (R3) none\n") == []
    assert landing_only(line + "- (R1) `land.py`\n- (R2) the gate\n- (R3) the gate\n") == ["3"]   # left off the line
    assert landing_only(line + "- (R1) `land.py`\n") == ["2"]                              # a line naming no rule
    assert landing_only(line + "- (R1) `land.py`\n- (R2) x\n") == ["2"]                    # a listed rule naming neither


def test_the_push_skills_own_scan_finds_what_each_commit_publishes(tmp_path):
    """notes/PLAN-PUSH-SKILLS.md: the command as the skill writes it, on each way a name goes out with a push - a line
    one commit adds and the next takes out, which the net diff lacks, among them. A clean range has no hit, and a name
    inside a longer word is none."""
    text = open(os.path.join(SKILLS, "mishmeret-push-and-pin", "SKILL.md"), encoding="utf-8").read()
    (scan,) = re.findall(r"`(git log -p .*?)`", text, re.S)
    names = tmp_path / "names.txt"
    names.write_text("/Users/placeholder\nplaceholder\n", encoding="utf-8")
    top = tmp_path / "repo"
    top.mkdir()

    def git(*a, who="t", ok=True):
        return subprocess.run(["git", "-C", str(top), "-c", f"user.name={who}", "-c", "user.email=t@example.com", *a],
                              check=ok, capture_output=True, text=True).stdout.strip()

    def commit(data, path="a.md", message="c", who="t"):
        (top / path).write_bytes(data)
        git("add", "-A")
        git("commit", "-qm", message, who=who)

    git("init", "-q", "-b", "main")
    commit(b"x\n")
    base = git("rev-parse", "HEAD")
    git("update-ref", "refs/remotes/origin/main", base)
    line = b"see /Users/placeholder/x\n"

    def merged():
        commit(b"side\n", path="b.md")
        git("switch", "-qC", "other", base)
        commit(b"other\n", path="b.md")
        git("merge", "-q", "work", ok=False)              # both added b.md: the merge's own line settles it
        commit(line, path="b.md")

    shapes = {"added, then taken out": lambda: (commit(line), commit(b"y\n")),
              "an earlier message": lambda: (commit(b"y\n", message="see /Users/placeholder/x"), commit(b"z\n")),
              "a path": lambda: commit(b"y\n", path="placeholder"),
              "an author": lambda: commit(b"y\n", who="Placeholder"),
              "a folded path": lambda: commit(b"-Users-placeholder-work\n"),
              "not UTF-8": lambda: commit(b"\xe9 " + line),
              "a merge's own": merged, "clean": lambda: commit(b"y placeholders\n"),
              # a branch pushed once and deleted there since, which this clone still remembers
              "a stale ref": lambda: (commit(b"y\n", message="see /Users/placeholder/x"),
                                      git("update-ref", "refs/remotes/origin/old", "HEAD"), commit(b"z\n"))}
    for shape, make in shapes.items():
        git("switch", "-qC", "work", base)
        make()
        command = (scan.replace("<main>", "main").replace("<sha>", git("rev-parse", "HEAD"))
                   .replace("<the file>", str(names)))
        run = subprocess.run(["bash", "-c", command], cwd=top, capture_output=True, text=True, errors="replace",
                             env=dict(os.environ, LC_ALL="en_US.UTF-8"))     # here grep skips a line that is no UTF-8
        assert run.returncode == (shape == "clean") and not run.stderr, (shape, run.returncode, run.stdout, run.stderr)


def test_the_drift_check_sees_a_name_the_code_lacks():
    """A SIGNAL THAT CANNOT DISAGREE: the check fails on each kind of name that is not there."""
    for wrong in ("`land.py commit ROLE --no-such-option`", "`land.py fly ROLE`", "`board.py fly`",
                  "`agents.sh --no-such-mode`", "the config's `night.no_such_key`", "`no_such_script.py`"):
        assert misnamed(wrong), wrong
    assert misnamed("`land.py commit ROLE notes|code -F MESSAGE NAME...` and the config's `land.verifier`") == []


def test_a_skill_older_than_the_scripts_it_names_is_reported():
    """Reported, not failed (girsa-architect's Q3): a name that still exists may mean something else now. By git's
    dates; nothing to report where the tree has no git."""
    root = os.path.dirname(PKG)
    when = lambda path: subprocess.run(["git", "-C", root, "log", "-1", "--format=%ct", "--", path],
                                       capture_output=True, text=True).stdout.strip()
    for name in shipped():
        skill = os.path.join("mishmeret", "skills", name, "SKILL.md")
        text = open(os.path.join(root, skill), encoding="utf-8").read()
        scripts = sorted(set(re.findall(r"(?<![\w-])([a-z][\w-]*\.(?:py|sh|ts))\b", text)))
        if not when(skill):
            continue
        later = [s for s in scripts if os.path.exists(os.path.join(PKG, s))
                 and (when(os.path.join("mishmeret", s)) or "0") > when(skill)]
        if later:
            warnings.warn(f"re-read the shipped skill {name}: {', '.join(later)} changed after it")


def test_every_shipped_skill_names_the_config_parts_it_needs_and_is_linked_only_where_they_are(tmp_path, capsys):
    """notes/PLAN-SKILLS-REACH.md (mishmeret-architect's conditions 1-4): link_skills.NEEDS names each folder under
    mishmeret/skills/ and only those, each part one of config.PARTS (WRITE THE ENUMERATION DOWN); a guard-only config
    takes push-and-pin, review (notes/PLAN-REVIEW-SKILL.md) and mutations - a link to a skill whose
    parts it lacks is removed, said - while a link already right is
    not written again, a file or folder of the project's own is left, and a mishmeret-* link to a skill not shipped is
    removed; a fault is said on stderr and the start goes on (exit 0). Placeholder folders."""
    import link_skills
    assert sorted(link_skills.NEEDS) == sorted(n for n in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, n)))
    assert all(set(parts) <= set(config.PARTS) for parts in link_skills.NEEDS.values()), link_skills.NEEDS
    guard_only = {"repository": "x", "mishmeret_commit": "x", "project": "P", "roles": [{"name": "ex-operator"}],
                  "operator": "ex-operator", "guard": {}}
    assert link_skills.taken(guard_only) == ["mishmeret-push-and-pin", "mishmeret-review", "mishmeret-mutations"]
    assert link_skills.taken(config.load()) == list(link_skills.NEEDS)      # the placeholder project has every part
    skills = tmp_path / ".claude" / "skills"
    skills.mkdir(parents=True)
    (skills / "mishmeret-landing").symlink_to(os.path.join(SKILLS, "mishmeret-landing"))    # its part absent: removed
    (skills / "mishmeret-retired").symlink_to(tmp_path)                                      # not shipped: removed
    (skills / "mishmeret-sessions").mkdir()                                                  # the project's own: left
    (skills / "own-link").symlink_to(tmp_path)                                               # not mishmeret-*: left
    right = skills / "mishmeret-push-and-pin"
    right.symlink_to(os.path.join(SKILLS, "mishmeret-push-and-pin"))
    before = os.lstat(right).st_ino
    link_skills.link(str(tmp_path), guard_only)
    assert sorted(os.listdir(skills)) == ["mishmeret-mutations", "mishmeret-push-and-pin", "mishmeret-review",
                                          "mishmeret-sessions", "own-link"]
    assert os.lstat(right).st_ino == before, "a link already right is not written again"
    out = capsys.readouterr().out
    assert "mishmeret-landing needs parts this config lacks (landing) - its link removed" in out, out
    assert "mishmeret-retired is no longer shipped - its link removed" in out, out
    # ANOTHER RUN, BETWEEN THIS ONE'S LINK AND ITS MOVE (mishmeret-verifier's NOTE 1 on the plan): it leaves this run's
    # temporary link, and the move lands (with `mishmeret-*.tmp`, the other run removed it and the move failed)
    right.unlink()
    symlink, getpid = os.symlink, os.getpid

    def and_another_run(src, dst):
        symlink(src, dst)
        os.symlink, os.getpid = symlink, (lambda: 99999)                # another process: its own temporary name
        link_skills.link(str(tmp_path), guard_only)
        os.getpid = getpid
    os.symlink = and_another_run
    try:
        link_skills.link(str(tmp_path), guard_only)                                          # made when absent
    finally:
        os.symlink, os.getpid = symlink, getpid
    assert os.readlink(right) == os.path.join(SKILLS, "mishmeret-push-and-pin")
    assert sorted(os.listdir(skills)) == ["mishmeret-mutations", "mishmeret-push-and-pin", "mishmeret-review",
                                          "mishmeret-sessions", "own-link"], os.listdir(skills)
    r = subprocess.run(["python3", os.path.join(PKG, "link_skills.py"), str(tmp_path)], capture_output=True, text=True,
                       env=dict(os.environ, MISHMERET_CONFIG=str(tmp_path / "no-such-config.json")))
    assert r.returncode == 0 and "skills: not linked - ConfigError" in r.stderr and r.stdout == "", (r.stderr, r.stdout)


def test_the_linker_makes_no_folder_of_an_option_or_of_a_name_that_is_not_there(tmp_path):
    """Girsa's report (#2974): `link_skills.py --help` made a folder named `--help`, with the links in it."""
    for word, out, err in (("--help", "python3 link_skills.py [FOLDER]", ""), ("-h", "--pi", ""), ("--Pi", "--pi", ""),
                           ("no-such-tree", "", "skills: not linked - FileNotFoundError")):
        r = subprocess.run(["python3", os.path.join(PKG, "link_skills.py"), word], capture_output=True, text=True,
                           cwd=tmp_path)
        assert r.returncode == 0 and out in r.stdout and err in r.stderr and os.listdir(tmp_path) == [], (word, r)


def test_the_pins_brief_core_is_linked_into_each_tree_and_a_pin_without_one_links_nothing(tmp_path, monkeypatch,
                                                                                          capsys):
    """notes/PLAN-BRIEF-CORE.md item 1: every `.md` of the pin's mishmeret/briefs/ and its LESSONS.md linked into
    .claude/briefs/ - only where the pin ships core.md; a project's own file left and said; a link the pin no longer
    ships removed and said, a pin move re-pointing the rest; another run's `.tmp` left; a pin with no core silent and
    making no folder. Scratch pins, no shipped core (step 2's)."""
    import link_skills
    top = tmp_path / "tree"
    top.mkdir()
    into = top / ".claude" / "briefs"

    def pin(name, files):
        (tmp_path / name / "mishmeret" / "briefs").mkdir(parents=True)
        for f in files:
            (tmp_path / name / "mishmeret" / "briefs" / f).write_text(f"# {f} of {name}\n")
        (tmp_path / name / "LESSONS.md").write_text("# lessons\n")
        monkeypatch.setattr(link_skills, "BRIEFS", str(tmp_path / name / "mishmeret" / "briefs"))
        monkeypatch.setattr(link_skills, "LESSONS", str(tmp_path / name / "LESSONS.md"))
        return tmp_path / name
    pin("old", ["builder.md"])                                     # no core: nothing linked, nothing said
    link_skills.link_briefs(str(top))
    assert not into.exists() and capsys.readouterr().out == ""
    a = pin("a", ["core.md", "operator.md", "builder.md"])
    link_skills.link_briefs(str(top))
    assert sorted(os.listdir(into)) == ["LESSONS.md", "builder.md", "core.md", "operator.md"]
    assert os.readlink(into / "core.md") == str(a / "mishmeret" / "briefs" / "core.md")
    assert os.readlink(into / "LESSONS.md") == str(a / "LESSONS.md")
    (into / "operator.md").unlink()
    (into / "operator.md").write_text("the project's own\n")
    os.symlink("/nowhere", into / ".core.md.1.tmp")                # another run's, mid-move
    capsys.readouterr()
    b = pin("b", ["core.md", "operator.md"])                       # the pin moved: builder.md no longer shipped
    link_skills.link_briefs(str(top))
    out = capsys.readouterr().out
    assert "builder.md is not shipped at this pin - its link removed" in out and "operator.md not linked" in out, out
    assert os.readlink(into / "core.md") == str(b / "mishmeret" / "briefs" / "core.md")
    assert (into / "operator.md").read_text() == "the project's own\n" and os.path.islink(into / ".core.md.1.tmp")
    pin("c", [])                                                   # back to a pin with no core: the links go, said
    link_skills.link_briefs(str(top))
    assert sorted(os.listdir(into)) == [".core.md.1.tmp", "operator.md"], os.listdir(into)
    assert "core.md is not shipped" in capsys.readouterr().out


def test_the_core_reaches_a_project_only_with_its_four_parts_at_every_reader(tmp_path, monkeypatch, capsys):
    """notes/PLAN-CORE-GATE.md (mishmeret-architect's conditions 1-3; mishmeret-verifier's MEDIUM 1, #1533, and LOW 1,
    NOTE 2, #1547): with the board, landing, sessions and start_reads parts each reader finds the shared core - the
    linker links it, core_parts gives it, board_hook.py --core run by its entry hands it back, the report faults a brief
    not naming it, setup writes a template and the --core entry. With each part left out in turn: no link (the earlier
    one removed, the part named), no parts, the hook's one line, no fault, no template and no --core entry. A scratch
    pin: a copy of this tree's mishmeret/ with a placeholder core."""
    import importlib.util
    import json
    import shutil
    import sys
    import types
    import link_skills
    import start_reading_report as sr
    from conftest import project_config
    pin = tmp_path / "pin" / "mishmeret"
    shutil.copytree(PKG, pin, ignore=shutil.ignore_patterns("__pycache__", "skills"))
    (pin / "briefs").mkdir(exist_ok=True)
    (pin / "briefs" / "core.md").write_text("# The core\n\nA core rule: run board.py inbox.\n", encoding="utf-8")
    (pin / "briefs" / "operator.md").write_text("An operator's rule.\n", encoding="utf-8")
    (tmp_path / "pin" / "LESSONS.md").write_text("# lessons\n", encoding="utf-8")
    monkeypatch.setattr(link_skills, "BRIEFS", str(pin / "briefs"))
    monkeypatch.setattr(link_skills, "LESSONS", str(tmp_path / "pin" / "LESSONS.md"))
    monkeypatch.setattr(sr, "CORE_DIR", str(pin / "briefs"))
    proj = tmp_path / "proj"
    # read at its import, which another file's test may have made under another project's config (#2782, the LOW)
    monkeypatch.setattr(sr, "BRIEFS", project_config(proj)["start_reads"]["briefs"])
    (proj / ".claude" / "roles").mkdir(parents=True)
    (proj / ".claude" / "roles" / "ex-operator.md").write_text("START READS: .gitignore\n", encoding="utf-8")
    (proj / ".claude" / "roles" / "ex-verifier.md").write_text("START READS: .claude/briefs/core.md\n",
                                                               encoding="utf-8")
    (proj / ".gitignore").write_text(".claude/briefs/\n", encoding="utf-8")
    spec = importlib.util.spec_from_file_location("setup_project", os.path.join(PKG, "setup_project.py"))
    sp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sp)
    # setup asks git whether the pin's board_hook.py knows --core: a stand-in says it does (no repository needed)
    monkeypatch.setattr(sp, "subprocess", types.SimpleNamespace(run=lambda *a, **k: types.SimpleNamespace(
        stdout='"--core"', returncode=0)))
    into = proj / ".claude" / "briefs"
    for out in [None] + list(config.CORE_PARTS):
        cfg = project_config(proj)
        for field in config.PARTS[out] + (("claude_projects",) if out == "sessions" else ()) if out else ():
            cfg.pop(field, None)                        # claude_projects: transcripts' old name, read as it
        path = tmp_path / f"config-{out}.json"
        path.write_text(json.dumps(cfg), encoding="utf-8")
        monkeypatch.setenv("MISHMERET_CONFIG", str(path))
        capsys.readouterr()
        # the linker, each case from a tree an earlier start linked
        if out and not (into / "core.md").is_symlink():
            os.symlink(pin / "briefs" / "core.md", into / "core.md")
        link_skills.link_briefs(str(proj), config.load())
        said = capsys.readouterr().out
        assert (into / "core.md").is_symlink() == (out is None), (out, said)
        assert out is None or f"briefs: core.md needs parts this config lacks ({out}) - its link removed" in said, said
        # core_parts itself (NOTE 2), and core_back in this process
        assert bool(config.core_parts("ex-operator", str(pin / "briefs"))[0]) == (out is None), (out, "core_parts")
        line = f"No shared core for this project: its config lacks the {out} part the core needs"
        if out != "start_reads":                 # the report reads start_reads at import: the hook's branch says it
            assert sr.core_back("ex-operator").startswith(line) == (out is not None), (out, "core_back")
        # the hook, by its entry, as Claude Code runs it at a compaction
        event = {"hook_event_name": "SessionStart", "session_id": "s", "source": "compact", "agent_type": "ex-operator"}
        run = subprocess.run([sys.executable, str(pin / "board_hook.py"), "--core"], cwd=str(proj), text=True,
                             capture_output=True, input=json.dumps(event),
                             env={k: v for k, v in dict(os.environ, MISHMERET_CONFIG=str(path)).items()
                                  if k not in ("MISHMERET_AS", "CLAUDE_PROJECT_DIR")})
        back = json.loads(run.stdout)["hookSpecificOutput"]["additionalContext"]
        assert ("A core rule: run board.py inbox." in back) == (out is None), (out, back)
        assert back.startswith(line) == (out is not None), (out, back)
        # the report: a brief naming no core is a fault only where the project has the core
        if out not in ("start_reads", "sessions"):          # it needs both (BRIEFS at import; its ConfigError)
            lines, faults = sr.report(str(proj), home=str(tmp_path / "home"))
            fault = "ex-operator: its START READS line does not name the shared core, .claude/briefs/core.md"
            assert (fault in faults) == (out is None), (out, faults)
            # a brief naming the core names no file where no start links one (the verifier's LOW 1 on the gate)
            unlinked = "ex-verifier: .claude/briefs/core.md names no file"
            assert (unlinked in faults) == (out is not None), (out, "unlinked", faults)
            assert out is None or f"(the shared core: this config lacks the parts it needs ({out})" in lines[0], lines
        # setup's brief parts: a template where the project has none, and the --core entry
        made = sp.brief_parts(str(proj), "Example", cfg, {".claude/settings.json": "{}\n"}, lambda pinned, rel: True)
        said = capsys.readouterr().out
        if out == "start_reads":
            assert made == {} and "the config has no start_reads part" in said, said
            continue
        entries = [h["command"].split()[-1] for e in json.loads(made[".claude/settings.json"])["hooks"]["SessionStart"]
                   for h in e["hooks"]]
        assert ("--core" in entries, ".claude/roles/ex-builder.md" in made) == (out is None, out is None), (out, made)
        assert "--brief" in entries, entries
        assert out is None or f"the config lacks the parts the shared core needs ({out})" in said, said
