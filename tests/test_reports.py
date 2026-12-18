"""The reports (size_report, start_reading_report, effort_report) and the draft hook: Girsa's tests of these files,
moved from Girsa at e87b092a, their mechanism's share - against the placeholder project of tests/conftest.py. Their
assertions on the project's own files (its briefs, its agent files, its documents' sizes, its draft check and its
settings.json) stay in the project."""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.join(os.path.dirname(HERE), "mishmeret")
sys.path.insert(0, PKG)
import draft_check_hook  # noqa: E402
import effort_report  # noqa: E402
import size_report  # noqa: E402
import start_reading_report  # noqa: E402


def test_the_size_report_warns_before_a_limit_and_names_where_a_whole_block_goes(tmp_path):
    """The reviewer in Girsa, 2026-10-06: "i've seen a session rewriting some wording to squeeze a few kb out of text
    to make it just barely fit - that is not a good process". size_report flags a start-up document at the config's
    warn_percent of its limit, with the home a WHOLE block goes to. Placeholder files: one at 50% is quiet, one at 90%
    "near", one past its limit "OVER" (and --check fails), a status item past its limit is named, and a role's state
    file past its own limit."""
    sr = size_report
    (tmp_path / "RULES.md").write_text("a" * int(sr.FILES["RULES.md"][0] * 0.9), encoding="utf-8")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "LANES.md").write_text("a" * (sr.FILES["docs/LANES.md"][0] + 1), encoding="utf-8")
    (tmp_path / "docs" / "STATE-ex-builder.md").write_text("s" * (sr.STATE_LIMIT + 1), encoding="utf-8")
    (tmp_path / "docs" / "STATE-ex-operator.md").write_text("s" * (sr.STATE_LIMIT // 2), encoding="utf-8")
    (tmp_path / "STATUS.md").write_text(
        "## Open items\n\nX01. **placeholder**\n" + ("x" * 80 + "\n") * (sr.ITEM_LIMIT // 80 + 10)
        + "\nX02. **small**\n\n## Carried forward\nX03. **not open**\n" + "y" * (sr.ITEM_LIMIT + 1) + "\n",
        encoding="utf-8")
    lines, over = sr.report(str(tmp_path))
    text = "\n".join(lines)
    assert re.search(r"^near RULES\.md: .* move a whole block to RULES-HISTORY\.md$", text, re.M), text
    assert re.search(r"^OVER docs/LANES\.md: .* move a whole block to docs/LANES-PLAN\.md$", text, re.M), text
    assert "status item X01" in text and "a new item" in text and "X02" not in text and "X03" not in text, text
    assert set(over) == {"docs/LANES.md", "status item X01", "docs/STATE-ex-builder.md"}, over
    assert "STATE-ex-operator" not in text, text
    (tmp_path / "docs" / "LANES.md").write_text("a", encoding="utf-8")
    assert sr.report(str(tmp_path / "docs"))[0] == ["every start-up document is under 80% of its limit"]


LIVE_STATED = [   # (a state line, the values live_values finds): each form of notes/PLAN-LIVE-FACTS.md, Design 3
    ("- Girsa pins 5f8c0e4 (every tree, read 12-17 08:12)", ["pins 5f8c0e4"]),
    ("- MISHMERET'S OWN PIN is c37e73b (5df8d57)", ["OWN PIN is c37e73b"]),
    ("told #1195. Newest pins: 05ffece (`nickname`)", ["pins: 05ffece"]),
    ("never before (the pinned f7c1d49 hook reads no argv", ["pinned f7c1d49"]),
    ("4. THE PIN is Mishmeret 15a2e06 since 87145ab9d", ["PIN is Mishmeret 15a2e06"]),
    ("on the pin at 15a2e06", ["pin at 15a2e06"]),
    ("- origin main 499cb0d (the reviewer's word)", ["origin main 499cb0d"]),
    ("(main b8b5d2d; origin/main at 9d2ee4f, the push waits)", ["origin/main at 9d2ee4f"]),
    ("the branch's main is f273d05, its head at ab12cd3", ["main is f273d05", "head at ab12cd3"]),
    ("the Board's server runs it (pid 21466, 12-14 19:30:05)", ["pid 21466"]),
    ("WAITS ON THE REVIEWER: killing pid 47796", ["pid 47796"]),
    # five history forms the verifier found in all 270 hits (#1425): refused, and the advice fits them
    ("Open: --sh. LANDED+PINNED b7f87cd, 37e5567 (mutate.py)", ["PINNED b7f87cd"]),
    ("LANDED 9678bd77..4b1de9f6 (V12); pinned 4b1de9f", ["pinned 4b1de9f"]),
    ("pushed: origin main 9d2ee4f..7986a14", ["origin main 9d2ee4f"]),
    ("main ahead: the own pin d525e0d", ["own pin d525e0d"]),
    ("through the hold fix (5f8c0e4) and own pin 68f4e21", ["own pin 68f4e21"]),
]
LIVE_LEFT = [    # each form Design 3 leaves: history, a branch, a setting, a link
    "whether the guard keys' builds (pinned b330abc) took 1-12",
    "74cde7b on operator-own-pin-e31e0af (its worktree)",
    "its messages are its own since the pin 5f8c0e4 (LANES.md)",
    "FIRST, by patch-id: the own pin move to e31e0af, READY",
    "The watch runs again (pid 47796 stopped on the reviewer's yes)",
    "session (pid 80602) stopped on the reviewer's word",
    "Worktree verifier4, port 8490; Board 8452",
    "a Board link http://127.0.0.1:8451/pid4242 and http://example.org/main%20is%20f273d05",
    "lanes row LANDED 18f5bcd, pinned (V #1323); branch from main ebcade2",
    "a pid 7 of one digit; a pin 5f8c0e of six",
]


def test_a_value_stated_as_now_is_found_and_history_is_not():
    """Rule reach 2 (notes/PLAN-LIVE-FACTS.md): live_values() is the one pattern the LIVE VALUE row and Mishmeret's lane
    check call. Each form it finds, the five history forms it refuses on purpose, and each form it leaves."""
    for line, values in LIVE_STATED:
        assert size_report.live_values(line) == values, line
    for line in LIVE_LEFT:
        assert size_report.live_values(line) == [], line


def test_the_size_report_lists_each_live_value_in_a_state_file_and_fails_no_check(tmp_path):
    """The LIVE VALUE row: each state line stating a value as now, by file and line, with the advice; a report in every
    project, never in `over` (`--check` is each project's gate). A value outside a state file is not read."""
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "STATE-ex-builder.md").write_text(
        "# state\n- Girsa pins 5f8c0e4; origin main 499cb0d\n- since the pin 5f8c0e4\n", encoding="utf-8")
    (tmp_path / "docs" / "STATE-ex-operator.md").write_text("- server (pid 21466)\n", encoding="utf-8")
    (tmp_path / "docs" / "NOTES.md").write_text("- Girsa pins 5f8c0e4\n", encoding="utf-8")
    lines, over = size_report.report(str(tmp_path))
    live = [l for l in lines if l.startswith("LIVE VALUE")]
    advice = size_report.LIVE_ADVICE
    assert live == [f"LIVE VALUE docs/STATE-ex-builder.md:2: pins 5f8c0e4, origin main 499cb0d - {advice}",
                    f"LIVE VALUE docs/STATE-ex-operator.md:1: pid 21466 - {advice}"], lines
    assert over == [] and lines[0] == "every start-up document is under 80% of its limit", lines
    assert "board.py facts" in size_report.LIVE_ADVICE and "log" in size_report.LIVE_ADVICE


def test_each_reports_check_exits_1_on_what_it_finds_and_0_without_it(tmp_path, monkeypatch):
    """`--check` is what the project's gate and lane check run: exit 1 when a document is over its limit, a START READS
    line is faulty, or an agent file's effort differs from the recommendation; 0 with nothing found, and 0 without
    `--check` either way."""
    monkeypatch.setattr(size_report, "report", lambda: (["OVER x"], ["x"]))
    assert size_report.main(["--check"]) == 1 and size_report.main([]) == 0
    monkeypatch.setattr(size_report, "report", lambda: (["fine"], []))
    assert size_report.main(["--check"]) == 0
    monkeypatch.setattr(start_reading_report, "report", lambda **_: (["a"], ["a fault"]))
    assert start_reading_report.main(["--check"]) == 1 and start_reading_report.main([]) == 0
    monkeypatch.setattr(effort_report, "report", lambda: (["a"], ["ex-operator"]))
    assert effort_report.main(["--check"]) == 1 and effort_report.main([]) == 0


def test_the_start_reading_report_sums_each_roles_start_and_refuses_a_log_on_it(tmp_path):
    """Each brief the config's `start_reads.briefs` matches names what its role reads at start on one START READS line;
    the report sums it with what Claude Code loads by itself, and a log (`start_reads.logs`) on the line is a fault.
    Placeholder briefs: a role with the line is summed, one without it is "not moved yet", a log or a missing file is a
    fault, two lines are a fault, a `*` takes the newest match, and an automatic load not found is named."""
    sr = start_reading_report
    roles = tmp_path / ".claude" / "roles"
    roles.mkdir(parents=True)
    (tmp_path / "RULES.md").write_text("r" * 1000, encoding="utf-8")
    (tmp_path / "notes").mkdir()
    for i, name in enumerate(("STEP1-HANDOVER.md", "STEP2-HANDOVER.md")):
        f = tmp_path / "notes" / name
        f.write_text("h" * (100 * (i + 1)), encoding="utf-8")
        os.utime(f, (1_000_000 + i, 1_000_000 + i))
    (roles / "ex-alpha.md").write_text("brief\nSTART READS: RULES.md, notes/STEP*-HANDOVER.md\n", encoding="utf-8")
    (roles / "ex-beta.md").write_text("brief, nothing listed\n", encoding="utf-8")
    (roles / "ex-gamma.md").write_text("START READS: RULES.md, STATUS.md, MISSING.md\n", encoding="utf-8")
    (roles / "ex-delta.md").write_text("START READS: RULES.md\nSTART READS: RULES.md\n", encoding="utf-8")
    (roles / "other-epsilon.md").write_text("START READS: MISSING.md\n", encoding="utf-8")   # not the config's glob
    (tmp_path / "STATUS.md").write_text("log", encoding="utf-8")
    lines, faults = sr.report(str(tmp_path), home=str(tmp_path / "home"))
    alpha = next(line for line in lines if line.startswith("ex-alpha"))
    assert "RULES.md 1.0" in alpha and "notes/STEP*-HANDOVER.md 0.2" in alpha, alpha
    assert any(line.startswith("ex-beta") and "not moved yet" in line for line in lines), lines
    assert any("STATUS.md is a log" in f for f in faults) and any("MISSING.md names no file" in f for f in faults)
    assert "ex-delta: 2 START READS lines - one only" in faults, faults
    # the memory index in the config's transcripts folder for the tree, by the one rule (the audit's item 5)
    memory = dict(sr.auto_loaded(str(tmp_path), home=str(tmp_path / "home")))["the memory index"]
    assert memory == os.path.join(sr.config.transcripts(str(tmp_path)), "memory", "MEMORY.md"), memory
    assert not any(f.startswith("ex-alpha") or "epsilon" in f for f in faults), faults
    assert any(line.startswith("(not counted - the memory index not found at") for line in lines), lines


def test_the_start_reading_report_names_a_brief_over_the_compaction_hooks_cap(tmp_path):
    """notes/PLAN-BRIEF-HOOK.md item 7 (mishmeret-architect's condition 9): a brief over Claude Code's cap with no kept
    part that fits is reported, so its owner sees the hook hands back only its first lines; one with its owner's mark
    that fits, and one under the cap, are not. A line of the report, not a fault: --check stays as it was."""
    sr = start_reading_report
    roles = tmp_path / ".claude" / "roles"
    roles.mkdir(parents=True)
    line = "x" * 63 + "\n"
    (roles / "ex-alpha.md").write_text(line * 400, encoding="utf-8")
    (roles / "ex-beta.md").write_text(line * 30 + sr.KEPT + "\n" + line * 370, encoding="utf-8")
    (roles / "ex-gamma.md").write_text(line * 30, encoding="utf-8")
    lines, faults = sr.report(str(tmp_path), home=str(tmp_path / "home"))
    over = [x for x in lines if "over the hook's" in x]
    assert over == [f"ex-alpha: 25,600 characters, over the hook's 9,500: mark the part handed back after a compaction "
                    f"({sr.KEPT}), or shorten it"], lines
    assert not any("over the hook" in f for f in faults), faults


def test_each_brief_names_the_shared_core_and_its_own_kinds_and_copies_none_of_it(tmp_path, monkeypatch):
    """notes/PLAN-BRIEF-CORE.md item 5 (mishmeret-architect's conditions 5, 6): where the tree has a core, a START READS
    line that does not name it, names another kind's section or lacks its own, and a brief sharing runs of 8 words
    with the core or a kind file (one fault, its count) are faults; a clean brief none. With no core, one line and no
    fault. The core read through its link, else the tree's own mishmeret/briefs/. Placeholder briefs and core."""
    sr = start_reading_report
    roles = tmp_path / ".claude" / "roles"
    roles.mkdir(parents=True)
    rule = "a count or an id in a message is copied from output on screen"
    line = lambda *names: "START READS: " + ", ".join(names) + "\n"
    core, op, bd = ".claude/briefs/core.md", ".claude/briefs/operator.md", ".claude/briefs/builder.md"
    (roles / "ex-operator.md").write_text("Its own words.\n" + line(core, op), encoding="utf-8")
    (roles / "ex-builder.md").write_text(line(core, op), encoding="utf-8")         # another kind's, its own lacking
    (roles / "ex-verifier.md").write_text(line("RULES.md"), encoding="utf-8")      # no core; verifier.md not shipped
    (roles / "ex-ui-steward.md").write_text(f"Rule: {rule}, always.\n" + line(core), encoding="utf-8")
    (tmp_path / "RULES.md").write_text("rules\n", encoding="utf-8")
    lines, faults = sr.report(str(tmp_path), home=str(tmp_path / "home"))
    assert any(x.startswith("(the shared core is not linked") for x in lines), lines
    assert not any("shared core" in f or "kind" in f or "section" in f for f in faults), faults
    assert not any(".claude/briefs/" in f for f in faults), faults            # links each start makes: not yet there
    assert any(x.startswith("ex-operator") and ".claude/briefs/core.md not linked yet" in x for x in lines), lines
    (roles / "ex-verifier.md").write_text(line("RULES.md", ".claude/briefs/cor.md"), encoding="utf-8")
    assert "ex-verifier: .claude/briefs/cor.md is not a file Mishmeret links (core.md, a kind's, LESSONS.md)" in \
        sr.report(str(tmp_path), home=str(tmp_path / "home"))[1]
    (roles / "ex-verifier.md").write_text(line("RULES.md"), encoding="utf-8")
    shipped = tmp_path / "mishmeret" / "briefs"                                  # the tree's own: Mishmeret itself
    shipped.mkdir(parents=True)
    (shipped / "core.md").write_text(f"# The core\n\n- {rule}.\n", encoding="utf-8")
    (shipped / "operator.md").write_text("# The operator\n\n- the pin moves on the reviewer's word alone, never "
                                         "before it is asked.\n", encoding="utf-8")
    (shipped / "builder.md").write_text("# The builder\n", encoding="utf-8")
    links = tmp_path / ".claude" / "briefs"
    links.mkdir()
    for name in ("core.md", "operator.md", "builder.md"):
        os.symlink(shipped / name, links / name)
    lines, faults = sr.report(str(tmp_path), home=str(tmp_path / "home"))
    assert not any(f.startswith("ex-operator") for f in faults), faults
    assert "ex-builder: its START READS line names .claude/briefs/operator.md, another kind's section" in faults
    assert "ex-builder: its START READS line lacks its own section, .claude/briefs/builder.md" in faults
    assert "ex-verifier: its START READS line does not name the shared core, .claude/briefs/core.md" in faults
    assert not any(f.startswith("ex-verifier") and "section" in f for f in faults), faults
    copied = [f for f in faults if f.startswith("ex-ui-steward")]
    assert copied == ["ex-ui-steward: .claude/roles/ex-ui-steward.md shares 7 runs of 8 words with the shared core - "
                      "name the core instead of copying it (the first: \"a count or an id in a message\")"], copied
    (roles / "ex-ui-steward.md").write_text("Rule: the pin moves on the reviewer's word alone, never before it.\n"
                                            + line(core), encoding="utf-8")       # a kind file's words count too
    assert any(f.startswith("ex-ui-steward: .claude/roles/ex-ui-steward.md shares")
               for f in sr.report(str(tmp_path), home=str(tmp_path / "home"))[1])
    (roles / "ex-verifier.md").write_text(line(core, ".claude/briefs/architect.md"), encoding="utf-8")
    assert "ex-verifier: .claude/briefs/architect.md names no file" in sr.report(      # the core linked, it not:
        str(tmp_path), home=str(tmp_path / "home"))[1]                                   # this pin does not ship it
    for name in ("core.md", "operator.md", "builder.md"):                          # no link: the tree's own is read
        (links / name).unlink()
    lines, faults = sr.report(str(tmp_path), home=str(tmp_path / "home"))
    assert "ex-builder: its START READS line lacks its own section, .claude/briefs/builder.md" in faults
    assert "ex-verifier: .claude/briefs/architect.md names no file" in faults           # not beside the tree's core
    assert not any(f.startswith("ex-operator") for f in faults), faults        # its two: beside it, linked next
    assert any(x.startswith("ex-operator") and ".claude/briefs/operator.md not linked yet" in x for x in lines)
    # --pin-core (setup_project.py's check at a pin move): the core this file's tree ships, never the project's link
    other = tmp_path / "other"                                        # the project's link, to another pin's core
    other.mkdir()
    (other / "core.md").write_text("# another pin's core\n", encoding="utf-8")
    os.symlink(other / "core.md", links / "core.md")
    monkeypatch.setattr(sr, "CORE_DIR", str(shipped))
    faults = sr.report(str(tmp_path), home=str(tmp_path / "home"), pin_core=True)[1]
    assert "ex-builder: its START READS line lacks its own section, .claude/briefs/builder.md" in faults, faults
    assert "ex-builder: its START READS line lacks its own section, .claude/briefs/builder.md" not in sr.report(
        str(tmp_path), home=str(tmp_path / "home"))[1]                # the link's core ships no builder section
    monkeypatch.setattr(sr, "CORE_DIR", str(tmp_path / "none"))
    lines, faults = sr.report(str(tmp_path), home=str(tmp_path / "home"), pin_core=True)
    assert lines[0].startswith("(the shared core: this pin ships none") and not any("core" in f for f in faults)


def test_the_effort_report_reads_the_configs_roles_and_flags_a_file_that_differs(tmp_path):
    """The reviewer in Girsa, 2026-10-06: "can you add a gate that checks effort and informs me how each agent is set
    and if you recommend a change?". effort_report lists the model and effort of each agent file of a role the config
    names - in its roles or its `effort` table - beside the user setting and the recommendation, and flags an agent file
    whose effort differs. Placeholder agent files: a differing effort flagged, an equal one not, a role with no
    recommendation shown so, a file of a role the config does not name not read."""
    er = effort_report
    agents = tmp_path / "agents"
    agents.mkdir()
    (agents / "ex-operator.md").write_text("---\nname: ex-operator\nmodel: opus\neffort: max\n---\n", encoding="utf-8")
    (agents / "ex-builder.md").write_text("---\nname: ex-builder\nmodel: opus\neffort: %s\n---\n"
                                          % er.RECOMMENDED["ex-builder"][0], encoding="utf-8")
    (agents / "ex-verifier.md").write_text("---\nmodel: fable\neffort: low\n---\n", encoding="utf-8")
    (agents / "stranger.md").write_text("---\nmodel: opus\neffort: low\n---\n", encoding="utf-8")
    (agents / "LANES.md").write_text("# not an agent file\n", encoding="utf-8")
    assert list(er.agent_files(str(agents))) == ["ex-builder", "ex-operator", "ex-verifier"]
    settings = tmp_path / "settings.json"
    settings.write_text(json.dumps({"modelSettings": {"claude-opus-5-5": {"effortLevel": "low"}}}), encoding="utf-8")
    lines, mismatches = er.report(str(agents), str(settings), env={"CLAUDE_EFFORT": "low"})
    assert mismatches == ["ex-operator"], mismatches
    row = next(line for line in lines if line.startswith("ex-operator"))
    assert "agent file max to %s" % er.RECOMMENDED["ex-operator"][0] in row and "user setting low to" not in row, row
    assert "low" in row.split()[3], row          # the user setting, read for the file's model
    assert any(line.startswith("ex-verifier") and "not in the operator's table" in line for line in lines), lines
    assert any("role (none - started without --agent), running at low" in line for line in lines), lines
    lines, _ = er.report(str(agents), str(settings), env={"CLAUDE_EFFORT": "low", "MISHMERET_ROLE": "ex-builder"})
    assert any("this session: role ex-builder, running at low" in line for line in lines), lines   # session_role
    assert er.AGENTS_DIR.endswith(os.path.join(".claude", "agents")) and er.AGENT_FILE == "{role}.md"


def test_the_draft_hook_runs_the_projects_check_on_a_written_draft_and_blocks_a_failure(tmp_path):
    """The draft hook runs the project's check (`drafts.check`) on a written file whose name `drafts.pattern` matches:
    a failure answers 2 with the config's `failed` sentence (the path in it) and the check's own lines; a pass 0 with
    its `passed` note, sent as the PostToolUse context; any other file, a missing one or bad input 0 and nothing."""
    hook = draft_check_hook
    bad = tmp_path / "draft_placeholder.txt"
    bad.write_text("Hello, a BAD word.\n", encoding="utf-8")
    status, message = hook.run({"tool_input": {"file_path": str(bad)}})
    assert status == 2 and message.startswith(f"the check failed on {bad} - fix the draft:\n"), message
    assert "BAD found in the draft" in message, message
    good = tmp_path / "draft_clean.txt"
    good.write_text("Hello.\n", encoding="utf-8")
    assert hook.run({"tool_input": {"file_path": str(good)}}) == (0, "A draft: its rules are ex's.")
    other = tmp_path / "notes.txt"
    other.write_text("BAD\n", encoding="utf-8")
    assert hook.run({"tool_input": {"file_path": str(other)}}) == (0, "")
    assert hook.run({"tool_input": {"file_path": str(tmp_path / "draft_gone.txt")}}) == (0, "")
    run = lambda event: subprocess.run([sys.executable, os.path.join(PKG, "draft_check_hook.py")], input=event,
                                       capture_output=True, text=True)
    out = run(json.dumps({"tool_input": {"file_path": str(good)}}))
    assert out.returncode == 0 and json.loads(out.stdout)["hookSpecificOutput"] == {
        "hookEventName": "PostToolUse", "additionalContext": "A draft: its rules are ex's."}, out
    out = run(json.dumps({"tool_input": {"file_path": str(bad)}}))
    assert out.returncode == 2 and "BAD found in the draft" in out.stderr and out.stdout == "", out
    out = run("not json")
    assert (out.returncode, out.stdout, out.stderr) == (0, "", ""), out
    # a check that hangs is stopped at the config's timeout and said (the Mishmeret audit's item 17)
    slow = tmp_path / "slow_check.py"
    slow.write_text("import time\ntime.sleep(30)\n", encoding="utf-8")
    assert hook.TIMEOUT == 20
    assert hook.run({"tool_input": {"file_path": str(good)}}, check=str(slow), timeout=1) == (
        2, f"the draft check did not finish in 1 s: {slow} {good}")
