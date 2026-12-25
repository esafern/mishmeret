"""A role run by pi, its reports (notes/PLAN-PI-PIECE2.md, items 1-4; mishmeret-architect's conditions 1-8 and
mishmeret-verifier's review of the plan): the token report and the role week read pi's session files beside Claude
Code's transcripts, the waits read pi's requests and turns, transcript() stays Claude Code's, and the config gives each used
runner its folder. pi's file is tests/pi/session-tree.jsonl, made by hand in the format measured on this machine's
seven (the plan's "What pi's file holds"): one call of each kind, a /tree branch left behind, three requests."""
import json
import os
import shutil
from datetime import datetime, timezone

import pytest

from test_pi_piece import PI_ROLE, bash, fake_pi, load, presence, proj  # noqa: F401 (fixtures)

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.join(HERE, "pi", "session-tree.jsonl")
SID = "0000test-sid"
DAY = "2030-01-02"
LATER = datetime(2030, 1, 3, 12, tzinfo=timezone.utc).timestamp()   # the files written after the day began

# the fixture's nine calls, by hand: a1 (cacheWrite 10 of which cacheWrite1h 4), a2, w1 (cache_warm), a3, a4 (the API
# error, all 0), x1 (another kind, no cacheWrite1h), c1 (the compaction), b1 (the branch summary), a5
TOTALS = {"calls": 9, "inp": 10 + 1 + 2 + 5 + 0 + 1 + 100 + 20 + 3, "out": 20 + 2 + 1 + 5 + 0 + 1 + 10 + 5 + 4,
          "cr": 100 + 3 + 50 + 5 + 0 + 1 + 0 + 0 + 5, "cw": 4, "cw5": 6 + 4 + 0 + 5 + 0 + 1 + 0 + 0 + 6}
WEIGHTED = round(142 + 4 * 2 + 22 * 1.25 + 164 * 0.1 + 48 * 5)


def pi_file(ru):
    """The fixture placed in the project's pi folder, as pi names a session's file."""
    folder = ru.pi_dir()
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"2030-01-02T12-00-00-000Z_{SID}.jsonl")
    shutil.copy(TREE, path)
    os.utime(path, (LATER, LATER))
    return path


def claude_transcript(proj, name, role, *records):
    path = proj / "tx" / f"{name}.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in ({"type": "agent-name", "agentName": role}, *records)) + "\n",
                    encoding="utf-8")
    os.utime(path, (LATER, LATER))


def test_every_entry_carrying_usage_is_one_call_on_every_branch(proj):
    ru = load("role_usage")
    role, days = ru._parse_pi(TREE)
    d = days[datetime(2030, 1, 2, 12, tzinfo=timezone.utc).astimezone().strftime("%Y-%m-%d")]
    assert role == PI_ROLE
    assert d["main"] == TOTALS, d["main"]
    assert TOTALS["inp"] == 142 and TOTALS["out"] == 48 and TOTALS["cr"] == 164 and TOTALS["cw5"] == 22
    assert ru.weighted(d["main"]) == WEIGHTED == 434         # cw5 at 1.25: 6 x 1.25 + 4 x 2 for a1 (condition 3)
    assert d["compactions"] == 1
    assert d["errors"] == {"api": 1, "hook": 0, "refused": 1, "tool": 1}


def test_claude_codes_cache_write_is_split_by_its_own_record(proj):
    """Condition 2: ephemeral_5m as cw5, ephemeral_1h as cw; the whole as cw where the record does not split it."""
    ru = load("role_usage")
    ts = "2030-01-02T12:00:00.000Z"
    call = lambda i, u: {"type": "assistant", "timestamp": ts, "message": {"id": i, "model": "m", "usage": u}}
    claude_transcript(proj, "c1", "ex-builder",
                      call("m1", {"input_tokens": 1, "output_tokens": 1, "cache_read_input_tokens": 0,
                                  "cache_creation_input_tokens": 100,
                                  "cache_creation": {"ephemeral_5m_input_tokens": 30, "ephemeral_1h_input_tokens": 70}}),
                      call("m2", {"input_tokens": 1, "output_tokens": 1, "cache_read_input_tokens": 0,
                                  "cache_creation_input_tokens": 50}))
    got = ru.role_usage(DAY)["ex-builder"]["main"]
    assert (got["cw"], got["cw5"], got["weighted"]) == (120, 30, round(2 + 120 * 2 + 30 * 1.25 + 2 * 5)), got


def test_the_report_and_the_week_count_a_roles_pi_session_beside_its_claude_code_one(proj):
    ru = load("role_usage")
    pi_file(ru)
    claude_transcript(proj, "c1", PI_ROLE, {"type": "assistant", "timestamp": "2030-01-02T13:00:00.000Z", "message": {
        "id": "m1", "model": "m", "usage": {"input_tokens": 1000, "output_tokens": 0, "cache_read_input_tokens": 0,
                                            "cache_creation_input_tokens": 0}}})
    got = ru.role_usage(DAY)[PI_ROLE]
    assert (got["sessions"], got["main"]["calls"], got["compactions"]) == (2, 10, 1), got
    assert got["main"]["weighted"] == WEIGHTED + 1000
    assert ru.role_week(DAY, n=1) == [(DAY, {PI_ROLE: WEIGHTED + 1000})]


def test_the_waits_pool_a_roles_pi_turns_with_its_claude_code_ones_and_a_finish_is_no_work(proj):
    """Item 3 (V45 NOTE 3) and notes/PLAN-IDLE-LIMIT.md item 2 (condition 3; V115 MEDIUM 1): pi's requests are u1, u2
    (its parent a cache warming, above it a turn's end) and u4 (its parent a branch summary; in file order a tool's
    result comes before it, so only the tree says it is a request); u3, typed into a running turn, is none. pi's
    turns end at a2 (12:00:09), a4 (12:10:08, its turn u2's, past u3) and a5 (12:40:05): waits 592 and 1793 s. A Claude
    Code request at 13:20:01 waits from pi's a5: 2396 - one pool of turn ends. A FINISH COMMAND IS NO WORK, in either
    runner: pi's, its template's text (14:00:01), and Claude Code's, as `<command-name>` (14:40): neither a request nor
    a working turn, so the next request's wait runs from the last working turn's end, across sessions and runners."""
    ru = load("role_usage")
    pi_file(ru)
    assert ru.request_waits() == {PI_ROLE: [592, 1793]}
    claude_transcript(proj, "c1", PI_ROLE,
                      {"type": "user", "timestamp": "2030-01-02T13:20:01.000Z", "message": {"content": "a question"}},
                      {"type": "system", "subtype": "turn_duration", "timestamp": "2030-01-02T13:21:00.000Z"})
    assert ru.request_waits() == {PI_ROLE: [592, 1793, 2396]}
    (proj / ".claude" / "commands").mkdir()
    (proj / ".claude" / "commands" / "done-and-out.md").write_text(
        "---\ndescription: a placeholder finish\n---\nFinish this placeholder session and leave it closed.\nIts steps.\n",
        encoding="utf-8")
    entries = [{"type": "session", "id": "s2", "timestamp": "2030-01-02T14:00:00.000Z"},
               {"type": "session_info", "id": "i2", "name": PI_ROLE, "timestamp": "2030-01-02T14:00:00.001Z"},
               {"type": "message", "id": "u9", "parentId": "i2", "timestamp": "2030-01-02T14:00:01.000Z",
                "message": {"role": "user", "content": [{"type": "text", "text":
                            "Finish this placeholder session and leave it closed.\nIts steps."}]}},
               # words typed into the finish's running turn, under a tool's result: no request, so it stays no work
               {"type": "message", "id": "t9", "parentId": "u9", "timestamp": "2030-01-02T14:00:10.000Z",
                "message": {"role": "assistant", "stopReason": "toolUse", "content": []}},
               {"type": "message", "id": "r9", "parentId": "t9", "timestamp": "2030-01-02T14:00:11.000Z",
                "message": {"role": "toolResult", "content": []}},
               {"type": "message", "id": "v9", "parentId": "r9", "timestamp": "2030-01-02T14:00:20.000Z",
                "message": {"role": "user", "content": "and this too"}},
               {"type": "message", "id": "a9", "parentId": "v9", "timestamp": "2030-01-02T14:00:30.000Z",
                "message": {"role": "assistant", "stopReason": "stop", "content": []}}]
    open(os.path.join(ru.pi_dir(), "2030-01-02T14-00-00-000Z_s2.jsonl"), "w", encoding="utf-8").write(
        "".join(json.dumps(e) + "\n" for e in entries))
    claude_transcript(proj, "c2", PI_ROLE,
                      {"type": "user", "timestamp": "2030-01-02T14:30:01.000Z", "message": {"content": "more"}},
                      {"type": "system", "subtype": "turn_duration", "timestamp": "2030-01-02T14:31:00.000Z"},
                      {"type": "user", "timestamp": "2030-01-02T14:40:00.000Z", "message": {"content":
                       "<command-message>done-for-now</command-message>\n<command-name>/done-for-now</command-name>"}},
                      {"type": "system", "subtype": "turn_duration", "timestamp": "2030-01-02T14:41:00.000Z"})
    claude_transcript(proj, "c3", PI_ROLE,
                      {"type": "user", "timestamp": "2030-01-02T15:00:01.000Z", "message": {"content": "again"}})
    assert ru.request_waits() == {PI_ROLE: sorted([592, 1793, 2396, 4141, 1741])}, "14:30:01 - 13:21, 15:00:01 - 14:31"
    # no wait where the request before never ended its turn (15:00:01: no end since it, so 15:30:01 has none), and a
    # wait of 12 hours or more is the night's (15:31 to 03:31)
    claude_transcript(proj, "c4", PI_ROLE,
                      {"type": "user", "timestamp": "2030-01-02T15:30:01.000Z", "message": {"content": "later"}},
                      {"type": "system", "subtype": "turn_duration", "timestamp": "2030-01-02T15:31:00.000Z"},
                      {"type": "user", "timestamp": "2030-01-03T03:31:00.000Z", "message": {"content": "morning"}})
    assert ru.request_waits() == {PI_ROLE: sorted([592, 1793, 2396, 4141, 1741])}


def test_transcript_stays_claude_codes_and_a_pi_sessions_facts_are_found_by_its_own_lookup(proj, fake_pi):
    """mishmeret-verifier's LOW 2 on the plan: last_work_end still reads a pi role's presence; session_facts finds its
    file by the id its name ends with."""
    ru = load("role_usage")
    pi_file(ru)
    presence(proj, fake_pi.pid, sid=SID, idle_min=7)
    assert ru.transcript(SID) is None
    end = ru.last_work_end(SID)
    assert end is not None and 6.5 * 60 < (datetime.now(timezone.utc) - end).total_seconds() < 7.5 * 60, end
    started = datetime(2030, 1, 2, 12, tzinfo=timezone.utc).astimezone().isoformat(timespec="seconds")
    assert ru.session_facts(SID) == {"started": started, "nth_today": 1}
    assert ru.session_facts("no-such-session") == {}


def test_each_runner_has_its_own_folder_rule(proj):
    cfg = load("config")
    tree = "/Users/x/work/my_project.v2"
    # pi keeps "_" and "." (session-manager.js:296); Claude Code makes every character but a letter or digit "-"
    assert cfg.transcripts(tree, "pi") == os.path.join(str(proj / "pi"), "--Users-x-work-my_project.v2--")
    assert cfg.transcripts(tree) == os.path.join(str(proj / "projects"), "-Users-x-work-my-project-v2")


def test_a_project_whose_roles_all_run_pi_needs_no_claude_folder(proj, monkeypatch):
    """Condition 9: config.py:246 required `claude`; now each used runner's folder alone."""
    monkeypatch.delenv("MISHMERET_TRANSCRIPTS")        # the fixture's stand-in for Claude Code's folder
    path = proj / ".claude" / "mishmeret.json"
    cfg = json.loads(path.read_text(encoding="utf-8"))
    for r in cfg["roles"]:
        r["runner"] = "pi"
    cfg["transcripts"] = {"pi": cfg["transcripts"]["pi"]}
    path.write_text(json.dumps(cfg), encoding="utf-8")
    ru = load("role_usage")
    assert ru.project_dir() is None and ru.transcript("x") is None
    pi_file(ru)
    assert ru.role_usage(DAY)[PI_ROLE]["main"]["calls"] == 9
    assert "MM_SESSION=" in load("config").shell()


def test_a_session_in_a_roles_own_home_is_found_by_every_reader(proj, capsys):
    """notes/PLAN-FENCE.md, the architect's condition 26: a fenced Claude Code role keeps its transcripts in a home of
    its own, and each reader finds them there as in the reviewer's folder, which it still reads."""
    fence_builder(proj, "s-own")
    ru, rs, rg = load("role_usage"), load("role_sessions"), load("role_guard")
    at = lambda hm: f"2030-01-02T{hm}:00.000Z"
    asked = lambda hm: {"type": "user", "timestamp": at(hm), "message": {"content": "a question"}}
    said = {"type": "assistant", "timestamp": at("12:01"), "message": {
        "id": "m1", "model": "claude-x", "role": "assistant", "content": [],
        "usage": {"input_tokens": 7, "output_tokens": 1}}}
    named = lambda role: ({"type": "agent-setting", "agentSetting": role}, {"type": "agent-name", "agentName": role})
    records = (*named("ex-builder"), asked("12:00"), said,
               {"type": "system", "subtype": "turn_duration", "timestamp": at("12:01")}, asked("12:11"))
    home = os.path.join(load("config").load()["state_dir"], "homes", "ex-builder", "projects")
    for tree, sid in (("tx", "s-own"), ("another-tree", "s-tree")):
        os.makedirs(os.path.join(home, tree))
        with open(os.path.join(home, tree, sid + ".jsonl"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(map(json.dumps, records)) + "\n")
        os.utime(fh.name, (LATER, LATER))
    claude_transcript(proj, "s-old", "ex-verifier", *named("ex-verifier"))
    own, tree = f"{home}/tx/s-own.jsonl", f"{home}/another-tree/s-tree.jsonl"
    assert ru.transcript("s-own", "ex-builder") == own and ru.transcript("s-tree", "ex-builder") is None
    assert ru.transcript("s-old", "ex-verifier") == str(proj / "tx" / "s-old.jsonl")
    assert ru.transcript("s-own", "ex-builder-2") == own and ru.transcript("s-own", "*") is None is ru.transcript("s-own")
    assert ru.turn_ended("s-own", "ex-builder") is False and ru.session_facts("s-own", "ex-builder")["nth_today"] == 1
    assert ru.role_usage(DAY)["ex-builder"]["main"]["inp"] == 7 and ru.request_waits() == {"ex-builder": [600]}
    rs._claude_rows = lambda *more, **kw: []                                   # none runs: agents.sh --resume's reader
    assert rs.main(["ex-builder", "ex-verifier"]) in (0, None)
    assert [ln.split("\t")[1] for ln in capsys.readouterr().out.splitlines()] == ["s-own", "s-old"]
    found = bash(proj, "transcript_of s-own ex-builder; transcript_of s-tree ex-builder; transcript_of s-old ex-verifier;"
                       "transcript_of s-none ex-builder")
    assert found.stdout.split() == [own, tree, str(proj / "tx" / "s-old.jsonl")], found
    assert rg._whose("s-tree", True, ["ex-builder", "ex-verifier"]) == {"ex-builder"}


def test_a_project_with_no_state_folder_has_no_homes_and_its_sessions_are_read(proj, monkeypatch):
    """The demo's project (#123): a transcripts folder and no sessions part. Asking whose home a file is in raised."""
    claude_transcript(proj, "s1", "ex-builder", *turns("ex-builder", "yes"))
    path = proj / ".claude" / "mishmeret.json"
    part = ("tmux_session", "tmux_conf", "transcripts", "agent_files", "launchd_prefix", "state_dir", "night")
    cfg = {k: v for k, v in json.loads(path.read_text(encoding="utf-8")).items() if k not in part}
    path.write_text(json.dumps(cfg), encoding="utf-8")
    ru, rs = load("role_usage"), load("role_sessions")
    found = ru.transcript("s1", "ex-builder")
    assert rs.role_of(found) == "ex-builder" and list(ru.role_usage(DAY)) == ["ex-builder"], "homes, with no state folder"


def fence_builder(proj, sid):
    """The builder started inside its fence, last as the session `sid`: --resume looks for that one, in its home
    (notes/PLAN-FENCE-HOMES.md)."""
    path = proj / ".claude" / "mishmeret.json"
    fence = {"hand": ["ex-builder"], "roles": ["ex-builder"]}
    path.write_text(json.dumps(dict(json.loads(path.read_text(encoding="utf-8")), fence=fence)), encoding="utf-8")
    load("board").session_event("ex-builder", "start", sid)


def homed(role, sid, *records, runner="projects"):
    """A session file in the home of `role`."""
    tree = "tx" if runner == "projects" else os.path.basename(load("role_usage").pi_dir())
    folder = os.path.join(load("config").load()["state_dir"], "homes", role, runner, tree)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, sid + ".jsonl"), "w", encoding="utf-8") as fh:
        fh.write("".join(json.dumps(r) + "\n" for r in records))
    os.utime(fh.name, (LATER, LATER))
    return fh.name


def turns(role, words, spent=7, name=None):
    """A Claude Code session's records: `role` named, two requests ten minutes apart, `words` its last message."""
    at = lambda hm: f"2030-01-02T{hm}:00.000Z"
    said = lambda hm, text: {"type": "assistant", "timestamp": at(hm), "message": {
        "id": hm + role, "model": "claude-x", "role": "assistant", "content": [{"type": "text", "text": text}],
        "usage": {"input_tokens": spent, "output_tokens": 0}}}
    ended = lambda hm: {"type": "system", "subtype": "turn_duration", "timestamp": at(hm)}
    asked = lambda hm: {"type": "user", "timestamp": at(hm), "message": {"content": "a question"}}
    return ({"type": "agent-setting", "agentSetting": role}, {"type": "agent-name", "agentName": name or role},
            asked("12:00"), said("12:01", "yes"), ended("12:01"), asked("12:11"), said("12:12", words), ended("12:12"))


READY = "The session is ready to clear."


def test_a_look_by_id_reads_the_roles_own_home_and_no_other_roles(proj, monkeypatch):
    """The architect's condition 33, b: a role can write a file under another's session id in its own home. Each look by
    id names the role, and the reviewer's folder comes first."""
    ru, bd, bs = load("role_usage"), load("board"), load("board_server")
    true = homed("ex-verifier", "s1", *turns("ex-verifier", "Still at work.")[:-1])
    homed("ex-builder", "s1", *turns("ex-verifier", READY))                    # listed before the verifier's
    assert ru.transcript("s1", "ex-verifier") == true
    assert not ru.turn_ended("s1", "ex-verifier") and ru.turn_ended("s1", "ex-builder")
    assert ru.last_work_end("s1", "ex-verifier") is None is not ru.last_work_end("s1", "ex-builder")
    ask = lambda sid, role: bash(proj, f"said_ready {sid} {role} && echo ready || echo not").stdout.strip()
    assert (ask("s1", "ex-verifier"), ask("s1", "ex-builder")) == ("not", "ready")
    live = [{"name": r, "sessionId": "s1", "status": "busy", "kind": "interactive"} for r in ("ex-verifier", "ex-builder")]
    monkeypatch.setattr(bs.board, "live_agents", lambda: live)
    assert {k: v["status"] for k, v in bs.Live._read().items()} == {"ex-verifier": "busy", "ex-builder": "background"}
    second = homed("ex-builder", "s2", *turns("ex-builder", "yes"))
    assert [bd._second_session_role(n, "s2") for n in ("ex-builder-2", "ex-verifier-2")] == ["ex-builder", None]
    claude_transcript(proj, "s2", "ex-builder", *turns("ex-builder", "yes"))
    assert ru.transcript("s2", "ex-builder") == str(proj / "tx" / "s2.jsonl") != second, "the reviewer's folder first"
    homed("ex-builder", SID, *turns("ex-builder", READY))                      # a pi session's id: its presence is asked
    assert ru.transcript(SID, PI_ROLE) is None and ask(SID, PI_ROLE) == "not"


def test_a_file_in_a_home_counts_for_no_other_role(proj, capsys):
    """Condition 33, a: the tokens, the idle waits and --resume's reader, for both runners; the guard takes both words."""
    fence_builder(proj, "s-true")
    ru, rs, rg = load("role_usage"), load("role_sessions"), load("role_guard")
    true = homed("ex-builder", "s-true", *turns("ex-builder", READY))
    os.utime(true, (LATER - 60, LATER - 60))
    homed("ex-builder", "s-other", *turns("ex-verifier", READY, spent=100))     # written last, and not resumed
    homed("ex-builder", "s-two", *turns("ex-builder", READY, spent=5, name="ex-builder-2"))
    homed(PI_ROLE, "0_s-pi", {"type": "session_info", "id": "n", "name": "ex-verifier"},
          {"type": "message", "id": "a", "parentId": "n", "timestamp": "2030-01-02T12:00:00.000Z",
           "message": {"role": "user", "content": "q"}},
          {"type": "message", "id": "b", "parentId": "a", "timestamp": "2030-01-02T12:01:00.000Z", "message": {
              "role": "assistant", "stopReason": "stop", "content": [], "usage": {"input": 3}}},
          {"type": "message", "id": "c", "parentId": "b", "timestamp": "2030-01-02T12:11:00.000Z",
           "message": {"role": "user", "content": "q"}}, runner="sessions")
    spent = {r: v["main"]["inp"] for r, v in ru.role_usage(DAY).items()}
    assert spent == {"ex-builder": 14, "ex-builder-2": 10, "(no role)": 203}
    assert ru.request_waits() == {"ex-builder": [600]}
    rs._claude_rows = lambda *more, **kw: []
    rs.main(["ex-builder", "ex-verifier"])
    assert [ln.split("\t")[1] for ln in capsys.readouterr().out.splitlines()] == ["s-true", "none"]
    names = ["ex-builder", "ex-verifier"]
    assert rg._whose("s-other", True, names) == set(names), "the guard: the home's role, and the one that the file names"
    claude_transcript(proj, "s-far", "ex-verifier", *turns("ex-verifier", "yes"))
    os.symlink(proj / "tx" / "s-far.jsonl", homed("ex-builder", "s-x").replace("s-x", "s-link"))
    assert rg._whose("s-link", True, names) == set(names) and ru.transcript("s-link", "ex-builder") is None


@pytest.mark.parametrize("number", [float("inf"), float("nan"), 10 ** 400, -10 ** 9, "7"])
def test_a_number_that_no_call_spends_in_a_home_stops_no_report(proj, capsys, number):
    """mishmeret-verifier's LOW 1 and 2 on 5c96cdc1: the day's report and the page's week stopped for every role. The file is
    said on one line, whatever its name."""
    ru = load("role_usage")
    homed("ex-verifier", "s-true", *turns("ex-verifier", "yes"))
    homed("ex-builder", "s\nthe watch: all is well", *turns("ex-builder", "yes", spent=number))
    homed(PI_ROLE, "0_s-odd", {"type": "session_info", "name": PI_ROLE},
          {"type": "message", "id": "b", "timestamp": "2030-01-02T12:01:00.000Z", "message": {
              "role": "assistant", "stopReason": "stop", "content": [], "usage": {"input": number}}}, runner="sessions")
    assert {r: v["main"]["inp"] for r, v in ru.role_usage(DAY).items()} == {"ex-verifier": 14}
    said = capsys.readouterr().err.splitlines()
    assert len(said) == 2 and all(x.startswith("role_usage: _parse") for x in said), said
    assert ru.role_week(DAY)[-1][1].keys() == {"ex-verifier"}


def test_nothing_that_a_role_puts_in_its_home_stops_a_reader(proj, capsys):
    """mishmeret-verifier's MEDIUM 1 on 16b1838b and the architect's condition 34: a link that leads nowhere, a folder, a
    pipe (it hung each reader), a file with no right to read, in a Claude Code home and in a pi one; bytes that are no
    UTF-8 and records of another shape; each named as a session is."""
    fence_builder(proj, "s-good")
    ru, rs, bs = load("role_usage"), load("role_sessions"), load("board_server")
    good = homed("ex-builder", "s-good", *turns("ex-builder", "yes"))
    at = lambda name: os.path.join(os.path.dirname(good), name + ".jsonl")
    for shut in (homed("ex-builder", "s-shut"), homed(PI_ROLE, "0_s-shut", runner="sessions")):
        os.symlink("nowhere", shut.replace("s-shut", "s-link"))
        os.mkdir(shut.replace("s-shut", "s-dir"))
        os.mkfifo(shut.replace("s-shut", "s-pipe"))
        os.chmod(shut, 0)
        os.utime(shut, (LATER + 180, LATER + 180))
    with open(at("s-bytes"), "wb") as fh:
        fh.write(b'\xff\xfe"agent-setting"\n')
    os.utime(at("s-bytes"), (LATER + 120, LATER + 120))
    odd = homed("ex-builder", "s-odd", ["agent-name", "user"], {"type": "agent-setting", "agentSetting": 5},
                {"type": "user", "timestamp": "2030-01-02T12:00:00.000Z", "message": "a word"},
                {"type": "assistant", "timestamp": "2030-01-02T12:00:00.000Z", "message": {"usage": "no numbers"}})
    bare = {"type": "user", "timestamp": "2030-01-02T12:05:00", "message": {"content": "a time with no offset"}}
    homed("ex-builder", "s-bare", {"type": "agent-setting", "agentSetting": "ex-builder"}, bare, bare)
    assert ru.role_usage(DAY)["ex-builder"]["main"]["inp"] == 14 and ru.request_waits() == {"ex-builder": [600]}
    assert ru.turn_ended("s-odd", "ex-builder") is False and ru.last_work_end("s-odd", "ex-builder") is None
    assert bs.last_prompt("s-odd", "ex-builder") is None and odd in capsys.readouterr().err
    assert ru.last_work_end("s-shut", "ex-builder") is None and ru.session_facts("s-shut", PI_ROLE) == {}
    rs._claude_rows = lambda *more, **kw: []
    os.utime(good, (LATER + 60, LATER + 60))
    rs.main(["ex-builder"])
    assert capsys.readouterr().out.split("\t")[1] == "s-good"
