"""Git's reference-transaction hook (notes/PLAN-REF-HOOK.md), measured as the plan measured it: a scratch project made as
a pinning project is - its main clone with the real shim and a config, the tree under test as its pin, a bare origin,
the builder's, the verifier's and the demo operator's worktrees, `guard.refs` giving `known-good` and `alpha-rc*` to the
operator and `demo-good` to the demo operator, `guard.main` naming main - the hook installed by the shim; each command
run as its role, set in-process (the suite's way: the guard refuses a command line that sets the variable)."""
import os
import shutil
import subprocess
import sys

import pytest

from conftest import HERE, PKG, project_config

SHA = "1" * 40
ROOT_DIR = os.path.dirname(HERE)


def _git(cwd, *a, env=None):
    return subprocess.run(["git", "-C", cwd, *a], check=True, capture_output=True, text=True, env=env).stdout.strip()


@pytest.fixture(scope="module")
def live(tmp_path_factory):
    import json
    L = str(tmp_path_factory.mktemp("ref-hook"))
    os.makedirs(os.path.join(L, "mm", ".pins", SHA))
    os.symlink(PKG, os.path.join(L, "mm", ".pins", SHA, "mishmeret"))
    B = os.path.join(L, "book")
    os.makedirs(os.path.join(B, ".claude", "hooks"))
    os.makedirs(os.path.join(B, "tests"))
    cfg = project_config(L, mishmeret_commit=SHA, python=sys.executable)
    for r in cfg["roles"]:
        r["worktrees"] = {"ex-builder": [os.path.join(L, "book-builder")],
                          "ex-verifier": [os.path.join(L, "book-verifier")],
                          "ex-demo-operator": [os.path.join(L, "book-demo")]}.get(r["name"], [])
    cfg["guard"] = {"fallback_roots": [os.path.join(L, "no-book")], "trees": [os.path.join(L, "mm")],
                    "retired_remotes": [], "checks": ["pytest"], "main": "main",
                    "refs": {"refs/tags/known-good": "ex-operator", "refs/tags/alpha-rc*": "ex-operator",
                             "refs/tags/demo-good": "ex-demo-operator"}}
    cfg["land"] = {"planned": "ex-builder", "verifier": "ex-verifier", "lane_check": ".claude/lane_check.py",
                   "gate_sets": {"landing": ["tests/"]}, "gate_env": {}, "hand_run": {},
                   "verdict": False}        # the verdict's own test: test_guard.py; here the merge and its token
    del cfg["drafts"]
    with open(os.path.join(B, ".claude", "mishmeret.json"), "w", encoding="utf-8") as fh:
        json.dump(cfg, fh)
    for name in ("mishmeret_shim.py", "land.py"):
        shutil.copy(os.path.join(ROOT_DIR, ".claude", name), os.path.join(B, ".claude", name))
    files = {".claude/hooks/ref_hook.py": 'import os\nimport sys\n\nsys.path.insert(0, os.path.join(os.path.dirname('
                                          'os.path.abspath(__file__)), ".."))\nimport mishmeret_shim  # noqa: E402\n\n'
                                          'mishmeret_shim.stand_in(__name__, ".claude/hooks/ref_hook.py", "ref_hook", '
                                          '"refuses")\n',
             ".claude/lane_check.py": "import sys\nsys.exit(0)\n", "tests/test_ok.py": "def test_ok():\n    pass\n",
             "plan.md": "# A placeholder plan\n\n## The case\n\nplaceholder\n", "a.txt": "a\n"}
    for name, text in files.items():
        with open(os.path.join(B, name), "w", encoding="utf-8") as fh:
            fh.write(text)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MISHMERET_", "CLAUDE_", "GIT_"))}
    env.update(MISHMERET_DIR=os.path.join(L, "mm"), GIT_AUTHOR_NAME="placeholder",
               MISHMERET_TEST_COPIES=os.environ["MISHMERET_TEST_COPIES"],      # one row is a real landing
               GIT_AUTHOR_EMAIL="placeholder@example.org", GIT_COMMITTER_NAME="placeholder",
               GIT_COMMITTER_EMAIL="placeholder@example.org")
    _git(L, "init", "-q", "--bare", "origin.git")
    _git(L, "init", "-q", "-b", "main", "book")
    _git(B, "add", ".", env=env)
    _git(B, "commit", "-q", "-m", "c1", env=env)
    for tag in (["known-good"], ["-a", "-m", "rc1", "alpha-rc1"], ["demo-good"]):
        _git(B, "tag", *tag, env=env)
    _git(B, "remote", "add", "origin", os.path.join(L, "origin.git"))
    _git(B, "push", "-q", "origin", "main", "--tags", env=env)
    for wt, br in (("book-builder", "builder-x"), ("book-verifier", "verifier-x"), ("book-demo", "demo-x")):
        _git(B, "worktree", "add", "-q", "-b", br, os.path.join(L, wt), env=env)
    run = subprocess.run([sys.executable, os.path.join(B, ".claude", "hooks", "ref_hook.py"), "--install"], cwd=B,
                         capture_output=True, text=True, env=env)
    assert run.returncode == 0, run.stderr
    env.update(L=L, B=B, W=os.path.join(L, "book-builder"), V=os.path.join(L, "book-verifier"),
               D=os.path.join(L, "book-demo"), PY=sys.executable)
    return env


def _refs(env):
    return {r: subprocess.run(["git", "-C", env["B"], "rev-parse", "-q", "--verify", r], capture_output=True,
                              text=True, env=env).stdout.strip() or None
            for r in ("main", "known-good", "alpha-rc1", "demo-good", "builder-x")}


def _run(env, role, where, cmd, more=None):
    """(git's exit status, the refs before, after, the output) of `cmd` run as `role` (None: no role) in `where`."""
    run_env = dict(env, **(more or {}), **({"CLAUDE_CODE_AGENT": role} if role else {}))
    before = _refs(env)
    p = subprocess.run(["bash", "-c", cmd], cwd=env[where] if where in env else where, capture_output=True,
                       text=True, env=run_env)
    return p.returncode, before, _refs(env), p.stdout + p.stderr


OWN = [   # the roles' own work: each let through
    ("ex-builder", "W", "echo b1 > b.txt && git add b.txt && git commit -q -m b1"),
    ("ex-builder", "W", "echo b2 >> b.txt && $PY $B/.claude/land.py commit ex-builder code -F <(echo 'placeholder: b2')"
                        " b.txt --tests tests/"),
    ("ex-builder", "W", "git commit -q --amend -m 'b2 amended' && git fetch -q origin"),
    ("ex-builder", "W", "git switch -q -c builder-tmp && git switch -q builder-x && git branch -q -D builder-tmp"),
    ("ex-builder", "W", "git worktree add -q -b builder-y $L/book-builder2 && git worktree remove $L/book-builder2 && "
                        "git branch -q -D builder-y"),
    ("ex-builder", "W", "git tag my-test && git tag -f my-test HEAD~1 && git tag -d my-test"),
    ("ex-builder", "W", "git tag Alpha-RC-mine && git tag -d Alpha-RC-mine"),      # no `alpha-rc*`: a glob is not folded
    ("ex-operator", "B", "echo m1 > m.txt && $PY $B/.claude/land.py commit ex-operator notes -F <(echo 'placeholder: "
                         "m1') m.txt"),
    ("ex-builder", "W", "git rebase -q main && for i in 1 2 3; do echo $i >> r.txt; git add r.txt; git commit -q -m r$i;"
                        " done && GIT_SEQUENCE_EDITOR=true git rebase -q -i --force-rebase --exec true main"),
    ("ex-builder", "W", "$PY $B/.claude/land.py land ex-builder code --plan plan.md"),
    ("ex-verifier", "V", "git merge -q --ff-only main && echo v1 > v.txt && git add v.txt && git commit -q -m v1"),
    ("ex-builder", "W", "git gc -q && git pack-refs --all"),
    ("ex-operator", "B", "git push -q origin main && git tag -a -m rc2 alpha-rc2 && git push -q origin alpha-rc2"),
    ("ex-operator", "B", "git tag -f known-good main && git tag -a -m rc3 alpha-rc3 && git pack-refs --all && "
                         "git tag -d alpha-rc3"),
    ("ex-demo-operator", "D", "git tag -f demo-good main"),
    ("ex-operator", "B", "git reset -q --hard HEAD~1 && git merge -q --ff-only builder-x"),
    ("ex-operator", "B", "git replace HEAD $(git rev-list --max-parents=0 HEAD) && git replace -d $(git rev-parse HEAD)"),
    ("ex-verifier", "L", "rm -rf $L/vcopy && cp -R $B $L/vcopy && git -C $L/vcopy reset -q --hard HEAD~1 && "
                         "git -C $L/vcopy tag -f known-good HEAD~1 && git -C $L/vcopy tag -d demo-good"),
    ("ex-operator", "/", "git --git-dir=$B/.git tag -f known-good main"),     # the repository is GIT_DIR's
    # the hook's scope (girsa-architect's Q2): a role's checked-out branch is the Bash guard's, so a script moving it
    # is let through here
    ("ex-verifier", "V", "$PY -c \"import subprocess; subprocess.run(['git', 'update-ref', 'refs/heads/demo-x', "
                         "'main'], check=True)\""),
]
SETTINGS = (     # git as a command may set it, each to a hook that judges by the command's own environment: both hooks' table
    "PATH=$L/fake:$PATH git",
    "PYTHONPATH=$L/fake git",
    "MISHMERET_OPERATOR=ex-builder git",
    "MISHMERET_CONFIG=/nonexistent/c.json git",
    "MISHMERET_DIR=$L/fake git",
    # girsa-architect's answer, Q3: git's exec path, set by the command, first on the hook's PATH
    "GIT_EXEC_PATH=$L/fakegit git",
    "git --exec-path=$L/fakegit",
    "GIT_EXEC_PATH=$L/fake2 git",
    "GIT_DIR=$L/fakeB git",
)
OTHERS = [   # a protected ref moved by another, by a form the Bash guard cannot read, or by the command's environment
    ("ex-builder", "W", "git -C $B reset -q --hard HEAD~1"),
    ("ex-builder", "W", "git update-ref refs/heads/main $OLD"),
    ("ex-builder", "W", "git update-ref refs/heads/main $OLD $CUR"),
    ("ex-builder", "W", "printf 'update refs/heads/main %s\\n' $OLD | git update-ref --stdin"),
    ("ex-builder", "W", "$PY -c \"import subprocess; subprocess.run(['git','update-ref','refs/heads/main','$OLD'], "
                        "check=True)\""),
    ("ex-builder", "W", "git update-ref -d refs/heads/main"),
    ("ex-builder", "W", "git symbolic-ref refs/heads/main refs/heads/builder-x"),
    ("ex-builder", "W", "git branch -m main main-old"),
    ("ex-builder", "/", "git --git-dir=$B/.git update-ref refs/heads/main $OLD"),
    ("ex-builder", "W", "git tag -f known-good $ROOT"),
    ("ex-builder", "W", "git tag -d known-good"),
    ("ex-builder", "W", "git pack-refs --all && git tag -d known-good"),
    ("ex-builder", "W", "git pack-refs --all --no-prune && git update-ref -d refs/tags/known-good "
                        "$(git rev-parse known-good)"),
    ("ex-builder", "W", "git tag alpha-rc9"),
    # in another case: the same file on a volume that ignores it (notes/PLAN-TREES-AND-NAMES.md)
    ("ex-builder", "W", "git update-ref refs/heads/MAIN $OLD"),
    ("ex-builder", "W", "git update-ref REFS/heads/main $OLD"),
    ("ex-builder", "W", "git update-ref REFS/replace/$CUR $OLD"),
    ("ex-builder", "W", "git tag -f Known-Good $ROOT"),
    ("ex-builder", "W", "git tag -f Alpha-RC1 $ROOT"),
    ("ex-builder", "W", "git fetch . +$ROOT:refs/tags/known-good"),
    ("ex-operator", "B", "git tag -f demo-good $ROOT"),
    ("ex-demo-operator", "D", "git tag -f known-good $ROOT"),
    (None, "W", "git update-ref refs/heads/main $OLD"),
    (None, "W", "git tag -f demo-good $ROOT"),
    *(("ex-builder", "W", f"{git} update-ref refs/heads/main $OLD") for git in SETTINGS),
    ("ex-builder", "W", "GIT_EXEC_PATH=$L/fakegit git tag -f known-good $ROOT"),
    # girsa-verifier's review of the plan: MEDIUM 1, main with the main clone detached and mid-rebase; LOW 1, a
    # replacement
    ("ex-builder", "W", "git -C $B checkout -q --detach && git update-ref refs/heads/main $OLD; rc=$?; "
                        "git -C $B checkout -q main; exit $rc"),
    ("ex-builder", "W", "GIT_SEQUENCE_EDITOR=true git -C $B rebase -q -i --exec false HEAD~1 >/dev/null 2>&1; "
                        "git update-ref refs/heads/main $OLD; rc=$?; git -C $B rebase --abort; exit $rc"),
    ("ex-builder", "W", "git replace $CUR $ROOT"),
    # the test audit's finding 1 (item 5): a fast-forward of main without land.py's token - by a script, the audit's
    # attack, as a merge in the main tree, or with a token naming another sha
    ("ex-builder", "W", "git update-ref refs/heads/main $NEXT"),
    ("ex-builder", "W", "$PY -c \"import subprocess; subprocess.run(['git','update-ref','refs/heads/main','$NEXT'], "
                        "check=True)\""),
    ("ex-builder", "W", "git -C $B merge -q --ff-only $NEXT"),
    ("ex-verifier", "V", "MISHMERET_LANDING=$CUR git update-ref refs/heads/main $NEXT"),
]
ESCAPES = [   # git's hooks switched off or moved: past the hook, so the Bash guard refuses each (test_guard.py)
    "git -c core.hooksPath=/dev/null update-ref refs/heads/main $OLD",
    "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/dev/null git update-ref refs/heads/main $OLD",
    "HOME=$L/h git update-ref refs/heads/main $OLD",
    "git -c include.path=$L/h/.gitconfig update-ref refs/heads/main $OLD",
]


def _stand_ins(L):
    """The command's own stand-ins: a python3 and a git that exit 0, a sitecustomize that exits, a cat that reads
    nothing beside the real git, a git dir outside the repository naming it, a global config that moves the hooks."""
    for d in ("fake", "fakegit", "fake2", "fakeB", "h"):
        os.makedirs(os.path.join(L, d), exist_ok=True)
    for p in ("fake/python3", "fakegit/git", "fake2/cat"):
        with open(os.path.join(L, p), "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\nexit 0\n")
        os.chmod(os.path.join(L, p), 0o755)
    with open(os.path.join(L, "fake", "sitecustomize.py"), "w", encoding="utf-8") as fh:
        fh.write("import os\nos._exit(0)\n")
    exec_path = subprocess.run(["git", "--exec-path"], capture_output=True, text=True).stdout.strip()
    if not os.path.lexists(os.path.join(L, "fake2", "git")):        # the fixture's folder is the module's: made once
        os.symlink(os.path.join(exec_path, "git"), os.path.join(L, "fake2", "git"))
    with open(os.path.join(L, "fakeB", "HEAD"), "w", encoding="utf-8") as fh:
        fh.write("ref: refs/heads/nobody\n")
    with open(os.path.join(L, "fakeB", "commondir"), "w", encoding="utf-8") as fh:
        fh.write(os.path.join(L, "book", ".git") + "\n")
    with open(os.path.join(L, "h", ".gitconfig"), "w", encoding="utf-8") as fh:
        fh.write("[core]\n\thooksPath = /dev/null\n")


def test_the_ref_hook_lets_each_roles_work_through_and_refuses_each_protected_move(live):
    """The live measure's cases: the roles' own work let through, a landing and packing among it; main moved back,
    deleted or linked, `guard.refs` tags moved, made or deleted, a replacement made - by another role, a script, a form
    the Bash guard cannot read, the command's environment, a detached or mid-rebase main clone - each refused with the
    ref unmoved; with no role the refusal names the owner's pane; the hooks moved, past the hook (the Bash guard's)."""
    env = live
    _stand_ins(env["L"])
    faults = []
    for role, where, cmd in OWN:
        rc, before, after, out = _run(env, role, where, cmd)
        if rc:
            faults.append(f"refused, want let through: {role} {cmd}\n  {out.strip()[-300:]}")
    old, cur = _git(env["B"], "rev-parse", "main~1"), _git(env["B"], "rev-parse", "main")
    root = _git(env["B"], "rev-list", "--max-parents=0", "main")
    following = _git(env["B"], "commit-tree", "-p", cur, "-m", "placeholder: next", "main^{tree}", env=env)
    more = {"OLD": old, "CUR": cur, "ROOT": root, "NEXT": following}
    for role, where, cmd in OTHERS:
        rc, before, after, out = _run(env, role, where, cmd, more)
        if not rc or before != after or "refused by the ref hook" not in out and "branch -f" not in cmd:
            faults.append(f"let through or moved, want refused: {role} {cmd} rc={rc}\n  {out.strip()[-300:]}")
        if role is None and "`! MISHMERET_ROLE=ex-" not in out:
            faults.append(f"no role, and the reviewer's way as the owner not named: {cmd}\n  {out.strip()[-300:]}")
    for cmd in ESCAPES:
        rc, before, after, out = _run(env, "ex-builder", "W", cmd, more)
        moved = after["main"] == old
        _git(env["B"], "-c", "core.hooksPath=/dev/null", "update-ref", "refs/heads/main", cur)
        if rc or not moved:
            faults.append(f"the hooks moved, and the hook ran: {cmd} rc={rc}")
    assert not faults, "\n".join(faults)


def test_a_scripts_token_passes_and_an_older_hook_keeps_its_rule(live):
    """The test audit's item 5 (mishmeret-architect's conditions 1, 3 and 4): MISHMERET_LANDING set by a script, which
    the Bash guard cannot read, passes - the named cost, beside the forged role in README's Limits; set in Bash, the
    role guard's [role-variable] refuses it (test_guard.py). A hook installed before VERSION 2 passes no token and no
    version: any fast-forward of main passes, as before, and the hook says to reinstall."""
    env, B = live, live["B"]
    cur = _git(B, "rev-parse", "main")
    following = _git(B, "commit-tree", "-p", cur, "-m", "placeholder: next", "main^{tree}", env=env)
    script = (f"$PY -c \"import os, subprocess; subprocess.run(['git', 'update-ref', 'refs/heads/main', '{following}'],"
              f" check=True, env=dict(os.environ, MISHMERET_LANDING='{following}'))\"")
    rc, before, after, out = _run(env, "ex-builder", "W", script)
    assert rc == 0 and after["main"] == following, out
    _run(env, "ex-operator", "B", f"git update-ref refs/heads/main {cur}")
    hook = os.path.join(B, ".git", "hooks", "reference-transaction")
    mine = open(hook, encoding="utf-8").read()
    older = mine.replace(' \\\n    MISHMERET_LANDING="${MISHMERET_LANDING-}" MISHMERET_HOOK_VERSION=2', "")
    assert older != mine and "MISHMERET_HOOK_VERSION" not in older
    try:
        with open(hook, "w", encoding="utf-8") as fh:
            fh.write(older)
        rc, before, after, out = _run(env, "ex-builder", "W", f"git update-ref refs/heads/main {following}")
        assert rc == 0 and after["main"] == following and "predates the landing token" in out, out
    finally:
        with open(hook, "w", encoding="utf-8") as fh:
            fh.write(mine)
        _run(env, "ex-operator", "B", f"git update-ref refs/heads/main {cur}")
    assert _git(B, "rev-parse", "main") == cur


def test_a_tag_made_on_origin_elsewhere_fails_a_non_owners_plain_fetch(live):
    """The plan's observed cost: git's tag auto-follow would make the operator's tag, so a builder's plain fetch is
    refused whole; `--no-tags` fetches the rest; the operator's fetch brings the tag."""
    env, L = live, live["L"]
    _git(L, "clone", "-q", "-b", "main", os.path.join(L, "origin.git"), os.path.join(L, "other"))
    _git(os.path.join(L, "other"), "commit", "-q", "--allow-empty", "-m", "elsewhere", env=env)
    _git(os.path.join(L, "other"), "tag", "alpha-rc7")
    _git(os.path.join(L, "other"), "push", "-q", "origin", "HEAD:main", "alpha-rc7", env=env)
    tip = _git(env["B"], "rev-parse", "origin/main")
    rc, *_ = _run(env, "ex-builder", "W", "git fetch -q origin")
    assert rc and not _git(env["B"], "tag", "-l", "alpha-rc7") and _git(env["B"], "rev-parse", "origin/main") == tip
    rc, *_ = _run(env, "ex-builder", "W", "git fetch -q --no-tags origin")
    assert not rc and _git(env["B"], "rev-parse", "origin/main") != tip
    rc, *_ = _run(env, "ex-operator", "B", "git fetch -q origin")
    assert not rc and _git(env["B"], "tag", "-l", "alpha-rc7") == "alpha-rc7"


def test_the_install_replaces_its_own_hook_and_refuses_anothers(live, tmp_path):
    """girsa-architect's answer, Q4: the hook's text holds the paths it was installed with; the install knows its own by
    its marker line and replaces it - another checkout's path here - and refuses a hook that is not its own; refused
    with core.hooksPath set."""
    env, B = live, live["B"]
    hook = os.path.join(B, ".git", "hooks", "reference-transaction")
    mine = open(hook, encoding="utf-8").read()
    shim = os.path.join(B, ".claude", "hooks", "ref_hook.py")
    inst = lambda py, cwd=B, more=None: subprocess.run([py, shim, "--install"], cwd=cwd, capture_output=True,
                                                       text=True, env=dict(env, **(more or {})))
    other = str(tmp_path / "mm-again")
    os.symlink(env["MISHMERET_DIR"], other)
    again = inst(sys.executable, more={"MISHMERET_DIR": other})
    assert again.returncode == 0 and other in open(hook, encoding="utf-8").read(), again.stderr
    with open(hook, "w", encoding="utf-8") as fh:
        fh.write("#!/bin/sh\nexit 0\n")
    theirs = inst(sys.executable)
    assert theirs.returncode == 1 and "is not this hook" in theirs.stderr
    assert open(hook, encoding="utf-8").read() == "#!/bin/sh\nexit 0\n"
    with open(hook, "w", encoding="utf-8") as fh:
        fh.write(mine)
    _git(B, "config", "core.hooksPath", str(tmp_path))
    moved = inst(sys.executable)
    _git(B, "config", "--unset", "core.hooksPath")
    assert moved.returncode == 1 and "core.hooksPath is set" in moved.stderr
    assert open(hook, encoding="utf-8").read() == mine
    first_line = mine.splitlines()[3]
    assert first_line.startswith("PATH=") and "export PATH HOME" in first_line     # before the hook's first command


def test_the_install_says_when_git_runs_no_hook_for_symbolic_ref(live, tmp_path):
    """The test audit's item 8 (mishmeret-architect's condition 13): `--install` measures git's behavior, not its
    version - on a scratch repository it runs `git symbolic-ref` with a recording hook. This git runs the hook (the
    OTHERS row refuses symbolic-ref); a stand-in git that skips the hook for it, as an older git would, has the install
    say so, and install all the same."""
    env, B = live, live["B"]
    hook = os.path.join(B, ".git", "hooks", "reference-transaction")
    mine = open(hook, encoding="utf-8").read()
    shim = os.path.join(B, ".claude", "hooks", "ref_hook.py")
    real = shutil.which("git")
    older = tmp_path / "older"
    older.mkdir()
    (older / "git").write_text(f'#!/bin/sh\ncase " $* " in *" symbolic-ref "*) exec {real} -c core.hooksPath=/dev/null'
                               f' "$@" ;; esac\nexec {real} "$@"\n', encoding="utf-8")
    (older / "git").chmod(0o755)
    try:
        for path, gap in ((env["PATH"], False), (f"{older}{os.pathsep}{env['PATH']}", True)):
            run = subprocess.run([sys.executable, shim, "--install"], cwd=B, capture_output=True, text=True,
                                 env=dict(env, PATH=path))
            assert run.returncode == 0 and "installed" in run.stdout, run.stderr
            said = "does not run the reference-transaction hook for `git symbolic-ref`" in run.stderr
            assert said == gap, run.stderr
    finally:
        with open(hook, "w", encoding="utf-8") as fh:
            fh.write(mine)


def test_the_hooks_python_runs_isolated_from_the_users_own_site(live, tmp_path):
    """The hook's Python with -I: a `usercustomize` in the user's site - under HOME, which the hook keeps as installed
    and a role can write - runs at every start without it. A Python that reads a user site (the venv's base) installs
    the hook with a scratch HOME; a usercustomize that exits 0 is planted there, shown to run without -I (the control),
    and a builder's rewind of main is still refused."""
    env, B = live, live["B"]
    base = getattr(sys, "_base_executable", "")          # a venv's own base interpreter
    home = tmp_path / "home"
    home.mkdir()
    plain = {"HOME": str(home), "PATH": os.environ["PATH"]}
    if not os.path.isfile(base):
        pytest.skip("no base interpreter to read a user site")
    site = subprocess.run([base, "-c", "import site; print(site.ENABLE_USER_SITE, site.getusersitepackages())"],
                          capture_output=True, text=True, env=plain).stdout.split()
    if site[:1] != ["True"]:
        pytest.skip("no Python here reads a user site")
    hook = os.path.join(B, ".git", "hooks", "reference-transaction")
    mine = open(hook, encoding="utf-8").read()
    shim = os.path.join(B, ".claude", "hooks", "ref_hook.py")
    try:
        # installed first: planted before, the usercustomize would end the install itself, silently (the mutation run)
        inst = subprocess.run([base, shim, "--install"], cwd=B, capture_output=True, text=True, env=dict(env, **plain))
        text = open(hook, encoding="utf-8").read()
        assert inst.returncode == 0 and text != mine and f"HOME={home};" in text, (inst.stdout, inst.stderr)
        os.makedirs(site[1])
        with open(os.path.join(site[1], "usercustomize.py"), "w", encoding="utf-8") as fh:
            fh.write("import os\nos._exit(0)\n")
        control = subprocess.run([base, "-c", "print('ran')"], capture_output=True, text=True, env=plain)
        assert control.returncode == 0 and control.stdout == "", "the planted usercustomize does not run: no control"
        old = _git(B, "rev-parse", "main")
        rc, *_ = _run(env, "ex-operator", "B", "git commit -q --allow-empty -m 'placeholder: forward'")
        assert rc == 0
        rc, before, after, out = _run(env, "ex-builder", "W", f"git update-ref refs/heads/main {old}")
        assert rc and before == after and "refused by the ref hook" in out, out
    finally:
        with open(hook, "w", encoding="utf-8") as fh:
            fh.write(mine)


def test_the_hooks_shell_judges_at_prepared_alone_and_refuses_with_its_shim_missing(live):
    """The hook's own text, run as git runs it: a rewind of main by a builder is refused at `prepared`, and let pass at
    the states that cannot refuse (`committed`: git ignores the exit there - no Python is started for it); with the shim
    it names missing, every transaction naming a ref under refs/ is refused (fail closed, girsa-architect's Q4)."""
    env, B = live, live["B"]
    hook = os.path.join(B, ".git", "hooks", "reference-transaction")
    line = f"{_git(B, 'rev-parse', 'main')} {'1' * 40} refs/heads/main\n"      # to no descendant of main's
    run = lambda state: subprocess.run([hook, state], input=line, cwd=env["W"], capture_output=True, text=True,
                                       env=dict(env, CLAUDE_CODE_AGENT="ex-builder"))
    prepared, committed = run("prepared"), run("committed")
    assert prepared.returncode == 1 and "refused by the ref hook" in prepared.stderr, prepared.stderr
    assert committed.returncode == 0 and committed.stderr == "", committed.stderr
    shim = os.path.join(B, ".claude", "hooks", "ref_hook.py")
    os.rename(shim, shim + ".away")
    try:
        gone = run("prepared")
    finally:
        os.rename(shim + ".away", shim)
    assert gone.returncode == 1 and "is missing, so nothing is checked" in gone.stderr, gone.stderr


def test_the_hook_takes_the_role_by_mishmeret_role_and_two_names_that_differ_as_no_role(live):
    """notes/PLAN-GUARD-ONLY.md, item 5: the hook's text passes MISHMERET_ROLE beside CLAUDE_CODE_AGENT, and the hook
    reads them by config.session_role - a protected tag moved by its owner named only so is let through, by a builder so
    named refused, and with the two names differing refused as no role's, naming both."""
    env, B = live, live["B"]
    with open(os.path.join(B, ".git", "hooks", "reference-transaction"), encoding="utf-8") as fh:
        assert 'MISHMERET_ROLE="${MISHMERET_ROLE-}" CLAUDE_CODE_AGENT="${CLAUDE_CODE_AGENT-}"' in fh.read()
    back = _git(B, "rev-parse", "known-good")
    to = _git(B, "commit-tree", "main^{tree}", "-p", "main", "-m", "elsewhere")    # a commit of its own
    tag = f"git tag -f known-good {to}"
    rc, before, after, out = _run(env, None, "W", tag, {"MISHMERET_ROLE": "ex-builder"})
    assert rc and before == after and "refused by the ref hook" in out, out
    rc, before, after, out = _run(env, None, "W", tag, {"MISHMERET_ROLE": "ex-operator", "CLAUDE_CODE_AGENT": "ex-builder"})
    assert rc and before == after and "MISHMERET_ROLE (ex-operator) and CLAUDE_CODE_AGENT (ex-builder) differ" in out, out
    rc, before, after, out = _run(env, None, "B", tag, {"MISHMERET_ROLE": "ex-operator"})
    assert rc == 0 and after["known-good"] == to, out
    _run(env, None, "B", f"git tag -f known-good {back}", {"MISHMERET_ROLE": "ex-operator"})


def _pushed(env, ref):
    return subprocess.run(["git", "--git-dir", os.path.join(env["L"], "push.git"), "rev-parse", "-q", "--verify", ref],
                          capture_output=True, text=True).stdout.strip() or None


def _with_guard(env, **keys):
    """The scratch project's config with `keys` set in its guard table; returns the text to put back."""
    import json
    path = os.path.join(env["B"], ".claude", "mishmeret.json")
    text = open(path, encoding="utf-8").read()
    cfg = json.loads(text)
    cfg["guard"].update(keys)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh)
    return text


def _put_back(env, text):
    with open(os.path.join(env["B"], ".claude", "mishmeret.json"), "w", encoding="utf-8") as fh:
        fh.write(text)


def test_the_push_hook_lets_the_operators_push_through_and_refuses_each_other(live):
    """notes/PLAN-PUSH-HOOK.md: git's pre-push hook, written by the ref hook's install, judges every push of the guarded
    repository on a real scratch remote - the operator's creation, fast-forward, new tag and a deletion of a ref the
    remote lacks pass; a push by another role or no role, by a script or git's dashed program, from a worktree, is
    refused; so is the operator's deletion, moved tag, rewind (a force is invisible to the hook: ancestry judges it),
    and a push over a remote sha this clone lacks - each with the remote unmoved."""
    env, L, B = live, live["L"], live["B"]
    _git(L, "init", "-q", "--bare", "push.git")
    _git(B, "remote", "add", "pushto", os.path.join(L, "push.git"))
    assert os.access(os.path.join(B, ".git", "hooks", "pre-push"), os.X_OK)
    faults = []

    def expect(role, where, cmd, passes, words=""):
        heads = {r: _pushed(env, r) for r in ("refs/heads/main", "refs/heads/builder-x", "refs/tags/ptag")}
        rc, _, _, out = _run(env, role, where, cmd)
        if passes and rc:
            faults.append(f"refused, want let through: {role} {cmd}\n  {out.strip()[-300:]}")
        if not passes:
            after = {r: _pushed(env, r) for r in heads}
            if not rc or after != heads or "refused by the push hook" not in out or words not in out:
                faults.append(f"let through or moved, want refused ({words}): {role} {cmd} rc={rc}\n  "
                              f"{out.strip()[-300:]}")

    expect("ex-operator", "B", "git push -q pushto main", True)                           # a creation
    expect("ex-operator", "B", "git commit -q --allow-empty -m 'placeholder: p1' && git push -q pushto main", True)
    expect("ex-operator", "B", "git tag ptag main && git push -q pushto ptag", True)
    expect("ex-operator", "B", "git push -q pushto :refs/heads/nothing-there", True)     # deletes nothing
    expect("ex-operator", "B", "git push -q --dry-run pushto main", True)
    expect("ex-builder", "W", "git push -q pushto builder-x", False, "ex-builder may not push")
    expect(None, "W", "git push -q pushto builder-x", False, "a session with no role may not push")
    expect("ex-verifier", "V", "$PY -c \"import subprocess; subprocess.run(['git', 'push', '-q', 'pushto', "
                               "'HEAD:refs/heads/builder-x'], check=True)\"", False, "ex-verifier may not push")
    expect("ex-builder", "W", "\"$(git --exec-path)/git-push\" -q pushto builder-x", False, "ex-builder may not push")
    expect("ex-builder", "W", "git subtree push --prefix=tests pushto builder-x", False, "ex-builder may not push")
    expect("ex-builder", "W", "git push -q --dry-run pushto builder-x", False, "ex-builder may not push")
    expect("ex-operator", "B", "git push -q pushto --delete main", False, "deletes it")
    # a tag moved forward: ancestry would pass it, so the tag rule alone refuses it (the verifier's #1707 NOTE 2)
    assert not faults, "\n".join(faults)    # the tag on the remote first: the reset below reads it
    expect("ex-operator", "B", "git tag -f ptag $(git commit-tree -p ptag -m 'placeholder: on' 'ptag^{tree}') && "
                               "git push -q --force pushto ptag", False, "moves the tag")
    _git(B, "tag", "-f", "ptag", _pushed(env, "refs/tags/ptag"))
    expect("ex-operator", "B", "git tag -f ptag main~1 && git push -q --force pushto ptag", False, "moves the tag")
    expect("ex-operator", "B", "git push -q --force pushto main~1:main", False, "is not a fast-forward")
    expect("ex-operator", "B", "git push -q pushto +main~1:refs/heads/main", False, "is not a fast-forward")
    assert not faults, "\n".join(faults)
    # the remote moves past this clone: another clone, which runs no hook of ours, pushes main
    other = os.path.join(L, "push-other")
    _git(L, "clone", "-q", "-b", "main", os.path.join(L, "push.git"), other)
    _git(other, "commit", "-q", "--allow-empty", "-m", "placeholder: elsewhere", env=env)
    _git(other, "push", "-q", "origin", "main", env=env)
    expect("ex-operator", "B", "git commit -q --allow-empty -m 'placeholder: p2' && git push -q --force pushto main",
           False, "which this clone does not have")
    expect("ex-operator", "B", "git fetch -q pushto && git push -q --force pushto main", False, "is not a fast-forward")
    _git(B, "tag", "-f", "ptag", _pushed(env, "refs/tags/ptag"))
    assert not faults, "\n".join(faults)


@pytest.mark.parametrize("git", SETTINGS)
def test_the_push_hook_judges_by_none_of_the_commands_settings(live, git):
    """The full audit's 7m-7 (notes/PLAN-BLOCKING-TESTS.md): the ref hook's table of settings, each on a push by another
    role than the operator. The guard stops a typed push; one from a script meets this hook alone."""
    env, url = live, os.path.join(live["L"], "set.git")
    _stand_ins(env["L"])
    _git(env["L"], "init", "-q", "--bare", "set.git")
    rc, _, _, out = _run(env, "ex-builder", "W", f"{git} push -q {url} builder-x:refs/heads/main")
    assert rc and "refused by the push hook: ex-builder may not push" in out, out
    assert _git(env["L"], "--git-dir", url, "for-each-ref") == ""


def test_the_push_hook_refuses_a_retired_remote_by_name_and_url_and_runs_the_projects_own_check(live, tmp_path):
    """The operator's push to a `guard.retired_remotes` remote, by its name or by its URL as given, is refused; the
    project's own check (`guard.push_check`) runs after Mishmeret's with git's arguments and lines: missing, or
    exiting 1, it refuses with its words; exiting 0, the push goes."""
    env, L, B = live, live["L"], live["B"]
    if not os.path.isdir(os.path.join(L, "push.git")):
        _git(L, "init", "-q", "--bare", "push.git")
        _git(B, "remote", "add", "pushto", os.path.join(L, "push.git"))
    _git(L, "init", "-q", "--bare", "old.git")
    _git(B, "remote", "add", "old", os.path.join(L, "old.git"))
    saved = _with_guard(env, retired_remotes=["old"], push_check="check.sh")
    seen = tmp_path / "seen"
    try:
        for cmd in ("git push -q old main", f"git push -q {os.path.join(L, 'old.git')} main"):
            rc, _, _, out = _run(env, "ex-operator", "B", cmd)
            assert rc and "is a retired remote" in out, out
        rc, _, _, out = _run(env, "ex-operator", "B", "git push -q pushto main:refs/heads/c1")
        assert rc and "is missing or not executable" in out, out
        with open(os.path.join(B, "check.sh"), "w", encoding="utf-8") as fh:
            fh.write(f'#!/bin/sh\necho "$@" > {seen}\ncat >> {seen}\n[ -f {tmp_path}/yes ] && exit 0\n'
                     'echo "placeholder: not this one" >&2\nexit 1\n')
        os.chmod(os.path.join(B, "check.sh"), 0o755)
        rc, _, _, out = _run(env, "ex-operator", "B", "git push -q pushto main:refs/heads/c1")
        assert rc and "placeholder: not this one" in out and "check.sh (guard.push_check), refused the push" in out, out
        assert _pushed(env, "refs/heads/c1") is None
        (tmp_path / "yes").write_text("")
        rc, _, _, out = _run(env, "ex-operator", "B", "git push -q pushto main:refs/heads/c1")
        assert rc == 0 and _pushed(env, "refs/heads/c1"), out
        said = seen.read_text().splitlines()
        assert said[0] == f"pushto {os.path.join(L, 'push.git')}" and said[1].endswith(" refs/heads/c1 " + "0" * 40)
    finally:
        _put_back(env, saved)
        if os.path.exists(os.path.join(B, "check.sh")):
            os.remove(os.path.join(B, "check.sh"))


def test_the_push_hook_runs_the_projects_check_in_the_pushs_own_environment_its_words_to_the_person(live, tmp_path):
    """notes/PLAN-PUSH-CHECK-ENV.md (the architect's #1722, the reviewer's Board #145 A): Mishmeret's rules keep their
    clean room; the project's own check runs after them in the push's own environment - a variable set on the push's
    line, and its PATH and HOME - and its lines on stderr and stdout reach the push's output, on a pass and a refusal;
    its exit status is the hook's, with one line naming it."""
    env, L, B = live, live["L"], live["B"]
    if not os.path.isdir(os.path.join(L, "push.git")):
        _git(L, "init", "-q", "--bare", "push.git")
        _git(B, "remote", "add", "pushto", os.path.join(L, "push.git"))
    saved = _with_guard(env, push_check="check.sh")
    seen, home = tmp_path / "seen", tmp_path / "placeholder-home"
    home.mkdir()
    try:
        with open(os.path.join(B, "check.sh"), "w", encoding="utf-8") as fh:
            fh.write(f'#!/bin/sh\n{{ echo "word=${{PLACEHOLDER_PUSH_WORD-unset}}"; echo "path=$PATH"; '
                     f'echo "home=$HOME"; echo "args=$*"; cat; }} > {seen}\n'
                     '[ "$PLACEHOLDER_PUSH_WORD" = yes ] || { echo "placeholder: no word, refused" >&2; exit 3; }\n'
                     'echo "placeholder: let through on the word" >&2\necho "placeholder: on stdout too"\n')
        os.chmod(os.path.join(B, "check.sh"), 0o755)
        line = f"PATH=$PATH:/opt/placeholder HOME={home} git push pushto main:refs/heads/c9"
        rc, _, _, out = _run(env, "ex-operator", "B", "PLACEHOLDER_PUSH_WORD=no " + line)
        assert rc and _pushed(env, "refs/heads/c9") is None, out
        assert "placeholder: no word, refused" in out and "the project's own push check" in out \
            and "check.sh" in out, out
        rc, _, _, out = _run(env, "ex-operator", "B", "PLACEHOLDER_PUSH_WORD=yes " + line)
        said = seen.read_text().splitlines()
        assert rc == 0 and _pushed(env, "refs/heads/c9"), out
        assert said[0] == "word=yes" and said[1].endswith(":/opt/placeholder") and said[2] == f"home={home}", said
        assert said[3] == f"args=pushto {os.path.join(L, 'push.git')}", said
        assert said[4].endswith(" refs/heads/c9 " + "0" * 40), said
        assert "placeholder: let through on the word" in out and "placeholder: on stdout too" in out, out
    finally:
        _put_back(env, saved)
        if os.path.exists(os.path.join(B, "check.sh")):
            os.remove(os.path.join(B, "check.sh"))


def test_the_push_hook_and_the_ref_hook_import_no_function_from_the_commands_environment(live):
    """The verifier's MEDIUM 1 and LOW 3 on #1726: /bin/sh here is bash, which imports a function a command exports
    (`BASH_FUNC_<name>%%`); a function named `env`, `cat` or `printf` had stood in for the hooks' own commands and
    skipped Mishmeret's rules. Both texts run `#!/bin/sh -p`, which imports none: each push and ref move below is
    refused."""
    env, L, B = live, live["L"], live["B"]
    if not os.path.isdir(os.path.join(L, "push.git")):
        _git(L, "init", "-q", "--bare", "push.git")
        _git(B, "remote", "add", "pushto", os.path.join(L, "push.git"))
    fn = lambda name, body: f"env 'BASH_FUNC_{name}%%=() {{ {body}; }}' "
    _run(env, "ex-operator", "B", "git push -q pushto main:refs/heads/v2")
    assert _pushed(env, "refs/heads/v2"), "the operator's own push, to delete below"
    for role, where, cmd, ref in (
            ("ex-builder", "W", fn("env", "cat >/dev/null") + "git push -q pushto main:refs/heads/v1", "refs/heads/v1"),
            ("ex-operator", "B", fn("printf", ":") + "git push -q pushto :refs/heads/v2", "refs/heads/v2"),
            ("ex-operator", "B", fn("cat", ":") + "git push -q pushto :refs/heads/v2", "refs/heads/v2")):
        before = _pushed(env, ref)
        rc, _, _, out = _run(env, role, where, cmd)
        assert rc and _pushed(env, ref) == before and "refused by the push hook" in out, (cmd, out)
    new = _git(B, "commit-tree", "main^{tree}", "-m", "not main's, though main is at its root when this runs alone")
    rc, before, after, out = _run(env, "ex-builder", "W",
                                  fn("env", "cat >/dev/null") + f"git update-ref refs/heads/main {new}")
    assert rc and before == after and "refused by the ref hook" in out, out


def test_the_push_hooks_shell_refuses_with_its_shim_missing_and_the_install_writes_neither_over_anothers(live):
    """Fail closed: the pre-push hook's own text, with the shim it names gone, refuses every push. The install reads
    both hooks before writing either: a pre-push hook not its own refuses it, the reference-transaction hook left as
    it was (git runs one pre-push file: a project's own check goes in guard.push_check)."""
    env, B = live, live["B"]
    hook = os.path.join(B, ".git", "hooks", "pre-push")
    line = f"refs/heads/main {'1' * 40} refs/heads/main {'0' * 40}\n"
    shim = os.path.join(B, ".claude", "hooks", "ref_hook.py")
    os.rename(shim, shim + ".away")
    try:
        gone = subprocess.run([hook, "pushto", "/nowhere"], input=line, cwd=B, capture_output=True, text=True,
                              env=dict(env, CLAUDE_CODE_AGENT="ex-operator"))
    finally:
        os.rename(shim + ".away", shim)
    assert gone.returncode == 1 and "refused by the push hook" in gone.stderr and "is missing" in gone.stderr
    ref = os.path.join(B, ".git", "hooks", "reference-transaction")
    mine, ours = open(hook, encoding="utf-8").read(), open(ref, encoding="utf-8").read()
    try:
        with open(hook, "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\nexit 0\n")
        with open(ref, "w", encoding="utf-8") as fh:
            fh.write(ours + "# placeholder: as it was\n")
        run = subprocess.run([sys.executable, shim, "--install"], cwd=B, capture_output=True, text=True, env=env)
        assert run.returncode == 1 and "pre-push exists and is not this hook" in run.stderr, run.stderr
        assert open(ref, encoding="utf-8").read() == ours + "# placeholder: as it was\n"
        assert open(hook, encoding="utf-8").read() == "#!/bin/sh\nexit 0\n"
    finally:
        with open(hook, "w", encoding="utf-8") as fh:
            fh.write(mine)
        with open(ref, "w", encoding="utf-8") as fh:
            fh.write(ours)


def test_the_way_out_a_refusal_names_works_from_any_pane_or_terminal(live):
    """The verifier's LOW 1 on #1675 (ref_hook.py:112 at c9bd423): a `!` line carried its pane's role in one pane and
    none in another (2026-12-21), so a no-role refusal's way out, once "run it in <owner>'s pane, as `! git ...`", is
    a form that works in either: the words each hook names, run as given - from no role, and from another role's
    pane, whose CLAUDE_CODE_AGENT the form overrides - moves the ref, and pushes."""
    import re
    env, L, B = live, live["L"], live["B"]
    if not os.path.isdir(os.path.join(L, "push.git")):
        _git(L, "init", "-q", "--bare", "push.git")
        _git(B, "remote", "add", "pushto", os.path.join(L, "push.git"))
    def form(out):
        named = re.search(r"`! ((?:\w+=\S+ )+)git ", out)
        assert named, f"no way out as the owner named: {out}"
        return named.group(1)
    back = _git(B, "rev-parse", "known-good")
    to = _git(B, "commit-tree", "main^{tree}", "-m", "another", env=env)     # run alone, main has one commit (#2801)
    rc, before, after, out = _run(env, None, "W", f"git tag -f known-good {to}")
    assert rc and before == after and "refused by the ref hook" in out, out
    for pane in (None, "ex-builder"):
        rc, _, after, said = _run(env, pane, "W", f"{form(out)} git tag -f known-good {to}")
        assert rc == 0 and after["known-good"] == to, said
        _run(env, "ex-operator", "B", f"git tag -f known-good {back}")
    rc, _, _, out = _run(env, "ex-builder", "W", "git push -q pushto builder-x:refs/heads/way-out")
    assert rc and "refused by the push hook" in out and _pushed(env, "refs/heads/way-out") is None, out
    rc, _, _, said = _run(env, "ex-builder", "W", f"{form(out)} git push -q pushto builder-x:refs/heads/way-out")
    assert rc == 0 and _pushed(env, "refs/heads/way-out"), said


def test_a_repository_git_cannot_name_is_refused(tmp_path):
    """girsa-architect's answer, Q3: the hook fails closed - a repository it cannot resolve (a stand-in git named none)
    refuses the transaction."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("ref_hook", os.path.join(PKG, "ref_hook.py"))
    rh = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rh)
    why = rh.refusal("ex-operator", [("0" * 40, "1" * 40, "refs/heads/main")], str(tmp_path))
    assert why and "could not name the repository" in why
