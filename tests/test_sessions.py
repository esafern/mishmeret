"""The sessions: the night and morning runs, agents.sh, the resume finder, moved from Girsa's tests/test_pipeline_logic.py at 2aba11b0 (its history there). A placeholder project
(tests/conftest.py): its roles are Girsa's shapes under the prefix "ex-"."""
import json
import os
import re
import subprocess
import sys

import pytest

from conftest import PKG, REPO, TYPED, project_config, tty_of  # noqa: F401  (REPO: the placeholder project's root, written by the fixture)


def test_role_sessions_finds_each_roles_latest_session_for_agents_sh_resume(tmp_path, capsys, monkeypatch):
    """The reviewer, 2026-10-11: "build the agents.sh resume option". tools/role_sessions.py names each role's LATEST
    transcript (by its agent-setting record): resumable, "live" when that session is running - never an older one of
    a running role - or "none". Placeholder roles and ids."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_sessions", os.path.join(PKG, "role_sessions.py"))
    rs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rs)

    def transcript(sid, role, mtime):
        recs = [{"type": "custom-title", "customTitle": role or "x", "sessionId": sid}]
        if role:
            recs.append({"type": "agent-setting", "agentSetting": role, "sessionId": sid})
        recs.append({"type": "user", "message": {"role": "user", "content": "placeholder"}, "sessionId": sid})
        path = tmp_path / f"{sid}.jsonl"
        path.write_text("".join(json.dumps(r) + "\n" for r in recs), encoding="utf-8")
        os.utime(path, (mtime, mtime))

    transcript("aaaa-old", "role-a", 1000)
    transcript("aaaa-new", "role-a", 3000)          # role-a's latest: resumed
    transcript("bbbb-old", "role-b", 1000)
    transcript("bbbb-run", "role-b", 2000)          # role-b's latest is running: never fall back to bbbb-old
    transcript("cccc-none", None, 4000)             # a session with no role is no role's
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(tmp_path))   # the project's folder (the config's rule, audit items 5, 16)
    stub = tmp_path / "bin"
    stub.mkdir()

    def claude_prints(text):                        # `claude agents --json --all`, stubbed first on PATH
        (stub / "claude").write_text(f"#!/bin/sh\nprintf '%s' '{text}'\n", encoding="utf-8")
        (stub / "claude").chmod(0o755)
    monkeypatch.setenv("PATH", f"{stub}{os.pathsep}{os.environ['PATH']}")
    claude_prints(json.dumps([{"sessionId": "bbbb-run"}]))
    assert rs.main(["role-a", "role-b", "role-c"]) == 0
    rows = [line.split("\t") for line in capsys.readouterr().out.splitlines()]
    assert rows[0][:2] == ["role-a", "aaaa-new"]
    assert rows[1] == ["role-b", "live", "bbbb-run"]
    assert rows[2] == ["role-c", "none"]
    # the running sessions unreadable: said, nothing named, exit 3 - agents.sh starts nothing (mishmeret-architect's
    # condition 6 on one-live-reader; before, none counted as running)
    claude_prints("not json")
    assert rs.main(["role-b"]) == 3
    out = capsys.readouterr()
    assert out.out == "" and "could not read" in out.err


def test_a_session_is_told_to_the_scripts_in_plain_characters(tmp_path, monkeypatch, capsys):
    """notes/PLAN-PLAIN-WORDS.md: agents.sh puts what role_sessions.py says of a session in lines a shell reads. A
    transcript whose name is no session's id - quotes, spaces, signs, an option's dash first - is not resumed, however
    new, and the one with an id is; a running session's status, id and pid are three words of plain characters, so a
    space in one moves no other. True ones pass unchanged. Placeholder names."""
    import role_sessions as rs
    names = ["x; y; #", "x'y", "x$(y)", "x`y`", "x\ny", "x y", "--an-option", "-c", "x.y", "é", ""]
    for i, name in enumerate(["0a1b2c3d-0000-4000-8000-000000000001"] + names):
        path = tmp_path / f"{name}.jsonl"
        path.write_text(json.dumps({"type": "agent-setting", "agentSetting": "ex-builder"}) + "\n", encoding="utf-8")
        os.utime(path, (1000 + i, 1000 + i))
    found = rs.latest_sessions(map(str, tmp_path.glob("*.jsonl")), ["ex-builder"])
    assert found == {"ex-builder": ("0a1b2c3d-0000-4000-8000-000000000001", 1000)}, found
    rows = [{"name": "ex-builder", "status": "idle'; x #", "sessionId": "s 1$(y)`z`\n", "pid": "11 ;"}]
    monkeypatch.setattr(rs, "running", lambda: rows)
    assert rs.role_info("ex-builder") == "idlex s1yz 11"
    assert rs.main(["--running", "ex-builder"]) == 0 and capsys.readouterr().out == "idlex s1yz 11\n"
    rows[0] = {"name": "ex-builder", "status": "';", "sessionId": "", "pid": None}
    assert rs.role_info("ex-builder") == "- - -"
    rows[0] = {"name": "ex-builder", "status": "waiting_for-x", "sessionId": "0a1b-2c", "pid": 11}
    assert rs.role_info("ex-builder") == "waiting_for-x 0a1b-2c 11"


def test_the_night_run_does_not_land_a_role_waiting_for_another_roles_work(tmp_path, monkeypatch, capsys):
    """The reviewer, 2026-10-11: "night run should not have told the ver to land when it had work to do. it should not
    have been idle." The verifier's corner said it waited for the builder's build; the night run sent it /land anyway,
    and the builder's HANDOFF came 37 s later. board.py's `waiting_on` (and `waiting-for ROLE`) reads a corner's wait;
    agents-morning.sh asks it before /land and leaves a role waiting for a role still running. Placeholder board."""
    import importlib.util
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    spec = importlib.util.spec_from_file_location("board", os.path.join(PKG, "board.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    assert bd.waiting_on("ex-verifier") is None                          # no corner yet
    bd.set_status("ex-verifier", "waiting-agent", "ex-builder", "Waiting for a placeholder build")
    assert bd.waiting_on("ex-verifier") == "ex-builder"
    assert bd.main(["waiting-for", "ex-verifier"]) == 0 and capsys.readouterr().out.strip() == "ex-builder"
    bd.set_status("ex-verifier", now="still waiting, the words changed only")     # a text-only update keeps the wait
    assert bd.waiting_on("ex-verifier") == "ex-builder"
    bd.set_status("ex-verifier", "idle")
    assert bd.waiting_on("ex-verifier") is None
    assert bd.main(["waiting-for", "ex-verifier"]) == 0 and capsys.readouterr().out == ""
    # the night run asks it before /land, and lets a kept, left or closed role's wait go
    script = open(os.path.join(PKG, "agents-morning.sh"), encoding="utf-8").read()
    ask, land = script.index('board.py" waiting-for "$r"'), script.index('ask_in "$pane" "$FINISH_EXIT"')
    assert ask < land
    check = script[ask:land]
    for marker in ('"$NIGHT/$w.kept"', '"$NIGHT/$w.left"', '"$NIGHT/$w.closed"', "still running - not idle"):
        assert marker in check, marker


def test_every_alerts_title_names_the_projects_nickname():
    """notes/PLAN-WINDOW-TITLE.md item 3 (the verifier's LOW 2): each alert the session scripts show is titled by the
    project as a person reads it, $MM_NICKNAME, never its full name - the seven of agents.sh and agents-morning.sh. Read
    in the scripts: no test reaches three of them (a finished session told, a role outside its pane, the 06:00
    reminder); the night run's is run, in the test below."""
    titles = {}
    for name in ("agents.sh", "agents-morning.sh", "agents-lib.sh"):
        for n, line in enumerate(open(os.path.join(PKG, name), encoding="utf-8"), 1):
            if re.search(r"\balert\b", line) and re.search(r'"\$MM_\w+: ', line):
                titles[f"{name}:{n}"] = re.findall(r'"\$(MM_\w+): ', line)
    assert len(titles) == 7 and all(t == ["MM_NICKNAME"] for t in titles.values()), titles


def test_the_night_run_lands_a_role_under_the_limit_and_keeps_it_uncleared():
    """The reviewer, the Board #31, 2026-10-13: "c lower the limit to 200k so most times roles will be closed. if less
    than that - just land but not clear" (at 500,000 the operator was kept at 486,593 tokens, unlanded). Read from
    agents-morning.sh: the limit; a role under it is sent /land and marked land-only; each place that clears on "ready to
    clear" keeps a land-only role instead; a role so kept is not cleared on a later pass, and is looked at afresh once
    someone works with it again."""
    script = open(os.path.join(PKG, "agents-morning.sh"), encoding="utf-8").read()
    assert "CONTEXT_LIMIT=$MM_NIGHT_CONTEXT_LIMIT" in script
    under = script[script.index('if [ "${ctx:-0}" -lt "$CONTEXT_LIMIT" ]'):]
    under = under[:under.index("\n      fi\n")]
    # (typed, or sent to a pi role's extension: ask_in and close_in, notes/PLAN-PI-FIRST-CLASS.md, item 4)
    assert 'ask_in "$pane" "$FINISH_EXIT"' in under and '"$NIGHT/$r.land-only"' in under and "close_in" not in under
    # under the limit and over it, what is typed is the config's night.finish_exit_command - no name in the script
    assert script.count('ask_in "$pane" "$FINISH_EXIT"') == 2 and '"/land"' not in script and '"/finish' not in script
    clears = [i for i in range(len(script)) if script.startswith('close_in "$pane"', i)]
    assert len(clears) == 2, "a new place that clears must keep a land-only role too"
    for at in clears:                                                       # the check stands just before each
        assert 'if [ -e "$NIGHT/$r.land-only" ]; then keep_landed "$r"; continue; fi' in script[at - 300:at]
    assert '[ ! -e "$NIGHT/$r.landed-kept" ]' in script                    # kept after landing: not cleared next pass
    assert 'rm -f "$NIGHT/$r.kept" "$NIGHT/$r.landed-kept"' in script       # worked with again: looked at afresh


@pytest.mark.parametrize("kind", ["notice", "notice while waiting", "old notice", "no record", "landed"])
def test_the_night_run_does_not_take_a_land_answered_by_a_notice_for_a_landing(tmp_path, kind):
    """2026-10-30 and 10-31 (the Mishmeret audit's item 1, re-scoped by girsa-verifier): every role's /land was answered
    by a `<synthetic>` record, "You've hit your weekly limit", or left no record at all; the run read each as landed,
    typed the ask-ready sentence, and left it open. Now a notice is named in the night log and a transcript unchanged
    since /land is said not to have got it - neither asked to report back, nor, when the role waits, said to be asking
    you something (girsa-verifier's LOW 1: 2 of the 10-30 notices); a notice from BEFORE /land, the transcript changed
    after it, is no answer to it (LOW 2: on 10-31 three roles' newest assistant record was 10-30's notice) - that role,
    as a real landing, is asked to report back. A whole night run,
    not a dry one, behind stub claude, tmux, sleep, caffeinate and osascript: one role idle, its /land sent 20 minutes
    ago, its pane this test's parent process.
    SINCE 2026-11-10 (the reviewer, the first project's Board #183): what the run types and names is the config's
    night.finish_exit_command (the placeholder's /done-and-out), never a name written in the script; and THE RUN ENDS
    WHEN THE ROLES ARE CLOSED ("in the even [evening] after I'm idle I want the night run to exit and not restart") -
    four roles closed here, and no alert is shown, no Go waited for, no agents.sh started."""
    import datetime
    import time
    from conftest import write_project
    cfg = write_project(tmp_path, project="example-long-project-name", nickname="Ex")
    now = time.time()
    night = tmp_path / "scratch" / "state" / "night" / datetime.date.today().isoformat()
    night.mkdir(parents=True)
    (night / "ex-builder.land-sent").touch()
    os.utime(night / "ex-builder.land-sent", (now - 1200, now - 1200))
    def rec(kind_, at, **extra):
        stamp = datetime.datetime.fromtimestamp(now + at, datetime.timezone.utc).isoformat().replace("+00:00", "Z")
        return json.dumps({"type": kind_, "timestamp": stamp, **extra})
    notice = lambda at: rec("assistant", at, isApiErrorMessage=True, message={
        "model": "<synthetic>", "content": [{"type": "text", "text": "You've hit your weekly limit"}],
        "usage": {"input_tokens": 0, "output_tokens": 0}})
    records = [notice(-1300)] if kind == "old notice" else []
    records.append(rec("user", -1199, message={"role": "user", "content": "/land"}))
    if kind.startswith("notice"):
        records.append(notice(-1198))
    elif kind == "landed":
        records.append(rec("assistant", -1100, message={
            "model": "placeholder-model", "content": [{"type": "text", "text": "Landed."}],
            "usage": {"input_tokens": 10, "output_tokens": 5}}))
    transcript = tmp_path / "projects" / "the-project" / "s-1.jsonl"
    transcript.parent.mkdir(parents=True)
    transcript.write_text("\n".join(records if kind != "no record" else records[:0]) + "\n", encoding="utf-8")
    written = now - (1800 if kind == "no record" else 600)                 # before /land, or after it
    os.utime(transcript, (written, written))
    status = "waiting" if kind == "notice while waiting" else "idle"
    rows = json.dumps([{"name": "ex-builder", "status": status, "sessionId": "s-1", "pid": os.getpid()}])
    typed, shown = tmp_path / "typed.txt", tmp_path / "shown.txt"
    stubs = {"claude": f"if [ \"$1\" = agents ]; then echo '{rows}'; fi",
             "tmux": f"case \"$1\" in list-panes) echo '{os.getppid()} %1' ;; send-keys) {TYPED} >> '{typed}' ;; esac",
             "sleep": "exit 0", "caffeinate": "exit 0",
             "osascript": f"for a in \"$@\"; do printf '%s\\n' \"$a\"; done >> '{shown}'"}     # an argument a line
    (tmp_path / "bin").mkdir()
    for name, body in stubs.items():
        (tmp_path / "bin" / name).write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        (tmp_path / "bin" / name).chmod(0o755)
    env = dict(os.environ, MISHMERET_CONFIG=cfg, PATH=f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}")
    out = subprocess.run(["bash", os.path.join(PKG, "agents-morning.sh"), "--night"], env=env,
                         stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", timeout=60)
    log = (night / "log.txt").read_text(encoding="utf-8")
    assert out.returncode == 0, out.stdout + out.stderr + log
    sent = typed.read_text(encoding="utf-8") if typed.exists() else ""
    named = ("ex-builder: /done-and-out was answered by a notice, not a finish - You've hit your weekly limit - left "
             "open for you")
    asked = "ex-builder: finished without saying it is ready to clear - asked to report back"
    expected = {"notice": named, "notice while waiting": named, "old notice": asked,
                "no record": "ex-builder: its transcript has not changed since /done-and-out was typed - it did not "
                             "reach the session", "landed": asked}[kind]
    assert expected in log, log
    assert "stopped to ask you something" not in log and (named in log) == kind.startswith("notice"), log
    assert ("Has this session finished every step of /done-and-out?" in sent) == (expected == asked), sent
    assert "/land" not in sent + log, "no command's name is written in the script"
    assert (night / "ex-builder.left").exists()
    # the night's end: four roles closed - the count, and the run is over
    said = shown.read_text(encoding="utf-8") if shown.exists() else ""
    assert "4 closed and not started again - start them, each in its pane, with: bash agents.sh" in log, log
    assert "display alert" not in said and "iTerm" not in said and "agents.sh" not in said + sent, said
    # the alert's text is osascript's argument, whole, never spliced into its script (notes/PLAN-AUDIT-FIXES.md, item
    # 4: agents-lib.sh's `alert`, the night run's and agents.sh's one form)
    assert (named in said.splitlines()) == kind.startswith("notice"), said
    # its title the project's nickname, as a person reads it (notes/PLAN-WINDOW-TITLE.md item 3; the verifier's LOW 2)
    shown_alerts = said.count("display notification (item 1 of a) with title (item 2 of a)")
    assert shown_alerts and said.splitlines().count("Ex: the night run") == shown_alerts, said
    assert "display notification (item 1 of a) with title (item 2 of a)" in said or not said, said
    assert not (night / ".running").exists(), "the lock, with the run's process id in it, goes with the run"


@pytest.mark.parametrize("percent", [100, 60])
def test_the_night_run_sends_no_land_while_a_plan_window_is_at_its_limit(tmp_path, percent):
    """The Board's #118, A, with girsa-verifier's ANSWER: on 2026-10-30 the night run sent /land into five sessions at the
    weekly limit, and each answered with a notice. A window at its limit in the Board's usage record (board.usage(),
    which drops a window once its reset has passed): the role is named "not landed - limit" with the reset, and no
    /land typed - the first night run after the reset lands it. Under the limit, /land as before. A whole night run
    behind stubs (ioreg saying you are idle), one role idle 20 minutes, a placeholder Board."""
    import datetime
    import time
    from conftest import write_project
    cfg = write_project(tmp_path)
    now = time.time()
    night = tmp_path / "scratch" / "state" / "night" / datetime.date.today().isoformat()
    (tmp_path / "board").mkdir()
    (tmp_path / "board" / "usage.json").write_text(json.dumps({
        "seven_day": {"used_percentage": percent, "resets_at": int(now) + 86400}, "seen_at": int(now), "session": None}),
        encoding="utf-8")
    transcript = tmp_path / "projects" / "the-project" / "s-1.jsonl"
    transcript.parent.mkdir(parents=True)
    transcript.write_text(json.dumps({"type": "assistant", "timestamp": "2026-01-01T00:00:00Z", "message": {
        "model": "placeholder-model", "usage": {"input_tokens": 10}}}) + "\n", encoding="utf-8")
    os.utime(transcript, (now - 1200, now - 1200))
    rows = json.dumps([{"name": "ex-builder", "status": "idle", "sessionId": "s-1", "pid": os.getpid()}])
    typed = tmp_path / "typed.txt"
    stubs = {"claude": f"if [ \"$1\" = agents ]; then echo '{rows}'; fi",
             "tmux": f"case \"$1\" in list-panes) echo '{os.getppid()} %1' ;; send-keys) {TYPED} >> '{typed}' ;; esac",
             "ioreg": "echo '  \"HIDIdleTime\" = 9000000000000'", "sleep": "exit 0", "caffeinate": "exit 0",
             "osascript": "exit 0"}
    (tmp_path / "bin").mkdir()
    for name, body in stubs.items():
        (tmp_path / "bin" / name).write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        (tmp_path / "bin" / name).chmod(0o755)
    env = dict(os.environ, MISHMERET_CONFIG=cfg, PATH=f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}")
    env.pop("MISHMERET_BOARD_DIR", None)
    out = subprocess.run(["bash", os.path.join(PKG, "agents-morning.sh"), "--night"], env=env,
                         stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", timeout=60)
    log = (night / "log.txt").read_text(encoding="utf-8")
    assert out.returncode == 0, out.stdout + out.stderr + log
    sent = typed.read_text(encoding="utf-8") if typed.exists() else ""
    limited = "ex-builder: not finished - limit, the 7-day window, resets " in log
    assert limited == (percent == 100), log
    assert ("/done-and-out" in sent) == (percent < 100), sent      # the config's night.finish_exit_command
    if limited:
        assert "1 not finished for the plan's limit" in log, log


@pytest.mark.parametrize("kind", ["cleared", "worked"])
def test_the_night_run_sends_exit_not_land_to_a_pane_holding_only_a_clear(tmp_path, kind):
    """2026-11-04, the architect's finding: a pane cleared by hand and left open - its transcript the /clear alone, no
    assistant turn - was sent a whole /land ("its context could not be read"). Now it is sent /exit, never /land, and
    counted closed; a session with an assistant turn is sent /land as before. A whole night run behind stubs (ioreg
    saying you are idle; claude listing the role until /exit is typed), one role idle 20 minutes."""
    import datetime
    import time
    from conftest import write_project
    cfg = write_project(tmp_path)
    now = time.time()
    night = tmp_path / "scratch" / "state" / "night" / datetime.date.today().isoformat()
    (tmp_path / "board").mkdir()
    records = [{"type": "custom-title", "customTitle": "ex-builder", "sessionId": "s-1"},
               {"type": "user", "isMeta": True, "message": {"role": "user", "content": "<local-command-caveat>"}},
               {"type": "user", "message": {"role": "user", "content": "<command-name>/clear</command-name>"}}]
    if kind == "worked":
        records.append({"type": "assistant", "timestamp": "2026-01-01T00:00:00Z", "message": {
            "model": "placeholder-model", "usage": {"input_tokens": 10}}})
    transcript = tmp_path / "projects" / "the-project" / "s-1.jsonl"
    transcript.parent.mkdir(parents=True)
    # compact, as Claude Code writes its transcripts (girsa-verifier's MEDIUM 1 on f4edc08: 273 of 438 real ones hold
    # `"type":"assistant"`, none the spaced form); the limit tests keep json.dumps's spaced form, so each half of the
    # guard's ` ?` has a test
    transcript.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in records), encoding="utf-8")
    os.utime(transcript, (now - 1200, now - 1200))
    rows = json.dumps([{"name": "ex-builder", "status": "idle", "sessionId": "s-1", "pid": os.getpid()}])
    typed = tmp_path / "typed.txt"
    stubs = {"claude": f"if [ \"$1\" = agents ]; then grep -qs /exit '{typed}' && echo '[]' || echo '{rows}'; fi",
             "tmux": f"case \"$1\" in list-panes) echo '{os.getppid()} %1' ;; send-keys) {TYPED} >> '{typed}' ;; esac",
             "ioreg": "echo '  \"HIDIdleTime\" = 9000000000000'", "sleep": "exit 0", "caffeinate": "exit 0",
             "osascript": "exit 0"}
    (tmp_path / "bin").mkdir()
    for name, body in stubs.items():
        (tmp_path / "bin" / name).write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        (tmp_path / "bin" / name).chmod(0o755)
    env = dict(os.environ, MISHMERET_CONFIG=cfg, PATH=f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}")
    env.pop("MISHMERET_BOARD_DIR", None)
    out = subprocess.run(["bash", os.path.join(PKG, "agents-morning.sh"), "--night"], env=env,
                         stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", timeout=60)
    log = (night / "log.txt").read_text(encoding="utf-8")
    assert out.returncode == 0, out.stdout + out.stderr + log
    sent = typed.read_text(encoding="utf-8") if typed.exists() else ""
    assert ("/done-and-out" in sent) == (kind == "worked") and ("/exit" in sent) == (kind == "cleared"), sent
    assert ("ex-builder: its pane holds only a /clear - nothing to finish; /exit" in log) == (kind == "cleared"), log
    if kind == "cleared":
        assert "ex-builder: not running - closed by this run (cleared, then /exit)" in log, log


def test_the_night_run_can_be_skipped_without_turning_it_off(tmp_path):
    """The reviewer, 2026-10-21: "give me a clean way to tell it not to run w/o turning it off". --skip-tonight holds
    today's run, --skip every run, --resume removes both; a held run ends before it looks at anything (a dry run in a
    placeholder folder: no dry-run folder made)."""
    import datetime
    import subprocess
    from conftest import write_project
    night = tmp_path / "scratch" / "state" / "night"
    cfg = write_project(tmp_path)
    def run(*args, dry=False):
        env = dict(os.environ, MISHMERET_CONFIG=cfg, **({"MISHMERET_NIGHT_DRY_RUN": "1"} if dry else {}))
        return subprocess.run(["bash", os.path.join(PKG, "agents-morning.sh"), *args], env=env, capture_output=True,
                              text=True, encoding="utf-8", timeout=30)
    for hold, file in (("--skip-tonight", f"skip-{datetime.date.today().isoformat()}"), ("--skip", "skip")):
        assert run(hold).returncode == 0 and (night / file).exists(), hold
        held = run("--night", dry=True)
        assert held.returncode == 0 and f"skipped: {night / file}" in held.stdout, held.stdout + held.stderr
        assert not list(night.glob("dry-*")), "a held run looked at the roles"
        assert run("--resume").returncode == 0 and not (night / file).exists(), hold
    # A RUN ALREADY GOING stops at its next look (ex-verifier's LOW on 7ba22ad8): the loop's first line reads the files
    script = open(os.path.join(PKG, "agents-morning.sh"), encoding="utf-8").read()
    loop = script.index("  while :; do\n", script.index('if [ "${1:-}" = "--night" ]'))
    first = [l.strip() for l in script[loop:].split("\n")[1:4] if not l.strip().startswith("#")][0]
    assert first.startswith('if f=$(skip_file "$RUN_DATE"); then') and first.endswith("break; fi"), first   # the end runs
    # TYPED AFTER MIDNIGHT: a run going since the evening before is held by its own date's file too
    (night / "2026-01-01" / ".running").mkdir(parents=True)
    assert "going since 2026-01-01 18:00 stops" in run("--skip-tonight").stdout and (night / "skip-2026-01-01").exists()
    assert run("--resume").returncode == 0 and not list(night.glob("skip-*")), "--resume removes every dated hold"


@pytest.mark.parametrize("script", ["agents.sh", "agents-morning.sh"])
def test_a_start_script_with_no_project_named_says_where_to_run_it(tmp_path, script):
    """Two runs of 2026-11-05, both Mishmeret's scripts run directly, not through the project's own: (1) in Mishmeret's
    folder, refused with "the project's Mishmeret config cannot be read" - not saying where to run it from; (2) from the
    project's folder, where it read the project's config, exported it to every role it started with no mark that
    Mishmeret had set it - so the project's shim in a role's worktree kept the main clone's config - and ran Mishmeret's
    checkout, not the commit the project pins. With no config named (MISHMERET_CONFIG unset: no shim, no person set it),
    a start script now stops before anything, saying to run the project's own script from its folder. Placeholder
    projects in git repositories, a stub tmux recording what it would pass to the roles' panes."""
    record = tmp_path / "tmux-env.txt"
    stub = tmp_path / "bin"
    stub.mkdir()
    (stub / "tmux").write_text(f"#!/bin/sh\nenv | grep '^MISHMERET_CONFIG' >> '{record}'\nexit 0\n", encoding="utf-8")
    (stub / "tmux").chmod(0o755)
    env = {k: v for k, v in os.environ.items() if k not in ("MISHMERET_CONFIG", "MISHMERET_CONFIG_BY_SHIM", "CLAUDE_PROJECT_DIR")}
    env["PATH"] = f"{stub}{os.pathsep}{env['PATH']}"
    from conftest import write_project
    project, bare = tmp_path / "project", tmp_path / "no-config"
    for repo in (project, bare):
        repo.mkdir()
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
    write_project(project)
    for where in (project, bare):           # (2), and (1): a repository with no project config, as Mishmeret's was
        out = subprocess.run(["bash", os.path.join(PKG, script)], cwd=where, env=env, capture_output=True, text=True,
                             stdin=subprocess.DEVNULL, timeout=60)
        assert out.returncode == 1 and f"run the project's own {script} from its folder" in out.stderr, \
            (where.name, out.returncode, out.stderr)
        assert not record.exists(), f"tmux reached from {where.name}: {record.read_text()}"
    # a config named by hand (a test's placeholder project, a person who means it) still runs
    named = subprocess.run(["bash", os.path.join(PKG, "agents.sh")], cwd=bare, env=dict(env, MISHMERET_CONFIG=str(project / ".claude" / "mishmeret.json")),
                           capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
    assert named.returncode == 0 and record.read_text().startswith("MISHMERET_CONFIG="), (named.stderr, record.read_text())


def test_a_role_starts_with_no_project_config_inherited(tmp_path):
    """girsa-architect's answer 2 on notes/PLAN-START-SCRIPTS.md: a pane's shell holds the tmux server's environment -
    a config there, unmarked, was kept by the shim in every role's worktree (2026-11-05). agents.sh types each role's
    start with both variables dropped, so its own shim sets its own. A fresh start behind a stub tmux (no session
    running) recording what is typed into each pane; the config named by hand, as R leaves it."""
    typed = tmp_path / "typed.txt"
    stub = tmp_path / "bin"
    stub.mkdir()
    (stub / "tmux").write_text("#!/bin/sh\ncase \"$1\" in has-session) exit 1 ;; new-session|split-window) echo %1 ;;"
                               f" send-keys) {TYPED} >> '{typed}' ;; esac\nexit 0\n", encoding="utf-8")
    (stub / "tmux").chmod(0o755)
    env = dict(os.environ, PATH=f"{stub}{os.pathsep}{os.environ['PATH']}", TERM="dumb")
    out = subprocess.run(["bash", os.path.join(PKG, "agents.sh")], env=env, capture_output=True, text=True,
                         stdin=subprocess.DEVNULL, timeout=60)
    starts = [line for line in typed.read_text().splitlines() if "claude --agent" in line]
    assert out.returncode == 0 and len(starts) == 5, (out.returncode, out.stderr, starts)
    assert all("&& env -u MISHMERET_CONFIG -u MISHMERET_CONFIG_BY_SHIM claude --agent ex-" in s for s in starts), starts
    assert '$CLEAN $(door "$2")$(woken)${inside}claude --resume $goes' in open(os.path.join(PKG, "agents.sh"), encoding="utf-8").read(), "the resume too"
    # THE FRESH LINE, the longest a Claude Code role is typed into a shell, under MAX_CANON's 1,024 bytes
    # (notes/PLAN-SESSION-FAULTS.md): its text from agents.sh, a long placeholder folder, what woke it. A fenced role's
    # and a resumed one's, which says why in words, are read from a file (tests/test_restart.py reads the second there)
    src = open(os.path.join(PKG, "agents.sh"), encoding="utf-8").read()
    fresh = re.search(r'line="(cd .\$DIR. && \$CLEAN \$\(door "\$2"\)\$\(woken\)\$\{inside\}claude --agent .*?)"\n', src).group(1)
    assert 'if [ -n "$inside$goes" ]; then from_file "$1" "$2" "$line"' in src
    line = (fresh.replace('$(effort_of "$2")', "--effort xhigh").replace("${inside}", "")
            .replace("$(woken)", "MISHMERET_WOKEN='" + "w" * 200 + "' ")
            .replace('$(door "$2")', "MISHMERET_DOOR='" + "d" * 103 + "' ")      # the longest path a socket has
            .replace("$DIR", "/home/placeholder/work/" + "p" * 40)
            .replace("$CLEAN", "env -u MISHMERET_CONFIG -u MISHMERET_CONFIG_BY_SHIM")
            .replace("$2", "placeholder-project-operator"))
    assert "$" not in line and len(line.encode()) < 1024, (len(line.encode()), line)
    # AN AGENT FILE THAT NAMES NO EFFORT GIVES NO --effort (notes/PLAN-KNOWN-GAPS.md, item 10): a bare one took the next
    # word as its value - at --resume, the prompt. ex-builder's names one; the others have no agent file at all.
    from conftest import write_project
    cfg = write_project(tmp_path / "p")
    (tmp_path / "p" / ".claude" / "agents").mkdir()
    (tmp_path / "p" / ".claude" / "agents" / "ex-builder.md").write_text("---\nname: ex-builder\neffort: high\n---\n",
                                                                         encoding="utf-8")
    typed.unlink()
    out = subprocess.run(["bash", os.path.join(PKG, "agents.sh")], env=dict(env, MISHMERET_CONFIG=cfg), capture_output=True,
                         text=True, stdin=subprocess.DEVNULL, timeout=60)
    starts = [line for line in typed.read_text().splitlines() if "claude --agent" in line]
    assert out.returncode == 0 and len(starts) == 5, (out.returncode, out.stderr, starts)
    assert [s.split("claude ")[1] for s in starts if "ex-builder" in s] == ["--agent ex-builder --name ex-builder "
                                                                           "--effort high Enter"], starts
    assert not [s for s in starts if "--effort" in s and "ex-builder" not in s], starts


def test_a_role_run_by_pi_starts_with_the_guard_extension_and_no_other(tmp_path):
    """notes/PLAN-PI-ROLE.md: a role whose config names `runner: pi` is typed into its pane as pi with Mishmeret's guard
    extension and no other (`--no-extensions`, girsa-verifier's NOTE 3), `--role` and `--name` its own, its effort as
    --thinking, its agent file appended, its initialPrompt the first message; started fresh at --resume; and, with the
    extension file missing (girsa-architect's Q4), not started at all, the pane saying why. Behind a stub tmux recording
    what is typed; a claude role's line is as before."""
    import shutil
    from conftest import project_config
    typed = tmp_path / "typed.txt"
    stub = tmp_path / "bin"
    stub.mkdir()
    (stub / "tmux").write_text("#!/bin/sh\ncase \"$1\" in has-session) exit 1 ;; new-session|split-window) echo %1 ;;"
                               f" send-keys) {TYPED} >> '{typed}' ;; esac\nexit 0\n", encoding="utf-8")
    (stub / "tmux").chmod(0o755)
    root = tmp_path / "p"
    (root / ".claude" / "agents").mkdir(parents=True)
    cfg = project_config(root)
    next(r for r in cfg["roles"] if r["name"] == "ex-builder")["runner"] = "pi"
    cfg["transcripts"] = {"claude": cfg.pop("claude_projects"), "pi": str(root / "pi")}
    (root / ".claude" / "mishmeret.json").write_text(json.dumps(cfg), encoding="utf-8")
    (root / ".claude" / "agents" / "ex-builder.md").write_text(
        "---\nname: ex-builder\nmodel: opus\neffort: high\ninitialPrompt: \"Read `BRIEF.md` in full: it's the brief.\"\n"
        "---\nBody.\n", encoding="utf-8")
    (root / ".claude" / "commands").mkdir()
    for name in ("finish.md", "finish-and-exit.md", "notes.txt"):
        (root / ".claude" / "commands" / name).write_text("Finish.\n", encoding="utf-8")
    env = dict(os.environ, PATH=f"{stub}{os.pathsep}{os.environ['PATH']}", TERM="dumb",
               MISHMERET_CONFIG=str(root / ".claude" / "mishmeret.json"))
    run = lambda script, *mode: subprocess.run(["bash", script, *mode], env=env, capture_output=True, text=True,
                                               stdin=subprocess.DEVNULL, timeout=60)
    # each shipped skill by its own path, as the config's parts take them - this config has every part, so all
    # (notes/PLAN-SKILLS-REACH.md; a guard-only config's are in test_setup_project.py)
    shipped = " ".join(f"--skill {PKG}/skills/mishmeret-{n}" for n in ("landing", "sessions", "status-report",
                                                                       "push-and-pin", "review", "mutations"))
    state = root / "scratch" / "state"

    def typed_lines():
        """Each line typed, a pi start's `. '<file>'` given as the file's line (notes/PLAN-SESSION-FAULTS.md) - and
        every line typed under MAX_CANON, 1,024 bytes (V144 NOTE 2: 1,023 arrives, 1,024 does not)."""
        lines = typed.read_text().splitlines()
        for line in lines:
            assert len(line.removeprefix("send-keys -t %1 ").removesuffix(" Enter").encode()) < 1024, line
        sourced = [re.fullmatch(r"(send-keys -t \S+ )\. '([^']+)'( Enter)", line) for line in lines]
        assert all(m.group(2) == str(state / "start-ex-builder.sh") for m in sourced if m), lines
        return [m.group(1) + open(m.group(2), encoding="utf-8").read().rstrip("\n") + m.group(3) if m else line
                for m, line in zip(sourced, lines)]
    for mode in ((), ("--resume",)):
        typed.write_text("")
        out = run(os.path.join(PKG, "agents.sh"), *mode)
        lines = typed_lines()
        assert any(re.fullmatch(r"send-keys -t \S+ \. '[^']+' Enter", t) for t in typed.read_text().splitlines()), \
            "the pi start is typed as the file's short line"
        pi_line = [line for line in lines if " pi --" in line]
        assert out.returncode == 0 and len(pi_line) == 1, (mode, out.stderr, lines)
        # the line is pi_start.py's (notes/PLAN-PI-FIRST-CLASS.md, item 1): the agent file's model and effort, the
        # file appended, each command file a prompt template, the skills, the presence folder, the first message
        cmds = " ".join(f"--prompt-template {root}/.claude/commands/{n}" for n in ("finish-and-exit.md", "finish.md"))
        assert (f"&& env -u MISHMERET_CONFIG -u MISHMERET_CONFIG_BY_SHIM pi --no-extensions --name ex-builder "
                f"--role ex-builder -e {PKG}/pi_guard.ts --model opus --thinking high --append-system-prompt "
                f"{root}/.claude/agents/ex-builder.md {cmds} {shipped} --presence {root}/scratch/state/pi-sessions "
                f"'Read `BRIEF.md` in full: it'\\''s the brief.' Enter") in pi_line[0], pi_line
        assert not [line for line in lines if "claude --" in line and "ex-builder" in line], lines
        assert len([line for line in lines if "claude --" in line]) == 4, lines          # the others, by Claude Code
    # a project's own skill is given to pi by its own path; the mishmeret-* links agents.sh made are not (no skill twice:
    # girsa-verifier's NOTE 2 on notes/PLAN-SHIPPED-SKILLS.md)
    (root / ".claude" / "skills" / "own-skill").mkdir()
    (root / ".claude" / "skills" / "own-skill" / "SKILL.md").write_text("---\nname: own-skill\n---\n", encoding="utf-8")
    typed.write_text("")
    run(os.path.join(PKG, "agents.sh"))
    pi_line = [line for line in typed_lines() if " pi --" in line]
    assert f"{shipped} --skill {root}/.claude/skills/own-skill --presence" in pi_line[0], pi_line
    assert pi_line[0].count("--skill") == shipped.count("--skill") + 1, pi_line
    # WHAT WOKE IT IS PLAIN CHARACTERS on either runner's line, since a shell reads it (Board #161 A)
    typed.write_text("")
    env["WOKEN"] = "message #7'; x \"$(y)`z`\\\n&|<>"
    run(os.path.join(PKG, "agents.sh"))
    starts = [line for line in typed_lines() if " pi --" in line or "claude --agent" in line]
    assert len(starts) == 5 and all("BY_SHIM MISHMERET_WOKEN='message #7 x yz' " in line for line in starts), starts
    del env["WOKEN"]
    # NEVER TWO SESSIONS UNDER ONE NAME (mishmeret-architect's condition 18): a Claude Code session named ex-builder
    # still running - a SendMessage would reach it, not the pi role - and the pi role is not started, its pane saying
    # why; the others are started as before
    (stub / "claude").write_text("#!/bin/sh\n[ \"$1\" = agents ] && echo '[{\"name\": \"ex-builder\", \"sessionId\": "
                                 "\"old\", \"pid\": 4242, \"status\": \"idle\", \"kind\": \"interactive\"}]'\nexit 0\n",
                                 encoding="utf-8")
    (stub / "claude").chmod(0o755)
    typed.write_text("")
    out = run(os.path.join(PKG, "agents.sh"))
    lines = typed_lines()
    assert not [line for line in lines if " pi --" in line], lines
    assert [line for line in lines if "ex-builder: not started - a session named ex-builder is running (idle, pid 4242)"
            in line], lines
    (stub / "claude").unlink()
    # the extension missing from the tree agents.sh runs from: that role is not started, and its pane says why
    copy = tmp_path / "mishmeret"
    shutil.copytree(PKG, copy, ignore=shutil.ignore_patterns("pi_guard.ts", "__pycache__"))
    typed.write_text("")
    out = run(str(copy / "agents.sh"))
    lines = typed_lines()
    assert out.returncode == 0 and not [line for line in lines if " pi --" in line], lines
    assert [line for line in lines if "ex-builder: not started - its runner is pi, and the guard extension" in line], lines


def test_agents_sh_links_the_shipped_skills_and_only_ever_a_link(tmp_path):
    """notes/PLAN-SHIPPED-SKILLS.md: at each start agents.sh links each skill of the tree it runs from into the
    project's .claude/skills/ - an older link replaced, a mishmeret-* link to a skill no longer shipped removed
    (girsa-verifier's LOW 1 on the plan), and a file or folder of the project's own left as it is, said so
    (girsa-architect's Q2: only a link). Behind a stub tmux, in a placeholder project."""
    from conftest import write_project
    stub = tmp_path / "bin"
    stub.mkdir()
    (stub / "tmux").write_text("#!/bin/sh\ncase \"$1\" in has-session) exit 1 ;; new-session|split-window) echo %1 ;; esac\n"
                               "exit 0\n", encoding="utf-8")
    (stub / "tmux").chmod(0o755)
    root = tmp_path / "p"
    cfg = write_project(root)
    skills = root / ".claude" / "skills"
    skills.mkdir()
    elsewhere = tmp_path / "an-older-pin"
    (elsewhere / "mishmeret-landing").mkdir(parents=True)
    (skills / "mishmeret-landing").symlink_to(elsewhere / "mishmeret-landing")         # an older pin's: replaced
    (skills / "mishmeret-retired").symlink_to(elsewhere / "mishmeret-landing")         # no longer shipped: removed
    (skills / "mishmeret-sessions").mkdir()                                           # the project's own: left
    (skills / "mishmeret-old-folder").mkdir()                                         # not a link: left
    (skills / "mishmeret-a-file").write_text("the project's own\n", encoding="utf-8")  # nor a file
    env = dict(os.environ, PATH=f"{stub}{os.pathsep}{os.environ['PATH']}", TERM="dumb", MISHMERET_CONFIG=cfg)
    out = subprocess.run(["bash", os.path.join(PKG, "agents.sh")], env=env, capture_output=True, text=True,
                         stdin=subprocess.DEVNULL, timeout=60)
    assert out.returncode == 0, out.stderr
    shipped = sorted(os.listdir(os.path.join(PKG, "skills")))
    assert shipped == ["mishmeret-landing", "mishmeret-mutations", "mishmeret-push-and-pin", "mishmeret-review",
                       "mishmeret-sessions", "mishmeret-status-report"]
    for name in shipped:
        if name != "mishmeret-sessions":
            assert (skills / name).is_symlink(), name
            assert os.path.realpath(skills / name) == os.path.realpath(os.path.join(PKG, "skills", name)), name
    assert not os.path.lexists(skills / "mishmeret-retired"), "a link to a skill no longer shipped is removed"
    assert (skills / "mishmeret-old-folder").is_dir() and not (skills / "mishmeret-old-folder").is_symlink()
    assert (skills / "mishmeret-a-file").read_text(encoding="utf-8") == "the project's own\n"
    assert (skills / "mishmeret-sessions").is_dir() and not (skills / "mishmeret-sessions").is_symlink()
    assert "mishmeret-sessions is the project's own - left as it is" in out.stdout, out.stdout
    assert "mishmeret-retired is no longer shipped - its link removed" in out.stdout, out.stdout


def test_the_agents_scripts_share_one_clone_one_role_list_and_one_pane_lookup():
    """The duplication audit's E26 (the reviewer, Board #82 A, 2026-10-26: the scripts in the operator's lane): agents.sh
    and agents-morning.sh each kept the role list, the clone, the session-to-pane lookup and the transcript lookup, and
    with the clone set the night run read one clone while its Go started the roles, through agents.sh, in another. Both
    source agents-lib.sh; it alone holds them and reads the project's config - named by the project's shim or by hand,
    never guessed from the current folder. The Go itself went on 2026-11-10 (the night run starts nothing), and with
    it the new window that had to be given the config and the shim's mark."""
    read = lambda name: open(os.path.join(PKG, name), encoding="utf-8").read()
    lib, start, night = read("agents-lib.sh"), read("agents.sh"), read("agents-morning.sh")
    source = '. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/agents-lib.sh"'
    assert source in start and source in night
    assert 'MM_CFG=$(python3 "$HERE/config.py" --shell)' in lib and 'DIR="$MM_ROOT"' in lib
    assert '[ -n "${MISHMERET_CONFIG:-}" ] ||' in lib and "MISHMERET_CONFIG:-$DIR" not in lib, "no config guessed, none set"
    for copy in ("ROLES=", "\nDIR=\"", 'role_sessions.py" --running', 'role_usage.py" transcript',
                 "config.py --shell"):
        assert copy in lib, copy
        assert copy not in start and copy not in night, f"a second copy of {copy!r}"
    # the pane of a process is term.sh's, as every terminal step (girsa-verifier, on notes/PLAN-TERMINAL-ADAPTER.md:
    # agents-lib.sh's pane_of_pid moved there, no second copy)
    term = read("term.sh")
    assert "term_pane_of_pid() {" in term and '-F \'#{pane_pid} #{pane_id}\'' in term
    assert not [t for t in (lib, start, night) if "pane_of_pid() {" in t or "#{pane_pid}" in t]
    for gone in ("create window", "Go starts", 'buttons {\\"Not today\\"', 'agents.sh" --restart'):
        assert gone not in night, f"the night run and the morning run start nothing: {gone!r}"
    # ONE HOME FOR THE CLOSING SENTENCE'S RULE (girsa-architect, 2026-11-10): role_usage.py's, asked by the night run
    # (said_ready, agents-lib.sh's) and by the Stop hook - no second copy of the transcript reader in the shell
    asks = '"$HERE/role_usage.py" closing '
    assert lib.count(asks) == 1 and asks not in night + start and "said_ready " in night and "READY_END" not in night
    assert "role_usage.closing(" in read("finish_hook.py")


def test_the_morning_run_counts_a_role_idle_once_its_turn_has_ended(tmp_path):
    """0NA, 2026-10-26: agents-morning.sh's morning wait counted a role busy while `claude agents` called it busy only
    for a background task of its own (the operator's keep-alive loop, a `board.py wait`), though its turn had ended - so
    the wait could not end. The Board (1e318c4a) reads role_usage.turn_ended; agents-lib.sh's
    role_state does the same, and the morning's states() reads it. A stub `claude` and placeholder transcripts."""
    import subprocess
    bin_dir, tx = tmp_path / "bin", tmp_path / "tx"
    bin_dir.mkdir()
    tx.mkdir()
    rows = [{"name": "ex-builder", "status": "busy", "sessionId": "ended", "pid": 1},
            {"name": "ex-verifier", "status": "busy", "sessionId": "open", "pid": 2},
            {"name": "ex-architect", "status": "busy", "sessionId": "none", "pid": 3},
            {"name": "ex-ui-steward", "status": "idle", "sessionId": "idle", "pid": 4}]
    stub = bin_dir / "claude"
    stub.write_text("#!/bin/sh\ncat <<'EOF'\n" + json.dumps(rows) + "\nEOF\n", encoding="utf-8")
    stub.chmod(0o755)
    closing = {"type": "system", "subtype": "turn_duration"}
    for sid, recs in (("ended", ({"type": "user"}, {"type": "assistant"}, closing)), ("open", (closing, {"type": "user"}))):
        (tx / f"{sid}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs), encoding="utf-8")
    env = dict(os.environ, MISHMERET_TRANSCRIPTS=str(tx), PATH=f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    lib = os.path.join(PKG, "agents-lib.sh")
    out = subprocess.run(["bash", "-c", f'. "{lib}"; for r in $ROLES; do echo "$r $(role_state "$r")"; done'], env=env,
                         capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert out.returncode == 0, out.stderr
    assert sorted(out.stdout.split("\n")[:5]) == ["ex-architect busy",    # busy, no transcript: unknown is not ended
                                                   "ex-builder idle",       # busy, its turn ended: idle
                                                   "ex-operator absent",
                                                   "ex-ui-steward idle",
                                                   "ex-verifier busy"], out.stdout   # busy, a prompt after the close
    morning = open(os.path.join(PKG, "agents-morning.sh"), encoding="utf-8").read()
    assert 'echo "$r $(role_state "$r")"' in morning, "the morning's states() reads role_state"


def test_the_morning_run_starts_the_roles_when_none_is_running(tmp_path):
    """The reviewer, 2026-10-27: "agents_morning should just call agents when appr. [appropriate] rather than tell me to
    do it" - after a restart of the Mac, with none of the five running, it said "Start them with: bash agents.sh" and
    stopped. It now runs plain agents.sh itself (never --restart) - at step 1 only: gone during step 2's landing, the
    roles stopped without landing, and the run stops naming --resume rather than start fresh sessions over them
    (ex-verifier's LOW on c524fb2e). A stub `claude` (five idle until its `update`, then none), stub tmux and sleep,
    and a placeholder agents.sh in a temporary clone."""
    import subprocess
    from conftest import write_project
    (tmp_path / "bin").mkdir()
    cfg = write_project(tmp_path)
    stub = tmp_path / "bin" / "claude"
    stub.write_text("#!/bin/sh\necho '[]'\n", encoding="utf-8")
    stub.chmod(0o755)
    (tmp_path / "agents.sh").write_text('echo "placeholder agents.sh ran with: [$*]"\n', encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k != "TMUX"}           # not inside the roles' own tmux session
    env.update(MISHMERET_CONFIG=cfg, PATH=f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}")
    out = subprocess.run(["bash", os.path.join(PKG, "agents-morning.sh")], env=env, stdin=subprocess.DEVNULL,
                         capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "starting them: bash agents.sh" in out.stdout and "placeholder agents.sh ran with: []" in out.stdout, out.stdout
    # A PROJECT OF FOUR ROLES, none running, is started too (the Mishmeret audit's item 2: `-eq 5` sent it on to step 2)
    from conftest import project_config
    four = tmp_path / "four"
    roles = [dict(r, tmux=False, colour="") if r["short"] == "architect" else r for r in project_config(four)["roles"]]
    env4 = dict(env, MISHMERET_CONFIG=write_project(four, roles=roles))
    (four / "agents.sh").write_text('echo "placeholder agents.sh ran with: [$*]"\n', encoding="utf-8")
    out = subprocess.run(["bash", os.path.join(PKG, "agents-morning.sh")], env=env4, stdin=subprocess.DEVNULL,
                         capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert out.returncode == 0 and "starting them: bash agents.sh" in out.stdout, out.stdout + out.stderr
    # ALL FIVE IDLE AT STEP 1, NONE AFTER STEP 2'S `claude update`: a stop that names --resume, agents.sh not run
    rows = json.dumps([{"name": r, "status": "idle", "sessionId": "-", "pid": 1} for r in
                       ("ex-operator", "ex-builder", "ex-verifier", "ex-ui-steward", "ex-architect")])
    stub.write_text(f"#!/bin/sh\nif [ \"$1\" = update ]; then touch '{tmp_path / 'updated'}'; exit 0; fi\n"
                    f"if [ -e '{tmp_path / 'updated'}' ]; then echo '[]'; else echo '{rows}'; fi\n", encoding="utf-8")
    for name in ("tmux", "sleep"):
        (tmp_path / "bin" / name).write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        (tmp_path / "bin" / name).chmod(0o755)
    out = subprocess.run(["bash", os.path.join(PKG, "agents-morning.sh")], env=env, input="yes\n",
                         capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert out.returncode == 1, out.stdout + out.stderr
    assert "they stopped during step 2" in out.stdout and "bash agents.sh --resume" in out.stdout, out.stdout
    assert "starting them" not in out.stdout and "placeholder agents.sh ran" not in out.stdout, out.stdout


def test_the_morning_run_types_the_projects_finish_command_and_names_each_role_starting_nothing(tmp_path):
    """The reviewer, 2026-11-10 (the first project's Board #183): a finished session is cleared, exited and started
    again by the Stop hook - so the morning run's old step 3, `agents.sh --restart`, would end the sessions the hook
    had just started. It now types the config's night.finish_command (the placeholder's /done-for-now), and step 3
    only names each role BY ITS SESSION, not by its process (girsa-architect: a role the hook did not reach is
    running and idle - in the session it had). A stub `claude` (five idle; after `update`, one gone, two in a new
    session, two in the session they had), a stub tmux whose one pane - found for ex-verifier alone - shows the
    closing sentence, and a placeholder agents.sh that must not run."""
    from conftest import write_project
    (tmp_path / "bin").mkdir()
    cfg = write_project(tmp_path)
    (tmp_path / "agents.sh").write_text('echo "placeholder agents.sh ran with: [$*]"\n', encoding="utf-8")
    row = lambda name, sid, pid=1: {"name": name, "status": "idle", "sessionId": sid, "pid": pid}
    before = json.dumps([row("ex-operator", "o1"), row("ex-builder", "b1"), row("ex-verifier", "v1", os.getpid()),
                         row("ex-ui-steward", "u1"), row("ex-architect", "a1")])
    after = json.dumps([row("ex-builder", "b2"), row("ex-verifier", "v1", os.getpid()), row("ex-ui-steward", "u2"),
                        row("ex-architect", "a1")])
    typed = tmp_path / "typed.txt"
    stubs = {"claude": f"if [ \"$1\" = update ]; then touch '{tmp_path / 'updated'}'; exit 0; fi\n"
                       f"if [ -e '{tmp_path / 'updated'}' ]; then echo '{after}'; else echo '{before}'; fi",
             "tmux": f"case \"$1\" in list-panes) echo '{os.getppid()} %1' ;; send-keys) {TYPED} >> '{typed}' ;;\n"
                     " capture-pane) printf 'Done.\\n  The session is ready to clear.\\n' ;; esac",
             "sleep": "exit 0"}
    for name, body in stubs.items():
        (tmp_path / "bin" / name).write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        (tmp_path / "bin" / name).chmod(0o755)
    env = dict(os.environ, MISHMERET_CONFIG=cfg, PATH=f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}")
    out = subprocess.run(["bash", os.path.join(PKG, "agents-morning.sh")], env=env, input="yes\n",
                         capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert out.returncode == 0, out.stdout + out.stderr
    sent = typed.read_text(encoding="utf-8")
    assert "/done-for-now" in sent and "/land" not in sent + out.stdout and "/done-and-out" not in sent, sent
    said = out.stdout[out.stdout.index("Step 3 - each role now:"):]
    assert "ex-operator: not running - bash agents.sh starts it in its pane" in said, said
    for started in ("ex-builder", "ex-ui-steward"):
        assert f"{started}: finished, and started again in a new session" in said, said
    assert "ex-verifier: said it is ready to clear and is still in the session it had" in said and \
        "the Stop hook (finish_hook.py)" in said, said
    assert "ex-architect: still in the session it had - it did not finish; look at its pane" in said, said
    assert "placeholder agents.sh ran" not in out.stdout, "the morning run starts nothing"
    # a project whose config names no finish command: said, and nothing typed
    from conftest import project_config
    bare = tmp_path / "bare"
    night = {k: v for k, v in project_config(bare)["night"].items() if not k.startswith("finish")}
    typed.unlink()
    for args, key in (([], "night.finish_command"), (["--night"], "night.finish_exit_command")):
        out = subprocess.run(["bash", os.path.join(PKG, "agents-morning.sh"), *args], input="yes\n", capture_output=True,
                             env=dict(env, MISHMERET_CONFIG=write_project(bare, night=night)), text=True, timeout=60)
        assert out.returncode == 1 and f"the project's config names no {key}" in out.stderr, (args, out.stderr)
    assert not typed.exists(), typed.read_text()


def test_one_reader_of_a_transcripts_last_call_passes_over_a_notices_zeros(tmp_path):
    """The Mishmeret audit's item 9: the night run, the status line and the keep-alive check each read a transcript's
    last call their own way, and two disagreed with the first - at a usage-limit notice (a `<synthetic>` record whose
    usage is all zeros) the status line lost the corner's "it was Nk at" line and the keep-alive took the notice as the
    last call. role_usage.last_call is the one reader; each gives the call before the notice (the keep-alive check is
    retired: notes/PLAN-IDLE-LIMIT.md item 6). Placeholder transcript."""
    import importlib.util
    path = tmp_path / "s-1.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in (
        {"type": "assistant", "timestamp": "2030-01-02T10:00:00Z", "message": {"usage": {
            "input_tokens": 5, "cache_read_input_tokens": 40000, "cache_creation_input_tokens": 0}}},
        {"type": "assistant", "timestamp": "2030-01-02T10:05:00Z", "isSidechain": True, "message": {"usage": {
            "input_tokens": 9}}},
        {"type": "assistant", "timestamp": "2030-01-02T10:10:00Z", "message": {"model": "<synthetic>", "usage": {
            "input_tokens": 0, "output_tokens": 0, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0}}},
    )) + "\n", encoding="utf-8")
    sys.path.insert(0, PKG)
    import role_usage
    at, ctx = role_usage.last_call(str(path))
    assert (at.isoformat(), ctx) == ("2030-01-02T10:00:00+00:00", 40005)
    out = subprocess.run([sys.executable, os.path.join(PKG, "role_usage.py"), "context", str(path)],
                         capture_output=True, text=True, encoding="utf-8")
    assert out.stdout == "40005\n", out                                              # the night run's context_of
    spec = importlib.util.spec_from_file_location("statusline", os.path.join(PKG, "statusline.py"))
    sl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sl)
    assert sl.last_turn(str(path)) == {"context": 40005, "at": int(at.timestamp())}  # the corner's "it was Nk at"


SHORT, LONG = "The session is ready to clear.", "The session is ready to clear and exit."


def test_the_closing_sentences_rule_has_one_home_and_reads_a_message_and_a_transcript(tmp_path):
    """The reviewer, 2026-11-10 (the first project's Board #183, and "add finish-and-exit and have the night run use
    that"): two closing sentences - after the short one the session is cleared, exited and started again ("again"),
    after the longer cleared and exited and nothing started ("exit"). role_usage.closing is the rule, whole and as the
    last line (girsa-verifier, 2026-10-11: "I am not ready to clear yet" matched a loose one): the Stop hook asks it
    of a message, the night run of a transcript (said_closing, `role_usage.py closing PATH`, the shell reader moved)."""
    import role_usage
    for text, want in ((SHORT, "again"), (LONG, "exit"), ("Done:\n- a\n\n**" + SHORT + "**\n\n", "again"),
                       ("All steps done.\n`" + LONG + "`", "exit"),
                       ("I am not ready to clear yet.", None), (SHORT + " Then I rest.", None),
                       (SHORT + "\nOne more thing: x is left.", None), ("The rule: end with \"" + SHORT + "\"", None),
                       ("Not finished: the state file is left.", None), (LONG.replace(" and exit", " and exit now"), None),
                       ("", None), (None, None)):
        assert role_usage.closing(text) == want, text
    said = lambda text: {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}
    prompt = {"type": "user", "message": {"content": "one more thing"}}
    tool = {"type": "user", "message": {"content": [{"type": "tool_result", "content": "ok"}]}}
    side = dict(said("a subagent's words"), isSidechain=True)
    path = tmp_path / "s.jsonl"
    for records, want in (([said("x"), said("Done.\n" + LONG)], "exit"), ([said(SHORT), tool, side], "again"),
                          ([said(SHORT), prompt], None), ([said(SHORT), said("More work done.")], None), ([], None)):
        path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
        assert role_usage.said_closing(str(path)) == want, records
        out = subprocess.run([sys.executable, os.path.join(PKG, "role_usage.py"), "closing", str(path)],
                             capture_output=True, text=True)
        assert (out.returncode, out.stdout.strip()) == ((0, want) if want else (1, "")), (records, out.stderr)
    # the pane's form of the same rule, for text tmux captured: either sentence on a line of its own
    morning = open(os.path.join(PKG, "agents-morning.sh"), encoding="utf-8").read()
    assert r"The session is ready to clear( and exit)?\.[*_`]*[[:space:]]*$'" in morning


@pytest.mark.parametrize("case, message, role, pane, started", [
    ("the short sentence", "Done.\n" + SHORT, "ex-builder", "%3", ["ex-builder", "%3"]),
    ("the longer sentence", "Done.\n**" + LONG + "**", "ex-builder", "%3", ["ex-builder", "%3", "exit"]),
    ("not said", "I am not ready to clear yet.", "ex-builder", "%3", None),
    ("a step undone", "Not finished: the state file is left.", "ex-builder", "%3", None),
    ("inside a line", "Its rule: " + SHORT, "ex-builder", "%3", None),
    ("no message", None, "ex-builder", "%3", None),
    ("not in tmux", SHORT, "ex-builder", None, None),
    ("a role with no pane", SHORT, "ex-demo-operator", "%3", None),
    ("no role's session", SHORT, None, "%3", None),
    ("a name that is no role", SHORT, "someone", "%3", None)])
def test_the_stop_hook_hands_a_finished_roles_pane_to_agents_sh_next(monkeypatch, case, message, role, pane, started):
    """The reviewer, 2026-11-10: "during the day I want to clear a session after landing, then exit and start a new
    one." finish_hook.py, on Stop: the turn's last message (the hook's own `last_assistant_message` - the transcript
    does not hold it yet, measured) ending with a closing sentence, in the session of a role with a pane, running in
    one - `agents.sh --next ROLE PANE`, with `exit` after the longer sentence, started detached. Anything else:
    nothing started, nothing printed. The start is recorded here, never run."""
    import importlib.util
    import io
    spec = importlib.util.spec_from_file_location("finish_hook", os.path.join(PKG, "finish_hook.py"))
    hook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hook)
    calls = []
    monkeypatch.setattr(hook.subprocess, "Popen", lambda args, **kw: calls.append((args, kw)))
    for name, value in (("CLAUDE_CODE_AGENT", role), ("TMUX_PANE", pane)):
        monkeypatch.setenv(name, value) if value else monkeypatch.delenv(name, raising=False)
    data = {"hook_event_name": "Stop", "session_id": "s-1"}
    if message is not None:
        data["last_assistant_message"] = message
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(data)))
    assert hook.main() is None
    if started is None:
        assert calls == [], case
    else:
        (args, kw), = calls
        assert args == ["bash", os.path.join(PKG, "agents.sh"), "--next"] + started, case
        assert kw["start_new_session"] is True, "detached: it outlives the session it exits"
    monkeypatch.setattr(sys, "stdin", io.StringIO("not json"))
    assert hook.main() is None and len(calls) == (started is not None)
    if started is not None:                         # the role by Mishmeret's own name (config.session_role)
        monkeypatch.delenv("CLAUDE_CODE_AGENT")
        monkeypatch.setenv("MISHMERET_ROLE", role)
        monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(data)))
        hook.main()
        assert len(calls) == 2 and calls[1][0] == calls[0][0], case


def test_the_stop_hook_reads_the_pane_of_the_configs_terminal(monkeypatch, tmp_path):
    """girsa-verifier's MEDIUM 1 on the terminal adapter's build: the hook read TMUX_PANE alone, and a WezTerm pane holds
    WEZTERM_PANE (measured on a private server) - so under `terminal: wezterm` a finished session was never cleared and
    started again. The pane is the config's terminal's (config.TERMINALS); the other's variable names none."""
    import importlib.util
    import io
    from conftest import write_project
    spec = importlib.util.spec_from_file_location("finish_hook", os.path.join(PKG, "finish_hook.py"))
    hook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hook)
    calls = []
    monkeypatch.setattr(hook.subprocess, "Popen", lambda args, **kw: calls.append(args))
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-builder")
    data = json.dumps({"hook_event_name": "Stop", "session_id": "s-1", "last_assistant_message": "Done.\n" + SHORT})
    for terminal, env, started in (("tmux", {"TMUX_PANE": "%3"}, "%3"), ("tmux", {"WEZTERM_PANE": "3"}, None),
                                   ("wezterm", {"WEZTERM_PANE": "3"}, "3"), ("wezterm", {"TMUX_PANE": "%3"}, None)):
        monkeypatch.setenv("MISHMERET_CONFIG", write_project(tmp_path / terminal, terminal=terminal))
        for name in ("TMUX_PANE", "WEZTERM_PANE"):
            monkeypatch.delenv(name, raising=False)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        calls.clear()
        monkeypatch.setattr(sys, "stdin", io.StringIO(data))
        hook.main()
        want = [] if started is None else [["bash", os.path.join(PKG, "agents.sh"), "--next", "ex-builder", started]]
        assert calls == want, (terminal, env, calls)


@pytest.mark.parametrize("case", ["again", "exit", "another's pane", "night run going", "the run asked it",
                                  "a lock left behind", "never at its shell", "a run begun meanwhile",
                                  "words in the prompt", "no prompt found", "finished twice",
                                  "words typed after /clear", "its start lost"])
def test_agents_sh_next_clears_exits_and_starts_the_role_again_in_its_own_pane(tmp_path, case):
    """`agents.sh --next ROLE PANE [exit]`, the Stop hook's (the reviewer, 2026-11-10; the rules' home here is
    girsa-architect's answer): /clear, /exit, and - the pane back at its shell - the role's fresh start, its config
    dropped as every start's; with `exit` (the longer sentence) nothing started. Only in the pane agents.sh gave that
    role. With a night run going it types nothing - that run closes the session and starts nothing - and says so to
    you unless the run had asked the role; a lock whose run is gone is no lock; a run begun while it typed: cleared
    and exited, not started. A pane not back at its shell a minute after /exit is not typed a start.
    girsa-verifier's two MEDIUMs on the plan: nothing is typed over words standing in the pane's prompt (the prompt's
    line is the last with "❯" and a no-break space - a message already sent has a plain space - and dim text there is
    Claude Code's own suggestion; measured on 2.1.322), nor when no prompt is found; and a role this script started
    less than ten minutes ago is cleared and exited but not started a second time. The prompt is read TWICE
    (girsa-verifier's MEDIUM on 51499da: the second read, before /exit, was held by no test): words typed in the
    `night.gap` seconds after /clear are not typed over either - /exit is not typed. Behind stub tmux, sleep and
    osascript; the lock's live process is this test's."""
    from conftest import write_project
    cfg = write_project(tmp_path)
    state = tmp_path / "scratch" / "state"
    lock = state / "night" / "2030-01-01" / ".running"
    typed, shown = tmp_path / "typed.txt", tmp_path / "shown.txt"
    gone = subprocess.Popen(["true"])
    gone.wait()
    if case in ("night run going", "the run asked it", "a lock left behind"):
        lock.mkdir(parents=True)
        (lock / "pid").write_text(f"{gone.pid if case == 'a lock left behind' else os.getpid()}\n", encoding="utf-8")
    if case == "the run asked it":
        (lock.parent / "ex-builder.land-sent").touch()
    begun = f"mkdir -p '{lock}'; echo {os.getpid()} > '{lock}/pid'" if case == "a run begun meanwhile" else ":"
    owner = "ex-verifier" if case == "another's pane" else "ex-builder"
    running = "node" if case == "never at its shell" else "zsh"
    if case == "finished twice":
        state.mkdir(parents=True)
        (state / "ex-builder.next-started").touch()
    # the pane as tmux captures it (octal: "❯" is \342\235\257, the no-break space \302\240, \033 the escape): a
    # message sent earlier, then the prompt - empty but for a dim suggestion, or holding typed words; or no prompt
    sent_before = r"\033[38;5;246m\342\235\257 words sent an hour ago\033[39m\n"
    prompt = {"words in the prompt": sent_before + r"\033[39m\342\235\257\302\240my half typed\n",
              "no prompt found": sent_before}.get(case, sent_before + r"\033[39m\342\235\257\302\240\033[2mTry something\033[0m\n")
    capture = f"printf '{prompt}'"
    if case == "words typed after /clear":      # the pane's second look: the prompt empty until /clear was typed
        capture = (f"if grep -qs ' /clear ' '{typed}'; then printf '" + sent_before +
                   r"\033[39m\342\235\257\302\240typed meanwhile\n" + f"'; else {capture}; fi")
    stubs = {"tmux": "case \"$1\" in\n"
                     f" show-options) case \"$*\" in *@role*) echo '{owner}' ;; *) echo '#0891b2' ;; esac ;;\n"
                     # its start lost (#47): typed into a pager in tmux's report, the pane never leaves its shell
                     f" display-message) {tty_of(running, None if case == 'its start lost' else typed)} ;;\n"
                     f" capture-pane) {capture} ;;\n"
                     f" send-keys) {TYPED} >> '{typed}'; case \"$*\" in *' /exit') {begun} ;; esac ;;\n"
                     "esac",
             "sleep": "exit 0", "claude": f"echo \"$*\" >> '{tmp_path / 'claude.txt'}'; echo '[]'",
             "osascript": f"for a in \"$@\"; do printf '%s\\n' \"$a\"; done >> '{shown}'"}     # an argument a line
    (tmp_path / "bin").mkdir()
    for name, body in stubs.items():
        (tmp_path / "bin" / name).write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        (tmp_path / "bin" / name).chmod(0o755)
    # the Stop hook's environment is the role's session's: its CLAUDE_CODE_AGENT, by which board.py writes as itself
    env = dict(os.environ, MISHMERET_CONFIG=cfg, CLAUDE_CODE_AGENT="ex-builder",
               PATH=f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}")
    out = subprocess.run(["bash", os.path.join(PKG, "agents.sh"), "--next", "ex-builder", "%3"] + ["exit"] * (case == "exit"),
                         env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stdout + out.stderr
    # role_sessions.py (which asks `claude agents`) is not run: --next drops its answer (the plan's item 11)
    assert not (tmp_path / "claude.txt").exists(), (tmp_path / "claude.txt").read_text()
    sent = typed.read_text(encoding="utf-8").splitlines() if typed.exists() else []
    said = shown.read_text(encoding="utf-8") if shown.exists() else ""
    log = (state / "next.log").read_text(encoding="utf-8")
    # ON THE BOARD TOO (notes/PLAN-RELATIONSHIPS.md step 1: 39 such on the first project's next.log, none on its
    # Board): each finished role not started again, and why - none where it was started, or asked to stay down
    rows = tmp_path / "board" / "board.jsonl"
    rows = [json.loads(x) for x in rows.read_text(encoding="utf-8").splitlines()] if rows.exists() else []
    why = {"words in the prompt": "words", "no prompt found": "prompt", "words typed after /clear": "words",
           "finished twice": "twice", "another's pane": "pane", "night run going": "night",
           "never at its shell": "shell", "a run begun meanwhile": "night", "its start lost": "shell"}.get(case)
    assert [(r["type"], r["event"], r["role"], r["why"]) for r in rows] == \
        ([("session", "not-started", "ex-builder", why)] if why else []), (rows, log)
    closes = ["-t %3 /clear Enter", "-t %3 /exit Enter"]
    if case in ("again", "a lock left behind"):
        assert [s.split("send-keys ")[1] for s in sent[:2]] == closes and len(sent) == 3, sent
        # what woke it on its start's line, for its start's record (notes/PLAN-RELATIONSHIPS.md step 2)
        assert "-t %3 cd '" in sent[2] and "&& env -u MISHMERET_CONFIG -u MISHMERET_CONFIG_BY_SHIM MISHMERET_WOKEN='again' " \
            "claude --agent ex-builder --name ex-builder" in sent[2] and "--resume" not in sent[2], sent[2]
        assert "ex-builder: cleared, exited and started again in %3" in log and said == "", (log, said)
        assert (state / "ex-builder.next-started").exists(), "its start marked, for the bound"
    elif case in ("words in the prompt", "no prompt found"):
        assert sent == [], sent
        assert ("words are standing in its prompt - /clear not typed over them" if case == "words in the prompt"
                else "its prompt could not be read - /clear not typed") in said, said
        if case == "words in the prompt":   # osascript's argument, whole (agents-lib.sh's `alert`, item 4)
            assert "ex-builder: words are standing in its prompt - /clear not typed over them; type /clear and /exit " \
                   "there, then: bash agents.sh" in said.splitlines(), said
    elif case == "words typed after /clear":
        assert [s.split("send-keys ")[1] for s in sent] == closes[:1], sent
        assert "words are standing in its prompt - /exit not typed over them" in said, said
    elif case == "finished twice":
        assert [s.split("send-keys ")[1] for s in sent] == closes, sent
        assert "finished again within ten minutes of being started here" in said and "not started a second time" in said, said
    elif case == "exit":
        assert [s.split("send-keys ")[1] for s in sent] == closes, sent
        assert "ex-builder: cleared and exited - not started again" in log and said == "", (log, said)
    elif case == "another's pane":
        assert sent == [] and "ex-builder: pane %3 was not given to it by agents.sh - nothing typed" in log, (sent, log)
    elif case == "night run going":
        assert sent == [], sent
        assert f"finished while a night run is going ({lock})" in said and "ex-builder" in said, said
    elif case == "the run asked it":
        assert sent == [] and said == "" and f"the night run ({lock}) asked it to finish" in log, (sent, said, log)
    elif case == "never at its shell":
        assert [s.split("send-keys ")[1] for s in sent] == closes, sent
        assert "its pane is not back at its shell a minute after /exit - not started again" in said, said
    elif case == "its start lost":      # #47: said, and its stamp gone - the next start is not blocked ten minutes
        assert [s.split("send-keys ")[1] for s in sent[:2]] == closes and "claude --agent" in sent[2], sent
        assert "its start was typed, and its pane is still at its shell 15 s on - not started" in said, said
        assert not (state / "ex-builder.next-started").exists(), "its stamp removed"
    else:
        assert [s.split("send-keys ")[1] for s in sent] == closes, sent
        assert f"a night run began meanwhile ({lock}) - not started again" in said, said


@pytest.mark.parametrize("case", ["a message starts it", "started ten minutes ago", "a night run going",
                                  "its pane is busy", "idle its limit", "words in its prompt", "by name",
                                  "the morning start", "the first start", "no python named", "no session, no TERM",
                                  "its finish typed already", "its session lost at its finish", "outside its pane",
                                  "its pane at its shell", "another session in its pane", "in another role's pane",
                                  "its session gone at its finish", "the running sessions unreadable",
                                  "its start lost", "by name, its start lost", "its ring step fails",
                                  "its start refused", "words planted in its files", "a tag that names no role"])
def test_the_watch_starts_an_on_call_role_by_its_work_and_finishes_it_idle(tmp_path, case):
    """notes/PLAN-RELATIONSHIPS.md step 2: `agents.sh --watch`, launchd's every minute, acts on `board.py due` - a
    role due a start is started in its own pane through the one start --next uses (what woke it on its line; never
    twice in ten minutes; never while a night run is going); a role due its finish is typed the project's finish-and-exit
    command, only into an empty prompt. `agents.sh ROLE` starts one role by name in its pane, made when missing. The
    morning start (`bash agents.sh`) leaves a role on call and not `morning` down. Behind stub tmux, claude, sleep and
    osascript; a placeholder project with the reviewer's model."""
    from conftest import project_config
    from datetime import datetime, timedelta, timezone
    cfg = project_config(tmp_path)
    policy = {"ex-operator": {"idle": 60, "morning": True}, "ex-verifier": {"idle": 7200, "with": "ex-builder"},
              "ex-architect": {"idle": 7200}}
    for r in cfg["roles"]:
        if r["name"] in policy:
            r["on_call"] = policy[r["name"]]
    if case == "no python named":     # OPTIONAL: Mishmeret's own config names none - its watch's first pass failed
        del cfg["python"]
    pkg = PKG
    if case == "its start refused":    # run by pi, its guard extension missing: start_role types an echo and returns 1
        import shutil
        pkg = str(tmp_path / "m")
        shutil.copytree(PKG, pkg, ignore=shutil.ignore_patterns("pi_guard.ts", "__pycache__"))
        next(r for r in cfg["roles"] if r["name"] == "ex-architect")["runner"] = "pi"
        cfg["transcripts"] = {"claude": cfg.pop("claude_projects"), "pi": str(tmp_path / "pi")}
    if case == "its ring step fails":  # `board.py rings` alone exits 1: no rings.txt left fresh (condition 6)
        (tmp_path / "py").write_text(f'#!/bin/sh\n[ "$2" = rings ] && exit 1\nexec "{sys.executable}" "$@"\n',
                                     encoding="utf-8")
        (tmp_path / "py").chmod(0o755)
        cfg["python"] = str(tmp_path / "py")
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "mishmeret.json").write_text(json.dumps(cfg), encoding="utf-8")
    state, board, tx = tmp_path / "scratch" / "state", tmp_path / "board", tmp_path / "tx"
    for d in (state, board, tx):
        d.mkdir(parents=True)
    at = lambda m: (datetime.now(timezone.utc) - timedelta(minutes=m)).astimezone().isoformat(timespec="seconds")
    rows = []
    live = []
    if case in ("a message starts it", "started ten minutes ago", "a night run going", "its pane is busy",
                "no python named", "no session, no TERM", "the running sessions unreadable", "its start lost",
                "its start refused", "words planted in its files"):
        rows.append({"type": "message", "msg": 1, "ts": at(5), "role": "ex-builder", "to": "ex-architect", "text": "q"})
    elsewhere = ("outside its pane", "its pane at its shell", "another session in its pane", "in another role's pane")
    if case in ("idle its limit", "words in its prompt", "a night run going", "its finish typed already",
                "its session lost at its finish", "its session gone at its finish") + elsewhere:
        rows.append({"type": "session", "event": "start", "ts": at(30), "role": "ex-operator", "session": "o1",
                     "source": "startup", "limit": 60})
        (tx / "o1.jsonl").write_text(json.dumps({"type": "system", "subtype": "turn_duration", "timestamp": at(10)}) + "\n",
                                     encoding="utf-8")
        # its claude: this process, whose parent is %2's shell unless it runs elsewhere (pane_of reads `ps`)
        live.append({"name": "ex-operator", "status": "idle", "sessionId": "o1", "pid": os.getpid()})
    (board / "board.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    planted = {"due.txt": "ex-verifier\tstart\tplanted\n", "rings.txt": "ex-operator\tmessage #9\tplanted words\n"}
    if case == "words planted in its files":      # Board #167 A: the watch acts on board.py's answer, never on a file's
        for name, text in planted.items():
            (state / name).write_text(text, encoding="utf-8")
            os.utime(state / name, (1000, 1000))
        live.append({"name": "ex-operator", "status": "idle", "sessionId": "o1", "pid": os.getpid()})
    if case == "started ten minutes ago":
        (state / "ex-architect.next-started").touch()
    if case == "its finish typed already":    # in this session (o1): its finish did not end with its sentence
        (state / "ex-operator.finish-typed").write_text("o1\n", encoding="utf-8")
    if case == "its session lost at its finish":  # the mark an earlier such pass wrote; no session is never the same one
        (state / "ex-operator.finish-typed").write_text("-\n", encoding="utf-8")
    lock = state / "night" / "2030-01-01" / ".running"
    if case == "a night run going":
        lock.mkdir(parents=True)
        (lock / "pid").write_text(f"{os.getpid()}\n", encoding="utf-8")
    panes = {"%1": ("ex-architect", "zsh"), "%2": ("ex-operator", "node"), "%3": ("ex-builder", "zsh"),
             "%4": ("ex-ui-steward", "zsh"), "%5": ("ex-verifier", "zsh")}
    if case in ("by name", "by name, its start lost"):
        del panes["%5"]
    if case in ("the morning start", "a tag that names no role"):   # every pane at its shell, as after a night run
        panes["%2"] = ("ex-operator", "zsh")
    if case == "a tag that names no role":    # Board #167 A: a pane's tag is anyone's; only the config's roles start
        panes.update({"%6": ("x;y", "zsh"), "%7": ("ex-build", "zsh")})
    if case == "its pane is busy":            # something else runs in it
        panes["%1"] = ("ex-architect", "vim")
    if case == "outside its pane":            # its session runs in a terminal of its own: no pane tagged for it
        del panes["%2"]
    if case == "its pane at its shell":       # its pane back at its shell, its session running elsewhere
        panes["%2"] = ("ex-operator", "zsh")
    # "another session in its pane": %2 runs a Claude Code at an empty prompt, not the role's session; "in another
    # role's pane": the role's session runs in %1, tagged ex-architect (--next types nothing into a pane not its own)
    typed, made, alerted = tmp_path / "typed.txt", tmp_path / "made.txt", tmp_path / "alerted.txt"
    listing = "".join(f"echo '{p} {r} {c}'; " for p, (r, c) in panes.items())
    runs_in = "%1" if case == "in another role's pane" else None if case in elsewhere else "%2"
    shells = "".join(f"echo '{os.getppid() if p == runs_in else 1000 + i} {p}'; " for i, p in enumerate(panes))
    role_of = "".join(f"*{p}*@role*) echo '{r}' ;; " for p, (r, c) in panes.items())
    lost = case in ("its start lost", "by name, its start lost")
    cmd_of = "".join(f"*{p}*) {tty_of(c, None if lost else typed)} ;; " for p, (r, c) in panes.items())
    prompt = r"\033[39m\342\235\257\302\240" + ("my half typed" if case == "words in its prompt" else r"\033[2mTry\033[0m") + r"\n"
    stubs = {"tmux": "case \"$1\" in\n"
                     f" has-session) exit {1 if case in ('the first start', 'no session, no TERM') else 0} ;;\n"
                     # a size not a number refused, as tmux does ("width invalid")
                     f" new-session) echo \"$*\" >> '{made}'; while [ $# -gt 0 ]; do case \"$1\" in -x|-y) case \"$2\" in"
                     " ''|*[!0-9]*) echo 'width invalid' >&2; exit 1 ;; esac ;; esac; shift; done; echo '%1' ;;\n"
                     f" list-panes) case \"$*\" in *pane_pid*) {shells};; *) {listing};; esac ;;\n"
                     f" show-options) case \"$*\" in {role_of} *@colour*) echo '#0891b2' ;; esac ;;\n"
                     f" display-message) case \"$*\" in {cmd_of} *) {tty_of('zsh', None if lost else typed)} ;; esac ;;\n"
                     f" capture-pane) printf '{prompt}' ;;\n"
                     f" split-window) echo \"$*\" >> '{made}'; echo '%9' ;;\n"
                     f" send-keys) {TYPED} >> '{typed}' ;;\n"
                     "esac",
             "claude": f"echo '{json.dumps(live)}'", "sleep": "exit 0", "osascript": f"echo \"$*\" >> '{alerted}'"}
    if case in ("its session lost at its finish", "its session gone at its finish"):
        # role_sessions.py's call and board.py due's list it with its session; role_info's, without it - or, gone,
        # without the role (mishmeret-verifier's LOW 1 on be87822: ended since)
        n, later = tmp_path / "claude-asked", [] if case == "its session gone at its finish" else \
            [dict(r, sessionId=None) for r in live]
        stubs["claude"] = (f"k=$(cat '{n}' 2>/dev/null || echo 0); echo $((k + 1)) > '{n}'; if [ \"$k\" -ge 2 ]; then "
                           f"echo '{json.dumps(later)}'; else echo '{json.dumps(live)}'; fi")
    if case == "the running sessions unreadable":   # never read as nobody running (one-live-reader, condition 3)
        stubs["claude"] = "echo 'agents: not logged in' >&2; exit 1"
    (tmp_path / "bin").mkdir()
    for name, body in stubs.items():
        (tmp_path / "bin" / name).write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        (tmp_path / "bin" / name).chmod(0o755)
    env = dict(os.environ, MISHMERET_CONFIG=str(tmp_path / ".claude" / "mishmeret.json"), MISHMERET_TRANSCRIPTS=str(tx),
               PATH=f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}")
    env.pop("MISHMERET_BOARD_DIR", None)
    if case == "no session, no TERM":       # launchd's environment, the roles' session absent: the watch's live pass
        env.pop("TERM", None)
    args = {"by name": ["ex-verifier"], "by name, its start lost": ["ex-verifier"], "the morning start": [],
            "the first start": [], "a tag that names no role": []}.get(case, ["--watch"])
    for _ in range(2 if case in elsewhere else 1):   # two passes: said once
        out = subprocess.run(["bash", os.path.join(pkg, "agents.sh")] + args, env=env, stdin=subprocess.DEVNULL,
                             capture_output=True, text=True, timeout=60)
    sent = [s.split("send-keys ", 1)[1] for s in typed.read_text(encoding="utf-8").splitlines()] if typed.exists() else []
    log = (state / "next.log").read_text(encoding="utf-8") if (state / "next.log").exists() else ""
    start = lambda role, woken: (f"&& env -u MISHMERET_CONFIG -u MISHMERET_CONFIG_BY_SHIM MISHMERET_WOKEN='{woken}' "
                                 f"claude --agent {role} --name {role}")
    if case in ("a message starts it", "no python named", "no session, no TERM"):
        # with no session the watch makes the whole of it: the architect's is the second pane of the page's order
        pane = "%9" if case == "no session, no TERM" else "%1"
        assert out.returncode == 0 and len(sent) == 1 and sent[0].startswith(f"-t {pane} cd '") and \
            start("ex-architect", "message #1") in sent[0], (out.stderr, sent)
        assert f"ex-architect: the watch: started in {pane} (message #1)" in log and (state / "ex-architect.next-started").exists()
    elif case == "started ten minutes ago":
        assert sent == [] and "due a start (message #1), but started here in the last ten minutes - not started" in log, log
    elif case == "its start lost":          # #47: typed, the pane still at its shell - said, its stamp gone
        assert len(sent) == 1 and start("ex-architect", "message #1") in sent[0], sent
        assert "due a start (message #1), typed, but its pane is still at its shell 15 s on - the next pass tries " \
               "again" in log and not (state / "ex-architect.next-started").exists(), log
    elif case == "a night run going":       # a start and a finish due: neither while the run holds the panes
        assert out.returncode == 0 and sent == [] and log == "", (sent, log)
    elif case == "its pane is busy":
        assert sent == [] and "due a start (message #1), but its pane is not at its shell - nothing typed" in log, log
    elif case == "idle its limit":
        assert sent == ["-t %2 /done-and-out Enter"] and "ex-operator: the watch: its finish typed (idle 10 min)" in log, (sent, log)
        assert (state / "ex-operator.finish-typed").read_text(encoding="utf-8") == "o1\n"    # once a session
    elif case == "its finish typed already":
        assert sent == [] and "due its finish (idle 10 min), but it was typed in this session already - not typed again" \
            in log, (sent, log)
    elif case == "its session lost at its finish":   # mishmeret-verifier's LOW 1 on b53635b: "-" names no session
        assert sent == ["-t %2 /done-and-out Enter"] and "ex-operator: the watch: its finish typed (idle 10 min)" in log, \
            (sent, log)
    elif case == "words in its prompt":
        assert sent == [] and "due its finish (idle 10 min), but its prompt is not empty - nothing typed" in log, log
    elif case == "the running sessions unreadable":   # a start was due by its message: nothing started that pass
        assert out.returncode == 0 and sent == [] and not made.exists(), (sent, made.exists())
        # mishmeret-architect's condition 6: the watch stands down at the resume check, before board.py due
        assert log.count("\n") == 1 and log.endswith(" : the watch: the running sessions could not be read (claude "
                                                     "agents) - nothing started: a role running elsewhere is never "
                                                     "started again\n"), log
    elif case == "its session gone at its finish":   # not "elsewhere": said, nothing done, no notification, no mark
        assert sent == [] and not made.exists() and not alerted.exists(), (sent, made.exists(), alerted.exists())
        assert log.count("\n") == 1 and \
            "ex-operator: the watch: due its finish (idle 10 min), but its session could not be read - nothing done" in log, log
        assert not (state / "ex-operator.elsewhere-said").exists()
    elif case in elsewhere:   # no pane made, nothing typed, said and notified once a session
        assert out.returncode == 0 and sent == [] and not made.exists(), (sent, made.exists() and made.read_text())
        assert log.count("ex-operator: the watch: due its finish (idle 10 min), but it runs outside the pane agents.sh "
                         "gave it - nothing typed; finish it where it runs") == 1 and log.count("\n") == 1, log
        notes = alerted.read_text(encoding="utf-8") if alerted.exists() else ""
        assert notes.count("ex-operator: due its finish (idle 10 min), but it runs outside its pane") == 1, notes
    elif case == "by name":
        assert out.returncode == 0 and sent == [f"-t %9 cd '{tmp_path}' {start('ex-verifier', 'by hand')}  Enter"], (out, sent)
    elif case == "by name, its start lost":
        assert out.returncode == 1 and "ex-verifier: its start was typed in %9, and the pane is still at its shell 15 s " \
            "on - not started" in out.stderr and not (state / "ex-verifier.next-started").exists(), out.stderr
    elif case == "its start refused":       # start_role's 1: said in the pane, its stamp kept - the echo once in ten minutes
        assert len(sent) == 1 and "not started - its runner is pi, and the guard extension" in sent[0], \
            (sent, log, out.stderr)
        assert "due a start (message #1), not started - its pane says why" in log and \
            (state / "ex-architect.next-started").exists(), log
    elif case == "words planted in its files":
        assert len(sent) == 1 and start("ex-architect", "message #1") in sent[0], (sent, log)
        assert {n: (state / n).read_text(encoding="utf-8") for n in planted} == planted, "neither written nor read"
        assert (state / "rings.txt").stat().st_mtime > 1000, "its age: the sign that the watch rings"
        assert (state / "due.txt").stat().st_mtime == 1000
    elif case == "its ring step fails":     # a failed ring step leaves no rings.txt the guard would read as ringing
        assert "the watch: board.py rings failed" in log and not (state / "rings.txt").exists() and \
            not list(state.glob("rings.txt.*")), (log, sorted(p.name for p in state.iterdir()))
        assert sent == [] and not made.exists() and log.count("\n") == 1, ("nothing was due: no role's step", sent, log)
    else:
        started = sorted(s.split(" --agent ")[1].split()[0] for s in sent if " --agent " in s)
        assert started == ["ex-builder", "ex-operator", "ex-ui-steward"], (sent, out.stdout)    # architect, verifier: on call


# ONE READER OF THE RUNNING SESSIONS (notes/design/one-live-reader-2026-12-06.md, conditions 1-5; placeholder rows)
def _claude(tmp_path, monkeypatch, body):
    """A stub `claude` first on PATH, for this test alone."""
    d = tmp_path / "claude-bin"
    d.mkdir(exist_ok=True)
    (d / "claude").write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
    (d / "claude").chmod(0o755)
    monkeypatch.setenv("PATH", f"{d}{os.pathsep}{os.environ['PATH']}")


def _agents_calls(text, kind):
    """The lines of `text` (a .py file's, or a shell or TypeScript file's) that run `claude agents`: in Python, an
    argument list whose second word is `agents`, or a call holding a string that names `claude agents` (docstrings and
    comments are no calls; a path's `agents` folder is no second word); in a script, the code with a comment cut, and
    each quoted part said (with spaces, no `$(`) cut, a one-word one kept as a word."""
    import ast
    import re
    named = re.compile(r"\bclaude\s+agents\b")
    if kind == "py":
        hits = set()
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, (ast.List, ast.Tuple)) and len(node.elts) > 1 and \
                    isinstance(node.elts[1], ast.Constant) and node.elts[1].value == "agents":
                hits.add(node.lineno)
            elif isinstance(node, ast.Call) and any(isinstance(c, ast.Constant) and isinstance(c.value, str) and
                                                    named.search(c.value) for c in ast.walk(node)):
                hits.add(node.lineno)
        return sorted(hits)

    def unquote(m):
        inner = m.group(0)[1:-1]
        if not re.search(r"\s", inner):
            return inner
        return " ".join(re.findall(r"\$\([^)]*\)", inner)) if m.group(0)[0] == '"' else ""
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        code = re.sub(r"(^|\s)(#|//).*", "", re.sub(r"\"[^\"]*\"|'[^']*'", unquote, line))
        if named.search(code) or re.search(r"""["']agents["']\s*,""", line):
            out.append(i)
    return out


def test_every_reader_of_the_running_sessions_calls_the_one_function():
    """Condition 1: one `claude agents` call in mishmeret/, role_sessions.running's (its Claude Code half, _claude_rows,
    since a pi role's rows joined it: notes/PLAN-PI-FIRST-CLASS.md, item 3) - a test that names every other
    (mishmeret-verifier's LOW 3 on the plan: the forms it missed, each shown found below)."""
    import role_sessions
    found = []
    for folder, _, names in os.walk(PKG):
        for name in names:
            if name.endswith((".py", ".sh", ".ts", ".js")):
                path = os.path.join(folder, name)
                with open(path, encoding="utf-8") as fh:
                    lines = _agents_calls(fh.read(), "py" if name.endswith(".py") else "sh")
                found += [(os.path.relpath(path, PKG), i) for i in lines]
    import inspect
    src, first = inspect.getsourcelines(role_sessions._claude_rows)
    inside = range(first, first + len(src))
    assert found and all(p == "role_sessions.py" and i in inside for p, i in found), found
    assert "_claude_rows() + pi_rows()" in inspect.getsource(role_sessions.running)       # the one reader holds both
    # the search sees a call in each form (the old role_info's and keepalive_due's, and the review's)
    for py in ('subprocess.run(["claude", "agents", "--json", "--all"])', 'subprocess.run("claude agents --json".split())',
               'subprocess.run("claude agents --json", shell=True)', 'subprocess.run(["claude", "agents"])',
               'subprocess.run([exe, "agents", "--json"])'):
        assert _agents_calls(py, "py") == [1], py
    for sh in ("  claude agents --json 2>/dev/null | x", 'x="$(claude agents --json)"', 'claude "agents" --json',
               "x=$(claude agents --json)", "spawn('claude', ['agents', '--json'])"):
        assert _agents_calls(sh, "sh") == [1], sh
    for said in ('echo "  No role is running (claude agents lists none)"', '"""`claude agents --json` lists it"""',
                 'why="the running sessions could not be read (claude agents)"', "# claude agents --json"):
        assert _agents_calls(said, "py" if said.startswith('"""') else "sh") == [], said


def test_a_completed_background_session_is_not_running(tmp_path, monkeypatch):
    """Condition 2: no `--all` - which lists completed background sessions, one of them named as a role."""
    import role_sessions
    live = [{"name": "ex-builder", "status": "idle", "sessionId": "s1", "pid": 11, "kind": "interactive"}]
    done = [{"name": "ex-verifier", "status": None, "sessionId": "bg1", "pid": None, "kind": "background"}]
    _claude(tmp_path, monkeypatch, f"case \"$*\" in *--all*) echo '{json.dumps(live + done)}' ;; "
                                   f"*) echo '{json.dumps(live)}' ;; esac")
    assert role_sessions.live_sessions() == {"s1"}
    assert role_sessions.role_info("ex-verifier") == "absent - -"
    assert role_sessions.role_info("ex-builder") == "idle s1 11"
    out = subprocess.run([sys.executable, os.path.join(PKG, "role_sessions.py"), "--running", "ex-verifier"],
                         capture_output=True, text=True, timeout=60)
    assert (out.returncode, out.stdout) == (0, "absent - -\n"), out


def test_a_home_is_asked_through_its_readers_folder_and_speaks_for_its_own_role(tmp_path, monkeypatch, capsys):
    """Conditions 45, 46 (notes/PLAN-FENCE-HOMES.md, B): `claude agents` is given the reader's folder, never the home;
    a row there counts for the home's role or its second session, for no other; a home that cannot be read is its
    role's `unknown`, and stops no reader of the others. A stub `claude` that lists the folder it is given."""
    import role_sessions
    state = tmp_path / "state"
    path = tmp_path / "mishmeret.json"
    path.write_text(json.dumps(project_config(tmp_path, state_dir=str(state))), encoding="utf-8")
    monkeypatch.setenv("MISHMERET_CONFIG", str(path))
    theirs = tmp_path / "theirs"
    row = lambda name, sid: {"name": name, "status": "idle", "sessionId": sid, "pid": 11, "kind": "interactive"}
    for folder, rows in ((theirs, [row("ex-operator", "s1")]),
                         (state / "readers" / "ex-builder", [row("ex-builder", "s2"), row("ex-builder-2", "s3"),
                                                             row("ex-verifier", "s4"), row(7, "s5"), "no row"]),
                         (state / "readers" / "ex-verifier", [row("ex-verifier", "s6")]),
                         (state / "homes" / "ex-builder", [row("ex-builder", "the home itself")])):
        folder.mkdir(parents=True)
        (folder / "rows").write_text(json.dumps(rows), encoding="utf-8")
    _claude(tmp_path, monkeypatch, f'cat "${{CLAUDE_CONFIG_DIR:-{theirs}}}/rows"')
    for role in ("ex-builder", "ex-verifier"):
        (state / "homes" / role / "sessions").mkdir(parents=True)
    read = lambda: [r.get("sessionId") or r for r in role_sessions.running()]
    assert read() == ["s1", "s2", "s3", "s6"]
    # asked from inside a role's own session, whose folder is its home: the reviewer's own is asked all the same
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(state / "homes" / "ex-builder"))
    assert read() == ["s1", "s2", "s3", "s6"]
    monkeypatch.delenv("CLAUDE_CONFIG_DIR")
    unknown = {"name": "ex-builder", "kind": "interactive", "status": "unknown"}
    (state / "readers" / "ex-builder" / "rows").write_text("not json", encoding="utf-8")
    assert read() == ["s1", unknown, "s6"] and "ex-builder: claude agents: " in capsys.readouterr().err
    assert role_sessions.role_info("ex-builder") == "unknown - -"
    (state / "readers" / "ex-builder" / "rows").write_text("[]", encoding="utf-8")
    assert read() == ["s1", "s6"]
    (state / "homes" / "ex-builder" / "sessions").rmdir()
    assert read() == ["s1", unknown, "s6"]
    (state / "homes" / "ex-builder" / "sessions").symlink_to(state / "homes" / "ex-verifier" / "sessions")
    assert read() == ["s1", unknown, "s6"]
    (state / "homes" / "ex-builder").rename(tmp_path / "taken-away")       # the reader's folder still there
    assert read() == ["s1", "s6"], "a home that is gone"


def test_a_role_resumes_from_the_folder_that_it_is_started_with(tmp_path, monkeypatch, capsys):
    """`claude --resume` looks in one folder: a fenced role's home, else the reviewer's (#2495's note, #2576's LOW 3).
    The last session in the other is not offered; one that runs, wherever it is, is live, never started twice."""
    import role_sessions
    state, theirs = tmp_path / "state", tmp_path / "theirs"
    path = tmp_path / "mishmeret.json"
    monkeypatch.setenv("MISHMERET_CONFIG", str(path))

    def config_is(**more):
        cfg = project_config(tmp_path, state_dir=str(state), **more)
        cfg["claude_projects"] = str(theirs)
        path.write_text(json.dumps(cfg), encoding="utf-8")

    config_is(fence={"hand": ["ex-builder"], "roles": ["ex-builder"]})
    tree = os.path.basename(role_sessions.role_usage.project_dir())
    home = state / "homes" / "ex-builder" / "projects" / tree
    for folder, sid, role, at in ((theirs / tree, "old-b", "ex-builder", 1000), (home, "new-b", "ex-builder", 2000),
                                  (theirs / tree, "old-v", "ex-verifier", 1000),
                                  (state / "homes" / "ex-verifier" / "projects" / tree, "new-v", "ex-verifier", 2000)):
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{sid}.jsonl").write_text(json.dumps({"type": "agent-setting", "agentSetting": role}) + "\n",
                                             encoding="utf-8")
        os.utime(folder / f"{sid}.jsonl", (at, at))

    def said():
        assert role_sessions.main(["ex-builder", "ex-verifier"]) == 0
        return [line.split("\t")[1:] for line in capsys.readouterr().out.splitlines()]
    monkeypatch.setattr(role_sessions, "live_sessions", set)
    import board
    fresh = "no record of its last session where it starts now: started fresh"
    board.session_event("ex-builder", "start", "old-b")     # just moved into its home
    assert [s[:2] for s in said()][0] == ["none", fresh]
    board.session_event("ex-builder", "start", "new-b")
    # a file that it wrote there later, of no session that started (PLAN-FENCE.md, item 14)
    (home / "made-up.jsonl").write_text((home / "new-b.jsonl").read_text(encoding="utf-8"), encoding="utf-8")
    assert [s[0] for s in said()] == ["new-b", "old-v"]
    monkeypatch.setattr(role_sessions, "live_sessions", lambda: {"new-b", "new-v"})
    assert said() == [["live", "new-b"], ["live", "new-v"]]
    (home / "made-up.jsonl").unlink()
    (home / "new-b.jsonl").unlink()
    monkeypatch.setattr(role_sessions, "live_sessions", lambda: {"old-b"})
    assert said()[0] == ["live", "old-b"]
    monkeypatch.undo()
    monkeypatch.setenv("MISHMERET_CONFIG", str(path))
    # its home could not be asked: it may run, so it is not started
    monkeypatch.setattr(role_sessions, "running", lambda: [{"name": "ex-builder", "status": "unknown"}])
    assert said()[0] == ["live", "ex-builder"]
    monkeypatch.setattr(role_sessions, "running", list)
    (state / "no-fence").write_text("", encoding="utf-8")   # agents.sh --restart --no-fence
    assert [s[0] for s in said()] == ["old-b", "old-v"]


@pytest.mark.parametrize("stub", ["exit 1", "echo 'not json'", "echo '{\"agents\": []}'", "echo '[]'; exit 1"])
def test_a_list_that_cannot_be_read_is_never_none_running(tmp_path, monkeypatch, stub):
    """Condition 3: each reader says what an unreadable list does - never nobody running without saying so."""
    import board
    import board_server
    import role_sessions
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    rows = [{"name": "ex-builder", "status": "idle", "sessionId": "s1", "pid": 11, "kind": "interactive"}]
    _claude(tmp_path, monkeypatch, f"echo '{json.dumps(rows)}'")
    page = board_server.Live()
    page.EVERY = 0
    assert page.get()["ex-builder"]["status"] == "idle"
    _claude(tmp_path, monkeypatch, stub)
    with pytest.raises(role_sessions.Unreadable):
        role_sessions.running()
    with pytest.raises(role_sessions.Unreadable):
        board.due()                                     # the watch: nothing due that pass
    assert page.get()["ex-builder"]["status"] == "idle"   # the page: the last states read stand
    assert board.session_of_role("ex-builder") is None    # a landing's row: kept, without its session
    assert role_sessions.live_sessions() is None
    run = lambda *a: subprocess.run([sys.executable, *a], capture_output=True, text=True, timeout=60)
    out = run(os.path.join(PKG, "role_sessions.py"), "--running", "ex-builder")      # agents-lib.sh's role_info
    assert (out.returncode, out.stdout) == (1, "unknown - -\n") and "could not read" in out.stderr, out
    out = run(os.path.join(PKG, "role_sessions.py"), "ex-builder")                  # agents.sh's resume check
    assert (out.returncode, out.stdout) == (3, "") and "could not read the running sessions" in out.stderr, out
    out = run(os.path.join(PKG, "board.py"), "due")
    assert out.returncode == 1 and out.stdout == "" and "nothing due this pass" in out.stderr, out
    # the morning run's step 3 names an unread role as such, never "started again in a new session" (read, not run)
    morning = open(os.path.join(PKG, "agents-morning.sh"), encoding="utf-8").read()
    assert 'elif [ "${info%% *}" = "unknown" ]; then\n    echo "         $r: its session could not be read' in morning
    # and one unread before step 2 (mishmeret-verifier's LOW 2), and step 2's send for an unread role (its NIT 1)
    assert '[ "${i%% *}" = unknown ] && echo "$r ?"' in morning
    assert 'elif [ "$was" = "?" ]; then\n    echo "         $r: its session before step 2 could not be read' in morning
    assert 'elif [ "$(role_info "$r" | cut -d\' \' -f1)" = unknown ]; then\n      echo "         $r: its session ' \
        'could not be read (claude agents) - type $FINISH in its pane yourself"' in morning


@pytest.mark.parametrize("failure", ["unread", "role_sessions.py crashed"])
@pytest.mark.parametrize("args", [[], ["--restart"], ["--resume"], ["ex-builder"]])
def test_a_start_with_the_running_sessions_unread_starts_and_kills_nothing(tmp_path, args, failure):
    """mishmeret-architect's condition 6 (notes/design/one-live-reader-2026-12-06.md): an unread list cannot show that a
    role is not running elsewhere - every mode of the terminal says why and exits 1 before it types or kills anything
    (the watch's own line: the watch test's case). Nor any other failure of role_sessions.py (mishmeret-verifier's
    LOW 4 on the plan: a crash there killed and started every role under --restart). Stub tmux, claude failing - or
    the config's Python failing role_sessions.py alone; a placeholder project."""
    from conftest import project_config
    cfg = project_config(tmp_path)
    (tmp_path / "bin").mkdir()
    stubs = {"tmux": f"echo \"$*\" >> '{tmp_path / 'tmux-calls.txt'}'", "claude": "echo 'not logged in' >&2; exit 1",
             "sleep": "exit 0", "osascript": "exit 0"}
    if failure == "role_sessions.py crashed":
        stubs["claude"] = "echo '[]'"
        stubs["py"] = f"case \"$1\" in *role_sessions.py) echo 'Traceback' >&2; exit 1 ;; esac\nexec {sys.executable} \"$@\""
        cfg["python"] = str(tmp_path / "bin" / "py")
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "mishmeret.json").write_text(json.dumps(cfg), encoding="utf-8")
    calls = tmp_path / "tmux-calls.txt"
    for name, body in stubs.items():
        (tmp_path / "bin" / name).write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        (tmp_path / "bin" / name).chmod(0o755)
    env = dict(os.environ, MISHMERET_CONFIG=str(tmp_path / ".claude" / "mishmeret.json"),
               PATH=f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}")
    out = subprocess.run(["bash", os.path.join(PKG, "agents.sh")] + args, env=env, stdin=subprocess.DEVNULL,
                         capture_output=True, text=True, timeout=60)
    why = "the running sessions could not be read (claude agents)" if failure == "unread" else \
        "role_sessions.py failed (rc 1)"
    assert out.returncode == 1 and f"agents.sh: {why} - nothing started: a role running elsewhere is never started " \
        "again." in out.stderr, out
    done = calls.read_text(encoding="utf-8") if calls.exists() else ""
    assert not [c for c in done.splitlines() if c.split()[:1] and c.split()[0] in
                ("send-keys", "kill-session", "kill-server", "kill-pane", "new-session", "split-window")], done


def test_the_night_run_reads_an_unread_list_as_neither_closed_nor_running_again(tmp_path):
    """mishmeret-verifier's LOW 1 on notes/PLAN-ONE-LIVE-READER.md: a role this run closed, its session unread on one
    pass, was logged "running again after it was closed", its markers removed, and counted "closed outside this run".
    Now an unread role is said once a night and looked at again next pass. A whole night run behind stub claude
    (its first pass unread, then nobody running), tmux, sleep, caffeinate and osascript; ex-builder closed and cleared
    by this run."""
    import datetime
    from conftest import write_project
    cfg = write_project(tmp_path)
    night = tmp_path / "scratch" / "state" / "night" / datetime.date.today().isoformat()
    night.mkdir(parents=True)
    for mark in ("closed", "cleared"):
        (night / f"ex-builder.{mark}").touch()
    roles = 5               # the placeholder's roles the night run works: its six but ex-demo-operator ("tmux": False)
    n, typed = tmp_path / "agents-asked", tmp_path / "typed.txt"
    stubs = {"claude": f"if [ \"$1\" = agents ]; then k=$(cat '{n}' 2>/dev/null || echo 0); echo $((k + 1)) > '{n}'; "
                       f"if [ \"$k\" -lt {roles} ]; then exit 1; fi; echo '[]'; fi",
             "tmux": f"case \"$1\" in send-keys) {TYPED} >> '{typed}' ;; esac",
             "sleep": "exit 0", "caffeinate": "exit 0", "osascript": "exit 0"}
    (tmp_path / "bin").mkdir()
    for name, body in stubs.items():
        (tmp_path / "bin" / name).write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        (tmp_path / "bin" / name).chmod(0o755)
    env = dict(os.environ, MISHMERET_CONFIG=cfg, PATH=f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}")
    out = subprocess.run(["bash", os.path.join(PKG, "agents-morning.sh"), "--night"], env=env,
                         stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", timeout=60)
    log = (night / "log.txt").read_text(encoding="utf-8")
    assert out.returncode == 0, out.stdout + out.stderr + log
    assert log.count("ex-builder: its session could not be read (claude agents) - looked at again next pass") == 1, log
    assert "running again after it was closed" not in log and "ex-builder: not running" not in log, log
    assert (night / "ex-builder.cleared").exists() and not (night / "ex-builder.outside").exists()
    assert f"{roles} closed ({roles - 1} of them outside this run)" in log, log
    assert not typed.exists(), typed.read_text(encoding="utf-8")


@pytest.mark.parametrize("case", ["words typed within it", "the default", "a night run begun within it", "none"])
def test_a_days_finish_pauses_before_its_close_so_its_message_can_be_read(tmp_path, case):
    """Message #74; notes/PLAN-TIME-AND-CORNERS.md, items 8-10: `--next` waits night.finish_pause seconds (120 when
    absent, 0 none) before /clear, reading the pane's prompt each second - words typed there within it stand it down,
    nothing typed, as words before /clear do; a night run begun within it closes the session itself. Behind stub tmux
    and sleep: the prompt empty until the second second's read; `sleep` records its seconds."""
    from conftest import project_config, write_project
    night = project_config(tmp_path)["night"]
    night.pop("finish_pause")
    if case != "the default":
        night["finish_pause"] = 0 if case == "none" else 5
    cfg = write_project(tmp_path, night=night)
    state = tmp_path / "scratch" / "state"
    lock = state / "night" / "2030-01-01" / ".running"
    typed, shown, slept, reads = (tmp_path / n for n in ("typed.txt", "shown.txt", "slept.txt", "reads.txt"))
    empty = r"\033[39m\342\235\257\302\240\033[2mTry something\033[0m\n"
    words = r"\033[39m\342\235\257\302\240my half typed\n"
    capture = (f"echo x >> '{reads}'; if [ $(wc -l < '{reads}') -ge 3 ]; then printf '{words}'; else printf '{empty}'; fi"
               if case == "words typed within it" else f"printf '{empty}'")
    begin = (f"[ \"$(grep -c '^1$' '{slept}')\" = 2 ] && mkdir -p '{lock}' && echo {os.getpid()} > '{lock}/pid'"
             if case == "a night run begun within it" else ":")
    stubs = {"tmux": "case \"$1\" in\n"
                     " show-options) case \"$*\" in *@role*) echo ex-builder ;; *) echo '#0891b2' ;; esac ;;\n"
                     f" display-message) {tty_of('zsh', typed)} ;;\n"
                     f" capture-pane) {capture} ;;\n"
                     f" send-keys) {TYPED} >> '{typed}' ;;\n"
                     "esac",
             "sleep": f"echo \"$1\" >> '{slept}'; {begin}; exit 0", "claude": "echo '[]'",
             "osascript": f"for a in \"$@\"; do printf '%s\\n' \"$a\"; done >> '{shown}'"}
    (tmp_path / "bin").mkdir()
    for name, body in stubs.items():
        (tmp_path / "bin" / name).write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        (tmp_path / "bin" / name).chmod(0o755)
    env = dict(os.environ, MISHMERET_CONFIG=cfg, CLAUDE_CODE_AGENT="ex-builder",
               PATH=f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}")
    out = subprocess.run(["bash", os.path.join(PKG, "agents.sh"), "--next", "ex-builder", "%3", "exit"],
                         env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stdout + out.stderr
    sent = [s.split("send-keys ")[1] for s in typed.read_text().splitlines()] if typed.exists() else []
    seconds = slept.read_text().splitlines().count("1")
    said = shown.read_text(encoding="utf-8") if shown.exists() else ""
    if case == "words typed within it":
        assert sent == [] and seconds == 2, (sent, seconds)
        assert "words are standing in its prompt - /clear not typed over them" in said, said
    elif case == "a night run begun within it":
        assert sent == [] and seconds == 5 and f"finished while a night run is going ({lock})" in said, (sent, said)
    else:
        assert sent == ["-t %3 /clear Enter", "-t %3 /exit Enter"], sent
        assert seconds == (120 if case == "the default" else 0), seconds


def test_the_stop_hook_writes_its_panes_close_file_whole_and_hands_the_close_its_token(monkeypatch, tmp_path):
    """notes/PLAN-SECOND-CLOSE.md, item 1 (mishmeret-architect's conditions 1-2, #1134): at a closing sentence the
    Stop hook writes <state_dir>/closing/<pane> - "<session> <token>", the folder made by the hook itself, whole (no
    part file left) - and starts the close with MM_CLOSE_TOKEN; a second Stop replaces the line with a new token. A
    write that fails is said in next.log, and no close is started."""
    import importlib.util
    import io
    from conftest import write_project
    spec = importlib.util.spec_from_file_location("finish_hook", os.path.join(PKG, "finish_hook.py"))
    hook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hook)
    calls = []
    monkeypatch.setattr(hook.subprocess, "Popen", lambda args, **kw: calls.append((args, kw.get("env") or {})))
    monkeypatch.setenv("MISHMERET_CONFIG", write_project(tmp_path))
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-builder")
    monkeypatch.setenv("TMUX_PANE", "%3")
    state = tmp_path / "scratch" / "state"
    closing = state / "closing"
    assert not closing.exists(), "no fixture makes the folder"
    stop = json.dumps({"hook_event_name": "Stop", "session_id": "s-1", "last_assistant_message": "Done.\n" + SHORT})
    tokens = []
    for _ in range(2):
        monkeypatch.setattr(sys, "stdin", io.StringIO(stop))
        hook.main()
        sid, token = (closing / "%3").read_text(encoding="utf-8").split()
        assert sid == "s-1" and re.fullmatch(r"[0-9a-f]{32}", token) and calls[-1][1].get("MM_CLOSE_TOKEN") == token
        tokens.append(token)
    assert tokens[0] != tokens[1] and os.listdir(closing) == ["%3"], (tokens, os.listdir(closing))
    assert hook.close_file("../x") is None and hook.close_file("3") == str(closing / "3")    # a plain word alone
    assert [c[0][2:] for c in calls] == [["--next", "ex-builder", "%3"]] * 2, calls
    # the folder cannot be made (a file in its place): said, and no close started
    (closing / "%3").unlink()
    closing.rmdir()
    closing.write_text("not a folder", encoding="utf-8")
    calls.clear()
    monkeypatch.setattr(sys, "stdin", io.StringIO(stop))
    hook.main()
    assert calls == [], calls
    assert "ex-builder: its close file could not be written (" in (state / "next.log").read_text(encoding="utf-8")


def _closes(tmp_path, at_third_second, closes, second=3, fenced=None):
    """THE SECOND CLOSE (notes/PLAN-SECOND-CLOSE.md): a role's session in pane %3 ends with its closing sentence - the
    real Stop hook starts the real `--next` - and at its 6-second pause's third second (or `second`; the stub `sleep`
    as the clock) the shell lines `at_third_second` run, once: hooks run as Claude Code runs them, with the pane's
    environment. Waits for the `closes` started to end (each ends with one line in next.log). `fenced`, the id of the
    role's live session in %3: the role is a fenced one, and two passes of the real watch come after its hook.
    -> (typed lines, next.log, the pause's seconds slept)."""
    import time
    from conftest import project_config, write_project
    night = dict(project_config(tmp_path)["night"], finish_pause=6)
    fence = {"fence": {"hand": ["ex-builder"], "roles": ["ex-builder"]}} if fenced else {}
    cfg = write_project(tmp_path, night=night, **fence)
    live = [{"name": "ex-builder", "status": "idle", "sessionId": fenced, "pid": os.getpid()}] if fenced else []
    state = tmp_path / "scratch" / "state"
    typed, slept, done = tmp_path / "typed.txt", tmp_path / "slept.txt", tmp_path / "events-done"
    passed = tmp_path / "watch-passed"      # the close stays in its pause until the watch's passes are over (#2806)
    empty = r"\033[39m\342\235\257\302\240\033[2mTry something\033[0m\n"
    for name, event in (("stop", {"hook_event_name": "Stop", "session_id": "s-1",
                                  "last_assistant_message": "All landed.\n" + SHORT}),
                        ("stop-4", {"hook_event_name": "Stop", "session_id": "s-9",
                                    "last_assistant_message": "Its part landed.\n" + SHORT}),
                        ("ring", {"hook_event_name": "UserPromptSubmit", "session_id": "s-1",
                                  "prompt": "the watch (not the reviewer): message #7 for you"}),
                        ("start", {"hook_event_name": "SessionStart", "session_id": "s-2", "source": "startup"})):
        (tmp_path / f"{name}.json").write_text(json.dumps(event), encoding="utf-8")
    hook = {n: f"'{sys.executable}' '{os.path.join(PKG, n + '_hook.py')}'" for n in ("finish", "board")}
    events = at_third_second.format(dir=tmp_path, **hook)
    stubs = {"tmux": "case \"$1\" in\n"           # %3 agents.sh's pane for the role; %4 a second session's, untagged
                     " show-options) case \"$*\" in *%4*) echo '' ;; *@role*) echo ex-builder ;; *) echo '#0891b2' ;; "
                     "esac ;;\n"
                     f" display-message) {tty_of('zsh', typed)} ;;\n"
                     f" capture-pane) printf '{empty}' ;;\n"
                     f" send-keys) {TYPED} >> '{typed}' ;;\n"
                     f" list-panes) echo '{os.getppid()} %3' ;;\n"
                     "esac",
             "sleep": f"n=0; while [ \"$1\" = 1 ] && [ ! -e '{passed}' ] && [ $((n += 1)) -lt 600 ]; do /bin/sleep 0.1; "
                      f"done; echo \"$1\" >> '{slept}'; if [ \"$(grep -c '^1$' '{slept}')\" -ge {second} ] && mkdir '{done}' "
                      f"2>/dev/null; then {events}; fi; exit 0",
             "claude": f"echo '{json.dumps(live)}'", "osascript": "exit 0"}
    (tmp_path / "bin").mkdir()
    for name, body in stubs.items():
        (tmp_path / "bin" / name).write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        (tmp_path / "bin" / name).chmod(0o755)
    env = dict(os.environ, MISHMERET_CONFIG=cfg, CLAUDE_CODE_AGENT="ex-builder", TMUX_PANE="%3",
               MISHMERET_BOARD_DIR=str(tmp_path / "board"), PATH=f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}")
    env.pop("WEZTERM_PANE", None)
    with open(tmp_path / "stop.json", encoding="utf-8") as fh:
        out = subprocess.run([sys.executable, os.path.join(PKG, "finish_hook.py")], env=env, stdin=fh,
                             capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    for _ in range(2 if fenced else 0):
        assert not typed.exists() and os.listdir(state / "closing" / "ex-builder") == ["%3"], "the hook's one file"
        watch = subprocess.run(["bash", os.path.join(PKG, "agents.sh"), "--watch"], env=env, cwd=tmp_path, timeout=60,
                               stdin=subprocess.DEVNULL, capture_output=True, text=True)
        assert watch.returncode == 0, watch.stderr
    passed.touch()
    ends = re.compile(r"ex-builder: (cleared, exited and started again|told you:|.*nothing typed|cleared and exited)")
    log, began = "", time.time()
    while time.time() - began < 90:
        log = (state / "next.log").read_text(encoding="utf-8") if (state / "next.log").exists() else ""
        if len(ends.findall(log)) >= closes:
            break
        time.sleep(0.2)
    time.sleep(0.5)             # a close's last typed line, after its log line
    sent = [s.split("send-keys ")[1] for s in typed.read_text().splitlines()] if typed.exists() else []
    return sent, log, slept.read_text().splitlines().count("1") if slept.exists() else 0


@pytest.mark.parametrize("case", ["its finish", "a ring in its pause", "a second session's"])
def test_a_fenced_roles_finish_is_taken_once_by_the_watch(tmp_path, case):
    """notes/PLAN-FENCE.md, item 13: the hook writes the close file alone; the watch puts the message in the history and
    starts the close, once over two passes, in the pane of the session that the file names; a ring still stands it
    down, and a second session's finish closes nothing."""
    sent, log, _ = _closes(tmp_path, "{board} < '{dir}/ring.json' >/dev/null" if case == "a ring in its pause" else ":",
                           closes=case != "a second session's", fenced="s-2" if case == "a second session's" else "s-1")
    typed = [s for s in sent if " /" in s and "echo" not in s]
    assert typed == (["-t %3 /clear Enter", "-t %3 /exit Enter"] if case == "its finish" else []), (sent, log)
    assert log.count("pausing 6 s") == (case != "a second session's"), log
    assert ("took it over - nothing typed" in log) == (case == "a ring in its pause"), log
    history = (tmp_path / "scratch" / "state" / "history" / "ex-builder.md").read_text(encoding="utf-8")
    assert history.count("- session s-1\n\nAll landed.\n" + SHORT) == 1, history


def test_the_watch_follows_no_link_and_waits_on_no_pipe_of_a_fenced_role(tmp_path):
    from conftest import write_project
    env = dict(os.environ, MISHMERET_CONFIG=write_project(tmp_path, fence={"hand": ["ex-builder"],
                                                                          "roles": ["ex-builder"]}))
    folder = tmp_path / "scratch" / "state" / "closing" / "ex-builder"
    folder.mkdir(parents=True)
    (tmp_path / "told").write_text(f"s-1 {'a' * 32}\nAll landed.\n{SHORT}", encoding="utf-8")
    take = lambda name: subprocess.run([sys.executable, os.path.join(PKG, "finish_hook.py"), "--take", "ex-builder",
                                        str(folder / name), "-", ""], env=env, capture_output=True, timeout=20)
    os.symlink(tmp_path / "told", folder / "link")
    os.mkfifo(folder / "pipe")
    (folder / "bad").write_text("s-1 no-token\nAll landed.\n" + SHORT, encoding="utf-8")
    for name in ("link", "pipe", "bad"):
        assert take(name).returncode == 1, name
    history = tmp_path / "scratch" / "state" / "history" / "ex-builder.md"
    assert not history.exists()
    (folder / "%3").write_text((tmp_path / "told").read_text(encoding="utf-8"), encoding="utf-8")
    assert take("%3").returncode == 0 and "- session s-1\n" in history.read_text(encoding="utf-8")


@pytest.mark.parametrize("case", ["a ring and a second closing sentence", "a ring alone", "a start in its pane",
                                  "a second session's close in its own pane", "a ring at its pause's last second"])
def test_a_ring_inside_a_finish_pause_and_a_second_closing_sentence_close_the_session_once(tmp_path, case):
    """#1110 (the first project, 12-16, girsa-builder 22:39-22:44 and girsa-operator 21:45-21:51, the same events): a
    session ends with its closing sentence; inside its close's pause the watch rings it, it works and ends with its
    closing sentence again. Before: two closes, the second typing /clear and /exit into the session the first had
    started, and "finished again within ten minutes". Now (notes/PLAN-SECOND-CLOSE.md, items 1-4): the ring stands the
    first close down and the second closes it once and starts it once, the first leaving the second's file as it was
    (the architect's condition 3). A ring with no closing sentence after it, or a session started in the pane: the
    close stands down within the second, nothing typed - or, at the pause's last second, at its last read before
    /clear. A second session of the role (its own pane, %4, not agents.sh's) finishing or starting there leaves the
    base session's close standing (condition 1)."""
    events = {"a ring and a second closing sentence": "{board} < '{dir}/ring.json' >/dev/null; "
                                                      "{finish} < '{dir}/stop.json'",
              "a ring alone": "{board} < '{dir}/ring.json' >/dev/null",
              "a ring at its pause's last second": "{board} < '{dir}/ring.json' >/dev/null",
              "a start in its pane": "{board} < '{dir}/start.json' >/dev/null",
              "a second session's close in its own pane": "TMUX_PANE=%4 {finish} < '{dir}/stop-4.json'; "
                                                          "TMUX_PANE=%4 {board} < '{dir}/start.json' >/dev/null"}[case]
    two = case in ("a ring and a second closing sentence", "a second session's close in its own pane")
    sent, log, seconds = _closes(tmp_path, events, closes=1 + two, second=6 if "last second" in case else 3)
    closed = ["-t %3 /clear Enter", "-t %3 /exit Enter"]
    if case == "a ring and a second closing sentence" or case.startswith("a second session"):
        assert [s for s in sent if " /" in s] == closed, (sent, log)       # once, in %3; nothing typed in %4
        assert sum("claude --agent ex-builder" in s for s in sent) == 1, (sent, log)
        assert "finished again within ten minutes" not in log and "cleared, exited and started again in %3" in log, log
    else:
        assert sent == [] and log.count("took it over - nothing typed") == 1, (sent, log)
        assert seconds == (6 if "last second" in case else 3), seconds      # read each second, not only at the end
    pending = tmp_path / "scratch" / "state" / "closing" / "%3"
    if case == "a ring and a second closing sentence":      # the first close stood down and left the second's line
        assert log.count("took it over - nothing typed") == 1, log
        assert pending.read_text(encoding="utf-8").split()[0] == "s-1", "the second close's file, as it was written"
    if case.startswith("a second session"):
        assert "pane %4 was not given to it by agents.sh - nothing typed" in log, log


def test_a_finish_keeps_its_whole_closing_message_and_the_board_serves_it(monkeypatch, tmp_path):
    """Message #74; notes/PLAN-TIME-AND-CORNERS.md, item 11: at a closing sentence, finish_hook.py appends the whole
    closing message to <state_dir>/history/<role>.md under its session's heading - a role with no pane too; a turn
    with no sentence adds nothing. The Board's server gives a session's sections back at /history/<role>/<session> -
    #117: a page of its own, titled "<project> history - <role>, session of <its time>", the text escaped - and
    nothing for another session, a name no role has, or an id that is no plain word. `sessions` names those with a
    section, the page's "whole message" links."""
    import html
    import importlib.util
    import io
    import re
    import threading
    import urllib.error
    import urllib.request
    from conftest import write_project
    monkeypatch.setenv("MISHMERET_CONFIG", write_project(tmp_path))
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-builder")
    monkeypatch.delenv("TMUX_PANE", raising=False)
    monkeypatch.syspath_prepend(PKG)
    spec = importlib.util.spec_from_file_location("finish_hook", os.path.join(PKG, "finish_hook.py"))
    hook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hook)
    popen = hook.subprocess.Popen
    monkeypatch.setattr(hook.subprocess, "Popen", lambda *a, **kw: None)
    for sid, message in (("s-1", "- placeholder <b>work</b>\n## not a heading\n" + SHORT), ("s-2", "still working"),
                         ("s-3", "other work\n" + SHORT), ("s-1", "more work\n" + SHORT)):
        monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps({"hook_event_name": "Stop", "session_id": sid,
                                                                  "last_assistant_message": message})))
        hook.main()
    kept = (tmp_path / "scratch" / "state" / "history" / "ex-builder.md").read_text(encoding="utf-8")
    assert kept.count(" - session s-1\n") == 2 and " - session s-3\n" in kept and "still working" not in kept, kept
    one = hook.section("ex-builder", "s-1")
    assert "placeholder <b>work</b>" in one and "more work" in one and "other work" not in one, one
    assert hook.sessions("ex-builder") == ["s-1", "s-3"] and hook.sessions("ex-verifier") == []
    when = re.match(r"## (\S+ \S+) - session s-1", one).group(1)
    spec = importlib.util.spec_from_file_location("board_server", os.path.join(PKG, "board_server.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    server = bs.ThreadingHTTPServer(("127.0.0.1", 0), bs.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}/history/"
    try:
        with urllib.request.urlopen(base + "ex-builder/s-1") as r:
            page = r.read().decode()
            assert r.headers["Content-Type"] == "text/html; charset=utf-8", r.headers["Content-Type"]
        assert f"<title>Example history - ex-builder, session of {when}</title>" in page, page[:300]
        assert html.escape(one) in page and "<b>work</b>" not in page, "the text escaped, none of it markup"
        assert "--accent:#0b57d0" in page and "--accent:#6ab0ff" in page, "the links' color in both themes"
        monkeypatch.setattr(hook.subprocess, "Popen", popen)
        monkeypatch.setattr(bs.LIVE, "get", lambda: {})
        assert bs.board_view()["history"]["ex-builder"] == ["s-1", "s-3"]
        for path in ("ex-builder/s-2", "ex-nobody/s-1", "ex-builder/..%2Fx", "..%2F..%2Fetc/s-1", "ex-builder"):
            with pytest.raises(urllib.error.HTTPError) as e:
                urllib.request.urlopen(base + path)
            assert e.value.code == 404, path
    finally:
        server.shutdown()
