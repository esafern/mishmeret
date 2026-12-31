"""The visitor mode (message #83; notes/PLAN-VISITOR.md, mishmeret-architect's conditions in
notes/design/visitor-2026-12-07.md): a fresh clone's hooks step aside on a machine with no `.pins/` for a session with
no role signal, and fail closed otherwise; the demo runs to its end with nothing written outside its folder. Each hook
is run as Claude Code runs it - this repository's own shim and hooks copied into a placeholder clone, the event on
stdin, the environment emptied of every role variable."""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys

from conftest import PKG

ROOT = os.path.dirname(PKG)
HOOKS = ("role_guard", "board_hook", "finish_hook", "statusline")


def clone(tmp_path, pins=False):
    """A placeholder clone of this repository's `.claude/` shim, config and hooks, and a Mishmeret checkout at
    MISHMERET_DIR - with `.pins/` (no pin in it) when `pins`. Returns (clone, env)."""
    c = tmp_path / "clone"
    (c / ".claude" / "hooks").mkdir(parents=True)
    for rel in [".claude/mishmeret_shim.py", ".claude/mishmeret.json"] + [f".claude/hooks/{h}.py" for h in HOOKS]:
        shutil.copy(os.path.join(ROOT, rel), c / rel)
    (c / ".claude" / "hooks" / "ref_hook.py").write_text(
        "import os\nimport sys\n\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))\n"
        "import mishmeret_shim  # noqa: E402\n\n"
        "mishmeret_shim.stand_in(__name__, '.claude/hooks/ref_hook.py', 'ref_hook', 'refuses')\n", encoding="utf-8")
    checkout = tmp_path / "mishmeret"
    checkout.mkdir()
    if pins:
        (checkout / ".pins").mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MISHMERET_", "CLAUDE_"))}
    env["MISHMERET_DIR"] = str(checkout)
    return c, env


def hook(c, env, name, event, run_in=None, **more):
    stdin = event if isinstance(event, str) else json.dumps(event)
    r = subprocess.run([sys.executable, str(c / ".claude" / "hooks" / f"{name}.py")], input=stdin, env=dict(env, **more),
                       capture_output=True, text=True, timeout=30, cwd=run_in)
    return r.returncode, r.stdout, r.stderr


READ = {"hook_event_name": "PreToolUse", "tool_name": "Read", "tool_input": {"file_path": "README.md"},
        "session_id": "s"}


def test_a_visitors_hooks_step_aside_and_a_roles_fail_closed(tmp_path):
    c, env = clone(tmp_path)
    # a visitor: no .pins/, no role signal - every listed hook exit 0, saying nothing
    for name in HOOKS:
        assert hook(c, env, name, READ) == (0, "", ""), name
    assert hook(c, dict(env, MISHMERET_DIR=str(tmp_path / "none")), "role_guard", READ) == (0, "", "")   # no checkout
    # a visitor's subagent: its own agent_type, with an agent_id
    assert hook(c, env, "role_guard", dict(READ, agent_type="Explore", agent_id="a1"))[0] == 0
    # a role signal from any source keeps the guard (notes/PLAN-FRESH-CLONE-LOCKOUT.md, V142 LOW 1): a Read inside the
    # clone passes, one outside it or with no base for its relative path is refused - the missing pin's sentence, the
    # signal named, the tutorial's line, rc 2 - and so is every tool but the four reads
    outside = str(tmp_path / "outside.txt")
    for event, more, signal in ((dict(READ, agent_type="mishmeret-builder"), {}, "agent_type mishmeret-builder"),
                                (dict(READ, agent_type="Explore", agent_id="a1"),
                                 {"CLAUDE_CODE_AGENT": "mishmeret-builder"}, "CLAUDE_CODE_AGENT=mishmeret-builder"),
                                (dict(READ, agent_type="mishmeret-builder"), {"MISHMERET_ROLE": "mishmeret-builder"},
                                 "MISHMERET_ROLE=mishmeret-builder"),
                                (READ, {"MISHMERET_ROLE": "mishmeret-builder"}, "MISHMERET_ROLE=mishmeret-builder")):
        assert hook(c, env, "role_guard", dict(event, cwd=str(c)), **more) == (0, "", ""), (event, more)
        for refused in (event, dict(event, cwd=str(c), tool_input={"file_path": outside}),
                        dict(event, cwd=str(c), tool_name="Edit"), dict(event, cwd=str(c), tool_name="Bash")):
            rc, out, err = hook(c, env, "role_guard", refused, **more)
            assert rc == 2 and "has no worktree at" in err and "Exploring a fresh clone? See TUTORIAL.md." in err \
                and signal in err and "still pass" in err, (refused, more, rc, err)
    # any other hook with a role signal and the pin missing: its own failure, not the guard's sentence - the missing
    # pin, rc 1 (a report), and the tutorial's line (the shim's last Missing path; row v10 was GREEN without this,
    # the architect's #620)
    rc, out, err = hook(c, env, "board_hook", READ, MISHMERET_ROLE="mishmeret-builder")
    assert rc == 1 and "has no worktree at" in err and err.rstrip().endswith(
        "Exploring a fresh clone? See TUTORIAL.md. (.claude/hooks/board_hook.py did not run.)") \
        and "still pass" not in err, (rc, err)
    # this machine's .pins/ with the pin missing, a session with no role (the outside user of 2026-12-08): its reads
    # inside the clone pass, its Edit and Bash are refused, the folder named
    c2, env2 = clone(tmp_path / "set-up", pins=True)
    assert hook(c2, env2, "role_guard", dict(READ, cwd=str(c2))) == (0, "", "")
    # no cwd in the event: no base for its relative path, even with the hook's own process inside the clone
    assert hook(c2, env2, "role_guard", READ, run_in=str(c2))[0] == 2
    # an input the check cannot read refuses: uncaught it exited 1, which Claude Code lets through (#2096, #2104). A
    # million deep, since Python 3.15's json reads 100,000
    for bad in (dict(READ, cwd=str(c2), tool_input={"file_path": 7}), "[" * 1_000_000):
        assert hook(c2, env2, "role_guard", bad)[0] == 2, str(bad)[:80]
    for tool in ("Edit", "Bash"):
        rc, out, err = hook(c2, env2, "role_guard", dict(READ, cwd=str(c2), tool_name=tool))
        assert rc == 2 and "has no worktree at" in err and env2["MISHMERET_DIR"] in err, (tool, rc, err)
    assert "remove" not in err and "in your own terminal" not in err, err     # condition 8: never how to step aside


def git_clone(tmp_path):
    """The cloud's layout: a placeholder clone that is a git repository with one commit, HOME a scratch folder,
    MISHMERET_DIR unset. Returns (clone, env, home)."""
    c, env = clone(tmp_path)
    home = tmp_path / "home"
    home.mkdir()
    env = {k: v for k, v in env.items() if k not in ("MISHMERET_DIR", "HOME") and not k.startswith("GIT_")}
    env.update(HOME=str(home), GIT_AUTHOR_NAME="placeholder", GIT_AUTHOR_EMAIL="placeholder@example.org",
               GIT_COMMITTER_NAME="placeholder", GIT_COMMITTER_EMAIL="placeholder@example.org")
    for args in (["init", "-q", "-b", "main"], ["commit", "-q", "--allow-empty", "-m", "placeholder"]):
        subprocess.run(["git", "-C", str(c), *args], env=env, check=True, capture_output=True, timeout=30)
    return c, env, home


def test_the_checkout_is_the_clones_own_main_clone_not_home_work_mishmeret(tmp_path):
    """The cloud's case (2026-12-12): a `.pins/` at `~/work/mishmeret` belonging to another clone locked a fresh clone
    elsewhere out. The checkout is now the clone's own main clone: there it is a visitor; a `.pins/` in it is not."""
    c, env, home = git_clone(tmp_path)
    (home / "work" / "mishmeret" / ".pins").mkdir(parents=True)
    assert hook(c, env, "role_guard", dict(READ, tool_name="Bash")) == (0, "", "")      # a visitor, every tool
    (c / ".pins").mkdir()
    rc, out, err = hook(c, env, "role_guard", dict(READ, tool_name="Bash", cwd=str(c)))
    assert rc == 2 and os.path.join(str(c), ".pins") in err, (rc, err)
    assert hook(c, env, "role_guard", dict(READ, cwd=str(c))) == (0, "", "")


def test_checkout_is_config_main_clone_on_a_main_clone_a_worktree_and_no_git(tmp_path, monkeypatch):
    """Condition 3: the shim cannot import config.py (it runs before any pin is reached), so a test holds its checkout()
    to config.main_clone - on a main clone, a linked worktree of it, and a folder with no git (the folder itself)."""
    sys.path.insert(0, PKG)
    import config
    c, env, home = git_clone(tmp_path)
    wt = tmp_path / "wt"
    subprocess.run(["git", "-C", str(c), "worktree", "add", "-q", "--detach", str(wt)], env=env, check=True,
                   capture_output=True, timeout=30)
    plain = tmp_path / "plain"
    plain.mkdir()
    spec = importlib.util.spec_from_file_location("shim_checkout", os.path.join(ROOT, ".claude", "mishmeret_shim.py"))
    shim = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shim)
    monkeypatch.delenv("MISHMERET_DIR", raising=False)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))      # `plain` is in no repository above it
    for root in (c, wt, plain):
        monkeypatch.setattr(shim, "ROOT", str(root))
        assert os.path.realpath(shim.checkout()) == os.path.realpath(config.main_clone(str(root))), root
    assert os.path.realpath(shim.checkout()) == os.path.realpath(str(plain))
    monkeypatch.setenv("MISHMERET_DIR", str(tmp_path / "set"))
    assert shim.checkout() == str(tmp_path / "set")


def test_the_shim_never_passes_what_the_guard_refuses(tmp_path, monkeypatch):
    """Condition 6, ONE WAY: each case through role_guard.sensitive_tool_refusal and the shim's _reads_pass with the
    same listed file - wherever the guard refuses, the shim refuses; and the shim passes a plain file inside the clone,
    so the test can disagree."""
    sys.path.insert(0, PKG)
    import role_guard
    c, env = clone(tmp_path)
    secret = tmp_path / "secret" / "token.txt"
    secret.parent.mkdir()
    secret.write_text("placeholder", encoding="utf-8")
    (c / "docs").mkdir()
    (c / "docs" / "plain.md").write_text("x", encoding="utf-8")
    os.symlink(secret, c / "docs" / "link.txt")
    os.link(secret, c / "docs" / "hard.txt")
    spec = importlib.util.spec_from_file_location("shim_rule", os.path.join(ROOT, ".claude", "mishmeret_shim.py"))
    shim = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shim)
    monkeypatch.setattr(shim, "ROOT", str(c))
    cfg = c / ".claude" / "mishmeret.json"
    data = json.loads(cfg.read_text(encoding="utf-8"))
    data.setdefault("guard", {})["sensitive_paths"] = [str(secret)]
    cfg.write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.setattr(shim, "CONFIG", str(cfg))
    cases = [("Read", {"file_path": str(secret)}), ("Read", {"file_path": str(secret).upper()}),
             ("Read", {"file_path": "docs/link.txt"}), ("Read", {"file_path": "docs/hard.txt"}),
             ("Grep", {"path": str(secret.parent)}), ("Glob", {"pattern": "../secret/*.txt"}),
             ("Glob", {"path": str(secret.parent), "pattern": "*"}), ("Read", {"file_path": str(tmp_path / "x")}),
             ("Grep", {"path": "docs/hard.txt"}),
             ("Read", {"file_path": "docs/plain.md"}), ("Grep", {"path": "docs"}), ("Glob", {"pattern": "**/*.md"})]
    passed = []
    for tool, args in cases:
        guard = role_guard.sensitive_tool_refusal(tool, args, str(c), listed=[str(secret)])
        ours = shim._reads_pass({"tool_name": tool, "tool_input": args, "cwd": str(c)})
        assert not (guard and ours), (tool, args, guard)
        passed.append(ours)
    assert passed == [False] * 9 + [True] * 3, passed
    # a listed path inside the clone: nothing passes, as before
    data["guard"]["sensitive_paths"] = [str(c / "docs" / "plain.md")]
    cfg.write_text(json.dumps(data), encoding="utf-8")
    assert not shim._reads_pass({"tool_name": "Read", "tool_input": {"file_path": "README.md"}, "cwd": str(c)})
    assert shim._reads_pass({"tool_name": "ToolSearch", "tool_input": {"query": "x"}})
    assert not shim._reads_pass({"tool_name": "WebFetch", "tool_input": {"url": "x"}, "cwd": str(c)})


def test_our_shim_reads_a_folders_entry_as_the_guard_does_and_no_file_with_a_second_name(tmp_path, monkeypatch):
    """notes/PLAN-SHIM-READER.md, for this repository's own shim. An entry that ends in `/` is a folder with all that
    stands under it: while a link in it leads into the clone, nothing passes. A file with a second name is not read
    whatever it is, since the guard closes some that no config lists; one with a single name is."""
    c, _ = clone(tmp_path)
    deep = tmp_path / "secret" / "a" / "deep.txt"
    deep.parent.mkdir(parents=True)
    deep.write_text("placeholder", encoding="utf-8")
    os.link(deep, c / "deep.txt")
    (tmp_path / "unlisted.txt").write_text("placeholder", encoding="utf-8")
    os.link(tmp_path / "unlisted.txt", c / "other.txt")
    (c / "plain.md").write_text("x", encoding="utf-8")
    cfg = c / ".claude" / "mishmeret.json"
    cfg.write_text(json.dumps({"guard": {"sensitive_paths": [f"{tmp_path}/secret/"]}}), encoding="utf-8")
    spec = importlib.util.spec_from_file_location("shim_folder", os.path.join(ROOT, ".claude", "mishmeret_shim.py"))
    shim = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shim)
    monkeypatch.setattr(shim, "ROOT", str(c))
    monkeypatch.setattr(shim, "CONFIG", str(cfg))
    passes = lambda tool, **args: shim._reads_pass({"tool_name": tool, "tool_input": args, "cwd": str(c)})
    read = [(name, tool) for name in ("deep.txt", "other.txt")
            for tool, args in (("Read", {"file_path": name}), ("Grep", {"pattern": "x", "path": name}))
            if passes(tool, **args)]
    assert read == []
    assert passes("Read", file_path="plain.md") and passes("Grep", pattern="x") and passes("Glob", pattern="*.txt")
    os.symlink(c / "plain.md", deep.parent / "into")        # the folder's own link: the file it names is a secret
    assert not passes("Read", file_path="plain.md")


def test_a_visitors_session_start_is_told_of_the_tutorial_by_its_source(tmp_path):
    c, env = clone(tmp_path)
    start = {"hook_event_name": "SessionStart", "source": "startup", "session_id": "s"}
    rc, out, err = hook(c, env, "board_hook", start)
    said = json.loads(out)["hookSpecificOutput"]
    assert rc == 0 and said["hookEventName"] == "SessionStart", (rc, out, err)
    assert "Start in tutorial mode: read TUTORIAL.md" in said["additionalContext"]
    for source in ("resume", "clear", "compact"):
        rc, out, err = hook(c, env, "board_hook", dict(start, source=source))
        text = json.loads(out)["hookSpecificOutput"]["additionalContext"]
        assert rc == 0 and text.startswith("Visitor mode") and "TUTORIAL.md" in text and "Start in" not in text, source


def test_the_ref_hook_never_steps_aside_and_the_list_is_settings_jsons(tmp_path):
    c, env = clone(tmp_path)
    for stdin in ("0" * 40 + " " + "1" * 40 + " refs/heads/main\n", ""):    # empty stdin reads as {}: the list decides
        rc, out, err = hook(c, env, "ref_hook", stdin)
        assert rc == 2 and "Mishmeret's pinned commit" in err, (stdin, rc, err)
    spec = importlib.util.spec_from_file_location("shim_under_test", os.path.join(ROOT, ".claude", "mishmeret_shim.py"))
    shim = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shim)
    with open(os.path.join(ROOT, ".claude", "settings.json"), encoding="utf-8") as fh:
        settings = json.load(fh)
    commands = [h["command"] for es in settings["hooks"].values() for e in es for h in e["hooks"]]
    named = {m for cmd in commands + [settings["statusLine"]["command"]] for m in re.findall(r"\.claude/hooks/\w+\.py", cmd)}
    assert set(shim.VISITOR_HOOKS) == named, (shim.VISITOR_HOOKS, named)


def test_a_hook_run_by_hand_in_a_fresh_clone_never_waits_on_the_terminal(tmp_path):
    """V82 NOTE 2: stdin a terminal (a pty) - the hook is not read as a visitor's, so it says the Missing sentence."""
    c, env = clone(tmp_path)
    leader, follower = os.openpty()
    try:
        r = subprocess.run([sys.executable, str(c / ".claude" / "hooks" / "role_guard.py")], stdin=follower, env=env,
                           capture_output=True, text=True, timeout=20)
    finally:
        os.close(leader)
        os.close(follower)
    assert r.returncode == 2 and "has no worktree at" in r.stderr, (r.returncode, r.stderr)


def test_the_demo_runs_to_its_end_and_leaves_nothing_behind(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    status = lambda: subprocess.run(["git", "-C", ROOT, "status", "--porcelain"], capture_output=True, text=True).stdout
    before = status()
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MISHMERET_", "CLAUDE_"))}
    env.update(HOME=str(home), TMPDIR=str(tmp_path))
    r = subprocess.run([sys.executable, os.path.join(PKG, "demo.py"), "--no-wait"], env=env, capture_output=True,
                       text=True, timeout=300, stdin=subprocess.DEVNULL)
    out = r.stdout
    assert r.returncode == 0, (r.returncode, out, r.stderr)
    for line in ("== 1. setup_project.py", "== 2. the role guard", "== 3. a landing", "== 4. the Board",
                 "rc 0, let through", "[push]", "[main-tree-edit]", "[through-land]", "LANDED", "main released",
                 "the verifier (here the operator): ", "message #2 from builder", "The demo is done."):
        assert line in out, (line, out)
    assert out.count("REFUSED") == 3, out
    ran = re.findall(r"gate \(landing\).* in (/\S+):", out)
    assert len(ran) == 3 and all(t.startswith(os.path.realpath(tmp_path) + os.sep) for t in ran), ran
    assert list(home.iterdir()) == [] and [p for p in tmp_path.iterdir() if p.name != "home"] == [], \
        list(tmp_path.iterdir())
    assert status() == before
    # no worktree of this repository in the demo's folder: the others' come, go and move while it runs
    trees = subprocess.run(["git", "-C", ROOT, "worktree", "list"], capture_output=True, text=True).stdout
    assert os.path.realpath(tmp_path) not in trees, trees


def test_the_showcase_is_a_working_day_on_four_corners(tmp_path):
    """notes/PLAN-DEMO-SHOWCASE.md (the reviewer's request of 12-14; Board #72 A): `demo.py --showcase` adds a verifier
    and an architect and a fictional day - a request and its answer (marked done), three of the architect's questions
    open and one of the builder's answered, each corner's day's end - and starts the page with a stand-in `claude`
    first on its PATH, so each role reads as running: the builder and verifier Working, the operator Idle, the
    architect waiting on the reviewer, none startable. Run AS THE REVIEWER RUNS IT (the verifier's MEDIUM 1, #861:
    main() and board() were in no test), the page read from the demo's own server while it waits for Enter."""
    import urllib.request
    import pytest
    if not os.path.exists(os.path.join(ROOT, ".git")):     # a copy without .git (mutate.py's): the drill's CLONE runs it
        pytest.skip("the demo pins Mishmeret by its git head: a clone's test")
    home = tmp_path / "home"
    home.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MISHMERET_", "CLAUDE_"))}
    env.update(HOME=str(home), TMPDIR=str(tmp_path))
    p = subprocess.Popen([sys.executable, os.path.join(PKG, "demo.py"), "--showcase", "--keep"], env=env, text=True,
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out, data = [], None
    try:
        for line in p.stdout:          # up to the page's line: its server is up and waits for Enter
            out.append(line)
            m = re.search(r"the page: (http://127\.0\.0\.1:\d+/)", line)
            if m:
                with urllib.request.urlopen(m.group(1) + "api/board", timeout=10) as r:
                    data = json.load(r)
                break
        rest, _ = p.communicate("\n", timeout=120)
    finally:
        if p.poll() is None:
            p.kill()
    out = "".join(out) + rest
    assert p.returncode == 0 and data, out
    tmp = re.search(r"kept: (\S+)", out).group(1)
    roles = data["roles"]
    assert {r: roles[r]["shown"] for r in ("builder", "verifier", "operator", "architect")} == \
        {"builder": "working", "verifier": "working", "operator": "idle", "architect": "waiting-reviewer"}, roles
    assert not any(roles[r].get("startable") for r in roles), "a running role offers no Start"
    assert roles["builder"]["now"].startswith("the locale option") and \
        roles["verifier"]["now"].startswith("checking the greeting's build at ") and \
        roles["operator"]["done"].startswith("pinned main at "), roles         # the day's end, each corner's words
    rows = [json.loads(line) for line in open(os.path.join(tmp, "board", "board.jsonl"), encoding="utf-8")]
    msgs = {r["msg"]: r for r in rows if r.get("type") == "message"}
    done = {r["msg"] for r in rows if r.get("type") == "message-done"}
    verdict = msgs[1]
    assert (verdict["role"], verdict["verdict"]) == ("verifier", "READY TO LAND") and len(verdict["head"]) == 40
    assert msgs[2]["text"].startswith("REQUEST: a check of the greeting's locale option at ") and 2 not in done
    assert msgs[3]["role"] == "verifier" and 3 in done
    asks = [r for r in rows if r.get("type") == "item"]
    answered = {r["id"] for r in rows if r.get("type") == "answer"}
    assert [(a["role"], a["id"] in answered) for a in asks] == [("architect", False)] * 3 + [("builder", True)], asks
    assert not any("push" in a["title"].lower() for a in asks), "a push is the operator's (#532 NOTE 1)"
    assert all(roles[r][k] for r in ("builder", "verifier", "operator", "architect") for k in ("now", "done", "next")), \
        roles                                                        # each corner's three lines (#861 NOTE 2)
    assert "== 4. the showcase's day" in out and "the verifier: message #1" in out and "== 5. the Board" in out, out
    assert "land.py land builder code ...: rc 0" in out, "the landing went in on the verifier's word (land.verifier)"
    # each story its own commit (the reviewer's Board #143 A): main's the landed one; the build under check and the
    # locale option the builder's, on its tree, never landed
    sha = lambda text: re.search(r"at ([0-9a-f]{7,})$", text).group(1)
    landed, build, locale = sha(roles["operator"]["done"]), sha(roles["verifier"]["now"]), sha(msgs[2]["text"])
    git = lambda where, *a: subprocess.run(["git", "-C", os.path.join(tmp, where), *a], capture_output=True, text=True)
    assert len({landed, build, locale}) == 3, (landed, build, locale)
    assert git("book", "rev-parse", "--short", "HEAD").stdout.strip() == landed
    assert git("book-builder", "log", "--format=%h", "-3").stdout.split() == [locale, build, landed]


def test_the_demo_without_pytest_skips_its_landing_and_says_how_to_get_it(monkeypatch, capsys):
    spec = importlib.util.spec_from_file_location("demo_under_test", os.path.join(PKG, "demo.py"))
    demo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(demo)
    assert capsys.readouterr().out == ""                       # nothing at import
    monkeypatch.setattr(demo, "pytest_found", lambda: False)
    demo.landing("/nonexistent/main", "/nonexistent/tree", {})
    out = capsys.readouterr().out
    assert "skipped: the gate runs pytest" in out and "python3 -m venv ~/mishmeret-demo-venv" in out, out


def test_a_project_with_a_board_and_no_sessions_part_reads_its_absent_fields_as_none(tmp_path):
    """Found by the demo (#83) and V84 LOW 1: a reader whose docstring says None with no sessions part read the field by
    config.Config.get(), which raises for an absent part's field - board.py send and a history URL failed on the demo's
    project. Each such reader, on a placeholder project with a Board part alone."""
    root = tmp_path / "proj"
    (root / ".mishmeret").mkdir(parents=True)
    roles = [{"name": n, "short": n, "colour": "", "page_light": "#9a7f2e", "page_dark": "#bfa66e", "corner": True,
              "tmux": False} for n in ("ex-operator", "ex-builder")]
    cfg = {"repository": "https://example.org/mishmeret.git", "mishmeret_commit": "0" * 40, "project": "Example",
           "roles": roles, "operator": "ex-operator", "guard": {}, "board_dir": str(tmp_path / "board"),
           "board_port": 1, "page_order": ["ex-operator", "ex-builder"], "budget": {"warn_percent": 80}}
    (root / ".mishmeret" / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
    script = ("import sys; sys.path.insert(0, sys.argv[1])\n"
              "import config, finish_hook, role_sessions, role_usage, pi_start\n"
              "parts = pi_start.parts(config.load(), sys.argv[2])\n"
              "print(finish_hook.history_file('ex-builder'), role_sessions.presence_dir(), role_usage.pi_dir(),\n"
              "      parts[0], parts[3])\n")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MISHMERET_", "CLAUDE_"))}
    env["MISHMERET_CONFIG"] = str(root / ".mishmeret" / "config.json")
    r = subprocess.run([sys.executable, "-c", script, PKG, str(root)], env=env, capture_output=True, text=True,
                       timeout=60)
    assert r.returncode == 0 and r.stdout.split() == ["None"] * 5, (r.stdout, r.stderr)
    # #123 (2): the page's data call on that project, a role running - last_prompt reached project_dir, which read
    # transcripts by Config.get and raised; the citation normalizer's /api/board failed so
    script = ("import sys, json; sys.path.insert(0, sys.argv[1])\n"
              "import board, board_server, role_usage\n"
              "board.live_agents = lambda: [{'name': 'ex-builder', 'sessionId': 'abc', 'status': 'busy'}]\n"
              "print(role_usage.project_dir(), board.ringing(), json.dumps(board_server.Live._read()))\n"
              "json.dumps(board_server.board_view())\n")
    r = subprocess.run([sys.executable, "-c", script, PKG, str(root)], env=env, capture_output=True, text=True,
                       timeout=60)
    assert r.returncode == 0 and r.stdout.split(" ", 2)[:2] == ["None", "False"] and '"last_prompt": null' in \
        r.stdout, (r.stdout, r.stderr)     # and no watch rings there (#126): no state_dir
