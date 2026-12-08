#!/usr/bin/env python3
"""See Mishmeret run, with no model, no tmux and no network but this machine's (message #83; notes/PLAN-VISITOR.md,
item 3). In a new temporary folder it builds a throwaway project, written by setup_project.py, and shows each step
as it runs: the role guard judging a builder's tool calls through the project's own hook, a landing through the
gate, and the Board on a free port.

    python3 mishmeret/demo.py [--no-wait] [--keep]

Nothing is written outside the folder: the project's Mishmeret checkout and pin, its home folder and its Board all
live in it, and it is removed at the end (--keep keeps it). The landing needs pytest in the Python that runs this;
without it, that step is skipped and said. --no-wait ends at once instead of keeping the Board open until Enter."""
import argparse
import importlib.util
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OPERATOR, BUILDER = "operator", "builder"
# pytest's install, for a Python that may refuse pip (PEP 668, Homebrew's - V83 LOW 1): a venv outside the clone
INSTALL = ("python3 -m venv ~/mishmeret-demo-venv && ~/mishmeret-demo-venv/bin/pip install pytest && "
           "~/mishmeret-demo-venv/bin/python mishmeret/demo.py")
LANE_CHECK = '''import sys
# the demo's lane check: every file is every role's. A real project's says which files each role may change.
print("PASS")
'''
TEST = '''from app import greeting


def test_greeting():
    assert greeting() == "hello"
'''


def pytest_found():
    return importlib.util.find_spec("pytest") is not None


def say(text=""):
    print(text, flush=True)


def step(title):
    say(f"\n== {title}")


def run(cmd, env, cwd=None, stdin=None):
    r = subprocess.run(cmd, cwd=cwd, env=env, input=stdin, capture_output=True, text=True, timeout=300)
    return r.returncode, (r.stdout + r.stderr).rstrip()


def must(cmd, env, cwd=None):
    rc, out = run(cmd, env, cwd)
    if rc:
        raise SystemExit(f"the demo stopped: {' '.join(cmd)} gave rc {rc}:\n{out}")
    return out


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def build(tmp):
    """The throwaway project: its Mishmeret checkout and pin, a main clone set up by setup_project.py, the Board and
    landing parts added to the config it wrote, a builder's worktree. Returns the paths and the environment."""
    home, checkout, main, tree = (os.path.join(tmp, n) for n in ("home", "mishmeret", "book", "book-builder"))
    os.makedirs(home)
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": home, "MISHMERET_DIR": checkout,
           "TMPDIR": tmp, "GIT_AUTHOR_NAME": "demo", "GIT_AUTHOR_EMAIL": "placeholder@example.org",
           "GIT_COMMITTER_NAME": "demo", "GIT_COMMITTER_EMAIL": "placeholder@example.org", "GIT_CONFIG_NOSYSTEM": "1",
           "PYTHONDONTWRITEBYTECODE": "1"}       # the pin links the clone's mishmeret/: no __pycache__ there (V84 NIT 1)
    sha = must(["git", "-C", ROOT, "rev-parse", "HEAD"], env)
    # the pin: this checkout's own mishmeret/ - a link, so the clone's .git records no worktree (condition 7)
    os.makedirs(os.path.join(checkout, ".pins", sha))
    os.symlink(HERE, os.path.join(checkout, ".pins", sha, "mishmeret"))
    os.makedirs(os.path.join(main, "tests"))
    with open(os.path.join(main, "app.py"), "w", encoding="utf-8") as fh:
        fh.write('def greeting():\n    return "hello"\n')
    with open(os.path.join(main, "tests", "test_app.py"), "w", encoding="utf-8") as fh:
        fh.write(TEST)
    must(["git", "init", "-q", "-b", "main", main], env)
    must(["git", "-C", main, "add", "."], env)
    must(["git", "-C", main, "commit", "-q", "-m", "the throwaway project"], env)

    step("1. setup_project.py writes the project's guard (without --write it says the same and writes nothing);\n"
         "   the git steps it lists after are the demo's own here")
    say(must([sys.executable, os.path.join(HERE, "setup_project.py"), main, "--project", "demo", "--operator",
              OPERATOR, "--role", f"{BUILDER}={tree}", "--write"], env))
    path = os.path.join(main, ".mishmeret", "config.json")
    with open(path, encoding="utf-8") as fh:
        cfg = json.load(fh)
    port = free_port()
    # the Board and landing parts, beside what setup_project.py wrote; config.py reads them when each runs
    for r, (light, dark) in zip(cfg["roles"], (("#9a7f2e", "#bfa66e"), ("#3d8590", "#73aab2"))):
        r.update(short=r["name"], colour="", page_light=light, page_dark=dark, corner=True, tmux=False)  # no tmux pane
    cfg.update(board_dir=os.path.join(tmp, "board"), board_port=port, page_order=[OPERATOR, BUILDER],
               budget={"warn_percent": 80},
               land={"planned": OPERATOR, "verifier": OPERATOR, "lane_check": ".claude/lane_check.py",
                     "gate_sets": {"landing": ["tests/"]}, "gate_env": {}, "hand_run": {}})
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=2)
    with open(os.path.join(main, ".claude", "lane_check.py"), "w", encoding="utf-8") as fh:
        fh.write(LANE_CHECK)
    must(["git", "-C", main, "add", "."], env)
    must(["git", "-C", main, "commit", "-q", "-m", "Mishmeret's role guard, its Board and its landing"], env)
    must(["git", "-C", main, "worktree", "add", "-q", "-b", BUILDER, tree], env)
    env["MISHMERET_CONFIG"] = path
    say(f"the project: {main}\nthe builder's worktree: {tree}\nthe Board's record: {cfg['board_dir']}")
    return main, tree, env, port


def guard(main, tree, env):
    """The project's PreToolUse hook, run as Claude Code runs it: the event on stdin, the builder its role."""
    step("2. the role guard, as the builder's session meets it (.claude/hooks/role_guard.py, the event on stdin)")
    calls = [("Bash", {"command": "git status"}, "reads its own worktree"),
             ("Bash", {"command": "git push origin main"}, "pushes"),
             ("Edit", {"file_path": os.path.join(main, "app.py"), "old_string": "hello", "new_string": "hi"},
              "edits the main tree"),
             ("Bash", {"command": "git commit --no-verify -am change"}, "commits around the landing")]
    for tool, given, what in calls:
        event = {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": given, "cwd": tree,
                 "agent_type": BUILDER, "session_id": "demo"}
        rc, out = run([sys.executable, os.path.join(main, ".claude", "hooks", "role_guard.py")], env, tree,
                      json.dumps(event))
        said = "let through" if rc == 0 else f"REFUSED - {out.splitlines()[0] if out else ''}"
        say(f"  the builder {what}: {tool} {given.get('command') or given.get('file_path')}\n    rc {rc}, {said}")


def landing(main, tree, env):
    step("3. a landing: the builder's change committed in its worktree, then landed on main through the gate")
    if not pytest_found():
        say(f"  skipped: the gate runs pytest, which this Python ({sys.executable}) does not have. To see it:\n"
            f"    {INSTALL}")
        return
    with open(os.path.join(tree, "app.py"), "w", encoding="utf-8") as fh:
        fh.write('def greeting():\n    return "hello"   # the builder\'s change\n')
    msg = os.path.join(os.path.dirname(tree), "message.txt")
    with open(msg, "w", encoding="utf-8") as fh:
        fh.write("builder: a comment on greeting\n")
    lenv = dict(env, CLAUDE_CODE_AGENT=BUILDER)
    land = os.path.join(HERE, "land.py")
    say(f"  main before: {must(['git', '-C', main, 'log', '--oneline', '-1'], env)}")
    for cmd in (["commit", BUILDER, "code", "-F", msg, "app.py", "--tests", "tests/"], ["land", BUILDER, "code"]):
        rc, out = run([sys.executable, land, *cmd], lenv, tree)
        say(f"  land.py {' '.join(cmd[:3])} ...: rc {rc}\n" + "\n".join("    " + line for line in out.splitlines()))
        if rc:
            return
    say(f"  main after: {must(['git', '-C', main, 'log', '--oneline', '-1'], env)}")


def board(tmp, env, port, wait):
    step("4. the Board: its page on this machine alone, a message sent and its row read")
    log = open(os.path.join(tmp, "server.log"), "w")
    server = subprocess.Popen([sys.executable, os.path.join(HERE, "board_server.py"), "--port", str(port)], env=env,
                              stdout=log, stderr=subprocess.STDOUT)
    try:
        url = f"http://127.0.0.1:{port}/"
        for _ in range(50):
            try:
                urllib.request.urlopen(url, timeout=1).close()
                break
            except OSError:
                time.sleep(0.1)
        b = os.path.join(HERE, "board.py")
        say("  " + must([sys.executable, b, "send", "--role", BUILDER, "--to", OPERATOR, "--text",
                         "QUESTION: is the landing what you wanted?"], env).splitlines()[0])
        say("  the operator's inbox:\n" + "\n".join("    " + line for line in
                                                   must([sys.executable, b, "inbox", "--role", OPERATOR], env).splitlines()))
        say(f"  the page: {url} (the guard's refusals above are on it too)")
        if wait:
            input("  open it in a browser; Enter ends the demo ")
    finally:
        server.terminate()
        server.wait(timeout=10)
        log.close()


def main(argv=None):
    ap = argparse.ArgumentParser(prog="demo.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("--no-wait", action="store_true", help="end at once, not when Enter is pressed")
    ap.add_argument("--keep", action="store_true", help="keep the temporary folder, and say where it is")
    a = ap.parse_args(argv)
    tmp = os.path.realpath(tempfile.mkdtemp(prefix="mishmeret-demo-"))
    try:
        main_tree, tree, env, port = build(tmp)
        guard(main_tree, tree, env)
        landing(main_tree, tree, env)
        board(tmp, env, port, not a.no_wait)
    finally:
        if a.keep:
            say(f"\nkept: {tmp}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    say("\nThe demo is done. TUTORIAL.md goes on from here.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
