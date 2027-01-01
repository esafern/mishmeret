"""setup_project.py (notes/PLAN-PROJECT-SETUP.md): a project set up to take the guard alone, by one command - on a
placeholder main clone in tmp_path, never a real project; the pin a link to this tree, so the hook the project's files
run is this tree's guard."""
import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.request

from conftest import PKG

HOME = os.path.expanduser("~")
ID = ["-c", "user.name=placeholder", "-c", "user.email=placeholder@example.org"]


def checkout(tmp_path):
    """A Mishmeret checkout the setup runs from: this tree's setup_project.py, project_shim.py and config.py in a git
    repository of their own, its origin a placeholder, an older commit before them - (its setup_project.py, HEAD)."""
    t = tmp_path / "mishmeret-checkout"
    if not t.exists():
        (t / "mishmeret").mkdir(parents=True)
        for name in ("setup_project.py", "project_shim.py", "config.py", "link_skills.py", "check.py", "slots.py", "pi_start.py",
                     "agents.sh", "agents-morning.sh", "start_reading_report.py", "board_hook.py"):
            shutil.copy(os.path.join(PKG, name), t / "mishmeret" / name)
        (t / "mishmeret" / "briefs").mkdir()                     # a placeholder shared core (step 2 ships the real one)
        (t / "mishmeret" / "briefs" / "core.md").write_text("# A placeholder core\n")
        (t / "mishmeret" / "briefs" / "operator.md").write_text("# A placeholder operator section\n")
        (t / "LESSONS.md").write_text("# Placeholder lessons\n")       # no builder section: a template names none
        subprocess.run(["git", "init", "-q", str(t)], check=True)
        subprocess.run(["git", "-C", str(t), "remote", "add", "origin", "https://example.org/mishmeret.git"], check=True)
        subprocess.run(["git", "-C", str(t), *ID, "commit", "-q", "--allow-empty", "-m", "an older commit"], check=True)
        subprocess.run(["git", "-C", str(t), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(t), *ID, "commit", "-q", "-m", "a tree"], check=True)
    head = subprocess.run(["git", "-C", str(t), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    return str(t / "mishmeret" / "setup_project.py"), head


def clone(tmp_path):
    """A placeholder main clone on `main`, one commit."""
    root = tmp_path / "book"
    subprocess.run(["git", "init", "-q", "-b", "main", str(root)], check=True)
    subprocess.run(["git", "-C", str(root), *ID, "commit", "-q", "--allow-empty", "-m", "start"], check=True)
    return root


def setup(tmp_path, *args, pins=None):
    """setup_project.py run with `args`, MISHMERET_DIR a folder of `tmp_path` holding `pins` (commit: its tree)."""
    mm = tmp_path / "mm"
    (mm / ".pins").mkdir(parents=True, exist_ok=True)
    for sha, tree in (pins or {}).items():
        if not (mm / ".pins" / sha).exists():
            (mm / ".pins" / sha).symlink_to(tree)
    env = {k: v for k, v in os.environ.items() if not k.startswith("MISHMERET_")}
    env["MISHMERET_DIR"] = str(mm)
    return subprocess.run([sys.executable, checkout(tmp_path)[0], *map(str, args)], capture_output=True, text=True,
                          env=env, cwd=str(tmp_path), timeout=60)


def written(root):
    return sorted(os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) if ".git" not in d
                  for f in fs)


def test_setup_writes_what_the_guard_needs_and_never_a_projects_own_file(tmp_path):
    """The dry run writes nothing; --write writes the config, the shim's helper, the hooks' shims, the hook in
    settings.json and an agent file a role - every path under the home folder as `~/...` (girsa-verifier's MEDIUM 1 on
    the plan: the home folder holds its owner's name, and these files are committed), `guard.foreign` given expanded as
    an unquoted `~` reaches it; the config loads as this tree's config.py reads it; a second run writes nothing; a
    project's own file is kept and said, the shim's said to differ; settings.json keeps what it held."""
    root = clone(tmp_path)
    (root / ".claude").mkdir()
    (root / ".claude" / "settings.json").write_text(json.dumps({"model": "x", "hooks": {"Stop": [{"hooks": []}]}}))
    (root / ".gitignore").write_text("build/")              # the project's own, its last line unended: kept, a line added
    builder = os.path.join(HOME, "work", "placeholder-builder")
    args = [root, "--project", "Placeholder", "--operator", "ex-operator", "--role", f"ex-builder={builder}",
            "--role", "ex-pi=~/work/placeholder-pi:pi", "--foreign", os.path.join(HOME, "work", "placeholder-foreign"),
            "--protect", "refs/tags/stage"]
    out = setup(tmp_path, *args)
    assert out.returncode == 0 and "Nothing written" in out.stdout, out.stderr
    assert written(root) == [".claude/settings.json", ".gitignore"], written(root)
    out = setup(tmp_path, *args, "--write")
    assert out.returncode == 0, out.stderr
    assert written(root) == [".claude/agents/ex-builder.md", ".claude/agents/ex-operator.md", ".claude/agents/ex-pi.md",
                             ".claude/check.py", ".claude/hooks/board_hook.py",
                             ".claude/hooks/ref_hook.py", ".claude/hooks/role_guard.py", ".claude/link_skills.py",
                             ".claude/mishmeret_shim.py", ".claude/settings.json", ".claude/slots.py", ".gitignore",
                             ".mishmeret/config.json"], \
        written(root)
    # the brief core's parts (notes/PLAN-BRIEF-CORE.md items 2, 4): the config's start_reads, the shim and the --brief
    # entry; a config with the guard alone lacks the parts the core needs, so no template and no --core entry, said
    # (notes/PLAN-CORE-GATE.md; mishmeret-verifier's MEDIUM 1, #1533)
    assert json.loads((root / ".mishmeret" / "config.json").read_text())["start_reads"] == {
        "briefs": "notes/BRIEF-*.md", "logs": []}
    assert "the config lacks the parts the shared core needs (board, landing, sessions): no `--core` entry and no " \
           "brief template are written" in out.stdout, out.stdout
    starts = json.loads((root / ".claude" / "settings.json").read_text())["hooks"]["SessionStart"]
    assert [(e["matcher"], e["hooks"][0]["command"]) for e in starts] == [
        ("compact", 'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/board_hook.py" --brief')], starts
    assert '"board_hook", "reports")' in (root / ".claude" / "hooks" / "board_hook.py").read_text()
    # the briefs checked at the run's end (item 5) only with the sessions part the report reads: said
    assert "the briefs against the shared core: not checked - start_reading_report.py reads the config's sessions " \
           "part" in out.stdout, out.stdout
    git = lambda *a: subprocess.run(["git", "-C", str(tmp_path / "mishmeret-checkout"), *a], capture_output=True,
                                    text=True, check=True).stdout.strip()
    # a pin before the modes (the architect's finding on 7293ffb): no entry, no shim, no template - said
    older = git("rev-parse", "HEAD~1")
    bare = clone(tmp_path / "bare")
    said = setup(tmp_path, bare, "--project", "P", "--operator", "ex-operator", "--commit", older, "--write").stdout
    assert f"the pin {older[:9]}'s board_hook.py has no --core or --brief: no entry, shim or brief template" in said
    assert "SessionStart" not in (bare / ".claude" / "settings.json").read_text(), said
    assert ".claude/hooks/board_hook.py" not in said and not (bare / ".claude" / "hooks" / "board_hook.py").exists()
    # A KEPT CONFIG WITH THE CORE'S FOUR PARTS (a pin move in a project that has them: push-and-pin's step 8): a
    # template per role at the glob's path naming the core, its kinds' sections and the lessons, and both entries
    from conftest import project_config
    head = checkout(tmp_path)[1]

    def kept(where, pin):
        cfg = project_config(where, mishmeret_commit=pin)
        cfg["transcripts"] = {"claude": cfg.pop("claude_projects")}     # its name now: setup's check reads it
        (where / ".mishmeret").mkdir()
        (where / ".mishmeret" / "config.json").write_text(json.dumps(cfg))
        return where
    bare = kept(clone(tmp_path / "bare-full"), head)
    (bare / ".claude" / "roles").mkdir(parents=True)                      # the project's own brief, naming no core
    (bare / ".claude" / "roles" / "ex-operator.md").write_text("START READS: .gitignore\n")
    said = setup(tmp_path, bare, "--project", "P", "--operator", "ex-operator", "--write").stdout
    assert "START READS: .claude/briefs/core.md, .claude/briefs/builder.md, .claude/briefs/LESSONS.md\n" in \
        (bare / ".claude" / "roles" / "ex-builder.md").read_text(), said     # land.planned's kind
    # never a template over the project's own, nor a word of it; and setup's own check, against this pin's core
    # before any start links it (--pin-core), faults that brief (mishmeret-verifier's LOW 1 on the landed gate: the
    # guard-alone runs that pinned these no longer reach them)
    assert (bare / ".claude" / "roles" / "ex-operator.md").read_text() == "START READS: .gitignore\n"
    assert ".claude/roles/ex-operator.md" not in said, said
    assert "the briefs against the shared core (start_reading_report.py --check): its faults\n" in said, said
    assert "  FAULT ex-operator: its START READS line does not name the shared core, .claude/briefs/core.md" in said, \
        said
    # its Board's part brings the plain entry, which hands the brief back: no --brief (notes/PLAN-README-PROJECT.md)
    ends = lambda: [e["hooks"][0]["command"].split("board_hook.py\"")[1].strip() for e in json.loads(
        (bare / ".claude" / "settings.json").read_text())["hooks"]["SessionStart"]]
    assert ends() == ["", "--core"], ends()
    assert not (bare / ".claude" / "land.py").exists() and not (bare / ".claude" / "board").exists()    # not the pin's
    git("rm", "-q", "--cached", "mishmeret/briefs/core.md")       # a pin with the modes and no core: the entries alone
    nocore = git(*ID, "commit-tree", git("write-tree"), "-p", "HEAD", "-m", "the modes, no core")
    git("reset", "-q")
    bare = kept(clone(tmp_path / "bare-2"), nocore)
    said = setup(tmp_path, bare, "--project", "P", "--operator", "ex-operator", "--commit", nocore, "--write").stdout
    assert f"the pin {nocore[:9]} has no shared core (mishmeret/briefs/core.md): no brief template is written" in \
        said and "BRIEF-" not in said, said
    assert ends() == ["", "--core"], ends()
    plain = clone(tmp_path / "plain")       # a plain board_hook entry hands the brief back already: no --brief entry
    # (and the guard alone: no --core either)
    (plain / ".claude").mkdir()
    hook = 'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/board_hook.py"'
    (plain / ".claude" / "settings.json").write_text(json.dumps({"hooks": {"SessionStart": [
        {"hooks": [{"type": "command", "command": hook}]}]}}))
    assert setup(tmp_path, plain, "--project", "P", "--operator", "ex-operator", "--write").returncode == 0
    starts = json.loads((plain / ".claude" / "settings.json").read_text())["hooks"]["SessionStart"]
    assert [e["hooks"][0]["command"] for e in starts] == [hook], starts
    # the template at the glob's path, a prefix the glob already holds not doubled
    spec = importlib.util.spec_from_file_location("setup_project", os.path.join(PKG, "setup_project.py"))
    sp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sp)
    assert sp.brief_path("notes/BRIEF-mishmeret-*.md", "mishmeret-builder") == "notes/BRIEF-mishmeret-builder.md"
    assert sp.brief_path("notes/BRIEF-*.md", "ex-builder") == "notes/BRIEF-ex-builder.md"
    assert sp.brief_path(".claude/roles/*.md", "ex-builder") == ".claude/roles/ex-builder.md"
    # the check wrapper's shim, which the guard's refusal names (notes/PLAN-CHECK-WRAPPER.md)
    assert "stand_in(__name__, \".claude/check.py\", \"check\", \"command\")" in (root / ".claude" / "check.py").read_text()
    # an agent file for the pi role too, pi's line appending it (mishmeret-architect's condition 14); the shipped
    # skills' links never committed (notes/PLAN-SKILLS-REACH.md)
    assert "~/work/placeholder-pi && pi --role ex-pi" in (root / ".claude/agents/ex-pi.md").read_text()
    assert (root / ".gitignore").read_text() == \
        "build/\n.claude/skills/mishmeret-*\n.claude/briefs/\n.mishmeret/config.local.json\n__pycache__/\n"
    assert "stand_in(__name__, \".claude/link_skills.py\", \"link_skills\", \"command\")" in \
        (root / ".claude" / "link_skills.py").read_text()
    for rel in written(root):
        assert HOME not in (root / rel).read_text(encoding="utf-8"), rel
    cfg = json.loads((root / ".mishmeret" / "config.json").read_text())
    assert cfg["roles"] == [{"name": "ex-operator"}, {"name": "ex-builder", "worktrees": ["~/work/placeholder-builder"]},
                            {"name": "ex-pi", "worktrees": ["~/work/placeholder-pi"], "runner": "pi"}], cfg["roles"]
    assert cfg["guard"] == {"main": "main", "handover": ["~/Downloads"], "foreign": ["~/work/placeholder-foreign"],
                            "refs": {"refs/tags/stage": "ex-operator"}}, cfg["guard"]
    assert cfg["mishmeret_commit"] == checkout(tmp_path)[1] and cfg["repository"] == "https://example.org/mishmeret.git"
    env = {k: v for k, v in os.environ.items() if not k.startswith("MISHMERET_")}
    loaded = subprocess.run([sys.executable, "-c", "import config; c = config.load(); print(c['project'], c['operator'])"],
                            cwd=PKG, env=dict(env, MISHMERET_CONFIG=str(root / ".mishmeret" / "config.json")),
                            capture_output=True, text=True)
    assert loaded.stdout.strip() == "Placeholder ex-operator", loaded.stderr
    settings = json.loads((root / ".claude" / "settings.json").read_text())
    assert settings["model"] == "x" and settings["hooks"]["Stop"] == [{"hooks": []}]
    assert [h["hooks"][0]["command"] for h in settings["hooks"]["PreToolUse"]] == \
        ['python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/role_guard.py"']
    assert [h["matcher"] for h in settings["hooks"]["PreToolUse"]] == ["*"]      # every tool (PLAN-EVERY-TOOL.md)
    assert open(os.path.join(PKG, "project_shim.py")).read() == (root / ".claude" / "mishmeret_shim.py").read_text()
    # the printed step's start line, the link step with it (#510: a start from the agent file's line had relinked none)
    assert "~/work/placeholder-builder && { python3 .claude/link_skills.py; claude --agent ex-builder --name " \
           "ex-builder; }" in (root / ".claude/agents/ex-builder.md").read_text()
    # a second run writes nothing; a project's own file is kept and said
    before = {rel: (root / rel).read_text() for rel in written(root)}
    out = setup(tmp_path, *args, "--write")
    assert out.returncode == 0 and out.stdout.count("as it is") == 13 and "wrote" not in out.stdout, out.stdout
    (root / ".claude" / "mishmeret_shim.py").write_text("# the project's own\n")
    out = setup(tmp_path, *args, "--write")
    assert "KEPT       .claude/mishmeret_shim.py - the project's own, not replaced: it differs from " \
           "mishmeret/project_shim.py" in out.stdout, out.stdout
    assert (root / ".claude" / "mishmeret_shim.py").read_text() == "# the project's own\n"
    assert all((root / rel).read_text() == text for rel, text in before.items() if rel != ".claude/mishmeret_shim.py")


def test_a_shim_that_the_project_keeps_in_its_config_folder_is_its_shim(tmp_path):
    """#3052: such a project was offered a second shim in .claude/. Its helpers, hooks and start lines name its own."""
    root = clone(tmp_path)
    (root / ".mishmeret").mkdir()
    (root / ".claude").mkdir()
    shutil.copy(os.path.join(PKG, "project_shim.py"), root / ".mishmeret" / "mishmeret_shim.py")
    own = {"permissions": {"allow": ["Bash(python3 .claude/check.py:*)"]}}
    (root / ".claude" / "settings.json").write_text(json.dumps(own))
    _, head = checkout(tmp_path)
    args = (root, "--project", "Placeholder", "--operator", "ex-operator", "--protect", "refs/tags/x",
            "--sessions", "--write")
    out = setup(tmp_path, *args, pins={head: tmp_path / "mishmeret-checkout"})
    assert out.returncode == 0 and "as it is   .mishmeret/mishmeret_shim.py" in out.stdout, out.stdout + out.stderr
    helpers = {"mishmeret_shim.py", "link_skills.py", "check.py", "slots.py"}
    assert {f for f in written(root) if os.path.basename(f) in helpers} == {f".mishmeret/{h}" for h in helpers}
    assert "{ python3 .mishmeret/link_skills.py; claude --agent ex-operator" in out.stdout, out.stdout
    assert ".mishmeret/link_skills.py" in (root / ".claude/agents/ex-operator.md").read_text()
    assert json.loads((root / ".claude/settings.json").read_text())["permissions"] == own["permissions"]
    env = {k: v for k, v in os.environ.items() if not k.startswith("MISHMERET_")}
    env["MISHMERET_DIR"] = str(tmp_path / "mm")
    for name in ("role_guard", "ref_hook", "board_hook"):
        text = (root / ".claude/hooks" / f"{name}.py").read_text()
        assert '"..", "..", ".mishmeret"))' in text and ".claude/mishmeret_shim.py" not in text, text
    for cmd in ("slots.py", "who"), ("check.py", tmp_path / "log", "--", "true"):
        did = subprocess.run([sys.executable, f".mishmeret/{cmd[0]}", *cmd[1:]], cwd=root, env=env,
                             capture_output=True, text=True)
        assert did.returncode == 0, did.stdout + did.stderr
    assert '/.mishmeret/mishmeret_shim.py" --sh agents.sh' in (root / "agents.sh").read_text()
    # an older shim, there too: said by its own name, and no agents.sh that would run it
    (root / ".mishmeret" / "mishmeret_shim.py").write_text("# the project's own\n")
    (root / "agents.sh").unlink()
    out = setup(tmp_path, *args).stdout
    assert "KEPT       .mishmeret/mishmeret_shim.py - the project's own, not replaced: it differs from " in out, out
    assert "not written agents.sh - the project's .mishmeret/mishmeret_shim.py is not" in out, out


def test_setup_prints_gits_steps_in_order_each_a_command_and_refuses_what_it_cannot_write(tmp_path):
    """Git's steps printed, not run (girsa-architect's Q2), each a command of its own: the pin only when absent, the
    files' add and their commit, each worktree, the ref hook after both, each role's start - a pi role's line with the
    pin's pi_guard.ts. Refused: a config this tree's config.py would refuse (nothing written), a DIR that is no main
    clone's top folder, a --role without its worktree; a --commit other than the tree's own is said."""
    root = clone(tmp_path)
    tree = os.path.dirname(PKG)
    head = checkout(tmp_path)[1]
    pi_tree = tmp_path / "book-pi"
    args = [root, "--project", "P", "--operator", "ex-operator", "--role", f"ex-builder={tmp_path / 'book-builder'}",
            "--role", f"ex-pi={pi_tree}:pi", "--protect", "refs/tags/stage"]
    out = setup(tmp_path, *args, "--write")
    lines = [line.strip() for line in out.stdout.split("Then,", 1)[1].splitlines() if line.startswith("   ")]
    pin = tmp_path / "mm" / ".pins" / head
    assert lines[0] == f"git -C {tmp_path / 'mm'} worktree add --detach {pin} {head}", lines
    assert lines[1] == (f"git -C {root} add .mishmeret/config.json .claude/mishmeret_shim.py .claude/hooks/role_guard.py "
                        ".claude/link_skills.py .claude/check.py .claude/slots.py .gitignore .claude/hooks/ref_hook.py "
                        ".claude/agents/ex-operator.md .claude/agents/ex-builder.md .claude/agents/ex-pi.md .claude/settings.json "
                        ".claude/hooks/board_hook.py"), lines   # the add alone (the guard alone: no template)
    assert lines[2] == f"git -C {root} commit -m \"Mishmeret's role guard, pinned at {head[:9]}\"", lines
    assert lines[3:5] == [f"git -C {root} worktree add {tmp_path / 'book-builder'} -b ex-builder",
                          f"git -C {root} worktree add {pi_tree} -b ex-pi"], lines
    assert lines[5] == f"cd {root} && python3 .claude/hooks/ref_hook.py --install", lines
    # --name, as agents.sh starts one; each Claude Code start links the shipped skills first, from the pin, and a pi
    # start names them - a guard-only config takes push-and-pin, review and mutations (notes/PLAN-SKILLS-REACH.md,
    # notes/PLAN-REVIEW-SKILL.md). The pi line is pi_start.py's, agents.sh's one (mishmeret-architect's condition 14):
    # its agent file appended, as its worktree will hold it
    assert lines[6:] == [f"cd {root} && {{ python3 .claude/link_skills.py; claude --agent ex-operator --name ex-operator; }}",
                         f"cd {tmp_path / 'book-builder'} && {{ python3 .claude/link_skills.py; claude --agent ex-builder "
                         "--name ex-builder; }", f"cd {pi_tree} && pi --no-extensions --name ex-pi --role ex-pi -e "
                         f"{pin}/mishmeret/pi_guard.ts --append-system-prompt {pi_tree}/.claude/agents/ex-pi.md "
                         f"--skill {pin}/mishmeret/skills/mishmeret-push-and-pin "
                         f"--skill {pin}/mishmeret/skills/mishmeret-review "
                         f"--skill {pin}/mishmeret/skills/mishmeret-mutations"], lines
    # A FAILED CD STARTS NOTHING (mishmeret-verifier's LOW 1): the builder's line run as printed, its worktree not made
    # yet, a stand-in claude first on PATH
    stub = tmp_path / "stub"
    stub.mkdir()
    (stub / "claude").write_text(f"#!/bin/sh\necho started >> '{tmp_path / 'started'}'\n", encoding="utf-8")
    (stub / "claude").chmod(0o755)
    for shell in ("bash", "zsh"):
        ran = subprocess.run([shell, "-c", lines[7]], capture_output=True, text=True,
                             env=dict(os.environ, PATH=f"{stub}{os.pathsep}{os.environ['PATH']}"))
        assert ran.returncode != 0 and not (tmp_path / "started").exists(), (shell, ran.stderr)
    # the pin there, its step gone; all of it committed, no add and no commit; a role's branch there before its worktree
    # is checked out, not made again (girsa-verifier's NOTE 4 on 26589c0: `-b` fails, a branch of that name exists)
    subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(root), *ID, "commit", "-q", "-m", "setup"], check=True)
    subprocess.run(["git", "-C", str(root), "branch", "ex-pi"], check=True)
    out = setup(tmp_path, *args, "--write", pins={head: tree})
    steps = out.stdout.split("Then,", 1)[1]
    assert "worktree add --detach" not in steps and " add .mishmeret" not in steps and " commit -m" not in steps, steps
    made = [line.strip() for line in steps.splitlines() if " worktree add " in line]
    assert made == [f"git -C {root} worktree add {tmp_path / 'book-builder'} -b ex-builder",
                    f"git -C {root} worktree add {pi_tree} ex-pi"], made
    assert subprocess.run(made[1].split(), capture_output=True).returncode == 0 and (pi_tree / ".git").exists()
    # refused, nothing written
    other = clone(tmp_path / "x")
    out = setup(tmp_path, other, "--project", "P", "--operator", "ex-operator", "--protect", "tags/stage", "--write")
    assert out.returncode != 0 and "not written" in out.stderr and "refs/" in out.stderr and written(other) == [], \
        (out.stderr, written(other))
    (root / "sub").mkdir()
    out = setup(tmp_path, root / "sub", "--project", "P", "--operator", "ex-operator")
    assert out.returncode != 0 and "not a repository's main clone" in out.stderr, out.stderr
    out = setup(tmp_path, other, "--project", "P", "--operator", "ex-operator", "--role", "ex-builder")
    assert out.returncode != 0 and "--role takes ROLE=WORKTREE" in out.stderr, out.stderr
    out = setup(tmp_path, other, "--project", "P", "--operator", "ex-operator", "--commit", "HEAD~1")
    assert "is not the commit this runs from" in out.stdout, out.stdout
    # A PIN WITH NO LINKER (mishmeret-verifier's LOW 2): HEAD~1 has no link_skills.py - no shim, no link step, said
    assert "has no mishmeret/link_skills.py: no start line links the shipped skills" in out.stdout, out.stdout
    assert "link_skills" not in out.stdout.split("has no mishmeret/link_skills.py", 1)[1], out.stdout
    # nor the wrapper's shim and the slots', at a pin without them
    assert ".claude/check.py" not in out.stdout and ".claude/slots.py" not in out.stdout, out.stdout
    assert f"cd {other} && claude --agent ex-operator --name ex-operator" in out.stdout, out.stdout
    # guard.handover only at a pin whose config.py knows it (V94 NOTE 1): an older one refuses the config
    import importlib.util
    # the checkout's setup_project.py puts its own folder first on sys.path and imports its link_skills and config:
    # both put back after, or a later test gets the checkout's modules (mishmeret-verifier's NOTE 2, #667: an order
    # dependence since 67aa5cc that kept config.py's selection red in the drill)
    path, modules = list(sys.path), dict(sys.modules)
    try:
        spec = importlib.util.spec_from_file_location("setup_project_at_checkout", checkout(tmp_path)[0])
        sp = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sp)
        head = checkout(tmp_path)[1]
        guard_at = lambda c: json.loads(sp.files(str(other), "P", "ex-operator", [], [], [], c)[
            ".mishmeret/config.json"])["guard"]
        assert guard_at(head)["handover"] == ["~/Downloads"] and "handover" not in guard_at(head + "~1"), \
            guard_at(head + "~1")
        # and `tmux_socket`, the new project's own tmux server, alike (mishmeret-verifier's LOW 2, #2778)
        part_at = lambda c: json.loads(sp.files(str(other), "The Book", "ex-operator", [], [], [], c, True)[
            ".mishmeret/config.json"])
        assert part_at(head)["tmux_socket"] == "the-book" and "tmux_socket" not in part_at(head + "~1"), \
            part_at(head + "~1")
        # the part printed for a kept config is for the pin that the project keeps, not this run's
        kept = dict(json.loads(sp.files(str(other), "P", "ex-operator", [], [], [], head)[".mishmeret/config.json"]),
                    mishmeret_commit=head + "~1")
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            sp.root_scripts(str(other), "P", kept, {sp.SHIM: ""}, lambda *a: True)
        assert '"tmux_session": "p"' in said.getvalue() and "tmux_socket" not in said.getvalue(), said.getvalue()
    finally:
        sys.path[:] = path
        for name in set(sys.modules) - set(modules):
            del sys.modules[name]
        sys.modules.update(modules)


def test_the_written_project_is_guarded_as_claude_code_runs_its_hook(tmp_path):
    """End to end on the placeholder: the files written and committed, the builder's worktree made, the pin a link to
    this tree - then the project's own hook, run as Claude Code runs it (the event on stdin, CLAUDE_PROJECT_DIR the
    session's tree): the builder's push and its commit in the main clone refused, its commit in its worktree let
    through; the operator's commit in the main clone let through; and a text that names an issue, a commit's or a
    Write's, let through - with no Board to look on, it was refused as a fault of the guard (mishmeret-verifier's
    MEDIUM, #2788)."""
    root = clone(tmp_path)
    work = tmp_path / "book-builder"
    head = checkout(tmp_path)[1]       # its pin: this tree, whose guard the written hook runs
    out = setup(tmp_path, root, "--project", "P", "--operator", "ex-operator", "--role", f"ex-builder={work}", "--write",
                pins={head: os.path.dirname(PKG)})
    assert out.returncode == 0, out.stderr
    subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(root), *ID, "commit", "-q", "-m", "the guard"], check=True)
    subprocess.run(["git", "-C", str(root), "worktree", "add", "-q", str(work), "-b", "ex-builder"], check=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MISHMERET_", "CLAUDE_"))}
    env["MISHMERET_DIR"] = str(tmp_path / "mm")

    def hook(tree, role, command, **write):
        event = {"hook_event_name": "PreToolUse", "cwd": str(tree), "tool_name": "Write" if write else "Bash",
                 "tool_input": write or {"command": command}, "agent_type": role}
        r = subprocess.run(["python3", str(tree / ".claude" / "hooks" / "role_guard.py")], input=json.dumps(event),
                           capture_output=True, text=True, env=dict(env, CLAUDE_PROJECT_DIR=str(tree)), timeout=60)
        assert r.returncode in (0, 2), r.stderr
        return r.stderr if r.returncode else None
    assert "pushing is the operator's (ex-operator)" in hook(work, "ex-builder", "git push origin ex-builder")
    assert "the operator's alone" in hook(work, "ex-builder", f"git -C {root} commit -m x")
    assert hook(work, "ex-builder", "git commit -m x") is None
    assert hook(root, "ex-operator", "git commit -m x") is None
    for tree, role in ((work, "ex-builder"), (root, "ex-operator")):
        assert hook(tree, role, "git commit -m 'Fixes #12'") is None, role
        assert hook(tree, role, None, file_path=str(tree / "x.md"), content="Fixes #12.") is None, role
    # THE START LINE'S FIRST STEP (notes/PLAN-SKILLS-REACH.md), run as printed in each tree: the shim links the pin's
    # skills this guard-only config takes - push-and-pin and review - into the tree it runs in, and git does not see them
    for tree in (root, work):
        r = subprocess.run("python3 .claude/link_skills.py", shell=True, cwd=tree, env=env, capture_output=True,
                           text=True, timeout=60)
        assert r.returncode == 0 and r.stderr == "", r.stderr
        skills = tree / ".claude" / "skills"
        assert sorted(os.listdir(skills)) == ["mishmeret-mutations", "mishmeret-push-and-pin", "mishmeret-review"], \
            os.listdir(skills)
        for name in os.listdir(skills):
            assert os.path.realpath(skills / name) == \
                os.path.realpath(os.path.join(PKG, "skills", name))     # the pin (here, this tree)
        assert subprocess.run(["git", "-C", str(tree), "status", "--porcelain", "--", ".claude/skills"],
                              capture_output=True, text=True).stdout == "", tree


def test_sessions_give_the_project_an_agents_sh_it_can_run(tmp_path):
    """notes/PLAN-NORM-FIX.md (#580; the verifier's HIGH 1, MEDIUM 1, LOW 1-2 on it): with --sessions, the config gains
    the sessions part with the project's own values and each role its drawing keys - the pin's real `config.py --shell`
    reads it - and the root's agents.sh and agents-morning.sh run the pin's scripts through the written shim's --sh,
    the project's config set; the night run's folder ignored; the missing Board part said. Not written where they
    could not run: a kept shim not project_shim.py's, a kept config with no sessions part (its part printed, which
    pasted in reads), a pin without the scripts."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("MISHMERET_")}
    shell = lambda cfg: subprocess.run([sys.executable, os.path.join(PKG, "config.py"), "--shell"], capture_output=True,
                                       text=True, env=dict(env, MISHMERET_CONFIG=str(cfg)))
    root = clone(tmp_path)
    args = [root, "--project", "The Book", "--operator", "the-book-operator", "--role",
            f"book-builder={tmp_path / 'book-builder'}"]
    out = setup(tmp_path, *args, "--sessions", "--write")
    assert out.returncode == 0, out.stderr
    for name in ("agents.sh", "agents-morning.sh"):
        assert f"wrote      {name}" in out.stdout and os.access(root / name, os.X_OK), out.stdout
    assert "the config has no Board part" in out.stdout and "--install-watch" in out.stdout, out.stdout     # LOW 1
    assert (root / ".gitignore").read_text() == \
        ".claude/skills/mishmeret-*\n.claude/briefs/\n.mishmeret/config.local.json\n.night/\n__pycache__/\n"      # LOW 2
    # the briefs checked at the run's end (notes/PLAN-BRIEF-CORE.md item 5): no core yet, said; a linked core a brief
    # does not name, its fault printed, never a stop
    # read against the core of the pin it runs from, before any start links it (mishmeret-verifier's MEDIUM 1 on
    # 7293ffb): the fresh templates name what that pin ships, linked at the next start - no fault; a brief stripped of
    # the core faults now, with no link made
    # ...and with the sessions part but no Board or landing part, the core is not this project's
    # (notes/PLAN-CORE-GATE.md): no template, and a brief that does not name the core is no fault
    assert "the briefs against the shared core (start_reading_report.py --check): no fault\n  (the shared core: this " \
           "config lacks the parts it needs (board, landing)" in out.stdout, out.stdout
    assert not (root / ".claude" / "briefs").exists() and not (root / "notes").exists()
    (root / "notes").mkdir()
    (root / "notes" / "BRIEF-book-builder.md").write_text("START READS: .gitignore\n")
    out = setup(tmp_path, *args, "--sessions", "--write")
    assert out.returncode == 0 and "FAULT" not in out.stdout, out.stdout
    cfg = root / ".mishmeret" / "config.json"
    read = shell(cfg)
    assert read.returncode == 0, read.stderr
    assert "MM_TMUX_SOCKET=the-book\n" in read.stdout, read.stdout          # a tmux server of its own (#2778, LOW 2)
    assert "MM_SESSION=the-book\n" in read.stdout and "MM_LAUNCHD_PREFIX=com.the-book\n" in read.stdout, read.stdout
    assert "MM_ROLES='the-book-operator book-builder'" in read.stdout, read.stdout
    # a name past the project's prefix, else the whole name
    assert [(r["short"], r["tmux"], r["corner"]) for r in json.loads(cfg.read_text())["roles"]] == \
        [("operator", True, False), ("book-builder", True, False)]
    # each script through the written shim's --sh: the tree's script of that name, its arguments, this project's config
    tree = tmp_path / "placeholder-tree"
    (tree / "mishmeret").mkdir(parents=True)
    for name in ("agents.sh", "agents-morning.sh"):
        (tree / "mishmeret" / name).write_text(f'echo "{name} ran $* with $MISHMERET_CONFIG as $MISHMERET_AS"\n')
        run = subprocess.run(["bash", str(root / name), "--watch", "x"], capture_output=True, text=True,
                             env=dict(env, MISHMERET_TREE=str(tree)))
        assert run.returncode == 0 and run.stdout.strip() == f"{name} ran --watch x with {cfg} as {name}", \
            (run.stdout, run.stderr)
    usage = subprocess.run([sys.executable, str(root / ".claude" / "mishmeret_shim.py")], capture_output=True,
                           text=True, env=env)
    assert usage.returncode == 2 and "usage: mishmeret_shim.py --sh NAME OLD" in usage.stderr

    # MEDIUM 1: a kept shim with no --sh - a script beside it would end at once, silently - writes neither
    other = tmp_path / "other"
    subprocess.run(["git", "init", "-q", "-b", "main", str(other)], check=True)
    (other / ".claude").mkdir()
    (other / ".claude" / "mishmeret_shim.py").write_text("# an older shim\n")
    out = setup(tmp_path, other, "--project", "P", "--operator", "ex-operator", "--sessions", "--write")
    assert out.returncode == 0 and not (other / "agents.sh").exists(), out.stdout
    assert "not written agents.sh - the project's .claude/mishmeret_shim.py is not mishmeret/project_shim.py's" \
        in out.stdout, out.stdout

    # 2b: a kept config with no sessions part is never replaced; its part printed, pasted in, reads
    norm = tmp_path / "norm"
    subprocess.run(["git", "init", "-q", "-b", "main", str(norm)], check=True)
    assert setup(tmp_path, norm, "--project", "Norm", "--operator", "norm-operator", "--write").returncode == 0
    kept = (norm / ".mishmeret" / "config.json").read_text()
    assert shell(norm / ".mishmeret" / "config.json").returncode == 1        # guard-only: agents.sh would refuse it
    out = setup(tmp_path, norm, "--project", "Norm", "--operator", "norm-operator", "--sessions", "--write")
    assert out.returncode == 0 and (norm / ".mishmeret" / "config.json").read_text() == kept, out.stdout
    assert "not written agents.sh - the config has no sessions part" in out.stdout and \
        not (norm / "agents.sh").exists(), out.stdout
    said = out.stdout.split("then run this again:\n", 1)[1]
    fields, end = json.JSONDecoder().raw_decode(said)
    keys = json.JSONDecoder().raw_decode(said[end:].lstrip())[0]
    pasted = dict(json.loads(kept), **fields)
    for r in pasted["roles"]:
        r.update(keys[r["name"]])
    (norm / ".mishmeret" / "config.json").write_text(json.dumps(pasted))
    assert shell(norm / ".mishmeret" / "config.json").returncode == 0
    assert "agents.sh starts no role" not in out.stdout                    # no role had `tmux: false`
    # a `tmux: false` role (Norm's, its colour ""): its keys printed - `tmux: true` with a colour - so the paste reads
    pasted["roles"][0]["tmux"], pasted["roles"][0]["colour"] = False, ""
    (norm / ".mishmeret" / "config.json").write_text(json.dumps(pasted))
    out = setup(tmp_path, norm, "--project", "Norm", "--operator", "norm-operator", "--sessions", "--write")
    said = json.JSONDecoder().raw_decode(out.stdout.split("to start one, give it these keys:\n", 1)[1])[0]
    assert said == {"norm-operator": {"tmux": True, "colour": keys["norm-operator"]["colour"]}}, said
    assert "wrote      agents.sh" in out.stdout, out.stdout                  # with the part, written
    # THE HIGH 1 ON a0073f8: `tmux: true` set without a colour is a config the pin refuses - every hook fails closed on
    # it; no script is written beside it, and why is said
    for name in ("agents.sh", "agents-morning.sh"):
        os.remove(norm / name)
    pasted["roles"][0]["tmux"] = True
    (norm / ".mishmeret" / "config.json").write_text(json.dumps(pasted))
    assert shell(norm / ".mishmeret" / "config.json").returncode == 1
    out = setup(tmp_path, norm, "--project", "Norm", "--operator", "norm-operator", "--sessions", "--write")
    assert "not written agents.sh - the config the project keeps is refused: the kept config: " in out.stdout and \
        "roles[0].colour must be a colour" in out.stdout and not (norm / "agents.sh").exists(), out.stdout
    # LOW 1: a name giving Mishmeret's own label, or none, is refused; so is tmux's own server's
    for name in ("Mishmeret", "!!", "Default"):
        out = setup(tmp_path, tmp_path / "other", "--project", name, "--operator", "ex-operator", "--sessions")
        assert out.returncode != 0 and "give --project a name of its own" in out.stderr, (name, out.stderr)

    # a pin without the scripts writes neither, and the agent files name no link step where it has no linker
    older = subprocess.run(["git", "-C", os.path.dirname(os.path.dirname(checkout(tmp_path)[0])), "rev-parse", "HEAD~1"],
                           capture_output=True, text=True).stdout.strip()
    bare = tmp_path / "bare"
    subprocess.run(["git", "init", "-q", "-b", "main", str(bare)], check=True)
    out = setup(tmp_path, bare, "--project", "P", "--operator", "ex-operator", "--commit", older, "--sessions",
                "--write")
    assert f"not written agents.sh - the pin {older[:9]} has no mishmeret/agents.sh" in out.stdout, out.stdout
    assert f"&& claude --agent ex-operator --name ex-operator`" in (bare / ".claude/agents/ex-operator.md").read_text()
    # the link step by the pin the project KEEPS, not this run's commit: a role added from a newer checkout gets none
    out = setup(tmp_path, bare, "--project", "P", "--operator", "ex-operator", "--role", f"ex-builder={tmp_path / 'b2'}",
                "--write")
    assert f"&& claude --agent ex-builder --name ex-builder`" in (bare / ".claude/agents/ex-builder.md").read_text(), \
        out.stdout


def test_a_project_as_the_setup_leaves_it_starts_its_roles_with_no_board(tmp_path):
    """mishmeret-verifier's MEDIUM (#2782): the setup says that agents.sh starts the roles and only the watch needs a
    Board part; since e83dca38 role_sessions.py imports board.py, which read `budget` at its import, and nothing
    started. The project that the setup wrote, its own agents.sh in each way that starts a role; tmux and claude are
    stubs."""
    from test_restart import TMUX
    root, (_, head) = clone(tmp_path), checkout(tmp_path)
    args = (root, "--project", "The Book", "--operator", "the-book-operator", "--role",
            f"book-builder={tmp_path / 'book-builder'}", "--sessions", "--write")
    out = setup(tmp_path, *args, pins={head: os.path.dirname(PKG)})
    assert out.returncode == 0 and "the config has no Board part" in out.stdout, out.stdout + out.stderr
    (tmp_path / "bin").mkdir()
    (tmp_path / "home").mkdir()
    # every call names the project's own server first, `-L the-book`
    for name, text in (("tmux", TMUX.replace("sys.argv[1:]", "sys.argv[3:]") % (sys.executable, str(tmp_path))),
                       ("claude", "#!/bin/sh\necho '[]'\n"), ("sleep", "#!/bin/sh\n")):
        (tmp_path / "bin" / name).write_text(text, encoding="utf-8")
        (tmp_path / "bin" / name).chmod(0o755)
    env = {k: v for k, v in os.environ.items() if not k.startswith("MISHMERET_")}
    env.update(MISHMERET_DIR=str(tmp_path / "mm"), HOME=str(tmp_path / "home"), TERM="dumb",
               PATH=f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}")
    kept, both = tmp_path / "panes.json", ["book-builder", "the-book-operator"]
    for how, roles in (((), both), (("book-builder",), both[:1]), (("--resume",), both), (("--restart",), both)):
        panes = json.loads(kept.read_text()) if kept.exists() else {}
        kept.write_text(json.dumps({p: {k: v for k, v in t.items() if k != "ran"} for p, t in panes.items()}))
        run = subprocess.run(["bash", str(root / "agents.sh"), *how], capture_output=True, text=True, timeout=60,
                             stdin=subprocess.DEVNULL, env=env)
        panes = json.loads(kept.read_text()) if kept.exists() else {}
        started = sorted(t["role"] for t in panes.values() if "claude --agent" in t.get("ran", ""))
        assert run.returncode == 0 and started == roles, (how, run, panes)


def test_a_role_is_sent_to_its_brief_at_its_start_or_the_setup_says_that_it_sits_idle(tmp_path):
    """#1203 (notes/PLAN-SETUP-PROMPT.md): agents.sh types no prompt, so an agent file with no initialPrompt starts a
    role that waits. No brief yet: no prompt to a file that is not there, and the line to add is printed, a dry run's
    too. The project's brief there, or its template written now: the file carries the prompt, a pi role's start line
    with it. A kept file is never changed: its line is printed until it has one."""
    from conftest import project_config
    line = lambda brief: f'initialPrompt: "Read `{brief}` in full and follow it: it is the brief for this role."'
    said = "each role sits idle at its start"
    root = clone(tmp_path)
    args = [root, "--project", "P", "--operator", "ex-operator", "--role", f"ex-builder={tmp_path / 'b'}", "--role",
            f"ex-pi={tmp_path / 'p'}:pi"]
    agent = lambda where, role: where / ".claude" / "agents" / f"{role}.md"
    (root / "notes").mkdir()
    for role in ("ex-builder", "ex-pi"):
        (root / "notes" / f"BRIEF-{role}.md").write_text("START READS: .gitignore\n")
    for more in ((), ("--write",)):
        out = setup(tmp_path, *args, *more).stdout
        assert out.count("  .claude/agents/") - out.count("     .claude/agents/") == 1 and said in out, out
        assert f"\n  .claude/agents/ex-operator.md: {line('notes/BRIEF-ex-operator.md')}\n" in out, out
    assert "initialPrompt" not in agent(root, "ex-operator").read_text()
    for role in ("ex-builder", "ex-pi"):
        head = agent(root, role).read_text().split("\n---\n")[0]
        assert head.endswith("\n" + line(f"notes/BRIEF-{role}.md")), head
    pi = [x for x in out.splitlines() if " pi --no-extensions" in x]
    assert len(pi) == 1 and pi[0].endswith("'Read `notes/BRIEF-ex-pi.md` in full and follow it: it is the brief for "
                                           "this role.'"), pi
    # the operator's brief comes later: its agent file is kept, and the line is still said; added, it is not
    (root / "notes" / "BRIEF-ex-operator.md").write_text("START READS: .gitignore\n")
    kept = agent(root, "ex-operator").read_text()
    out = setup(tmp_path, *args, "--write").stdout
    assert said in out and agent(root, "ex-operator").read_text() == kept, out
    agent(root, "ex-operator").write_text(kept.replace("\n---\n", f"\n{line('notes/BRIEF-ex-operator.md')}\n---\n", 1))
    out = setup(tmp_path, *args, "--write").stdout
    assert said not in out and "KEPT       .claude/agents" not in out, out
    # a pin move's check names the operator alone: the other roles of the kept config are read too (#2957)
    head = agent(root, "ex-builder").read_text()
    agent(root, "ex-builder").write_text(head.replace(line("notes/BRIEF-ex-builder.md") + "\n", ""))
    out = setup(tmp_path, *args[:5]).stdout
    assert f"\n  .claude/agents/ex-builder.md: {line('notes/BRIEF-ex-builder.md')}\n" in out, out
    assert ".claude/agents/ex-pi.md: " not in out and ".claude/agents/ex-operator.md: " not in out, out
    # the operator given as a role too: one line in its file; and one brief for every role, a path with no `*`
    twice = clone(tmp_path / "twice")
    (twice / "notes").mkdir()
    (twice / "notes" / "BRIEF-ex-operator.md").write_text("START READS: .gitignore\n")
    again = [twice, *args[1:5], "--role", f"ex-operator={tmp_path / 'o'}"]
    assert setup(tmp_path, *again, "--write").returncode == 0
    assert agent(twice, "ex-operator").read_text().count("initialPrompt") == 1
    config = twice / ".mishmeret" / "config.json"
    config.write_text(config.read_text().replace("notes/BRIEF-*.md", "notes/BRIEF.md"))
    agent(twice, "ex-operator").unlink()
    assert line("notes/BRIEF.md") in setup(tmp_path, *again).stdout
    # the template written in this run is a brief too, at the project's own glob
    full = clone(tmp_path / "full")
    cfg = project_config(full, mishmeret_commit=checkout(tmp_path)[1])
    cfg["transcripts"] = {"claude": cfg.pop("claude_projects")}
    (full / ".mishmeret").mkdir()
    (full / ".mishmeret" / "config.json").write_text(json.dumps(cfg))
    out = setup(tmp_path, full, "--project", "P", "--operator", "ex-operator", "--write").stdout
    assert line(".claude/roles/ex-operator.md") in agent(full, "ex-operator").read_text() and said not in out, out


def test_the_hook_gives_the_guard_its_deadline_and_3_s_and_a_shorter_entry_is_said(tmp_path):
    """notes/PLAN-GUARD-TIMEOUT.md, design 1b (mishmeret-architect's condition 3): the hook entry written gives the
    guard role_guard.DEADLINE + 3 s - past the entry's limit Claude Code runs the call unjudged; a project's own entry
    under it is kept and said, one at the limit or unset (60) is not. FAIL CLOSED (notes/PLAN-M2-2-FAIL-CLOSED.md):
    the entry's command carries "onFailure": "block"; a project's own without it, with another value, or with it on
    the matcher entry alone is said and kept as written; another hook's entry is not the guard's."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard_deadline", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    path, modules = list(sys.path), dict(sys.modules)
    try:
        spec = importlib.util.spec_from_file_location("setup_project_deadline", os.path.join(PKG, "setup_project.py"))
        sp = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sp)
    finally:
        sys.path[:] = path
        for name in set(sys.modules) - set(modules):
            del sys.modules[name]
        sys.modules.update(modules)
    assert sp.GUARD_DEADLINE == rg.DEADLINE and sp.HOOK["hooks"][0]["timeout"] == rg.DEADLINE + 3
    entry = lambda t, top=None: {"hooks": {"PreToolUse": [dict({"matcher": "*", "hooks": [dict(
        {"type": "command", "command": 'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/role_guard.py"',
         "onFailure": "block"}, **t)]}, **(top or {}))]}}
    short = lambda s: [w for w in sp.weak_hooks(s) if "gives the guard" in w]
    assert [w.split(" s,")[0][-2:] for w in short(entry({"timeout": 10})) + short(entry({"timeout": 14}))] == \
        ["10", "14"]
    assert short(entry({"timeout": 15})) == [] and short(entry({})) == []
    # FAIL CLOSED (notes/PLAN-M2-2-FAIL-CLOSED.md): the key in HOOK's command entry, never its matcher entry; a
    # project's own command entry without it, with another value, or with it only on the matcher entry is said
    assert sp.HOOK["hooks"][0]["onFailure"] == "block" and "onFailure" not in sp.HOOK, sp.HOOK
    assert sp.weak_hooks(entry({"timeout": 15})) == [] and sp.weak_hooks({"hooks": {"PreToolUse": [sp.HOOK]}}) == []

    def guard(key=None, top=None):     # a role_guard entry at the right timeout, its command's onFailure `key`
        s = entry({"timeout": 15}, top)
        cmd = s["hooks"]["PreToolUse"][0]["hooks"][0]
        cmd.pop("onFailure") if key is None else cmd.update(onFailure=key)
        return s
    opened = lambda s: [w for w in sp.weak_hooks(s) if "onFailure" in w]
    for weak in (guard(), guard("allow")):
        assert len(opened(weak)) == 1 and "on the matcher entry" not in opened(weak)[0], weak
    up = guard(top={"onFailure": "block"})
    assert len(opened(up)) == 1 and "it is on the matcher entry, where it does nothing" in opened(up)[0]
    other = {"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "x.sh"}]}]}}
    assert sp.weak_hooks(other) == [], "another hook's entry is not the guard's"
    off = sp.weak_hooks({**entry({"timeout": 15}), "disableAllHooks": True})
    assert len(off) == 1 and "no call is judged" in off[0], off
    assert sp.weak_hooks({**entry({"timeout": 15}), "disableAllHooks": False}) == []
    for some in ("Bash", "Bash|Edit|Write"):            # the guard on some tools alone
        few = sp.weak_hooks(entry({"timeout": 15}, {"matcher": some}))
        assert len(few) == 1 and f"has the matcher {some}: a call of any other tool runs unjudged" in few[0], few
    for each in ("", None, ".*", ".+", "^.*$"):
        assert sp.weak_hooks(entry({"timeout": 15}, {"matcher": each})) == [], each
    root = clone(tmp_path)
    (root / ".claude").mkdir()
    (root / ".claude" / "settings.json").write_text(json.dumps(entry({"timeout": 10})))
    args = (root, "--project", "Placeholder", "--operator", "ex-operator")
    out = setup(tmp_path, *args)
    said = "role_guard hook entry in .claude/settings.json gives the guard 10 s"
    assert out.returncode == 0 and said in out.stdout, out.stdout + out.stderr
    (root / ".claude" / "settings.json").write_text(json.dumps(entry({"timeout": 15})))
    assert "gives the guard" not in setup(tmp_path, *args).stdout
    (root / ".claude" / "settings.json").write_text(json.dumps(up))
    out = setup(tmp_path, *args, "--write")
    assert "has no \"onFailure\": \"block\" in its command's entry" in out.stdout, out.stdout + out.stderr
    assert json.loads((root / ".claude" / "settings.json").read_text())["hooks"]["PreToolUse"] == \
        up["hooks"]["PreToolUse"], "the project's own entry kept as written"
    fresh = clone(tmp_path / "fresh")
    setup(tmp_path, fresh, "--project", "Placeholder", "--operator", "ex-operator", "--write")
    written = json.loads((fresh / ".claude" / "settings.json").read_text())["hooks"]["PreToolUse"]
    assert written == [sp.HOOK] and written[0]["hooks"][0]["onFailure"] == "block", written


def readme_lines():
    """The commands of the README's "Your own project", in order."""
    with open(os.path.join(os.path.dirname(PKG), "README.md"), encoding="utf-8") as fh:
        part = fh.read().split("### Your own project\n")[1].split("\n## ")[0]
    return [line.strip() for line in part.replace(" \\\n        ", " ").splitlines() if line.startswith("    ")]


class Toy:
    """A toy project, `book`, with one test, in a new folder with a home of its own; Mishmeret's checkout there is this
    tree's code."""

    def __init__(self, tmp_path):
        home = tmp_path / "home"
        self.work, self.book, mm = home / "work", home / "work" / "book", home / "work" / "mishmeret"
        # no PYTHON... of the caller's: with its bytecode off, the hooks' own was never seen (the full audit's 4d-M3)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("MISHMERET_", "CLAUDE", "PYTHON"))}
        self.env.update({k: os.environ[k] for k in ("MISHMERET_TEST_COPIES", "MISHMERET_TEST_SLOTS")}, HOME=str(home))
        for who in ("AUTHOR", "COMMITTER"):
            self.env.update({f"GIT_{who}_NAME": "placeholder", f"GIT_{who}_EMAIL": "placeholder@example.org"})
        shutil.copytree(PKG, mm / "mishmeret", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(os.path.join(os.path.dirname(PKG), "LESSONS.md"), mm)
        self.run("git init -q -b main . && git remote add origin https://example.org/mishmeret.git && git add -A && "
                 "git commit -q -m tree", mm)
        (self.book / "tests").mkdir(parents=True)
        (self.book / ".gitignore").write_text(".venv/\n")
        (self.book / "app.py").write_text("GREETING = 'hello'\n")
        (self.book / "tests" / "test_app.py").write_text(
            "import os\n\n\ndef test_app():\n    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))\n"
            "    assert 'hello' in open(os.path.join(here, 'app.py')).read()\n")
        self.run("git init -q -b main . && git add -A && git commit -q -m start", self.book)

    def venv(self):
        python = self.book / ".venv" / "bin" / "python"
        python.parent.mkdir(parents=True)
        python.write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n')
        python.chmod(0o755)

    def run(self, line, cwd, role=None, rc=0):
        """What `line` says, run in `cwd`, its exit status `rc`; a role's is judged first by the project's own hook."""
        env = dict(self.env, CLAUDE_CODE_AGENT=role) if role else self.env
        if role:
            event = {"hook_event_name": "PreToolUse", "cwd": str(cwd), "tool_name": "Bash",
                     "tool_input": {"command": line}, "agent_type": role}
            judged = subprocess.run(["python3", ".claude/hooks/role_guard.py"], input=json.dumps(event), cwd=cwd,
                                    env=dict(env, CLAUDE_PROJECT_DIR=str(cwd)), capture_output=True, text=True,
                                    timeout=60)
            assert judged.returncode == 0, (line, judged.stderr)
        r = subprocess.run(["bash", "-c", line], cwd=cwd, env=env, capture_output=True, text=True, timeout=120)
        assert r.returncode == rc, (line, r.returncode, r.stdout, r.stderr)
        return r.stdout + r.stderr

    def steps(self, out):
        """The steps a setup's output prints, run but for the Board's and the roles' starts; all of them returned."""
        steps = [line.strip() for line in out.split("\nThen, in ")[1].splitlines() if line.startswith("   ")]
        for step in steps:
            if "board_server.py --detach" not in step and "claude --agent" not in step:
                self.run(step, self.work)
        return steps

    def config(self):
        return json.loads((self.book / ".mishmeret" / "config.json").read_text())


def test_the_readmes_own_lines_set_up_a_project_and_land_a_change(tmp_path):
    """THE README'S LINES, READ OUT OF IT AND RUN (notes/PLAN-README-PROJECT.md; the full audit's 4b-M4): a toy project
    in a new folder with a home of its own, set up, its printed steps run, its Board served, and a change landed by
    land.py - each role's line judged first by the project's own hook. Refused on the way: a landing with no verdict,
    and one whose test fails. A second run of the setup writes nothing."""
    setup_line, commit_line, verdict_line, land_line = readme_lines()
    toy = Toy(tmp_path)
    toy.venv()
    run, book, work, env = toy.run, toy.book, toy.work / "book-builder", toy.env
    own = tmp_path / "home" / ".config" / "git" / "ignore"      # the user's own, which another machine has not
    own.parent.mkdir(parents=True)
    own.write_text("__pycache__/\n")

    out = run(setup_line, book)
    assert "__pycache__/" in (book / ".gitignore").read_text().splitlines()
    own.unlink()
    steps = toy.steps(out)
    served = [s for s in steps if "board_server.py --detach" in s]
    assert len(served) == 1 and sum("claude --agent" in s for s in steps) == 2, steps
    again = run(setup_line, book)
    assert "wrote" not in again and "KEPT" not in again and run("git status --porcelain", book) == "", again
    hooks = json.loads((book / ".claude" / "settings.json").read_text())["hooks"]
    plain = 'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/board_hook.py"'
    assert {e for e, rows in hooks.items() if plain in [h["command"] for r in rows for h in r["hooks"]]} == \
        {"PostToolUse", "UserPromptSubmit", "Notification", "SessionStart", "SessionEnd"}, hooks

    assert f":{toy.config()['board_port']}/" in out and 20000 <= toy.config()["board_port"] < 30000, out
    with socket.socket() as s:                  # a free port: the project's own is one for every run of this test
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    # in the foreground, to be ended here
    line = "exec " + served[0].split("&& ")[1].replace("--detach", f"--port {port}")
    server = subprocess.Popen(["bash", "-c", line], cwd=book, env=env, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL)
    try:
        page = ""
        for _ in range(100):
            with contextlib.suppress(OSError):
                page = urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=2).read().decode()
                break
            time.sleep(0.1)
        assert "builder" in page and "operator" in page
    finally:
        server.terminate()
        server.wait(10)

    main = lambda: run("git rev-parse main", book).strip()
    start = main()
    (work.parent / "message.txt").write_text("builder: a comment\n")
    (work / "app.py").write_text("GREETING = 'hello'     # a change\n")
    run(commit_line, work, "builder")
    refused = run(land_line, work, "builder", rc=2)
    assert "READY TO LAND" in refused and main() == start, refused
    head = run("git rev-parse HEAD", work).strip()
    run(verdict_line.replace("COMMIT", head), book, "operator")
    assert "LANDED" in run(land_line, work, "builder") and main() == head

    (work / "app.py").write_text("GREETING = 'goodbye'\n")       # its test fails: land.py's commit refuses it first
    run("git commit -q -am 'a fault'", work)
    run(verdict_line.replace("COMMIT", run("git rev-parse HEAD", work).strip()), book, "operator")
    failed = run(land_line, work, "builder", rc=1)
    assert "test_app" in failed and main() == head, failed
    # nor as notes, which meet no test and no verdict (Board #245 A): not that commit, nor one named a document
    as_notes = land_line.replace(" code", " notes")
    assert as_notes != land_line and "documents (.md) alone; land as code: app.py" in run(as_notes, work, "builder", rc=2)
    run("git reset -q --hard main && git mv app.py app.md && git commit -q -m renamed", work)
    assert "land as code: app.py" in run(as_notes, work, "builder", rc=2) and main() == head
    run("git reset -q --hard main && echo words > NOTES.md && echo x = 1 > new.py", work)
    notes_line = commit_line.split(" app.py")[0].replace(" code ", " notes ")
    (work.parent / "message.txt").write_text("builder: a note\n")
    assert "land as code: new.py" in run(f"{notes_line} NOTES.md new.py", work, "builder", rc=2)
    run(f"{notes_line} NOTES.md && rm new.py", work, "builder")
    assert "LANDED" in run(as_notes, work, "builder") and main() != head
    # the starter alone: git failing is no pass, and a submodule is no document, whatever git's settings say (#3171)
    starter = "python3 .claude/lane_check.py builder --doc-only"
    run(f"{starter} --range no-such..HEAD", work, "builder", rc=1)
    run("git config diff.ignoreSubmodules all && git update-index --add --cacheinfo 160000,$(git rev-parse HEAD),sub", work)
    assert "land as code: sub" in run(starter, work, "builder", rc=1)
    run("git config --unset diff.ignoreSubmodules && git reset -q", work)
    assert run("git status --porcelain", book) == ""        # the Board's record, written by now, is in no repository
    # the hooks' bytecode, which each tree has by now, is in no commit (the full audit's 4d-M3)
    assert (work / ".claude" / "__pycache__").is_dir() and (book / ".claude" / "__pycache__").is_dir()
    assert run("git add -A && git status --porcelain", work, "builder") == ""


def test_the_readmes_setup_installs_neither_of_gits_hooks_and_its_option_both(tmp_path):
    """Board #244 A, the full audit's 4d-M2 (its d4.py): the README did not say that its setup installs no ref hook and
    no push hook, and a builder's script, which the guard does not read, pushed main. With the option that it now names,
    the step printed for them installs both, and the same script is refused."""
    with open(os.path.join(os.path.dirname(PKG), "README.md"), encoding="utf-8") as fh:
        option = re.search(r"It installs neither of git's hooks, .*?`(--protect '[^']+')`", fh.read(), re.S).group(1)
    for given, both in (("", False), (option, True)):
        toy = Toy(tmp_path / str(both))
        run, book, work = toy.run, toy.book, toy.work / "book-builder"
        run("git init -q --bare ../remote.git && git remote add origin ../remote.git && git push -q origin main", book)
        before = run("git --git-dir=../remote.git rev-parse main", book)
        toy.steps(run(f"{readme_lines()[0]} {given}", book))
        ours = [h for h in ("reference-transaction", "pre-push") if (book / ".git" / "hooks" / h).exists()]
        assert ours == (["reference-transaction", "pre-push"] if both else []), ours
        (work / "rel.py").write_text("import subprocess\nsubprocess.run(['git', 'push', '-q', '../remote.git', "
                                     "'HEAD:main'], check=True)\n")
        said = run("python3 rel.py", work, "builder", rc=1 if both else 0)
        assert ("refused by the push hook" in said) == both, said
        assert (run("git --git-dir=../remote.git rev-parse main", book) == before) == both


def test_a_project_that_ignores_the_guards_files_is_told_that_its_worktrees_have_none(tmp_path):
    """Board #244 A, the full audit's 4b-M3 (its s2.py): with `.claude/` ignored, the printed `git add` stopped, the
    commit after it went through, and the builder's worktree had no hook, unsaid. Now said, with the line to take out;
    with it out, the worktree has the hook: the setup run again, before any commit, prints the add and the commit of
    what the first run wrote (#3171). A project that ignores bytecode by a line of its own gets no second one, and a
    file that a `!` line lets in is not called ignored."""
    toy = Toy(tmp_path)
    run, book = toy.run, toy.book
    setup_line = readme_lines()[0]
    (book / ".gitignore").write_text(".venv/\n.claude/*\n!.claude/**\n")
    assert "NO GUARD" not in run(setup_line.replace(" --write", ""), book)
    (book / ".gitignore").write_text(".venv/\n*.py[cod]\n.claude/\n")
    run("git commit -q -am ignore", book)
    out = run(setup_line.replace(" --write", ""), book)
    warned, steps = out.split("\nNothing written")
    assert "NO GUARD IN A ROLE'S WORKTREE: git ignores" in warned and ".gitignore:3:.claude/" in warned, out
    assert len(re.findall(r"\.gitignore:\d", warned)) == 1, "the one line, once"
    out = run(setup_line, book)
    assert "NO GUARD IN A ROLE'S WORKTREE" in out
    text = (book / ".gitignore").read_text()
    assert "__pycache__" not in text, text
    (book / ".gitignore").write_text(text.replace(".claude/\n", "", 1))
    out = run(setup_line, book)
    assert "NO GUARD" not in out and "wrote" not in out
    toy.steps(out)
    assert (toy.work / "book-builder" / ".claude" / "hooks" / "role_guard.py").exists()


def test_a_new_projects_verifier_is_a_role_of_its_own_or_the_setup_is_refused(tmp_path):
    """mishmeret-verifier's #3144, NIT 1: no test gave `--verifier` to a new project."""
    toy = Toy(tmp_path)
    line = readme_lines()[0].replace(" --landing", " --role checker=../book-checker --landing --verifier ")
    refused = toy.run(line.replace("--verifier ", "--verifier nobody"), toy.book, rc=1)
    assert "not written: " in refused and "land.verifier 'nobody' is not one of the roles" in refused, refused
    assert toy.run("git status --porcelain", toy.book) == ""
    toy.run(line.replace("--verifier ", "--verifier checker"), toy.book)
    assert toy.config()["land"]["verifier"] == "checker"


def test_a_project_with_the_guard_alone_gains_the_landing_by_what_the_setup_prints(tmp_path):
    """A KEPT CONFIG (notes/PLAN-README-PROJECT.md; mishmeret-verifier's #3136): --landing prints the fields it lacks
    and each role's keys, by its name - pasted, a run with no option writes the shims that git tracks in no folder,
    keeps the project's own lane check, and prints a `git add` with the config, which each worktree needs; a change then
    lands by the project's own tools/land.py, on the verifier's word. The gate's Python, missing, is said. A config with
    a Board and no landing is asked for the landing alone."""
    toy = Toy(tmp_path)
    run, book, work = toy.run, toy.book, toy.work / "book-builder"
    guard = "python3 ~/work/mishmeret/mishmeret/setup_project.py . --project book --operator operator " + " ".join(
        f"--role {r}=../book-{r}" for r in ("writer", "builder", "checker")) + " --write"
    toy.steps(run(guard, book))
    assert "land" not in toy.config() and not (book / ".claude" / "land.py").exists()

    def printed(line):
        """The fields and the roles' keys that a run prints to paste."""
        text, found = run(line, book).split("then run this again:\n")[1], []
        while text.startswith("{"):
            value, end = json.JSONDecoder().raw_decode(text)
            found, text = found + [value], text[end + 1:]
        return found
    path = book / ".mishmeret" / "config.json"
    landing = guard.split(" --role")[0] + " --landing"       # the operator alone named, as at a pin move
    refused = run(landing + " --verifier nobody", book, rc=1)
    assert "land.verifier 'nobody' is not one of the roles" in refused, refused
    for slip in ('--role "the builder=../b3"', '--protect "v*"'):       # judged though the config is kept (#3139)
        for line in (guard, landing + " --verifier checker --write"):
            assert "not written: " in run(f"{line} {slip}", book, rc=1), (line, slip)
    assert run("git status --porcelain", book) == ""
    fields, keys = printed(landing + " --verifier checker")
    assert set(fields) == {"board_dir", "board_port", "page_order", "budget", "land", "python"}, fields
    assert fields["page_order"] == list(keys) == ["operator", "writer", "builder", "checker"]
    assert {r: k.get("kind") for r, k in keys.items()} == dict.fromkeys(keys, None) | {"builder": "builder"}
    cfg = toy.config()
    cfg.update(fields)
    for r in cfg["roles"]:
        r.update(keys[r["name"]])
    path.write_text(json.dumps(cfg))

    own = "print('PASS: the project\\'s own lanes')\n"
    (book / ".claude" / "lane_check.py").write_text(own)
    (book / "tools").mkdir()
    (book / "tools" / "land.py").write_text(
        "import os\nimport sys\n\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', "
        "'.claude'))\nimport mishmeret_shim\n\nmishmeret_shim.stand_in(__name__, 'tools/land.py', 'land', 'command')\n")
    run("git add tools .claude/lane_check.py && git commit -q -m own", book)
    toy.steps(run(guard, book))
    assert run("git status --porcelain", book) == "" and toy.config() == cfg
    assert (book / ".claude" / "lane_check.py").read_text() == own and not (book / ".claude" / "land.py").exists()
    assert sorted(os.listdir(book / ".claude" / "board")) == ["board.py", "board_server.py"]

    run("git merge -q --ff-only main", work)
    (work / "app.py").write_text("GREETING = 'hello'     # a change\n")
    (toy.work / "message.txt").write_text("builder: a comment\n")
    commit = "python3 tools/land.py commit builder code -F ../message.txt app.py --tests tests/"
    missing = run(commit, work, "builder", rc=2)
    assert "'.venv/bin/python'" in missing and "make it" in missing, missing
    toy.venv()
    run(commit, work, "builder")
    head = run("git rev-parse HEAD", work).strip()
    run("git merge -q --ff-only main", toy.work / "book-checker")
    run(f"python3 .claude/board/board.py send --role checker --to builder --text checked --verdict 'READY TO LAND' "
        f"--head {head}", toy.work / "book-checker", "checker")
    assert "LANDED" in run("python3 tools/land.py land builder code", work, "builder")
    assert run("git rev-parse main", book).strip() == head

    del cfg["land"]
    cfg["roles"][1].update(corner=False, page_light="", page_dark="")       # its own Board: the writer has no corner
    cfg["page_order"].remove("writer")
    path.write_text(json.dumps(cfg))
    assert [sorted(p) for p in printed(landing)] == [["land"]]
    cfg["roles"][2]["kind"] = "architect"       # a role's own kind stays, whatever its name
    path.write_text(json.dumps(cfg))
    assert printed(landing)[1:] == [{"writer": {"kind": "builder"}}]


def test_the_landing_and_the_board_run_where_the_shim_is_in_the_config_folder(tmp_path):
    """A project that keeps its shim's helper in .mishmeret/ (#3052; mishmeret-verifier's #3139): land.py is put beside
    it, and the Board's shims look for it there."""
    toy = Toy(tmp_path)
    (toy.book / ".mishmeret").mkdir()
    shutil.copy(os.path.join(PKG, "project_shim.py"), toy.book / ".mishmeret" / "mishmeret_shim.py")
    toy.run("git add .mishmeret && git commit -q -m helper", toy.book)
    toy.steps(toy.run(readme_lines()[0], toy.book))
    assert not (toy.book / ".claude" / "land.py").exists()
    assert "usage" in toy.run("python3 .mishmeret/land.py --help", toy.book)
    toy.run("python3 .claude/board/board.py inbox --role operator", toy.book, "operator")
