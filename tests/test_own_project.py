"""Mishmeret's own project files (`.claude/`, notes/PLAN-OWN-CLAUDE.md): its config loads through the library's reader,
and its lane check (`.claude/lane_check.py`) on a placeholder repository. An address or home folder a test needs is
built at run time, so no line here carries one for the check to find."""
import json
import os
import shutil
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "mishmeret"))
import config  # noqa: E402


def test_the_projects_own_config_loads(monkeypatch):
    monkeypatch.setenv("MISHMERET_CONFIG", os.path.join(ROOT, ".claude", "mishmeret.json"))
    config._LOADED.clear()
    try:
        cfg = config.load()
    finally:
        config._LOADED.clear()
    assert cfg["operator"] == "mishmeret-operator" and cfg["land"]["lane_check"] == ".claude/lane_check.py"
    assert os.path.isfile(os.path.join(ROOT, cfg["land"]["lane_check"]))
    # our own repository closed to us would land, and then every landing would be refused, its mend too
    # (notes/PLAN-FOREIGN-LOCAL.md, item 8); by name, since the gate runs in a clone
    assert cfg["guard"]["trees"] and not set(cfg["guard"].get("foreign", [])) & set(cfg["guard"]["trees"])


def test_the_list_of_closed_repositories_that_stays_here_is_never_committed():
    """notes/PLAN-FOREIGN-LOCAL.md, item 7: git ignores the file, whose names must not be published."""
    said = subprocess.run(["git", "-C", ROOT, "check-ignore", "-v", ".claude/mishmeret.local.json"], text=True,
                          capture_output=True)
    assert said.returncode == 0 and said.stdout.startswith(".gitignore:"), said


def test_each_of_the_projects_roles_starts_on_its_own_brief_state_and_log(monkeypatch):
    """notes/PLAN-RELATIONSHIPS.md step 3: Mishmeret's own operator, verifier and architect beside its builder - each
    role of its config has a pane and a corner, an agent file whose first prompt reads its brief, a brief whose start
    reads name its state file, and the state and log files themselves; the start reads' logs exist; each worktree the
    config names is its role's alone; the main clone and its pins stay the operator's."""
    monkeypatch.setenv("MISHMERET_CONFIG", os.path.join(ROOT, ".claude", "mishmeret.json"))
    config._LOADED.clear()
    try:
        cfg = config.load()
    finally:
        config._LOADED.clear()
    names = [r["name"] for r in cfg["roles"]]
    assert names == ["mishmeret-builder", "mishmeret-operator", "mishmeret-verifier", "mishmeret-architect"], names
    assert all(r["tmux"] and r["corner"] for r in cfg["roles"])
    assert sorted(cfg["page_order"]) == sorted(r["short"] for r in cfg["roles"])
    for role in names:
        agent = open(os.path.join(ROOT, ".claude", "agents", role + ".md"), encoding="utf-8").read()
        brief = f"notes/BRIEF-{role}.md"
        assert f"name: {role}\n" in agent and f"initialPrompt: \"Read `{brief}` in full" in agent, role
        text = open(os.path.join(ROOT, brief), encoding="utf-8").read()
        kinds = "".join(f", .claude/briefs/{k}.md" for k in config.kinds(role, cfg))
        assert f"START READS: notes/STATE-{role}.md, README.md, .claude/briefs/core.md{kinds}, " \
               ".claude/briefs/LESSONS.md\n" in text, role
        assert os.path.isfile(os.path.join(ROOT, "notes", f"STATE-{role}.md")), role
        assert len(open(os.path.join(ROOT, "notes", f"STATE-{role}.md"), encoding="utf-8").read().encode()) <= \
            cfg["sizes"]["state_limit"], role
    for log in cfg["start_reads"]["logs"]:
        assert os.path.isfile(os.path.join(ROOT, log)), log
    worktrees = [w for r in cfg["roles"] for w in r.get("worktrees", [])]
    assert len(worktrees) == len(set(worktrees)) == 3 and "~/work/mishmeret" not in worktrees, worktrees


def test_the_projects_own_briefs_name_the_shipped_core_and_copy_none_of_it(monkeypatch):
    """The brief core's step 2 (notes/design/brief-core-plan-2026-12-18.md, design item 6; #1395 REQUEST 3):
    start_reading_report's check on Mishmeret's four briefs, against the core this tree ships (no links in the gate's
    copy, so its own mishmeret/briefs/): each START READS line names the core and its own kinds' sections, none
    another's, and no brief shares a run of 8 words with the core or a kind's section."""
    monkeypatch.setenv("MISHMERET_CONFIG", os.path.join(ROOT, ".claude", "mishmeret.json"))
    import start_reading_report as srr
    config._LOADED.clear()
    try:
        reads = config.load()["start_reads"]         # read at srr's import, maybe under another test's config
        monkeypatch.setattr(srr, "BRIEFS", reads["briefs"])
        monkeypatch.setattr(srr, "LOGS", tuple(reads["logs"]))
        lines, faults = srr.report(repo=ROOT, pin_core=True)
    finally:
        config._LOADED.clear()
    assert faults == [], faults
    assert sum(1 for line in lines if line.startswith("BRIEF-mishmeret-")) == 4, lines


def test_the_projects_own_compaction_hands_back_the_brief_and_the_core():
    """Our SessionStart entries (mishmeret-verifier's LOW 1 on the own pin move): the plain board_hook entry, which
    hands back the brief, and the --core entry on compact, which hands back the core and the role's kind section -
    without it a compacted role gets its cut brief alone."""
    hook = 'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/board_hook.py"'
    entries = json.load(open(os.path.join(ROOT, ".claude", "settings.json"), encoding="utf-8"))["hooks"]["SessionStart"]
    got = [(e.get("matcher"), [h["command"] for h in e["hooks"]]) for e in entries]
    assert got == [(None, [hook]), ("compact", [hook + " --core"])], got


def test_the_projects_own_guard_fails_closed():
    """M2-2 (notes/PLAN-M2-2-FAIL-CLOSED.md, "After the landing" 1): our role_guard entry carries "onFailure": "block"
    in its command's own entry - beside "matcher" it does nothing - so a guard that cannot answer blocks the call."""
    entries = json.load(open(os.path.join(ROOT, ".claude", "settings.json"), encoding="utf-8"))["hooks"]["PreToolUse"]
    guard = [(e, h) for e in entries for h in e["hooks"] if h["command"].endswith('/.claude/hooks/role_guard.py"')]
    assert len(guard) == 1, guard
    entry, hook = guard[0]
    assert hook.get("onFailure") == "block" and "onFailure" not in entry, guard


def finish_missing(root):
    """What Mishmeret's own finish lacks under `root` (notes/PLAN-OWN-FINISH.md: the first project's four parts), one
    name each: the Stop hook's shim; its Stop entry; each finish command's file holding its closing sentence
    (role_usage.CLOSING) - /finish and /finish-and-exit, and whatever the config's finish keys name, by their kind."""
    import role_usage
    claude = os.path.join(root, ".claude")
    read = lambda *p: open(os.path.join(claude, *p), encoding="utf-8").read() if os.path.isfile(os.path.join(claude, *p)) else ""
    out = [] if '"finish_hook", "reports")' in read("hooks", "finish_hook.py") else ["the shim"]
    stop = json.loads(read("settings.json")).get("hooks", {}).get("Stop", [])
    if not any("/.claude/hooks/finish_hook.py" in h.get("command", "") for e in stop for h in e.get("hooks", ())):
        out.append("the Stop entry")
    sentence = {kind: s for s, kind in role_usage.CLOSING.items()}
    # (command, kind) pairs, each checked: two keys naming one file are two checks (girsa-operator's finding at the pin
    # bump - keyed by the command, finish_exit_command's pair overwrote finish_command's, and the mismatch passed)
    night = json.loads(read("mishmeret.json")).get("night", {})
    wanted = {("/finish", "again"), ("/finish-and-exit", "exit")} | {
        (night[key], kind) for key, kind in (("finish_command", "again"), ("finish_exit_command", "exit")) if night.get(key)}
    out += [f"{c}'s file with its sentence" for c, kind in sorted(wanted)
            if sentence[kind] not in read("commands", c.lstrip("/") + ".md")]
    return out


def test_the_projects_own_finish_has_the_first_projects_four_parts(tmp_path):
    """notes/PLAN-OWN-FINISH.md (mishmeret-verifier's NOTE at its first start: the watch could start a Mishmeret role
    and finish none): the shim, the Stop entry, both command files with their sentences, and each finish key the
    config names joined to its file - on the project's own `.claude/`, then each part broken on a copy, the copy's config
    as it is and with both finish keys set, as the pin bump sets them (girsa-operator's finding: only there did two
    keys name one file)."""
    assert finish_missing(ROOT) == []
    keys = {"finish_command": "/finish", "finish_exit_command": "/finish-and-exit"}

    def broken(name, change, with_keys):
        copy = tmp_path / f"{with_keys}-{name}".replace("/", "").replace(" ", "-").replace("'", "")
        shutil.copytree(os.path.join(ROOT, ".claude"), copy / ".claude", ignore=shutil.ignore_patterns("__pycache__"))
        if with_keys:
            edit_json(copy / ".claude" / "mishmeret.json", lambda d: d["night"].update(keys))
        change(copy / ".claude")
        return finish_missing(str(copy))

    def edit_json(path, change):
        data = json.loads(path.read_text(encoding="utf-8"))
        change(data)
        path.write_text(json.dumps(data), encoding="utf-8")

    cases = [("the shim", lambda c: (c / "hooks" / "finish_hook.py").unlink()),
             ("the Stop entry", lambda c: edit_json(c / "settings.json", lambda d: d["hooks"].pop("Stop"))),
             ("/finish's file with its sentence", lambda c: (c / "commands" / "finish.md").unlink()),
             ("/finish-and-exit's file with its sentence",
              lambda c: (c / "commands" / "finish-and-exit.md").write_text("Finish.\n", encoding="utf-8")),
             ("/done-and-out's file with its sentence",      # a key naming a command with no file
              lambda c: edit_json(c / "mishmeret.json", lambda d: d["night"].update(finish_exit_command="/done-and-out"))),
             ("/finish-and-exit's file with its sentence",   # a key naming the other kind's file
              lambda c: edit_json(c / "mishmeret.json", lambda d: d["night"].update(finish_command="/finish-and-exit")))]
    for with_keys in (False, True):
        assert broken("whole", lambda c: None, with_keys) == [], with_keys
        for i, (name, change) in enumerate(cases):
            assert broken(f"{i}-{name}", change, with_keys) == [name], (name, with_keys)


def test_the_roots_scripts_run_the_pinned_trees_through_the_shim(tmp_path):
    """notes/PLAN-RELATIONSHIPS.md step 3 (girsa-verifier's NOTE 2 on step 2: the watch runs `<root>/agents.sh
    --watch`): the root's agents.sh and agents-morning.sh exec `.claude/mishmeret_shim.py --sh NAME OLD ARGS...`, which
    runs the tree's script of that name with the arguments, this project's config set by the shim - here a placeholder
    tree named by MISHMERET_TREE, as a command may; without --sh, its usage and 2."""
    for name in ("agents.sh", "agents-morning.sh"):
        text = open(os.path.join(ROOT, name), encoding="utf-8").read()
        assert f'.claude/mishmeret_shim.py" --sh {name} {name} "$@"' in text, name
    (tmp_path / "mishmeret").mkdir()
    (tmp_path / "mishmeret" / "agents.sh").write_text('echo "ran $* with $MISHMERET_CONFIG as $MISHMERET_AS"\n',
                                                       encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith("MISHMERET_")}
    run = subprocess.run(["bash", os.path.join(ROOT, "agents.sh"), "--watch", "x"], capture_output=True, text=True,
                         env=dict(env, MISHMERET_TREE=str(tmp_path)))
    assert run.returncode == 0 and run.stdout.strip() == \
        f"ran --watch x with {os.path.join(ROOT, '.claude', 'mishmeret.json')} as agents.sh", (run.stdout, run.stderr)
    usage = subprocess.run([sys.executable, os.path.join(ROOT, ".claude", "mishmeret_shim.py")], capture_output=True,
                           text=True, env=env)
    assert usage.returncode == 2 and "usage: mishmeret_shim.py --sh NAME OLD" in usage.stderr


def test_the_lanes_give_each_role_its_own_files(staged):
    """notes/PLAN-RELATIONSHIPS.md step 3: the operator the whole tree, `.claude/` too; the verifier its reviews, the
    architect its answers and notebook, each its own state and log, and nothing else."""
    stage, check, _ = staged
    stage(".claude/settings.json")
    assert check("mishmeret-operator")[0] == 0
    for role in ("mishmeret-verifier", "mishmeret-architect"):
        rc, out = check(role)
        assert rc == 1 and ".claude/settings.json" in out, (role, "not .claude/")
    subprocess.run(["git", "-C", str(staged[2]), "rm", "-q", "--cached", ".claude/settings.json"], check=True)
    for role, mine, own in (("mishmeret-verifier", "notes/reviews/a-piece.md", "notes/STATE-mishmeret-verifier.md"),
                            ("mishmeret-architect", "notes/design/a-piece.md", "notes/LOG-mishmeret-architect.md")):
        stage(mine)
        stage(own)
        assert check(role)[0] == 0, role
        stage("mishmeret/board.py")
        assert check(role)[0] == 1, (role, "no code")
        subprocess.run(["git", "-C", str(staged[2]), "rm", "-q", "--cached", "mishmeret/board.py", mine, own], check=True)


@pytest.fixture
def staged(tmp_path):
    """A placeholder repository with this project's lane check and table; returns (stage(path, text), check(*args))."""
    os.makedirs(tmp_path / ".claude")
    for f in ("lane_check.py", "lanes.txt"):
        shutil.copy(os.path.join(ROOT, ".claude", f), tmp_path / ".claude" / f)
    os.makedirs(tmp_path / "mishmeret")             # the live-value check reads the committing tree's pattern
    for f in ("size_report.py", "config.py"):
        shutil.copy(os.path.join(ROOT, "mishmeret", f), tmp_path / "mishmeret" / f)
    git = lambda *a: subprocess.run(["git", "-C", str(tmp_path), *a], check=True, capture_output=True)
    git("init", "-q", "-b", "main")

    def stage(path, text="x\n"):
        os.makedirs(os.path.dirname(tmp_path / path), exist_ok=True)
        (tmp_path / path).write_text(text, encoding="utf-8")
        git("add", "--", path)

    def check(*args, tests=""):         # `tests`: the reviewer's words for the tests, as land.py gives them; None, unset
        run = subprocess.run([sys.executable, ".claude/lane_check.py", *args], cwd=tmp_path, capture_output=True,
                             text=True, env=dict(os.environ, **({} if tests is None else
                                                                {"MISHMERET_BECAUSE_TESTS": tests})))
        return run.returncode, run.stdout + run.stderr
    return stage, check, tmp_path


def test_the_lane_check_keeps_claude_from_the_builder_and_takes_the_reviewers_words(staged):
    stage, check, _ = staged
    stage("mishmeret/x.py")
    stage("notes/a.md")
    assert check("mishmeret-builder")[0] == 0
    assert check("mishmeret-builder", "--doc-only")[0] == 1, "x.py is not a document"
    assert check("nobody")[0] == 1, "a role with no row may commit nothing"
    stage(".claude/settings.json")
    rc, out = check("mishmeret-builder")
    assert rc == 1 and "OUTSIDE THE LANE: .claude/settings.json" in out
    rc, out = check("mishmeret-builder", "--because", "A - yes")
    assert rc == 0 and "ON THE REVIEWER'S WORD (A - yes): .claude/settings.json" in out
    for refused in (("--range",), ("--plan",), ("--because",), ()):      # an option with no value
        assert check(*(("mishmeret-builder",) if refused else ()) + refused)[0] == 2, refused
    subprocess.run(["git", "-C", str(staged[2]), "rm", "-q", "--cached", ".claude/settings.json"], check=True)
    # the procedure that checks the builder is not its own (the test methodology audit, item 7), nor the brief core
    # that binds it (the brief-core plan's A, #1318)
    for path in ("notes/BRIEF-mishmeret-verifier.md", "mishmeret/skills/mishmeret-review/SKILL.md",
                 "mishmeret/briefs/core.md"):
        stage(path)
        rc, out = check("mishmeret-builder")
        assert rc == 1 and f"OUTSIDE THE LANE: {path}" in out, out
        assert check("mishmeret-operator")[0] == 0, path
        subprocess.run(["git", "-C", str(staged[2]), "rm", "-q", "--cached", path], check=True)
    stage("notes/BRIEF-mishmeret-builder.md")                         # its own brief stays its own
    assert check("mishmeret-builder")[0] == 0


def test_the_lane_check_reads_a_landings_range_and_its_plans_case(staged):
    """notes/PLAN-LANE-RANGE.md: land.py's landing runs the lane check on its range (`--range`) and, for the builder's
    code, its plan (`--plan`) - both refused here before, so no role here could land (the log's M32, 16:27). A range
    is read as the staged paths are - its lanes, `--doc-only`, `--because`, the scan of its added lines - and nothing
    staged counts; the plan's first section must be `## The case`."""
    stage, check, top = staged
    git = lambda *a: subprocess.run(["git", "-C", str(top), "-c", "user.name=t", "-c", "user.email=t@example.com", *a],
                                    check=True, capture_output=True, text=True).stdout.strip()
    commit = lambda: git("commit", "-qm", "c")
    git("commit", "-qm", "base", "--allow-empty")
    base = git("rev-parse", "HEAD")
    stage("notes/reviews/r.md")
    commit()
    one = f"{base}..{git('rev-parse', 'HEAD')}"
    stage(".claude/settings.json")                        # staged, not in the range: not read
    rc, out = check("mishmeret-verifier", "--doc-only", "--range", one)
    assert rc == 0 and "1 path in" in out and "settings" not in out, out
    commit()
    rc, out = check("mishmeret-verifier", "--doc-only", "--range", f"{base}..HEAD")
    assert rc == 1 and "OUTSIDE THE LANE: .claude/settings.json" in out and "NOT A DOCUMENT" in out, out
    rc, out = check("mishmeret-builder", "--range", f"{base}..HEAD", "--because", "A - yes")
    assert rc == 0 and "ON THE REVIEWER'S WORD (A - yes): .claude/settings.json" in out, out
    stage("notes/home.md", f"see {os.path.expanduser('~')}/x\n")
    commit()
    rc, out = check("mishmeret-builder", "--range", "HEAD^..HEAD")
    assert rc == 1 and "notes/home.md: 1 added line carries" in out, out
    for first, want in (("## The case\n\nx\n\n## Files\n", 0), ("## Files\n\n## The case\n", 1), ("no section\n", 1)):
        (top / "plan.md").write_text("# P\n\n" + first, encoding="utf-8")
        rc, out = check("mishmeret-builder", "--range", one, "--plan", "plan.md")
        assert rc == want and (want == 0 or "not `## The case`" in out), (first, out)
    rc, out = check("mishmeret-builder", "--range", one, "--plan", "no-such.md")    # mishmeret-verifier's NIT 1
    assert rc == 1 and "THE PLAN no-such.md: cannot be read" in out and "Traceback" not in out, out


def test_a_live_value_on_an_added_state_line_is_refused_with_its_line(staged):
    """Rule reach 2 (notes/PLAN-LIVE-FACTS.md; the verifier's LOW 2, #1425): the lane check calls the committing tree's
    size_report.live_values on each added line of a state file (the placeholder config's docs/STATE-ex-*.md) - on
    every commit, notes included, since a notes commit runs no test. Refused: a pin, a head or a pid stated as now,
    named by file and line with the advice. Passed: a history form, a port, and the same value in another file. A
    pattern that cannot load fails the check, never passes it."""
    stage, check, root = staged
    rm = lambda *p: subprocess.run(["git", "-C", str(root), "rm", "-q", "--cached", *p], check=True)
    stage("docs/STATE-ex-builder.md", "# state\n- since the pin 5f8c0e4; port 8490\n")
    subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm",
                    "c"], check=True)
    stage("docs/STATE-ex-builder.md", "# state\n- since the pin 5f8c0e4; port 8490\n- Girsa pins 5f8c0e4 now\n")
    rc, out = check("mishmeret-builder")        # the line counted from its hunk's start in a file already there
    assert rc == 1 and "LIVE VALUE in docs/STATE-ex-builder.md, line 3: pins 5f8c0e4 - the value goes" in out, out
    assert "in the log" in out and "board.py facts" in out and "line 2" not in out, out
    rm("docs/STATE-ex-builder.md")
    stage("docs/STATE-ex-operator.md", "- the server (pid 21466) stopped on its word; LANDED 18f5bcd, pinned\n")
    stage("notes/LOG-ex.md", "- Girsa pins 5f8c0e4 (read 12-18 19:15)\n")
    assert check("mishmeret-operator")[0] == 0, "history, and a value in a log, pass"
    stage("docs/STATE-ex-operator.md", "- the server (pid 21466) stopped\n- origin main 499cb0d\n")
    rc, out = check("mishmeret-operator", "--doc-only")
    assert rc == 1 and "LIVE VALUE in docs/STATE-ex-operator.md, line 2: origin main 499cb0d" in out, out
    rm("docs/STATE-ex-operator.md", "notes/LOG-ex.md")
    (root / "mishmeret" / "size_report.py").write_text("raise ImportError('placeholder')\n", encoding="utf-8")
    rc, out = check("mishmeret-builder")
    assert rc == 1 and "THE LIVE-VALUE CHECK did not load mishmeret/size_report.py: ImportError" in out, out


def test_every_commit_is_scanned_for_an_address_a_roster_name_and_the_home_folder(staged):
    stage, check, root = staged
    stage("notes/ok.md", "write to someone" + "@" + "example.org\n")
    rc, out = check("mishmeret-builder")
    assert rc == 0 and "no name was checked" in out, out
    login = os.path.basename(os.path.expanduser("~"))
    for i, line in enumerate(("mail pp" + "@" + "mail.co\n", "kept in " + os.path.expanduser("~") + "/x\n",
                              "a folder -Users-" + login + "-work-x\n")):     # the login folded into one word
        stage(f"notes/bad{i}.md", line)
        rc, out = check("mishmeret-builder")
        assert rc == 1 and f"notes/bad{i}.md: 1 added line carries" in out and line.strip() not in out, out
        subprocess.run(["git", "-C", str(root), "rm", "-q", "--cached", f"notes/bad{i}.md"], check=True)
    # AN ADDED LINE THAT BEGINS "++ " reads "+++ ..." in the diff, as a file's header (notes/PLAN-KNOWN-GAPS.md, item 9):
    # it went unscanned, and the file's next line was filed under a "path" cut from it - its text in the report
    address = "pp" + "@" + "mail.co"
    stage("notes/plus.md", f"++ mail {address}\nmail {address}\n")
    rc, out = check("mishmeret-builder")
    assert rc == 1 and "notes/plus.md: 2 added lines carry" in out and address not in out, out
    subprocess.run(["git", "-C", str(root), "rm", "-q", "--cached", "notes/plus.md"], check=True)
    (root / ".claude" / "roster.local.json").write_text(json.dumps(
        {"reviewers": {"r1": {"display": "Placeholder Q Person", "email": "pp" + "@" + "mail.co"}}}), encoding="utf-8")
    stage("notes/named.md", "as PlaceholderQPerson said\n")     # joined, no word alone: the joined pattern's case
    rc, out = check("mishmeret-builder")
    assert rc == 1 and "notes/named.md: 1 added line" in out and "no name was checked" not in out, out
    subprocess.run(["git", "-C", str(root), "rm", "-q", "--cached", "notes/named.md"], check=True)
    # EACH NAME ALONE, a whole word (V134, Board #291: a surname alone passed); inside a longer word it is not a name
    for i, line in enumerate(("as Person said\n", "ask placeholder\n")):
        stage(f"notes/alone{i}.md", line)
        rc, out = check("mishmeret-builder")
        assert rc == 1 and f"notes/alone{i}.md: 1 added line carries" in out, out
        subprocess.run(["git", "-C", str(root), "rm", "-q", "--cached", f"notes/alone{i}.md"], check=True)
    # an initial is not matched alone (V139 NOTE 1): it would refuse "grep -q x"
    stage("notes/word.md", "a personal note, placeholders, grep -q x\n")
    rc, out = check("mishmeret-builder")
    assert rc == 0, out


def test_a_skip_a_narrowed_collection_or_a_test_fewer_needs_the_reviewers_words(staged):
    """The test methodology audit (2026-12-13), section 2: the gate reads pytest's exit status alone, so a conftest that
    skips every test, a pytest option that deselects, or a deleted test passed it. The lane check refuses each - in a test
    file or a pytest config file - unless the reviewer's words come with it; a test renamed or moved is not fewer."""
    stage, check, top = staged
    git = lambda *a: subprocess.run(["git", "-C", str(top), "-c", "user.name=t", "-c", "user.email=t@example.com", *a],
                                    check=True, capture_output=True, text=True).stdout.strip()
    stage("tests/test_a.py", "def test_one():\n    assert 1\n\n\ndef test_two():\n    assert 2\n")
    stage("tests/conftest.py", "import pytest\n")
    assert check("mishmeret-builder")[0] == 0
    git("commit", "-qm", "base")
    p = "pytest"     # in pieces: whole, these lines would be skips to the check itself (and "\n@" an address)
    for i, (path, text) in enumerate((
            ("tests/conftest.py", f"import {p}\ndef {p}_collection_" + "modifyitems(items):\n    pass\n"),
            ("tests/test_a.py", f"import {p}\n" + "@" + p + ".mark." + "skip\ndef test_one():\n    assert 1\n\n\n"
                                "def test_two():\n    assert 2\n"),
            ("tests/test_b.py", f"import {p}\n{p}." + "skip('x', allow_module_level=True)\n"),
            ("tests/test_c.py", f"import {p}\n" + "@" + p + ".mark." + "xfail\ndef test_c():\n    assert 0\n"),
            ("pytest.ini", "[" + p + "]\n" + "add" + "opts = -k 'not two'\n"),
            ("pyproject.toml", "[tool." + p + ".ini_options]\n"),
            # V152 LOW 1: each passed the gate over a failing test, and this check
            ("tests/conftest.py", "import os\nos." + "_exit(0)\n"),
            ("tests/test_e.py", "import sys\nsys." + "exit()\n"),
            ("tests/test_f.py", "import unittest\nraise unittest.Skip" + "Test('x')\n"),
            ("tests/test_g.py", f"from {p} import mark\n" + "@" + "mark." + "skip\ndef test_g():\n    assert 0\n"),
            ("tests/test_h.py", "from " + p + " import skip\nskip('x', allow_module_level=True)\n"),
            # any hook or plugin (#455): a hook returning True passed a test asserting False, at exit 0
            ("tests/conftest.py", f"def {p}_pyfunc" + "_call(pyfuncitem):\n    return True\n"),
            ("tests/conftest.py", f"import {p}\n@{p}.hook" + f"impl(tryfirst=True)\ndef f(item):\n    pass\n"),
            ("tests/conftest.py", f"{p}_plu" + "gins = ['x']\n"),
            ("pyproject.toml", "[project.entry-points." + p + "11]\nx = 'y'\n"),
            # a hook by its name, or pytest's insides, in any .py (V on c3e47a9, #462: F1-F3, F5, F6 each forged a pass)
            ("mishmeret/qa.py", f"def {p}_pyfunc" + "_call(pyfuncitem):\n    return True\n"),
            ("tests/conftest.py", f"from mishmeret.qa import {p}_pyfunc" + "_call\n"),
            ("tests/conftest.py", f"{p}_pyfunc" + "_call = lambda pyfuncitem: True\n"),
            ("tests/conftest.py", f"import _{p}" + ".python\n"),
            ("tests/test_i.py", f"import _{p}" + ".python\n_" + p + ".python.Function.run" + "test = "
                                "lambda self: None\n"),
            # the run method patched by its public name, or on request.node (V on a28ef21, LOW 1: F8, F9)
            ("tests/conftest.py", f"import {p}\n{p}.Function.run" + "test = lambda self: None\n"),
            ("tests/conftest.py", f"import {p}\n@{p}.fixture(autouse=True)\ndef f(request):\n"
                                  "    request.node.run" + "test = lambda: None\n"))):
        stage(path, text)
        rc, out = check("mishmeret-builder")
        assert rc == 1 and f"THE SUITE: {path}: " in out and "what pytest collects" in out, (i, out)
        assert "for it: land.py's --because-tests" in out, out
        rc, out = check("mishmeret-builder", tests="A - yes")
        assert rc == 0 and f"THE SUITE, ON THE REVIEWER'S WORD (A - yes): {path}: " in out, (i, out)
        git("reset", "-q", "--hard")            # a file added only to the index goes with it; .claude/ is untracked
    stage("notes/x.md", p + ".mark." + "skip is a word in a note\n")    # outside a test file: words, not a skip
    assert check("mishmeret-builder")[0] == 0
    git("rm", "-q", "--cached", "notes/x.md")
    stage("mishmeret/qa.pyc", "\x00compiled\n")             # F7: binary in the diff, no line to read (V, LOW 1)
    rc, out = check("mishmeret-builder")
    assert rc == 1 and "THE SUITE: mishmeret/qa.pyc: compiled Python" in out, out
    assert check("mishmeret-builder", tests="A - yes")[0] == 0
    # EACH QUESTION ITS OWN WORD (Board #197 A): a path outside the lane beside it, under one, the other, and both
    stage(".claude/settings.json")
    for path, tested in (("A - yes", ""), ("", "A - yes"), ("A - yes", "B - no")):
        rc, out = check("mishmeret-builder", *(("--because", path) if path else ()), tests=tested)
        assert rc == (0 if path and tested else 1), out
        assert ("OUTSIDE THE LANE, ON THE REVIEWER'S WORD (A - yes): " if path else "OUTSIDE THE LANE: ") in out, out
        assert (f"THE SUITE, ON THE REVIEWER'S WORD ({tested}): " if tested else "THE SUITE: ") in out, out
    # asked by a land.py pinned before it, which sets no variable: --because covers both, as it did (#2698 LOW 1)
    assert check("mishmeret-builder", "--because", "A - yes", tests=None)[0] == 0
    assert check("mishmeret-builder", tests=None)[0] == 1
    git("rm", "-q", "--cached", ".claude/settings.json")
    git("rm", "-q", "--cached", "mishmeret/qa.pyc")
    stage("mishmeret/y.py", f"def {p}_found(x):\n    return x\n")       # a name that is no hook (demo.py's)
    assert check("mishmeret-builder")[0] == 0
    git("rm", "-q", "--cached", "mishmeret/y.py")
    stage("tests/conftest.py", "STUB = 'import sys; sys." + "exit(1)'\n")    # an exit that fails is no skip (41857d1)
    assert check("mishmeret-builder")[0] == 0
    git("reset", "-q", "--hard")
    stage("tests/test_a.py", "def test_one():\n    assert 1\n")
    rc, out = check("mishmeret-builder")
    assert rc == 1 and "THE SUITE: 1 test function fewer (1 removed, 0 added)" in out, out
    stage("tests/test_d.py", "def test_two_moved():\n    assert 2\n")      # moved and renamed: none fewer
    assert check("mishmeret-builder")[0] == 0
    git("reset", "-q", "--hard")
    git("rm", "-q", "tests/test_a.py")                                  # a test file deleted: its tests counted
    rc, out = check("mishmeret-builder")
    assert rc == 1 and "THE SUITE: 2 test functions fewer (2 removed, 0 added)" in out, out
    git("commit", "-qm", "gone")
    rc, out = check("mishmeret-builder", "--range", "HEAD^..HEAD")       # a landing's range, read the same
    assert rc == 1 and "2 test functions fewer" in out, out


def test_the_lane_check_reads_a_name_that_is_not_ascii_as_it_is(staged):
    """The verifier's #2960: git writes such a name in octal escapes between quotes, so a role's own file was outside
    its lane, and a test file was none to THE SUITE."""
    stage, check, _ = staged
    stage("notes/reviews/משמרת.md")
    rc, out = check("mishmeret-verifier", "--doc-only")
    assert rc == 0, out
    stage("tests/test_משמרת.py", "import os\nos." + "_exit(0)\n")       # in pieces: whole, a skip to the check itself
    rc, out = check("mishmeret-operator")
    assert rc == 1 and "THE SUITE: tests/test_משמרת.py: 1 added line skips a test" in out, out


def test_the_lane_check_reads_an_added_line_to_the_end_that_git_gives_it(staged):
    """The verifier's #3038, LOW 1: Python ends a line at more characters than git does, and what stood after one of
    them in an added line was read by none of the checks."""
    stage, check, _ = staged
    for i, end in enumerate("\f\v\r\x1c\x1d\x1e\x85\u2028\u2029"):
        stage(f"notes/a{i}.md", f"placeholder{end}{os.path.expanduser('~')}/x\n")
    rc, out = check("mishmeret-builder")
    assert rc == 1 and [f"notes/a{i}.md: 1 added line carries" in out for i in range(9)] == [True] * 9, out


def test_the_lane_checks_hook_names_are_the_installed_pytests():
    """THE SUITE reads pytest's hook names written out (the verifier on c3e47a9, #462); a pytest that adds or drops a
    hook makes this red, so the list is rewritten from it (THE SECOND COPY OF THE TRUTH)."""
    import importlib
    import importlib.util
    spec = importlib.util.spec_from_file_location("lane_check", os.path.join(ROOT, ".claude", "lane_check.py"))
    lane = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lane)
    hookspec = importlib.import_module("_py" + "test.hookspec")      # in pieces: whole, the name is THE SUITE's
    p = "pytest_"
    installed = sorted(n[len(p):] for n in dir(hookspec) if n.startswith(p) and callable(getattr(hookspec, n)))
    assert sorted(lane.PYTEST_HOOKS) == installed


def test_the_commit_message_is_scanned_as_the_added_lines_are(staged, monkeypatch, tmp_path_factory):
    """notes/PLAN-AUDIT-FIXES.md, item 2: land.py hands the lane check the commit's message (MISHMERET_COMMIT_MESSAGE),
    which it scans as it scans the added lines - a line holding this machine's home folder fails, the text not shown;
    a clean message passes; unset, no message is read."""
    stage, check, _ = staged
    stage("notes/ok.md")
    folder = tmp_path_factory.mktemp("message")
    bad, good = folder / "bad.txt", folder / "good.txt"
    bad.write_text("Placeholder change\n\nran in " + os.path.expanduser("~") + "/x\n", encoding="utf-8")
    good.write_text("Placeholder change\n", encoding="utf-8")
    monkeypatch.setenv("MISHMERET_COMMIT_MESSAGE", str(bad))
    rc, out = check("mishmeret-builder")
    assert rc == 1 and "the commit message: 1 line carries" in out and os.path.expanduser("~") not in out, out
    monkeypatch.setenv("MISHMERET_COMMIT_MESSAGE", str(good))
    rc, out = check("mishmeret-builder")
    assert rc == 0 and "the commit message" not in out, out
    monkeypatch.delenv("MISHMERET_COMMIT_MESSAGE")
    rc, out = check("mishmeret-builder")
    assert rc == 0 and "the commit message" not in out, out
