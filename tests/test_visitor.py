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


def hook(c, env, name, event, **more):
    stdin = event if isinstance(event, str) else json.dumps(event)
    r = subprocess.run([sys.executable, str(c / ".claude" / "hooks" / f"{name}.py")], input=stdin, env=dict(env, **more),
                       capture_output=True, text=True, timeout=30)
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
    # a role signal from any source keeps the guard: the missing pin's sentence and the tutorial's line, rc 2
    for event, more in ((dict(READ, agent_type="mishmeret-builder"), {}),
                        (dict(READ, agent_type="Explore", agent_id="a1"), {"CLAUDE_CODE_AGENT": "mishmeret-builder"}),
                        (dict(READ, agent_type="mishmeret-builder"), {"MISHMERET_ROLE": "mishmeret-builder"}),
                        (READ, {"MISHMERET_ROLE": "mishmeret-builder"})):
        rc, out, err = hook(c, env, "role_guard", event, **more)
        assert rc == 2 and "has no worktree at" in err and "Exploring a fresh clone? See TUTORIAL.md." in err, \
            (event, more, rc, err)
    # this machine's .pins/ with the pin missing: a session with no role fails closed too
    c2, env2 = clone(tmp_path / "set-up", pins=True)
    rc, out, err = hook(c2, env2, "role_guard", READ)
    assert rc == 2 and "has no worktree at" in err, (rc, err)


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
    worktrees = lambda: subprocess.run(["git", "-C", ROOT, "worktree", "list"], capture_output=True, text=True).stdout
    before = (status(), worktrees())
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MISHMERET_", "CLAUDE_"))}
    env.update(HOME=str(home), TMPDIR=str(tmp_path))
    r = subprocess.run([sys.executable, os.path.join(PKG, "demo.py"), "--no-wait"], env=env, capture_output=True,
                       text=True, timeout=300, stdin=subprocess.DEVNULL)
    out = r.stdout
    assert r.returncode == 0, (r.returncode, out, r.stderr)
    for line in ("== 1. setup_project.py", "== 2. the role guard", "== 3. a landing", "== 4. the Board",
                 "rc 0, let through", "[push]", "[main-tree-edit]", "[through-land]", "LANDED", "main released",
                 "message #1 from builder", "The demo is done."):
        assert line in out, (line, out)
    assert out.count("REFUSED") == 3, out
    assert list(home.iterdir()) == [] and [p for p in tmp_path.iterdir() if p.name != "home"] == [], \
        list(tmp_path.iterdir())
    assert (status(), worktrees()) == before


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
           "board_port": 8450, "page_order": ["ex-operator", "ex-builder"], "budget": {"warn_percent": 80}}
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
