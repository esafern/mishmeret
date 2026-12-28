"""A role run by pi (notes/PLAN-PI-ROLE.md): mishmeret/pi_guard.ts under pi itself, with a scripted provider (tests/pi:
a fake OpenAI-compatible server on 127.0.0.1, no model) giving pi fixed tool calls in a throwaway project whose own
config guards it and whose own hook shim records what it judged. Skipped only where `pi` is not on PATH, and saying so
(girsa-architect's Q4)."""
import json
import os
import shlex
import shutil
import socket
import subprocess
import sys
import time

import pytest

from conftest import PKG, project_config, write_project
from test_fence import Project, place  # noqa: F401 (place is a fixture)

HERE = os.path.dirname(os.path.abspath(__file__))
PI = shutil.which("pi")
pytestmark = pytest.mark.skipif(not PI, reason="pi is not on PATH: the guard extension is tested only where pi runs")
# the project's own hook, as a project's shim: the config its CLAUDE_PROJECT_DIR names, the guard run on the event -
# and what it was given recorded, so a test sees which hook judged and where
HOOK = """import json, os, subprocess, sys
event = sys.stdin.read()
with open(os.environ["HOOK_LOG"], "a", encoding="utf-8") as fh:
    fh.write(json.dumps({"project": os.environ.get("CLAUDE_PROJECT_DIR"), "event": json.loads(event)}) + "\\n")
env = dict(os.environ, MISHMERET_CONFIG=os.path.join(os.environ["CLAUDE_PROJECT_DIR"], ".claude", "mishmeret.json"))
sys.exit(subprocess.run([sys.executable, %r], input=event, text=True, env=env).returncode)
""" % os.path.join(PKG, "role_guard.py")


def project(root, hook=True):
    """A throwaway project at `root`: its config guards it (its main tree is a git repository), and its hook shim."""
    write_project(root)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    if hook:
        os.makedirs(os.path.join(root, ".claude", "hooks"), exist_ok=True)
        with open(os.path.join(root, ".claude", "hooks", "role_guard.py"), "w", encoding="utf-8") as fh:
            fh.write(HOOK)
    return str(root)


def pi_run(tmp_path, proj, script, *extra, role="ex-builder", agent_env="ex-operator", more=(), first_body=False,
           sessions=None, fenced=None):
    """pi's tool results, in the script's order, for `script` run in `proj` with the guard extension (and `extra`);
    `sessions`, a folder where pi keeps its session file (else --no-session); `fenced`, fence.py's words before pi,
    whose session is then kept in the role's own home."""
    port = socket.socket()
    port.bind(("127.0.0.1", 0))
    number = port.getsockname()[1]
    port.close()
    (tmp_path / "script.json").write_text(json.dumps(script), encoding="utf-8")
    log = tmp_path / "server.log"
    log.write_text("")
    server = subprocess.Popen([sys.executable, "-I", os.path.join(HERE, "pi", "fake_server.py"), str(number),
                               str(tmp_path / "script.json"), str(log)])
    try:
        time.sleep(0.5)
        args = [*(["/usr/bin/env", *shlex.split(fenced)] if fenced else []),
                PI, "-p", "--no-extensions", "--no-skills", "--no-context-files", "--no-mcp", "--offline",
                *(["--session-dir", str(sessions)] if sessions else [] if fenced else ["--no-session"]),
                "-e", os.path.join(HERE, "pi", "fake.ts"), "-e", os.path.join(PKG, "pi_guard.ts")]
        for e in extra:
            args += ["-e", e]
        args += ["--provider", "fake", "--model", "fake-chat", "--name", "ex-builder"] + list(more)
        args += ["--role", role] if role else []
        env = {k: v for k, v in os.environ.items() if not k.startswith("MISHMERET_")}
        # a folder of pi's own: a fence closes the reviewer's, and pi locks its settings there
        env.update(PI_CODING_AGENT_DIR=str(tmp_path / "agent"),
                   FAKE_PORT=str(number), HOOK_LOG=str(tmp_path / "hook.log"), CLAUDE_CODE_AGENT=agent_env,
                   PROBE_TOOL_FILE=str(tmp_path / "probe_tool_ran"))
        out = subprocess.run(args + ["go"], cwd=proj, env=env, capture_output=True, text=True,
                             stdin=subprocess.DEVNULL, timeout=120)
    finally:
        server.kill()
        server.wait()
    rows = [json.loads(line) for line in log.read_text().splitlines()]
    assert out.returncode == 0 and rows, (out.returncode, out.stderr[-800:])
    return rows[-1]["results"] if not first_body else rows[0]["body"]


def test_the_guard_extension_judges_each_pi_tool_call_by_the_projects_own_hook(tmp_path):
    proj = project(tmp_path / "proj")
    outside = tmp_path / "outside"
    outside.mkdir()
    script = [["bash", {"command": "echo ok-from-pi"}],
              ["bash", {"command": "git push origin main"}],
              ["write", {"path": "x.txt", "content": "into the main tree"}],
              ["write", {"path": str(outside / "ok.md"), "content": "fine\n"}],
              ["write", {"path": str(outside / "late.md"), "content": "at 10:3x\n"}],
              ["edit", {"path": str(outside / "ok.md"), "edits": [{"oldText": "fine", "newText": "finer"},
                                                                  {"oldText": "\n", "newText": " at 10:3x\n"}]}],
              ["bash", {"command": "echo pwd=$(pwd -P) sid=${PI_SESSION_ID:-none} role=$MISHMERET_ROLE "
                                   "agent=$CLAUDE_CODE_AGENT"}],
              ["probe_tool", {}]]
    results = pi_run(tmp_path, proj, script, os.path.join(HERE, "pi", "extra_tool.ts"))
    assert len(results) == len(script), results
    echo, push, main_write, ok, late, edit, env_line, probe = results
    assert echo.strip() == "ok-from-pi", echo
    assert "pushing is the operator's" in push, push
    assert "this file is in the main tree" in main_write and not (tmp_path / "proj" / "x.txt").exists(), main_write
    # a write's content and an edit's text reach the time rule (girsa-verifier's LOW 1); an edit is blocked whole
    assert (outside / "ok.md").read_text() == "fine\n", ok
    assert "leaves a minute as x" in late and not (outside / "late.md").exists(), late
    assert "leaves a minute as x" in edit and (outside / "ok.md").read_text() == "fine\n", edit
    # the role in bash's environment over the one pi was started with; pi's ctx arrived (its session id); the folder
    # bash ran in is the one the guard judged (girsa-verifier's NOTE 1)
    real = os.path.realpath(proj)
    assert env_line.strip().startswith(f"pwd={real} sid=") and " sid=none" not in env_line, env_line
    assert env_line.strip().endswith("role=ex-builder agent=ex-builder"), env_line    # both names (config.ROLE_VARS)
    assert "is a tool it does not know" in probe and "probe_tool" in probe, probe
    assert not (tmp_path / "probe_tool_ran").exists()
    # every judged call reached the project's own hook, CLAUDE_PROJECT_DIR the folder pi started in (its LOW 2), as the
    # session's role; the bash that printed its folder was judged at that folder
    judged = [json.loads(line) for line in (tmp_path / "hook.log").read_text().splitlines()]
    # (the edit's two edits each judged: the first passes, the second is refused)
    assert [j["event"]["tool_name"] for j in judged] == ["Bash", "Bash", "Write", "Write", "Write", "Edit", "Edit",
                                                         "Bash"], judged
    assert [j["event"]["tool_input"]["new_string"] for j in judged[5:7]] == ["finer", " at 10:3x\n"], judged[5:7]
    assert all(j["project"] == proj and j["event"]["agent_type"] == "ex-builder" for j in judged), judged
    assert os.path.realpath(judged[-1]["event"]["cwd"]) == real, judged[-1]


def test_pi_read_goes_to_the_guard_and_a_sensitive_path_is_not_read(tmp_path):
    """The guard keys (notes/PLAN-GUARD-KEYS.md; mishmeret-architect's condition 11): pi's `read` reaches the project's
    hook as Read with its path, `~` the home folder, so a path `guard.sensitive_paths` lists is blocked under pi too; any
    other file is read. The `~` path names a file that does not exist (matched by its name), so no real file is read. A
    `file://` path is the file pi opens by it, in a write too; one that pi cannot read is blocked."""
    proj = project(tmp_path / "proj")
    secret, plain = tmp_path / "secret.json", tmp_path / "plain.txt"
    secret.write_text('{"token": "dummy"}')
    plain.write_text("plain-text-here")
    absent = f".mishmeret-test-absent-{os.getpid()}.json"
    cfg = project_config(proj)
    write_project(proj, guard=dict(cfg["guard"], sensitive_paths=[str(secret), "~/" + absent]))
    results = pi_run(tmp_path, proj, [["read", {"path": str(secret)}], ["read", {"path": "~/" + absent}],
                                      ["read", {"path": str(plain)}],
                                      ["read", {"path": secret.as_uri().replace("secret", "%73ecret")}],
                                      ["write", {"path": secret.as_uri(), "content": "x"}],
                                      ["read", {"path": plain.as_uri()}], ["read", {"path": "file://%zz/x"}]])
    blocked, tilde, ok, url, url_write, url_ok, bad = results
    assert "[sensitive]" in blocked and "dummy" not in blocked, blocked
    assert "[sensitive]" in url and "[sensitive]" in url_write and "dummy" in secret.read_text(), (url, url_write)
    assert "plain-text-here" in url_ok and "nothing runs" in bad, (url_ok, bad)
    assert "[sensitive]" in tilde, tilde
    assert "plain-text-here" in ok, ok
    judged = [json.loads(line)["event"] for line in (tmp_path / "hook.log").read_text().splitlines()]
    assert [(j["tool_name"], j["tool_input"]["file_path"]) for j in judged] == [
        ("Read", str(secret)), ("Read", os.path.join(os.path.expanduser("~"), absent)), ("Read", str(plain)),
        ("Read", str(secret)), ("Write", str(secret)), ("Read", str(plain))], judged


def test_no_role_is_judged_as_no_role_and_no_hook_runs_nothing(tmp_path):
    proj = project(tmp_path / "proj")
    script = [["bash", {"command": "echo ok"}], ["bash", {"command": "git push origin main"}]]
    echo, push = pi_run(tmp_path, proj, script, role="")
    assert echo.strip() == "ok" and "pushing is the operator's" in push and "started without a role" in push, push
    bare = project(tmp_path / "bare", hook=False)
    (tmp_path / "hook.log").unlink(missing_ok=True)
    echo, = pi_run(tmp_path, bare, [["bash", {"command": "echo should-not-run"}]])
    assert "should-not-run" not in echo and echo.strip(), echo                     # fail closed: no hook, no command


def test_the_shipped_skills_reach_pi_by_their_tree(tmp_path):
    """notes/PLAN-SHIPPED-SKILLS.md: pi reads a skill by an explicit `--skill` path, trusted or not, as agents.sh's pi
    line gives the shipped ones (measured on 2026-11-23: a link in .agents/skills/ is not read untrusted). Each shipped
    skill's description is in pi's first request, once."""
    proj = project(tmp_path / "proj")
    body = pi_run(tmp_path, proj, [], more=("--skill", os.path.join(PKG, "skills")), first_body=True)
    for name in sorted(os.listdir(os.path.join(PKG, "skills"))):
        head = open(os.path.join(PKG, "skills", name, "SKILL.md"), encoding="utf-8").read().split("---")[1]
        said = head.split("description: ", 1)[1].split("\n")[0][:60].replace("'", "&apos;")    # pi's list escapes it
        assert said in body, name
    assert body.count("<name>mishmeret-landing</name>") == 1, "each shipped skill once"


# THE PROJECT'S HOOKS, ITS PRESENCE AND ITS REQUESTS UNDER pi (notes/PLAN-PI-FIRST-CLASS.md, items 2-4): each hook the
# project's .claude/settings.json names run by pi_guard.ts on pi's matching event, with Claude Code's fields; the
# presence written while the session runs and removed at its end; a request for another session answered "stale", one
# made while the session works answered "busy" (sent and words: measured interactive, notes/pi-first-class/measured.md)
RECORD = """import json, sys
ev = json.loads(sys.stdin.read())
with open(%r, "a", encoding="utf-8") as fh:
    fh.write(json.dumps(ev) + "\\n")
if ev["hook_event_name"] == "PostToolUse":
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "A BUDGET NOTE"}}))
"""


def test_the_projects_hooks_run_under_pi_and_its_presence_and_requests_are_kept(tmp_path):
    proj = project(tmp_path / "proj")
    # the presence folder and its parent missing at the start, as a project's first pi start finds them (the live case's HIGH 1)
    rec, log, there = tmp_path / "record.py", tmp_path / "events.jsonl", tmp_path / ".night" / "pi-sessions"
    rec.write_text(RECORD % str(log), encoding="utf-8")
    hook = lambda: [{"hooks": [{"type": "command", "command": f"{sys.executable} {rec}"}]}]
    hooks = {ev: hook() for ev in ("SessionStart", "UserPromptSubmit", "Stop", "SessionEnd")}
    hooks["PostToolUse"] = [{"matcher": "Bash", "hooks": hook()[0]["hooks"]}, {"matcher": "Write", "hooks": [
        {"type": "command", "command": "echo never >> " + str(tmp_path / "unmatched")}]},
        # #170: a PostToolUse hook's exit 2 shows its stderr to the model, as Claude Code does (a failing draft check);
        # an exit 1's stderr is the user's alone there, so not the model's here
        {"matcher": "Bash", "hooks": [{"type": "command", "command": "echo 'A FAILING DRAFT' >&2; exit 2"},
                                      {"type": "command", "command": "echo 'NOT FOR THE MODEL' >&2; exit 1"}]}]
    (tmp_path / "proj" / ".claude" / "settings.json").write_text(json.dumps({"hooks": hooks}), encoding="utf-8")
    me, req = there / "ex-builder.json", there / "ex-builder.request"
    ask = lambda rid, sid: ("python3 -c 'import json, sys; json.dump({\"id\": sys.argv[1], \"session\": sys.argv[2], "
                            f"\"kind\": \"command\", \"text\": \"hi\"}}, open(sys.argv[3], \"w\"))' {rid} {sid} {req}; "
                            # answered, or dropped, before it is taken away: at the next tick, or later on a slow machine
                            f"for i in $(seq 300); do [ -e {req} ] || break; sleep 0.1; done; "
                            f"cat {there / ('ex-builder.answer.' + rid)}")
    script = [["bash", {"command": f"cat {me}"}],
              ["bash", {"command": ask("r1", "another-session")}],
              ["bash", {"command": ask("r2", f"$(python3 -c 'import json; print(json.load(open(\"{me}\"))[\"sessionId\"])')")}],
              # an id that is no plain word names no answer file: dropped, never answered
              ["bash", {"command": ask("..%2Fx", "another-session").replace("cat ", "ls ")}]]
    shown, stale, busy, odd = pi_run(tmp_path, proj, script, more=("--presence", str(there)))
    assert "No such file" in odd and sorted(p.name for p in there.iterdir()) == \
        ["ex-builder.answer.r1", "ex-builder.answer.r2"], (odd, list(there.iterdir()))
    seen = json.loads(shown.split("\n")[0])
    assert (seen["role"], seen["status"], seen["pid"] != os.getpid(), seen["sessionId"] != "") == \
        ("ex-builder", "busy", True, True), seen
    assert "A BUDGET NOTE" in shown, shown                          # a PostToolUse hook's additionalContext reaches pi
    assert "A FAILING DRAFT" in shown and "NOT FOR THE MODEL" not in shown, shown     # #170: exit 2's stderr, alone
    assert json.loads(stale.split("\n")[0]) == {"id": "r1", "answer": "stale"}, stale
    assert json.loads(busy.split("\n")[0]) == {"id": "r2", "answer": "busy"}, busy
    events = [json.loads(line) for line in log.read_text().splitlines()]
    names = [e["hook_event_name"] for e in events]
    assert names == ["SessionStart", "UserPromptSubmit"] + ["PostToolUse"] * 4 + ["Stop", "SessionEnd"], names
    start, prompt, post, stop, end = events[0], events[1], events[2], events[6], events[7]
    assert start["source"] == "startup" and start["runner"].startswith("pi 1.") and start["agent_type"] == "ex-builder"
    assert start["session_id"] == seen["sessionId"] and all(e["session_id"] == seen["sessionId"] for e in events)
    assert prompt["prompt"] == "go" and (post["tool_name"], post["tool_input"]["command"]) == ("Bash", f"cat {me}")
    assert stop["last_assistant_message"] == "done" and end["last_assistant_message"] == "done", (stop, end)
    assert not (tmp_path / "unmatched").exists() and not me.exists() and not req.exists()   # removed at its end


def test_a_compaction_in_a_pi_run_steers_the_brief_in_whole_before_the_next_call(tmp_path, monkeypatch):
    """notes/PLAN-BRIEF-HOOK.md item 6 (mishmeret-architect's conditions 2, 4, 5, 10): pi compacts between two tool
    calls of one run (the fake provider reports the context past pi's threshold), runs the project's SessionStart hooks
    with source `compact`, and steers what they say into the next request of the same run - whole at about 58,000
    characters (twice the largest brief on record), its last line in it, as the time line's own message - in pi's
    session file a custom_message, "mishmeret-hook", not displayed (condition 5). A start
    hands nothing back. An idle compaction starts no turn: the brief comes with the next prompt. Real pi, a fake
    provider, a stand-in hook."""
    proj = project(tmp_path / "proj")
    said = tmp_path / "said.py"
    said.write_text("import json, sys\nev = json.loads(sys.stdin.read())\n"
                    f"open({str(tmp_path / 'fired.txt')!r}, 'a').write(ev.get('source', '') + '\\n')\n"
                    "if ev['hook_event_name'] == 'SessionStart' and ev.get('source') == 'compact' "
                    "and ev.get('runner', '').startswith('pi '):\n"         # as board_hook reads pi's: no cap
                    "    text = 'BRIEF-FIRST-LINE\\n' + ''.join(f'rule {i:05d} of a placeholder brief, kept plain.\\n'"
                    " for i in range(1450)) + 'BRIEF-LAST-LINE'\n"
                    "    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', "
                    "'additionalContext': text}}))\n", encoding="utf-8")
    (tmp_path / "proj" / ".claude" / "settings.json").write_text(json.dumps({"hooks": {"SessionStart": [{"hooks": [
        {"type": "command", "command": f"{sys.executable} {said}"}]}]}}), encoding="utf-8")
    monkeypatch.setenv("FAKE_PROMPT_TOKENS", "99000")
    # a run this small has nothing older than pi's 20,000 kept tokens to cut: keepRecentTokens 1, in an agent folder of
    # the test's own (pi 1.10.0 did not read it from the project's .pi/settings.json here)
    (tmp_path / "agent").mkdir()
    (tmp_path / "agent" / "settings.json").write_text(json.dumps({"compaction": {"keepRecentTokens": 1}}),
                                                      encoding="utf-8")
    pi_run(tmp_path, proj, [["bash", {"command": "echo one"}], ["bash", {"command": "echo two"}]],
           sessions=tmp_path / "sessions")
    fired = (tmp_path / "fired.txt").read_text().split()
    assert fired.count("compact") == 1, fired
    # ITS FORM IN PI'S SESSION FILE (condition 5; #1119 LOW 1): the time line's own kind, hidden from the screen
    kept = [json.loads(line) for f in (tmp_path / "sessions").rglob("*.jsonl")
            for line in f.read_text(encoding="utf-8").splitlines()]
    entries = [e for e in kept if "BRIEF-FIRST-LINE" in json.dumps(e)]
    assert [(e["type"], e.get("customType"), e.get("display"), e["content"].endswith("BRIEF-LAST-LINE"))
            for e in entries] == [("custom_message", "mishmeret-hook", False, True)], entries
    bodies = [json.loads(json.loads(line)["body"]) for line in (tmp_path / "server.log").read_text().splitlines()]
    calls = [b for b in bodies if "tools" in b]
    texts = [json.dumps(b["messages"]) for b in calls]
    assert len(calls) == 3 and "BRIEF-FIRST-LINE" not in texts[0], len(calls)        # the start's: nothing
    brief = next(m for m in calls[1]["messages"] if "BRIEF-FIRST-LINE" in json.dumps(m))
    content = brief["content"] if isinstance(brief["content"], str) else "".join(c.get("text", "")
                                                                                 for c in brief["content"])
    assert brief["role"] == "user" and len(content) > 57_000 and content.endswith("BRIEF-LAST-LINE"), len(content)
    assert "echo two" not in texts[1] or texts[1].index("BRIEF-FIRST-LINE") < texts[1].index("echo two")
    # AN IDLE COMPACTION STARTS NO TURN (condition 4): between two prompts, the brief waits for the second
    monkeypatch.delenv("FAKE_PROMPT_TOKENS")
    (tmp_path / "fired.txt").unlink()
    pi_run(tmp_path, proj, [], os.path.join(HERE, "pi", "compact_at_input.ts"), more=("first",))
    assert (tmp_path / "fired.txt").read_text().split().count("compact") == 1
    bodies = [json.loads(json.loads(line)["body"]) for line in (tmp_path / "server.log").read_text().splitlines()]
    calls = [json.dumps(b["messages"]) for b in bodies if "tools" in b]
    assert len(calls) == 2 and "BRIEF-FIRST-LINE" not in calls[0], len(calls)      # "first", then "go": no third
    assert calls[1].index("BRIEF-LAST-LINE") < calls[1].rindex('"go"'), calls[1][-300:]


def test_a_compaction_in_a_pi_run_steers_in_the_shared_core_and_the_brief(tmp_path, monkeypatch):
    """notes/PLAN-BRIEF-CORE.md's measure (THE HOOK'S OUTPUT): the two entries setup_project.py writes, `--core` and
    `--brief`, run by pi at a compaction inside a run - pi runs every SessionStart entry, its matcher unread - steer
    the core, the role's kind section and its brief into the next request, each under its own heading; at the start,
    nothing. Real pi, a fake provider, this tree's board_hook.py in a copy with a placeholder core."""
    import shutil
    pkg = tmp_path / "mishmeret"
    shutil.copytree(PKG, pkg, ignore=shutil.ignore_patterns("__pycache__", "skills", "briefs"))  # the shipped core out
    (pkg / "briefs").mkdir()
    (pkg / "briefs" / "core.md").write_text("CORE-FIRST-LINE: a placeholder core rule.\n", encoding="utf-8")
    (pkg / "briefs" / "builder.md").write_text("BUILDER-LINE: a placeholder builder rule.\n", encoding="utf-8")
    proj = project(tmp_path / "proj")
    (tmp_path / "proj" / ".claude" / "roles").mkdir()
    (tmp_path / "proj" / ".claude" / "roles" / "ex-builder.md").write_text("BRIEF-LINE: the builder's own.\n",
                                                                           encoding="utf-8")
    hook = f"{sys.executable} {pkg / 'board_hook.py'}"
    (tmp_path / "proj" / ".claude" / "settings.json").write_text(json.dumps({"hooks": {"SessionStart": [
        {"matcher": "compact", "hooks": [{"type": "command", "command": f"{hook} {mode}"}]}
        for mode in ("--core", "--brief")]}}), encoding="utf-8")
    monkeypatch.setenv("FAKE_PROMPT_TOKENS", "99000")
    (tmp_path / "agent").mkdir()
    (tmp_path / "agent" / "settings.json").write_text(json.dumps({"compaction": {"keepRecentTokens": 1}}),
                                                      encoding="utf-8")
    pi_run(tmp_path, proj, [["bash", {"command": "echo one"}], ["bash", {"command": "echo two"}]])
    bodies = [json.loads(json.loads(line)["body"]) for line in (tmp_path / "server.log").read_text().splitlines()]
    texts = [json.dumps(b["messages"]) for b in bodies if "tools" in b]
    assert len(texts) == 3 and "CORE-FIRST-LINE" not in texts[0] and "BRIEF-LINE" not in texts[0], len(texts)
    for said in ("The shared core, .claude/briefs/core.md, handed back whole after the compaction:",
                 "CORE-FIRST-LINE", "Your builder section, .claude/briefs/builder.md, handed back whole",
                 "BUILDER-LINE",
                 "Your brief, .claude/roles/ex-builder.md, handed back whole", "BRIEF-LINE"):
        assert said in texts[1], (said, texts[1][-600:])


def test_a_prompts_hook_text_reaches_the_pi_model(tmp_path):
    """notes/PLAN-TIME-AND-CORNERS.md, item 2 (mishmeret-verifier's V60 MEDIUM 1): what UserPromptSubmit says - the time
    line, the budget notice - was dropped under pi. Now it is in the first request pi sends, after the prompt, as a
    user message; not when the hook says nothing."""
    proj = project(tmp_path / "proj")
    said = tmp_path / "said.py"
    said.write_text("import json, sys\nev = json.loads(sys.stdin.read())\n"
                    "if ev['hook_event_name'] == 'UserPromptSubmit':\n"
                    "    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', "
                    "'additionalContext': 'Now: 2030-01-01 09:00'}}))\n", encoding="utf-8")
    settings = tmp_path / "proj" / ".claude" / "settings.json"
    settings.write_text(json.dumps({"hooks": {"UserPromptSubmit": [{"hooks": [
        {"type": "command", "command": f"{sys.executable} {said}"}]}]}}), encoding="utf-8")
    body = json.loads(pi_run(tmp_path, proj, [], first_body=True))
    users = [m for m in body["messages"] if m.get("role") == "user"]
    texts = [m["content"] if isinstance(m["content"], str) else " ".join(c.get("text", "") for c in m["content"])
             for m in users]
    assert texts[-2:] == ["go", "Now: 2030-01-01 09:00"], texts
    settings.write_text(json.dumps({"hooks": {}}), encoding="utf-8")
    body = json.loads(pi_run(tmp_path, proj, [], first_body=True))
    assert "Now: 2030" not in json.dumps(body["messages"])


def test_pi_works_inside_its_fence_from_its_own_home(tmp_path, place):
    """notes/PLAN-FENCE.md, items 8 and 10: a true pi, started by fence.py's own words, its project's hook letting all
    through, so that the fence alone refuses. Its session is in its home, and is read from there."""
    p = Project(place)
    with open(os.path.join(p.main, ".claude", "hooks", "role_guard.py"), "w", encoding="utf-8") as fh:
        fh.write("import sys\nsys.stdin.read()\n")
    here = f"{p.state}/pi-sessions"
    got = pi_run(tmp_path, p.main, [
        ["bash", {"command": f"echo a > {p.own}/a.txt && cat {here}/ex-builder.json"}],
        ["bash", {"command": f"echo off > {p.main}/.claude/settings.json"}],
        ["write", {"path": f"{p.main}/x.txt", "content": "x"}],
        ["write", {"path": f"{p.own}/a2.txt", "content": "x"}]], more=("--presence", here), fenced=p.words.stdout)
    assert '"status":"busy"' in got[0].replace(" ", "") and os.path.exists(f"{p.own}/a2.txt"), got
    assert "not permitted" in got[1] and "not permitted" in got[2] and not os.path.exists(f"{p.main}/x.txt"), got
    read = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import role_usage as r; "
                           "print(*r.pi_files())", PKG], cwd=p.main, env=p.env, capture_output=True, text=True)
    assert read.returncode == 0 and read.stdout.startswith(f"{p.home}/sessions/--"), read
    assert len(read.stdout.split()) == 1, read.stdout
