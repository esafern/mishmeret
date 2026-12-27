"""The config loader (mishmeret/config.py): exact fields, typed, overridden by MISHMERET_<FIELD>, and every field read
by some module. A placeholder project; no project's names."""
import glob
import json
import os
import re
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.join(os.path.dirname(HERE), "mishmeret")
sys.path.insert(0, PKG)
import config  # noqa: E402


def sample():
    return {
        "repository": "https://example.org/mishmeret.git", "mishmeret_commit": "0" * 40, "project": "Example",
        "nickname": "Ex",
        "roles": [
            {"name": "ex-operator", "short": "operator", "colour": "#111111", "page_light": "#222222",
             "page_dark": "#333333", "corner": True, "tmux": True},
            {"name": "ex-builder", "short": "builder", "colour": "#444444", "page_light": "#555555",
             "page_dark": "#666666", "corner": True, "tmux": True},
            {"name": "ex-helper", "short": "helper", "colour": "", "page_light": "", "page_dark": "",
             "corner": False, "tmux": False}],
        "page_order": ["builder", "operator"], "operator": "ex-operator", "board_dir": "~/board",
        "board_port": 9450, "terminal": "tmux", "background": False, "tmux_session": "ex", "tmux_conf": "~/.tmux-ex.conf",
        "tmux_socket": "ex-own",
        "claude_projects": "~/.claude/projects",
        "agent_files": ".claude/agents/{role}.md", "python": "venv/bin/python", "launchd_prefix": "org.example", "state_dir": "scratch/state",
        "night": {"check_every": 1, "you_idle": 2, "role_idle": 3, "landed_quiet": 4, "poll": 5, "context_limit": 6,
                  "gap": 7, "finish_command": "/done-for-now", "finish_exit_command": "/done-and-out",
                  "finish_pause": 90},
        "sizes": {"warn_percent": 80, "files": {"RULES.md": [1000, "RULES-HISTORY.md"]}, "status_file": "STATUS.md",
                  "item_pattern": r"^(X[0-9]{2})\. ", "item_limit": 3000, "item_home": "a new item",
                  "state_files": "STATE-*.md", "state_limit": 600, "state_home": "the log"},
        "start_reads": {"briefs": "roles/ex-*.md", "logs": ["STATUS.md"]},
        "effort": {"ex-operator": ["high", "bookkeeping"]},
        "drafts": {"pattern": r"^draft_.*\.txt$", "check": "tools/check.py", "passed": "passed", "failed": "{path}", "timeout": 20},
        "guard": {"homes": "homes.json", "fallback_roots": ["~/book"], "trees": ["~/checkout"], "foreign": [],
                  "main": "main", "retired_remotes": [], "handover": ["~/Downloads"],
                  "checks": ["pytest"], "precommit": ".claude/hooks/time_check.py",
                  "refs": {"refs/tags/known-good": "ex-operator"},
                  "tools": {"mcp__ex-host__*": ["ex-operator"], "mcp__ex-browser__*": ["*"]},
                  "sensitive_paths": ["~/.config/ex/token.json"], "scripts": {"tools/ex_cli.py": ["ex-operator"]},
                  "tracked_writes": {"generated": ["notes/*/mutations*.json"]},
                  "push_check": "tools/push_check.sh"},      # notes/PLAN-PUSH-HOOK.md
        "land": {"planned": "ex-builder", "verifier": "ex-operator", "lane_check": "tools/lanes.py",
                 "ledger": "rulings.jsonl", "server": {"entry": "app/server.py", "folders": ["app"], "page": "page/"},
                 "gate_sets": {"landing": ["tests/test_a.py"]}, "gate_env": {}, "hand_run": {}, "gate_timeout": 1800,
                 "verdict": True},
        "budget": {"warn_percent": 70},
        "expiring": [{"name": "a placeholder login", "who": "the reviewer", "how": "placeholder steps",
                      "source": {"date": "2030-01-02"}}],
        "projects": {"Other": {"config": "~/work/other/.mishmeret/config.json", "accept": ["other-operator"]}},
        "favicon": ".mishmeret/icon.png", "cpu_watch": {"also": ["Other/other-operator"]},
        "slots": 3, "fence": {"hand": ["ex-builder"]}}


@pytest.fixture
def write(tmp_path, monkeypatch):
    for k in list(os.environ):
        if k.startswith("MISHMERET_"):
            monkeypatch.delenv(k)
    config._LOADED.clear()

    def _write(cfg):
        (tmp_path / ".claude").mkdir(exist_ok=True)
        p = tmp_path / ".claude" / "mishmeret.json"
        p.write_text(json.dumps(cfg), encoding="utf-8")
        monkeypatch.setenv("MISHMERET_CONFIG", str(p))
        config._LOADED.clear()
        return p
    return _write


def test_the_sample_loads_and_its_root_is_the_config_files_project(write, tmp_path):
    write(sample())
    cfg = config.load()
    assert cfg["board_port"] == 9450 and cfg["night"]["gap"] == 7
    assert config.root() == str(tmp_path)
    assert config.role_names() == ["ex-operator", "ex-builder", "ex-helper"]
    assert config.role_names(tmux=True) == ["ex-operator", "ex-builder"]
    assert config.expand("venv/bin/python") == os.path.join(str(tmp_path), "venv/bin/python")
    assert cfg["transcripts"] == {"claude": "~/.claude/projects"} and "claude_projects" not in cfg    # its old name
    # the transcripts' folder Claude Code keeps for a tree, under transcripts' claude: every character but a letter or digit
    # made "-" (the audit's item 5: one reader replaced only "/" and ".", so "my_project" missed its memory index)
    assert config.transcripts("/Users/x/work/my_project.v2") == os.path.expanduser(
        "~/.claude/projects/-Users-x-work-my-project-v2")


@pytest.mark.parametrize("change, said", [
    (lambda c: c.pop("board_port"), "the board part is all its fields or none - it has board_dir, page_order, budget, "
                                    "lacks board_port"),
    (lambda c: c.update(extra=1), "unknown extra"),
    (lambda c: c["night"].pop("gap"), "night: missing gap"),
    (lambda c: c["night"].update(finish_command=5), "night.finish_command must be str"),
    (lambda c: c["night"].update(finished_quiet=120), "night: unknown finished_quiet"),
    (lambda c: c["roles"][0].pop("tmux"), "roles[0] needs short, colour, page_light, page_dark, corner, tmux - the Board "
                                          "and the sessions draw each role"),
    (lambda c: c.update(board_port="x"), "board_port must be int"),
    (lambda c: c.update(board_port=True), "board_port must be int"),
    (lambda c: c.update(slots=0), "slots must be 1 or more, not 0"),
    (lambda c: c.update(operator="nobody"), "operator 'nobody' is not one of the roles"),
    (lambda c: c.update(page_order=["builder"]), "page_order must name each role with a corner once"),
    (lambda c: c["roles"][2].update(colour="#777777"), 'roles[2].colour must be "" (the role is not drawn)'),
    (lambda c: c["roles"][0].update(page_dark=""), "roles[0].page_dark must be a colour"),
    (lambda c: c["sizes"].pop("item_limit"), "sizes: missing item_limit"),
    (lambda c: c["drafts"].update(extra="x"), "drafts: unknown extra"),
    (lambda c: c["start_reads"].update(logs="STATUS.md"), "start_reads.logs must be list"),
    (lambda c: c["sizes"]["files"].update({"A.md": [100]}), "sizes.files: A.md must be [int, str]"),
    (lambda c: c["sizes"]["files"].update({"A.md": ["100", "home"]}), "sizes.files: A.md must be [int, str]"),
    (lambda c: c["effort"].update({"ex-builder": "high"}), "effort: ex-builder must be [str, str]"),
    (lambda c: c["guard"].update(checks="pytest"), "guard.checks must be list"),
    (lambda c: c["land"]["server"].pop("page"), "land.server: missing page"),
    (lambda c: c["land"].update(planned="nobody"), "land.planned 'nobody' is not one of the roles"),
    (lambda c: c["land"].update(gate_sets={"quick": []}), "land.gate_sets must hold `landing`"),
    (lambda c: c["land"].update(gate_env={"other": {}}), "land.gate_env name only its sets"),
    (lambda c: c.pop("budget"), "the board part is all its fields or none - it has board_dir, board_port, page_order, "
                                "lacks budget"),
    (lambda c: c.pop("night"), "the sessions part is all its fields or none"),
    (lambda c: c.pop("claude_projects"), "the sessions part is all its fields or none"),
    (lambda c: c.update(transcripts={"claude": "~/t"}), "claude_projects is transcripts' old name - give transcripts alone"),
    (lambda c: c.pop("claude_projects") and c.update(transcripts={"claude": "~/t", "gemini": "~/g"}),
     "transcripts gives a runner of claude, pi its folder, by the runner's name"),
    # no default folder (notes/PLAN-PI-PIECE2.md, item 4; mishmeret-architect's condition 7): a runner a role uses
    (lambda c: c.pop("claude_projects") and c.update(transcripts={"pi": "~/p"}),
     "transcripts gives no folder for claude, which ex-operator runs"),
    (lambda c: c["roles"][1].update(runner="pi"), "transcripts gives no folder for pi, which ex-builder runs"),
    (lambda c: c.pop("claude_projects") and c.update(transcripts={"claude": ""}), "transcripts gives a runner"),
    (lambda c: c.pop("claude_projects") and c.update(transcripts="~/t"), "transcripts must be dict"),
    (lambda c: c["budget"].update(warn_percent="80"), "budget.warn_percent must be int"),
    (lambda c: c["budget"].update(warn_percent=0), "budget.warn_percent must be 1 to 100, not 0"),
])
def test_a_field_missing_unknown_or_of_the_wrong_kind_is_refused_by_name(write, change, said):
    cfg = sample()
    change(cfg)
    write(cfg)
    with pytest.raises(config.ConfigError) as e:
        config.load()
    assert said in str(e.value)


def test_a_project_without_the_optional_fields_loads_and_each_reader_takes_them_as_off(write, tmp_path):
    """config.OPTIONAL (girsa-architect, MISHMERET-OWN-CLAUDE-ARCHITECT.md in Girsa, 3): a project with no Python for
    tmux roles, no drafts, no list of homes, no pre-commit hook, no ledger and no review server loads; each reader, run
    on that config: no file is a draft, the corpus roots are the fallback alone, the server loads nothing and asks for
    no restart, no ledger is copied, there is no hook to install, and the shell form says MM_PYTHON=''. A required one
    absent is still refused (above). The parts a project may leave out whole, and a role's drawing keys, are the next
    test's; `claude_projects`, transcripts' old name, stands for its part here."""
    cfg = sample()
    for dotted in config.OPTIONAL:
        parent, _, key = dotted.rpartition(".")
        if (not parent and (key in config.PART_OF or key == "claude_projects")) or (
                parent == "roles" and key in config.DRAWN):
            continue
        held = cfg[parent] if parent else cfg
        for table in held if isinstance(held, list) else [held]:       # roles.runner: a key of each role's entry
            table.pop(key, None) if isinstance(held, list) else table.pop(key)
    write(cfg)
    loaded = config.load()
    assert not {"python", "drafts"} & set(loaded) and not {"homes", "precommit"} & set(loaded["guard"])
    (tmp_path / "draft_x.txt").write_text("BAD", encoding="utf-8")
    probe = (
        "import io, json, sys\n"
        "import draft_check_hook as d, role_guard as rg, land, time_precommit as t, expiring as x\n"
        f"print(d.run({{'tool_input': {{'file_path': {str(tmp_path / 'draft_x.txt')!r}}}}}))\n"
        "print(rg.CORPUS_ROOTS, land.server_loads('.'), land.LEDGER, land.SERVER_CODE_FOLDERS, x.rows())\n"
        "try:\n    t.install()\nexcept SystemExit as e:\n    print(e)\n")
    out = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, env=os.environ, cwd=PKG)
    assert out.returncode == 0, out.stderr
    assert out.stdout.splitlines() == ["(0, '')", "() set() None () []",           # no homes and no fallback roots
                                       "the project's config names no guard.precommit - there is no hook to install"]
    shell = subprocess.run([sys.executable, os.path.join(PKG, "config.py"), "--shell"], capture_output=True, text=True,
                           env=os.environ)
    assert "MM_PYTHON=''" in shell.stdout.splitlines(), shell.stderr
    # the two commands that end a session (2026-11-10): a project with no role in tmux names neither, and the shell
    # form then carries neither - the night and morning runs stop on that (tests/test_sessions.py); with them, both
    assert not {"finish_command", "finish_exit_command", "finish_pause"} & set(loaded["night"]) \
        and loaded["night"]["gap"] == 7
    assert "MM_NIGHT_FINISH" not in shell.stdout and "MM_NIGHT_GAP=7" in shell.stdout.splitlines(), shell.stdout
    write(sample())
    shell = subprocess.run([sys.executable, os.path.join(PKG, "config.py"), "--shell"], capture_output=True, text=True,
                           env=os.environ)
    assert {"MM_NIGHT_FINISH_COMMAND=/done-for-now", "MM_NIGHT_FINISH_EXIT_COMMAND=/done-and-out"} <= \
        set(shell.stdout.splitlines()), shell.stdout


def test_an_environment_variable_overrides_its_field_and_a_night_key(write, monkeypatch):
    write(sample())
    monkeypatch.setenv("MISHMERET_BOARD_DIR", "/elsewhere")
    monkeypatch.setenv("MISHMERET_BOARD_PORT", "9999")
    monkeypatch.setenv("MISHMERET_NIGHT_POLL", "50")
    cfg = config.load()
    assert (cfg["board_dir"], cfg["board_port"], cfg["night"]["poll"]) == ("/elsewhere", 9999, 50)


def test_the_shell_form_quotes_every_value(write):
    write(dict(sample(), project="Ex ample's"))
    out = subprocess.run([sys.executable, os.path.join(PKG, "config.py"), "--shell"], capture_output=True, text=True,
                         env=os.environ)
    assert out.returncode == 0, out.stderr
    got = subprocess.run(["bash", "-c", 'eval "$1"; printf "%s|%s|%s" "$MM_PROJECT" "$MM_ROLES" "$MM_NIGHT_GAP"',
                          "-", out.stdout], capture_output=True, text=True)
    assert got.stdout == "Ex ample's|ex-operator ex-builder|7"


def test_a_role_may_name_its_runner_and_the_shell_form_lists_the_pi_roles(write):
    """notes/PLAN-PI-ROLE.md: a role entry's OPTIONAL `runner` - absent or "claude" (Claude Code) or "pi"; any other
    refused by name. agents.sh reads the pi roles from MM_PI_ROLES."""
    cfg = sample()
    cfg["roles"][1]["runner"] = "pi"
    cfg["roles"][0]["runner"] = "claude"
    cfg["transcripts"] = {"claude": cfg.pop("claude_projects"), "pi": "~/.pi/agent/sessions"}
    write(cfg)
    loaded = config.load()
    assert [r.get("runner") for r in loaded["roles"]] == ["claude", "pi", None]
    out = subprocess.run([sys.executable, os.path.join(PKG, "config.py"), "--shell"], capture_output=True, text=True,
                         env=os.environ)
    got = subprocess.run(["bash", "-c", 'eval "$1"; printf "%s" "$MM_PI_ROLES"', "-", out.stdout], capture_output=True,
                         text=True)
    assert out.returncode == 0 and got.stdout == "ex-builder", (out.stderr, got.stdout)
    for bad in ("codex", "", 1):
        cfg["roles"][1]["runner"] = bad
        write(cfg)
        with pytest.raises(config.ConfigError, match=r"roles\[1\]\.runner"):
            config.load()


def test_a_roles_kinds_come_from_the_keys_else_its_own_kind_and_never_both(write):
    """notes/PLAN-BRIEF-CORE.md item 3 (mishmeret-architect's condition 6): config.kinds - the operator, land.verifier,
    land.planned, in that order, so a role two name is both; a role none names, its OPTIONAL `kind`, one of KINDS;
    another value refused, and a `kind` on a role a key names refused even when it agrees."""
    cfg = sample()
    assert cfg["operator"] == cfg["land"]["verifier"] == "ex-operator" and cfg["land"]["planned"] == "ex-builder"
    other = next(r for r in cfg["roles"] if r["name"] not in ("ex-operator", "ex-builder"))
    other["kind"] = "architect"
    write(cfg)
    assert config.kinds("ex-operator") == ["operator", "verifier"] and config.kinds("ex-builder") == ["builder"]
    assert config.kinds(other["name"]) == ["architect"] and config.kinds("ex-nobody") == []
    assert config.KINDS == ("operator", "verifier", "builder", "architect")
    for bad, said in (("x", "kind must be one of operator, verifier, builder, architect, not 'x'"), ("builder", None)):
        cfg = sample()
        next(r for r in cfg["roles"] if r["name"] == ("ex-builder" if said is None else other["name"]))["kind"] = bad
        write(cfg)
        with pytest.raises(config.ConfigError) as e:
            config.load()
        assert (said or "ex-builder is builder by the config's keys") in str(e.value), e.value


def test_a_roles_on_call_policy_is_checked_and_the_shell_form_lists_the_roles_left_to_their_work(write):
    """notes/PLAN-RELATIONSHIPS.md step 2 (the reviewer, 2026-11-30, for every project; girsa-architect's D6): a role
    entry's OPTIONAL `on_call` - `idle` seconds, `percentile` 50-99 (notes/PLAN-IDLE-LIMIT.md item 1), `morning` true or
    false, `with` another role - each other form refused by name, "mean" as retired, and a role on call needs a pane.
    agents.sh leaves MM_CALLED (on call, not `morning`) down at a start."""
    cfg = sample()
    tmuxed = [i for i, r in enumerate(cfg["roles"]) if r.get("tmux")]
    assert len(tmuxed) >= 2, cfg["roles"]
    a, b = tmuxed[:2]
    cfg["roles"][a]["on_call"] = {"idle": 7200, "morning": True}
    cfg["roles"][b]["on_call"] = {"idle": 7200, "percentile": 95, "with": cfg["roles"][a]["name"]}
    write(cfg)
    assert [r.get("on_call") for r in config.load()["roles"]][b] == \
        {"idle": 7200, "percentile": 95, "with": cfg["roles"][a]["name"]}
    out = subprocess.run([sys.executable, os.path.join(PKG, "config.py"), "--shell"], capture_output=True, text=True,
                         env=os.environ)
    got = subprocess.run(["bash", "-c", 'eval "$1"; printf "%s" "$MM_CALLED"', "-", out.stdout], capture_output=True,
                         text=True)
    assert out.returncode == 0 and got.stdout == cfg["roles"][b]["name"], (out.stderr, got.stdout)
    for bad, said in (({"idle": 0}, "on_call is"), ({"idle": "never"}, "on_call is"), ({"idle": True}, "on_call is"),
                      ({}, "on_call is"), ({"idle": "mean"}, "\"mean\" is retired"),
                      ({"idle": 60, "percentile": 49}, "on_call is"), ({"idle": 60, "percentile": 100}, "on_call is"),
                      ({"idle": 60, "percentile": True}, "not 'percentile'"),
                      ({"idle": 60, "percentile": 95.0}, "not 'percentile'"), ({"idle": 60, "morning": "yes"}, "not 'morning'"),
                      ({"idle": 60, "after": "x"}, "not 'after'"), ({"idle": 60, "with": "ex-nobody"}, "on_call.with"),
                      ({"idle": 60, "with": cfg["roles"][b]["name"]}, "on_call.with")):
        cfg["roles"][b]["on_call"] = bad
        write(cfg)
        with pytest.raises(config.ConfigError, match=rf"roles\[{b}\]\.{said}" if said.startswith("on_call") else said):
            config.load()
    cfg["roles"][b]["on_call"] = {"idle": 60}
    cfg["roles"][b]["tmux"], cfg["roles"][b]["colour"] = False, ""
    write(cfg)
    with pytest.raises(config.ConfigError, match="needs a pane"):
        config.load()


def test_the_projects_this_one_talks_to_are_each_a_config_and_its_accept_list(write):
    """notes/PLAN-RELATIONSHIPS.md step 4 (#336 B): the OPTIONAL `projects` - each another project, named by its config's
    path and the roles of it that may send here; any other form refused by name, and this project itself."""
    cfg = sample()
    cfg["projects"] = {"Other": {"config": "~/work/other/.mishmeret/config.json", "accept": ["other-operator"]}}
    write(cfg)
    assert config.load()["projects"]["Other"]["accept"] == ["other-operator"]
    for bad in ({"config": "x"}, {"config": "", "accept": []}, {"config": "x", "accept": "other-operator"},
                {"config": "x", "accept": [1]}, {"config": "x", "accept": [], "extra": 1}, "x"):
        cfg["projects"] = {"Other": bad}
        write(cfg)
        with pytest.raises(config.ConfigError, match=r"projects\.Other is another project's"):
            config.load()
    cfg["projects"] = {cfg["project"]: {"config": "x", "accept": []}}
    write(cfg)
    with pytest.raises(config.ConfigError, match="is another project's"):
        config.load()


def test_a_nickname_is_the_project_as_shown_and_the_shell_form_names_it(write):
    """notes/PLAN-WINDOW-TITLE.md item 1 (the reviewer, 2026-12-17: "create a nickname for projects that are too long"):
    an OPTIONAL `nickname` - the project's name where a person reads it; absent, the project's. Text, never empty (the
    verifier's NIT 2: a window " (tmux)"). The shell form gives MM_NICKNAME, the nickname or else the project."""
    shell = lambda: subprocess.run(["bash", "-c", 'eval "$1"; printf "[%s|%s]" "$MM_NICKNAME" "$MM_PROJECT"', "-",
                                    subprocess.run([sys.executable, os.path.join(PKG, "config.py"), "--shell"],
                                                   capture_output=True, text=True, env=os.environ).stdout],
                                   capture_output=True, text=True).stdout
    cfg = sample()
    del cfg["nickname"]
    write(cfg)
    assert config.nickname(config.load()) == "Example" and shell() == "[Example|Example]"
    write(dict(sample(), project="example-long-project-name"))
    assert config.nickname(config.load()) == "Ex" and shell() == "[Ex|example-long-project-name]"
    for bad in ("", 1):
        write(dict(sample(), nickname=bad))
        with pytest.raises(config.ConfigError, match="nickname"):
            config.load()


def test_the_terminal_is_tmux_or_wezterm_and_the_shell_form_names_it(write):
    """notes/PLAN-TERMINAL-ADAPTER.md, item 2 (girsa-architect's Q1): an OPTIONAL top-level `terminal` - absent (tmux),
    "tmux" or "wezterm"; any other refused by name. term.sh reads it as MM_TERMINAL, empty when absent."""
    shell = lambda: subprocess.run(["bash", "-c", 'eval "$1"; printf "[%s]" "$MM_TERMINAL"', "-", subprocess.run(
        [sys.executable, os.path.join(PKG, "config.py"), "--shell"], capture_output=True, text=True,
        env=os.environ).stdout], capture_output=True, text=True).stdout
    for value, said in ((None, "[]"), ("tmux", "[tmux]"), ("wezterm", "[wezterm]")):
        cfg = dict(sample(), terminal=value)
        if value is None:
            del cfg["terminal"]
        write(cfg)
        assert config.load().get("terminal") == value and shell() == said, value
    for bad in ("screen", "", 1):
        write(dict(sample(), terminal=bad))
        with pytest.raises(config.ConfigError, match="terminal"):
            config.load()


def test_a_tmux_socket_is_a_plain_name_and_never_tmuxs_own(write):
    """notes/PLAN-TMUX-SERVERS.md, step 2 (the architect's condition 1): an OPTIONAL top-level `tmux_socket`, the name of the
    project's own tmux server - never "default", which other projects share, nor a path. term.sh reads it as
    MM_TMUX_SOCKET, empty when absent."""
    shell = lambda: subprocess.run([sys.executable, os.path.join(PKG, "config.py"), "--shell"], capture_output=True,
                                   text=True, env=os.environ).stdout.splitlines()
    for value, said in ((None, "''"), ("ex.own_1-a", "ex.own_1-a")):
        cfg = dict(sample(), tmux_socket=value)
        if value is None:
            del cfg["tmux_socket"]
        write(cfg)
        assert config.load().get("tmux_socket") == value and f"MM_TMUX_SOCKET={said}" in shell(), value
    for bad in ("default", "", "a/b", "..", "a b", "a\n", 1):
        write(dict(sample(), tmux_socket=bad))
        with pytest.raises(config.ConfigError, match="tmux_socket"):
            config.load()


def test_background_names_the_roles_run_by_claude_code_and_no_others(write):
    """notes/PLAN-BACKGROUND.md, item 1: an OPTIONAL top-level `background`, true or false. The shell form names each role
    with a pane that Claude Code runs - not pi's, which has no background session, nor one with no pane; absent or
    false, none. A value that is not true or false is refused by name."""
    named = lambda: next(x for x in config.shell().splitlines() if x.startswith("MM_BACKGROUND="))
    cfg = sample()
    del cfg["background"]
    write(cfg)
    assert named() == "MM_BACKGROUND=''"
    write(dict(sample(), background=False))
    assert named() == "MM_BACKGROUND=''"
    cfg = dict(sample(), background=True)
    write(cfg)
    assert named() == "MM_BACKGROUND='ex-operator ex-builder'"
    cfg["roles"][0]["runner"] = "pi"
    cfg["transcripts"] = {"claude": cfg.pop("claude_projects"), "pi": "~/pi"}
    write(cfg)
    assert named() == "MM_BACKGROUND=ex-builder"
    write(dict(sample(), background="yes"))
    with pytest.raises(config.ConfigError, match="background"):
        config.load()


def test_the_refs_owners_and_the_roles_worktrees_are_checked(write):
    """notes/PLAN-PROTECTED-REFS.md: `guard.refs` gives each ref glob to a role, and `roles[].worktrees` lists a role's
    worktree paths, both OPTIONAL; an owner that is no role, a worktree that is no path, refused by name."""
    cfg = sample()
    cfg["roles"][1]["worktrees"] = ["~/book-builder"]
    write(cfg)
    loaded = config.load()
    assert loaded["guard"]["refs"] == {"refs/tags/known-good": "ex-operator"}
    assert [r.get("worktrees") for r in loaded["roles"]] == [None, ["~/book-builder"], None]
    assert loaded["guard"]["sensitive_paths"] == ["~/.config/ex/token.json"]       # the guard keys, OPTIONAL
    assert loaded["guard"]["scripts"] == {"tools/ex_cli.py": ["ex-operator"]}     # (notes/PLAN-GUARD-KEYS.md)
    assert loaded["guard"]["tracked_writes"] == {"generated": ["notes/*/mutations*.json"]}  # PLAN-TRACKED-WRITES.md
    probe = "import role_guard as rg, os; print(rg.REFS, rg.WORKTREES == {os.path.realpath(os.path.expanduser('~/book-builder')): 'ex-builder'}, rg.MAIN_REF)"
    out = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, env=os.environ, cwd=PKG)
    assert out.stdout.split("\n")[0] == "{'refs/tags/known-good': 'ex-operator'} True refs/heads/main", (out.stdout,
                                                                                                         out.stderr)
    cfg["guard"]["main"] = "trunk"            # main's branch by name (notes/PLAN-REF-HOOK.md), OPTIONAL
    write(cfg)
    out = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, env=os.environ, cwd=PKG)
    assert out.stdout.split("\n")[0].endswith(" refs/heads/trunk"), (out.stdout, out.stderr)
    for change, said in ((lambda c: c["guard"]["refs"].update({"refs/tags/x": "nobody"}),
                          "guard.refs gives 'refs/tags/x' to 'nobody', which is not one of the roles"),
                         (lambda c: c["guard"]["refs"].update({"tags/x": "ex-operator"}),     # the ref hook reads refs/
                          "guard.refs names 'tags/x': a ref's full name, `refs/...`"),
                         (lambda c: c["guard"].update(main=["main"]), "guard.main must be str"),
                         (lambda c: c["guard"].update(refs=["refs/tags/x"]), "guard.refs must be dict"),
                         (lambda c: c["roles"][1].update(worktrees="~/book-builder"), "roles[1].worktrees must be list"),
                         (lambda c: c["roles"][1].update(worktrees=[""]), "roles[1].worktrees must be a list of paths"),
                         # a tool's owners (notes/PLAN-EVERY-TOOL.md): a list of the roles, or ["*"] alone
                         (lambda c: c["guard"]["tools"].update({"X": ["nobody"]}),
                          "guard.tools gives 'X' to ['nobody']: a list of the roles, or [\"*\"]"),
                         (lambda c: c["guard"]["tools"].update({"X": []}), "guard.tools gives 'X' to []"),
                         (lambda c: c["guard"]["tools"].update({"X": "ex-operator"}), "guard.tools gives 'X' to"),
                         (lambda c: c["guard"]["tools"].update({"X": ["*", "ex-operator"]}), "guard.tools gives 'X'"),
                         (lambda c: c["guard"].update(tools=["X"]), "guard.tools must be dict"),
                         # the guard keys (notes/PLAN-GUARD-KEYS.md; mishmeret-architect's condition 7)
                         (lambda c: c["guard"].update(sensitive_paths="~/.x"), "guard.sensitive_paths must be list"),
                         (lambda c: c["guard"].update(sensitive_paths=[""]), "guard.sensitive_paths must be a list of"),
                         (lambda c: c["guard"].update(scripts={"../x.py": ["ex-operator"]}), "guard.scripts gives '../x.py'"),
                         (lambda c: c["guard"].update(scripts={"/abs/x.py": ["ex-operator"]}), "guard.scripts gives '/abs"),
                         (lambda c: c["guard"].update(scripts={"~/x.py": ["ex-operator"]}), "guard.scripts gives '~/x.py'"),
                         (lambda c: c["guard"].update(scripts={"tools/x.py": ["nobody"]}), "with no `..`, and a list of"),
                         (lambda c: c["guard"].update(scripts={"tools/x.py": []}), "guard.scripts gives 'tools/x.py'"),
                         (lambda c: c["guard"].update(scripts=["tools/x.py"]), "guard.scripts must be dict")):
        cfg = sample()
        change(cfg)
        write(cfg)
        with pytest.raises(config.ConfigError) as e:
            config.load()
        assert said in str(e.value), str(e.value)


def test_every_field_is_read_by_some_module_or_the_projects_shim():
    """WIRED TO NOTHING (LESSONS.md): a field no module reads is refused here, not left in every config. An old name
    (`claude_projects`, transcripts') is config.py's alone: it reads it as the new until both configs move."""
    shim = {"repository", "mishmeret_commit", "claude_projects"}
    files = [f for f in glob.glob(os.path.join(PKG, "*")) if os.path.isfile(f) and not f.endswith("config.py")]
    py = "".join(open(f, encoding="utf-8").read() for f in files if f.endswith(".py"))
    sh = "".join(open(f, encoding="utf-8").read() for f in files if f.endswith(".sh"))
    by_shell = {field: var for field, var, _how in config.SHELL}
    by_shell.update(roles="MM_ROLES", night="MM_NIGHT_")
    # a field config.py's own function reads for a module (girsa-architect's D4 on notes/PLAN-RELATIONSHIPS.md: another
    # project's config read raw, in one function there) is read where that function is called
    through = {"projects": "config.other_project(", "nickname": "config.nickname("}
    unread = [f for f in config.FIELDS if f not in shim and f'"{f}"' not in py and f"'{f}'" not in py
              and not (f in by_shell and by_shell[f] in sh) and not (f in through and through[f] in py)]
    assert unread == []


def test_a_project_may_leave_out_each_part_whole_and_a_part_half_given_is_refused(write):
    """notes/PLAN-GUARD-ONLY.md, item 1 (girsa-architect's Q1): the guard alone needs six fields; each part (config.PARTS)
    is all its fields or none, so a field left out by mistake is refused, not read as off. A role's drawing keys go
    with the Board or the sessions, and a short name is then each role's own."""
    from conftest import minimal_config
    write(minimal_config())
    loaded = config.load()
    assert set(loaded) == {"repository", "mishmeret_commit", "project", "roles", "operator", "guard"}
    for part, fields in config.PARTS.items():
        cfg = sample()
        for f in fields:
            cfg.pop("claude_projects" if f == "transcripts" else f)
        write(cfg)
        assert not set(fields) & set(config.load()), part           # loads, the part absent
        cfg = sample()
        for f in fields[1:] if part != "sessions" else ("tmux_conf",):
            cfg.pop(f)
        if len(fields) > 1:
            write(cfg)
            with pytest.raises(config.ConfigError, match=f"the {part} part is all its fields or none"):
                config.load()
    write(minimal_config(roles=[{"name": "ex-operator", "short": "op"}, {"name": "ex-builder", "short": "op"}]))
    config.load()                                   # undrawn: a role's drawing keys, if given, are not checked
    cfg = sample()
    for f in config.PARTS["board"]:
        cfg.pop(f)
    cfg["roles"][1]["short"] = "operator"
    write(cfg)
    with pytest.raises(config.ConfigError, match="each role's short name must be its own"):
        config.load()


def test_a_read_of_an_absent_part_raises_its_sentence_naming_the_reader(write, tmp_path):
    """girsa-architect's Q1: no reader meets a KeyError - `[]` and `.get` of an absent part's field raise its sentence,
    naming the module that read it; `in` asks whether it is there. Every module imported under the guard-alone config
    loads, or stops at its read so; the guard and its hooks load."""
    from conftest import minimal_config
    import subprocess as sp
    sp.run(["git", "init", "-q", str(tmp_path)], check=True)
    write(minimal_config(guard={"foreign": [str(tmp_path / "other")]}))
    cfg = config.load()
    assert "board_dir" not in cfg and "land" not in cfg
    for read in (lambda: cfg["board_dir"], lambda: cfg.get("board_dir"), lambda: cfg.get("board_dir", "x")):
        with pytest.raises(config.ConfigError) as e:
            read()
        assert str(e.value).endswith("this project's config has no board part (board_dir, board_port, page_order, "
                                     "budget) - test_config.py needs it"), str(e.value)
    assert cfg.get("python") is None and cfg["guard"] == {"foreign": [str(tmp_path / "other")]}   # not a part's
    loads, stops = [], {}
    paths = sorted(glob.glob(os.path.join(PKG, "*.py")))
    ours = re.compile(r"^\s*(?:import|from) (" + "|".join(os.path.basename(p)[:-3] for p in paths) + r")\b", re.M)
    for path in paths:
        name = os.path.basename(path)[:-3]
        if name != "config" and not ours.search(open(path, encoding="utf-8").read()):
            continue                                # imports none of this package: reads no config (usage_tokens)
        out = sp.run([sys.executable, "-c", f"import {name}"], capture_output=True, text=True, env=os.environ, cwd=PKG)
        last = (out.stderr.strip().splitlines() or [""])[-1]
        if out.returncode == 0:
            loads.append(name)
        else:
            assert re.search(r"config\.ConfigError: .*: this project's config has no \w+ part \(.*\) - \w+\.py needs it$",
                             last), (name, out.stderr[-600:])
            stops[name] = last.rsplit(" - ", 1)[1]
    assert {"role_guard", "ref_hook", "time_precommit", "expiring", "draft_check_hook", "config"} <= set(loads), stops
    assert stops.get("board") == "board.py needs it" and stops.get("land") == "land.py needs it", stops


def test_the_shell_form_stops_without_the_sessions_part_and_orders_the_panes_by_the_config_without_a_board(write):
    """`config.py --shell`, the session scripts' read: no sessions part - it stops on its first read, naming the session
    scripts; the sessions without the Board - the panes in the config's own order (no page_order to read)."""
    from conftest import minimal_config
    write(minimal_config())
    run = lambda: subprocess.run([sys.executable, os.path.join(PKG, "config.py"), "--shell"], capture_output=True,
                                 text=True, env=os.environ)
    out = run()
    assert out.returncode != 0 and out.stderr.strip().endswith(
        "has no sessions part (tmux_session, tmux_conf, transcripts, agent_files, launchd_prefix, state_dir, night) - "
        "the session scripts (config.py --shell) needs it"), out.stderr
    cfg = sample()
    for f in config.PARTS["board"]:
        cfg.pop(f)
    write(cfg)
    out = run()
    assert out.returncode == 0 and "MM_LAYOUT='ex-operator ex-builder'" in out.stdout.splitlines(), out.stderr


def test_the_config_is_found_in_its_new_home_before_its_old(monkeypatch, tmp_path):
    """The reviewer, 2026-11-25: ".mishmeret for config". With no MISHMERET_CONFIG, the project's
    `.mishmeret/config.json`, else its `.claude/mishmeret.json` (until both pins pass the move); the root either's."""
    monkeypatch.delenv("MISHMERET_CONFIG", raising=False)
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(tmp_path))
    old, new = tmp_path / ".claude" / "mishmeret.json", tmp_path / ".mishmeret" / "config.json"
    assert config.path() == str(old)
    new.parent.mkdir()
    new.write_text("{}", encoding="utf-8")
    assert config.path() == str(new) and config.root() == str(tmp_path)
    monkeypatch.setenv("MISHMERET_CONFIG", str(old))
    assert config.path() == str(old)                    # the shim's own path first


def test_the_sessions_role_is_mishmeret_role_else_claude_codes_and_two_that_differ_are_no_role():
    """The reviewer, 2026-11-25: "set the var". config.session_role, for the readers of the environment (girsa-architect's
    Q7: never the Bash guard's role); an empty one is unset (the ref hook passes both, set or not)."""
    r = config.session_role
    assert r({}) is None and r({"MISHMERET_ROLE": "", "CLAUDE_CODE_AGENT": ""}) is None
    assert r({"CLAUDE_CODE_AGENT": "ex-builder"}) == r({"MISHMERET_ROLE": "ex-builder"}) == "ex-builder"
    assert r({"MISHMERET_ROLE": "ex-builder", "CLAUDE_CODE_AGENT": "ex-builder"}) == "ex-builder"
    assert r({"MISHMERET_ROLE": "", "CLAUDE_CODE_AGENT": "ex-builder"}) == "ex-builder"
    assert r({"MISHMERET_ROLE": "ex-operator", "CLAUDE_CODE_AGENT": "ex-builder"}) == \
        "a session whose MISHMERET_ROLE (ex-operator) and CLAUDE_CODE_AGENT (ex-builder) differ"


def test_the_local_list_of_closed_repositories_holds_that_list_alone(write, tmp_path):
    """notes/PLAN-FOREIGN-LOCAL.md, items 1 and 2: no file, no entries; one of another key, another shape or a path that
    the reader's folder would decide is a fault that names the file and how to mend it, and names no entry."""
    p = write(sample())
    at = tmp_path / ".claude" / "mishmeret.local.json"
    assert config.foreign_local() == config.foreign_local(str(p)) == ((), str(at))
    at.write_text(json.dumps({"guard": {"foreign": ["~/ex", "/work/ex"]}}), encoding="utf-8")
    assert config.foreign_local() == (("~/ex", "/work/ex"), str(at))
    for bad in ("{", "[]", "{}", '{"guard": []}', '{"guard": {}}', '{"guard": {"foreign": "~/ex"}}',
                '{"guard": {"foreign": {"~/ex": 1}}}', '{"guard": {"foreign": ["~/ex"], "trees": []}}',
                '{"guard": {"foreign": ["~/ex"]}, "operator": "x"}', '{"guard": {"foreign": ["~/ex", 1]}}',
                '{"guard": {"foreign": ["~/ex", ""]}}', '{"guard": {"foreign": ["../ex"]}}'):
        at.write_text(bad, encoding="utf-8")
        with pytest.raises(config.ConfigError) as e:
            config.foreign_local()
        assert str(e.value).startswith(f"{at}: ") and str(e.value).endswith(config.FOREIGN_MEND), (bad, str(e.value))
        assert "/ex" not in str(e.value).replace(str(tmp_path), ""), str(e.value)
