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
    assert ru.transcript("s-own") == own and ru.transcript("s-tree") is None
    assert ru.transcript("s-old") == str(proj / "tx" / "s-old.jsonl")
    assert ru.role_usage(DAY)["ex-builder"]["main"]["inp"] == 7 and ru.request_waits() == {"ex-builder": [600]}
    rs._claude_rows = lambda *more, **kw: []                                   # none runs: agents.sh --resume's reader
    assert rs.main(["ex-builder", "ex-verifier"]) in (0, None)
    assert [ln.split("\t")[1] for ln in capsys.readouterr().out.splitlines()] == ["s-own", "s-old"]
    found = bash(proj, "transcript_of s-own; transcript_of s-tree; transcript_of s-old; transcript_of s-none")
    assert found.stdout.split() == [own, tree, str(proj / "tx" / "s-old.jsonl")], found
    assert rg._whose("s-tree", True, ["ex-builder", "ex-verifier"]) == {"ex-builder"}
