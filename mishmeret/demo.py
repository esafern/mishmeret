#!/usr/bin/env python3
"""See Mishmeret run, with no model, no tmux and no network but this machine's (message #83; notes/PLAN-VISITOR.md,
item 3). In a new temporary folder it builds a throwaway project, written by setup_project.py, and shows each step
as it runs: the role guard judging a builder's tool calls through the project's own hook, a landing through the
gate, and the Board on a free port.

    python3 mishmeret/demo.py [--no-wait] [--keep] [--showcase]

Nothing is written outside the folder: the project's Mishmeret checkout and pin, its home folder and its Board all
live in it, and it is removed at the end (--keep keeps it). The landing needs pytest in the Python that runs this;
without it, that step is skipped and said. --no-wait ends at once instead of keeping the Board open until Enter.
--showcase adds a verifier and an architect and a fictional working day on the throwaway project - messages, the
reviewer's questions, each role's corner - for a screenshot of a Board in use (notes/PLAN-DEMO-SHOWCASE.md)."""
import argparse
import importlib.util
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OPERATOR, BUILDER, VERIFIER, ARCHITECT = "operator", "builder", "verifier", "architect"
COLOURS = {OPERATOR: ("#9a7f2e", "#bfa66e"), BUILDER: ("#3d8590", "#73aab2"), VERIFIER: ("#4f8048", "#8fb487"),
           ARCHITECT: ("#4a6fa0", "#86a2c9")}       # each corner's light and dark page colours
# THE SHOWCASE'S DAY'S END, each role's corner: its state and its three lines (working on, just finished, next) - a
# working one runs busy under the stand-in (the verifier's NOTE 2, #861: one line of three read "not reported")
DAY_END = {BUILDER: ("working", "the locale option: translations loaded", "the option parsed",
                     "a test for an unknown locale"),
           VERIFIER: ("working", "checking the greeting's build at {build}", "READY TO LAND for the greeting's comment",
                      "the locale option, once built"),
           OPERATOR: ("idle", "watching the landings", "pinned main at {main}", "the next landing"),
           ARCHITECT: ("waiting-reviewer", "three questions for the reviewer", "the locale design note",
                       "the translations' layout, once answered")}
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


def build(tmp, showcase=False):
    """The throwaway project: its Mishmeret checkout and pin, a main clone set up by setup_project.py, the Board and
    landing parts added to the config it wrote, a builder's worktree. Returns the paths and the environment. The
    showcase's verifier and architect have their trees named, never made."""
    home, checkout, main, tree = (os.path.join(tmp, n) for n in ("home", "mishmeret", "book", "book-builder"))
    os.makedirs(home)
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": home, "MISHMERET_DIR": checkout,
           "TMPDIR": tmp, "MISHMERET_TEST_COPIES": os.path.join(tmp, "copies"), "GIT_AUTHOR_NAME": "demo",
           "GIT_AUTHOR_EMAIL": "placeholder@example.org",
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
    more = [a for r in (VERIFIER, ARCHITECT) for a in ("--role", f"{r}={main}-{r}")] if showcase else []
    say(must([sys.executable, os.path.join(HERE, "setup_project.py"), main, "--project", "demo", "--operator",
              OPERATOR, "--role", f"{BUILDER}={tree}", *more, "--write"], env))
    path = os.path.join(main, ".mishmeret", "config.json")
    with open(path, encoding="utf-8") as fh:
        cfg = json.load(fh)
    port = free_port()
    # the Board and landing parts, beside what setup_project.py wrote; config.py reads them when each runs
    for r in cfg["roles"]:
        light, dark = COLOURS[r["name"]]
        r.update(short=r["name"], colour="", page_light=light, page_dark=dark, corner=True, tmux=False)  # no tmux pane
    cfg.update(board_dir=os.path.join(tmp, "board"), board_port=port, budget={"warn_percent": 80},
               page_order=[BUILDER, VERIFIER, OPERATOR, ARCHITECT] if showcase else [OPERATOR, BUILDER],
               land={"planned": OPERATOR, "verifier": VERIFIER if showcase else OPERATOR,
                     "lane_check": ".claude/lane_check.py", "gate_sets": {"landing": ["tests/"]}, "gate_env": {},
                     "hand_run": {}})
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


def landing(main, tree, env, verifier=OPERATOR):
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
        if cmd[0] == "land":        # a code landing needs the verifier's READY TO LAND for its head, typed on the Board
            head = must(["git", "-C", tree, "rev-parse", "HEAD"], env)
            say(f"  the verifier{' (here the operator)' if verifier == OPERATOR else ''}: " + must(
                [sys.executable, os.path.join(HERE, "board.py"), "send", "--role", verifier, "--to", BUILDER, "--text",
                 "checked at its head", "--verdict", "READY TO LAND", "--head", head],
                dict(env, CLAUDE_CODE_AGENT=verifier)).splitlines()[0])
        rc, out = run([sys.executable, land, *cmd], lenv, tree)
        say(f"  land.py {' '.join(cmd[:3])} ...: rc {rc}\n" + "\n".join("    " + line for line in out.splitlines()))
        if rc:
            return
    say(f"  main after: {must(['git', '-C', main, 'log', '--oneline', '-1'], env)}")


def day(main, tree, env):
    """THE SHOWCASE'S WORKING DAY (notes/PLAN-DEMO-SHOWCASE.md, item 3): each step through board.py's own command, as
    the role that makes it. Fictional and neutral: the throwaway project's own words, its own heads."""
    step("4. the showcase's day: messages, the reviewer's questions and each corner, through board.py as each role")
    b = os.path.join(HERE, "board.py")
    # each story its own commit (the reviewer's Board #143 A): main's is the landed one; on the builder's tree, never
    # landed, the build the verifier checks, then the locale option still being built
    ids = {}
    for key, line in (("build", "the greeting's build"), ("head", "the locale option, begun")):
        with open(os.path.join(tree, "app.py"), "a", encoding="utf-8") as fh:
            fh.write(f"# {line}\n")
        must(["git", "-C", tree, "commit", "-q", "-am", f"builder: {line}"], env)
        ids[key] = must(["git", "-C", tree, "rev-parse", "--short", "HEAD"], env)
    head = ids["head"]

    def as_(role, *args):
        out = must([sys.executable, b, *args], dict(env, CLAUDE_CODE_AGENT=role) if role else env)
        say(f"  {role or 'the reviewer (relayed)'}: {out.splitlines()[0] if out else args[0]}")
        return re.search(r"#(\d+)", out).group(1) if out and re.search(r"#(\d+)", out) else None
    as_(BUILDER, "send", "--role", BUILDER, "--to", VERIFIER, "--text",
        f"REQUEST: a check of the greeting's locale option at {head}")
    answer = as_(VERIFIER, "send", "--role", VERIFIER, "--to", BUILDER, "--text",
                 "ANSWER: the locale option reads well; one test for an unknown locale, please")
    as_(BUILDER, "done", answer, "--role", BUILDER)
    for title, a, b_, rec in (
            ("Land the greeting refactor before or after the locale fix?", "A=Before | one change at a time",
             "B=After | one landing, one gate", "A"),
            ("Translations: one file, or one per language?", "A=One file | one place to look",
             "B=One per language | a translator edits one file", "B"),
            ("The greeting's default: English always, or the system's locale?", "A=English always | the same "
             "everywhere", "B=The system's locale | what each user reads", "B")):
        as_(ARCHITECT, "ask", "--role", ARCHITECT, "--title", title, "--option", a, "--option", b_, "--recommend", rec)
    named = as_(BUILDER, "ask", "--role", BUILDER, "--title", "Name the option --locale or --lang?",
                "--option", "A=--locale | the standard word", "--option", "B=--lang | shorter", "--recommend", "A")
    as_(None, "answer", named, "--answer", "A")
    # no plan: the page draws one only while no question is open (the verifier's NOTE 1, #861)
    words = dict(ids, main=must(["git", "-C", main, "rev-parse", "--short", "HEAD"], env))
    for role, (state, now, done, next_) in DAY_END.items():
        as_(role, "status", "--role", role, "--state", state, "--now", now.format(**words), "--done",
            done.format(**words), "--next", next_.format(**words))


def stand_in(tmp):
    """THE RUNNING ROLES (Board #72 A): a stand-in `claude` first on the server's PATH - the server's one way to learn
    which roles run is `claude agents --json` - each role a session, busy where its corner is working."""
    folder = os.path.join(tmp, "bin")
    os.makedirs(folder, exist_ok=True)
    rows = [{"name": r, "sessionId": f"showcase-{r}", "status": "busy" if s == "working" else "idle", "kind": "claude"}
            for r, (s, *_) in DAY_END.items()]
    with open(os.path.join(folder, "claude"), "w", encoding="utf-8") as fh:
        fh.write("#!/bin/sh\n# the showcase's stand-in for the running-sessions list: every role running\n"
                 f"cat <<'EOF'\n{json.dumps(rows)}\nEOF\n")
    os.chmod(os.path.join(folder, "claude"), 0o755)
    return folder


def board(tmp, env, port, wait, showcase=False):
    step(f"{5 if showcase else 4}. the Board: its page on this machine alone, a message sent and its row read")
    log = open(os.path.join(tmp, "server.log"), "w")
    senv = dict(env, PATH=stand_in(tmp) + os.pathsep + env["PATH"]) if showcase else env
    server = subprocess.Popen([sys.executable, os.path.join(HERE, "board_server.py"), "--port", str(port)], env=senv,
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
    ap.add_argument("--showcase", action="store_true", help="four roles and a fictional working day, for a screenshot")
    a = ap.parse_args(argv)
    tmp = os.path.realpath(tempfile.mkdtemp(prefix="mishmeret-demo-"))
    try:
        main_tree, tree, env, port = build(tmp, a.showcase)
        guard(main_tree, tree, env)
        landing(main_tree, tree, env, VERIFIER if a.showcase else OPERATOR)
        if a.showcase:
            day(main_tree, tree, env)
        board(tmp, env, port, not a.no_wait, a.showcase)
    finally:
        if a.keep:
            say(f"\nkept: {tmp}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    say("\nThe demo is done. TUTORIAL.md goes on from here.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
