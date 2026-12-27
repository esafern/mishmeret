"""`uv run PROGRAM` is PROGRAM to every rule of the guard (notes/PLAN-UV-SUPPORT.md; Board #19 A). Placeholder paths; uv
itself is never run: its options are those that `uv help run` of 0.13.13 lists."""
import importlib.util
import os
import subprocess
import sys

from conftest import PKG

# uv 0.13.13, `uv help run`: 49 names that take a value, 47 that take none
TAKE_ONE = """--allow-insecure-host --cache-dir --color --config-file --config-setting --config-settings-package
--default-index --directory --env-file --exclude-newer --exclude-newer-package --extra --extra-index-url --find-links
--fork-strategy --group --index --index-strategy --index-url --keyring-provider --link-mode --no-binary-package
--no-build-isolation-package --no-build-package --no-editable-package --no-extra --no-group --no-sources-package
--only-group --package --prerelease --prerelease-package --project --python --python-platform --refresh-package
--reinstall-package --resolution --upgrade-group --upgrade-package --with --with-editable --with-requirements
-C -P -f -i -p -w""".split()
TAKE_NONE = """--active --all-extras --all-groups --all-packages --compile-bytecode --exact --frozen --gui-script --help
--isolated --locked --managed-python --module --no-binary --no-build --no-build-isolation --no-cache --no-config
--no-default-groups --no-dev --no-editable --no-env-file --no-index --no-managed-python --no-progress --no-project
--no-python-downloads --no-require-build-hashes --no-sources --no-sync --offline --only-dev --quiet --refresh
--reinstall --require-build-hashes --script --system-certs --upgrade --verbose -U -h -m -n -q -s -v""".split()


def _guard():
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    return rg


RG = _guard()


def judged(command, cwd="/work/book-builder"):
    """The refusal of a builder's command by git's rules, where /work/book is the main tree."""
    return RG.refusal("ex-builder", command, cwd, main_tree=lambda p: os.path.normpath(p) == "/work/book",
                      read=lambda p: None) or ""


def test_a_command_behind_uv_run_is_judged_as_it_is_bare():
    """Behind uv, its options before `run` and after it, a wrapper on either side, uv by a path or quoted."""
    for uv in ("uv run", "uv run --no-sync", "uv run --", "uv --color never run", "uv run -p 3.12 -w rich --",
               "uv run --with=x", "nohup uv run timeout 60 uv run", '"uv" run', "\\uv run", "/opt/homebrew/bin/uv run",
               "uv run >/dev/null", "X=1 uv run", "uv run nohup", "uv run $X", "uv 'run'", 'uv "run"', "uv r\\un"):
        assert "operator's" in judged(f"{uv} git push origin b"), uv
        assert "main tree" in judged(f"{uv} git commit -m x", "/work/book"), uv
        assert RG.tmux_refusal(f"{uv} tmux kill-server", "/work/elsewhere", lambda p: None), uv
    assert judged("uv run bash -c 'git push origin main'")
    assert judged("uv run python3 .claude/check.py -- git push origin b")
    # what is no program of uv's: another program's words, uv's other commands, a read
    for fine in ("uv run echo git push origin b", "uv run --frozen echo git push origin b",
                 "uv run --python=3.12 echo git push", "uv run --no-sync grep -rn git tools", "uv run git status",
                 "echo uv run git push origin b", "uv 'run' echo git push origin b", "uv sync", "uv pip list", "uv run --help"):
        assert not judged(fine), fine
    assert not RG.tmux_refusal("uv run --locked rich tmux kill-server", "/work/elsewhere", lambda p: None)


def test_a_check_behind_uv_run_is_that_check():
    piped = lambda c: RG.piped_check_refusal(c, "/work/elsewhere", read=lambda p: None)
    status = lambda c: RG.check_status_refusal(c, "/work/elsewhere", read=lambda p: None)
    for uv in ("uv run", "uv run --no-sync", "uv run --only-group dev", "nohup uv run", "uv run nohup",
               "uv run -w pytest", "uv run --with=x", "uv run --a-later-option", "uv run --a-later-option x"):
        for check in ("pytest -q", "-m pytest -q", "python -m pytest -q"):
            assert piped(f"{uv} {check} | tail -1"), (uv, check)
            assert status(f"{uv} {check}; git commit -m x"), (uv, check)
    for fine in ("uv run pytest -q > o 2>&1; echo rc=$?", "uv pip list | head", "uv run --help | head -40",
                 "uv run --with pytest ruff check . | head", "uv sync --dry-run | tail"):
        assert not piped(fine), fine


def test_uvs_options_are_read_by_name_and_a_later_ones_both_ways(tmp_path, monkeypatch):
    """Each option that takes a value takes the next word, one that takes none leaves it, and one in neither list is
    refused if either reading is: before git, and before a script that `guard.scripts` lists (a repository's own)."""
    assert (len(TAKE_ONE), len(TAKE_NONE)) == (49, 47)
    repo = os.path.realpath(tmp_path)
    os.makedirs(f"{repo}/tools")
    for f in ("x.py", "y.py"):
        open(f"{repo}/tools/{f}", "w").close()
    subprocess.run(["git", "-C", repo, "init", "-q"], check=True)
    monkeypatch.setattr(RG, "HOOK_REPO", repo)
    script = lambda c, cwd=repo: RG.script_refusal(c, cwd, "ex-builder", {"tools/x.py": ["ex-operator"]})
    for o in TAKE_ONE:
        for uv in (f"uv run {o} v", f"uv {o} v run"):
            assert judged(f"{uv} git push origin b") and script(f"{uv} tools/x.py env"), uv
        assert not judged(f"uv run {o} git echo push"), o
        assert not judged(f"uv run {o} v echo git push origin b"), o
        assert not script(f"uv run {o} tools/x.py tools/y.py"), o
    for o in TAKE_NONE:
        if o not in ("-m", "--module"):
            assert judged(f"uv run {o} git push origin b") and script(f"uv run {o} tools/x.py env"), o
            assert not judged(f"uv run {o} echo git push origin b"), o
            assert not script(f"uv run {o} tools/y.py tools/x.py"), o
        else:
            assert script(f"uv run {o} tools.x env") and script(f"uv run --no-sync {o} tools.x git"), o
    for uv in ("uv run --a-later-option", "uv run --a-later-option v", "uv run --a-later-option --another v",
               "uv --a-later-option run", "uv --a-later-option v run"):
        assert judged(f"{uv} git push origin b") and judged(f"{uv} nohup git push origin b"), uv
        assert script(f"{uv} tools/x.py read"), uv
    assert script("uv run x.py", f"{repo}/tools"), "a bare name behind uv is a file"
    for run in ("tools/x.py", "-m tools.x", "python -m tools.x"):
        assert script(f"uv --directory {repo} run {run}", "/") and not script(f"uv run {run}", "/"), run
    assert not judged("uv run --a-later-option=git echo push")


def test_uv_goes_to_its_directory_before_it_runs():
    """As `env -C D` and `sudo -D D`: the command is judged in D. `--project D` does not move it."""
    main, ours = "/work/book", "/work/book-builder"
    for uv in ("uv --directory {} run", "uv --directory={} run", "uv run --directory {}", "nohup uv --directory {} run",
               "uv run --directory {} --a-later-option", "uv run --directory {} --a-later-option v",
               'uv --directory "{}" run', "UV_WORKING_DIR={} uv run", "env UV_WORKING_DIR={} uv run",
               "uv run --directory {} nohup"):
        for git in ("git reset --hard", "git clean -fd"):
            assert judged(f"{uv.format(main)} {git}"), (uv, git)
            assert not judged(f"{uv.format(ours)} {git}"), (uv, git)
        assert not judged(f"{uv.format(main)} git status"), uv
    assert not judged(f"uv --project {main} run git reset --hard")
    assert not judged(f"UV_WORKING_DIR={main} uv --directory {ours} run git reset --hard"), "the option wins"
    twice = "uv --directory {} run --directory ../book git reset --hard"        # the last alone, from where uv starts
    assert judged(twice.format("/work/book-builder/a"))
    assert not judged(twice.format("/work/book-builder/a"), "/elsewhere/b")


def test_uv_repeated_is_judged_at_once():
    """One parse per repeat, in a child with a limit: with an unknown option's value read as any word, the time doubled
    with each repeat of a wrapper or an assignment (mishmeret-verifier's #2820)."""
    script = ("import sys; sys.path.insert(0, sys.argv[1]); import role_guard as rg\n"
              "for rep in ('nohup ', 'X=1 ', 'v ', '', 'env -i ', 'timeout 5 ', '--x=1 --with a '):\n"
              "    text = ('uv run --new ' + rep) * 40\n"
              "    assert rg.tmux_refusal(text + 'tmux kill-server', '/work/elsewhere', lambda p: None), rep\n"
              "    assert rg.refusal('ex-builder', text + 'foo', '/work/book-builder',\n"
              "                      main_tree=lambda p: False, read=lambda p: None) is None, rep\n"
              "    rg.piped_check_refusal(text + 'foo | tail', '/work/elsewhere', read=lambda p: None)\n")
    out = subprocess.run([sys.executable, "-c", script, PKG], capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr[-2000:]
