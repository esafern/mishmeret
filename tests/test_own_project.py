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
        assert f"START READS: notes/STATE-{role}.md, README.md, LESSONS.md" in text, role
        assert os.path.isfile(os.path.join(ROOT, "notes", f"STATE-{role}.md")), role
        assert len(open(os.path.join(ROOT, "notes", f"STATE-{role}.md"), encoding="utf-8").read().encode()) <= \
            cfg["sizes"]["state_limit"], role
    for log in cfg["start_reads"]["logs"]:
        assert os.path.isfile(os.path.join(ROOT, log)), log
    worktrees = [w for r in cfg["roles"] for w in r.get("worktrees", [])]
    assert len(worktrees) == len(set(worktrees)) == 3 and "~/work/mishmeret" not in worktrees, worktrees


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
    git = lambda *a: subprocess.run(["git", "-C", str(tmp_path), *a], check=True, capture_output=True)
    git("init", "-q", "-b", "main")

    def stage(path, text="x\n"):
        os.makedirs(os.path.dirname(tmp_path / path), exist_ok=True)
        (tmp_path / path).write_text(text, encoding="utf-8")
        git("add", "--", path)

    def check(*args):
        run = subprocess.run([sys.executable, ".claude/lane_check.py", *args], cwd=tmp_path, capture_output=True,
                             text=True)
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
        {"reviewers": {"r1": {"display": "Placeholder Person", "email": "pp" + "@" + "mail.co"}}}), encoding="utf-8")
    stage("notes/named.md", "as placeholder.person said\n")
    rc, out = check("mishmeret-builder")
    assert rc == 1 and "notes/named.md: 1 added line" in out and "no name was checked" not in out, out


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
