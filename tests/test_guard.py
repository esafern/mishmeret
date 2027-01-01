"""The guard, the time check at a commit, and the landing (mishmeret/role_guard.py, time_precommit.py, land.py),
with their tests, moved from Girsa at 6fdfe821 (design-study/STEP-MISHMERET-MOVE-PLAN.md there, step 4): each on
placeholder input against the placeholder project (conftest.py) - its roles `ex-*`, its tmux session `ex`, its ledger
`rulings.jsonl`. The halves of these tests that read Girsa's own files stayed there."""
import json
import os
import re
import sys

import pytest

from conftest import PKG, REPO, project_config  # noqa: F401  (REPO: the placeholder project's root)


def _land():
    import land
    return land


def test_what_the_server_loads_is_found_in_every_code_folder(tmp_path):
    """land.server_loads looks for an import in every folder the project names (Girsa's pipeline/, citations/ and tools/; here app/, lib/ and tools/) (2026-10-27: the server's lazy import
    of citations/adjudicate_against_verse.py went unseen, and 959e1e23's landing said "none of it changed"): an import
    inside a function, and onwards from the module it finds; a name in two folders counts both; a module nothing
    imports, and a standard-library import, are not counted. Placeholder repository."""
    land = _land()
    for folder, name, text in (
            ("app", "server.py", "import json\nimport kept\n\ndef notes():\n    from refs import parse\n"),
            ("app", "kept.py", "import os\n"),
            ("app", "unread.py", ""),
            ("lib", "refs.py", "import shared\n"),
            ("lib", "shared.py", ""),
            ("tools", "shared.py", ""),
            ("tools", "json.py", "")):          # a tool's file named as a library would be: counted - a restart too many
        (tmp_path / folder).mkdir(exist_ok=True)
        (tmp_path / folder / name).write_text(text, encoding="utf-8")
    assert land.server_loads(str(tmp_path)) == {
        "app/server.py", "app/kept.py", "lib/refs.py", "lib/shared.py", "tools/shared.py",
        "tools/json.py"}


def test_the_role_guard_fails_closed_on_its_own_fault(tmp_path):
    """girsa-architect's Mishmeret audit (item 118, 1; the reviewer, 2026-10-30: "start your work for mish"): a fault
    inside one of the guard's rules left Python with exit 1, which Claude Code reads as a non-blocking error, so the
    command ran - constructed as a push whose tool_input is a string. Run as the hook runs, on stdin: such an event is
    refused (exit 2) with the fault named; a well-formed harmless one still passes."""
    import subprocess
    guard = os.path.join(PKG, "role_guard.py")
    run = lambda event: subprocess.run([sys.executable, guard], input=json.dumps(event), capture_output=True, text=True)
    bad = run({"tool_name": "Bash", "tool_input": "git push origin main", "cwd": str(tmp_path)})
    assert bad.returncode == 2, (bad.returncode, bad.stderr)
    assert "the guard itself failed (AttributeError" in bad.stderr and "nothing runs" in bad.stderr, bad.stderr
    good = run({"tool_name": "Bash", "tool_input": {"command": "ls"}, "cwd": str(tmp_path)})
    assert good.returncode == 0, (good.returncode, good.stderr)


def test_the_role_guard_keeps_push_and_main_tree_commits_to_the_operator():
    """The reviewer, 2026-10-01: "i want each role to have tools explicitly set so we can prevent certain activities",
    then "yes go on your tool and role recomm." A tool list cannot stop one Bash command, so each role's file names
    `.claude/hooks/role_guard.py`: no `git push` but the operator's, and never --all, --mirror, --force or old-origin;
    no commit in the main tree but the operator's - also inside a script the command runs, with the variables the
    same command sets. Placeholder paths; the main tree is a fake predicate."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    main = lambda p: os.path.normpath(p).startswith("/work/book") and "/work/book-" not in os.path.normpath(p)
    scripts = {"/work/book/scratch/c.sh": "cd /work/book || exit 1\ngit add -- a\ngit commit -q -m x\n",
               "/work/book-builder/c.sh": "git commit -q -m x\n"}
    read = scripts.get
    no = lambda role, cmd, cwd="/work/book": rg.refusal(role, cmd, cwd, main_tree=main, read=read)
    # pushing: the operator's, by name, never --all/--mirror/--force/old-origin
    assert no("ex-operator", "git push origin some-branch") is None
    assert "operator's" in no("ex-builder", "git push origin some-branch")
    assert "operator's" in no("ex-verifier", "cd /work/book && git -C /work/book push")
    for bad in ("git push --all origin", "git push --force origin b", "git push -f origin b", "git push retired b",
                "git push --mirror origin"):
        assert "never pushes" in no("ex-operator", bad), bad
    # M07 item 4 (PLAN-PUSH-FORMS.md): never a force or a delete in any form - a `+` or `:` refspec, a short cluster
    # holding f or d, a long option by its unique prefix (git takes one as the option), a quoted word (the shell takes
    # the quotes off), and a comment after the push read as words (refused: the safe side)
    for bad in ("origin +main", "origin +HEAD:main", "-uf origin main", "-fu origin b", "-df origin b", "origin :main",
                "--delete origin main", "-d origin main", "-ud origin b", "--prune origin", "--force-with-lease origin b",
                "--force-if-includes origin b", "--branches origin", 'origin "+main"', "origin ':main'", '"-f" origin b',
                '"--force" origin b', 'origin +"main"', "origin '+'main", '"retired" b', "--mirr origin", "--mi origin",
                "--al origin", "--bra origin", "--b origin", "--de origin b", "--del origin b", "--delet origin b",
                "--pru origin", "--prun origin", "--forc origin b", "--fo origin b", "--force-with-lease=main origin main",
                "origin b # --force later"):
        why = no("ex-operator", "git push " + bad)
        assert why and "never pushes" in why, bad
    assert "`! git push origin --delete <branch>` in the operator's pane" in no("ex-operator", "git push -d origin b")
    for fine in ("origin some-branch", "-u origin some-branch", "origin HEAD:refs/heads/b", "-o ci.skip origin b",
                 "-ofix origin b", "-uofix origin b", "--follow-tags origin b", "--fol origin b", "-v -n origin b",
                 "origin b:b", "--set-upstream origin b", "origin 158993f5e2:refs/heads/main",
                 "origin 158993f:refs/heads/some-branch", "--dry-run origin b", "--porcelain origin b",
                 "--progress origin b", "--push-option=x origin b", "--atomic origin b", "--tags origin",
                 "--no-verify origin b", "--recurse-submodules=check origin b", "--repo=origin b", "-- origin b",
                 "--quiet origin b", "--verbose origin b", "origin refs/tags/v1", 'origin "unclosed b'):
        assert no("ex-operator", "git push " + fine) is None, fine
    # committing: anywhere for the operator; in a worktree for the others; never in the main tree for them
    assert no("ex-operator", "git commit -m x") is None
    assert "main tree" in no("ex-ui-steward", "git commit -m x")
    assert no("ex-ui-steward", "git commit -m x", cwd="/work/book-steward") is None
    assert "main tree" in no("ex-builder", "git -C /work/book commit -m x", cwd="/work/book-builder")
    assert "main tree" in no("ex-builder", "cd /work/book && git commit -m x", cwd="/work/book-builder")
    assert no("ex-builder", "git merge --ff-only builder", cwd="/work/book") is None    # landing is not a commit
    # inside a script the command runs, its path from a variable the same command sets
    assert "in the script" in no("ex-architect", "S=/work/book/scratch; bash $S/c.sh", cwd="/tmp")
    assert no("ex-builder", "bash c.sh", cwd="/work/book-builder") is None
    assert no("ex-operator", "bash /work/book/scratch/c.sh") is None
    # what is not a commit or a push is not refused
    for fine in ("git status", "git commit-tree HEAD^{tree} -m x", "git log --grep commit", "echo push",
                 'grep -n "git commit" START_HERE.md', "echo 'then git push it'"):     # the words, not a command
        assert no("ex-builder", fine) is None, fine
    for refused in ("echo hi; git commit -m x", "true && git commit -m x", "X=1 git commit -m x",
                    "(git commit -m x)", "command git push origin b"):
        assert no("ex-builder", refused), refused
    # a heredoc's body and a quoted string are words (girsa-verifier's probe): a worktree commit whose message talks
    # of pushing runs, and so does an echo of the rule
    msg = "git commit -q -F - <<'MSG'\nnever git push --all; and git commit in the main tree is the operator's\nMSG\n"
    assert no("ex-builder", msg, cwd="/work/book-builder") is None
    assert no("ex-builder", 'echo "never git commit in the main tree"') is None
    # every other way to change the main tree is refused too; landing by fast-forward, and reading, are not
    for change in ("git update-ref refs/heads/b HEAD", "git merge --no-ff builder", "git cherry-pick abc",
                   "git revert abc", "git reset --hard HEAD~1", "git stash", "git checkout -- part1.json",
                   "git add -- part1.json", "git pull"):
        assert "change the main tree" in no("ex-verifier", change), change
        assert no("ex-operator", change) is None, change
        assert no("ex-verifier", change, cwd="/work/book-verifier") is None, change
    # git behind a prefix, by a path, or inside `bash -c` (girsa-verifier's probe of the second version)
    for hidden in ("env git -C /work/book commit -m x", "time git commit -m x", "/usr/bin/git commit -m x",
                   "sudo -u me git commit -m x", 'bash -c "git -C /work/book commit -m x"',
                   "git commit-tree t -m x | xargs git -C /work/book update-ref refs/heads/b",
                   "nice -n 5 git push origin b", "xargs -I{} git push origin {}"):
        assert no("ex-builder", hidden), hidden
    assert no("ex-builder", 'bash -c "git status"') is None
    for fine in ("git -C /work/book merge --ff-only verifier", "git stash list", "git apply --check p.patch",
                 "git worktree add ../book-builder -b builder-step5", "git diff --stat", "git fetch origin"):
        assert no("ex-verifier", fine) is None, fine
    # A SESSION WITH NO ROLE is refused what every role but the operator is (the reviewer, 2026-10-04, "do a and b to
    # prevent future misuse": an external session checked its branch out in the main clone): the hook takes the
    # session's agent_type, else NO_ROLE; a probe's ROLE argument wins. Refused in the main tree, with the hint that
    # names the two ways out; free in a worktree or a copy; reading is never refused.
    assert rg.role_of({"agent_type": "ex-builder"}, ["hook"]) == "ex-builder"
    assert rg.role_of({}, ["hook"]) == rg.NO_ROLE and rg.role_of({"agent_type": ""}, ["hook"]) == rg.NO_ROLE
    assert rg.role_of({"agent_type": "ex-builder"}, ["hook", "ex-verifier"]) == "ex-verifier"
    # A SUBAGENT IS NO ROLE (M07 item 2): its hook input, as measured on Claude Code 2.1.322 - its own type and an
    # agent_id - whatever its type and whether or not its session has a role
    for sub in ({"agent_type": "ex-operator", "agent_id": "a1"}, {"agent_type": "general-purpose", "agent_id": "a2"},
                {"agent_id": "a3"}):
        role = rg.role_of(sub, ["hook"])
        assert role not in ("ex-operator", "ex-builder", rg.NO_ROLE), role
        for cmd, cwd in (("git push origin main", "/work/book"), ("git commit -m x", "/work/book"),
                         ("git commit -m x", "/work/book-builder"),
                         ("python3 tools/land.py commit ex-operator code -F m a.py", "/work/book")):
            assert rg.refusal(role, cmd, cwd, main_tree=main, read=read, project_tree=lambda p: True), (sub, cmd, cwd)
    assert rg.role_of({"agent_type": "ex-operator"}, ["hook"]) == "ex-operator"     # the operator's own session
    for refused in ("git commit -m x", "git checkout -b feature/x", "git switch other", "git push origin b"):
        why = no(rg.NO_ROLE, refused)
        assert why and "without a role" in why and "worktree" in why, refused
    assert no(rg.NO_ROLE, "git commit -m x", cwd="/work/book-builder") is None
    for fine in ("git status", "git log --oneline -3", "git diff", "git worktree add ../book-x -b feature/x"):
        assert no(rg.NO_ROLE, fine) is None, fine
    assert no("ex-operator", "git checkout hashorashim-nli-rebuild-and-review") is None


def test_a_wrapper_before_a_command_never_hides_it():
    """mishmeret-operator's message #67 (the reviewer: "Next, before #29"; notes/PLAN-GUARD-WRAPPERS.md): `timeout 60 git
    push` and `nohup git push ... &` had passed every rule for a builder - a program that runs the rest of its line as a
    command was read only when it was env, time, command, exec, nice, sudo or xargs. Every wrapper, with its options,
    bare or by a path, before git, tmux, pkill and a piped check. Placeholder paths."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    main = lambda p: os.path.normpath(p).startswith("/work/book") and "/work/book-" not in os.path.normpath(p)
    no = lambda cmd, cwd="/work/book": rg.refusal("ex-builder", cmd, cwd, main_tree=main, read=lambda p: None)
    wrappers = ("timeout 60", "timeout -s KILL 60", "timeout --foreground 60", "timeout -k 5 60", "timeout 60s",
                "gtimeout 1m", "/usr/bin/timeout 60", "nohup", "/usr/bin/nohup", "stdbuf -oL", "stdbuf -o0 -e0",
                "caffeinate", "caffeinate -i", "ionice -c3", "taskpolicy -b", "setsid", "flock /tmp/x",
                "script -q /dev/null", "arch -arm64", "unbuffer", "chronic", "doas", "watch -n 60", "chrt -i 0",
                "time -p", "/usr/bin/time -l", "nice -n 5 nohup", "sudo timeout 60", "env timeout 60",
                "timeout 60 env", "command nohup", "x=1 timeout 60")
    for w in wrappers:
        assert "operator's" in (no(f"{w} git push origin b", "/work/book-builder") or ""), w
        assert "main tree" in (no(f"{w} git commit -m x") or ""), w
        assert rg.tmux_refusal(f"{w} tmux kill-server", "/work/elsewhere", lambda p: None), w
        assert rg.tmux_refusal(f"{w} pkill tmux", "/work/elsewhere", lambda p: None), w
    assert "operator's" in no("nohup git push origin main > /dev/null 2>&1 &", "/work/book-builder")
    for w in ("timeout 600", "timeout -k 5 600", "nohup", "stdbuf -oL", "caffeinate -i", "/usr/bin/time -p",
              "nice -n 5", "setsid", "chrt -i 0"):
        why = rg.piped_check_refusal(f"{w} pytest -q | tail -1", "/work/elsewhere", read=lambda p: None)
        assert why and "reads as a pass" in why, w
    # what the wrapper runs is still judged as itself: reading git, and words that only name git, run
    for fine in ("timeout 60 git fetch origin", "nohup git status", "timeout 20 git ls-remote origin",
                 "timeout 60 echo git push", "nohup sleep 5 &", "/usr/bin/time -p git reset -q"):
        assert no(fine, "/work/book-builder") is None, fine
    assert rg.piped_check_refusal("timeout 600 pytest -q > o 2>&1; echo rc=$?; tail o", "/work/elsewhere",
                                  read=lambda p: None) is None
    # mishmeret-verifier's V55 (the round): a duration that is no number (LOW 1); `time -p` and `command -p` before a
    # piped check (LOW 2), `command -v` still a lookup
    for d in ("$T", '"$T"', "${T:-600}", "inf"):
        assert "operator's" in (no(f"timeout {d} git push origin main", "/work/book-builder") or ""), d
        assert rg.piped_check_refusal(f"timeout {d} pytest -q | tail -1", "/work/elsewhere", read=lambda p: None), d
    for lead in ("time -p", "command -p"):
        assert rg.piped_check_refusal(f"{lead} python3 -m pytest -q | tail -1", "/work/elsewhere", read=lambda p: None)
    assert rg.piped_check_refusal("command -v pytest | head -1", "/work/elsewhere", read=lambda p: None) is None
    # MEDIUM 1: one parse per repeat - a wrapper repeated 40 times is judged at once (it doubled with each repeat: 20 s
    # at 22, past the hook's 15 s), and the rule after it still refuses
    for rep in ("stdbuf -oL ", "env -i A=1 ", "timeout -s KILL 60 ", "nice -n 5 "):
        assert no(rep * 3 + "git status", "/work/book-builder") is None, rep
        assert rg.tmux_refusal(rep * 3 + "tmux kill-server", "/work/elsewhere", lambda p: None), rep
    # in a child process with a limit: a parse that doubles per repeat would run for hours at 40
    script = ("import sys; sys.path.insert(0, sys.argv[1]); import role_guard as rg\n"
              "for rep in ('stdbuf -oL ', 'env -i A=1 ', 'timeout -s KILL 60 ', 'nice -n 5 '):\n"
              "    assert rg.tmux_refusal(rep * 40 + 'tmux kill-server', '/work/elsewhere', lambda p: None), rep\n"
              "    assert rg.refusal('ex-builder', rep * 40 + 'git status', '/work/book-builder',\n"
              "                      main_tree=lambda p: False, read=lambda p: None) is None, rep\n")
    import subprocess
    out = subprocess.run([sys.executable, "-c", script, PKG], capture_output=True, text=True, timeout=10)
    assert out.returncode == 0, out.stderr[-2000:]


def test_the_role_guard_sees_git_after_a_keyword_behind_its_options_and_quoted():
    """M07 item 1 (notes/PLAN-GUARD-KEYWORDS.md): git after a shell keyword, behind git's own options, or written
    quoted, had gone through; so had the main tree reached by --git-dir / --work-tree / GIT_DIR= from a worktree, a
    shell or a prefix word written quoted, and a quoted land.py path. A cd after a keyword is where git MAY run, never
    where the next command does (girsa-verifier's MEDIUM 1 on 2324302). Placeholder paths; the main tree is a fake
    predicate."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    main = lambda p: (os.path.normpath(p) + "/").startswith("/work/book/") and "/work/book/.git" not in p
    scripts = {"/work/book/scratch/c.sh": "git commit -q -m x\n", "/work/book/x.sh": "git commit -q -m x\n",
               "/work/book/k.sh": "tmux kill-server\n"}
    no = lambda cmd, cwd="/work/book": rg.refusal("ex-builder", cmd, cwd, main_tree=main, read=scripts.get)
    p = "git push origin main"
    for bad in (f"if true; then {p}; fi", f"for i in 1; do {p}; done", f"{{ {p}; }}", f"! {p}", f"if {p}; then :; fi",
                f"while {p}; do :; done", f"until {p}; do :; done", f"if false; then :; else {p}; fi",
                f"if false; then :; elif {p}; then :; fi", f"then ! {p}",
                f"git --no-pager {p[4:]}", f"git -p {p[4:]}", f"git -P {p[4:]}", f"git --paginate {p[4:]}",
                f"git --git-dir=.git {p[4:]}", f"git --git-dir .git {p[4:]}", f"git --work-tree=. {p[4:]}",
                f"git --no-optional-locks {p[4:]}", f"git --literal-pathspecs {p[4:]}", f"git -C . --no-pager {p[4:]}",
                f"\\{p}", f'"git" {p[4:]}', f"'git' {p[4:]}", f"then \\git --no-pager {p[4:]}",
                f"/usr/bin/git --no-pager {p[4:]}", f"env git --no-pager {p[4:]}", f"git -c core.pager=cat {p[4:]}",
                f"git --namespace x {p[4:]}", f"git --config-env x=Y {p[4:]}"):
        why = no(bad)
        assert why and "operator's" in why, bad
    for fine in ("echo then git push", 'echo "git" push', "grep -n 'git' push.txt", "echo \\git push", "git --no-pager log",
                 "if true; then git status; fi", "ls {a,b}", "echo '\"git\" push'", 'x="git push"', "git --git-dir=.git log",
                 "! git diff --quiet", "echo 'then git push origin main'", "git --no-pager diff | cat", 'echo "a" git push',
                 'echo "bash" -c x', "cat <<'EOF'\n\"bash\" -c 'git commit -m x'\nEOF", 'echo "env" "sudo" "git"',
                 "git --attr-source HEAD status", "cd /work/book-builder; git reset --hard",
                 "echo '\n\"git\" push origin main\n'", "cat <<'EOF'\n\"git\" push origin main\nEOF"):
        assert no(fine) is None, fine
    # the main tree from a worktree: by either tree git uses (girsa-architect on 46b378b), or a cd in a branch
    for bad in ("git --git-dir=/work/book/.git --work-tree=. commit -m x", "GIT_DIR=/work/book/.git git commit -m x",
                "GIT_DIR=/work/book/.git GIT_WORK_TREE=/work/book git reset --hard",
                "git --git-dir=/work/book/.git reset --hard", "git --git-dir /work/book/.git --work-tree /work/book commit -m x",
                "git --git-dir=/work/book/.git --work-tree=/work/book reset --hard",
                "git --work-tree=/work/book --git-dir=/work/book/.git checkout -- a", "git -C /work/book reset --hard",
                "git --work-tree=/work/book checkout -- a", "GIT_WORK_TREE=/work/book git checkout -- a",
                "if true; then cd /work/book; fi; git reset --hard", "\\cd /work/book && git reset --hard",
                "cd /work/book-builder; if true; then cd /work/book; fi; git commit -m x",
                "cd /work/book; ls; git reset --hard", "cd /work/book; true && git reset --hard",
                "cd /work && git -C book reset -q --hard", "cd /work/book && git -C . reset -q --hard",
                "if true; then cd /work; fi; git -C book reset --hard",
                # every cd from where the one before it left (girsa-verifier's MEDIUM 2 on 828abdc)
                "cd /work && cd book && git reset -q --hard", "cd /work; cd book; git reset -q --hard",
                "cd /work && if true; then cd book; fi; git reset -q --hard", "cd /work && cd book && bash x.sh",
                # a cd's path quoted, after its options, or by pushd (found sweeping the round's siblings)
                'cd "/work/book" && git reset -q --hard', "cd '/work/book'; git reset -q --hard",
                "cd -P /work/book && git reset -q --hard", "cd -- /work/book && git reset -q --hard",
                "pushd /work/book && git reset -q --hard", "if true; then cd -P '/work/book'; fi; git reset -q --hard",
                'X=/work/book; cd "$X" && git reset -q --hard'):
        assert no(bad, "/work/book-builder"), bad
    for fine in ("git --git-dir=.git log", "git reset --hard", "GIT_DIR=.git git reset --hard",
                 "git --work-tree=. reset --hard", "if false; then cd /work/book; fi; git status",
                 "if true; then cd /work/book-builder; git reset --hard; fi", "cd /work && git -C book-builder reset --hard",
                 "cd /work/book && git -C /work/book-builder reset --hard", "cd /work && cd book-builder && git reset --hard",
                 "cd /work/book && cd /work/book-builder && git reset --hard",
                 'cd "/work/book-builder" && git reset --hard', "cd -P /work/book-builder && git reset --hard"):
        assert no(fine, "/work/book-builder") is None, fine
    # from the main tree: a cd in a branch that may not run does not move the git after it out of the main tree
    for bad in ("if false; then cd /work/book-builder; fi; git reset --hard",
                "until true; do cd /work/book-builder; done; git checkout -- a",
                "while false; do cd /work/book-builder; done; git commit -m x", "git --attr-source HEAD reset --hard"):
        assert no(bad), bad
    # a shell, a prefix word, or land.py written quoted or escaped (girsa-verifier's MEDIUM 2 on 2324302)
    for bad in ("\"bash\" -c 'git commit -m x'", "\\bash -c 'git commit -m x'", "'sh' -c \"git commit -m x\"",
                '"bash" scratch/c.sh', "\\sh scratch/c.sh", '"env" git commit -m x', "'sudo' git commit -m x",
                '"/usr/bin/git" commit -m x', "\"bash\" <<'EOF'\ngit commit -m x\nEOF",
                "cat <<'EOF' | \"bash\"\ngit commit -m x\nEOF", "\"bash\" <<< 'git commit -m x'"):
        assert no(bad), bad
    for cmd, refused in (('python3 ".claude/land.py" commit ex-operator notes -F m a.md', True),
                         ("python3 '.claude/land.py' commit ex-operator notes -F m a.md", True),
                         ('python3 ".claude/land.py" commit ex-builder notes -F m a.md', False),
                         ('grep -n "land.py commit ex-operator" notes.md', False)):
        assert bool(no(cmd, "/work/book-builder")) is refused, cmd
    # every check built on BOUNDARY reads a command after a keyword: git and cd (above), a script, cp, the tmux kill,
    # pkill and a script with a tmux kill
    assert no("if true; then bash x.sh; fi")
    wt = lambda path: path.rstrip("/").endswith("book-builder")
    assert rg.copy_refusal("if true; then cp -r /work/book-builder /tmp/c; fi", "/work", is_worktree=wt)
    assert rg.copy_refusal('"cp" -r /work/book-builder /tmp/c', "/work", is_worktree=wt)
    for bad in ("if true; then tmux kill-server; fi", "{ tmux kill-server; }", "! tmux kill-server",
                "while true; do tmux kill-server; done", "\\tmux kill-server", '"tmux" kill-server', "then pkill tmux",
                "'pkill' tmux", "if true; then bash k.sh; fi"):
        assert rg.tmux_refusal(bad, "/work/book", read=scripts.get), bad
    for fine in ("tmux ls", "then tmux ls", 'echo "tmux" kill-server', "echo \\tmux kill-server",
                 "grep -n 'tmux kill-server' f"):
        assert rg.tmux_refusal(fine, "/work/book", read=scripts.get) is None, fine


def test_an_escaped_quote_inside_a_string_does_not_turn_the_guard_off():
    """girsa-verifier, 2026-11-10, HIGH (first seen by mishmeret-builder the same day: one line of agents.sh with a
    quote escaped inside a quote, and the guard no longer saw the script's `tmux kill-session`): role_guard.mask closed
    a quote at the first quote character, escaped or not, so the string's real closing quote OPENED one and the rest
    of the command - or of a script - was masked. `echo "a \\" b"; git push origin main` was let through, for every
    role; the same in $'...'. Now a backslash and the character after it are words inside "..." and $'...', and a
    backslash is itself inside '...'. Each refusal here: alone, then after each string in the same command, on the
    next line, and in a script; and the other way - what such a string holds is still words. Placeholder paths."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    main = lambda p: os.path.normpath(p).startswith("/work/book") and "/work/book-" not in os.path.normpath(p)
    scripts = {}
    no = lambda role, cmd, cwd="/work/book": rg.refusal(role, cmd, cwd, main_tree=main, read=scripts.get)
    strings = ('echo "a \\" b"',            # one escaped quote
               'echo "a \\"b\\" c"',        # two: the count never mattered
               "echo $'it\\'s'",            # the same fault in $'...'
               'echo "it\'s \\" fine"',     # an apostrophe beside it
               'echo "a\\\\"',              # an escaped backslash, then the real closing quote
               "echo 'a\\'",                # '...' has no escape: it closes at the quote after the backslash
               'echo "$(echo ")")"',
               # girsa-verifier's round on 0cff45c: the `$` that opens $'...' is a lone one, and not an escaped one
               "echo $$'a\\'",              # `$$`, then a plain '...' (its MEDIUM 1: refused before the fix, lost by it)
               "echo \\$'a\\'",             # an escaped `$`, then a plain '...' (its LOW 1: held by no test)
               "echo $$$'it\\'s'",          # `$$`, then $'...'
               "echo \\$$'it\\'s'")         # an escaped `$`, then $'...'
    for cmd, role, said in (("git push origin main", "ex-builder", "operator's"),
                            ("git push --force origin main", "ex-operator", "never pushes"),
                            ("git commit -m x", "ex-builder", "main tree")):
        assert said in no(role, cmd), cmd
        for s in strings:
            scripts["/work/book/x.sh"] = f"{s}\n{cmd}\n"
            for hidden in (f"{s}; {cmd}", f"{s}\n{cmd}", f"{s} && {cmd}", "bash x.sh"):
                why = no(role, hidden)
                assert why and said in why, (s, hidden)
    # a quoted argument that is a command, with escaped quotes of its own
    assert "operator's" in no("ex-builder", 'bash -c "echo \\"x\\"; git push origin main"')
    # THE OTHER WAY: what a string with an escaped quote holds is words, and so is a comment after it
    for words in ('echo "git push origin main \\" still words"', "echo $'git push origin main \\' still words'",
                  'echo "a \\" b" # git push origin main', 'grep -n "say \\"git commit -m x\\"" notes.md',
                  'echo "a \\" b"; echo \'git push origin main\'', 'git log --grep "a \\"quoted\\" word" --oneline'):
        assert no("ex-builder", words) is None, words
    # the tmux check reads a script through the same mask: an escaped quote above its kill-session hid it
    script = 'tell() { osascript -e "display notification \\"$1\\" with title \\"ex\\""; }\ntmux kill-session -t ex\n'
    why = rg.tmux_refusal("bash roles.sh", "/work/elsewhere", lambda p: script if p.endswith("roles.sh") else None)
    assert why and "LIVE tmux server" in why
    # the mask keeps every position: a span found in it reads the same span of the original
    for text in strings + (script, "a \\", '"open \\', 'echo "a line continued \\\nin its string"\ngit status'):
        assert len(rg.mask(text)) == len(text) and rg.mask(text).count("\n") == text.count("\n"), text


def test_a_quoted_word_before_git_or_a_command_inside_a_string_does_not_hide_it(monkeypatch):
    """notes/PLAN-KNOWN-GAPS.md. ITEM 1 (found measuring it, HIGH): in the masked text a quoted word is its quotes around
    spaces, and the patterns' `\\S+` ended at the first - so `git -C "." push`, `X="a b" git push`, `GIT_DIR="<main>/.git"
    git reset --hard` and `X="a b" tmux kill-server` matched nothing, and every rule let them through. With it,
    girsa-verifier's MEDIUM 1: a value naming an earlier variable (`R=<main>; S="$R"; cd "$S"`) is followed to its end.
    ITEM 2: a command inside "$(...)" or "`...`" runs, and had been masked as words. ITEM 7: the escaped-quote forms
    of $"..." and a backtick string, and the piped-check rule after each, held already - pinned here. Placeholder paths:
    the main tree /work/book, a worktree /work/book-builder."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    main, wt = "/work/book", "/work/book-builder"
    is_main = lambda p: (os.path.normpath(p) + "/").startswith("/work/book/") and "/work/book/.git" not in p
    no = lambda role, cmd, cwd: rg.refusal(role, cmd, cwd, main_tree=is_main, read={}.get)
    monkeypatch.setenv("PLACEHOLDER_MAIN", main)
    for role, cmd, cwd in (
            # item 1: a quoted option argument, a quoted prefix word
            ("ex-builder", 'git -C "." push origin main', wt), ("ex-builder", "git -c 'user.name=x' push origin main", wt),
            ("ex-builder", 'git --git-dir=".git" push origin main', wt), ("ex-operator", 'git -C "." push --force origin main', main),
            ("ex-builder", 'git -C "/work/book" commit -m x', main), ("ex-builder", 'X="a b" git push origin main', wt),
            ("ex-builder", "X='a' git push origin main", wt), ("ex-builder", 'env X="a b" git push origin main', wt),
            ("ex-builder", 'sudo -u "me" git push origin main', wt), ("ex-builder", 'if true; then X="a b" git push origin main; fi', wt),
            ("ex-builder", "X=$(pwd) git push origin main", wt), ("ex-builder", "X=`pwd` git push origin main", wt),
            ("ex-builder", 'GIT_DIR="/work/book/.git" git reset --hard', wt), ("ex-builder", 'git -C "/work/book" reset --hard', wt),
            ("ex-builder", "git -C '/work/book' reset --hard", wt), ("ex-builder", 'git --git-dir="/work/book/.git" reset --hard', wt),
            ("ex-builder", 'git -C "$PLACEHOLDER_MAIN" reset --hard', wt), ("ex-builder", 'cd "/work"/book && git reset --hard', wt),
            # its MEDIUM 1: one variable naming another, for a cd and a -C alike
            ("ex-builder", 'R=/work/book; S="$R"; cd "$S"; git reset --hard', wt),
            ("ex-builder", 'R=/work; S="$R/book"; git -C "$S" reset --hard', wt),
            # item 2: inside "$(...)" or "`...`", nested too
            ("ex-builder", 'echo "$(git push origin main)"', wt), ("ex-builder", 'echo "`git push origin main`"', wt),
            ("ex-builder", 'echo "a $(echo "b $(git push origin main)") c"', wt),
            ("ex-builder", 'x="$(git -C /work/book reset --hard)"', wt),
            # item 7: held already
            ("ex-builder", 'echo $"a \\" b"; git push origin main', wt),
            ("ex-builder", 'echo `echo "a \\" b"`; git push origin main', wt)):
        assert no(role, cmd, cwd), cmd
    for cmd in ('X="a b" tmux kill-server', 'echo "$(tmux kill-server)"', "env X='a' tmux kill-server"):
        assert rg.tmux_refusal(cmd, wt, read={}.get), cmd
    for role, cmd, cwd in (("ex-builder", 'git log --format="%h %s"', main), ("ex-builder", 'X="a b" git status', main),
                           ("ex-builder", 'git -C "/work/book-builder" reset --hard', wt),
                           ("ex-builder", 'git -c "core.pager=less -R" log', main), ("ex-builder", 'echo "$(date)"', main),
                           ("ex-builder", 'echo "cost: $(git log -1 --format=%h)"', main),
                           ("ex-builder", 'echo "$((1 + 2)) git push origin main"', wt),
                           ("ex-builder", 'echo "`date` git push origin main"', wt),
                           ("ex-builder", 'R=/work; S="$R/book-builder"; git -C "$S" reset --hard', wt),
                           ("ex-operator", 'git -C "." push origin main', main)):
        assert no(role, cmd, cwd) is None, cmd
    for s in ('echo "a \\" b"', "echo $'it\\'s'", 'echo $"a \\" b"', 'echo `echo "a \\" b"`',
              # the guard run on the transcripts (rule 45): a quote inside "$(...)" had closed the outer one, and a real
              # pipe after it was masked - the first project's records, in placeholder words
              "sed -n \"$(grep -n 'a \"b\" c' f.md | cut -d: -f1),+4p\" f.md"):
        assert rg.piped_check_refusal(f"{s}; python3 -m pytest tests | tail -3", wt, read={}.get), s
    # and the other way: a pipe inside a check's argument is not the check's (its body words for the pipe rules)
    for fine in ('python3 -m pytest tests -k "$(echo $t | sed \'s/ / or /g\')" > log 2>&1; tail -1 log',
                 'python3 -m pytest tests -k "$(sed \'s/$/ or/\' n.txt | tr \'\\n\' \' \')" > log 2>&1'):
        assert rg.piped_check_refusal(fine, wt, read={}.get) is None, fine
    for text in ('echo "a $(echo "b $(git push)") c"', 'echo "`date`"', 'echo "$((1+2))"', 'echo "$(echo ")")"'):
        assert len(rg.mask(text)) == len(text), text


def test_two_c_options_cd_back_a_case_arm_and_a_quoted_verb_do_not_hide_git(monkeypatch):
    """notes/PLAN-KNOWN-GAPS-SEVEN.md, each form measured let through (or refused the wrong way) on d9fda25. ITEM 3: git
    takes each -C from where the one before left; the guard read the first. ITEM 4: `cd -` was a folder named "-", a
    bare cd and popd were not read. ITEM 5: a case arm's pattern hid what follows it from every rule, the check rules
    too. ITEM 17: a quoted or escaped verb (`git "push"`, `git \\push`), or a line continuation before it, hid the
    command from every rule. Placeholder paths: the main tree /work/book, a worktree /work/book-builder."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    main, wt = "/work/book", "/work/book-builder"
    is_main = lambda p: (os.path.normpath(p) + "/").startswith("/work/book/") and "/work/book/.git" not in p
    scripts = {"/work/book-builder/x.sh": "git commit -q -m x\n", "/work/book/x.sh": "git commit -q -m x\n"}
    no = lambda cmd, cwd, role="ex-builder": rg.refusal(role, cmd, cwd, main_tree=is_main, read=scripts.get,
                                                         guarded=lambda p: False)
    monkeypatch.setenv("HOME", "/work/home-x")
    refused = [
        # item 3
        ("git -C /work -C book reset --hard", wt), ("git -C / -C work -C book reset --hard", wt),
        # item 4
        ("cd /work/book; cd /work/book-builder; cd -; git reset --hard", wt),
        ("cd /work/book-builder && cd - && git reset --hard", main), ("cd; cd -; git reset --hard", main),
        ("pushd /work/book-builder; popd; git reset --hard", main), ("cd /work/book-builder; pushd -; git reset --hard", main),
        ("pushd /work/book; pushd /work/book-builder; pushd; git reset --hard", wt),
        ("pushd /work/book >/dev/null && popd >/dev/null && pushd /work/book && git reset --hard", wt),
        # item 5: after `in`, `;;`, a `(pattern)`, alternatives, across lines; a cd in an arm may run
        ("case x in x) git push origin main;; esac", wt), ("case x in a) :;; x) git push origin main;; esac", wt),
        ("case x in (x) git push origin main;; esac", wt), ('case "$x" in "a b"|c) git push origin main;; esac', wt),
        ("case $1 in\n  a)\n    :;;\n  b) git push origin main ;;\nesac", wt), ("case x in x) bash x.sh;; esac", main),
        ("case x in x) cd /work/book;; esac; git reset --hard", wt),
        ("case x in x) cd /work/book-builder;; esac; git reset --hard", main),
        ("case x in x) if true; then git push origin main; fi;; esac", wt),
        # item 17: quoted, escaped, after a line continuation, from a variable the command sets
        ('git "push" origin main', wt), ("git 'push' origin main", wt), ("git \\push origin main", wt),
        ("git 'reset' --hard", main), ('git "re"set --hard', main), ("git \\\n  push origin main", wt),
        ("git -C /work/book \\\n  reset --hard", wt), ("V=push; git $V origin main", wt)]
    for cmd, cwd in refused:
        assert no(cmd, cwd), (cmd, cwd)
    assert "never pushes" in no('git "push" --force origin main', main, "ex-operator")
    monkeypatch.setenv("HOME", main)
    assert no("cd; git reset --hard", wt) and no("cd /work; cd && git reset --hard", wt)
    monkeypatch.setenv("HOME", "/work/home-x")
    for cmd, cwd in (("git -C /work -C book-builder reset --hard", wt), ("git -C /work/book -C ../book-builder reset --hard", wt),
                     ("cd /work/book-builder; cd /work/book; cd -; git reset --hard", wt), ("cd; git reset --hard", main),
                     ("cd /work/book; cd; git reset --hard", wt), ("pushd /work/book; popd; git reset --hard", wt),
                     ("cd -; git reset --hard", wt), ("popd; git reset --hard", wt),     # no cd before: the place is kept
                     ("case x in x) echo git push;; esac", wt), ('echo "in a) git push"', wt),
                     ("for f in a b; do echo $f; done", wt), ('case "$PWD" in /private/tmp/*) git reset -q --hard;; esac', "/private/tmp/c"),
                     ("case x in x) cd /work/book-builder; git reset --hard;; esac", wt),
                     ('git "status"', main), ("git \\status", main), ("echo a \\\n  git push origin main", wt),
                     ("git log \\\n  --oneline", main), ("git \\\n  status", main), ("V=status; git $V", main),
                     ("git\npush origin main", wt)):
        assert no(cmd, cwd) is None, (cmd, cwd)
    # every rule on BOUNDARY reads an arm: the tmux kill and cp too; and the check rules' reader takes the pattern off
    assert rg.tmux_refusal("case x in x) tmux kill-server;; esac", wt, read={}.get)
    assert rg.copy_refusal("case x in x) cp -r /work/book-builder /tmp/c;; esac", "/work",
                           is_worktree=lambda p: p.rstrip("/").endswith("book-builder"))
    for cmd in ("case x in a) python3 -m pytest tests | tail -3;; esac", "case x in a|b) python3 -m pytest tests | tail -3;; esac"):
        assert rg.piped_check_refusal(cmd, wt, read={}.get), cmd
    assert rg.check_status_refusal("case x in a) python3 -m pytest tests; git commit -m x;; esac", wt, read={}.get)
    assert rg.piped_check_refusal("case x in a) python3 -m pytest tests > log 2>&1;; esac", wt, read={}.get) is None
    for text in ("git \\\n  push", "a \\\nb\nc"):                     # the mask keeps every position
        assert len(rg.mask(text)) == len(text), text


def test_no_alias_and_no_config_write_reach_a_guarded_repository(monkeypatch):
    """notes/PLAN-KNOWN-GAPS-SEVEN.md, item 6, girsa-architect's B. (a) A verb that is not git's own - an alias, an
    add-on, a variable set elsewhere - is refused for every role. (b) The config of a guarded tree's repository, which
    its main clone and every worktree read, is written by no role, the operator too: `git config` but its reads, and
    `git remote`'s writes; a --global or --system write from anywhere; a -f file by its folder. (c) The operator's push
    takes no remote., url., alias., branch. or push. key from its own line. Placeholder paths: the guarded repository's
    trees /work/book and /work/book-builder, a scratch repository /work/scratch."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    main, wt, scratch = "/work/book", "/work/book-builder", "/work/scratch"
    is_main = lambda p: (os.path.normpath(p) + "/").startswith("/work/book/") and "/work/book/.git" not in p
    guarded = lambda p: os.path.normpath(p).startswith("/work/book")
    no = lambda cmd, cwd, role="ex-builder": rg.refusal(role, cmd, cwd, main_tree=is_main, read={}.get, guarded=guarded)
    # (a)
    for cmd, role, cwd in (("git -c alias.p='push --force' p origin main", "ex-operator", main), ("git p origin main", "ex-builder", wt),
                           ("git Push origin main", "ex-operator", main), ("git st", "ex-builder", scratch),
                           ("git filter-repo --version", "ex-operator", scratch), ("git $V status", "ex-builder", scratch)):
        why = no(cmd, cwd, role)
        assert why and "not one of git's own commands" in why, cmd
    for cmd in ("git status", "git log --oneline -3", "git worktree list", "git rev-parse HEAD", "git help push"):
        assert no(cmd, scratch) is None, cmd
    # (b)
    writes = ("git config alias.p push", "git config remote.origin.mirror true", "git config --add x.y z",
              "git config remote.origin.push +refs/heads/*:refs/heads/*", "git config --unset x.y", "git config --unset-a x.y",
              "git config set x.y z", "git config unset x.y", "git config --rename-section a b", "git config -e",
              "git config edit", "git config --local alias.p push", "git config --type=bool x.y true",
              "git config -f .git/config alias.p push", "git remote add --mirror=push backup /tmp/x", "git remote add origin u",
              "git remote set-url origin u", "git remote rename a b", "git remote remove a", "git remote rm a",
              "git remote -v set-url origin u", "git remote set-branches origin x")
    for cmd in writes:
        for role, cwd in (("ex-builder", wt), ("ex-operator", main), ("ex-verifier", main)):
            why = no(cmd, cwd, role)
            assert why and "the reviewer's own command" in why, (cmd, role, cwd)
        assert no(cmd, scratch, "ex-operator") is None, cmd           # a scratch repository's own config
    for cmd, cwd in (("git -C /work/book config alias.p push", scratch), ("git config --global alias.p push", scratch),
                     ("git config --system x.y z", scratch), ("git config --gl x.y z", scratch),
                     ("git config -f /work/book/.git/config alias.p push", scratch),
                     ("git config --file=/work/book/.git/config x.y z", scratch),
                     ("cd /work/book/.git && git config -f config alias.p push", scratch)):
        assert no(cmd, cwd, "ex-operator"), cmd
    for cmd in ("git config --get user.name", "git config user.name", "git config -l", "git config --list",
                "git config --get-regexp '^alias\\.'", "git config --global --get-regexp '^alias\\.'", "git config get x.y",
                "git config list", "git config --show-origin --get-regexp x", "git config user.name 2>/dev/null",
                "git config --get-r x", "git remote -v", "git remote", "git remote show origin", "git remote get-url origin",
                "git config -f /work/scratch/x.cfg a.b c", "git config --get-all x.y pattern", "git config --type bool x.y"):
        assert no(cmd, wt) is None, cmd
    # (c)
    for line in ("-c remote.origin.mirror=true", "-c url.x.pushInsteadOf=y", "-c alias.x=y", "-c branch.main.pushRemote=r",
                 "-c push.default=matching", "-c Remote.origin.mirror=true", "-cremote.origin.mirror=true",
                 "--config-env remote.origin.mirror=V", "--config-env=url.x.insteadOf=V"):
        why = no(f"git {line} push origin main", main, "ex-operator")
        assert why and "takes no config from its own line" in why, line
    for lead in ("GIT_CONFIG_GLOBAL=/tmp/g", "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=remote.origin.mirror GIT_CONFIG_VALUE_0=true",
                 "env GIT_CONFIG_PARAMETERS=x"):
        why = no(f"{lead} git push origin main", main, "ex-operator")     # the hooks' rule, wider, may come first
        assert why and ("takes no config" in why or "move git's hooks" in why), lead
    for fine in ("git -c user.name=x push origin main", "git -c core.sshCommand=ssh push origin b"):
        assert no(fine, main, "ex-operator") is None, fine


def test_the_guard_knows_every_command_git_lists():
    """notes/PLAN-KNOWN-GAPS-SEVEN.md, item 6a: GIT_VERBS is git's own list, written down; a newer git's command fails
    here before it is refused in use. Skipped where git is not installed."""
    import shutil
    import subprocess
    if not shutil.which("git"):
        pytest.skip("no git")
    import role_guard
    listed = set(subprocess.run(["git", "--list-cmds=main"], capture_output=True, text=True, check=True).stdout.split())
    assert listed and listed <= role_guard.GIT_VERBS, sorted(listed - role_guard.GIT_VERBS)


def test_every_git_command_is_placed_in_one_set():
    """notes/PLAN-GIT-CLASSIFICATION.md (the first project's Board #302 A): git's list is a classification - each name
    in exactly one of CHANGES_MAIN, OWN_RULES, WRITES_ELSEWHERE and READS, GIT_VERBS their union; a name in two fails
    here, and a name git lists but no set holds fails the test above. The sets' sizes as the plan counted them."""
    import role_guard as rg
    sets = {"CHANGES_MAIN": rg.CHANGES_MAIN, "OWN_RULES": rg.OWN_RULES, "WRITES_ELSEWHERE": rg.WRITES_ELSEWHERE,
            "READS": rg.READS}
    names = [n for s in sets.values() for n in s]
    assert len(names) == len(set(names)), sorted(n for n in set(names) if names.count(n) > 1)
    assert set(names) == rg.GIT_VERBS
    assert [len(s) for s in sets.values()] == [53, 6, 65, 57], {k: len(v) for k, v in sets.items()}
    assert set(rg.REFUSED_VERBS) <= rg.OWN_RULES and set(rg.LEAVES_IT) <= rg.CHANGES_MAIN


def test_the_eight_git_writers_and_the_found_ones_are_refused_where_reset_hard_is():
    """notes/PLAN-GIT-CLASSIFICATION.md: #302's eight (history, replay, symbolic-ref, read-tree, update-index,
    checkout-index, sparse-checkout, filter-branch) and the 27 the classification found are refused to every role but
    the operator in the main tree, as `reset --hard` is; a form that changes nothing there runs. girsa-verifier's
    MEDIUM 1 (read-tree -u writes the tree on any index; a relative checkout-index prefix writes in it) and LOW 1 (a
    GIT_INDEX_FILE naming the tree's own index); the prototype's first-run false refusals (help, a redirection, an
    exported temporary index); a push by another verb, and a verb running commands the guard cannot read, refused for
    every role. Placeholder paths: the main tree /work/book, a worktree /work/book-builder."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    main, wt = "/work/book", "/work/book-builder"
    is_main = lambda p: (os.path.normpath(p) + "/").startswith("/work/book/") and "/work/book/.git" not in p
    no = lambda cmd, cwd=main, role="ex-builder": rg.refusal(role, cmd, cwd, main_tree=is_main, read={}.get,
                                                             guarded=lambda p: False)
    writes = ["git history drop HEAD~1", "git replay --advance main HEAD~2..HEAD", "git symbolic-ref HEAD refs/heads/x",
              "git symbolic-ref -d HEAD", "git read-tree HEAD", "git update-index --assume-unchanged a",
              "git update-index --chmod=-x a", "git checkout-index -a -f", "git sparse-checkout set a",
              "git filter-branch --force HEAD",
              # found by the classification
              "git stage a", "git bisect start", "git merge-file a b c", "git merge-recursive HEAD -- a b", "git rerere",
              "git submodule update", "git fast-import", "git refs migrate --ref-format=reftable",
              # girsa-verifier's MEDIUM 1 and LOW 1
              "GIT_INDEX_FILE=/tmp/i git read-tree --reset -u HEAD~1", "git read-tree --reset -u --index-output=/tmp/i HEAD~1",
              "git read-tree -mu HEAD", "git checkout-index -a -f --prefix=./", "git checkout-index -a --prefix=sub/",
              "git checkout-index -a --prefix=/work/book/x/", "GIT_INDEX_FILE=/work/book/.git/index git update-index --add a",
              "GIT_INDEX_FILE=$GIT_DIR/index git read-tree HEAD",
              # its LOW 1 on 6575743: a substitution other than mktemp's is unknown, so the tree's own
              "GIT_INDEX_FILE=$(git rev-parse --git-dir)/index git read-tree HEAD~1",
              "GIT_INDEX_FILE=$(git rev-parse --git-path index) git update-index --cacheinfo 100644,b,x",
              # an exported temporary index unset before git: the tree's own again; a read form's word after a write
              "export GIT_INDEX_FILE=/tmp/i; unset GIT_INDEX_FILE; git read-tree HEAD", "git stash push -m show"]
    for cmd in writes:
        why = no(cmd)
        assert why and "would change the main tree" in why, cmd
        assert no(cmd, wt) is None and no(cmd, role="ex-operator") is None, cmd
    for cmd in ("git history drop HEAD~1 --dry-run", "git replay --ref-action=print --onto main x..y",
                "git symbolic-ref --short HEAD", "git symbolic-ref HEAD", "git symbolic-ref refs/remotes/origin/HEAD 2>&1",
                "git read-tree -n HEAD", "GIT_INDEX_FILE=/tmp/i git read-tree HEAD", "git read-tree --index-output=/tmp/i HEAD",
                "GIT_INDEX_FILE=$(mktemp) git read-tree HEAD", 'GIT_INDEX_FILE="$(mktemp -d)/index" git update-index --refresh',
                "export GIT_INDEX_FILE=/tmp/i; git read-tree HEAD; git update-index --add --cacheinfo 100644,b,x; unset GIT_INDEX_FILE",
                "git update-index --refresh", "git checkout-index -a --prefix=/tmp/x/", "git checkout-index --temp a",
                "git sparse-checkout list", "git history -h", "git replay -h", "git read-tree --help", "git bisect log",
                "git submodule status", "git merge-file -p a b c", "git refs list", "git stash list"):
        assert no(cmd) is None, cmd
    for cmd in ("git send-pack origin main", "git http-push https://example.org/x main", "git for-each-repo --config=x -- push",
                "git submodule foreach git push"):
        for role, cwd in (("ex-operator", main), ("ex-builder", wt), ("ex-operator", "/tmp")):
            why = no(cmd, cwd, role)
            assert why and ("pushes without `git push`" in why or "cannot read" in why), (cmd, role)
    # in a pin every role is refused a write, the operator too, and a form that changes nothing still runs
    pin = os.path.join(REPO, "checkout", ".pins", "a" * 40)
    assert "pinned Mishmeret tree" in no("git read-tree HEAD", pin, "ex-operator")
    assert no("git symbolic-ref --short HEAD", pin, "ex-operator") is None


# notes/PLAN-PROTECTED-REFS.md's cases, each read at its build (its probe's, girsa-verifier's review's and the build's
# own): (refused, role, cwd, command, the git state). Placeholder paths - main checked out in the main tree /work/book,
# builder-x in ex-builder's worktree /work/book-builder, verifier in ex-verifier's /work/book-verifier; the tags
# known-good and alpha-rc* the operator's, demo-good the demo operator's. The state: "attached"; "detached", the
# builder's worktree detached; "unreadable", git's worktree list not to be had; "headless", git cannot say which
# branch is checked out where the command runs.
REF_CASES = [
    (True, 'ex-builder', '/work/book-builder', 'git update-ref refs/heads/main HEAD~1', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git update-ref -d refs/heads/main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git update-ref --stdin < moves.txt', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git tag -f known-good HEAD~1', 'attached'),
    (True, 'ex-builder', '/work/book', 'git tag -f known-good HEAD~1', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git tag -d known-good', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git tag known-good', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git tag -f alpha-rc21', 'attached'),
    (True, 'ex-operator', '/work/book', 'git tag -f demo-good HEAD~1', 'attached'),
    (True, 'ex-demo-operator', '/work/book-web', 'git tag -f known-good HEAD~1', 'attached'),
    (False, 'ex-demo-operator', '/work/book-web', 'git tag -f demo-good HEAD~1', 'attached'),
    (False, 'ex-operator', '/work/book', 'git tag -f known-good HEAD~1', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git branch -f main HEAD~1', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git branch -D main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git branch -m main old-main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git branch -M topic main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git branch -C topic main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git fetch . HEAD:main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', "git fetch -f origin 'refs/tags/*:refs/tags/*'", 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git fetch --tags -f origin', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git push . HEAD:main', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git branch -D builder-x', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git branch -f builder-x HEAD', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git worktree remove --force /work/book-builder', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git worktree move /work/book-builder /tmp/x', 'attached'),
    (False, 'ex-verifier', '/work/book-verifier', 'git worktree prune', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git replace HEAD~1 HEAD', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git reflog delete main@{1}', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git reflog expire --expire=now --all', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git gc --prune=now', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git prune --expire=now', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git maintenance register', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git maintenance start', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git init --separate-git-dir /tmp/g', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git checkout --ignore-other-worktrees -B main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git switch --ignore-other-worktrees -C main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git rebase --update-refs main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git filter-branch -- --all', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git fast-import < stream', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git symbolic-ref refs/heads/main refs/heads/topic', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git replay --ref-action=update --onto main topic~2..topic', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git -C /work/book update-ref refs/heads/main HEAD~1', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git worktree add -f /tmp/x main', 'attached'),
    (False, 'ex-builder', '/work/book-builder', "git tag -l 'alpha-rc*'", 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git tag --points-at HEAD', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git tag -f my-test HEAD', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git branch -D builder-old', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git branch -m builder-x builder-y', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git branch -m builder-y', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git branch -f builder-x HEAD~1', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git update-ref refs/heads/builder-x HEAD~1', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git checkout -B builder-z', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git fetch origin', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git fetch origin main', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git worktree remove /tmp/my-scratch-wt', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git replay --ref-action=print --onto main x..y', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git gc', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git prune -n', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git replace -l', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git reflog show main', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git maintenance run', 'attached'),
    (False, 'ex-builder', '/tmp/scratch', 'git init --separate-git-dir /tmp/g2', 'attached'),
    (False, 'ex-builder', '/tmp/scratch', 'git tag -f known-good HEAD', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git update-ref refs/heads/$b HEAD', 'attached'),
    (False, 'ex-operator', '/work/book', 'git worktree remove /work/book-builder', 'attached'),
    (False, 'ex-operator', '/work/book', 'git branch -m builder-x old', 'attached'),
    (False, 'ex-operator', '/work/book-builder', 'git update-ref refs/heads/main HEAD~1', 'attached'),
    (False, 'ex-operator', '/work/book', "git tag -a alpha-rc22 -m 'rc22'", 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', "git fetch -f origin 'refs/tags/*:refs/tags/*'", 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git -C /work/book-builder branch -m builder-x z', 'attached'),
    (False, 'ex-demo-operator', '/work/book-web', 'git tag -f -a demo-good -F msg.txt HEAD', 'attached'),
    (False, 'girsa-x', '/work/book-builder', 'echo "b: $(git -C $W branch --show-current) h: $(git rev-parse HEAD)"', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git fetch -q origin "refs/heads/audit/x-$L:refs/remotes/origin/audit/x-$L"', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git tag -f "rc-$N"', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git tag -f "alpha-rc$N"', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git worktree remove --force $W', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'W=/tmp/wt; git worktree remove --force $W', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git tag -f known-good HEAD~1', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git tag -fam x known-good HEAD~1', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git tag -fm x known-good HEAD~1', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git tag -d -- known-good', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git update-ref -- refs/tags/known-good HEAD~1', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git fetch -f origin tag known-good', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git fetch --prune --prune-tags origin', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git fetch -pP origin', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git pull -f origin tag known-good', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git pull origin +HEAD:refs/tags/known-good', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git pull --tags -f origin', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git worktree add -fB main /tmp/x', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git worktree add -f -B main /tmp/x', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git worktree remove --force book-builder', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git worktree move book-builder /tmp/y', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git -C /work/book-builder reset --hard HEAD~3', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'cd /work/book-builder && git reset --hard HEAD~3', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git -C /work/book-builder merge --ff-only main', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git -C /work/book-builder rebase main', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git -C /work/book-builder pull', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git -C /work/book-builder cherry-pick abc123', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git -C /work/book-builder commit --allow-empty -m x', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git -C /work/book-builder update-ref HEAD HEAD~1', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git -C /work/book-builder checkout --detach', 'attached'),
    (False, 'ex-verifier', '/work/book-verifier', 'git branch -D builder-x', 'detached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git symbolic-ref HEAD refs/heads/main', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git tag -f $(echo known-good) HEAD~1', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git tag -f `echo known-good` HEAD~1', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git tag -f {known-good,HEAD~1}', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', "T='-f known-good'; git tag $T HEAD~1", 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git tag -f "$@"', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git tag -f "${@}"', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'echo known-good | xargs git tag -f', 'attached'),
    (False, 'ex-verifier', '/tmp', 'export GIT_DIR=/work/book/.git; git tag -f known-good HEAD~1', 'attached'),
    (True, 'ex-verifier', '/tmp', 'GIT_DIR=/work/book/.git git tag -f known-good HEAD~1', 'attached'),
    (True, 'ex-verifier', '/tmp', 'git --git-dir=/work/book/.git tag -f known-good HEAD~1', 'attached'),
    (False, 'ex-verifier', '/work/book-verifier', 'git tag -f rc-$N', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git tag -f alpha-rc$N', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git tag -f a$N', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'for t in known-good; do git tag -f "$t" HEAD~1; done', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git branch -c main main-copy', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git tag -am rc22 alpha-rc22', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git tag -a -m rc22 alpha-rc22', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git fetch --tags origin', 'attached'),
    (True, 'ex-operator', '/work/book-verifier', 'git tag -f demo-good HEAD~1', 'attached'),
    (False, 'ex-operator', '/work/book-verifier', 'git update-ref --stdin < moves.txt', 'attached'),
    (True, 'ex-operator', '/work/book-verifier', 'git fetch --tags -f origin', 'attached'),
    (False, 'ex-operator', '/work/book-verifier', 'git branch -D builder-x', 'attached'),
    (False, 'ex-operator', '/work/book-verifier', 'git worktree remove --force /work/book-builder', 'attached'),
    (False, 'ex-operator', '/work/book-verifier', 'git -C /work/book-builder reset --hard HEAD~3', 'attached'),
    (True, 'ex-demo-operator', '/work/book-verifier', 'git tag -f known-good HEAD~1', 'attached'),
    (False, 'ex-demo-operator', '/work/book-verifier', 'git tag -f demo-good HEAD~1', 'attached'),
    (True, 'ex-demo-operator', '/work/book-verifier', 'git update-ref --stdin < moves.txt', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git fetch --tag -f origin', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git update-ref --std < moves.txt', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git update-ref refs/heads/main HEAD~1', 'unreadable'),
    (True, 'ex-verifier', '/work/book-verifier', 'git branch -D builder-x', 'unreadable'),
    (True, 'ex-verifier', '/work/book-verifier', 'git pull -f --no-rebase origin tag known-good', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git pull --no-rebase origin +HEAD:refs/tags/known-good', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git pull --no-rebase --tags -f origin', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git worktree move book-builder ../moved', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git -C ../book-builder reset -q --hard HEAD~3', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git -C ../book-builder checkout -q --detach && git branch -D builder-x', 'detached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git symbolic-ref HEAD refs/heads/main && git commit -q --allow-empty -m via-second-checkout', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'f(){ git tag -f "$@"; }; f known-good HEAD~1', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'echo known-good HEAD~1 | xargs git tag -f', 'attached'),
    (False, 'ex-verifier', '/tmp', 'export GIT_DIR=/work/book/.git; cd /tmp && git tag -f known-good main~1', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'echo "update refs/tags/known-good $(git rev-parse HEAD~1)" | git update-ref --std', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git symbolic-ref HEAD refs/heads/main && git reset -q --soft HEAD~1', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'f(){ git push --force origin main; }; f', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'f() { git push origin main; }; f', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'function f { git push origin main; }; f', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'function f() { git push origin main; }; f', 'attached'),
    (True, 'ex-builder', '/work/book', 'f(){ git reset --hard HEAD~1; }; f', 'attached'),
    (True, 'ex-builder', '/work/book-builder', '{ git push origin main; }', 'attached'),
    (True, 'ex-verifier', '/work/book-builder', 'python3 tools/land.py commit ex-verifier notes -F m.txt a.md', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'python3 tools/land.py commit ex-builder notes -F m.txt a.md', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'f(){ cd /work/book && git reset --hard HEAD~1; }; f', 'attached'),
    (True, 'a session with no role', '/tmp', 'git -C /work/book-builder reset --hard HEAD~1', 'attached'),
    # the build's, one for each rule its mutation run found no case for
    (True, 'ex-builder', '/work/book-builder', 'git tag -d my-test known-good', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git branch -D my-old builder-x', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git -C /work/book-builder branch -m other', 'attached'),
    (False, 'ex-verifier', '/work/book-verifier', "git branch --list 'builder-*'", 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git checkout --ignore-other-worktrees main', 'attached'),
    (True, 'ex-operator', '/work/book', 'git push . HEAD:refs/tags/demo-good', 'attached'),
    (False, 'ex-operator', '/work/book', 'git gc --prune=now', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git update-ref HEAD HEAD~1', 'headless'),
    (False, 'ex-operator', '/work/book-builder', 'git update-ref HEAD HEAD~1', 'headless'),
    (False, 'ex-builder', '/work/book-builder', 'git update-ref HEAD HEAD~1', 'detached'),
    (False, 'ex-builder', '/work/book-builder', 'echo $(git tag) known-good', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'echo `git tag` known-good', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git -C /work/book-builder branch -m other 2>/dev/null', 'attached'),
    # the build's rule 45: a deletion by names unread is judged by guard.refs alone (git refuses a checked-out one)
    (False, 'ex-builder', '/work/book-builder', "git branch --merged main --list 'builder-*' | xargs git branch -d", 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'for b in builder-a builder-b; do git branch -D $b; done', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'echo known-good | xargs git tag -d', 'attached'),
    # girsa-verifier's LOW 1 and NOTE 2 on 110415f: eval's words, trap's string and coproc are commands; `xargs git
    # checkout --` reads paths
    (True, 'ex-builder', '/work/book-builder', 'eval "git push --force origin main"', 'attached'),
    (True, 'ex-builder', '/work/book', 'eval git reset --hard HEAD~1', 'attached'),
    (True, 'ex-builder', '/work/book', "trap 'git reset --hard HEAD~1' EXIT", 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'coproc git push origin main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'coproc P { git push origin main; }', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', "eval 'git tag -f known-good HEAD~1'", 'attached'),
    (False, 'ex-builder', '/work/book-builder', "trap 'rm -f /tmp/x' EXIT", 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'eval "$(ssh-agent -s)"', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git diff --name-only | xargs git checkout --', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'echo main | xargs git checkout', 'attached'),
    # GIT'S HOOKS SWITCHED OFF OR MOVED (notes/PLAN-REF-HOOK.md, the probe's forms): refused in a guarded repository to
    # every role, the operator too; a read, clone, a scratch folder, another key, another command's prefix let through
    (True, 'ex-builder', '/work/book-builder', 'git -c core.hooksPath=/dev/null merge x', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git -c core.HooksPath=/tmp/h rebase main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git -ccore.hooksPath=/dev/null rebase main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', "git -c 'core.hooksPath=/dev/null' rebase main", 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git --config-env core.hooksPath=H rebase main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git --config-env=core.hooksPath=H rebase main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git -c include.path=/tmp/inc rebase main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git -c includeIf.onbranch:main.path=/tmp/inc rebase main', 'attached'),
    (True, 'ex-builder', '/work/book-builder',
     'GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/dev/null git rebase main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', "GIT_CONFIG_PARAMETERS=\"'core.hookspath'='/dev/null'\" git rebase main",
     'attached'),
    (True, 'ex-builder', '/work/book-builder', 'GIT_CONFIG_GLOBAL=/tmp/g git rebase main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'GIT_CONFIG_SYSTEM=/tmp/g git rebase main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'env GIT_CONFIG_COUNT=1 git rebase main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath; git rebase main',
     'attached'),
    (True, 'ex-builder', '/work/book-builder', 'export FOO=1 GIT_CONFIG_GLOBAL=/tmp/g; git rebase main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'HOME=/tmp/h git rebase main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'XDG_CONFIG_HOME=/tmp/x git rebase main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'HOME=/tmp/h; git rebase main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'X=1 HOME=/tmp/h; git rebase main', 'attached'),
    (True, 'ex-operator', '/work/book',
     'GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/dev/null git tag -f demo-good HEAD',
     'attached'),
    (False, 'ex-operator', '/work/book',
     'GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/dev/null git status', 'attached'),
    (False, 'ex-builder', '/tmp/scratch', 'git -c core.hooksPath=/dev/null commit -m x', 'attached'),
    (False, 'ex-builder', '/tmp/scratch', 'GIT_CONFIG_GLOBAL=/tmp/g git commit -m x', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git -c user.email=p@x -c user.name=p rebase main', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git config --get core.hooksPath', 'attached'),
    (False, 'ex-builder', '/work/book-builder', "HOME=/tmp/h bash -c 'echo $HOME'; git rebase main", 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'GIT_CONFIG_GLOBAL=/tmp/g python3 run.py; git rebase main', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'export HOME=/tmp/h; git log -1', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git -c core.hooksPath=/dev/null log -1', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'HOME=/tmp/h git clone https://example.org/x.git /tmp/x', 'attached'),
    # main's branch by its name, `guard.main`, with the main clone detached (girsa-verifier's MEDIUM 1 on the plan);
    # an object replacement the operator's (its LOW 1)
    (True, 'ex-builder', '/work/book-builder', 'git update-ref refs/heads/main HEAD~1', 'main-detached'),
    (True, 'ex-builder', '/work/book-builder', 'git branch -f main HEAD~1', 'main-detached'),
    (False, 'ex-operator', '/work/book-builder', 'git update-ref refs/heads/main HEAD~1', 'main-detached'),
    (True, 'ex-builder', '/work/book-builder', 'git update-ref "refs/heads/$X" HEAD~1', 'main-detached-alone'),
    (False, 'ex-builder', '/work/book-builder', 'git update-ref refs/heads/builder-x HEAD~1', 'main-detached-alone'),
    (True, 'ex-builder', '/work/book-builder', 'git update-ref refs/replace/0123abcd 4567ef01', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git update-ref -d "refs/replace/$X"', 'attached'),
    (False, 'ex-operator', '/work/book-builder', 'git update-ref refs/replace/0123abcd 4567ef01', 'attached'),
    # GIT'S DASHED PROGRAMS AND SUBTREE (the cloud audit's M2-3, #130 A; notes/PLAN-PUSH-HOOK.md): `git-<verb>`, bare,
    # by path, by substitution, quoted, read as `git <verb>`; `subtree push` as a push, its commits and branch moves as
    # `git commit` and `git branch -f`; a dashed read and an add-on, a word in an argument, and plain split let through
    (True, 'ex-builder', '/work/book-builder', '$(git --exec-path)/git-push origin builder', 'attached'),
    (True, 'ex-builder', '/work/book-builder', '"$(git --exec-path)/git-push" origin builder', 'attached'),
    (True, 'ex-builder', '/work/book-builder', '/usr/lib/git-core/git-push origin builder', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git-push origin builder', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'cd /tmp && nohup git-push origin builder', 'attached'),
    (True, 'ex-builder', '/work/book-builder', '"$(git --exec-path)/git-send-pack" https://example.com/r.git main',
     'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git-http-push https://example.com/r.git main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'cd /work/book && /usr/lib/git-core/git-reset --hard', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'cd /work/book && git-commit -m x', 'attached'),
    (True, 'ex-builder', '/work/book-builder', "bash -c 'git-push origin builder'", 'attached'),
    (True, 'ex-operator', '/work/book', '/usr/lib/git-core/git-push --force origin main', 'attached'),
    (True, 'ex-operator', '/work/book', 'git-push --no-verify origin main', 'attached'),
    (True, 'ex-verifier', '/work/book-verifier', 'git-tag -f known-good HEAD~1', 'attached'),
    (False, 'ex-operator', '/work/book', 'git-push origin main', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git-log --oneline -3', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git-lfs pull', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'echo git-push origin main', 'attached'),
    (False, 'ex-builder', '/work/book-builder', "grep -r 'git-push' docs", 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git subtree push --prefix=notes origin builder:main', 'attached'),
    (True, 'ex-operator', '/work/book', 'git subtree push --prefix=notes origin +main', 'attached'),
    (False, 'ex-operator', '/work/book', 'git subtree push --prefix=notes origin main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git subtree split --prefix=notes -b main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git subtree split --prefix=notes --branch=main', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git subtree split --prefix=notes -b sub-only', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git subtree split --prefix=notes --rejoin', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git subtree add --prefix=vendor https://example.com/r.git main',
     'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git subtree pull --prefix=vendor https://example.com/r.git main',
     'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git subtree split --prefix=notes', 'attached'),
    # the verifier's #1707: MEDIUM 1, a quote or backslash inside `git` (the shell joins it), and LOW 1, subtree's
    # options stuck or a prefix (git 2.56.1 takes each); a quoted word in an argument, and --squash, let through
    (True, 'ex-builder', '/work/book-builder', '"$(git --exec-path)/g"it-push --no-verify origin main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', '"$(git --exec-path)"/gi\'\'t-push origin main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', '$(git --exec-path)/g\\it-push origin main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', '"$(git --exec-path)"/$\'g\'it-push origin main', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'echo "g"it-push origin main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git subtree split -P notes -bmain', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git subtree split -P notes --bra main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git subtree split -P notes --bra=main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git subtree split -P notes --rej', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git subtree split -P notes --squash', 'attached'),
    # THE PUSH'S SWITCH FOR ITS HOOK (#126 A part 1): `--no-verify` and a prefix git takes, anywhere on the line, every
    # role; a `hook.` key (HOOK_KEYS); `--verbose`, and `--no-verify` on another verb, let through
    (True, 'ex-operator', '/work/book', 'git push --no-verify origin main', 'attached'),
    (True, 'ex-operator', '/work/book', 'git push --no-veri origin main', 'attached'),
    (True, 'ex-operator', '/work/book', 'git push origin main --no-verify', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git push --no-verify origin builder', 'attached'),
    (True, 'ex-operator', '/work/book', 'git -c hook.pre-push.enabled=false push origin main', 'attached'),
    (True, 'ex-builder', '/work/book-builder', 'git -c hook.reference-transaction.enabled=false tag x', 'attached'),
    (False, 'ex-operator', '/work/book', 'git push --verbose origin main', 'attached'),
    (False, 'ex-builder', '/work/book-builder', 'git log --no-verify', 'attached'),
]


def test_a_ref_is_judged_by_the_repository_not_the_folder(monkeypatch):
    """notes/PLAN-PROTECTED-REFS.md (the first project's Board #304 A, #310 A): a command that moves a ref is judged by
    the ref it moves, wherever in the shared repository it runs - main's branch the operator's, a `guard.refs` ref its
    owner's alone, the branch checked out in a role's worktree that role's and the operator's, and the worktree too; the
    forms the guard cannot read and the repository-wide writes to the operator alone; `maintenance register` and `init
    --separate-git-dir` to no role. With girsa-verifier's MEDIUM 1 (a git write in another role's worktree), MEDIUM 2
    (fetch's and pull's forms, a prefix, a cluster, `--`, a worktree's last part), LOW 1 (a substitution, a brace list,
    a split value, `$@`, xargs), LOW 2 (an unreadable worktree list refused) and NIT 1 (a copy reads its first name);
    and a function's body, read at last. Each case of REF_CASES, as the probe judged it."""
    import importlib.util
    monkeypatch.delenv("N", raising=False)      # `a$N` is a name that cannot be read (#2427, NOTE 3)
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    rg.REFS = {"refs/tags/known-good": "ex-operator", "refs/tags/alpha-rc*": "ex-operator",
               "refs/tags/demo-good": "ex-demo-operator"}
    rg.MAIN_REF = "refs/heads/main"           # guard.main
    rg.WORKTREES = {"/work/book-builder": "ex-builder", "/work/book-verifier": "ex-verifier"}
    states = {"attached": [("/work/book", "refs/heads/main"), ("/work/book-builder", "refs/heads/builder-x"),
                           ("/work/book-verifier", "refs/heads/verifier")],
              "main-detached": [("/work/book", None), ("/work/book-builder", "refs/heads/builder-x"),
                                ("/work/book-verifier", "refs/heads/verifier")],
              "main-detached-alone": [("/work/book", None), ("/work/book-builder", "refs/heads/builder-x")],
              "detached": [("/work/book", "refs/heads/main"), ("/work/book-builder", None),
                           ("/work/book-verifier", "refs/heads/verifier")],
              "unreadable": None, "headless": "headless"}
    norm = lambda p: os.path.normpath(p) + "/"
    ours = lambda p: norm(p).startswith(("/work/book/", "/work/book-"))
    is_main = lambda p: norm(p).startswith("/work/book/") and "/work/book/.git" not in p
    wrong = []
    for refused, role, cwd, cmd, state in REF_CASES:
        listing = states[state] if state != "headless" else states["attached"]     # headless: git cannot say HEAD
        rg._checked_out = lambda where, s=listing: s
        rg._head = lambda where, s=listing, h=state == "headless": None if s is None or h else next(
            ((b or "HEAD") for p, b in s if norm(where).startswith(p + "/")), None)
        why = rg.refusal(role, cmd, cwd, main_tree=is_main, read={}.get, project_tree=ours, guarded=ours)
        if bool(why) != refused:
            wrong.append((role, cmd, state, why))
    assert not wrong, wrong


def test_a_ref_s_owner_is_read_from_git_in_a_real_repository(tmp_path):
    """notes/PLAN-PROTECTED-REFS.md, with git itself (no fake): main's branch read from the main clone, and the branch
    checked out in a role's worktree read as that role's - from the worktree and from the main clone."""
    import importlib.util
    import subprocess
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    main, wt = tmp_path / "book", tmp_path / "book-builder"
    git = lambda *a, cwd=main: subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True)
    main.mkdir()
    git("init", "-q", "-b", "trunk")
    for i in (1, 2):
        (main / "f").write_text(str(i))
        git("add", "f")
        git("-c", "user.name=x", "-c", "user.email=x@example.org", "commit", "-qm", f"c{i}")
    git("worktree", "add", "-q", str(wt), "-b", "builder-x")
    rg.WORKTREES = {os.path.realpath(str(wt)): "ex-builder"}
    rg.REFS = {}
    no = lambda role, cmd, cwd: rg.refusal(role, cmd, str(cwd), main_tree=lambda p: False, read={}.get,
                                           project_tree=lambda p: False, guarded=lambda p: True)
    assert "refs/heads/trunk, main's branch" in no("ex-builder", "git update-ref refs/heads/trunk HEAD~1", wt)
    assert no("ex-operator", "git update-ref refs/heads/trunk HEAD~1", wt) is None
    assert "ex-builder's worktree" in no("ex-verifier", "git branch -m builder-x other", main)
    assert "refs/heads/builder-x" in no("ex-verifier", f"git -C {wt} update-ref HEAD HEAD~1", main)
    assert no("ex-builder", "git branch -m builder-x builder-y", wt) is None
    assert no("ex-builder", "git update-ref HEAD HEAD~1", wt) is None
    # girsa-verifier's LOW 2 on 110415f: the worktree's own git dir, named from outside every tree
    admin = main / ".git" / "worktrees" / "book-builder"
    for cmd in (f"git --git-dir={admin} reset --soft HEAD~1", f"GIT_DIR={admin} git reset --soft HEAD~1"):
        assert "ex-builder's worktree" in no("ex-verifier", cmd, tmp_path), cmd
        assert no("ex-builder", cmd, tmp_path) is None, cmd


def test_the_role_guard_lets_a_role_land_through_land_py_only_as_itself():
    """The reviewer, 2026-10-26, Board #86 A (girsa-verifier's MEDIUM 1 on the landing script's plan): tools/land.py runs
    git add, commit and merge as Python subprocesses the guard never sees, and takes the role as its second word. So
    the guard refuses (1) a `land.py commit` or `land.py land` naming a role other than the session's, (2) a command
    that sets MISHMERET_ROLE or CLAUDE_CODE_AGENT, the variables land.py reads for the role, and (3) `land.py commit` in the main tree for
    any session but the operator's. land.py's other subcommands, and the words in quotes or a heredoc, are not
    commands. Placeholder paths; the main tree is a fake predicate."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    main = lambda p: os.path.normpath(p).startswith("/work/book") and "/work/book-" not in os.path.normpath(p)
    scripts = {"/work/book-builder/l.sh": "python3 tools/land.py land ex-operator code\n"}
    no = lambda role, cmd, cwd="/work/book-builder": rg.refusal(role, cmd, cwd, main_tree=main, read=scripts.get)
    # (1) as itself, from its worktree: runs; under another role's name, in any form: refused
    for fine in ("python3 tools/land.py land ex-builder code", "./venv/bin/python tools/land.py commit ex-builder "
                 "code -F m.txt a.py", "R=ex-builder; python3 tools/land.py land $R notes",
                 "cd /work/book-builder && tools/land.py land ex-builder code"):
        assert no("ex-builder", fine) is None, fine
    for other in ("python3 tools/land.py land ex-operator code", "python3 tools/land.py commit ex-verifier notes "
                  "-F m.txt a.md", "R=ex-operator; python3 tools/land.py land $R code", "tools/land.py land",
                  "true && /work/book/tools/land.py commit ex-ui-steward code -F m a.py", "bash l.sh",
                  'bash -c "python3 tools/land.py land ex-operator code"'):
        why = no("ex-builder", other)
        assert why and "only as itself" in why, other
    assert "only as itself" in no(rg.NO_ROLE, "python3 tools/land.py land ex-builder code")
    # (1b) board.py's send and ask (notes/PLAN-TEST-AUDIT-CODE.md item 7): a verdict there lets code land, so naming
    # another role is refused as land.py's is - in any form; its other verbs, and words in quotes, are not commands
    for fine in ("python3 .claude/board/board.py send --role ex-builder --to ex-verifier --text-file m.txt",
                 "python3 .claude/board/board.py ask --role=ex-builder --question 'placeholder?'",
                 "R=ex-builder; python3 .claude/board/board.py send --role $R --to ex-operator --text x",
                 "python3 .claude/board/board.py inbox --role ex-operator",
                 "python3 .claude/board/board.py hold --role ex-operator --why x",
                 "python3 .claude/board/board.py send --help",
                 "echo 'board.py send --role ex-verifier' > notes.md",
                 # V172 NIT 1: a quoted text's words are no option
                 "python3 .claude/board/board.py send --role ex-builder --to ex-verifier --text 'a note on --role "
                 "ex-verifier'", 'python3 .claude/board/board.py send --role "ex-builder" --to ex-verifier --text x',
                 # #442 MEDIUM 1's fix: the words as the shell gives them, the fine forms kept
                 "python3 .claude/board/board.py send --role='ex-builder' --to ex-verifier --text \"it's\"",
                 "python3 .claude/board/board.py send \\\n  --role ex-builder --to ex-verifier --text x",
                 "python3 .claude/board/board.py send --role \\\n  ex-builder --to ex-verifier --text x",   # #453 LOW 2, j5
                 "grep -n 'board.py' notes.md", 'echo "board.py send --role ex-verifier"'):
        assert no("ex-builder", fine) is None, fine
    for other in ("python3 .claude/board/board.py send --role ex-verifier --to ex-builder --text-file v.txt "
                  "--verdict 'READY TO LAND' --head 0123", "board.py ask --role=ex-operator --question x",
                  "V=ex-verifier; python3 /work/book/.claude/board/board.py send --role $V --to ex-builder --text x",
                  "env -u CLAUDE_CODE_AGENT python3 .claude/board/board.py send --role ex-verifier --to ex-builder "
                  "--text x", 'bash -c "python3 .claude/board/board.py send --role ex-verifier --to ex-builder --text x"',
                  "python3 .claude/board/board.py send --role 'ex-verifier' --to ex-builder --text 'a note'",
                  # #442 MEDIUM 1: a quoted or escaped --role is the shell's --role
                  'board.py send "--role" ex-verifier --text x', "board.py send '--role' ex-verifier --text x",
                  "board.py send --'role' ex-verifier --text x", "board.py send --ro\\le ex-verifier --text x",
                  "board.py send \\--role ex-verifier --text x", 'board.py send "--role=ex-verifier" --text x',
                  'board.py send --role""=ex-verifier --text x', 'board.py ask "--role" ex-operator --question x',
                  "R=--role; board.py send $R ex-verifier --text x",
                  # #453 MEDIUM 1: board.py's path quoted is the shell's board.py
                  'python3 ".claude/board/board.py" send --role ex-verifier --to ex-builder --text x',
                  "python3 '.claude/board/board.py' ask --role ex-operator --question x",
                  # notes/PLAN-MISS-ROWS.md (the verifier's MEDIUM 1): a miss row is written only as oneself
                  "python3 .claude/board/board.py miss --role ex-verifier --of ex-builder --at #3 --rule none "
                  "--text-file m.txt", "env -u CLAUDE_CODE_AGENT python3 .claude/board/board.py miss --role "
                  "ex-operator --reviewers --of ex-builder --at #3 --rule none --text-file m.txt"):
        why = no("ex-builder", other)
        assert why and "[land-role]" in why and "sends, asks and writes a miss only as itself" in why, other
    assert no("ex-verifier", "python3 .claude/board/board.py send --role ex-verifier --to ex-builder --text x") is None
    assert no("ex-builder", "python3 .claude/board/board.py miss --role ex-builder --rule none --text-file m.txt") \
        is None, "a miss written as oneself"
    # (2) setting either variable land.py reads (config.session_role: MISHMERET_ROLE, else Claude Code's), in any form
    for var in ("CLAUDE_CODE_AGENT", "MISHMERET_ROLE", "MISHMERET_LANDING"):     # the last, land.py's token (item 5)
        for sets in (f"{var}=ex-operator python3 tools/land.py land ex-operator code", f"export {var}=ex-operator",
                     f"{var}+=ex-operator python3 x.py", f"export {var}+=x",           # V172 LOW 1
                     f"env {var}=ex-operator python3 x.py", f"X=1 {var}=ex-builder python3 tools/land.py land ex-builder code",
                     # #442 LOW 1: quoted or escaped, as the shell reads it
                     f'env "{var}=ex-operator" python3 x.py', f'export "{var}=x"', f"env '{var}=x' python3 x.py",
                     f"export {var}\\=x", f'env -u X "{var}=x" python3 x.py', f'cd /tmp && export "{var}=x"',
                     # #453 LOW 2: past an option (j1) and past an assignment (j2)
                     f'env -i "{var}=x" python3 x.py', f'declare -x "{var}=x"', f'env A=1 "{var}=x" python3 x.py'):
            for role in ("ex-builder", "ex-operator"):
                why = no(role, sets)
                assert why and f"may not set {var} -" in why, (role, sets)
        for fine in (f'echo "{var}=x"', f"grep -n '{var}=' notes.md", f"printf '%s\\n' '{var}=a' > cases.txt",
                     f"cat > t.py <<'EOF'\n  env=dict(env0, {var}=\"ex-operator\")\nEOF\npython3 t.py"):   # a heredoc's body
            assert no("ex-builder", fine) is None, fine
    # (3) a commit through land.py in the main tree: the operator's alone
    assert "operator's alone" in no("ex-builder", "python3 tools/land.py commit ex-builder code -F m a.py",
                                    cwd="/work/book")
    assert no("ex-operator", "python3 tools/land.py commit ex-operator code -F m a.py", cwd="/work/book") is None
    assert no("ex-builder", "python3 tools/land.py land ex-builder code", cwd="/work/book") is None   # a landing
    # what is not a land.py commit or land is not refused
    for fine in ("python3 tools/land.py gate --set landing", "python3 tools/land.py check-conflict a.py",
                 'grep -n "land.py commit ex-operator" x.md', "cat tools/land.py",
                 "git commit -q -F - <<'M'\nland.py land ex-operator code; CLAUDE_CODE_AGENT=x\nM\n",
                 "echo $CLAUDE_CODE_AGENT", "echo $MISHMERET_ROLE", "env -u MISHMERET_ROLE python3 x.py",
                 "echo ${MISHMERET_ROLE}=x"):
        assert no("ex-builder", fine) is None, fine


def test_the_role_guard_sends_every_commit_and_landing_in_this_repository_through_land_py():
    """The reviewer, 2026-10-26: "add the extra guard" (the landing plan's section 6). In this repository - its main
    clone or a linked worktree, never a copy or a corpus root - `git commit` is refused for every role, the operator
    too, and `git merge` in the main tree (a landing), but `--abort`: tools/land.py does both, with the lane check, the
    gate and the hold. A worktree's own merge (bringing main in) runs; a session with no role keeps its commits in a
    worktree. And the operator's other ways to a commit on main (Board #87 A). Placeholder paths; fake predicates."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    main = lambda p: os.path.normpath(p) in ("/work/book", "/work/root")
    project = lambda p: os.path.normpath(p).startswith("/work/book")       # the main clone and its worktrees
    scripts = {"/work/book-builder/c.sh": "git commit -q -m x\n"}
    no = lambda role, cmd, cwd: rg.refusal(role, cmd, cwd, main_tree=main, read=scripts.get, project_tree=project)
    for role in ("ex-operator", "ex-builder"):
        for cmd, cwd in (("git commit -m x", "/work/book-builder"), ("git commit --amend --no-edit", "/work/book-builder"),
                         ("git -C /work/book-builder commit -m x", "/tmp"), ("bash c.sh", "/work/book-builder"),
                         ("git -C /work/book merge --ff-only builder", "/work/book-builder")):
            why = no(role, cmd, cwd)
            assert why and "`land.py " in why, (role, cmd)
    assert "`land.py commit ROLE" in no("ex-operator", "git commit -m x", "/work/book")
    assert "`land.py land ROLE" in no(rg.NO_ROLE, "git -C /work/book merge --ff-only x", "/work/book-x")
    for fine, cwd in (("git commit -m x", "/work/copy"), ("git -C /work/root commit -m x", "/work/book"),
                      ("git merge --ff-only main", "/work/book-builder"), ("git merge --abort", "/work/book"),
                      ("git commit-tree t -m x", "/work/book-builder"), ('echo "git commit -m x"', "/work/book")):
        assert no("ex-operator", fine, cwd) is None, fine
    assert no(rg.NO_ROLE, "git commit -m x", "/work/book-x") is None      # a one-off session, in its worktree
    # Board #87 A (girsa-verifier's LOW): the other commands that make a commit on main are refused to the operator in
    # the main tree too, each one's --abort apart; in a worktree, a copy or a corpus root they run
    for verb in ("revert --no-edit HEAD", "cherry-pick abc", "am p.mbox", "rebase main", "commit-tree t -m x",
                 "update-ref refs/heads/b HEAD"):
        assert "no gate saw" in no("ex-operator", "git " + verb, "/work/book"), verb
        for cwd in ("/work/book-operator", "/work/copy", "/work/root"):
            assert no("ex-operator", "git " + verb, cwd) is None, (verb, cwd)
    for fine in ("git rebase --abort", "git cherry-pick --abort", "git am --abort", "git revert --abort"):
        assert no("ex-operator", fine, "/work/book") is None, fine


def test_the_guard_alone_lets_git_commit_and_merge_be_and_keeps_every_other_rule(tmp_path):
    """notes/PLAN-GUARD-ONLY.md: a project that takes the guard alone - six fields, no landing part, its config in
    `.mishmeret/config.json`, found with no MISHMERET_CONFIG (CLAUDE_PROJECT_DIR the project, as the hook runs). `git
    commit` and a landing `git merge` are not sent through land.py: the operator commits and merges in the main clone as
    git does (item 3). Every other rule stands: the main clone the operator's, a push not the builder's and never a
    delete, a foreign repository no role's, the stash, a check whose failure cannot stop the commit, the live tmux
    server the reviewer's (no roles' session to name); and the role is the hook input's alone - MISHMERET_ROLE in the
    hook's own environment makes no session a role (girsa-architect's Q7)."""
    import subprocess as sp
    from conftest import minimal_config
    book, other = tmp_path / "book", tmp_path / "other"
    for repo in (book, other):
        sp.run(["git", "init", "-q", str(repo)], check=True)
    (book / ".mishmeret").mkdir()
    (book / ".mishmeret" / "config.json").write_text(json.dumps(minimal_config(
        guard={"foreign": [str(other)], "checks": ["pytest"], "refs": {"refs/tags/stage": "ex-operator"}})),
        encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MISHMERET_", "CLAUDE_"))}
    env["CLAUDE_PROJECT_DIR"] = str(book)

    def hook(role, cmd, **more):
        event = {"tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": str(book),
                 **({"agent_type": role} if role else {})}
        out = sp.run([sys.executable, os.path.join(PKG, "role_guard.py")], input=json.dumps(event), capture_output=True,
                     text=True, env=dict(env, **more))
        assert out.returncode in (0, 2), out.stderr
        return out.stderr if out.returncode else None
    for fine in ("git commit -q -m x", "git merge --ff-only builder-x", "git push origin main", "git tag -f v1",
                 "pytest -q && git commit -q -m x", "git rebase main", "git cherry-pick abc"):
        assert hook("ex-operator", fine) is None, (fine, hook("ex-operator", fine))
    for role, cmd, said in (
            ("ex-builder", "git commit -q -m x", "the operator's alone"),
            ("ex-builder", "git push origin main", "pushing is the operator's (ex-operator)"),
            ("ex-operator", "git push origin --delete b", "never pushes --all, --mirror, a force or a delete"),
            ("ex-operator", f"git -C {other} commit -q -m x", "a repository no role of this project changes"),
            ("ex-operator", "git stash", "`git stash` in this repository"),
            ("ex-operator", "pytest -q | tail -3; git commit -q -m x", "cannot stop `git commit`"),
            ("ex-operator", "tmux kill-server", "the live server is the reviewer's to stop"),
            (None, "git commit -q -m x", "the operator's alone")):
        why = hook(role, cmd)
        assert why and said in why, (role, cmd, why)
    why = hook(None, "git commit -q -m x", MISHMERET_ROLE="ex-operator", CLAUDE_CODE_AGENT="ex-operator")
    assert why and "the operator's alone" in why, why
    # NO BOARD, NO BOARD WORDS (notes/PLAN-PROJECT-SETUP.md, item 3): a refusal asks the owner, never names a REQUEST -
    # the role guard's and the ref hook's alike (one switch, role_guard.ask)
    # nor a HANDOFF: the main tree's two refusals, its commit and a file tool's write (girsa-verifier's LOW 1 on 26589c0)
    write = {"tool_name": "Write", "tool_input": {"file_path": str(book / "x.md"), "content": "x"}, "cwd": str(book),
             "agent_type": "ex-builder"}
    wrote = sp.run([sys.executable, os.path.join(PKG, "role_guard.py")], input=json.dumps(write), capture_output=True,
                   text=True, env=env)
    for why, said in ((hook("ex-builder", "git push origin main"), "ask ex-operator (its session, or the reviewer"),
                      (hook("ex-operator", f"git -C {other} commit -q -m x"), "ask its own roles"),
                      (hook("ex-builder", "git commit -q -m x"), "or ask ex-operator (its session"),
                      (wrote.returncode == 2 and wrote.stderr, "or ask ex-operator (its session")):
        assert why and said in why and "REQUEST" not in why and "HANDOFF" not in why, why
    sp.run(["git", "-C", str(book), "-c", "user.name=placeholder", "-c", "user.email=placeholder@example.org", "commit",
            "-q", "--allow-empty", "-m", "x"], check=True)
    probe = ("import sys, ref_hook\nhead = ref_hook._git(sys.argv[1], 'rev-parse', 'HEAD').stdout.strip()\n"
             "print(ref_hook.refusal('ex-builder', [('0' * 40, head, 'refs/tags/stage')], sys.argv[1]))")
    out = sp.run([sys.executable, "-c", probe, str(book)], cwd=PKG, capture_output=True, text=True, env=env)
    assert "ex-builder may not move refs/tags/stage" in out.stdout and "ask ex-operator" in out.stdout \
        and "REQUEST" not in out.stdout, (out.stdout, out.stderr)
    # with the Board, the Board's words (the placeholder project's config has it)
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    assert "send ex-operator a LANDED or a REQUEST" in rg.refusal("ex-builder", "git push origin b", "/work/book-builder",
                                                                  main_tree=lambda p: False, read=lambda p: None)
    assert "or send ex-operator a HANDOFF" in rg.edit_refusal("ex-builder", "/work/book/x.md", main_tree=lambda p: True)


def test_the_role_guard_refuses_a_check_whose_failure_cannot_stop_the_commit_after_it():
    """The reviewer, 2026-10-13: "this issue keeps biting us" - a check piped through tail before a commit or merge
    (621d4699 committed over a FAIL; on 2026-10-13 a FAIL went on to `git merge`). Refused for every role: a check whose
    failure cannot stop a commit, merge, push or tag later in the same command; allowed where its own status is used.
    And `bash -c` inside a heredoc body is words (the guard refused its own probe). Placeholder commands."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    no = lambda cmd: rg.check_status_refusal(cmd, "/work/elsewhere", read=lambda p: None)
    for refused in ("python3 tools/check_lane.py r --doc-only | tail -1\ngit merge --ff-only b",     # the incident
                    "./venv/bin/python tools/check_lane.py r --doc-only; git commit -m x",
                    "venv/bin/python -m pytest tests -q | tail -3 && git commit -m x",
                    "set -e\npytest -q && echo PASS\ngit merge --ff-only b",
                    "pytest -q || true; git push origin x:refs/heads/y",
                    "if venv/bin/python tools/check_lane.py r | tail -1; then git commit -m x; fi",
                    "bash -c 'pytest -q | tail -1; git commit -m x'", "set -e\nset +e\npytest -q\ngit commit -m x",
                    "pytest -q | tail -1; rc=$?; [ $rc = 0 ] || exit 1\ngit commit -m x"):
        why = no(refused)
        assert why and "cannot stop" in why, refused
    assert "(in the script land.sh)" in rg.check_status_refusal(
        "bash land.sh", "/work/elsewhere", read=lambda p: "pytest -q | tail -1\ngit merge --ff-only b\n")
    for fine in ("set -e\n./venv/bin/python tools/check_lane.py r --doc-only\ngit commit -q -F - <<'MSG'\nx | tail\nMSG\n",
                 "if ! ./venv/bin/python tools/check_lane.py r; then echo failed; git reset -q; exit 1; fi\ngit commit -m x",
                 './venv/bin/python tools/check_lane.py r || { echo "failed"; git reset -q; exit 1; }\ngit commit -m x',
                 "pytest -q && git commit -m x", "set -o pipefail; set -e; pytest -q | tail -3; git commit -m x",
                 "pytest -q | tail -3", "git log | grep pytest; git commit -m x", "echo 'pytest | tail; git commit'",
                 "pytest -q > o 2>&1; rc=$?; [ $rc -eq 0 ] || exit 1\ngit commit -m x",
                 'pytest -q 2>&1 | tail -1\n[ "${PIPESTATUS[0]}" = 0 ] || exit 4\ngit commit -m x',
                 "venv/bin/python - <<'EOF'\nx = \"bash -c 'pytest | tail -1; git commit -m x'\"\nEOF\n"):
        assert no(fine) is None, fine
    # the same heredoc is words for the push check too
    assert rg.refusal("ex-builder", "venv/bin/python - <<'EOF'\nx = \"bash -c 'git push origin b'\"\nEOF\n",
                      "/work/elsewhere", main_tree=lambda p: False, read=lambda p: None) is None
    src = open(os.path.join(PKG, "role_guard.py"), encoding="utf-8").read()
    assert "or check_status_refusal(command, cwd)" in src, "main() asks the check of every role"


def test_the_role_guard_refuses_a_check_or_script_piped_into_another_command():
    """Board #66 A (2026-10-20; the reviewer: "i keep seeing agents messing up by picking up tail's exit status. how do
    we fix that properly for all?"): a check or a shell script anywhere but last in a pipe is refused for every role -
    the status a session sees is the last command's - unless pipefail is on or PIPESTATUS is read next. Any other pipe
    is untouched. Placeholder commands."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    no = lambda cmd: rg.piped_check_refusal(cmd, "/work/elsewhere", read=lambda p: None)
    for refused in ("pytest -q | tail -1", "bash commit.sh | tail -6", "./land.sh 2>&1 | tee log",
                    "venv/bin/python -m pytest tests -q 2>&1 | grep passed", "python3 tools/check_draft.py d.txt | head",
                    "bash -c 'pytest -q | tail -1'", "set -o pipefail\nset +o pipefail\npytest -q | tail -1",
                    # girsa-verifier's LOW on 8ac9341b: a python by a variable, a group, a bash -c argument piped
                    "PY=venv/bin/python; $PY -m pytest x | tail -1", '"$PY" -m pytest x | tail -1',
                    "{ pytest x; } | tail -1", 'bash -c "pytest x" | tail -1'):
        why = no(refused)
        assert why and "reads as a pass" in why, refused
    assert "(in the script land.sh)" in rg.piped_check_refusal("bash land.sh", "/work/elsewhere",
                                                                read=lambda p: "pytest -q | tail -1\n")
    for fine in ("git log | head", "pytest -q > o 2>&1; echo rc=$?; tail o", "set -o pipefail; pytest -q | tail -1",
                 "pytest -q | tail -1; echo ${PIPESTATUS[0]}", "grep pytest f | head", "cat x.sh | head",
                 "echo 'pytest | tail'", "ls *.sh | head", "venv/bin/python - <<'EOF'\nx = 'pytest | tail'\nEOF\n",
                 "{ git log; } | head", 'bash -c "git log" | head', '"$PY" script.py | tail', '"$EDITOR" f | head',
                 'bash -c "pytest x" || exit 1'):
        assert no(fine) is None, fine
    src = open(os.path.join(PKG, "role_guard.py"), encoding="utf-8").read()
    assert "or piped_check_refusal(command, cwd)" in src, "main() asks it of every role"


def test_the_role_guard_refuses_a_time_typed_ahead_of_the_clock():
    """The reviewer, 2026-10-13, Q&A #8, "go 1 and 2": times typed ahead of the clock kept putting an effect before its
    cause ("we're wasting time on this class of mistake"). Refused for every role: today's date followed by a time later
    than the clock (a minute's grace), any time of a range after it, or a minute left as x - in a document a file tool
    writes, a Board post (its --answer-file / --body-file too) or a commit message. Allowed: a past time, another day, a
    plan's time without the date, an ISO stamp with its offset read as that instant. Placeholder dates and texts."""
    import importlib.util
    from datetime import datetime, timedelta, timezone
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    now = datetime(2030, 1, 2, 15, 34, 20, tzinfo=timezone(timedelta(hours=3)))
    for refused in ("updated 2030-01-02 15:36", "[2030-01-02 14:43-15:40, x]", "2030-01-02, 16:00",
                    "2030-01-02 15:3x", "2030-01-02 07:40 to 15:50", "2030-01-02T13:00:00+00:00"):
        assert rg.future_time_refusal(refused, now), refused
    for fine in ("updated 2030-01-02 15:35", "[2030-01-02 14:43-15:01]", "2030-01-01 23:59", "from 18:00",
                 "2030-01-02T12:26:16+00:00", "2030-01-02", ""):
        assert rg.future_time_refusal(fine, now) is None, fine
    # an x minute with no date is refused too (Board #51 A, 2026-10-18: "19:1x" in a Board corner got through)
    for refused in ("my corner at 19:1x", "read 14:xx by the clock", "(9:0X)"):
        assert rg.future_time_refusal(refused, now), refused
    for fine in ("s[1:x]", "0x1F", "a 2:1 ratio", "1:xy"):
        assert rg.future_time_refusal(fine, now) is None, fine
    # only the lines a file tool adds: an old line kept by an edit, or by a file written whole, is not judged again
    old, slip = "[08:2" + "x, an old entry]\n", "at 19:1" + "x\n"
    assert rg.time_refusal("Edit", {"file_path": "x/N.md", "old_string": old, "new_string": old + "new line\n"}, "/w") is None
    assert rg.time_refusal("Write", {"file_path": "x/N.md", "content": old + "new line\n"}, "/w", read=lambda p: old) is None
    assert rg.time_refusal("Write", {"file_path": "x/N.md", "content": old + slip}, "/w", read=lambda p: old)
    # which calls are read: documents, Board posts and their files, commit messages - not code, not other commands
    today = datetime.now().astimezone()
    ahead = (today + timedelta(minutes=30)).strftime("%Y-%m-%d %H:%M") if today.hour < 23 else None
    if ahead:      # the real clock: 30 minutes ahead stays today unless the test runs in the day's last half hour
        assert rg.time_refusal("Edit", {"file_path": "x/NOTES.md", "new_string": f"done {ahead}"}, "/w")
        assert rg.time_refusal("Write", {"file_path": "x/draft.txt", "content": f"sent {ahead}"}, "/w")
        assert rg.time_refusal("Edit", {"file_path": "x/code.py", "new_string": f"# {ahead}"}, "/w") is None
        assert rg.time_refusal("Bash", {"command": f"git commit -m 'landed {ahead}'"}, "/w")
        assert rg.time_refusal("Bash", {"command": "python3 .claude/board/board.py qa --answer-file $S/a.md",
                                        }, "/w", read=lambda p: f"updated {ahead}")
        assert rg.time_refusal("Bash", {"command": f"echo {ahead}"}, "/w") is None
        # a command that writes a document (girsa-verifier's LOW on 19170cc1); reading one, or writing data, runs
        for writes in (f"cat >> design-study/NOTES.md <<'EOF'\nentry {ahead}\nEOF", f"sed -i '' 's/a/{ahead}/' NOTES.md",
                       f"python3 -c \"open('NOTES.md','a').write('{ahead}')\"", f"echo {ahead} | tee -a x.txt"):
            assert rg.time_refusal("Bash", {"command": writes}, "/w"), writes
        for reads in (f"grep '{ahead}' NOTES.md", f"echo {ahead} > out.json"):
            assert rg.time_refusal("Bash", {"command": reads}, "/w") is None, reads
    src = open(os.path.join(PKG, "role_guard.py"), encoding="utf-8").read()
    assert 'why = time_refusal(tool, event.get("tool_input") or {}' in src, "main() asks it of every role and tool"


def test_the_time_check_reads_a_message_files_minus_f_alone_and_a_binary_file_as_none(tmp_path):
    """Message #86 (Girsa's #82): a command naming the Board script with `git grep -F <a venv's python>` anywhere, even
    quoted in a heredoc, stopped the guard - [guard-fault], UnicodeDecodeError - since the time check read every `-F`'s
    word as a UTF-8 file. Now `-F` is read after git commit or tag or land.py commit alone, and a file not UTF-8 as none.
    Message #96: each of board.py's message files is read, --text-file and --summary-file too."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    binary = tmp_path / "python"
    binary.write_bytes(b"\xcf\xfa\xed\xfe\x07\x00\x00\x01")
    assert rg._read(str(binary)) is None
    board = "python3 .claude/board/board.py"
    for cmd in (f"git grep -F {binary} && {board} inbox", f"git commit -F {binary}", f"git tag -a v1 -F {binary}",
                f"{board} send --to r --body-file - <<'EOF'\nrun git grep -F {binary} first\nEOF"):
        assert rg.time_refusal("Bash", {"command": cmd}, "/w") is None, cmd
    for cmd, read in (("git commit -q -F m.txt",["/w/m.txt"]), ("git -C /w/b commit -F /s/m.txt", ["/s/m.txt"]),
                      ("git tag -a v1 -F /s/m.txt", ["/s/m.txt"]),
                      (f"python3 .claude/land.py commit r code -F /s/m.txt --tests t; {board} inbox", ["/s/m.txt"]),
                      (f"{board} qa 4 --answer-file /s/a.md", ["/s/a.md"]),
                      (f"grep -F -f /s/x.md n.md; {board} inbox", []), (f"git grep -F /s/x.md && {board} inbox", []),
                      (f"tmux list-panes -F '#{{pane_id}}'; {board} inbox", []),
                      ("awk -F , '{print $1}' /s/x.txt; git commit -m done", []),
                      ("git commit -m done && git grep -F /s/x.md", []),
                      ("git commit -q \\\n  -F /s/m.txt", ["/s/m.txt"]),             # V78 NOTE 1: two lines, one command
                      ("git commit -m done \\\n  && git grep -F /s/x.md", []),
                      # #96: every board.py message file - send's --text-file and finished's --summary-file had been
                      # missed - and a prefix argparse takes for one; `--text "..."` names no file
                      (f"{board} send --role r --to s --text-file /s/t.txt", ["/s/t.txt"]),
                      (f"{board} send --role r --to s --text-file=/s/t.txt", ["/s/t.txt"]),
                      (f"{board} finished --role r --summary-file /s/f.md", ["/s/f.md"]),
                      (f"{board} send --role r --to s --text-f /s/t.txt", ["/s/t.txt"]),
                      (f"{board} finished --role r --summary- /s/f.md", ["/s/f.md"]),
                      (f"{board} send --role r --to s --text /s/t.txt", [])):
        got = []
        rg.time_refusal("Bash", {"command": cmd}, "/w", read=lambda p: got.append(p) or "")
        assert got == read, (cmd, got)


def _boards(**over):
    """A placeholder Boards' state for id_ahead_refusal: name -> (last message, last item, messages); None is this
    project's. Ex2 and Tiny are two other projects."""
    boards = {None: (1000, 50, 1000), "Ex2": (5000, 300, 5000), "Tiny": (190, 9, 190)}
    boards.update(over)
    return lambda name: boards[name]


def test_an_id_written_ahead_of_its_boards_record_is_refused():
    """Rule reach 1a (notes/PLAN-ID-AHEAD.md; mishmeret-architect's notes/design/rule-reach-2026-12-16.md and #1242;
    mishmeret-verifier's #1245): a `#N` written ahead of its Board's record - by 1 to 20, on a Board past 200 messages -
    is refused. Its Board is this project's, or another project's when that project's name stands as a word just
    before it (the nearest of two); an item after `Board`, `item`, `decision` or `question`. Placeholder Boards."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    others = ["Ex2", "Tiny"]

    def no(text, **over):
        return rg.id_ahead_refusal(text, _boards(**over), others)
    for refused in ("sent as #1001", "#1020 to the verifier", "told (#1001?)", "Board #51", "the decision #70",
                    "Ex2 #5001", "Ex2's #5020", "ex2: #5003", "SENT #999 and #1001"):
        assert no(refused), refused
    for fine in ("#1000", "#999", "#1021", "#5001", "Board #71", "Board #50", "#51", "Ex2 #5021", "Ex2 #4999",
                 "issue#1001", "&#1001;", "##1001", "#1001a", "1001"):
        assert no(fine) is None, fine
    # ITS BOARD BY A NAME AS A WORD: not a path's part, nor a role's - a role named may be the receiver or the sender
    # (#1242 Q1). THE RULE'S KNOWN MISS (condition 3): a role-named slip on another Board is let through
    for own in (".ex2/board.py list #5001", "ex2/x #5001", "ex2-builder #5001", "through ex2-builder, Board #301",
                "notes/ex2 #5001"):
        assert no(own) is None, own
    assert no("ex2-operator is told (#5001)") is None, "the known miss: a role's name does not name its Board"
    # THE NAME JUST BEFORE THE NUMBER (mishmeret-verifier's LOW 2 on 08b63e6): a name further back names no Board -
    # this project's own item #301 is not Ex2's, whose last item is #300
    for own in ("the move to Ex2 at step 4 (Board #301 A)", "Ex2 is told, #5001", "Ex2 main abc1234, LANDED #5001"):
        assert no(own) is None, own
    for other in ("Ex2 Board #301", "Ex2's Board #301", "Ex2's item #301"):
        assert no(other) and "Ex2's Board (its last item #300)" in no(other), other
    for other in ("Ex2 (#5001)", "Ex2 message #5001", "Ex2's message (#5001)"):     # mishmeret-architect's #1267
        assert no(other) and "Ex2's Board (its last message #5000)" in no(other), other
    # THE FLOOR: a Board of 200 messages refuses nothing; of 201, its slips
    assert no("Tiny #191", Tiny=(190, 9, 200)) is None
    assert no("Tiny #191", Tiny=(190, 9, 201))
    # THE NEAREST NAME (mishmeret-verifier's NIT 1): Ex2's #191 is far behind, Tiny's ahead by one
    tiny = {"Tiny": (190, 9, 201)}
    assert no("Ex2, not Tiny #191", **tiny) and "Tiny's Board" in no("Ex2, not Tiny #191", **tiny)
    assert no("Tiny, not Ex2 #191", **tiny) is None
    why = no("sent as #1001")
    assert "[id-ahead]" in why and "this project's Board (its last message #1000)" in why, why
    assert "send first" in why and "a search for a number goes in a call of its own" in why, why   # condition 2
    assert "another project's `<its name> #N` with its name just before it" in why, why   # LOW 2: the way around
    assert "item #50" in no("Board #51")
    # no Board, or one that cannot be read: nothing refused
    assert rg.id_ahead_refusal("sent as #1001", lambda name: (0, 0, 0), others) is None


def test_the_time_check_and_the_id_check_read_the_same_texts(tmp_path):
    """mishmeret-architect's condition 1 on notes/PLAN-ID-AHEAD.md (#1242): one gatherer of the texts the time check
    reads, both checks run on each - an Edit's added lines, a `board.py send --text-file`, a `git commit -F`, each with
    a time ahead of the clock and an id ahead of the Board, each refused by either alone. Placeholder Boards."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    slip = "19:1" + "x"                 # a minute left as x: the time check's, at any hour of the test's clock
    texts = {"time": f"done at {slip}", "id": "sent as #1001", "both": f"sent as #1001 at {slip}"}
    msg = tmp_path / "m.txt"
    board = "python3 .claude/board/board.py"
    for name, text in texts.items():
        msg.write_text(text + "\n", encoding="utf-8")
        calls = (("Edit", {"file_path": "x/NOTES.md", "old_string": "a", "new_string": "a\n" + text}),
                 ("Bash", {"command": f"{board} send --role r --to s --text-file {msg}"}),
                 ("Bash", {"command": f"git commit -F {msg}"}))
        for tool, given in calls:
            why = rg.time_refusal(tool, given, str(tmp_path), state=_boards(), others=["Ex2"])
            tag = {"time": "[time-x]", "id": "[id-ahead]", "both": "refused by the role guard ["}[name]
            assert why and tag in why, (name, tool, given, why)
    # an old line kept by an Edit is not this call's (Board #51 A): neither check judges it
    kept = {"file_path": "x/NOTES.md", "old_string": "sent as #1001", "new_string": "sent as #1001\nmore"}
    assert rg.time_refusal("Edit", kept, "/w", state=_boards(), others=["Ex2"]) is None
    # a Write judged by the lines the file did not hold
    assert rg.time_refusal("Write", {"file_path": "x/N.md", "content": "sent as #1001\nmore"}, "/w",
                           read=lambda p: "sent as #1001\n", state=_boards(), others=["Ex2"]) is None
    assert rg.time_refusal("Write", {"file_path": "x/N.md", "content": "more\nsent as #1001"}, "/w",
                           read=lambda p: "more\n", state=_boards(), others=["Ex2"])
    src = open(os.path.join(PKG, "role_guard.py"), encoding="utf-8").read()
    assert "future_time_refusal(text, now) or id_ahead_refusal(text, state, others)" in src, "one gatherer, both checks"


def test_the_id_check_reads_the_live_boards_and_stays_quiet_without_one(tmp_path, monkeypatch):
    """The id check's default state reads this project's Board through board.read_events (and another project's through
    config.other_project); with no Board, or another project's unreadable, nothing is refused and nothing faults. A
    placeholder project and Board of 201 messages and 3 items."""
    import importlib.util
    import config
    from conftest import write_project
    board_dir = tmp_path / "board"
    board_dir.mkdir()
    rows = [{"type": "message", "msg": n, "ts": "2026-01-01T00:00:00+00:00", "role": "ex-builder", "to": "ex-verifier",
             "text": "x"} for n in range(1, 202)]
    rows += [{"type": "item", "id": n, "ts": "2026-01-01T00:00:00+00:00", "role": "ex-builder", "title": "x"}
             for n in range(1, 4)]
    (board_dir / "board.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    cfg = write_project(tmp_path / "project")
    monkeypatch.setenv("MISHMERET_CONFIG", cfg)
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(board_dir))
    monkeypatch.setattr(config, "_LOADED", {})

    def guard():
        spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
        rg = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rg)
        return rg
    rg = guard()
    assert rg.id_ahead_refusal("sent as #202") and "message #201" in rg.id_ahead_refusal("sent as #202")
    assert rg.id_ahead_refusal("Board #4") and rg.id_ahead_refusal("sent as #201") is None
    assert rg.time_refusal("Bash", {"command": "git commit -m 'sent as #202'"}, "/w")
    # another project's Board that cannot be read: nothing refused, nothing faults
    assert rg.id_ahead_refusal("sent as #5", others=["Nowhere"]) is None
    assert rg.id_ahead_refusal("Nowhere #5", others=["Nowhere"]) is None
    (board_dir / "board.jsonl").unlink()
    assert guard().id_ahead_refusal("sent as #202") is None


def test_a_file_or_folder_in_a_hand_over_folder_is_the_reviewers_and_a_link_there_anyones(tmp_path):
    """Message #66, the Board #34: "A - A link may be re-pointed or removed by any role" (notes/PLAN-DOWNLOADS.md). In a
    hand-over folder (`guard.handover`, ~/Downloads), every role may read, make a new name, and re-point or remove a
    link; no role overwrites, moves or removes a file or a folder there, nor writes through a link onto one. A
    temporary folder stands for ~/Downloads."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    root = os.path.realpath(tmp_path)
    H, own, src, w = (os.path.join(root, n) for n in ("H", "own", "src", "w"))
    for d in (H, own, src, w, f"{H}/dir", f"{H}/real", f"{src}/dir", f"{own}/sub", f"{root}/fresh"):
        os.makedirs(d, exist_ok=True)
    for f in (f"{H}/theirs.txt", f"{H}/dir/notes.txt", f"{H}/real/report.pdf", f"{own}/draft.txt", f"{own}/report.pdf",
              f"{src}/theirs.txt", f"{src}/dir/notes.txt", f"{root}/fresh/new-name.txt"):
        open(f, "w").close()
    os.symlink(f"{own}/draft.txt", f"{H}/link")         # a hand-over: a link to a role's own draft
    os.symlink(f"{own}/sub", f"{H}/ownlink")            # a link to a role's own folder
    os.symlink(f"{H}/theirs.txt", f"{H}/tolink")        # a link to the reviewer's file there
    os.symlink(f"{H}/real", f"{H}/dirlink")             # a link to the reviewer's folder there (V90 LOW 1)
    os.symlink(H, f"{own}/dl")                          # a role's own link to the hand-over folder
    url = "https://example.org"
    refused = [f"ln -sf {own}/draft.txt {H}/theirs.txt", f"cp {own}/draft.txt {H}/theirs.txt", f"cp {src}/theirs.txt {H}/",
               f"mv {H}/theirs.txt {own}/", f"mv -n {H}/theirs.txt {H}/renamed.txt", f"rm -f {H}/theirs.txt",
               f"rm -r {H}/dir", f"rmdir {H}/dir", f"unlink {H}/theirs.txt", f"rm -rf {H}", f"mv {H} {own}/x",
               f"rm -r {H}/ownlink/", f"echo x > {H}/theirs.txt", f"echo x >> {H}/theirs.txt",
               f"echo x | tee -a {H}/theirs.txt", f"echo x > {H}/tolink", f"cp {own}/draft.txt {H}/tolink",
               f"curl -sSLo {H}/theirs.txt {url}/a", f"cd {H} && curl -O {url}/theirs.txt", f"cd {H} && curl -OJ {url}/x",
               f"wget -O {H}/theirs.txt {url}/a", f"rsync -a --delete {src}/ {H}/", f"cp -R {src}/dir {H}/",
               f"cp {own}/report.pdf {H}/dirlink", f"cd {H} && rm theirs.txt", f"bash -c 'rm {H}/theirs.txt'",
               f"rm {H}/$UNSET_NAME", f"rm {H}/*.txt", f"cp -R {src}/ {H}", f"timeout 9 rm {H}/theirs.txt",
               f"cd {H} && for f in theirs.txt; do ln -sf {own}/$f \"$f\"; done", f"cp -t {H} {src}/theirs.txt",
               f"rsync -a --delete {root}/fresh/ {H}/",      # new names alone: --delete removes the rest
               # V94 LOW 1: an in-place edit and truncate rewrite a file there
               f"sed -i '' 's/a/b/' {H}/theirs.txt", f"gsed -i 's/a/b/' {H}/tolink", f"perl -pi -e 's/a/b/' {H}/theirs.txt",
               f"ruby -i -pe 1 {H}/theirs.txt", f"truncate -s 0 {H}/theirs.txt",
               # rule reach 1b (the architect's #1441): Python's writes, each value and its readable start
               f"python3 - <<'EOF'\np = '{own}/x'\np = '{H}/theirs.txt'\nopen(p, 'w')\nEOF",
               f"python3 - <<'EOF'\nopen(f'{H}/{{\"theirs\"}}.txt', 'w')\nEOF"]
    fine = [f"ln -sf {own}/draft.txt {H}/link", f"ln -sfn {own} {H}/ownlink", f"rm -f {H}/link", f"rm {H}/tolink",
            f"ln -s {own}/draft.txt {H}/new", f"cp {own}/draft.txt {H}/new.txt", f"cp {H}/theirs.txt {own}/",
            f"cat {H}/theirs.txt", f"echo x > {H}/new.txt", f"echo x > {H}/link", f"mkdir {H}/newdir",
            f"cd {H} && for f in a b; do ln -sf {own}/$f \"$f\"; done", f"rm {own}/draft.txt", f"rm -rf {own}/sub",
            f"echo x 2>&1 >/dev/null", f"cd {H} && curl -O {url}/new.txt", f"rsync -a --delete {src}/ {w}/",
            f"cp -R {src}/ {w}", f"ls {H} > {w}/list.txt", f"git -C {w} rm -q x", f"echo 'rm {H}/theirs.txt'",
            f"cat <<'EOF' > {w}/n.md\nrm {H}/theirs.txt\nEOF", f"cp {own}/draft.txt {H}/dir",     # a new name in a folder
            f"ln -sfn {own}/report.pdf {H}/dirlink", f"rm {own}/dl",     # -n: the link itself; a link's name its own
            f"rsync -a {root}/fresh/ {H}/", f"sed 's/a/b/' {H}/theirs.txt", f"perl -ne print {H}/theirs.txt",
            f"sed -i '' 's/a/b/' {H}/link", f"truncate -s 0 {own}/draft.txt",      # reads; a link to a role's own draft
            f"python3 - <<'EOF'\nopen('{H}/new.txt', 'w')\nEOF",
            f"python3 - <<'EOF'\nimport sys\nopen(sys.argv[1], 'w')\nEOF",
            f"python3 - <<'EOF'\nopen(f'{H}/{{n}}.txt', 'w')\nEOF"]      # a readable start: 1b's policy, its part's
    for cmd in refused:
        assert rg.handover_refusal(cmd, w, (H,)), cmd
        assert rg.handover_refusal(cmd, w, ()) is None, cmd         # no hand-over folder: no rule
    for cmd in fine:
        assert rg.handover_refusal(cmd, w, (H,)) is None, cmd
    assert rg.content_refusal("Write", f"{H}/theirs.txt", (H,)) and rg.content_refusal("Edit", f"{H}/tolink", (H,))
    assert rg.content_refusal("Write", f"{H}/new.md", (H,)) is None and rg.content_refusal("Edit", f"{H}/link", (H,)) is None
    src_text = open(os.path.join(PKG, "role_guard.py"), encoding="utf-8").read()
    assert "or handover_refusal(command, cwd) or" in src_text, "check() asks it of every command"
    assert "content_refusal(tool, os.path.expanduser(path))" in src_text, "check() asks it of every file tool"


def _guard_module():
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard_keys", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    return rg


def test_a_sensitive_path_is_closed_to_every_session_by_the_file_whatever_its_spelling(tmp_path, monkeypatch):
    """The reviewer's "plan role-guards" (notes/PLAN-GUARD-KEYS.md; mishmeret-architect's conditions 1-4, V127's LOW 1):
    a path `guard.sensitive_paths` lists is refused to a command naming it - `~`, $HOME, ${HOME}, absolute, another
    case (the volume ignores it), a link, a glob word, a name after cd, an interpreter's text - and to a program reading a
    folder that holds it; ls and a bare find list names and pass. A temporary HOME holds dummy files."""
    rg = _guard_module()
    root = os.path.realpath(tmp_path)
    home, w = os.path.join(root, "home"), os.path.join(root, "w")
    for d in (f"{home}/.config/girsa", f"{home}/.config/other", w):
        os.makedirs(d)
    for f in (f"{home}/.claude.json", f"{home}/.config/girsa/placeholder-secret.json", f"{home}/.config/other/x.json"):
        open(f, "w").close()
    os.symlink(f"{home}/.claude.json", f"{w}/link")
    monkeypatch.setenv("HOME", home)
    listed = (f"{home}/.claude.json", f"{home}/.config/girsa/placeholder-secret.json", f"{home}/.absent.json")
    refused = ["cat ~/.ABSENT.json", "bash -c 'grep -r Bearer ~/.config'",   # an absent file by its name, case-folded
               "cat ~/.claude.json", "cat ~/.CLAUDE.JSON","cat $HOME/.claude.json", "cat ${HOME}/.claude.json",
               f"cat {home}/.claude.json", f"cat {w}/link", "cat ~/.config/girsa/*.json", "echo x > ~/.claude.json",
               "cd ~/.config/girsa && cat placeholder-secret.json", "bash -c 'cat ~/.claude.json'",
               "python3 -c \"import json,os; d=json.load(open(os.path.expanduser('~/.claude.json')))\"",
               "python3 - <<'EOF'\nimport json\nd = json.load(open('" + home + "/.claude.json'))\nEOF",
               "grep -r Bearer ~/.config", "grep -rn Bearer ~/.config/girsa", "rg Bearer ~/.config", "cd ~ && rg Bearer",
               "tar czf /tmp/x.tgz ~/.config", "cp -R ~/.config /tmp/x", "zip -r x.zip ~/.config", "ditto ~/.config /tmp/y",
               "rsync -a ~/.config/ /tmp/z", "find ~/.config -name '*.json' -exec cat {} +",
               "git commit -m 'reads ~/.claude.json'"]          # a mention too (condition 3: counted at rule 45)
    refused += ["cd ~ && cat .[!.]*", "cd ~ && head .c*"]     # the shell's own glob, in the home folder
    refused += ["(grep -r Bearer ~/.config)", "x=$(grep -r Bearer ~/.config)", "echo $(rg Bearer ~/.config)",  # V134
                "cat \"$HOME\"/.claude.json", "cat \"${HOME}\"/.config/girsa/placeholder-secret.json",  # MEDIUM 1; LOW 1, one
                "cat ~/\".claude.json\"", "find ~/.config -type f | xargs cat",                # word; LOW 4, xargs
                "find ~ -maxdepth 3 -name '*.json' | xargs -0 grep -l Bearer"]
    refused += ["find ~/.config -type f 2>/dev/null | xargs cat", "find ~/.config -type f -print | sort | xargs cat",
                "grep -r Bearer 2>/dev/null ~/.config", "grep -r Bearer > /tmp/o ~/.config",   # the V134 round's
                "tar czf /tmp/x.tgz 2>/dev/null ~/.config", "grep -r '>' ~/.config"]          # LOW 1, NOTE 1
    fine = ["cd ~ && python3 - <<'EOF'\nimport re\nprint(re.findall(r'.*', 'x'), '.[!.]*')\nEOF",   # rule 45: an
            "cd ~ && python3 -c \"import re; re.match('.**', 'x')\"", "cd ~ && echo '.*'",      # interpreter's text,
            "cd ~ && cat <<'EOF' > /tmp/n.md\nany dotfile: .[!.]* or .*\nEOF",          # a heredoc's words,
            "grep -rIl -e \"$HOME\" -e placeholder " + w,               # and an option's argument, no path (rule 45)
            "find " + w + " -type f | xargs cat", "(grep -r x " + w + ")", "x=$(cat \"$HOME\"/notes.md)",
            "find ~/.config -name x.json || xargs cat", "grep -r x 2>/dev/null " + w,
            "cd ~ && for D in \"$X\"/r/*/; do for f in \"$D\".[!.]*; do echo \"$f\"; done; done",   # one word, unread
            "ls ~/.config/girsa", "ls -la ~", "find ~/.config -name '*.json'", "cat ~/.config/other/x.json",
            "grep Bearer notes.md", "cat claude.json", "cat $UNSET_NAME/.claude.json", "grep -r x " + w,
            "cp ~/.config/other/x.json /tmp/", "python3 -c 'print(1)'", "rg Bearer " + w]
    for cmd in refused:
        why = rg.sensitive_refusal(cmd, w, "ex-builder", listed)
        assert why and "[sensitive]" in why, cmd
        assert rg.sensitive_refusal(cmd, w, "ex-operator", listed), cmd          # the operator too, and no role
        assert rg.sensitive_refusal(cmd, w, None, listed), cmd
        assert rg.sensitive_refusal(cmd, w, "ex-builder", ()) is None, cmd     # nothing listed: no rule
    assert "--text-file" in rg.sensitive_refusal("git commit -m 'reads ~/.claude.json'", w, "ex-builder", listed)
    for cmd in fine:
        assert rg.sensitive_refusal(cmd, w, "ex-builder", listed) is None, cmd
    # the file tools, Grep and Glob (Q3): Grep by a folder holding one, Glob by a pattern naming one
    t = rg.sensitive_tool_refusal
    for tool, args in (("Read", {"file_path": f"{home}/.claude.json"}), ("Read", {"file_path": "~/.CLAUDE.JSON"}),
                       ("Read", {"file_path": f"{w}/link"}), ("Write", {"file_path": "~/.config/girsa/placeholder-secret.json"}),
                       ("Edit", {"file_path": "~/.claude.json"}), ("NotebookEdit", {"notebook_path": "~/.claude.json"}),
                       ("Grep", {"pattern": "Bearer", "path": "~/.config"}), ("Grep", {"pattern": "x", "path": home}),
                       ("Glob", {"pattern": ".config/girsa/*.json", "path": home}), ("Glob", {"pattern": "**/*.json", "path": home}),
                       ("Glob", {"pattern": "*", "path": f"{home}/.config/girsa"})):
        assert t(tool, args, w, listed), (tool, args)
        assert t(tool, args, w, ()) is None, (tool, args)
    for tool, args in (("Read", {"file_path": f"{home}/.config/other/x.json"}), ("Grep", {"pattern": "x", "path": w}),
                       ("Glob", {"pattern": "*", "path": f"{home}/.config"}), ("Glob", {"pattern": "*.md", "path": home}),
                       ("Read", {}), ("Bash", {"command": "cat ~/.claude.json"})):     # Bash is the command's rule
        assert t(tool, args, w, listed) is None, (tool, args)
    # claude mcp (V127 LOW 1; measured: `get` prints a server's headers): the operator's, where ~/.claude.json is listed
    for cmd in ("claude mcp get spaceship", "claude mcp add --transport http x https://example.org -H 'Authorization: x'",
                "claude mcp add --transport http x https://example.org --header 'Authorization: x'",
                "claude mcp add-json x '{\"headers\": {}}'"):
        assert rg.sensitive_refusal(cmd, w, "ex-builder", listed), cmd
        assert rg.sensitive_refusal(cmd, w, "ex-operator", listed) is None, cmd
        assert rg.sensitive_refusal(cmd, w, "ex-builder", listed[1:]) is None, cmd     # ~/.claude.json not listed
    for cmd in ("claude mcp list", "claude mcp remove x", "claude mcp add --transport http x https://example.org"):
        assert rg.sensitive_refusal(cmd, w, "ex-builder", listed) is None, cmd
    src_text = open(os.path.join(PKG, "role_guard.py"), encoding="utf-8").read()
    assert "or sensitive_refusal(command, cwd, role)" in src_text, "check() asks it of every command"
    assert "why = sensitive_tool_refusal(tool, event.get(\"tool_input\") or {}" in src_text, "and of every tool, first"


def test_the_guard_keys_reach_the_hook_from_the_projects_config(tmp_path):
    """mishmeret-verifier's V134 LOW 2: `SCRIPTS = {}` passed every test, which handed the rules their keys. Here the
    hook runs as Claude Code runs it, on a placeholder project whose config lists a script and a dummy secret."""
    import subprocess as sp
    from conftest import minimal_config
    book = tmp_path / "book"
    sp.run(["git", "init", "-q", str(book)], check=True)
    (book / "tools").mkdir()
    (book / "tools" / "x.py").write_text("print(1)\n")
    (book / "secret.json").write_text("{}")
    (book / ".mishmeret").mkdir()
    (book / ".mishmeret" / "config.json").write_text(json.dumps(minimal_config(guard={
        "scripts": {"tools/x.py": ["ex-operator"]}, "sensitive_paths": [str(book / "secret.json")]})), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MISHMERET_", "CLAUDE_"))}
    env["CLAUDE_PROJECT_DIR"] = str(book)

    def hook(role, tool, tool_input):
        event = {"tool_name": tool, "tool_input": tool_input, "cwd": str(book), **({"agent_type": role} if role else {})}
        out = sp.run([sys.executable, os.path.join(PKG, "role_guard.py")], input=json.dumps(event), capture_output=True,
                     text=True, env=env)
        assert out.returncode in (0, 2), out.stderr
        return out.stderr if out.returncode else None
    assert "[script]" in (hook("ex-builder", "Bash", {"command": "python3 tools/x.py"}) or "")
    assert hook("ex-operator", "Bash", {"command": "python3 tools/x.py"}) is None
    for role in ("ex-operator", None):
        assert "[sensitive]" in (hook(role, "Bash", {"command": f"cat {book}/secret.json"}) or "")
        assert "[sensitive]" in (hook(role, "Read", {"file_path": str(book / "secret.json")}) or "")


def test_a_listed_script_is_run_by_its_roles_alone_by_any_name_for_it(tmp_path, monkeypatch):
    """`guard.scripts` (notes/PLAN-GUARD-KEYS.md; mishmeret-architect's Q5, conditions 5-7): a repository script its
    listed roles alone run - by python, bash, uv run, ./ or a path, from the main clone or a worktree, `-m` and its
    dotted name, a link to it; reading it, another script, or an inline import (a named cost) pass. A temporary
    repository stands for the project's."""
    import subprocess
    rg = _guard_module()
    root = os.path.realpath(tmp_path)
    repo, wt = os.path.join(root, "repo"), os.path.join(root, "wt")
    os.makedirs(f"{repo}/tools")
    for f in ("x.py", "y.py"):
        with open(f"{repo}/tools/{f}", "w") as fh:
            fh.write("print(1)\n")
    git = lambda *a: subprocess.run(["git", "-C", repo, *a], check=True, capture_output=True)
    git("init", "-q")
    git("add", "tools")
    git("-c", "user.name=x", "-c", "user.email=placeholder@example.org", "commit", "-qm", "x")
    git("worktree", "add", "-q", wt)
    os.symlink(f"{repo}/tools/x.py", f"{root}/s")
    monkeypatch.setattr(rg, "HOOK_REPO", repo)
    scripts = {"tools/x.py": ["ex-operator", "ex-demo-operator"]}
    refused = ["python3 tools/x.py read-traffic", "python3 -u tools/x.py", "./tools/x.py", f"{wt}/tools/x.py",
               f"python3 {wt}/tools/x.py", "uv run tools/x.py", "uv run --with requests python tools/x.py",
               "python3 -m tools.x", "uv run -m tools.x", "bash tools/x.py", "cd tools && python3 x.py",
               f"python3 {root}/s", "timeout 9 python3 tools/x.py", "bash -c 'python3 tools/x.py'", "python3 TOOLS/X.py",
               "env A=1 python3.12 tools/x.py", "(python3 tools/x.py)", "(cd tools; python3 x.py)",   # V134 MEDIUM 1
               "x=$(python3 tools/x.py)", "echo \"$(python3 tools/x.py)\"", "echo `python3 tools/x.py`",
               "python3 -Wignore::DeprecationWarning tools/x.py", "python3 -Xpycache_prefix=/tmp tools/x.py",  # NOTE 2
               "python3 2>/dev/null tools/x.py", "python3 tools/x.py 2>&1 | tail -3",     # a redirect, the round's
               "python3 \\\n tools/x.py", "python3 -u \\\n  tools/x.py"]                  # a line continued (#2427)
    fine = ["cat tools/x.py", "python3 tools/y.py", "python3 -c 'import tools.x'", "python3 -m pytest", "git add tools/x.py",
            "ls tools"]
    for cmd in refused:
        why = rg.script_refusal(cmd, repo, "ex-builder", scripts)
        assert why and "[script]" in why and "ex-operator and ex-demo-operator" in why, cmd
        assert rg.script_refusal(cmd, repo, None, scripts), cmd                  # a subagent, a session with no role
        assert rg.script_refusal(cmd, repo, "ex-operator", scripts) is None, cmd
        assert rg.script_refusal(cmd, repo, "ex-builder", {}) is None, cmd
    for cmd in fine:
        assert rg.script_refusal(cmd, repo, "ex-builder", scripts) is None, cmd
    other = os.path.join(root, "other")                     # another repository's tools/x.py is not this project's
    os.makedirs(f"{other}/tools")
    open(f"{other}/tools/x.py", "w").close()
    subprocess.run(["git", "-C", other, "init", "-q"], check=True)
    assert rg.script_refusal(f"python3 {other}/tools/x.py", repo, "ex-builder", scripts) is None
    src_text = open(os.path.join(PKG, "role_guard.py"), encoding="utf-8").read()
    assert "or script_refusal(command, cwd, role))" in src_text, "check() asks it of every command"


def test_the_commit_check_refuses_a_time_typed_ahead_in_any_commit(tmp_path):
    """The reviewer, 2026-10-13, Board #33: "A". git's pre-commit hook (.claude/hooks/time_precommit.py --install)
    refuses a commit whose added lines in a .md or .txt file carry today's date with a time later than the clock -
    however the text was written (a script, a moved scratch file: girsa-verifier's probe of the role guard). A past
    time, a .json file and a line only removed pass. A tree without the script lets the commit run. Placeholder repo."""
    import shutil
    import subprocess
    from datetime import datetime, timedelta
    now = datetime.now().astimezone()
    if now.hour == 23 and now.minute >= 29:
        return                      # 30 minutes ahead would be tomorrow: the case cannot be built in the day's last half hour
    ahead, past = (now + timedelta(minutes=30)).strftime("%Y-%m-%d %H:%M"), now.strftime("%Y-%m-%d") + " 00:00"
    repo = tmp_path / "repo"
    (repo / ".claude" / "hooks").mkdir(parents=True)
    # the project's path to the check (the placeholder config's `guard.precommit`), a stand-in for its shim
    (repo / ".claude" / "hooks" / "time_check.py").write_text(
        f"import runpy, sys\nsys.path.insert(0, {PKG!r})\n"
        f"runpy.run_path({os.path.join(PKG, 'time_precommit.py')!r}, run_name='__main__')\n", encoding="utf-8")
    git = lambda *a: subprocess.run(["git", "-c", "user.name=placeholder", "-c", "user.email=placeholder@example.org", *a], cwd=repo,
                                    capture_output=True, text=True)
    git("init", "-q")
    assert subprocess.run([sys.executable, os.path.join(PKG, "time_precommit.py"), "--install"], cwd=repo,
                          capture_output=True, text=True).returncode == 0
    hook = (repo / ".git" / "hooks" / "pre-commit").read_text(encoding="utf-8")
    assert '/.claude/hooks/time_check.py"' in hook and "# Example's time check (" in hook, hook
    def commit(path, text):
        (repo / path).write_text(text, encoding="utf-8")
        git("add", path)
        return git("commit", "-q", "-m", "placeholder")
    assert commit("NOTES.md", f"entry {past}\n").returncode == 0
    bad = commit("NOTES.md", f"entry {past}\nentry {ahead}\n")
    assert bad.returncode != 0 and "commit refused by the time check" in bad.stderr and "NOTES.md" in bad.stderr
    git("reset", "-q")
    assert commit("draft.txt", f"[{past}-{ahead[-5:]}]\n").returncode != 0, "a range's later end"
    git("reset", "-q")
    # an added line that begins "++ " reads "+++ ..." in the diff, as a header (notes/PLAN-KNOWN-GAPS.md, item 9)
    assert commit("draft.txt", f"++ {ahead}\n").returncode != 0, "a line that begins ++"
    git("reset", "-q")
    assert commit("data.json", f'"{ahead}"\n').returncode == 0, "only .md and .txt"
    assert commit("NOTES.md", "entry\n").returncode == 0, "a line removed is not read"
    shutil.rmtree(repo / ".claude")
    assert commit("OTHER.md", f"{ahead}\n").returncode == 0, "a tree without the script commits"


def test_a_test_servers_folder_is_there_or_tmux_goes_to_the_live_one(tmp_path, monkeypatch):
    """#2360, measured on tmux itself: with a TMUX_TMPDIR that is not there, an empty one, or /tmp, tmux says nothing and
    takes the live server's socket. So a kill is let through only with a folder that is there when it is judged, or made
    earlier in the command and not removed since; and -S names a private server unless its socket is the live one's."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    monkeypatch.setenv("TMUX", f"{tmp_path}/live/tmux-9/other,1,0")      # a live server not at the default folder
    there, no = tmp_path / "there", tmp_path / "no"
    there.mkdir()
    body = {"k.sh": "tmux kill-server\n", "own.sh": f"export TMUX_TMPDIR={no}\nunset TMUX\ntmux kill-server\n"}
    why = lambda cmd: rg.tmux_refusal(cmd.replace("THERE", str(there)).replace("NO", str(no)), str(tmp_path),
                                      lambda p: body.get(os.path.basename(p)))
    e, uid = "env -u TMUX TMUX_TMPDIR=", os.getuid()
    for refused in (f"{e}NO tmux kill-server", f"{e}NO tmux kill-session -t ex", f"{e}NO bash k.sh", f"{e}'' tmux kill-server",
                    f'{e}"" tmux kill-server', f"{e}/tmp tmux kill-server", f"{e}/private/tmp/ tmux kill-server"
                    if sys.platform == "darwin" else f"{e}/tmp/ tmux kill-server", f"{e}no tmux kill-server",
                    f"{e}NO:THERE tmux kill-server", f"D=NO; {e}$D tmux kill-server", f"{e}NO tmux -L default kill-server",
                    "unset TMUX; export TMUX_TMPDIR=NO; tmux kill-server", "bash own.sh",
                    "unset TMUX; export TMUX_TMPDIR=THERE; export TMUX_TMPDIR=NO; tmux kill-server",
                    f"rm -rf THERE; {e}THERE tmux kill-server", f"mkdir NO && rm -r NO; {e}NO tmux kill-server",
                    f"{e}NO tmux kill-server; mkdir -p NO", f"mkdir -p NOT; {e}NO tmux kill-server",
                    f"tmux -S /tmp/tmux-{uid}/default kill-server", f"{e}THERE tmux -S /tmp/tmux-{uid}/default kill-server",
                    f"cd /tmp && tmux -S tmux-{uid}/default kill-server", f"tmux -S {tmp_path}/live/tmux-9/other kill-server",
                    # another project's server, in the same folder; its session named outright is let through by no socket
                    f"tmux -S {tmp_path}/live/tmux-9/theirs kill-server", f"tmux -S /tmp/tmux-{uid}/theirs kill-session -t theirs",
                    f"{e}NO tmux -L own kill-server",       # no folder: tmux goes to the live one, whose names are taken
                    # a variable that nothing before it sets is empty: set in the last command, it is not in this one's shell
                    f"{e}$UNSET_X tmux kill-server", f'{e}"$UNSET_X/s" tmux kill-server', f"{e}${{UNSET_X}} bash k.sh",
                    f"{e}$UNSET_X tmux kill-server; UNSET_X=THERE",
                    f"rm -rf {tmp_path}/*; {e}THERE tmux kill-server", f"rm -rf {tmp_path}/th*; {e}THERE tmux kill-server",
                    f"cd {tmp_path} && rm -rf ./*; {e}THERE tmux kill-server", f"(rm -rf THERE); {e}THERE tmux kill-server",
                    f"( rm -rf THERE ); {e}THERE tmux kill-server", f"command rm -rf THERE; {e}THERE tmux kill-server",
                    f"rm --recursive THERE; {e}THERE tmux kill-server", f"rmdir THERE; {e}THERE tmux kill-server",
                    f"mv THERE NO; {e}THERE tmux kill-server", f"mkdir -p NO/s; rm -rf NO; {e}NO/s tmux kill-server",
                    # a folder from mktemp, its name unread: a removal in the same words
                    f'D=$(mktemp -d); rm -rf "$D"; {e}"$D" tmux kill-server', f"D=$(mktemp -d); rm -rf ${{D}}; {e}$D bash k.sh",
                    f"D=$(mktemp -d); mkdir $D/s; rm -r $D; {e}$D/s tmux kill-server", f"D=$(mktemp -d); mv $D NO; {e}$D tmux kill-server",
                    f"DIR=$(mktemp -d); rm -rf $DIR; D=x; {e}$DIR tmux kill-server"):
        said = why(refused)
        assert said and "LIVE tmux server" in said and "made first" in said, refused
    for fine in (f"{e}THERE tmux kill-server", f'{e}"THERE" bash k.sh', f"{e}there tmux kill-server",
                 f"cd /; {e}THERE tmux kill-server", f"mkdir -p NO && {e}NO tmux kill-server", f"D=NO; mkdir $D; {e}$D tmux kill-server",
                 f"mkdir -p NO/bin; {e}NO bash k.sh", f"rm -rf NO; mkdir NO; {e}NO tmux kill-server",
                 f"rm -f THERE/s; {e}THERE tmux kill-server", f"{e}THERE tmux kill-server; rm -rf THERE",
                 "unset TMUX; export TMUX_TMPDIR=NO; export TMUX_TMPDIR=THERE; tmux kill-server",
                 f"X=$(mktemp -d); {e}$X tmux kill-server", f"X=$(mktemp -d); {e}$X tmux kill-server; rm -rf $X",
                 f"X=$(mktemp -d); Y=$(mktemp -d); rm -rf $X; {e}$Y tmux kill-server", f"X=$(mktemp -d); rm -rf $X/*; {e}$X tmux kill-server",
                 f"{e}$(mktemp -d) tmux kill-server", f"export X=$(mktemp -d); {e}$X tmux kill-server",
                 f"X=$(mktemp -d); rm -rf $X; mkdir $X; {e}$X tmux kill-server",
                 f"X=$(mktemp -d); rm -rf $X; X=$(mktemp -d); {e}$X tmux kill-server", f"{e}THERE tmux -L own kill-server", "tmux -S NO/s kill-server",
                 f"X=THERE; {e}${{X}} tmux kill-server", f"rm -rf THERE/*; {e}THERE tmux kill-server",
                 f"rm -f {tmp_path}/*; {e}THERE tmux kill-server", f"mv NO THERE; {e}THERE tmux kill-server"):
        assert why(fine) is None, fine


def test_no_role_stops_or_types_into_another_roles_background_session(tmp_path, monkeypatch):
    """Board #181 A; notes/PLAN-181.md: claude's stop, kill, rm, attach and respawn, a --resume, and background.py's steps
    are refused on another role's background session, by its id, its session id or a part of its name; and on a target
    that cannot be read, whatever the list holds. A role's own session and a test's are let through."""
    import importlib.util
    import role_sessions
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    row = lambda i, name, kind="background": {"id": i, "sessionId": i + "-1111-2222", "name": name, "kind": kind}
    rows = [row("aaaa1111", "ex-verifier"), row("bbbb2222", "ex-architect-2"), row("cccc3333", "ex-builder"),
            row("dddd4444", "try-one"), row("eeee5555", "ex-operator", "interactive"), row("ffff6666", "far-builder")]
    asked = []

    def listed(*more, timeout=None):
        asked.append((more, timeout))
        if isinstance(rows, Exception):
            raise rows
        return rows
    monkeypatch.setattr(role_sessions, "_claude_rows", listed)
    projects = tmp_path / "projects"
    (projects / "a").mkdir(parents=True)
    (projects / "b").mkdir()
    monkeypatch.setenv("MISHMERET_TRANSCRIPTS", str(projects / "a"))
    for folder, sid, role in (("a", "s-verifier", "ex-verifier"), ("b", "s-builder", "ex-builder"), ("b", "s-far", "ex-architect"),
                              ("a", "s-none", None)):
        (projects / folder / (sid + ".jsonl")).write_text(
            json.dumps({"type": "agent-setting", "agentSetting": role} if role else {"type": "user"}) + "\n")
    body = {"one.sh": 'claude stop "$1"\n', "go.sh": 'claude --resume "$1" -p x\n', "named.sh": "claude stop aaaa1111\n",
            "bg.sh": 'python3 background.py stop "$1"\n', "bgn.sh": "python3 background.py stop ex-verifier\n"}
    why = lambda cmd, role="ex-builder": rg.session_refusal(cmd, "/work/elsewhere", role, lambda p: body.get(os.path.basename(p)))
    for refused in ("claude stop aaaa1111", "claude stop aaaa", "claude kill aaaa1111", "claude rm aaaa1111", "claude attach ex-verifier",
                    "claude attach verif", "claude attach EX-VERIFIER", "claude respawn aaaa1111", "claude respawn --all",
                    "claude rm aaaa1111-1111-2222", "claude rm --force-remove-worktree w aaaa1111; claude stop aaaa1111",
                    "claude stop bbbb2222", "nohup claude stop aaaa1111", "/usr/bin/claude stop aaaa1111", '"claude" stop aaaa1111',
                    "true && claude stop aaaa1111", "S=aaaa1111; claude stop $S", "bash -c 'claude stop aaaa1111'", "bash named.sh",
                    "claude stop aaaa1111 cccc3333", "claude stop aaaa1111 > /tmp/o 2>&1",
                    "claude --resume aaaa1111 --bg 'go on'", "claude --bg --resume=s-verifier -- 'go on'", "claude -p -r s-far 'go on'",
                    "claude -pr s-verifier x", "claude -rs-verifier x", "claude --resume ex-verifier x",
                    "claude --resume ex-operator x",        # it runs in a pane: no background row names it
                    "python3 background.py stop ex-verifier", "python3 mishmeret/background.py type ex-verifier '/exit'",
                    "python3 background.py screen ex-verifier", "python3 background.py view ex-architect-2",
                    "python3 background.py resume ex-verifier s1 'go on'", "bash bgn.sh",
                    # a line continued (#2427, MEDIUM 1); the daemon's stop ends every session (MEDIUM 2)
                    "claude stop \\\n aaaa1111", "claude rm \\\n  aaaa1111", "claude \\\n stop aaaa1111",
                    "claude --resume \\\n aaaa1111 -p x", "claude daemon stop", "claude daemon stop --any",
                    "claude daemon uninstall"):
        said = why(refused)
        assert said and "[others-session]" in said and "board.py send --to ex-" in said, (refused, said)
    for unread in ("claude stop $NOT_SET_X", "claude rm $(cat f)", "claude stop `cat f`", "claude stop {aaaa,cccc}1", "claude attach ex-ver*", 'for i in a b; do claude stop "$i"; done', "claude stop ''",
                   "claude --resume $NOT_SET_X -p x", "claude -c -p x", "claude --continue x", "claude -pc x", "bash one.sh aaaa1111",
                   "bash go.sh s-none", "python3 background.py stop $NOT_SET_X",
                   "claude agents --json --all | jq -r '.[].id' | xargs -n1 claude stop", "cat ids | xargs claude rm",
                   "cat ids | xargs -I{} claude stop {}", "cat ids | xargs claude --resume",
                   "cat names | xargs -n1 python3 background.py stop"):
        said = why(unread)
        assert said and "[session-unread]" in said and "by its id" in said, (unread, said)
    fine = ("claude stop cccc3333", "claude stop dddd4444", "claude attach try-one", "claude stop dddd4444 aaaa1111", "claude rm --help",
            "claude stop -h aaaa1111", "claude logs aaaa1111", "claude agents --json --all", "claude stop eeee5555", "claude attach far-builder",
            "claude --resume s-builder -p x", "claude --resume s-none -p x", "claude -p 'stop aaaa1111'", "claude --bg -- --resume s-verifier",
            "echo claude stop aaaa1111", "grep -n 'claude stop aaaa1111' f", "git commit -m 'claude stop aaaa1111'", "claude-x stop aaaa1111",
            "claude", "claude --resume", "claude update", "python3 background.py running ex-verifier",
            "claude stop \\\n cccc3333", "claude -p 'claude stop \\\n aaaa1111'", "claude daemon status", "claude daemon logs",
            "claude daemon stop --help", "cat f | xargs claude -p", "cat f | xargs claude stop dddd4444",
            "python3 background.py stop ex-builder", "python3 background.py stop try-one", "bash bg.sh ex-verifier")
    for cmd in fine:
        assert why(cmd) is None, cmd
    # the operator too; a session with no role; and each its own
    assert why("claude stop cccc3333", "ex-operator") and why("claude stop aaaa1111", None)
    assert why("claude stop aaaa1111", "ex-verifier") is None and why("claude stop bbbb2222", "ex-architect") is None
    assert asked and set(asked) == {(("--all",), rg.LIST_TIME)} and rg.LIST_TIME < 15
    asked.clear()
    assert why("git status; ls") is None and why("claude stop $NOT_SET_X") and not asked, "the list is read for a target alone"
    # another project's roles are roles; while one cannot be read, its roles' names are not known
    monkeypatch.setattr(rg, "_other_projects", lambda: ({"far-builder": ("Far", {})}, False))
    assert "far-builder" in why("claude attach far-builder")
    # ... and so is a session kept in the home of one (#2471): by the home it is in, and by the role that its file names
    far = tmp_path / "far-homes"
    for home, sid, named in (("far-builder", "f1", "x"), ("another", "f2", "far-builder"), ("another", "f3", "x")):
        (far / home / "projects" / "tree").mkdir(parents=True, exist_ok=True)
        (far / home / "projects" / "tree" / f"{sid}.jsonl").write_text(
            json.dumps({"type": "agent-setting", "agentSetting": named}) + "\n", encoding="utf-8")
    monkeypatch.setattr(rg, "_other_projects", lambda: ({"far-builder": ("Far", {"homes": str(far)})}, False))
    assert ["far-builder" in (why(f"claude --resume {s}") or "") for s in ("f1", "f2", "f3")] == [True, True, False]
    monkeypatch.setattr(rg, "_other_projects", lambda: ({}, True))
    assert "is not known" in why("claude stop dddd4444")
    monkeypatch.setattr(rg, "_other_projects", lambda: ({}, False))
    rows = role_sessions.Unreadable("claude agents: TimeoutExpired")
    assert "TimeoutExpired" in why("claude stop dddd4444") and why("python3 background.py stop ex-builder") is None
    # the hook itself asks it
    rows = [row("aaaa1111", "ex-verifier")]
    assert rg.check({"tool_name": "Bash", "cwd": str(tmp_path), "agent_type": "ex-builder",
                     "tool_input": {"command": "claude stop aaaa1111"}}, []) == 2


def test_no_session_is_started_under_another_roles_name(monkeypatch):
    """Board #185 A: the guard and git's hooks take a session's role from its name, so `claude --agent`, `pi --role` and
    background.py's start are refused for another role - and for a name that cannot be read, but in a script's
    background.py, as agents.sh has it. The caller's own name and one that is no role's are let through."""
    import importlib.util
    import role_sessions
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    # a start is judged by its name alone: of the roles below, the list holds ex-verifier's session only
    monkeypatch.setattr(role_sessions, "_claude_rows", lambda *a, **k: [
        {"id": "aaaa1111", "sessionId": "aaaa1111-2", "name": "ex-verifier", "kind": "background"}])
    monkeypatch.setattr(rg, "_other_projects", lambda: ({"far-builder": ("Far", {})}, False))
    body = {"one.sh": 'claude --agent "$1" -p x\n', "named.sh": "claude --agent ex-verifier\n", "pi.sh": 'pi --role "$1"\n',
            "bg.sh": 'python3 background.py start "$1"\n'}
    why = lambda cmd, role="ex-builder": rg.session_refusal(cmd, "/work/elsewhere", role, lambda p: body.get(os.path.basename(p)))
    for refused in ("claude --agent ex-verifier 'do this'", "claude -p 'do this' --agent ex-operator --model haiku",
                    "claude --agent=ex-verifier", "claude --bg --agent ex-verifier --name try-one -- x",
                    "R=ex-verifier; claude --agent $R -p x", "claude --agent far-builder -p x",
                    "claude --agent ex-builder --agent ex-verifier", "claude --agents '{}' --agent 'ex-verifier' -p x",
                    "nohup claude --agent ex-verifier", "bash -c 'claude --agent ex-verifier'", "bash named.sh",
                    "pi --no-extensions --name x --role ex-verifier -e g.ts", "/opt/bin/pi --role=ex-verifier go",
                    '"pi" --role ex-verifier go', "claude --agent \\\n ex-verifier", "pi --role \\\n ex-verifier",
                    "claude --name ex-verifier -p x", "claude --agent ex-builder -n ex-verifier-2", "claude --name=ex-verifier",
                    "python3 background.py start ex-verifier", "python3 mishmeret/background.py start ex-verifier --effort high"):
        said = why(refused)
        assert said and "[others-name]" in said and "board.py send --to " in said, (refused, said)
    for unread in ("claude --agent $NOT_SET_X -p x", "for r in a b; do claude --agent $r -p x; done", "claude --agent $(cat f)",
                   "bash one.sh ex-verifier", "pi --role $NOT_SET_X", "bash pi.sh ex-verifier",
                   "python3 background.py start $NOT_SET_X", "cat names | xargs claude -p x --agent",
                   "cat names | xargs -n1 python3 background.py start"):
        said = why(unread)
        assert said and "[session-unread]" in said and "gives its session cannot be read" in said, (unread, said)
    for fine in ("claude --agent ex-builder -p x", "claude --agent try-one -p x", "claude --agent", "claude --agents '{}' -p x",
                 "claude -p -- --agent ex-verifier", "claude -p 'start --agent ex-verifier'", "echo claude --agent ex-verifier",
                 "git commit -m 'claude --agent ex-verifier'", "claude --role ex-verifier", "pi --agent ex-verifier",
                 "pi --role ex-builder", "pi rm ex-verifier", "pip --role ex-verifier", "python3 background.py start ex-builder",
                 "bash bg.sh ex-verifier", "claude --agent ex-builder --name ex-builder-4", "claude --name try-one -p x",
                 "claude --name $NOT_SET_X -p x", "cat f | xargs claude -p x --name"):
        assert why(fine) is None, fine
    assert why("claude --agent ex-builder", "ex-operator") and why("claude --agent ex-builder", None)
    monkeypatch.setattr(rg, "_other_projects", lambda: ({}, True))
    assert "is not known" in why("claude --agent try-one")


def test_no_role_but_the_operator_starts_another_by_a_line_given_to_a_pane(monkeypatch):
    """Board #219 A: the start that is refused when run is refused when tmux types it into a pane, or starts a pane with
    it; the project's operator starts its own roles that way, and no other project's."""
    rg = _fresh_guard()
    monkeypatch.setattr(rg, "_other_projects", lambda: ({"far-builder": ("Far", {})}, False))
    body = {"named.sh": "tmux send-keys -t x 'claude --agent ex-verifier' Enter\n",
            "agents.sh": 'tmux send-keys -t "$1" "claude --agent $2" Enter\ntmux new-window "claude --agent $2"\n'}
    why = lambda cmd, role="ex-builder": rg.session_refusal(cmd, "/work/elsewhere", role, lambda p: body.get(os.path.basename(p)))
    start = "claude --agent ex-verifier"
    refused = (f"tmux send-keys -t ex:1.0 'cd /work/x && env -u A B=1 {start} --name ex-verifier' Enter",
               f"tmux send -t %1 '{start}' C-m", f"tmux send-keys -t%1 -l '{start}'", f"tmux send-keys -lt %1 -- '{start}'",
               "tmux send-keys -t %1 claude Space --agent Space ex-verifier Enter", f"tmux send-keys -t %1 C-u '{start}' Enter",
               "tmux send-keys -t %1 'claude --agent ' && tmux send-keys -t %1 ex-verifier Enter",
               f"tmux rename-window x \\; send-keys '{start}' Enter", f"L='{start}'; tmux send-keys -t %1 \"$L\" Enter",
               "R=ex-verifier; tmux send-keys -t %1 \"claude --agent $R\" Enter", "tmux send-keys 'pi --role ex-verifier' Enter",
               "tmux send-keys 'python3 background.py start ex-verifier' Enter", "tmux send-keys 'claude --name ex-verifier' Enter",
               f"bash -c \"tmux send-keys '{start}' Enter\"", f"tmux send-keys \"bash -c '{start}'\" Enter", "bash named.sh",
               f"tmux new-window -d -n x '{start}'", f"tmux neww -n x {start}", f"tmux new -d '{start}'",
               f"tmux split-window -h 'cd x; {start}'", f"tmux respawn-pane -k -t %1 '{start}'",
               # a text of two lines; the newest verb; two more spellings of the line's end; a script; no pane (#3018)
               f"tmux send-keys -t %1 '{start} \"line one\nline two\"' Enter", f"tmux send-keys 'cd /x\n{start}' Enter",
               f"tmux new-window 'cd /x\n{start}'", f"tmux send-keys '{start}\n'", f"tmux new-pane '{start}'",
               f"tmux newp {start}", f"tmux send-keys 'cd /x' ^M '{start}' ^J", f"tmux send-keys 'cd /x' $'\\n{start}\\n'",
               "tmux send-keys 'bash start.sh' Enter", "tmux new-window 'bash start.sh'", f"tmux run-shell '{start} -p x'",
               f"tmux run '{start} -p x'",
               # a quote within a quote, escaped (#3029)
               f'tmux send-keys -t %1 "{start} \\"say it\\"" Enter', f'tmux send-keys "cd \\"/x y\\" && {start}" Enter',
               'tmux send-keys "claude --agent \\"ex-verifier\\"" Enter', f'tmux new-window "bash -c \\"{start}\\""',
               'tmux send-keys "bash \\"start.sh\\"" Enter', f"tmux send-keys $'cd \\'/x y\\' && {start}' Enter",
               f'tmux split-window "cd \\"/x y\\" && {start}"', f'tmux run-shell "cd \\"/x y\\" && {start}"',
               f'tmux send-keys "cd \\"/x\ny\\" && {start}" Enter')
    body["start.sh"] = start + "\n"
    for cmd in refused:
        said = why(cmd)
        assert said and "[others-name]" in said and "given to a pane" in said, (cmd, said)
        assert why(cmd, "ex-operator") is None, "the project's operator"
        assert why(cmd, "ex-verifier") is None, "its own name"
    assert "[others-name]" in why(start, "ex-operator"), "run by itself it stays refused (#185 A)"
    far = "tmux send-keys 'claude --agent far-builder' Enter"
    assert "[others-name]" in why(far, "ex-operator") and "[others-name]" in why(far)
    unread = 'for r in a b; do tmux send-keys -t %1 "claude --agent $r" Enter; done'
    assert "[session-unread]" in why(unread) and why(unread, "ex-operator") is None
    assert "[session-unread]" in why("tmux send-keys 'python3 background.py start $NOT_SET_X' Enter")
    for fine in ("bash agents.sh %1 ex-verifier", 'tmux send-keys -t %1 "$TEXT" Enter', f"tmux send-keys 'echo {start}' Enter",
                 "tmux send-keys -t ex-verifier '/land' Enter", "tmux send-keys -t claude 'x --agent ex-verifier' Enter",
                 "tmux send-keys -t %1 'claude --agent ' && tmux send-keys -t %2 ex-verifier Enter",
                 "tmux send-keys 'claude --agent try-one' Enter", "tmux new-window -d -n ex-verifier -c /work/x",
                 "tmux send-keys 'claude' Enter '--agent ex-verifier' Enter", f"echo \"tmux send-keys '{start}' Enter\"",
                 f"tmux display-message '{start}'", "tmux send-keys 'claude stop $NOT_SET_X' Enter",
                 f'tmux send-keys "echo \\"{start}\\"" Enter', 'tmux send-keys "say \\"it', "tmux send-keys x\\",
                 "(cd /x; tmux )", 'tmux "open', "tmux send-keys 'bash agents.sh %1 ex-verifier' Enter",
                 f"tmux send-keys -t %1 'read what follows: {start}\nand answer' Enter"):
        assert why(fine) is None, (fine, why(fine))


def test_the_role_guard_keeps_every_role_off_the_live_tmux_server(tmp_path):
    """The reviewer, 2026-10-11, the Board #14: "A - Add the guard". Every role runs in a pane of the roles' tmux
    server, where $TMUX is set and tmux follows it ahead of TMUX_TMPDIR: a test's `TMUX_TMPDIR=<folder> tmux
    kill-server` stopped the live server and all five roles. Refused for every role, the operator too: kill-server, and
    kill-session / kill-window on the roles' session (no target, or one the guard cannot read, counts) - unless the
    command reaches a server of its own (-S, or $TMUX cleared AND TMUX_TMPDIR set; -L alone names none), also one
    level into a script, which inherits the command's environment. And a heredoc with a QUOTED tag is words: its body
    was read as commands before (the old mask looked for the tag where the quotes had already become spaces).
    Placeholder paths and script."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    # a comment's apostrophe opens no quote (it had hidden the line below it from the reader)
    script = "# the role's script\nS=\"ex\"\nif true; then\n  tmux kill-session -t \"$S\"\nfi\n"
    read = lambda p: script if p.endswith("roles.sh") else None
    no = lambda cmd: rg.tmux_refusal(cmd, "/work/elsewhere", read)
    for refused in ("tmux kill-server", "TMUX_TMPDIR=/tmp/x/sock tmux kill-server; echo done",     # the incident
                    "tmux kill-session -t ex", "tmux kill-session", "tmux kill-window -t ex:0",
                    "tmux kill-session -t =ex", "env -u TMUX tmux kill-server", "tmux -L default kill-server",
                    # each project's own server has a name in the live folder (notes/PLAN-TMUX-SERVERS.md, step 2)
                    "tmux -L ex-own kill-server", "env -u TMUX tmux -Lex-own kill-server", "TMUX= tmux -L other kill-session -t other",
                    "tmux -2 -L ex-own kill-pane -t %1", "bash -c 'tmux -L ex-own kill-server'",
                    "bash roles.sh --restart", "TMUX_TMPDIR=/tmp/x bash ./roles.sh", "bash -c 'tmux kill-server'",
                    "cd /tmp && /usr/bin/tmux kill-server", 'TMUX_TMPDIR=/tmp/x tmux -2 kill-session -t "$T"'):
        why = no(re.sub("/tmp/x(/sock)?", str(tmp_path), refused))      # there: refused for $TMUX alone (#2360)
        assert why and "LIVE tmux server" in why, refused
    for fine in ("env -u TMUX TMUX_TMPDIR=/tmp/x tmux kill-server", "tmux -S /tmp/x/sock kill-server",
                 "env -u TMUX TMUX_TMPDIR=/tmp/x tmux -L testsock kill-server", "tmux -L ex-own list-sessions",
                 "env -u TMUX TMUX_TMPDIR=/tmp/x bash roles.sh --restart",
                 "unset TMUX; export TMUX_TMPDIR=/tmp/x; tmux kill-server", 'T=/tmp/x; TMUX= TMUX_TMPDIR="$T" tmux kill-server',
                 "tmux kill-session -t scratch-test", "tmux list-sessions", "echo 'tmux kill-server'",
                 "grep -n 'kill-server' x.py", 'git commit -m "never tmux kill-server"',
                 "cat <<'EOF'\ntmux kill-server\nEOF\n", 'cat <<"EOF"\ntmux kill-server\nEOF\n',
                 "bash -n roles.sh", "echo x  # then tmux kill-server"):
        assert no(fine.replace("/tmp/x", str(tmp_path))) is None, fine       # a folder that is there (#2360)
    # the repository's own agents.sh, read from disk: run against the live server it is refused (its --restart kills
    # the roles' session); in a test server's environment, or only syntax-checked, it runs
    assert "in the script agents.sh" in rg.tmux_refusal("bash agents.sh --resume", PKG)
    # its kill is term.sh's, which agents-lib.sh sources (notes/PLAN-TERMINAL-ADAPTER.md): each terminal's refused with
    # the other's private environment set (girsa-verifier's NOTE 2 on the plan), and a run with both let through
    assert "WezTerm's LIVE panes" in rg.tmux_refusal(f"env -u TMUX TMUX_TMPDIR={tmp_path} bash agents.sh --resume", PKG)
    assert "LIVE tmux server" in rg.tmux_refusal("WEZTERM_UNIX_SOCKET=/tmp/x/w bash agents.sh --resume", PKG)
    assert rg.tmux_refusal(f"env -u TMUX TMUX_TMPDIR={tmp_path} WEZTERM_UNIX_SOCKET=/tmp/x/w bash agents.sh --resume",
                           PKG) is None
    assert rg.tmux_refusal("bash -n agents.sh", PKG) is None
    # the morning run sources term.sh for its capture and never calls its kill: not refused (rule 45: 20 such runs)
    assert rg.tmux_refusal("bash agents-morning.sh --skip-tonight", PKG) is None
    # the forms tmux itself takes (girsa-verifier's LOW on bba1587e): aliases, unique prefixes, a pane, pkill/killall,
    # a target that points into the reached server; and a shell reading a heredoc or a here-string runs its body
    for refused in ("tmux killw -t ex:1", "tmux kill-serv", "tmux kill-sess -t ex", "tmux kill-pane",
                    "tmux killp -t ex:0.1", "tmux kill-pane -t %3", "tmux kill-window -t :1", "pkill tmux",
                    "killall tmux", "pkill -f tmux", "bash <<< 'tmux kill-server'", "bash <<'EOF'\ntmux kill-server\nEOF\n",
                    "zsh <<'EOF'\ntmux kill-server\nEOF\n", "sh -s <<EOF\ntmux kill-server\nEOF\n",
                    "cat <<'EOF' | bash\ntmux kill-server\nEOF\n", ". /dev/stdin <<'EOF'\ntmux kill-server\nEOF\n",
                    "echo a\\ #b; tmux kill-server"):
        why = no(refused)
        assert why and "LIVE tmux server" in why, refused
    for fine in ("tmux kill-pane -t scratch:0.1", "pkill -f review_server.py", "env -u TMUX TMUX_TMPDIR=/tmp/x tmux killw",
                 "./venv/bin/python - <<'EOF'\ntmux kill-server\nEOF\n"):
        assert no(fine.replace("/tmp/x", str(tmp_path))) is None, fine
    for refused in ("bash <<'EOF'\ngit push origin b\nEOF\n", "sh -s <<'EOF'\ngit push origin b\nEOF\n",
                    "bash <<EOF\ngit push origin b\nEOF\n", "bash <<< 'git push origin b'", "echo a\\ #b; git push origin b"):
        assert rg.refusal("ex-builder", refused, "/work/book-builder", main_tree=lambda p: False,
                          read=lambda p: None), refused
    # the operator is not exempt: main() asks both checks of every role
    assert rg.refusal("ex-operator", "tmux kill-server", "/tmp") is None and no("tmux kill-server")
    # the quoted-tag heredoc, for the git checks too: a body line that would be a push is words
    main = lambda p: False
    body = "git commit -q -F - <<'MSG'\ngit push origin b\nMSG\n"
    assert rg.refusal("ex-builder", body, "/work/book-builder", main_tree=main, read=lambda p: None) is None
    assert rg.refusal("ex-builder", "git push origin b", "/work/book-builder", main_tree=main, read=lambda p: None)


def test_the_guard_reads_what_a_script_sources_and_keeps_every_role_off_wezterms_live_panes():
    """notes/PLAN-TERMINAL-ADAPTER.md, items 5 and 6 (girsa-architect's Q3). The session scripts' kill moves into
    term.sh, which their library sources: the guard reads a script with each `.sh` file it sources and theirs, a folder
    it cannot read taken for the script's own - for every rule. And WezTerm's live panes are the tmux server's case: a
    role's pane holds WEZTERM_UNIX_SOCKET, so `wezterm cli kill-pane` is refused for every role, the operator too,
    unless the command sets that socket to one of its own; pkill, killall or taskkill of wezterm outright. Placeholder
    paths and scripts."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    term = ('term_kill() {\n  if [ "$T" = wezterm ]; then\n    wezterm cli kill-pane --pane-id "$p"\n  else\n'
            '    tmux kill-session -t "$1"\n  fi\n}\nterm_capture() { tmux capture-pane -p -t "$1"; }\n')
    files = {"/s/roles.sh": 'HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"\n. "$HERE/lib.sh"\nterm_kill "$S"\n',
             "/s/morning.sh": '. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/lib.sh"\nterm_capture "$p"\n',
             "/s/fns.sh": "outer() { inner; }\ninner() {\n  tmux kill-server\n}\nk() { tmux kill-server; }\n",
             "/s/nest.sh": ". ./fns.sh\nouter\n", "/s/kk.sh": ". ./fns.sh\nkk\n", "/s/top.sh": ". ./tl.sh\n",
             "/s/tl.sh": "k() { tmux kill-server; }\nk\n", "/s/fn.sh": ". ./fk.sh\n",
             "/s/fk.sh": "function k {\n  tmux kill-server\n}\n", "/s/open.sh": ". ./un.sh\n",
             "/s/un.sh": "f() {\n  echo {\n}\ntmux kill-server\n", "/s/nested.sh": ". ./nf.sh\n",
             "/s/nf.sh": "outer() {\n  inner() { :; }\n  tmux kill-server\n}\n",
             "/s/cs.sh": ". ./cslib.sh\n", "/s/cslib.sh": "pytest -q | tail -1\ngit merge --ff-only b\n",
             "/s/shim.sh": 'exec python3 "$(dirname "$0")/mishmeret_shim.py" --sh mvroles.sh "$@"\n',
             os.path.join(rg.HERE, "mvroles.sh"): "tmux kill-server\n",
             "/s/lib.sh": '. "$HERE/term.sh"\n', "/s/term.sh": term, "/s/rel.sh": "source ./term.sh\nterm_kill x\n",
             "/s/loop.sh": ". ./loop.sh\n", "/s/act.sh": ". venv/bin/activate\n. /dev/stdin\n",
             "/s/doc.sh": "cat <<'EOF'\n. ./tl.sh\nEOF\n", "/s/c.sh": "bash -c 'wezterm cli kill-pane --pane-id 1'\n",
             "/work/book-builder/p.sh": ". ./push.sh\n", "/work/book-builder/push.sh": "git push origin b\n"}
    asked = []
    read = lambda p: asked.append(p) or files.get(p)
    at = lambda cmd: rg.tmux_refusal(cmd, "/s", read)
    # item 5: two levels of sourcing, the folder in a variable; a relative path from where the shell is
    why = at("bash roles.sh")
    assert why and "WezTerm's LIVE panes" in why and "(in the script roles.sh)" in why
    assert "LIVE tmux server" in at("WEZTERM_UNIX_SOCKET=/tmp/x/w bash roles.sh")
    assert "WezTerm's LIVE panes" in at(f"env -u TMUX TMUX_TMPDIR={PKG} bash roles.sh")      # a folder that is there
    assert at(f"env -u TMUX TMUX_TMPDIR={PKG} WEZTERM_UNIX_SOCKET=/tmp/x/w bash roles.sh") is None
    assert at("bash rel.sh") and at("bash -n roles.sh") is None
    assert at("bash loop.sh") is None and at("bash doc.sh") is None        # a loop ends; a heredoc's body is words
    assert at("bash act.sh") is None and "/dev/stdin" not in asked and not any("activate" in p for p in asked)
    assert at("bash c.sh") and at("WEZTERM_UNIX_SOCKET=/tmp/x/w bash c.sh") is None   # its `bash -c` inherits it
    # a library's function is read when what runs names it: the script, another function so named, the library's own
    # top-level code - not a name inside another (kk), not a function never called (the morning run's capture alone)
    assert at("bash morning.sh") is None and at("bash kk.sh") is None and at("bash fn.sh") is None
    assert at("bash nested.sh") is None                 # a function defined inside another is that one's body
    assert at("bash nest.sh") and at("bash top.sh") and at("bash open.sh")     # open.sh: a body that never closes
    # the other rules read a sourced file too (girsa-verifier's LOW 1 on 7e797dd: the check-status and piped rules)
    assert rg.refusal("ex-builder", "bash p.sh", "/work/book-builder", main_tree=lambda p: False, read=read)
    assert "(in the script cs.sh)" in rg.check_status_refusal("bash cs.sh", "/s", read=read)
    assert "(in the script cs.sh)" in rg.piped_check_refusal("bash cs.sh", "/s", read=read)
    # a project's shell shim is read as the Mishmeret script it runs, from this guard's own tree (LOW 1: unpinned)
    why = at("bash shim.sh")
    assert why and "LIVE tmux server" in why and "(in the script shim.sh)" in why
    # item 6: every form of wezterm's kill, and pkill / killall / taskkill naming it
    no = lambda cmd: rg.tmux_refusal(cmd, "/work/elsewhere", read)
    for refused in ("wezterm cli kill-pane --pane-id 3", "wezterm cli kill-pane", "wezterm.exe cli kill-pane --pane-id 3",
                    "wezterm cli --no-auto-start kill-pane --pane-id 3",
                    "wezterm --config-file /tmp/x/mux.lua cli --prefer-mux kill-pane --pane-id 3",
                    "/Applications/WezTerm.app/Contents/MacOS/wezterm cli kill-pane --pane-id 3",
                    "env -u WEZTERM_UNIX_SOCKET wezterm cli kill-pane --pane-id 3",
                    "WEZTERM_UNIX_SOCKET= wezterm cli kill-pane --pane-id 3",
                    'WEZTERM_UNIX_SOCKET="$WEZTERM_UNIX_SOCKET" wezterm cli kill-pane --pane-id 3',
                    "WEZTERM_CONFIG_FILE=/tmp/x/mux.lua wezterm cli kill-pane --pane-id 3",
                    'echo "export WEZTERM_UNIX_SOCKET=/tmp/x/s"; wezterm cli kill-pane --pane-id 3',
                    "wezterm cli kill-pane --pane-id 3; export WEZTERM_UNIX_SOCKET=/tmp/x/s",     # an export after it
                    '"wezterm" cli kill-pane --pane-id 3', "\\wezterm cli kill-pane --pane-id 3",  # NAMES (NOTE 3)
                    "for p in 1 2; do wezterm cli kill-pane --pane-id $p; done", "bash -c 'wezterm cli kill-pane'"):
        why = no(refused)
        assert why and "WezTerm's LIVE panes" in why, refused
    for refused in ("pkill wezterm", "pkill -f wezterm-mux-server", 'pkill -f "wezterm-mux-server --config-file /x/m.lua"',
                    "killall wezterm-gui", "killall WezTerm", "WEZTERM_UNIX_SOCKET=/tmp/x/s pkill -f wezterm",
                    "taskkill //IM wezterm-gui.exe //F", '"taskkill" //IM wezterm-gui.exe //F'):
        why = no(refused)
        assert why and "pkill / killall / taskkill of wezterm" in why, refused
    for fine in ("WEZTERM_UNIX_SOCKET=/tmp/x/s wezterm cli kill-pane --pane-id 3",
                 "export WEZTERM_UNIX_SOCKET=/tmp/x/s; wezterm cli kill-pane --pane-id 3",
                 "env WEZTERM_UNIX_SOCKET=/tmp/x/s wezterm cli kill-pane --pane-id 3", "wezterm cli list --format json",
                 "wezterm cli send-text --pane-id 3 --no-paste 'echo hi'", "echo 'wezterm cli kill-pane'",
                 "grep -n kill-pane mishmeret/term.sh", "pkill -f review_server.py"):
        assert no(fine) is None, fine
    # the operator is not exempt: main() asks both checks of every role
    assert rg.refusal("ex-operator", "wezterm cli kill-pane --pane-id 0", "/tmp") is None and no("wezterm cli kill-pane")


def _placeholder_clone_and_worktree(tmp_path, monkeypatch, gate_rc=0, hold_rc=0):
    """A placeholder main clone (branch `main`) and a worktree of it on `feature`, with the tools land.py calls replaced:
    the lane check passes, the Board answers `hold_rc` to a hold and records each call, the gate answers `gate_rc` and
    records the tree it ran in; the time check is the role guard's own, at a fixed clock (2030-01-02 12:00), so a time
    two hours on is the same day's at any hour the gate runs (ex-verifier, 2026-10-26: red from 22:00 to midnight on
    the real clock). Placeholder names; the session is ex-builder."""
    import datetime
    import subprocess
    land = _land()
    for k, v in (("GIT_AUTHOR_NAME", "placeholder"), ("GIT_AUTHOR_EMAIL", "placeholder@example.org"),
                 ("GIT_COMMITTER_NAME", "placeholder"), ("GIT_COMMITTER_EMAIL", "placeholder@example.org")):
        monkeypatch.setenv(k, v)
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-builder")
    monkeypatch.setenv("MISHMERET_DOOR", "/placeholder/doors/ex-builder.sock")      # another project's: never asked
    main, tree = tmp_path / "main", tmp_path / "worktree"
    main.mkdir()
    git = lambda cwd, *a: subprocess.run(["git", "-C", str(cwd), *a], check=True, capture_output=True, text=True).stdout
    git(main, "init", "-q", "-b", "main")
    (main / "placeholder.py").write_text("def kept():\n    return 1\n", encoding="utf-8")
    (main / "rulings.jsonl").write_text('{"placeholder": "a pending ruling"}\n', encoding="utf-8")
    (main / "plan.md").write_text("# A placeholder plan\n", encoding="utf-8")       # the plan a code landing names
    git(main, "add", ".")
    git(main, "commit", "-q", "-m", "placeholder")
    git(main, "worktree", "add", "-q", "-b", "feature", str(tree))
    calls = {"board": [], "gate": []}

    def board(repo, *args):
        calls["board"].append(args[0])
        return (hold_rc if args[0] == "hold" else 0), f"placeholder {args[0]}"
    monkeypatch.setattr(land, "lane_check", lambda repo, role, **kw: (0, "PASS"))
    monkeypatch.setattr(land, "board", board)
    monkeypatch.setattr(land, "run_gate", lambda tree, name, *_: calls["gate"].append(tree) or gate_rc)
    monkeypatch.setattr(land, "pressure", lambda: (False, "placeholder"))       # whatever this machine is under
    # the names before the hold: their own tests put the real check back (_names_landing)
    monkeypatch.setattr(land, "_names_before_hold", lambda where, because, copy: None)
    noon = datetime.datetime(2030, 1, 2, 12, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=2)))
    monkeypatch.setattr(land, "time_refusal", lambda text, real=land.time_refusal: real(text, noon))
    return land, main, tree, git, calls


def test_land_commit_stages_what_it_names_and_refuses_the_rest(tmp_path, monkeypatch):
    """tools/land.py commit (STEP-LANDING-SCRIPT-PLAN.md section 5): refused with something already staged, a name that
    stages nothing, a message with a time later than the clock, a role not the session's (girsa-verifier's MEDIUM 1);
    committed otherwise - and after every refusal nothing is left staged. Placeholder repository."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    message = tmp_path / "message.txt"
    message.write_text("Placeholder change\n", encoding="utf-8")
    (tree / "placeholder.py").write_text("def kept():\n    return 2\n", encoding="utf-8")
    (tree / "other.txt").write_text("placeholder\n", encoding="utf-8")
    git(tree, "add", "other.txt")
    with pytest.raises(land.Refused, match="the index already holds other.txt"):
        land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="none", cwd=str(tree))
    git(tree, "reset", "-q")
    with pytest.raises(land.Refused, match="no such file.py"):
        land.commit("ex-builder", "code", str(message), ["placeholder.py", "no such file.py"], tests="none",
                    cwd=str(tree))
    (tree / ".gitignore").write_text("ignored.txt\n", encoding="utf-8")
    (tree / "ignored.txt").write_text("placeholder\n", encoding="utf-8")
    with pytest.raises(land.Refused):                        # an ignored file: git refuses it, or it stages nothing
        land.commit("ex-builder", "code", str(message), ["placeholder.py", "ignored.txt"], tests="none", cwd=str(tree))
    (tree / ".gitignore").unlink()
    (tree / "ignored.txt").unlink()
    (tree / "unchanged.txt").write_text("placeholder\n", encoding="utf-8")
    git(tree, "add", "unchanged.txt")
    git(tree, "commit", "-q", "-m", "placeholder")
    with pytest.raises(land.Refused, match=r"staged \['placeholder.py'\], named"):     # a name that stages nothing
        land.commit("ex-builder", "code", str(message), ["placeholder.py", "unchanged.txt"], tests="none",
                    cwd=str(tree))
    assert git(tree, "diff", "--cached", "--name-only") == ""
    assert git(tree, "diff", "--cached", "--name-only") == ""
    message.write_text("Placeholder change, done 2030-01-02 14:00\n", encoding="utf-8")     # two hours past the fixed clock
    with pytest.raises(land.Refused, match="later than the clock"):
        land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="none", cwd=str(tree))
    message.write_text("Placeholder change\n", encoding="utf-8")
    with pytest.raises(land.Refused, match="this session is ex-builder, not ex-verifier"):
        land.commit("ex-verifier", "code", str(message), ["placeholder.py"], tests="none", cwd=str(tree))
    with pytest.raises(land.Refused, match="the main tree is ex-operator's alone"):
        land.commit("ex-builder", "code", str(message), ["placeholder.py"], cwd=str(main))
    monkeypatch.delenv("CLAUDE_CODE_AGENT")
    with pytest.raises(land.Refused, match="no role's session"):
        land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="none", cwd=str(tree))
    # the role by Mishmeret's own name (config.session_role), and two names that differ: no role's
    monkeypatch.setenv("MISHMERET_ROLE", "ex-builder")
    with pytest.raises(land.Refused, match="this session is ex-builder, not ex-verifier"):
        land.commit("ex-verifier", "code", str(message), ["placeholder.py"], tests="none", cwd=str(tree))
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-verifier")
    with pytest.raises(land.Refused, match=r"MISHMERET_ROLE \(ex-builder\) and CLAUDE_CODE_AGENT \(ex-verifier\) differ"):
        land.commit("ex-verifier", "code", str(message), ["placeholder.py"], tests="none", cwd=str(tree))
    monkeypatch.delenv("MISHMERET_ROLE")
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-builder")
    assert git(tree, "diff", "--cached", "--name-only") == ""
    with pytest.raises(land.Refused, match="collected no test"):        # pytest's exit 5 (the plan's rehearsal)
        land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="-k no_such_test", cwd=str(tree))
    land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="none", cwd=str(tree))
    assert git(tree, "log", "-1", "--format=%s").strip() == "Placeholder change"
    assert git(tree, "status", "--porcelain", "--untracked-files=no") == ""
    # AN OLD MESSAGE (notes/PLAN-ACTION-JOURNAL.md; Board #202 A), here under land.py's own added line: refused, nothing
    # staged, whatever the space round its words; taken where one word differs, or once the first is off the branch
    git(tree, "commit", "-q", "--allow-empty", "-m", "a commit between")
    (tree / "placeholder.py").write_text("def kept():\n    return 4\n", encoding="utf-8")
    for old in ("Placeholder change\n", "\nPlaceholder  change \n\n"):
        message.write_text(old, encoding="utf-8")
        with pytest.raises(land.Refused, match="'s message, word for word: most often the file still holds an old"):
            land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="none", cwd=str(tree))
    assert git(tree, "diff", "--cached", "--name-only") == ""
    message.write_text("Placeholder change again\n", encoding="utf-8")
    land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="none", cwd=str(tree))
    git(tree, "reset", "-q", "HEAD~1")
    land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="none", cwd=str(tree))
    message.write_text("Placeholder change\n", encoding="utf-8")
    # ex-operator in the main tree: the landing gate under the Board's hold, released after
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-operator")
    (main / "placeholder.py").write_text("def kept():\n    return 3\n", encoding="utf-8")
    land.commit("ex-operator", "code", str(message), ["placeholder.py"], cwd=str(main))
    assert calls["board"] == ["hold", "release"] and calls["gate"] == [str(main)]


def test_a_refused_main_tree_commit_unstages_its_own_names_and_never_writes_head(tmp_path, monkeypatch, capsys):
    """notes/PLAN-LAND-RACE.md, change 1 (girsa-verifier's FINDING, the first project, 2026-11-13 07:54:13): the failure
    path's `git reset -q` resolved HEAD at its start and wrote it at its end, undoing a landing's merge made between
    the two. Now it is `git reset -q -- NAME...` - the index alone - and a name it could not unstage is said.
    Placeholder repository."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-operator")
    monkeypatch.setattr(land, "lane_check", lambda repo, role, **kw: (1, "FAIL placeholder"))
    message = tmp_path / "message.txt"
    message.write_text("Placeholder change\n", encoding="utf-8")
    (main / "plan.md").write_text("# A placeholder plan, changed\n", encoding="utf-8")
    ran, real = [], land.git
    monkeypatch.setattr(land, "git", lambda cwd, *a: ran.append(a) or real(cwd, *a))
    with pytest.raises(land.Refused, match="the lane check refused"):
        land.commit("ex-operator", "notes", str(message), ["plan.md"], cwd=str(main))
    resets = [a for a in ran if a[0] == "reset"]
    assert resets == [("reset", "-q", "--", "plan.md")], resets
    assert git(main, "diff", "--cached", "--name-only") == "" and "plan.md" in git(main, "status", "--porcelain")
    failed = lambda cwd, *a: __import__("types").SimpleNamespace(returncode=1, stdout="", stderr="placeholder lock") \
        if a[0] == "reset" else real(cwd, *a)
    monkeypatch.setattr(land, "git", failed)
    with pytest.raises(land.Refused):
        land.commit("ex-operator", "notes", str(message), ["plan.md"], cwd=str(main))
    assert "NOT UNSTAGED: plan.md (placeholder lock) - unstage them: git reset -q -- plan.md" in capsys.readouterr().out


def _as_operator(tmp_path, monkeypatch, **answers):
    """The placeholder clone with ex-operator at work in its main tree, a code file and a document changed there, and a
    message: (land, main, git, calls, message, a reader of what must not have moved)."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch, **answers)
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-operator")
    message = tmp_path / "message.txt"
    message.write_text("Placeholder change\n", encoding="utf-8")
    (main / "placeholder.py").write_text("def kept():\n    return 2\n", encoding="utf-8")
    (main / "plan.md").write_text("# A placeholder plan, changed\n", encoding="utf-8")
    return land, main, git, calls, str(message), lambda: (git(main, "rev-parse", "HEAD"),
                                                         git(main, "diff", "--cached", "--name-only"))


DOCS_ALONE = """import subprocess, sys
staged = subprocess.run(["git", "diff", "--cached", "--name-only"], capture_output=True, text=True).stdout.split()
code = [n for n in staged if not n.endswith(".md")]
print("NOT A DOCUMENT", code)
sys.exit("--doc-only" in sys.argv and bool(code))
"""


def test_code_is_not_committed_in_the_main_tree_as_notes(tmp_path, monkeypatch):
    """The full audit's 7m-1 (notes/PLAN-BLOCKING-TESTS.md): a notes commit meets no gate, no verdict and no words, so
    the project's own lane check, run whole here, is told that it takes documents alone."""
    real = _land().lane_check
    land, main, git, calls, message, state = _as_operator(tmp_path, monkeypatch)
    monkeypatch.setattr(land, "lane_check", real)
    (main / "tools").mkdir()
    (main / "tools" / "lanes.py").write_text(DOCS_ALONE, encoding="utf-8")
    before = state()
    with pytest.raises(land.Refused, match="the lane check refused"):
        land.commit("ex-operator", "notes", message, ["placeholder.py"], cwd=str(main))
    assert state() == before and calls["gate"] == []
    land.commit("ex-operator", "notes", message, ["plan.md"], cwd=str(main))
    assert git(main, "show", "--format=", "--name-only", "HEAD").split() == ["plan.md"]


def test_code_that_fails_its_gate_is_not_committed_in_the_main_tree(tmp_path, monkeypatch):
    """The full audit's 7m-1: the gate's "exit 1" alone stops nothing - the commit is not made, and main is free."""
    land, main, git, calls, message, state = _as_operator(tmp_path, monkeypatch, gate_rc=1)
    before = state()
    with pytest.raises(land.Red, match="the landing gate is red"):
        land.commit("ex-operator", "code", message, ["placeholder.py"], because="placeholder words", cwd=str(main))
    assert state() == before and calls == {"board": ["hold", "release"], "gate": [str(main)]}


def test_a_config_silent_on_the_verdict_asks_for_it(tmp_path, monkeypatch):
    """The full audit's 7m-1: every new project's config leaves `land.verdict` out, and every other test sets it. land.py
    read on such a config lands no code without the verifier's word."""
    import importlib.util
    _, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    cfg = project_config(REPO)
    del cfg["land"]["verdict"]
    silent = tmp_path / "silent.json"
    silent.write_text(json.dumps(cfg), encoding="utf-8")
    monkeypatch.setenv("MISHMERET_CONFIG", str(silent))
    spec = importlib.util.spec_from_file_location("land_silent", os.path.join(PKG, "land.py"))
    land = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(land)
    monkeypatch.setattr(land, "_names_before_hold", lambda *a: pytest.fail("the landing went on with no verdict"))
    (tree / "placeholder.py").write_text("def kept():\n    return 2\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: a code change")
    before = git(main, "rev-parse", "main")
    with pytest.raises(land.Refused, match="no READY TO LAND from ex-verifier"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert git(main, "rev-parse", "main") == before


def test_a_commit_that_git_refuses_is_not_told_as_made(tmp_path, monkeypatch, capsys):
    """The full audit's 7m-1: the repository's own pre-commit hook refuses, and land.py says so, its names unstaged -
    never "committed", with the sha of the commit before."""
    land, main, git, calls, message, state = _as_operator(tmp_path, monkeypatch)
    hook = main / ".git" / "hooks" / "pre-commit"
    hook.parent.mkdir(exist_ok=True)
    hook.write_text("#!/bin/sh\necho placeholder: no >&2\nexit 1\n", encoding="utf-8")
    hook.chmod(0o755)
    before = state()
    with pytest.raises(land.Refused, match="git commit: placeholder: no"):
        land.commit("ex-operator", "notes", message, ["plan.md"], cwd=str(main))
    assert state() == before and "committed" not in capsys.readouterr().out


def test_a_notes_move_of_main_is_refused_while_another_holds_main(tmp_path, monkeypatch, capsys):
    """notes/PLAN-HOLD-WAIT.md (#480, Board #66 A): a notes move of main inside another's landing threw its gate away -
    28 of 123 holds, 33 notes landings and 4 main-tree commits. Now a notes commit in the main tree and a notes landing
    are refused, under the main tree's lock, by board.py's one rule (`hold_refusal`, `hold`'s own): another role's
    hold, or its own role's by another live session; a gone holder is said; the session's own hold and none let it
    through; an unreadable Board lets it go, said. A landing reads main's tip under the lock. Placeholder repository."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    import board as board_py
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "session-this")
    now = {}
    monkeypatch.setattr(board_py, "held", lambda events=None: now.get("hold"))
    monkeypatch.setattr(board_py, "_started", lambda pid: now.get("started", "then"))
    hold = lambda role, session="session-other": {"type": "hold", "ts": "2030-01-02T11:58:00+02:00", "role": role,
                                                  "why": "placeholder landing", "session": session, "pid": 7,
                                                  "started": "then"}
    message = tmp_path / "message.txt"
    message.write_text("Placeholder notes\n", encoding="utf-8")
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-operator")
    (main / "plan.md").write_text("# A placeholder plan, changed\n", encoding="utf-8")
    tip = git(main, "rev-parse", "main").strip()
    commit = lambda: land.commit("ex-operator", "notes", str(message), ["plan.md"], cwd=str(main))
    # ANOTHER ROLE'S HOLD, its process alive: refused, the holder, its why and since when named; nothing staged
    now["hold"] = hold("ex-builder")
    with pytest.raises(land.Refused) as e:
        commit()
    assert str(e.value) == ("main is held by ex-builder since 2030-01-02T11:58:00+02:00 (placeholder landing) - wait for "
                            "its release (board.py wait --main) - run this again after its release, before your "
                            "session ends"), e.value
    assert git(main, "rev-parse", "main").strip() == tip and git(main, "diff", "--cached", "--name-only") == ""
    # ITS PROCESS GONE: said, with who frees it
    now["started"] = "later"
    with pytest.raises(land.Refused, match=r"its session's process is gone: a ex-builder session frees it \(board.py "
                                           r"release --role ex-builder\)"):
        commit()
    # ITS OWN ROLE'S HOLD BY ANOTHER LIVE SESSION (a second session's): refused as `hold` refuses it
    now.update(hold=hold("ex-operator"), started="then")
    with pytest.raises(land.Refused, match="ex-operator's session session- since .* its process alive"):
        commit()
    assert git(main, "rev-parse", "main").strip() == tip
    # THE SESSION'S OWN HOLD: committed
    now["hold"] = hold("ex-operator", "session-this")
    commit()
    assert git(main, "rev-parse", "main").strip() != tip
    # A NOTES LANDING under another role's hold: refused, main unmoved; with none, it lands - main's tip read under
    # the main tree's lock
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-builder")
    tip = git(main, "rev-parse", "main").strip()
    now["hold"] = hold("ex-verifier")
    # A NOTES COMMIT IN A ROLE'S OWN WORKTREE moves no main: it goes on under another's hold (the verifier's LOW 1, #889)
    (tree / "notes.md").write_text("placeholder notes\n", encoding="utf-8")
    land.commit("ex-builder", "notes", str(message), ["notes.md"], cwd=str(tree))
    assert git(tree, "log", "-1", "--format=%s").strip() == "Placeholder notes"
    with pytest.raises(land.Refused, match="main is held by ex-verifier since .* before your session ends"):
        land.land("ex-builder", "notes", cwd=str(tree))
    assert git(main, "rev-parse", "main").strip() == tip
    steps, real_lock = [], land.main_lock
    monkeypatch.setattr(land, "main_lock", lambda where, step: steps.append(step) or real_lock(where, step))
    now["hold"] = None
    head = land.land("ex-builder", "notes", cwd=str(tree))
    assert git(main, "rev-parse", "main").strip() == head
    assert steps == ["ex-builder's landing of feature, reading main", "ex-builder's landing of feature"], steps
    # AN UNREADABLE BOARD lets the move go, said (the architect's condition 2, #875)
    def unreadable(events=None):
        raise OSError("placeholder: no Board")
    monkeypatch.setattr(board_py, "held", unreadable)
    (tree / "notes.md").write_text("placeholder notes, more\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: more notes")
    capsys.readouterr()
    head = land.land("ex-builder", "notes", cwd=str(tree))
    assert git(main, "rev-parse", "main").strip() == head
    assert "the Board's hold could not be read (OSError: placeholder: no Board) - main moved without it" in \
        capsys.readouterr().out


def test_the_main_trees_lock_holds_a_landing_and_a_main_tree_commit_back_and_says_whom_they_wait_for(
        tmp_path, monkeypatch, capsys):
    """notes/PLAN-LAND-RACE.md, change 2: every git write land.py makes to the main tree is under one lock - a main-tree
    commit's staging and commit, a landing's check, merge and the check after it - so the two never interleave (the
    plan's race.py: 5 names left staged, 1 landing refused, both on the index lock). Held here by the test: each waits
    until it is released, and says once whom it waits for (girsa-verifier's LOW 3); a worktree commit takes no lock.
    And a merge that ran and was moved back is said as such (change 3). Placeholder repository."""
    import fcntl
    import threading
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    monkeypatch.setattr(land, "LOCK_SAID_AFTER", 0.1)
    message = tmp_path / "message.txt"
    message.write_text("Placeholder change\n", encoding="utf-8")
    lock = open(main / ".git" / land.LOCK, "a+", encoding="utf-8")
    lock.write("process 0: the test's placeholder hold\n")
    lock.flush()

    def waits(step):
        """`step` in a thread while the test holds the lock: (still waiting after 0.6 s, done once released)."""
        fcntl.flock(lock, fcntl.LOCK_EX)
        errors = []
        t = threading.Thread(target=_try, args=(step, errors))
        t.start()
        t.join(0.6)
        waited = t.is_alive()
        fcntl.flock(lock, fcntl.LOCK_UN)
        t.join(10)
        assert not errors, errors
        return waited, not t.is_alive()
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-operator")
    (main / "plan.md").write_text("# A placeholder plan, by the operator\n", encoding="utf-8")
    assert waits(lambda: land.commit("ex-operator", "notes", str(message), ["plan.md"], cwd=str(main))) == (True, True)
    assert git(main, "log", "-1", "--format=%s").strip() == "Placeholder change"
    said = capsys.readouterr().out
    assert said.count("waiting for the main tree's lock (mishmeret-land.lock), held by process 0: the test's "
                      "placeholder hold") == 1, said
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-builder")
    git(tree, "reset", "-q", "--hard", "main")
    (tree / "placeholder.py").write_text("def kept():\n    return 4\n", encoding="utf-8")
    land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="none", cwd=str(tree))  # no lock here
    assert waits(lambda: land.land("ex-builder", "notes", cwd=str(tree))) == (True, True)
    assert git(main, "log", "-1", "--format=%s").strip() == "Placeholder change"
    assert git(main, "rev-parse", "main") == git(tree, "rev-parse", "HEAD")
    # the check after the merge is made under the lock, and a merge moved back after it is said as such
    git(tree, "commit", "-q", "--allow-empty", "-m", "placeholder: one more")
    tip, real, held = git(main, "rev-parse", "main").strip(), land.git, []
    lock_of = land.main_lock

    @__import__("contextlib").contextmanager
    def spied(where, step):
        with lock_of(where, step):
            held.append(True)
            yield
            held.append(False)
    monkeypatch.setattr(land, "main_lock", spied)

    trace = []

    def moved_back(cwd, *a, **kw):
        trace.append((a[:2], bool(held and held[-1])))
        run = real(cwd, *a, **kw)
        if a[:2] == ("merge", "--ff-only"):
            real(cwd, "update-ref", "refs/heads/main", tip)      # another command moves main back
        return run
    monkeypatch.setattr(land, "git", moved_back)
    with pytest.raises(land.Refused, match="the merge ran and main no longer holds it - another command moved it back"):
        land.land("ex-builder", "notes", cwd=str(tree))
    # the check before the merge, the merge and the check after it, each under the lock (girsa-architect's refinement)
    at = next(k for k, (call, _) in enumerate(trace) if call == ("merge", "--ff-only"))
    before = max(k for k, (call, _) in enumerate(trace[:at]) if call == ("rev-parse", "main"))
    after = next(k for k, (call, _) in enumerate(trace) if call == ("merge-base", "--is-ancestor"))
    assert trace[before][1] and trace[at][1] and trace[after][1], trace
    # the holder writes its own process id and step, which the waiter says (girsa-verifier's LOW 1 on the build: the
    # waits above read the test's own line, so a holder that wrote nothing stayed green)
    where, entered, release = land.Where(str(main)), threading.Event(), threading.Event()

    def hold():
        with lock_of(where, "a placeholder step"):
            entered.set()
            release.wait(5)
    holder = threading.Thread(target=hold)
    holder.start()
    assert entered.wait(5)
    capsys.readouterr()
    threading.Timer(0.4, release.set).start()
    with lock_of(where, "the waiter"):
        pass
    holder.join(5)
    assert f"held by process {os.getpid()}: a placeholder step" in capsys.readouterr().out


def _try(run, errors):
    try:
        run()
    except BaseException as e:      # a thread's failure, said by the test that started it
        errors.append(repr(e))


def test_land_commit_names_its_tests_and_hands_the_lane_check_its_message(tmp_path, monkeypatch):
    """notes/PLAN-AUDIT-FIXES.md, items 5 and 2. A code commit on a branch with no --tests is refused, nothing staged;
    `--tests none` (girsa-architect's way out) commits with no test run, and its message says so; in the main tree
    --tests is not read and no such line is written (girsa-verifier's LOW 1). The lane check is handed the message's
    file - the reviewer's words included - and the file is gone after a lane-check refusal, after red tests and after
    a commit (girsa-verifier's question 2 b). Placeholder repository."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    message = tmp_path / "message.txt"
    message.write_text("Placeholder change\n", encoding="utf-8")
    (tree / "placeholder.py").write_text("def kept():\n    return 2\n", encoding="utf-8")
    with pytest.raises(land.Refused, match="names the tests its change touches"):
        land.commit("ex-builder", "code", str(message), ["placeholder.py"], cwd=str(tree))
    assert git(tree, "diff", "--cached", "--name-only") == ""
    handed = []

    def lane(rc):
        def check(repo, role, **kw):
            with open(kw["message"], encoding="utf-8") as fh:
                handed.append((kw["message"], fh.read(), kw["because_tests"]))
            return rc, "placeholder"
        return check
    monkeypatch.setattr(land, "lane_check", lane(1))
    with pytest.raises(land.Refused, match="the lane check refused"):
        land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="none", because="placeholder words",
                    because_tests="others", cwd=str(tree))
    assert handed[-1][1].splitlines()[-3:] == ["The reviewer's words: placeholder words", "",
                                               "The reviewer's words on the tests: others"], handed
    assert handed[-1][2] == "others", handed          # and the check itself has them (mishmeret-verifier's #2702, m1)
    assert "Placeholder change" in handed[-1][1]
    monkeypatch.setattr(land, "lane_check", lane(0))
    (tree / "test_red.py").write_text("def test_red():\n    assert False\n", encoding="utf-8")      # untracked, unstaged
    with pytest.raises(land.Red, match="the tests named exited 1"):
        land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="test_red.py", cwd=str(tree))
    # notes/PLAN-TEST-AUDIT-CODE.md item 1: exit 0 with no test passed is refused, read from the record of what ran
    passing = "def test_green():\n    assert True\n"
    (tree / "test_green.py").write_text(passing, encoding="utf-8")
    left_out = "sk" + "ip"                      # built in pieces: the lane check reads a test file's added words (#340)
    all_out = f"import pytest\n\npytestmark = pytest.mark.{left_out}\n\n\n{passing}"     # no `@` after a word: an address
    (tree / "test_all_out.py").write_text(all_out, encoding="utf-8")
    for tests in ("--version", "--collect-only test_green.py", "--co test_green.py", "test_all_out.py"):
        with pytest.raises(land.Refused, match="passed no test"):
            land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests=tests, cwd=str(tree))
    assert git(tree, "diff", "--cached", "--name-only") == ""
    land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="test_green.py", cwd=str(tree))
    (tree / "placeholder.py").write_text("def kept():\n    return 4\n", encoding="utf-8")
    land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="none", cwd=str(tree))
    assert len(handed) == 8 and not any(os.path.exists(h[0]) for h in handed), "the message file, on every exit"
    body = git(tree, "log", "-1", "--format=%B")
    assert body.startswith("Placeholder change") and "No test was run (--tests none)." in body
    assert git(tree, "diff", "--cached", "--name-only") == ""
    # the operator in the main tree: the gate runs, `--tests none` is not read and writes no line
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-operator")
    (main / "placeholder.py").write_text("def kept():\n    return 3\n", encoding="utf-8")
    land.commit("ex-operator", "code", str(message), ["placeholder.py"], tests="none", cwd=str(main))
    assert calls["gate"] == [str(main)] and "No test was run" not in git(main, "log", "-1", "--format=%B")


def test_land_commit_runs_every_tests_given_or_refuses_what_one_run_cannot_say(tmp_path, monkeypatch, capsys):
    """notes/PLAN-TESTS-APPEND.md (mishmeret-operator's #1302: `--tests A --tests B` ran B alone, in silence). main()
    with commit() stubbed: two --tests handed on joined, one --tests with files and an option whole; `none`, an option
    (named) or an unclosed quote beside a second refused, exit 2, nothing handed on."""
    land = _land()
    handed = []
    monkeypatch.setattr(land, "commit", lambda role, kind, message, names, tests, *because: handed.append(tests))
    c = ["commit", "ex-builder", "code", "-F", "m.txt", "a.py"]
    for given, want in ((["tests/test_a.py"], "tests/test_a.py"),
                        (["tests/test_a.py", "tests/test_b.py"], "tests/test_a.py tests/test_b.py"),
                        (["tests/test_a.py tests/test_b.py -k x"], "tests/test_a.py tests/test_b.py -k x"),
                        (["none"], "none"), ([], None)):
        handed.clear()
        assert land.main(c + [w for t in given for w in ("--tests", t)]) == 0 and handed == [want], given
    for given, said in ((["none", "tests/test_b.py"], "--tests none runs no test"),
                        (["none", "none"], "--tests none runs no test"),
                        (["tests/test_a.py -k x", "tests/test_b.py"], "so -k in one applies to them all"),
                        (["tests/test_a.py", "tests/test_b.py -q"], "so -q in one applies to them all"),
                        (["tests/test_a.py -k 'x", "tests/test_b.py"], "--tests: No closing quotation")):
        handed.clear()
        with pytest.raises(SystemExit) as stopped:
            land.main(c + [w for t in given for w in ("--tests", t)])
        assert stopped.value.code == 2 and said in capsys.readouterr().err and handed == [], given


def test_land_commit_with_two_tests_files_runs_both(tmp_path, monkeypatch):
    """notes/PLAN-TESTS-APPEND.md, the case: a branch commit through main() naming two test files - the record of what
    ran holds both files' tests (f20fca4's check had counted the second file's alone). Placeholder repository."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    monkeypatch.setattr(land, "lane_check", lambda *a, **kw: (0, "placeholder"))
    message = tmp_path / "message.txt"
    message.write_text("Placeholder change\n", encoding="utf-8")
    (tree / "placeholder.py").write_text("def kept():\n    return 2\n", encoding="utf-8")
    (tree / "test_one.py").write_text("def test_one():\n    assert True\n", encoding="utf-8")
    (tree / "test_two.py").write_text("def test_two():\n    assert True\n", encoding="utf-8")
    ran, run = {}, land.run_pytest

    def recorded(*a, record=None, **kw):
        rc = run(*a, record=record, **kw)
        ran.update(record or {})
        return rc
    monkeypatch.setattr(land, "run_pytest", recorded)
    monkeypatch.chdir(tree)
    assert land.main(["commit", "ex-builder", "code", "-F", str(message), "placeholder.py",
                      "--tests", "test_one.py", "--tests", "test_two.py"]) == 0
    assert sorted(ran) == ["test_one.py::test_one", "test_two.py::test_two"] and set(ran.values()) == {"passed"}
    assert git(tree, "log", "-1", "--format=%s").strip() == "Placeholder change"


# A driver for a stopped land.py: the placeholder fixture, land.main (so its own signal handler), the Board's calls
# written to a file as they happen, and a step that waits ("waiting") - the frozen gate of a landing, whose copy's
# removal then takes 3 s, or a commit's lane check
_STOP_DRIVER = r'''
import os, pathlib, sys, time
import pytest
tests, tmp, log, what = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3], sys.argv[4]
sys.path.insert(0, tests)
import test_guard
tmp.mkdir(parents=True)
mp = pytest.MonkeyPatch()
land, main, tree, git, calls = test_guard._placeholder_clone_and_worktree(tmp, mp)


def note(word):
    with open(log, "a") as fh:
        fh.write(word + "\n")


def wait(*args, **kwargs):
    note("waiting")
    time.sleep(30)
    return 0


def board(repo, *args):
    if args[0] == "release":
        time.sleep(0.5)                                         # where a second signal lands
    note(args[0])
    return 0, "placeholder"


mp.setattr(land, "board", board)
(tree / "placeholder.py").write_text("def kept():\n    return 1\n\n\ndef added():\n    return 2\n", encoding="utf-8")
os.chdir(tree)
if what == "land":
    git(tree, "commit", "-q", "-am", "placeholder: a function added")
    mp.setattr(land, "run_gate", lambda t, name, *_: wait() if str(t).endswith(os.sep + "main") else 0)  # the frozen
    removal = land.shutil.rmtree

    def slow(path, **kwargs):
        note("removing")
        time.sleep(3)
        removal(path, **kwargs)
    mp.setattr(land.shutil, "rmtree", slow)
    land.main(["land", "ex-builder", "code", "--plan", "plan.md"])
else:
    (tmp / "message.txt").write_text("Placeholder change\n", encoding="utf-8")
    mp.setattr(land, "lane_check", lambda *a, **kw: (wait(), (0, "PASS"))[1])
    land.main(["commit", "ex-builder", "code", "-F", str(tmp / "message.txt"), "placeholder.py", "--tests", "none"])
'''


def _stopped(tmp_path, what, sig, kill_after, again=False):
    """Run the driver; once it waits, `sig` to each of its processes (`again`: once more 0.2 s later, in the release),
    then (`kill_after` s later) SIGKILL - what Claude Code's stop does (measured: SIGTERM to the command's group,
    SIGKILL ~1.5 s after). (exit, the Board's calls)."""
    import signal
    import subprocess
    import time
    driver, log = tmp_path / "driver.py", tmp_path / "board.log"
    tmp_path.mkdir()
    driver.write_text(_STOP_DRIVER, encoding="utf-8")
    p = subprocess.Popen([sys.executable, "-B", str(driver), os.path.dirname(__file__), str(tmp_path / "t"), str(log),
                          what], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    deadline = time.time() + 60
    while not (log.exists() and "waiting" in log.read_text()):
        assert p.poll() is None and time.time() < deadline, p.communicate()[0][-2000:]
        time.sleep(0.05)

    def tree_of(pid):
        kids = subprocess.run(["pgrep", "-P", str(pid)], capture_output=True, text=True).stdout.split()
        return [pid] + [k for kid in kids for k in tree_of(int(kid))]
    group = tree_of(p.pid)
    for sent, then in [(sig, 0.2)] * again + [(sig, kill_after - 0.2 * again)] + [(signal.SIGKILL, 0)] * bool(kill_after):
        for pid in group:
            try:
                os.kill(pid, sent)
            except ProcessLookupError:
                pass
        time.sleep(then)
    p.communicate(timeout=30)
    return p.returncode, log.read_text().split()


def test_land_py_stopped_releases_the_hold_and_leaves_nothing_staged(tmp_path):
    """M07 item 6 (notes/PLAN-LAND-SIGNAL.md): a stop's SIGTERM, or SIGHUP, had ended land.py with no `finally` run - a
    stopped `land.py commit` in the main tree had left the Board's hold and its staged names (girsa-verifier's sweep,
    2026-11-09). Now: a landing stopped in its frozen gate releases the hold before the copy's slow removal, which
    SIGKILL then cuts short (girsa-verifier's MEDIUM 1 on the plan); the same under SIGHUP; a commit stopped in its
    lane check leaves nothing staged. Placeholder repositories, real signals."""
    import signal
    import subprocess
    rc, calls = _stopped(tmp_path / "term", "land", signal.SIGTERM, 1.47, again=True)    # a second one in the release
    assert "release" in calls and calls.index("release") < calls.index("removing"), (rc, calls)
    rc, calls = _stopped(tmp_path / "hup", "land", signal.SIGHUP, 0)
    assert rc == 128 + signal.SIGHUP and "release" in calls, (rc, calls)
    rc, calls = _stopped(tmp_path / "commit", "commit", signal.SIGTERM, 1.47)
    staged = subprocess.run(["git", "-C", str(tmp_path / "commit" / "t" / "worktree"), "diff", "--cached", "--name-only"],
                            capture_output=True, text=True, check=True).stdout
    assert rc == 128 + signal.SIGTERM and staged == "", (rc, staged)


def test_a_landings_copies_lie_in_a_place_of_their_own(tmp_path, monkeypatch, capsys):
    """Board #235 A (notes/PLAN-GATE-PLACE.md): on a Mac, a landing outside a fence makes its copies in one place of
    their own, empty again after a landing that passed, one that went red and one stopped with time to remove them.
    What a stopped one left is named with its date by the next, and not taken away; a link in the place is refused.
    Inside a fence, and on another system, the copies lie in scratch as before. A placeholder repository."""
    import shutil
    import time
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    place, scratch = tmp_path / "copies", tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setattr(land.tempfile, "tempdir", str(scratch))
    monkeypatch.setattr(land.sys, "platform", "darwin")
    monkeypatch.setattr(land, "_whole", lambda src, dst, name: shutil.copytree(src, dst, symlinks=True))
    monkeypatch.setattr(land.fence, "inside", lambda: False)

    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("MISHMERET_TEST_COPIES")
    home = land.pwd.getpwuid(os.getuid()).pw_dir
    assert land._copies_place() == os.path.join(home, "Library", "Caches", "mishmeret-land")       # asked, not made
    monkeypatch.setenv("MISHMERET_TEST_COPIES", str(place))
    with monkeypatch.context() as other:
        other.setattr(land.sys, "platform", "linux")
        assert land._copies_place() is None

    def landed(gate=lambda tree: 0):
        """One more commit landed: the folders its gates ran in, under `place` or `scratch`."""
        ran = []
        monkeypatch.setattr(land, "run_gate", lambda tree, name, *_: ran.append(str(tree)) or gate(str(tree)))
        with open(tree / "placeholder.py", "a", encoding="utf-8") as fh:
            fh.write("# one more line\n")
        git(tree, "commit", "-q", "-am", "placeholder: one more line")
        try:
            land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
        finally:
            landed.ran = ran
        return ran

    def stop(tree):
        if tree.endswith(os.sep + "main"):
            raise SystemExit(143)                       # what land.py's own handler makes of a SIGTERM
        return 0
    under = lambda folder: len(landed.ran) >= 1 and all(t.startswith(str(folder) + os.sep) for t in landed.ran)
    assert len(landed()) == 3 and under(place) and os.listdir(place) == [], landed.ran
    assert place.stat().st_mode & 0o777 == 0o700
    with pytest.raises(land.Red):
        landed(lambda tree: 1)
    assert under(place) and os.listdir(place) == [], landed.ran
    with pytest.raises(SystemExit):
        landed(stop)
    assert under(place) and os.listdir(place) == [], landed.ran
    assert "also in" not in capsys.readouterr().out

    left = place / "placeholder-land-left"
    left.mkdir()
    (place / ".DS_Store").write_text("", encoding="utf-8")
    noon = time.mktime((2030, 1, 2, 12, 0, 0, 0, 0, -1))
    os.utime(left, (noon, noon))
    landed()
    said = [line for line in capsys.readouterr().out.splitlines() if "also in" in line]
    assert said == [f"  also in {place}: placeholder-land-left, of 2030-01-02: a landing that was stopped, unless one "
                    "is running"]
    assert sorted(os.listdir(place)) == [".DS_Store", "placeholder-land-left"]

    shutil.rmtree(place)
    place.symlink_to(scratch)
    with pytest.raises(land.Refused, match="is a link"):
        landed()
    assert landed.ran == [] and os.listdir(scratch) == []
    place.unlink()
    monkeypatch.setattr(land.fence, "inside", lambda: True)
    landed()
    assert under(scratch) and os.listdir(scratch) == [] and not place.exists(), landed.ran


def test_land_compares_the_gate_with_mains_test_by_test(tmp_path, monkeypatch, capsys):
    """notes/PLAN-TEST-AUDIT-CODE.md item 3 (the test audit's finding 3; V162 MEDIUM 1): main's gate runs beside the
    branch's at a code landing, and the two records are compared by id. A swap - one test skipped, another added, the
    count unchanged - is refused, and lands on the reviewer's words; then the audit's own attack, a conftest that skips
    every test (exit 0), is refused, and so is its other narrowing, a `-k` in an ini file; and an id main passed that
    the branch does not collect (V167 MEDIUM 2) is lost. Real pytest, a placeholder repository."""
    real_gate = _land().run_gate
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    monkeypatch.setattr(land, "run_gate", real_gate)
    monkeypatch.setitem(land.GATE_SETS, "landing", ["tests"])
    monkeypatch.setattr(land.fence, "inside", lambda: False)                   # wherever this test itself runs
    monkeypatch.setattr(land, "_frozen_gate", lambda where, copy: None)        # main after the landing: not this test's
    (main / "tests").mkdir()
    (main / "tests" / "test_p.py").write_text("def test_a():\n    pass\n\n\ndef test_b():\n    pass\n", encoding="utf-8")
    git(main, "add", "tests")
    git(main, "commit", "-q", "-m", "placeholder: two tests")
    git(tree, "rebase", "-q", "main")
    left_out = "sk" + "ip"                      # built in pieces: the lane check reads a test file's added words (#340)
    swapped = ("import pytest\n\n\ndef test_a():\n    pass\n\n\n" + "@pytest.mark." + left_out
               + "\ndef test_b():\n    pass\n\n\ndef test_c():\n    pass\n")
    (tree / "tests" / "test_p.py").write_text(swapped, encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: test_b out, test_c in")
    tip = git(main, "rev-parse", "main").strip()
    with pytest.raises(land.Refused, match=r"the branch passes 2 tests and main 2; passed on main and skipped, "
                                           r"xfailed, deselected or not collected here \(1\): tests/test_p.py::test_b "
                                           r"- the suite narrowed.*--because-tests"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md", because="a word for a path")    # Board #197 A
    assert git(main, "rev-parse", "main").strip() == tip
    head = land.land("ex-builder", "code", cwd=str(tree), plan="plan.md", because_tests="placeholder words")
    assert git(main, "rev-parse", "main").strip() == head
    out = capsys.readouterr().out
    assert "THE GATE, ON THE REVIEWER'S WORD (placeholder words): the branch passes 2 tests and main 2" in out, out
    assert f"gate (landing) on main {tip[:8]} in " in out, out
    assert "inside a fence" not in out, out         # test_b was left out, and the gate ran in none
    monkeypatch.setattr(land.fence, "inside", lambda: True)
    hook = "pytest_collection_" + "modifyitems"
    (tree / "tests" / "conftest.py").write_text(f"import pytest\n\n\ndef {hook}(items):\n    for item in items:\n"
                                               f"        item.add_marker(pytest.mark.{left_out})\n", encoding="utf-8")
    git(tree, "add", "tests/conftest.py")
    git(tree, "commit", "-q", "-m", "placeholder: every test out")
    with pytest.raises(land.Refused, match=r"the branch passes 0 tests and main 2; passed on main and skipped, "
                                           r"xfailed, deselected or not collected here \(2\): tests/test_p.py::test_a, "
                                           r"tests/test_p.py::test_c"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert git(main, "rev-parse", "main").strip() == head
    assert f"  3 tests {left_out}ped; this gate ran inside a fence\n" in capsys.readouterr().out       # Board #198 A
    # the audit's other narrowing (C, item 9): a `-k` in an ini file the gate's pytest reads, no test file touched
    git(tree, "rm", "-q", "tests/conftest.py")
    (tree / "pytest.ini").write_text("[pytest]\naddopts = -k test_c\n", encoding="utf-8")
    git(tree, "add", "pytest.ini")
    git(tree, "commit", "-q", "-m", "placeholder: the conftest out, an ini's -k in")
    with pytest.raises(land.Refused, match=r"the branch passes 1 tests and main 2; passed on main and skipped, "
                                           r"xfailed, deselected or not collected here \(1\): tests/test_p.py::test_a"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert git(main, "rev-parse", "main").strip() == head
    assert "inside a fence" not in capsys.readouterr().out          # deselected by the ini: none left out
    assert land.compared({"a": "passed", "b": "passed"}, {"a": "passed", "b": "failed"}) == (1, 2, [])   # (a) alone
    assert land.compared({"a": "passed"}, {"a": "deselected", "b": "passed"}) == (1, 1, ["a"])
    # V167 MEDIUM 2: a file renamed out of pytest's pattern, a trivial test added - its ids not collected at all
    renamed = {"t_a": "passed", "t_c": "passed"}
    assert land.compared({"t_a": "passed", "q::t_d": "passed"}, renamed) == (2, 2, ["q::t_d"])


def _names_landing(tmp_path, monkeypatch, files):
    """The fixture of the names before the hold (notes/PLAN-NAMES-CHECK.md): a placeholder main and worktree, the check
    itself and real pytest collections, `files` ({path: text}) committed on main as the base, the worktree rebased onto
    it; each collection's label kept in `labels`, and the landing's own folder in `made`."""
    real = _land()._names_before_hold
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    monkeypatch.setattr(land, "_names_before_hold", real)
    monkeypatch.setitem(land.GATE_SETS, "landing", ["tests"])
    monkeypatch.setattr(land, "_frozen_gate", lambda where, copy: None)
    for path, text in files.items():
        (main / path).parent.mkdir(exist_ok=True)
        (main / path).write_text(text, encoding="utf-8")
    git(main, "add", ".")
    git(main, "commit", "-q", "-m", "placeholder: the base's tests")
    git(tree, "rebase", "-q", "main")
    labels, made = [], []
    monkeypatch.setattr(land, "collect_names", lambda t, record, label, real=land.collect_names: labels.append(
        label.split()[3]) or real(t, record, label))
    monkeypatch.setattr(land.tempfile, "mkdtemp", lambda real=land.tempfile.mkdtemp, **kw: made.append(real(**kw))
                        or made[-1])
    return land, main, tree, git, calls, labels, made


_TWO = "def test_a():\n    pass\n\n\ndef test_b():\n    pass\n"


def test_a_test_the_branch_removed_is_refused_before_the_hold(tmp_path, monkeypatch, capsys):
    """notes/PLAN-NAMES-CHECK.md (#965, the reviewer's #89 A; #1048): a test the branch removed - deleted, renamed, or
    deselected by an ini's `-k` - is refused before main is held, no gate run, the landing's folder removed with its
    clone (LOW 1); main's tip is collected only when the base holds a test the head lacks (LOW 2); with the reviewer's
    words it is said, and the landing goes on. Real pytest, a placeholder repository."""
    land, main, tree, git, calls, labels, made = _names_landing(tmp_path, monkeypatch, {"tests/test_p.py": _TWO})
    tip = git(main, "rev-parse", "main").strip()
    named = (r"before the hold, the branch's head deselects or no longer collects tests main [0-9a-f]{8} and the "
             r"branch's base [0-9a-f]{8} both collect \(1\): tests/test_p.py::test_b - the suite narrowed")
    for i, (what, text) in enumerate((("deleted", "def test_a():\n    pass\n"),
                                      ("renamed", _TWO.replace("test_b", "test_b2")))):
        (tree / "tests" / "test_p.py").write_text(text, encoding="utf-8")
        git(tree, "commit", "-q", "-am", f"placeholder: test_b {what}")
        with pytest.raises(land.Refused, match=named):
            land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
        assert calls["board"] == [] and calls["gate"] == [], (what, calls)    # never held, no gate run
        assert sorted(labels[:2]) == ["base", "head"] and labels[2:] == ["tip"], (what, labels)
        assert len(made) == i + 1 and not os.path.exists(made[-1]), (what, made)
        assert git(main, "rev-parse", "main").strip() == tip
        labels.clear()
    git(tree, "reset", "-q", "--hard", "HEAD~2")
    (tree / "pytest.ini").write_text("[pytest]\naddopts = -k 'not test_a'\n", encoding="utf-8")
    git(tree, "add", "pytest.ini")
    git(tree, "commit", "-q", "-m", "placeholder: an ini's -k")
    with pytest.raises(land.Refused, match=r"both collect \(1\): tests/test_p.py::test_a - the suite narrowed"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md", because="a word for a path")    # Board #197 A
    capsys.readouterr()
    head = land.land("ex-builder", "code", cwd=str(tree), plan="plan.md", because_tests="placeholder words")
    assert git(main, "rev-parse", "main").strip() == head and "hold" in calls["board"]
    assert "THE NAMES, ON THE REVIEWER'S WORD (placeholder words): before the hold, " in capsys.readouterr().out
    # nothing removed: the base holds nothing the head lacks - main's tip is not collected
    labels.clear()
    (tree / "tests" / "test_q.py").write_text("def test_q():\n    pass\n", encoding="utf-8")
    git(tree, "add", "tests/test_q.py")
    git(tree, "commit", "-q", "-m", "placeholder: a test added")
    capsys.readouterr()
    land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert sorted(labels) == ["base", "head"], labels
    assert "the names before the hold: the head collects every test the base does" in capsys.readouterr().out


def test_the_names_before_the_hold_leave_mains_own_changes_to_main(tmp_path, monkeypatch, capsys):
    """notes/PLAN-NAMES-CHECK.md (#1045, the architect's (a) and (b); #1048 NOTE 1): main's newer test, and main's own
    removal since the base - made on the branch too, where base and head alone would read it as the branch's - are not
    the branch's; the branch's removal and rename are; the early check's lost
    ids are a subset of the gate's, on the gates' real outcomes for the rebased branch; a collection that fails
    decides nothing, left to the gates. Real pytest, a placeholder repository."""
    one = lambda name: f"def {name}():\n    pass\n"
    real_gate = _land().run_gate                                # before the fixture puts its stand-in there
    land, main, tree, git, calls, labels, made = _names_landing(tmp_path, monkeypatch, {
        f"tests/test_{n}.py": one(f"test_{n}") for n in "abce"})
    git(tree, "rm", "-q", "tests/test_b.py")                                    # the branch's removal
    (tree / "tests" / "test_c.py").write_text(one("test_c2"), encoding="utf-8")       # the branch's rename
    git(tree, "rm", "-q", "tests/test_e.py")                                    # main's own removal, made here too
    git(tree, "commit", "-q", "-am", "placeholder: test_b out, test_c renamed, test_e out")
    (main / "tests" / "test_n.py").write_text(one("test_n"), encoding="utf-8")        # main's newer test
    git(main, "add", "tests/test_n.py")
    git(main, "rm", "-q", "tests/test_e.py")                                    # main's own removal
    git(main, "commit", "-q", "-m", "placeholder: main moves on")
    lost = []
    monkeypatch.setattr(land, "compared", lambda m, b, real=land.compared: lost.append(real(m, b)[2]) or real(m, b))
    with pytest.raises(land.Refused, match=r"both collect \(2\): tests/test_b.py::test_b, tests/test_c.py::test_c - "):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert lost == [["tests/test_b.py::test_b", "tests/test_c.py::test_c"]], lost
    monkeypatch.setattr(land, "run_gate", real_gate)
    land.land("ex-builder", "code", cwd=str(tree), plan="plan.md", because_tests="placeholder words")
    assert len(lost) == 3 and lost[1] == lost[0] and set(lost[1]) <= set(lost[2]), lost    # the architect's (b)
    # a collection that fails decides nothing: the gates do
    git(tree, "rm", "-q", "tests/test_a.py")
    git(tree, "commit", "-q", "-m", "placeholder: test_a out")

    def no_record():
        raise land.Refused("placeholder: no record")

    def unread():       # #1062 LOW 1: anything else run_pytest may raise - a record unread, an OSError
        raise ValueError("placeholder: a record unread")
    collect = land.collect_names
    for side, fails in (("base", lambda: 1), ("base", no_record), ("base", unread), ("head", unread)):
        monkeypatch.setattr(land, "collect_names", lambda t, record, label, s=side, f=fails: (
            f() if label.split()[3] == s else collect(t, record, label)))
        capsys.readouterr()
        with pytest.raises(land.Refused, match=r"passed on main and skipped, xfailed, deselected or not collected here "
                                               r"\(1\): tests/test_a.py::test_a"):
            land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
        out = capsys.readouterr().out
        assert f"the names before the hold: the collection at the {side} " in out and "decides nothing" in out, out


def test_the_record_reads_a_collection_only_under_collect_only(tmp_path, monkeypatch):
    """notes/PLAN-NAMES-CHECK.md item 8: pytest_record writes `collected` for each test a `--collect-only` collects and
    `deselected` beside it; a run that runs the tests writes their outcomes alone, as the gate reads them."""
    land = _land()
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_p.py").write_text(_TWO, encoding="utf-8")
    (tmp_path / "pytest.ini").write_text("[pytest]\naddopts = -k 'not test_b'\n", encoding="utf-8")
    collected, ran = {}, {}
    assert land.run_pytest("placeholder", str(tmp_path), ["tests", "--collect-only"], None, collected) == 0
    assert collected == {"tests/test_p.py::test_a": "collected", "tests/test_p.py::test_b": "deselected"}, collected
    assert land.run_pytest("placeholder", str(tmp_path), ["tests"], None, ran) == 0
    assert ran == {"tests/test_p.py::test_a": "passed", "tests/test_p.py::test_b": "deselected"}, ran
    # a run cut short (-x): the tests it never ran are absent, not `collected` - lost to compared(), as before
    (tmp_path / "tests" / "test_x.py").write_text("def test_f():\n    assert 0\n\n\ndef test_g():\n    pass\n",
                                                  encoding="utf-8")
    cut = {}
    assert land.run_pytest("placeholder", str(tmp_path), ["tests/test_x.py", "-x"], None, cut) == 1
    assert cut == {"tests/test_x.py::test_f": "failed"}, cut


def test_a_stop_in_the_names_before_the_hold_kills_the_bases_collection(tmp_path, monkeypatch):
    """notes/PLAN-NAMES-CHECK.md: the base's collection runs beside the head's; a stop in the head's kills it
    (check.stop_all, as the gate beside main's does), so the landing ends now, not when a slow collection does."""
    import time
    import check as check_py
    monkeypatch.setattr(check_py, "STOPPING", [])
    land, main, tree, git, calls, labels, made = _names_landing(tmp_path, monkeypatch, {
        "tests/conftest.py": "import time\ntime.sleep(60)\n", "tests/test_p.py": _TWO})
    collect = land.collect_names

    def stopped(t, record, label):
        if label.split()[3] == "head":
            raise KeyboardInterrupt
        return collect(t, record, label)
    monkeypatch.setattr(land, "collect_names", stopped)
    started = time.monotonic()
    with pytest.raises(KeyboardInterrupt):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert time.monotonic() - started < 20 and calls["board"] == [] and not os.path.exists(made[-1])


def test_a_code_landing_needs_the_verifiers_typed_ready_to_land_on_its_head(tmp_path, monkeypatch):
    """notes/PLAN-TEST-AUDIT-CODE.md item 6 (the test audit's finding 2; mishmeret-architect's conditions 5 and 7; V162
    MEDIUM 2): a code landing is refused with no READY TO LAND typed by the verifier to the role - NOT YET, or the word
    from another role, does not count; it matches the head by sha, a later doc-only commit passes and a later code
    commit does not; a clean hand rebase keeps it (patch-id); the verifier's own landing and a main-tree code commit
    take the reviewer's words; the switch off, no check. Placeholder repository and Board."""
    import board
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    monkeypatch.setattr(land, "LAND_VERDICT", True)

    def lanes(repo, role, doc_only=False, rng=None, **kw):     # the doc-only test as the lane check's: .md alone
        paths = git(tree, "diff", "--name-only", *rng.split("..")).split() if doc_only and rng else []
        return (1 if any(not p.endswith(".md") for p in paths) else 0), "PASS"
    monkeypatch.setattr(land, "lane_check", lanes)
    where = land.Where(str(tree))
    (tree / "placeholder.py").write_text("def kept():\n    return 2\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: a code change")
    head = git(tree, "rev-parse", "HEAD").strip()
    with pytest.raises(land.Refused, match="no READY TO LAND from ex-verifier names this branch's head"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    board.send("ex-verifier", "ex-builder", "placeholder findings", "NOT YET", head)
    board.send("ex-operator", "ex-builder", "placeholder, not the verifier", "READY TO LAND", head)
    board.send("ex-verifier", "ex-operator", "placeholder, to another role", "READY TO LAND", head)
    assert "no READY TO LAND" in land.verdict_refusal(where, "ex-builder", None)
    board.send("ex-verifier", "ex-builder", "placeholder verdict", "READY TO LAND", head)
    assert land.verdict_refusal(where, "ex-builder", None) is None
    # V172 MEDIUM 2: a change of indentation alone, straight after the verdict, is a change - `--stable`'s id had not
    # seen it, so the new head matched the verdict itself with nothing after it to check
    (tree / "placeholder.py").write_text("def kept():\n        return 2\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: indentation alone")
    moved = git(tree, "rev-parse", "--short=8", "HEAD").strip()
    assert f"and {moved} after it change(s) more than documents" in land.verdict_refusal(where, "ex-builder", None)
    git(tree, "reset", "-q", "--hard", "HEAD~1")
    (tree / "notes.md").write_text("placeholder state\n", encoding="utf-8")        # a state commit after the verdict
    git(tree, "add", "notes.md")
    git(tree, "commit", "-q", "-m", "placeholder: the state")
    assert land.verdict_refusal(where, "ex-builder", None) is None
    (tree / "placeholder.py").write_text("def kept():\n    return 3\n", encoding="utf-8")    # a code NIT after it
    git(tree, "commit", "-q", "-am", "placeholder: a NIT")
    nit = git(tree, "rev-parse", "--short=8", "HEAD").strip()
    assert f"names {head[:8]}, and {nit} after it change(s) more than documents" in land.verdict_refusal(
        where, "ex-builder", None)
    git(tree, "reset", "-q", "--hard", "HEAD~1")
    # a clean rebase by hand onto a main that moved: every sha new, the range's patch-id the verdict's
    (main / "elsewhere.txt").write_text("placeholder\n", encoding="utf-8")
    git(main, "add", "elsewhere.txt")
    git(main, "commit", "-q", "-m", "placeholder: another landing")
    git(tree, "merge", "-q", "--no-edit", "main")       # merged in instead: the verdict's change is no longer the range's
    why = land.verdict_refusal(where, "ex-builder", None)
    assert f"is READY TO LAND (#{max(board.messages())}, on {head[:8]})" in why and "is merged in after it" in why, why
    board.send("ex-verifier", "ex-builder", "placeholder findings", "NOT YET", head)         # the newest word is said
    assert f"is NOT YET (#{max(board.messages())}, on {head[:8]})" in land.verdict_refusal(where, "ex-builder", None)
    board.send("ex-verifier", "ex-builder", "placeholder verdict", "READY TO LAND", head)
    git(tree, "reset", "-q", "--hard", "HEAD~1")
    git(tree, "rebase", "-q", "main")
    assert head not in git(tree, "rev-list", "main..HEAD").split()
    assert land.verdict_refusal(where, "ex-builder", None) is None
    # THE LAST WORD COUNTS (Board #180 A): a NOT YET after the READY TO LAND takes it back, on the same head, on the same
    # change under a new sha, or on a later commit of documents alone; one on a change the branch no longer has does not
    said = lambda word, sha: board.send("ex-verifier", "ex-builder", "placeholder word", word, sha)
    rebased, noted = git(tree, "rev-list", "main..HEAD~1").split()[0], git(tree, "rev-parse", "HEAD").strip()
    for taken in (head, rebased, noted):
        said("NOT YET", taken)
        why = land.verdict_refusal(where, "ex-builder", None)
        assert why and "no READY TO LAND stands" in why and f"is NOT YET (#{max(board.messages())}, on {taken[:8]})" in why
        with pytest.raises(land.Refused, match="last word on it is NOT YET"):
            land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
        said("READY TO LAND", head)
        assert land.verdict_refusal(where, "ex-builder", None) is None, taken
    said("NOT YET", git(tree, "rev-parse", nit).strip())        # the NIT that was taken out of the branch
    assert land.verdict_refusal(where, "ex-builder", None) is None
    said("NOT YET", noted)                       # its document written again since: the word is on the code under it
    git(tree, "commit", "-q", "--amend", "--allow-empty", "-m", "placeholder: the state again")
    (tree / "notes.md").write_text("placeholder state, again\n", encoding="utf-8")
    git(tree, "commit", "-q", "-a", "--amend", "-m", "placeholder: the state again")
    assert f"is NOT YET (#{max(board.messages())}" in land.verdict_refusal(where, "ex-builder", None)
    said("READY TO LAND", head)
    # no role verifies itself; the switch off
    assert "verifies the others' code, not its own" in land.verdict_refusal(where, "ex-verifier", None)
    assert land.verdict_refusal(where, "ex-verifier", "placeholder words") is None
    monkeypatch.setattr(land, "LAND_VERDICT", False)
    assert land.verdict_refusal(where, "ex-builder", None) is None and land.verdict_refusal(
        where, "ex-verifier", None) is None
    monkeypatch.setattr(land, "LAND_VERDICT", True)
    landed = land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert git(main, "rev-parse", "main").strip() == landed
    # a code commit in the main tree: the reviewer's words
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-operator")
    message = tmp_path / "message.txt"
    message.write_text("Placeholder change in main\n", encoding="utf-8")
    (main / "placeholder.py").write_text("def kept():\n    return 4\n", encoding="utf-8")
    with pytest.raises(land.Refused, match="a code commit in the main tree has no head for ex-verifier's verdict"):
        land.commit("ex-operator", "code", str(message), ["placeholder.py"], cwd=str(main))


def test_a_verdict_taken_back_while_the_gate_runs_stops_the_landing(tmp_path, monkeypatch):
    """Board #180 A; mishmeret-verifier's MEDIUM 1 (#2381): a NOT YET sent while the landing's gate runs is read before
    main moves. It is asked of the head as it was before the rebase: main changed a line beside the branch's, so the
    rebased change has another patch-id, and a landing that no word stops still lands. Placeholder repository, Board."""
    import board
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    monkeypatch.setattr(land, "LAND_VERDICT", True)
    lines = [f"n{i} = {i}\n" for i in range(1, 10)]
    write = lambda at, n: (at / "n.py").write_text("".join(lines[:n - 1] + [f"n{n} = 0\n"] + lines[n:]), encoding="utf-8")
    (main / "n.py").write_text("".join(lines), encoding="utf-8")
    git(main, "add", "n.py")
    git(main, "commit", "-q", "-m", "placeholder: the lines")
    git(tree, "rebase", "-q", "main")
    write(tree, 5)
    git(tree, "commit", "-q", "-am", "placeholder: the change")
    head = git(tree, "rev-parse", "HEAD").strip()
    write(main, 2)
    git(main, "commit", "-q", "-am", "placeholder: a line beside it")
    old = git(main, "rev-parse", "main").strip()
    said = lambda word: board.send("ex-verifier", "ex-builder", "placeholder word", word, head)
    said("READY TO LAND")
    quiet = land.run_gate
    monkeypatch.setattr(land, "run_gate", lambda *a: said("NOT YET") and quiet(*a))
    with pytest.raises(land.Refused, match="last word on it is NOT YET"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert calls["gate"] and calls["board"][-1] == "release" and git(main, "rev-parse", "main").strip() == old
    git(tree, "reset", "-q", "--hard", head)
    said("READY TO LAND")
    monkeypatch.setattr(land, "run_gate", quiet)
    landed = land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    top = lambda sha: land._patch_id(str(tree), f"{sha}^", sha)
    assert git(main, "rev-parse", "main").strip() == landed != head and top(landed) != top(head)


def test_a_stop_in_the_branchs_gate_ends_mains_gate_beside_it(tmp_path, monkeypatch):
    """V167 MEDIUM 1: each gate's pytest runs in a group of its own (its time limit), out of reach of a stop's SIGTERM
    to land.py's group; a stop met in the branch's gate (the SystemExit land.py's handler raises) kills main's gate too
    before the join, so the landing is out well within a stop's ~1.5 s grace. Placeholder repository."""
    import threading
    import time
    import check as check_py
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    monkeypatch.setattr(check_py, "STOPPING", [])
    seen = []

    def gate(t, name, record=None, label=None):
        if t.endswith(os.sep + "tip"):          # main's: a long run in a group of its own
            seen.append(threading.current_thread().name)
            return check_py.run_to_log(["sleep", "60"], timeout=600)[0]
        for _ in range(200):                    # the branch's: the stop comes once main's gate is running
            if check_py.LIVE:
                break
            time.sleep(0.05)
        raise SystemExit(128 + 15)
    monkeypatch.setattr(land, "run_gate", gate)
    copy = tmp_path / "copy"
    copy.mkdir()
    started = time.monotonic()
    with pytest.raises(SystemExit):
        land._gate_beside_main(land.Where(str(tree)), git(main, "rev-parse", "main").strip(), None, str(copy))
    assert time.monotonic() - started < 10 and seen and check_py.LIVE == set(), (seen, check_py.LIVE)


def test_a_stop_after_the_branchs_gate_ends_mains_still_running(tmp_path, monkeypatch):
    """mishmeret-verifier's #3171, LOW 1: side by side, the branch's gate done and main's not, a stop was met in the
    join, outside what calls stop_all, and land.py waited for main's whole suite. A real SIGTERM, to a handler like
    land.py's own."""
    import signal
    import threading
    import time
    import check as check_py
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    monkeypatch.setattr(check_py, "STOPPING", [])

    def stop(*_):
        raise SystemExit(128 + 15)

    def gate(t, name, record=None, label=None):
        if t.endswith(os.sep + "tip"):
            return check_py.run_to_log(["sleep", "20"], timeout=600)[0]
        for _ in range(200):                    # the branch's: done once main's runs, and the stop comes after it
            if check_py.LIVE:
                break
            time.sleep(0.05)
        threading.Timer(0.5, os.kill, (os.getpid(), signal.SIGTERM)).start()
        return 0
    monkeypatch.setattr(land, "run_gate", gate)
    copy = tmp_path / "copy"
    copy.mkdir()
    before = signal.signal(signal.SIGTERM, stop)
    started = time.monotonic()
    try:
        with pytest.raises(SystemExit):
            land._gate_beside_main(land.Where(str(tree)), git(main, "rev-parse", "main").strip(), None, str(copy))
    finally:
        signal.signal(signal.SIGTERM, before)
    assert time.monotonic() - started < 15 and check_py.LIVE == set(), check_py.LIVE


def test_under_pressure_mains_gate_runs_after_the_branchs(tmp_path, monkeypatch, capsys):
    """Board #246 A (notes/PLAN-TWO-GATES.md): under pressure main's gate starts once the branch's has ended, otherwise
    while it runs, and the landing says which and why. After it, too: the two are compared, a red branch raises (main's
    is then not run), main's own failure is refused with its words, and a stop in main's gate stays a stop."""
    import threading
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    where, tip = land.Where(str(tree)), git(main, "rev-parse", "main").strip()
    ran, mains = [], threading.Event()
    does = {"branch": lambda: 0, "main": lambda: 0}

    def gate(t, name, record=None, label=None):
        side = "main" if t.endswith(os.sep + "tip") else "branch"
        ran.append(side + " begins")
        if side == "main":
            mains.set()
        else:
            ran.append("together" if mains.wait(0.5 if pressed else 10) else "alone")
        record.update({"t::a": "passed"} if side == "branch" else {"t::a": "passed", "t::b": "passed"})
        rc = does[side]()
        ran.append(side + " ends")
        return rc
    monkeypatch.setattr(land, "run_gate", gate)

    def run(n):
        ran.clear()
        mains.clear()
        (tmp_path / n).mkdir()
        land._gate_beside_main(where, tip, None, str(tmp_path / n))
    for pressed, way in ((False, "side by side"), (True, "one after the other")):
        monkeypatch.setattr(land, "pressure", lambda: (pressed, "placeholder why"))
        with pytest.raises(land.Refused, match=r"not collected here \(1\): t::b"):
            run(way)
        assert f"  the branch's gate and main's run {way}: placeholder why\n" in capsys.readouterr().out
        assert ("together" in ran) is not pressed, ran
    assert ran == ["branch begins", "alone", "branch ends", "main begins", "main ends"]

    def fault():
        raise land.Refused("placeholder fault")
    does["main"] = fault
    with pytest.raises(land.Refused, match="did not finish: placeholder fault"):
        run("fault")

    def stop():
        raise SystemExit(128 + 15)
    does["main"] = stop
    with pytest.raises(SystemExit):
        run("stop")
    does["branch"] = lambda: 1
    with pytest.raises(land.Red):
        run("red")
    assert ran == ["branch begins", "alone", "branch ends"]


def test_what_counts_as_pressure(tmp_path, monkeypatch):
    """Board #246 A: low resource mode on, on this project's Board or on that of a project in `projects` (one project runs
    the machine's watch), or macOS's memory level over 1. An old reading, a broken file, a project that cannot be read
    or a machine with neither reading is no pressure, and the words say what was not read."""
    import time
    import board
    land = _land()
    ours, theirs, stubs = tmp_path / "ours", tmp_path / "theirs", tmp_path / "bin"
    for d in (ours, theirs, stubs):
        d.mkdir()

    def other(name):
        if name == "Gone":
            raise land.config.ConfigError("placeholder")
        return {"board_dir": str(theirs)}
    monkeypatch.setattr(board, "board_dir", lambda: str(ours))
    monkeypatch.setattr(land.config, "other_project", other)
    monkeypatch.setitem(land._CFG, "projects", {"Gone": {}, "Other": {}})
    monkeypatch.setenv("PATH", str(stubs))         # no sysctl, until one is put here

    def watch(folder, mode, age=0):
        (folder / "cpu_watch.json").write_text(json.dumps({"mode": mode, "last": {"at": time.time() - age}}),
                                               encoding="utf-8")

    def level(text):
        (stubs / "sysctl").write_text('#!/bin/sh\n[ "$*" = "-n kern.memorystatus_vm_pressure_level" ] || exit 9\n'
                                      f"echo '{text}'\n", encoding="utf-8")
        (stubs / "sysctl").chmod(0o755)
    no_level = "macOS's memory level not read"
    assert land.pressure() == (False, f"low resource mode not read, {no_level}")
    for folder in (ours, theirs):
        watch(folder, "on")
        assert land.pressure() == (True, f"low resource mode on, {no_level}"), folder
        watch(folder, "on", age=board.CPU_STALE + 60)
        assert land.pressure() == (False, f"low resource mode not read, {no_level}"), folder
    watch(ours, "on")
    watch(theirs, "off")
    assert land.pressure()[0], "one watch's off does not undo another's on"
    (ours / "cpu_watch.json").write_text("[", encoding="utf-8")
    for read, under in (("1", False), ("2", True), ("4", True)):
        level(read)
        assert land.pressure() == (under, f"low resource mode off, macOS's memory level {read} (1 is normal)")
    level("unknown oid")
    assert land.pressure() == (False, f"low resource mode off, {no_level}")


def test_the_branch_is_gated_on_a_copy_that_no_one_edits(tmp_path, monkeypatch):
    """Board #182 A (notes/PLAN-182.md): the gate before the merge ran in the worktree, and a test read what the role
    had edited since. It runs in a copy: what git ignores is there, a link that leaves the worktree leads where it did,
    an edit or a commit in the worktree does not reach it, nor does git in the copy the worktree's index. An edit made
    before the copy is refused. Placeholder repository."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    (tmp_path / "beside").mkdir()
    (tmp_path / "beside" / "data.txt").write_text("outside\n", encoding="utf-8")
    (tree / ".gitignore").write_text("/cache.txt\n/deep\n/in\n", encoding="utf-8")
    git(tree, "add", ".gitignore")
    git(tree, "commit", "-q", "-m", "placeholder: what git ignores")
    (tree / "cache.txt").write_text("ignored\n", encoding="utf-8")
    (tree / "deep").mkdir()
    (tree / "deep" / "out").symlink_to("../../beside")          # below the top, as the case's own are (#2444, LOW 1)
    (tree / "in").symlink_to("cache.txt")
    head, seen = git(tree, "rev-parse", "HEAD").strip(), []

    def gate(t, name, record=None, label=None):
        if t.endswith(os.sep + "main"):
            return 0
        if t.endswith(os.sep + "branch"):
            (tree / "placeholder.py").write_text("edited = True\n", encoding="utf-8")
            with open(os.path.join(t, "placeholder.py"), encoding="utf-8") as fh:
                seen.append(fh.read())
            for n in ("cache.txt", "deep/out/data.txt", "in"):
                with open(os.path.join(t, n), encoding="utf-8") as fh:
                    seen.append(fh.read())
            seen.append((git(t, "rev-parse", "HEAD").strip(), git(t, "status", "--porcelain"), os.readlink(f"{t}/in")))
            git(t, "rm", "-q", "--cached", "plan.md")
            seen.append(git(tree, "diff", "--cached", "--name-only"))
        record["a"] = "passed"
        return 0
    monkeypatch.setattr(land, "run_gate", gate)
    land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert seen == ["def kept():\n    return 1\n", "ignored\n", "outside\n", "ignored\n", (head, "", "cache.txt"), ""]
    assert git(main, "rev-parse", "main").strip() == head
    assert (tree / "placeholder.py").read_text(encoding="utf-8") == "edited = True\n", "the role's edit stays"
    (tmp_path / "copy").mkdir()
    with pytest.raises(land.Refused, match="^placeholder.py edited in the worktree before the gate had its copy"):
        land._branch_copy(land.Where(str(tree)), str(tmp_path / "copy" / "branch"))


def test_land_refuses_a_main_clone_holding_another_branch_than_the_configs_main(tmp_path, monkeypatch):
    """One definition of main's branch (girsa-architect, the first project's ae09078f5, on notes/PLAN-REF-HOOK.md):
    where `guard.main` names it, a landing is refused while the main clone holds another - a wrong or stale name met
    at the next landing; named right, the branch lands. Placeholder repository."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    (tree / "plan.md").write_text("# A placeholder plan, changed\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: the plan changed")
    monkeypatch.setitem(land._CFG["guard"], "main", "trunk")
    with pytest.raises(land.Refused, match="the main clone has main checked out, and the config's guard.main names "
                                           "trunk"):
        land.land("ex-builder", "notes", cwd=str(tree))
    monkeypatch.setitem(land._CFG["guard"], "main", "main")
    land.land("ex-builder", "notes", cwd=str(tree))
    assert git(main, "rev-parse", "main") == git(tree, "rev-parse", "HEAD")


def test_land_lands_on_main_and_releases_the_hold_on_every_exit(tmp_path, monkeypatch, capsys):
    """tools/land.py land: a refused hold merges nothing; a red gate merges nothing and releases the hold; a stopped
    rebase releases the hold; a replayed commit continued with a wrong resolution is refused, after main moves too; taken
    back, checked at its stop and continued, it lands - main fast-forwarded and gated again on a frozen copy holding the
    live rulings file, the hold released. Placeholder repository."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch, hold_rc=1)
    (tree / "placeholder.py").write_text("def kept():\n    return 1\n\n\ndef added():\n    return 2\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: a function added")
    tip = git(main, "rev-parse", "main").strip()
    with pytest.raises(land.Refused, match="refused the hold"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert git(main, "rev-parse", "main").strip() == tip and calls["board"] == ["hold"]     # nothing held, nothing released
    monkeypatch.setattr(land, "board", lambda repo, *a: calls["board"].append(a[0]) or (0, "placeholder"))
    monkeypatch.setattr(land, "run_gate", lambda t, name, *_: calls["gate"].append(t) or 1)
    calls["board"].clear()
    with pytest.raises(land.Red):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert git(main, "rev-parse", "main").strip() == tip and calls["board"] == ["hold", "release"]
    # main moves with a change to the same function: the rebase stops, the file stamped, the hold released
    (main / "placeholder.py").write_text("def kept():\n    return 9\n", encoding="utf-8")
    git(main, "commit", "-q", "-am", "placeholder: main's change")
    monkeypatch.setattr(land, "run_gate", lambda t, name, *_: calls["gate"].append(t) or 0)
    calls["board"].clear()
    with pytest.raises(land.Refused, match="the rebase stopped on a conflict in placeholder.py"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert calls["board"] == ["hold", "release"]
    with pytest.raises(land.Refused, match="a rebase is still in progress"):     # mid-rebase HEAD names no branch
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    # CONTINUED WITH A WRONG RESOLUTION AND NO CHECK (girsa-verifier's MEDIUM 1 (a) on the build): the branch's function
    # lost - here its whole change, so git drops the emptied commit; the landing finds the commit left out and refuses,
    # and still does after main moves on (a resolution that keeps a part: the second-stop test below)
    import json
    import subprocess
    (tree / "placeholder.py").write_text("def kept():\n    return 9\n", encoding="utf-8")
    git(tree, "add", "placeholder.py")
    subprocess.run(["git", "-C", str(tree), "-c", "core.editor=true", "rebase", "--continue"], check=True,
                   capture_output=True)
    with pytest.raises(land.Refused, match="left out by the rebase: the branch does not hold its change"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    (main / "elsewhere.txt").write_text("placeholder\n", encoding="utf-8")
    git(main, "add", "elsewhere.txt")
    git(main, "commit", "-q", "-m", "placeholder: another landing meanwhile")
    with pytest.raises(land.Refused, match="left out by the rebase: the branch does not hold its change"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    # taken back to before its rebase, as the refusal says: it stops again, is checked at the stop, and lands
    git_dir = git(tree, "rev-parse", "--absolute-git-dir").strip()
    with open(os.path.join(git_dir, land.STAMP % "feature"), encoding="utf-8") as fh:
        before = json.load(fh)["before"]
    git(tree, "reset", "-q", "--hard", before)
    with pytest.raises(land.Refused, match="the rebase stopped on a conflict"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    (tree / "placeholder.py").write_text("def kept():\n    return 9\n", encoding="utf-8")     # the branch's side lost
    with pytest.raises(land.Red):
        land.check_conflict(["placeholder.py"], cwd=str(tree))
    (tree / "placeholder.py").write_text("def kept():\n    return 9\n\n\ndef added():\n    return 2\n", encoding="utf-8")
    land.check_conflict(["placeholder.py"], cwd=str(tree))
    git(tree, "add", "placeholder.py")
    subprocess.run(["git", "-C", str(tree), "-c", "core.editor=true", "rebase", "--continue"], check=True,
                   capture_output=True)
    # A PAGE FILE IN THE LANDING says the servers restart (girsa-verifier's LOW on step 4: `land.server.page` pinned by
    # no test)
    (tree / "page").mkdir()
    (tree / "page" / "look.js").write_text("// placeholder\n", encoding="utf-8")
    git(tree, "add", "page/look.js")
    git(tree, "commit", "-q", "-m", "placeholder: a page file")
    # THE FROZEN COPY IS GATED WITH THE LIVE RULINGS FILE (girsa-verifier's LOW 1): main's has a ruling git does not
    (main / "rulings.jsonl").write_text('{"placeholder": "a pending ruling"}\n{"placeholder": "a Save"}\n',
                                                 encoding="utf-8")
    seen = []
    monkeypatch.setattr(land, "run_gate", lambda t, name, *_: calls["gate"].append(t) or seen.append(
        open(os.path.join(t, "rulings.jsonl"), encoding="utf-8").read() if t.endswith(os.sep + "main") else None) or 0)
    calls["gate"].clear()
    head = land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert git(main, "rev-parse", "main").strip() == head
    assert "  the servers load: restart - page/look.js\n" in capsys.readouterr().out
    # the worktree's copy and main's tip beside it (in either order: a thread), then main's frozen copy
    assert calls["board"][-2:] == ["hold", "release"] and len(calls["gate"]) == 3
    beside = calls["gate"][:2]
    assert {os.path.basename(p) for p in beside if "example-land-" in p} == {"branch", "tip"}, beside
    assert "example-land-" in calls["gate"][2] and calls["gate"][2].endswith(os.sep + "main")
    assert seen[-1] == (main / "rulings.jsonl").read_text(encoding="utf-8")
    assert not os.path.exists(os.path.join(git_dir, land.STAMP % "feature"))


def test_land_releases_main_on_the_config_it_started_with_and_says_a_release_that_fails(tmp_path, monkeypatch, capsys):
    """notes/PLAN-LAND-RELEASE.md (Board #7; girsa-verifier's message #5): a landing whose rebase brought main's newer
    config into the worktree released main through a new board.py process, which the older pin's reader refused - main
    stayed held, unsaid, and every later landing was refused. Now: the release runs on the config land.py read at its
    start; a release that fails anyway - the Board's own refusal, a fault in its code - is said, with the command, and
    land.py exits non-zero; after a step that failed, the step's own error is the one raised. A project with no Board
    part is refused the hold, said, as before (mishmeret-verifier's LOW 2 on the plan). A placeholder project and
    Board."""
    import config
    import board as bd
    from conftest import write_project
    land = _land()
    real_board = land.board
    cfg = write_project(tmp_path / "project")
    monkeypatch.setenv("MISHMERET_CONFIG", cfg)
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-builder")
    monkeypatch.setattr(config, "_LOADED", {})
    config.load()                                               # read at land.py's start

    def rebased():                                              # the rebase brings a key this reader does not know
        with open(cfg, encoding="utf-8") as fh:
            raw = json.load(fh)
        with open(cfg, "w", encoding="utf-8") as fh:
            json.dump(dict(raw, a_newer_key=True), fh)
        return "landed"
    landing = (str(tmp_path), "ex-builder", "a placeholder landing")
    assert land._held(*landing, rebased, "placeholder: landed") == "landed"
    assert bd.held() is None, capsys.readouterr().out
    # the Board's own refusal, its sentence on stderr (mishmeret-verifier's NOTE 2): a release while holding nothing
    rc, output = land.board(str(tmp_path), "release", "--role", "ex-builder")
    assert rc == 2 and "ex-builder does not hold main" in output, (rc, output)

    def unwritable(role, session=None):
        raise OSError("placeholder: the Board's folder is not writable")
    real_release = bd.release
    monkeypatch.setattr(bd, "release", unwritable)              # a fault in the Board's own code: a status, said
    with pytest.raises(land.Refused, match="main is still held after 'a placeholder landing': placeholder: landed, "
                                           "and only the release failed"):
        land._held(*landing, lambda: "landed", "placeholder: landed")
    out = capsys.readouterr().out
    assert "OSError: placeholder: the Board's folder is not writable" in out and "MAIN IS STILL HELD" in out, out
    real_release("ex-builder")  # the hold left held is this session's own, which #102 keeps: freed, the next fresh
    monkeypatch.setattr(land, "board", lambda repo, *a: (2 if a[0] == "release" else 0, f"placeholder {a[0]}"))
    with pytest.raises(land.Refused, match=r"main is still held after 'a placeholder landing'.* `board.py release "
                                           r"--role ex-builder`"):
        land._held(*landing, lambda: "landed", "placeholder: landed")
    assert "MAIN IS STILL HELD by ex-builder: the release failed (exit 2)" in capsys.readouterr().out

    def red():
        raise land.Red("a placeholder gate is red")
    with pytest.raises(land.Red, match="a placeholder gate is red"):
        land._held(*landing, red, "placeholder: landed")
    assert "MAIN IS STILL HELD by ex-builder" in capsys.readouterr().out
    # A PROJECT WITH NO BOARD PART: board.py's import reads it and stops - the hold refused and said, never a traceback
    bare = write_project(tmp_path / "bare")
    with open(bare, encoding="utf-8") as fh:
        raw = json.load(fh)
    with open(bare, "w", encoding="utf-8") as fh:
        json.dump({k: v for k, v in raw.items() if k not in config.PARTS["board"]}, fh)
    monkeypatch.setenv("MISHMERET_CONFIG", bare)
    monkeypatch.delenv("MISHMERET_BOARD_DIR")
    monkeypatch.delitem(sys.modules, "board")                   # imported afresh, on this config
    monkeypatch.setattr(land, "board", real_board)
    with pytest.raises(land.Refused, match="the Board refused the hold"):
        land._held(*landing, lambda: "landed", "placeholder: landed")
    assert "board.py needs it" in capsys.readouterr().out


def test_land_keeps_a_hold_the_role_took_by_hand_and_says_its_own_line(tmp_path, monkeypatch, capsys):
    """#102 (girsa-operator's record, 2026-12-08 09:11Z): a role that held main by hand saw land.py take the hold again,
    print the hold command's "release it after the landing" as its own, and release it - the role's release then
    failed. Now this session's own hold is kept on every exit, its why unchanged (V109 NOTE 2); a hold whose session's
    process is gone is taken over and released as before (V109 NOTE 1); a fresh hold's line is land.py's own."""
    import config
    import board as bd
    from conftest import write_project
    land = _land()
    monkeypatch.setenv("MISHMERET_CONFIG", write_project(tmp_path / "project"))
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-builder")
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "s-hand")
    monkeypatch.delenv("CLAUDE_PID", raising=False)
    monkeypatch.setattr(config, "_LOADED", {})
    config.load()
    landing = (str(tmp_path), "ex-builder", "a placeholder landing")
    bd.hold("ex-builder", "the role's own")
    mine = bd.held()
    assert land._held(*landing, lambda: "landed", "placeholder: landed") == "landed"
    assert bd.held() == mine, "kept after a pass, its why the role's"
    assert "main already held by ex-builder by hand - kept after 'a placeholder landing'" in capsys.readouterr().out

    def red():
        raise land.Red("a placeholder gate is red")
    with pytest.raises(land.Red):
        land._held(*landing, red, "placeholder: landed")
    assert bd.held() == mine, "kept after a red"
    bd.release("ex-builder")
    # a fresh hold: land.py's own line, never the hand caller's hint, and released
    capsys.readouterr()
    assert land._held(*landing, lambda: "landed", "placeholder: landed") == "landed" and bd.held() is None
    out = capsys.readouterr().out
    assert "main held by ex-builder - land.py releases it" in out and "release it after the landing" not in out, out
    # a hold of another session of this role, its process gone: taken over and released, as before (NOTE 1)
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "s-gone")
    bd.hold("ex-builder", "a gone session's")
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "s-hand")
    assert land._held(*landing, lambda: "landed", "placeholder: landed") == "landed" and bd.held() is None
    # another role's hold is never this role's to keep: the Board refuses the hold, as before
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-operator")
    bd.hold("ex-operator", "the operator's")
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-builder")
    with pytest.raises(land.Refused, match="the Board refused the hold"):
        land._held(*landing, lambda: "landed", "placeholder: landed")


def test_a_release_that_fails_says_what_stands_a_landing_on_main_and_a_main_tree_commit_not_made(tmp_path, monkeypatch,
                                                                                                capsys):
    """mishmeret-verifier's LOW 3 and NOTE 1 on notes/PLAN-LAND-RELEASE.md: `_held`'s two callers. A landing whose
    release fails is on main - said, so it is not landed again; a main-tree code commit whose release fails after a
    green gate is not made, its names unstaged - said, so it is made again once main is free. Placeholder repository."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    monkeypatch.setattr(land, "board", lambda repo, *a: (2 if a[0] == "release" else 0, f"placeholder {a[0]}"))
    (tree / "placeholder.py").write_text("def kept():\n    return 2\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: a change")
    with pytest.raises(land.Refused, match="the branch is LANDED on main - do not land it again, and only the release "
                                           "failed"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert git(main, "rev-parse", "main") == git(tree, "rev-parse", "HEAD")
    assert "MAIN IS STILL HELD by ex-builder" in capsys.readouterr().out
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-operator")
    head = git(main, "rev-parse", "HEAD")
    (main / "placeholder.py").write_text("def kept():\n    return 3\n", encoding="utf-8")
    message = tmp_path / "message.txt"
    message.write_text("Placeholder change\n", encoding="utf-8")
    with pytest.raises(land.Refused, match="the gate passed but the commit is NOT made, its names unstaged"):
        land.commit("ex-operator", "code", str(message), ["placeholder.py"], cwd=str(main))
    assert git(main, "rev-parse", "HEAD") == head and git(main, "diff", "--cached", "--name-only") == ""
    assert "MAIN IS STILL HELD by ex-operator" in capsys.readouterr().out


def test_the_gate_after_a_landing_takes_the_main_tree_whole_with_its_uncommitted_apply(tmp_path, monkeypatch, capsys):
    """notes/PLAN-FROZEN-GATE.md (the first project's Board #495 and #1086): the copy had been reset to HEAD and the
    live ledger copied over it, so an uncommitted Apply's rows met book files that predate them - red for no landing.
    The copy is the main tree whole: the pair the review server serves. Its line, and a red's sentence, name the main
    tree's uncommitted files (girsa-architect); a clean tree names none (girsa-verifier's LOW 2); a tracked file or the
    ledger changed between the clone and the check refuses (its LOW 1). The gate is a stand-in that checks the pair.
    Placeholder repository."""
    import json
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    (main / "book.json").write_text('{"applied": []}\n', encoding="utf-8")
    git(main, "add", "book.json")
    git(main, "commit", "-q", "-m", "placeholder: a book")
    with open(main / "rulings.jsonl", "a", encoding="utf-8") as fh:       # THE UNCOMMITTED APPLY: its ledger row ...
        fh.write('{"apply": 1}\n')
    (main / "book.json").write_text('{"applied": [1]}\n', encoding="utf-8")   # ... and the book file it wrote
    red = [0]

    def gate(t, name):          # every applied ruling in the book: the pair, read in the copy; red when the test says
        rows = [json.loads(line) for line in open(os.path.join(t, "rulings.jsonl"), encoding="utf-8")]
        paired = [r["apply"] for r in rows if "apply" in r] == json.load(open(os.path.join(t, "book.json")))["applied"]
        return 0 if paired and not red[0] else 1
    monkeypatch.setattr(land, "run_gate", gate)
    where = land.Where(str(main))

    def frozen():
        copy = tmp_path / f"copy-{len(os.listdir(tmp_path))}"
        copy.mkdir()
        land._frozen_gate(where, str(copy))
    frozen()
    assert "  the copy holds the main tree's uncommitted book.json, rulings.jsonl\n" in capsys.readouterr().out
    red[0] = 1
    with pytest.raises(land.Red, match=r"read it against book.json, rulings.jsonl, the main tree's own, before it is "
                                       r"yours"):
        frozen()
    git(main, "commit", "-q", "-am", "placeholder: the Apply committed")
    capsys.readouterr()
    with pytest.raises(land.Red, match=r"the gate on main is red - the fix is yours$"):
        frozen()
    assert "the copy holds" not in capsys.readouterr().out, "a clean main tree: the line names nothing"
    red[0] = 0
    # a file of the pair changed in the main tree between the clone and the check: refused, the book or the ledger
    for rel, text in (("book.json", '{"applied": [1, 2]}\n'), ("rulings.jsonl", None)):
        (main / "book.json").write_text('{"applied": [1]}\n', encoding="utf-8")
        real, first = land._uncommitted, []

        def moved(t, rel=rel, text=text):
            if not first:
                first.append(t)
                if text:
                    (main / rel).write_text(text, encoding="utf-8")
                else:
                    with open(main / rel, "a", encoding="utf-8") as fh:
                        fh.write('{"apply": 2}\n')
            return real(t)
        monkeypatch.setattr(land, "_uncommitted", moved)
        with pytest.raises(land.Refused, match=f"{rel} changed in the main tree while it was copied: gate main again"):
            frozen()
        monkeypatch.setattr(land, "_uncommitted", real)
        git(main, "checkout", "-q", "--", "book.json", "rulings.jsonl")
    # A FILE MID-WRITE AT THE COPY AND STILL AT THE COMPARE (notes/PLAN-KNOWN-GAPS.md, item 15): both trees hold the
    # same half-written book, so the compare passes; the write ends during the gate, and the red names it first
    (main / "book.json").write_text('{"applied": [1, ', encoding="utf-8")         # torn, in both trees

    def finished_during(t, name):
        (main / "book.json").write_text('{"applied": [1]}\n', encoding="utf-8")
        return 1
    monkeypatch.setattr(land, "run_gate", finished_during)
    with pytest.raises(land.Red, match=r"is red - book.json changed in the main tree during the gate: gate main again "
                                       r"before the red is yours"):
        frozen()
    git(main, "checkout", "-q", "--", "book.json")
    monkeypatch.setattr(land, "run_gate", lambda t, name: 1)          # nothing moved: the red reads as before
    with pytest.raises(land.Red, match=r"the gate on main is red - the fix is yours$"):
        frozen()


def test_the_frozen_copys_files_read_as_new_to_the_cleaner_of_temporary_folders(tmp_path, monkeypatch):
    """notes/PLAN-LAND-DATES.md (#2337): the copy keeps each file's dates, and macOS's cleaner took its .git/HEAD in the
    middle of a gate. At the gate each file of the copy was read now and written when its original was; what a link
    points to, outside the copy, is not touched. Placeholder repository."""
    import time
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    old, began = 1_000_000_000, time.time() - 5
    outside = tmp_path / "outside.txt"
    outside.write_text("placeholder\n", encoding="utf-8")
    (main / "kept").mkdir()
    (main / "kept" / "file.txt").write_text("placeholder\n", encoding="utf-8")
    (main / "kept" / "link").symlink_to(outside)
    aged = ("kept/file.txt", ".git/HEAD")
    for p in (outside, *(main / n for n in aged)):
        os.utime(p, (old, old))
    seen = {}
    monkeypatch.setattr(land, "run_gate",
                        lambda t, name: seen.update({n: os.lstat(os.path.join(t, n)) for n in aged}) or 0)
    (tmp_path / "copy").mkdir()
    land._frozen_gate(land.Where(str(main)), str(tmp_path / "copy"))
    assert {n: (s.st_atime >= began, s.st_mtime) for n, s in seen.items()} == {n: (True, old) for n in aged}
    assert outside.stat().st_mtime == old and os.lstat(outside).st_atime == old


@pytest.mark.skipif(sys.platform != "darwin", reason="the copy is cp -c -R on macOS alone; Linux's copytree untried")
def test_the_gate_after_a_landing_takes_a_copy_past_a_file_gone_mid_copy(tmp_path, monkeypatch, capsys):
    """notes/PLAN-FROZEN-COPY.md (#642; Girsa's #6921): the watch writes its ring record by a temp and a rename, and a
    temp gone while `cp -c -R` copied the main tree failed the copy - the gate after the merge never ran. The failure
    is taken when every line cp wrote is "No such file or directory" of a path no longer in the main tree, in either
    of cp's two forms (the verifier's LOW 1, #805: the source path, the form seen in a landing; the copy's with
    "clonefile failed:"); any other line refuses. cp runs with LC_ALL=C (the architect's #803). A cp stand-in first on
    PATH runs the real copy, then reports what the test gives it. Placeholder repository."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    stand = tmp_path / "cpbin"
    stand.mkdir()
    (stand / "cp").write_text('#!/bin/sh\n/bin/cp "$@"\necho "$LC_ALL" > "$CP_SAW"\n[ -s "$CP_SAYS" ] || exit 0\n'
                              'grep -qx KILLED "$CP_SAYS" && kill -9 $$\ngrep -qx SILENT "$CP_SAYS" && exit 1\n'
                              'sed -e "s|SRC|$3|g" -e "s|DST|$4|g" "$CP_SAYS" >&2\nexit 1\n', encoding="utf-8")
    (stand / "cp").chmod(0o755)
    says, saw = tmp_path / "says.txt", tmp_path / "saw.txt"
    monkeypatch.setenv("PATH", f"{stand}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("CP_SAYS", str(says))
    monkeypatch.setenv("CP_SAW", str(saw))
    monkeypatch.setenv("LC_ALL", "fr_FR.UTF-8")
    (main / "kept.txt").write_text("placeholder\n", encoding="utf-8")       # the rest of the copy, whole
    gated = []
    monkeypatch.setattr(land, "run_gate", lambda t, name: gated.append(t) or 0)
    where = land.Where(str(main))

    def frozen(lines):
        says.write_text("".join(line + "\n" for line in lines), encoding="utf-8")
        copy = tmp_path / f"copy-{len(os.listdir(tmp_path))}"
        copy.mkdir()
        land._frozen_gate(where, str(copy))
    frozen(["cp: SRC/.night/rings.txt.76335: No such file or directory",
            "cp: DST/.night/rings.txt.76336: clonefile failed: No such file or directory"])
    assert len(gated) == 1 and os.path.isfile(os.path.join(gated[0], "kept.txt")), gated
    assert ("  gone from the main tree while it was copied, so not in the copy: .night/rings.txt.76335, "
            ".night/rings.txt.76336\n") in capsys.readouterr().out
    assert saw.read_text(encoding="utf-8") == "C\n", "cp's words read in the C locale"
    for lines in (["cp: SRC/kept.txt: No such file or directory"],                  # there again: not gone
                  ["cp: DST/kept.txt: clonefile failed: No such file or directory"],
                  ["cp: SRC/.night/rings.txt.1: No such file or directory", "cp: SRC/locked: Permission denied"],
                  ["cp: /elsewhere/rings.txt.1: No such file or directory"],       # neither tree's path
                  ["cp: SRC-beside/rings.txt.1: No such file or directory"],       # beside it (#825 NIT 1)
                  ["cp: SRC/.night/rings.txt.1: No such file or directory (in a sentence)"]):
        with pytest.raises(land.Refused, match="the copy of .*/main for the gate failed: cp: "):
            frozen(lines)
    # A FAILURE WITHOUT A WORD (the verifier's MEDIUM 1, #825): exit 1 saying nothing, or killed - never a whole copy
    for lines, rc in ((["SILENT"], 1), (["KILLED"], -9)):
        with pytest.raises(land.Refused, match=f"the copy of .*/main for the gate failed: cp exited {rc}, "
                                               f"saying nothing$"):
            frozen(lines)
    assert len(gated) == 1, "a refused copy runs no gate"
    frozen([])
    assert len(gated) == 2 and "gone from the main tree" not in capsys.readouterr().out


def test_land_refuses_a_stop_resolved_against_main_after_main_moves_on(tmp_path, monkeypatch):
    """girsa-verifier's MEDIUM 1 (a) on the landing script's build, as its stamp_probe.py built it: the rebase stops on a
    file, which is resolved by dropping main's change, with no check-conflict, and continued; another commit lands on
    main; the landing refuses all the same (it landed before, losing main's change). Placeholder repository."""
    import subprocess
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    (tree / "placeholder.py").write_text("def kept():\n    return 1\n\n\ndef added():\n    return 2\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: a function added")
    (main / "placeholder.py").write_text("def kept():\n    return 9\n", encoding="utf-8")
    git(main, "commit", "-q", "-am", "placeholder: main's change")
    with pytest.raises(land.Refused, match="conflict in placeholder.py"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    (tree / "placeholder.py").write_text("def kept():\n    return 1\n\n\ndef added():\n    return 2\n", encoding="utf-8")
    git(tree, "add", "placeholder.py")
    subprocess.run(["git", "-C", str(tree), "-c", "core.editor=true", "rebase", "--continue"], check=True,
                   capture_output=True)
    (main / "elsewhere.txt").write_text("placeholder\n", encoding="utf-8")
    git(main, "add", "elsewhere.txt")
    git(main, "commit", "-q", "-m", "placeholder: another landing meanwhile")
    tip = git(main, "rev-parse", "main").strip()
    with pytest.raises(land.Refused, match="placeholder.py: kept: differs from the side that changed it"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert git(main, "rev-parse", "main").strip() == tip


def test_land_refuses_a_replay_reworded_at_its_stop_and_takes_a_commit_dropped_on_purpose(tmp_path, monkeypatch):
    """girsa-verifier's LOWs on the landing script's round (its replay_edges_probe.py). Case B: a stop resolved by
    dropping main's change and committed with another subject before the rebase goes on - the replay matches no
    original, and its original is left out - refused. Case A: a stop resolved to main's side on purpose (git drops the
    emptied commit) - refused, and the refusal names `--accept dropped:COMMIT`, with which it lands. Placeholder
    repository."""
    import json
    import subprocess
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    cont = lambda: subprocess.run(["git", "-C", str(tree), "-c", "core.editor=true", "rebase", "--continue"],
                                  capture_output=True)
    (tree / "placeholder.py").write_text("def kept():\n    return 1\n\n\ndef added():\n    return 2\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: a function added")
    (main / "placeholder.py").write_text("def kept():\n    return 9\n", encoding="utf-8")
    git(main, "commit", "-q", "-am", "placeholder: main's change")
    with pytest.raises(land.Refused, match="conflict in placeholder.py"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    git_dir = git(tree, "rev-parse", "--absolute-git-dir").strip()
    with open(os.path.join(git_dir, land.STAMP % "feature"), encoding="utf-8") as fh:
        before = json.load(fh)["before"]
    (tree / "placeholder.py").write_text("def kept():\n    return 1\n\n\ndef added():\n    return 2\n", encoding="utf-8")
    git(tree, "add", "placeholder.py")
    git(tree, "commit", "-q", "-m", "placeholder: another subject at the stop")
    assert cont().returncode == 0
    tip = git(main, "rev-parse", "main").strip()
    with pytest.raises(land.Refused, match="matches no original while one was left out"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert git(main, "rev-parse", "main").strip() == tip
    # case A: taken back, the stop resolved to main's side on purpose
    git(tree, "reset", "-q", "--hard", before)
    with pytest.raises(land.Refused, match="conflict in placeholder.py"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    (tree / "placeholder.py").write_text("def kept():\n    return 9\n", encoding="utf-8")
    git(tree, "add", "placeholder.py")
    assert cont().returncode == 0
    with pytest.raises(land.Refused, match="--accept dropped:COMMIT") as refused:
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert f"{before[:8]} (the commit): left out by the rebase" in str(refused.value)
    # the id names one original, 7 characters at least: a shorter prefix, none or another commit's is refused
    # (girsa-verifier's LOW on this round: `dropped:1` landed it)
    for named in (before[:6], "", git(main, "rev-parse", "main").strip()[:8]):
        with pytest.raises(land.Refused, match=f"dropped:{named}: names"):
            land.land("ex-builder", "code", cwd=str(tree), plan="plan.md", accept=[f"dropped:{named}"])
    land.land("ex-builder", "code", cwd=str(tree), plan="plan.md", accept=[f"dropped:{before[:7]}"])
    assert git(main, "rev-parse", "main").strip() == tip                    # nothing of the branch's: main as it was


def test_land_checks_a_second_stop_and_a_file_that_is_not_python(tmp_path, monkeypatch):
    """girsa-verifier's MEDIUM 1 (b) on the landing script's build: a branch of two commits stops twice; the second stop,
    met by a bare `git rebase --continue`, resolved with main's change dropped - refused, naming that file. A conflicted
    file that is not Python lands only with --accept (its LOW 1). Placeholder repository."""
    import subprocess
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    cont = lambda: subprocess.run(["git", "-C", str(tree), "-c", "core.editor=true", "rebase", "--continue"],
                                  capture_output=True)
    (tree / "placeholder.py").write_text("def kept():\n    return 2\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: first")
    (tree / "second.py").write_text("def other():\n    return 2\n", encoding="utf-8")
    (tree / "notes.txt").write_text("the branch's line\n", encoding="utf-8")
    git(tree, "add", "second.py", "notes.txt")
    git(tree, "commit", "-q", "-m", "placeholder: second")
    (main / "placeholder.py").write_text("def kept():\n    return 3\n", encoding="utf-8")
    (main / "second.py").write_text("def other():\n    return 3\n", encoding="utf-8")
    (main / "notes.txt").write_text("main's line\n", encoding="utf-8")
    git(main, "add", "placeholder.py", "second.py", "notes.txt")
    git(main, "commit", "-q", "-m", "placeholder: main's changes")
    with pytest.raises(land.Refused, match="conflict in placeholder.py"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    (tree / "placeholder.py").write_text("def kept():\n    return 2\n", encoding="utf-8")    # both changed: the branch's
    with pytest.raises(land.Red):
        land.check_conflict(["placeholder.py"], cwd=str(tree))                    # named until accepted
    land.check_conflict(["placeholder.py"], accept=["kept"], cwd=str(tree))
    git(tree, "add", "placeholder.py")
    assert cont().returncode != 0                                                  # the second stop, met by git alone
    (tree / "second.py").write_text("def other():\n    return 3\n", encoding="utf-8")       # the branch's change dropped
    (tree / "notes.txt").write_text("main's line\nthe branch's line\n", encoding="utf-8")
    git(tree, "add", "second.py", "notes.txt")
    assert cont().returncode == 0
    with pytest.raises(land.Refused) as refused:
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert "second.py: other: changed on both sides" in str(refused.value)
    assert "notes.txt: (the file): not Python" in str(refused.value)
    assert "placeholder.py" not in str(refused.value)                               # accepted at its stop
    head = land.land("ex-builder", "code", cwd=str(tree), plan="plan.md", accept=["second.py::other", "notes.txt"])
    assert git(main, "rev-parse", "main").strip() == head


def test_land_refuses_a_builder_code_landing_that_names_no_plan_and_lets_the_other_roles_through(tmp_path, monkeypatch):
    """tools/land.py land (Board Q&A #62, gate 1; #99 B; design-study/STEP-LAND-NAMES-A-PLAN-PLAN.md): girsa-builder's
    code landing that names no plan, or one not committed at the branch's HEAD, is refused before the hold, main
    unmoved; the plan named goes to the range's lane check, whose refusal (check_lane.py --plan on the case) merges
    nothing and releases the hold; named by a full path, it is read in the worktree; a notes landing names none; the
    other roles that land code - ex-ui-steward, ex-demo-operator, ex-verifier - land it with none. Placeholder
    repository."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    (tree / "placeholder.py").write_text("def kept():\n    return 2\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: a change")
    tip = git(main, "rev-parse", "main").strip()
    with pytest.raises(land.Refused, match="a code landing of ex-builder names its plan"):
        land.land("ex-builder", "code", cwd=str(tree))
    (tree / "uncommitted.md").write_text("# A placeholder plan, not committed\n", encoding="utf-8")
    for plan in ("uncommitted.md", "no-such-plan.md", str(main / "plan.md")):        # the last outside the worktree
        with pytest.raises(land.Refused, match="no plan at"):
            land.land("ex-builder", "code", cwd=str(tree), plan=plan)
    (tree / "uncommitted.md").unlink()
    assert git(main, "rev-parse", "main").strip() == tip and calls["board"] == [] and calls["gate"] == []
    asked = []
    monkeypatch.setattr(land, "lane_check", lambda repo, role, **kw: asked.append(kw) or (1, "FAIL placeholder"))
    with pytest.raises(land.Refused, match="the lane check refused the range"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert asked[-1]["plan"] == "plan.md" and asked[-1]["rng"] == f"{tip}..HEAD"
    assert git(main, "rev-parse", "main").strip() == tip and calls["board"] == ["hold", "release"]
    monkeypatch.setattr(land, "lane_check", lambda repo, role, **kw: asked.append(kw) or (0, "PASS"))
    whys = []
    monkeypatch.setattr(land, "board", lambda repo, *a: whys.append(a) or (0, "placeholder"))
    head = land.land("ex-builder", "code", cwd=str(tree), plan=str(tree / "plan.md"))
    assert git(main, "rev-parse", "main").strip() == head and asked[-1]["plan"] == "plan.md"
    assert whys[0][0] == "hold" and "feature (plan plan.md): placeholder: a change" in whys[0]      # the Board's record
    (tree / "notes.md").write_text("placeholder notes\n", encoding="utf-8")
    git(tree, "add", "notes.md")
    git(tree, "commit", "-q", "-m", "placeholder: notes")
    head = land.land("ex-builder", "notes", cwd=str(tree))
    assert git(main, "rev-parse", "main").strip() == head and asked[-1]["plan"] is None and asked[-1]["doc_only"]
    for n, role in enumerate(("ex-ui-steward", "ex-demo-operator", "ex-verifier")):
        monkeypatch.setenv("CLAUDE_CODE_AGENT", role)
        (tree / "placeholder.py").write_text(f"def kept():\n    return {3 + n}\n", encoding="utf-8")
        git(tree, "commit", "-q", "-am", f"placeholder: {role}'s change")
        head = land.land(role, "code", cwd=str(tree))
        assert git(main, "rev-parse", "main").strip() == head and asked[-1]["plan"] is None, role


def test_land_hands_the_plan_to_check_lane(monkeypatch):
    """tools/land.py's lane check: the plan a landing names reaches check_lane.py as `--plan` (Board Q&A #62, gate 1);
    none named, no `--plan`. The command as built, nothing run."""
    import subprocess
    import types
    land = _land()
    ran = []
    envs = []
    monkeypatch.setattr(subprocess, "run", lambda cmd, **kw: ran.append(cmd) or envs.append(kw.get("env")) or
                        types.SimpleNamespace(returncode=0, stdout="", stderr=""))
    land.lane_check("placeholder", "ex-builder", rng="a..b", plan="design-study/PLAN.md")
    land.lane_check("placeholder", "ex-builder", rng="a..b")
    assert ran[0][-5:] == ["ex-builder", "--range", "a..b", "--plan", "design-study/PLAN.md"]
    assert ran[1][-3:] == ["ex-builder", "--range", "a..b"]
    # a commit's message reaches the lane check as a variable, never an argument (notes/PLAN-AUDIT-FIXES.md, item 2:
    # the first project's check is argparse); none given, the environment is the process's own
    land.lane_check("placeholder", "ex-builder", message="/placeholder/message.txt")
    assert ran[2][-1] == "ex-builder" and envs[2]["MISHMERET_COMMIT_MESSAGE"] == "/placeholder/message.txt"
    assert "MISHMERET_COMMIT_MESSAGE" not in envs[0]
    # the reviewer's words for the tests the same way, and a shell's own variable is nobody's word (Board #197 A)
    monkeypatch.setenv("MISHMERET_BECAUSE_TESTS", "the shell's")
    land.lane_check("placeholder", "ex-builder", because="Board #1 A")
    land.lane_check("placeholder", "ex-builder", because_tests="Board #2 A")
    assert ran[3][-2:] == ["--because", "Board #1 A"] and ran[4][-1] == "ex-builder", ran
    assert [e["MISHMERET_BECAUSE_TESTS"] for e in envs] == ["", "", "", "", "Board #2 A"]


def test_land_because_covers_only_the_commits_made_under_the_reviewers_words(monkeypatch):
    """tools/land.py land --because (the Mishmeret move's step 2, Board #114 A): the words reach the range's lane check
    only when every commit of the range that goes outside the lane on its own carries them, as `commit --because`
    writes them - a commit in the lane needs none, one outside without them is named. Placeholder commits."""
    land = _land()
    bodies = {"aaaa1111": "x\n\nThe reviewer's words: Board #1 A", "bbbb2222": "in the lane",
              "cccc3333": "outside, no words", "dddd4444": "x\n\nThe reviewer's words: Board #2 B"}
    monkeypatch.setattr(land, "said", lambda top, *a: " ".join(bodies) if a[0] == "rev-list" else bodies[a[-1]])
    monkeypatch.setattr(land, "lane_check", lambda top, role, rng=None, because=None, **k: (
        0 if because or rng == "bbbb2222^..bbbb2222" else 1, ""))
    assert land.unworded("placeholder", "ex-builder", "a..b", "Board #1 A") == ["cccc3333", "dddd4444"]
    # the line compared whole (girsa-verifier's LOW 2 on 0e730ccf): words that begin a commit's words do not cover it
    assert land.unworded("placeholder", "ex-builder", "a..b", "Board #1") == ["aaaa1111", "cccc3333", "dddd4444"]
    bodies.pop("cccc3333"), bodies.pop("dddd4444")
    assert land.unworded("placeholder", "ex-builder", "a..b", "Board #1 A") == []
    # EACH COMMIT UNDER THE WORDS IT CARRIES (Board #197 A): p goes outside the lane, t weakens the suite, b does both
    path, tests = "The reviewer's words: Board #1 A", "The reviewer's words on the tests: Board #2 A"
    for has, bare in ((dict(p=path, t=tests, b=f"{path}\n\n{tests}"), []), (dict(p=tests, t=path, b=path), ["p", "t", "b"]),
                      (dict(p=path, t="none", b=tests), ["t", "b"])):
        bodies.clear()
        bodies.update(has)
        monkeypatch.setattr(land, "lane_check", lambda top, role, rng, because, because_tests: (
            int(rng[0] in "pb" and not because or rng[0] in "tb" and not because_tests), ""))
        assert land.unworded("placeholder", "ex-builder", "a..b", "Board #1 A", "Board #2 A") == bare, has


def test_land_because_refuses_an_unworded_commit_first_and_passes_the_words_to_the_range_check(tmp_path, monkeypatch):
    """girsa-verifier's LOW 1 on 0e730ccf (its mutations U4, U5 stayed green): `land --because` is driven end to end.
    A range with a commit outside the lane that does not carry the words is refused before the range's lane check,
    the gate and the merge - main unmoved, the hold released; once every such commit carries them, the words reach the
    range's lane check and the branch lands. Placeholder repository; every commit is outside the lane here."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    tip = git(main, "rev-parse", "main").strip()
    asked = []
    monkeypatch.setattr(land, "lane_check", lambda repo, role, rng=None, **kw: (
        int(not kw["because"]), "placeholder") if rng and "^.." in rng else (
            asked.append(dict(kw, rng=rng)) or (0, "PASS")))
    (tree / "placeholder.py").write_text("def kept():\n    return 2\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: worded\n\nThe reviewer's words: Board #1 A")
    (tree / "placeholder.py").write_text("def kept():\n    return 3\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: not worded")
    bare = git(tree, "rev-parse", "HEAD").strip()[:8]
    with pytest.raises(land.Refused, match=f"^--because 'Board #1 A' covers .* lane check without them: {bare}$"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md", because="Board #1 A")
    assert asked == [] and calls["gate"] == [] and calls["board"] == ["hold", "release"]
    assert git(main, "rev-parse", "main").strip() == tip
    git(tree, "commit", "-q", "--amend", "-m", "placeholder: worded too\n\nThe reviewer's words: Board #1 A")
    head = land.land("ex-builder", "code", cwd=str(tree), plan="plan.md", because="Board #1 A", because_tests="Board #2 A")
    assert git(main, "rev-parse", "main").strip() == head
    assert asked[-1]["because"] == "Board #1 A" and asked[-1]["rng"] == f"{tip}..HEAD", asked
    assert asked[-1]["because_tests"] == "Board #2 A", asked


def test_a_landing_on_the_tests_word_alone_asks_each_commit_for_it(tmp_path, monkeypatch):
    """notes/PLAN-LAND-WORDS.md (Board #197 A; mishmeret-verifier's #2698, NOTE 1): the range's lane check passes under
    the word, so a commit that does not carry it is refused before that, with no `--because` at all. Every commit
    weakens the suite here."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    monkeypatch.setattr(land, "lane_check", lambda repo, role, because_tests=None, **kw: (int(not because_tests), ""))
    git(tree, "commit", "-q", "--allow-empty", "-m", "placeholder\n\nThe reviewer's words: Board #2 A")
    bare = git(tree, "rev-parse", "HEAD").strip()[:8]
    with pytest.raises(land.Refused, match=f"^--because-tests 'Board #2 A' covers .* without them: {bare}$"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md", because_tests="Board #2 A")
    git(tree, "commit", "-q", "--allow-empty", "--amend", "-m", "x\n\nThe reviewer's words on the tests: Board #2 A")
    head = land.land("ex-builder", "code", cwd=str(tree), plan="plan.md", because_tests="Board #2 A")
    assert git(main, "rev-parse", "main").strip() == head


def test_land_py_hands_on_each_option_of_the_reviewers_words(monkeypatch):
    land, handed = _land(), []
    monkeypatch.setattr(land, "commit", lambda *a: handed.append(a[-2:]))
    monkeypatch.setattr(land, "land", lambda *a, because, because_tests, **kw: handed.append((because, because_tests)))
    monkeypatch.setattr(land, "board", lambda *a: (1, ""))
    words = ["--because", "p", "--because-tests", "t"]
    assert land.main(["commit", "ex-builder", "code", "-F", "m.txt", "a.py", *words]) == 0
    assert land.main(["land", "ex-builder", "code", *words]) == 0
    assert handed == [("p", "t")] * 2


def test_the_role_guard_guards_this_repository_and_the_named_corpus_roots_not_a_copy(tmp_path):
    """The reviewer, 2026-10-02: "guard - (a)". girsa-verifier's finding: the first `is_main_tree` took every tree
    whose git dir is its common dir for the main tree - every repository that is not a linked worktree - so a role was
    refused `git checkout` in its own rehearsal copy. Now only this repository's main clone (the hook's own) and the
    corpus roots in CORPUS_ROOTS are guarded: not a linked worktree of either, not a copy (`cp -c -R` carries its own
    .git), not another repository. Placeholder repositories in a temporary folder."""
    import importlib.util
    import shutil
    import subprocess
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)

    def git(cwd, *args):
        subprocess.run(["git", "-c", "user.name=placeholder", "-c", "user.email=placeholder", *args],
                       cwd=cwd, check=True, capture_output=True)
    book, corpus, other = tmp_path / "book", tmp_path / "corpus", tmp_path / "other"
    for repo in (book, corpus, other):
        repo.mkdir()
        git(repo, "init", "-q")
        git(repo, "commit", "-q", "--allow-empty", "-m", "placeholder")
    (book / "scratch").mkdir()
    git(book, "worktree", "add", "-q", str(tmp_path / "book-builder"))
    shutil.copytree(book, tmp_path / "book-copy", symlinks=True)
    shutil.copytree(corpus, tmp_path / "corpus-copy", symlinks=True)
    guarded = {rg._git_dirs(str(book))[1], rg._git_dirs(str(corpus))[1]}
    is_main = lambda p: rg.is_main_tree(str(p), guarded=guarded)
    assert is_main(book) is True and is_main(book / "scratch") is True and is_main(corpus) is True
    for free in ("book-builder", "book-copy", "corpus-copy", "other"):
        assert is_main(tmp_path / free) is False, free
    assert is_main(tmp_path / "missing") is None
    # the input that must make the old rule fail: it took the copy for the main tree
    assert (lambda d: d[0] == d[1])(rg._git_dirs(str(tmp_path / "book-copy")))
    # through the refusal: a role may reset its copy, not the main tree; the operator may do both
    main_tree = lambda p: rg.is_main_tree(p, guarded=guarded)
    no = lambda role, cwd: rg.refusal(role, "git checkout -q -- part1.json", str(cwd), main_tree=main_tree)
    assert no("ex-verifier", tmp_path / "book-copy") is None
    assert "main tree" in no("ex-verifier", book) and "main tree" in no("ex-verifier", corpus)
    assert no("ex-operator", book) is None
    # by default: the repository the hook belongs to - this one - and the corpus roots that exist
    import config
    assert os.path.realpath(rg.HOOK_REPO) == os.path.realpath(config.root())


def test_every_tool_reaches_the_guard_and_one_it_does_not_know_is_refused(tmp_path):
    """notes/PLAN-EVERY-TOOL.md (the reviewer's Q1-Q3, 2026-11-27; girsa-architect's Q-A; girsa-verifier's LOW 1 and
    NOTE 2). Run as the hook runs, on stdin, the placeholder project's `guard.tools`: Monitor's command is judged as
    Bash's, and its WebSocket form (no command) runs; a tool `guard.tools` names is its owners' - a subagent of an
    owner's type is no owner, `["*"]` every role of the config and no one else; a tool that only reads, asks or talks
    runs; one the guard does not know is refused, an MCP tool no entry names too."""
    import subprocess
    guard = os.path.join(PKG, "role_guard.py")

    def run(tool, role="ex-builder", sub=False, **tool_input):
        event = {"tool_name": tool, "tool_input": tool_input, "cwd": str(tmp_path)}
        event.update({"agent_type": role} if role else {}, **({"agent_id": "a1"} if sub else {}))
        r = subprocess.run([sys.executable, guard], input=json.dumps(event), capture_output=True, text=True)
        return r.returncode, r.stderr

    for tool in ("Read", "Glob", "ReportFindings", "ArtifactComments", "SendMessage", "Agent"):
        assert run(tool) == (0, ""), tool
    assert run("Monitor", command="ls") == (0, "")
    assert run("Monitor", ws={"url": "wss://example.org/x"}) == (0, "")              # NOTE 2: no command at all
    rc, why = run("Monitor", command="git push origin main")
    assert rc == 2 and "pushing is the operator's" in why, why
    rc, why = run("SomeNewTool")
    assert rc == 2 and "`SomeNewTool` is a tool it does not know" in why and "ex-operator" in why, why
    rc, why = run("mcp__ex-unnamed__write")                                           # Q-A: refused as unknown
    assert rc == 2 and "a tool it does not know" in why, why
    assert run("mcp__ex-host__shell", "ex-operator") == (0, "")
    assert run("mcp__ex-host__shell", "ex-demo-operator") == (0, "")
    rc, why = run("mcp__ex-host__shell")
    assert rc == 2 and "`mcp__ex-host__shell` is ex-demo-operator and ex-operator's alone" in why, why
    rc, why = run("mcp__ex-host__shell", "ex-operator", sub=True)                    # a subagent is no role
    assert rc == 2 and "alone" in why, why
    assert run("mcp__ex-browser__click") == (0, "")                                    # ["*"]: every role
    rc, why = run("mcp__ex-browser__click", None)
    assert rc == 2 and "is for the project's roles" in why and "a session with no role" in why, why
    rc, why = run("ArtifactData")                                                      # placed by the project alone
    assert rc == 2 and "ex-operator's alone" in why, why


def test_no_role_is_given_claude_codes_memory(monkeypatch):
    """The architect's condition 38 (notes/design/account-memory-2026-12-25.md; #2541; the reviewer's Board #194 A):
    the roles' rules live in our own files. Neither the shipped list nor this project's own `guard.tools` places one of
    the six tools of the account's memory, by name or by a glob, so the guard refuses each as unknown."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard_memory", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    with open(os.path.join(os.path.dirname(PKG), ".claude", "mishmeret.json"), encoding="utf-8") as fh:
        monkeypatch.setattr(rg, "TOOLS", json.load(fh)["guard"].get("tools", {}))
    for verb in ("list", "read", "write", "append", "str_replace", "delete"):
        why = rg.tool_refusal(f"mcp__memory__memory_{verb}", "ex-builder")
        assert why and "[tool-unknown]" in why, (verb, why)


def test_where_the_watch_rings_a_sendmessage_is_an_urgent_messages_pointer_alone(tmp_path):
    """#124 (the reviewer: "go. and the guard enforces it. mid-turn sendmess only when the message is marked URGENT:");
    notes/PLAN-WATCH-FAULTS.md item 12, mishmeret-architect's conditions 1-11, V98 MEDIUM 1. Run as the hook runs, on a
    placeholder project with a Board and another project in `projects`: while its rings.txt is fresh, a role's
    SendMessage passes as `URGENT: message #N` alone - N on the Board, this role's, to that receiver by name, not done,
    its own text marked "URGENT:" - each check refused by name; any address but another project's role is this
    project's. With no fresh rings.txt (no watch ringing) it passes, as does a session with no role. A KEEP-ALIVE is
    refused first, as [keepalive], from every role, ringing or not, to any address (notes/PLAN-IDLE-LIMIT.md item 7;
    condition 7, Board #38 A) - a session with no role is unchanged.
    ANOTHER PROJECT'S ROLE (notes/PLAN-CROSS-SEND.md; the audit's Should fix 1, the scaffold down): THAT project's
    watch decides - not ringing, the copy passes; ringing, its URGENT #N is read on ITS Board; and while a project in
    `projects` cannot be read, an address none of this project's roles passes (the architect's #690)."""
    import subprocess
    import time as _time
    from conftest import project_config, write_project
    b_cfg = tmp_path / "b" / ".mishmeret" / "config.json"
    b_cfg.parent.mkdir(parents=True)
    b_cfg.write_text(json.dumps({"project": "Bproj", "board_dir": str(tmp_path / "b" / "board"),
                                 "roles": [{"name": "b-operator"}],
                                 "projects": {"Example": {"config": "x", "accept": ["ex-builder"]}}}), encoding="utf-8")
    projects = {"Bproj": {"config": str(b_cfg), "accept": ["b-operator"]}}
    cfg = write_project(tmp_path / "a", projects=projects)
    board_dir = tmp_path / "a" / "board"
    board_dir.mkdir()
    rows = [{"type": "message", "msg": 1, "role": "ex-builder", "to": "ex-verifier", "text": "URGENT: stop the landing"},
            {"type": "message", "msg": 2, "role": "ex-builder", "to": "ex-verifier", "text": "a routine note"},
            {"type": "message", "msg": 3, "role": "ex-operator", "to": "ex-verifier", "text": "URGENT: the operator's"},
            {"type": "message", "msg": 4, "role": "ex-builder", "to": "ex-verifier", "text": "URGENT: acted on"},
            {"type": "message-done", "msg": 4, "role": "ex-verifier"},
            # for a second session (notes/PLAN-SECOND-SESSIONS.md, #515): its pointer goes to that session alone
            {"type": "message", "msg": 5, "role": "ex-builder", "to": "ex-verifier", "for": "ex-verifier-2",
             "text": "URGENT: the second session's"}]
    (board_dir / "board.jsonl").write_text("".join(json.dumps(dict(r, ts="2030-01-01T00:00:00+00:00")) + "\n"
                                                   for r in rows), encoding="utf-8")
    rings = tmp_path / "a" / project_config(tmp_path)["state_dir"] / "rings.txt"
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MISHMERET_", "CLAUDE_"))}
    env["MISHMERET_CONFIG"] = cfg
    env["MISHMERET_AS"] = "agents.sh"       # #160: the session's, as agents.sh sets it - a hook inherits it

    def run(to, message=None, role="ex-builder"):
        tool_input = {"to": to, **({"message": message} if message is not None else {"notify_when_idle": True})}
        event = {"tool_name": "SendMessage", "tool_input": tool_input, "cwd": str(tmp_path)}
        event.update({"agent_type": role} if role else {})
        r = subprocess.run([sys.executable, os.path.join(PKG, "role_guard.py")], input=json.dumps(event),
                           capture_output=True, text=True, env=env)
        return r.returncode, r.stderr

    assert run("ex-verifier", "a routine note") == (0, ""), "no rings.txt: nothing rings, the copy is the doorbell"

    def keepalives():
        for to, message, role in (("ex-builder", "KEEPALIVE from ex-operator", "ex-operator"),
                                  ("ex-operator", "  KEEPALIVE: still there?", "ex-builder"),
                                  ("b-operator", "KEEPALIVE", "ex-builder"),         # another project's role too
                                  ("ex-verifier", "<cross-session-message from=\"x\">\nKEEPALIVE", "ex-builder")):
            rc, why = run(to, message, role)
            assert rc == 2 and why.startswith("refused by the role guard [keepalive]: keep-alives are retired"), \
                (to, message, role, why)
        assert run("ex-verifier", "KEEPALIVE", None) == (0, ""), "a session with no role: unchanged"
        assert run("ex-verifier", "a KEEPALIVE in passing", "ex-builder")[1].find("[keepalive]") < 0, "its first word"
    keepalives()
    rings.parent.mkdir(parents=True)
    rings.write_text("", encoding="utf-8")
    keepalives()
    refused = {
        ("ex-verifier", "a routine note"): "does not begin \"URGENT: message #N\"",
        ("ex-verifier", None): "does not begin",                                    # a bare idle subscription
        ("ex-verifier", "URGENT: stop the landing"): "does not begin",              # the mark alone, no pointer
        ("ex-verifier", "URGENT: message #9"): "there is no message #9 on the Board",
        ("ex-verifier", "URGENT: message #3"): "message #3 is not this role's",
        ("ex-operator", "URGENT: message #1"): "message #1 went to ex-verifier, not ex-operator",
        ("ex-verifier", "URGENT: message #4"): "message #4 is already marked done",
        ("ex-verifier", "URGENT: message #2 a gist"): "message #2's own text does not begin \"URGENT:\"",
        ("uds:/tmp/placeholder.sock", "URGENT: message #1"): "went to ex-verifier, not uds:",
        ("Bproj/b-operator", "a note"): "does not begin",                           # not a role's exact name
        ("b-operat", "a note"): "does not begin",                                   # a prefix
        ("ex-verifier", "  URGENT: message #1"): "does not begin",                  # the pointer first, as taught (v4)
        ("ex-verifier [a1] [b2]", "URGENT: message #1"): "went to ex-verifier, not ex-verifier [a1] [b2]",
        ("ex-operator [a1]", "URGENT: message #1"): "went to ex-verifier, not ex-operator [a1]",
        ("[a1]", "URGENT: message #1"): "went to ex-verifier, not [a1]",
        ("ex-verifier", "URGENT: message #5"): "message #5 went to ex-verifier-2, not ex-verifier",
        ("ex-verifier-2", "URGENT: message #1"): "message #1 went to ex-verifier, not ex-verifier-2",
    }
    for (to, message), said in refused.items():
        rc, why = run(to, message)
        assert rc == 2 and why.startswith("refused by the role guard [urgent-only]:") and said in why, (to, message, why)
        assert "`python3 .claude/board/board.py send --role ex-builder --to <role> --text-file F`" in why, why
    for to, message, role in (("ex-verifier", "URGENT: message #1", "ex-builder"),
                              ("ex-verifier", "URGENT: message #1 - stop: a gist", "ex-builder"),
                              ("ex-verifier [a1]", "URGENT: message #1", "ex-builder"),    # ListAgents' name [ref]
                              ("ex-verifier-2", "URGENT: message #5", "ex-builder"),       # its second session
                              ("b-operator", "a note to another project's role", "ex-builder"),   # Bproj not ringing
                              ("b-operator [a1]", "a note", "ex-builder"),                         # [ref] as here
                              ("ex-verifier", "a session with no role", None)):
        assert run(to, message, role) == (0, ""), (to, message, role)
    # BPROJ'S WATCH RINGS (its relative state_dir's rings.txt, fresh): its rule is this project's, read on ITS Board
    b_board = tmp_path / "b" / "board"
    b_board.mkdir()
    b_rows = [{"type": "message", "msg": 7, "role": "Example/ex-builder", "to": "b-operator", "text": "URGENT: halt"},
              {"type": "message", "msg": 8, "role": "Example/ex-builder", "to": "b-operator", "text": "a plain one"}]
    (b_board / "board.jsonl").write_text("".join(json.dumps(dict(r, ts="2030-01-01T00:00:00+00:00")) + "\n"
                                                 for r in b_rows), encoding="utf-8")
    b_cfg.write_text(json.dumps(dict(json.loads(b_cfg.read_text(encoding="utf-8")), state_dir="watch")), encoding="utf-8")
    (tmp_path / "b" / "watch").mkdir()
    (tmp_path / "b" / "watch" / "rings.txt").write_text("", encoding="utf-8")
    for message, said in (("a note", "does not begin \"URGENT: message #N\""),
                          ("URGENT: message #1", "there is no message #1 on Bproj's Board"),   # this Board's #1
                          ("URGENT: message #8", "message #8's own text does not begin")):
        rc, why = run("b-operator", message)
        assert rc == 2 and why.startswith("refused by the role guard [urgent-only]: the watch rings Bproj's roles") \
            and said in why and "--to Bproj/b-operator" in why, (message, why)
    assert run("b-operator", "URGENT: message #7") == (0, "")
    assert run("b-operator", "URGENT: message #7", "ex-operator")[1].find("message #7 is not this role's") > 0
    # A CLAUDE CODE ROLE INSIDE A FENCE (notes/PLAN-FENCE-HOMES.md, 47): no SendMessage reaches it or leaves it, so none
    # is taught; a role run by pi beside it is taught as before
    fence = {"hand": ["ex-verifier"], "roles": ["ex-verifier"]}
    write_project(tmp_path / "a", projects=projects, fence=fence)
    none = "No SendMessage goes into a fence or out of one"
    for to, role, says in (("ex-verifier", "ex-builder", True), ("ex-operator", "ex-verifier", True),
                           ("ex-operator", "ex-builder", False), ("b-operator", "ex-builder", False)):
        rc, why = run(to, "a routine note", role)
        assert rc == 2 and (none in why) is says and ("then SendMessage" in why) is not says, (to, role, why)
    whole = b_cfg.read_text(encoding="utf-8")
    b_cfg.write_text(json.dumps(dict(json.loads(whole), fence={"hand": ["b-operator"], "roles": ["b-operator"]})),
                     encoding="utf-8")
    assert none in run("b-operator", "a note")[1]
    b_cfg.write_text(whole, encoding="utf-8")
    write_project(tmp_path / "a", projects=projects)
    # CPROJ'S CONFIG CANNOT BE READ (V103 LOW 2, v5; the architect's #690): its watch not known to ring, its roles'
    # names unknown - an address none of this project's roles passes; this project's own are judged as before
    write_project(tmp_path / "a", projects=dict(projects, Cproj={"config": str(tmp_path / "gone.json"), "accept": []}))
    assert run("c-builder", "a copy to Cproj's role") == (0, "")
    rc, why = run("ex-verifier", "a routine note")
    assert rc == 2 and "does not begin" in why, why
    assert run("b-operator", "a note")[0] == 2, "Bproj's own rule still read"
    write_project(tmp_path / "a", projects=projects)
    # V106 LOW 1: a project whose Board stand-in is .mishmeret/board.py (the first project's layout) is taught that one
    (tmp_path / "a" / ".mishmeret").mkdir()
    (tmp_path / "a" / ".mishmeret" / "board.py").write_text("", encoding="utf-8")
    rc, why = run("ex-verifier", "a routine note")
    assert rc == 2 and "`python3 .mishmeret/board.py send --role ex-builder --to <role> --text-file F`" in why, why
    old = _time.time() - 181
    os.utime(rings, (old, old))
    assert run("ex-verifier", "a routine note") == (0, ""), "a stale rings.txt: the watch is down"


def test_the_tools_an_agent_file_grants_are_each_placed_or_named(tmp_path, capsys):
    """girsa-verifier's LOW 1 (PLAN-EVERY-TOOL.md's review): PASSES was drawn from the record, but an agent file grants
    tools too - three the first project's grant were refused as unknown. `role_guard.py --tools` names each granted
    tool the guard would refuse as unknown (a whole MCP server's grant placed only when one glob covers all of it),
    exit 1 when any; a role with no agent file, or a file with no `tools:` line (every tool), names none."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard_tools", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    assert rg.granted("---\nname: x\ntools: Read, Bash , mcp__ex-host\nmodel: y\n---\nbody tools: Z\n") == \
        ["Read", "Bash", "mcp__ex-host"]
    assert rg.granted("---\nname: x\ntools:\n  - Read\n  - Monitor\n---\n") == ["Read", "Monitor"]
    assert rg.granted("---\nname: x\n---\ntools: Read\n") is None                       # no frontmatter line
    agents = tmp_path / ".claude" / "agents"
    agents.mkdir(parents=True)
    (agents / "ex-operator.md").write_text("---\nname: ex-operator\ntools: Read, Monitor, mcp__ex-host, ArtifactData, "
                                           "mcp__ex-browser\n---\n", encoding="utf-8")
    (agents / "ex-builder.md").write_text("---\nname: ex-builder\n---\n", encoding="utf-8")
    assert rg.tools_report(str(tmp_path)) == 0
    assert capsys.readouterr().out == "every tool an agent file grants is placed\n"
    (agents / "ex-verifier.md").write_text("---\nname: ex-verifier\ntools: Read, NewThing, mcp__ex-unnamed, "
                                           "mcp__ex\n---\n", encoding="utf-8")
    assert rg.tools_report(str(tmp_path)) == 1
    assert capsys.readouterr().out.splitlines() == ["ex-verifier: NewThing", "ex-verifier: mcp__ex-unnamed",
                                                    "ex-verifier: mcp__ex"]
    import subprocess                       # as a command: the placeholder project has no agent file
    r = subprocess.run([sys.executable, os.path.join(PKG, "role_guard.py"), "--tools"], capture_output=True, text=True,
                       stdin=subprocess.DEVNULL)
    assert (r.returncode, r.stdout) == (0, "every tool an agent file grants is placed\n"), (r.returncode, r.stderr)


def test_an_in_place_shell_edit_of_a_tracked_file_in_a_guarded_tree_is_refused(tmp_path):
    """notes/PLAN-EVERY-TOOL.md, item 5 (the reviewer's Q4; girsa-architect's Q-C and Q-D): sed, gsed, perl or ruby
    editing in place a file git tracks in a guarded tree is refused, for every role - each form read as the shell
    would: options letter by letter, BSD's and GNU's -i, a path to the program, a redirect's word dropped, the
    command's assignments, a `for` loop's list, a glob, a cd. A name it cannot read whole (xargs, `$(...)`) is judged
    by the folder its readable start names. Let through: a read, an untracked or scratch file, a tree not guarded, the
    words of an echo. Placeholder repositories."""
    import importlib.util
    import subprocess
    spec = importlib.util.spec_from_file_location("role_guard_inplace", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    tree, scratch = tmp_path / "tree", tmp_path / "scratch"
    (tree / "notes").mkdir(parents=True)
    scratch.mkdir()
    for name in ("README.md", "LESSONS.md", "notes/x1.md"):
        (tree / name).write_text("a\n", encoding="utf-8")
    (tree / "loose.md").write_text("a\n", encoding="utf-8")                     # in the tree, not tracked
    (scratch / "x.txt").write_text("a\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(tree)], check=True)
    subprocess.run(["git", "-C", str(tree), "add", "README.md", "LESSONS.md", "notes/x1.md"], check=True)
    guarded = lambda p: os.path.realpath(p).startswith(os.path.realpath(tree))
    judge = lambda command, cwd=tree: rg.inplace_refusal(command, str(cwd), guarded)
    for command in ("sed -i '' 's/a/b/' README.md", "sed -i 's/a/b/' README.md", "sed -i.bak -e 's/a/b/' README.md",
                    "/usr/bin/sed -i '' 's/a/b/' README.md", "gsed --in-place 's/a/b/' README.md",
                    "sed -E -i '' 's/a/b/' README.md", "sed -e 's/a/b/' -i README.md", "perl -pi -e 's/a/b/' README.md",
                    "perl -lpi -e 's/a/b/' README.md", "ruby -i -pe 'x' README.md", "F=README.md; sed -i '' 's/a/b/' $F",
                    "sed -i '' 's/a/b/' *.md", "sed -i '' 's/a/b/' README.md 2>/dev/null",
                    "for r in README LESSONS; do sed -i '' 's/a/b/' $r.md; done",
                    "for i in 1 2; do sed -i '' 's/a/b/' notes/x$i.md; done",
                    "bash -c \"sed -i '' 's/a/b/' README.md\"",              # NOTE 2 on 040eb11: as the other rules
                    f"cd {scratch} && sh -c 'cd {tree} && perl -pi -e s/a/b/ LESSONS.md'"):
        why = judge(command)
        assert why and "in place, a file git tracks in a guarded tree" in why and "the Edit tool" in why, command
    assert "cannot name" in (judge(f"cd {scratch} && sed -i '' 's/a/b/' x.txt; cd {tree} && "
                                   "git ls-files | xargs sed -i '' 's/a/b/'") or "")
    assert judge(f"cd {tree} && sed -i '' 's/x/y/' LESSONS.md", scratch)                # the cd is followed
    for command in ("git ls-files | xargs sed -i '' 's/a/b/'", "for f in $(git ls-files); do sed -i '' 's/a/b/' \"$f\"; done",
                    "while read f; do sed -i '' 's/a/b/' \"$f\"; done < list",
                    f"git ls-files | xargs sed -i '' 's/a/b/' {scratch}/x.txt"):    # xargs adds names to the one given
        assert "cannot name" in (judge(command) or ""), command
    other = tmp_path / "other"                                  # a repository the guard does not hold
    other.mkdir()
    (other / "y.txt").write_text("a\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(other)], check=True)
    subprocess.run(["git", "-C", str(other), "add", "y.txt"], check=True)
    assert judge(f"sed -i '' 's/a/b/' {other}/y.txt") is None
    for command, cwd in (("sed -n 's/a/b/p' README.md", tree), ("perl -ne 'print' README.md", tree),
                         ("echo 'sed -i x README.md'", tree), ("sed -i '' 's/a/b/' loose.md", tree),
                         ("sed -i '' 's/a/b/' notes/nothere.md", tree), (f"sed -i '' 's/a/b/' {scratch}/x.txt", tree),
                         ("sed -i '' 's/a/b/' x.txt", scratch), ("git ls-files | xargs sed -i '' 's/a/b/'", scratch),
                         (f"S={scratch}; for i in 1 2; do sed -i '' 's/a/b/' $S/x$i.txt; done", tree),
                         (f"S={scratch}\nsed -i '' 's/a/b/' $S/x.txt", tree),
                         (f"S={scratch}; sed -i '' 's/a/b/' \"${{S:?}}\"/x.txt", tree),
                         (f"sed -i '' 's/a/b/' {scratch}/x.txt > README.md", tree),   # a redirect's word is no file
                         (f"sed -i '' 's/a/b/' {scratch}/x.txt 2> README.md", tree),
                         ("sed -i '' \"s/$v/b/\" loose.md", tree),         # BSD's -i '': the next word is the code
                         ("sed -i '' -e 's/a/b/' -e \"s/$v/b/\" loose.md", tree),     # each -e takes its code
                         ("bash -c \"sed -n 's/a/b/p' README.md\"", tree), ("bash -c \"sed -i '' 's/a/b/' x.txt\"", scratch)):
        assert judge(command, cwd) is None, command
    # as the hook runs it: check() on the placeholder config's `guard.trees`, Bash and Monitor, the operator too
    checkout = os.path.join(REPO, "checkout")
    os.makedirs(checkout)
    try:
        subprocess.run(["git", "init", "-q", checkout], check=True)
        for name in ("README.md", "loose.md"):
            with open(os.path.join(checkout, name), "w", encoding="utf-8") as fh:
                fh.write("a\n")
        subprocess.run(["git", "-C", checkout, "add", "README.md"], check=True)
        event = lambda tool, role, command: {"tool_name": tool, "agent_type": role, "cwd": checkout,
                                             "tool_input": {"command": command}}
        for tool in ("Bash", "Monitor"):
            for role in ("ex-operator", "ex-builder"):
                assert rg.check(event(tool, role, "sed -i '' 's/a/b/' README.md"), [""]) == 2, (tool, role)
                assert rg.check(event(tool, role, "sed -i '' 's/a/b/' loose.md"), [""]) == 0, (tool, role)
    finally:
        import shutil
        shutil.rmtree(checkout, ignore_errors=True)


def test_a_tracked_text_file_is_changed_by_the_file_tools_under_the_part(tmp_path, monkeypatch):
    """Rule reach 1b (notes/PLAN-TRACKED-WRITES.md; the architect's #1435, #1443; the verifier's #1437): under the
    config's `guard.tracked_writes`, a text file git tracks in a guarded tree is refused to a redirect, tee, cp and the
    rest, and inline Python whose write path has a readable start in the tree is judged by its folder. Inline Python
    whose path reads whole to a tracked file - each value a name is given, an f-string, `/`, os.path.join - is the
    in-place rule's, in every project. Let through: a binary git tracks (`git ls-files --eol`'s i/-text), an untracked
    or new file, a `generated` glob, scratch, Python with no readable start (sys.argv), and the policy with the part
    absent. Placeholder repositories."""
    import importlib.util
    import subprocess
    spec = importlib.util.spec_from_file_location("role_guard_tw", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    tree, scratch = tmp_path / "tree", tmp_path / "scratch"
    (tree / "notes" / "m").mkdir(parents=True)
    (tree / "docs").mkdir()
    scratch.mkdir()
    for name in ("README.md", "notes/PLAN-X.md", "notes/BRIEF-a.md", "notes/m/mutations.json", "notes/m/count.out"):
        (tree / name).write_text("a\n", encoding="utf-8")
    (tree / "docs" / "board.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00")
    (tree / "loose.md").write_text("a\n", encoding="utf-8")                     # in the tree, not tracked
    (scratch / "x.txt").write_text("a\n", encoding="utf-8")
    (scratch / "new.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x01")
    subprocess.run(["git", "init", "-q", str(tree)], check=True)
    subprocess.run(["git", "-C", str(tree), "add", "README.md", "notes", "docs"], check=True)
    assert rg._tracked(str(tree / "notes" / "PLAN-X.md")) == ("notes/PLAN-X.md", False)
    assert rg._tracked(str(tree / "docs" / "board.png")) == ("docs/board.png", True)
    assert rg._tracked(str(tree / "loose.md")) is None
    guarded = lambda p: os.path.realpath(p).startswith(os.path.realpath(tree))
    part = {"generated": ["notes/*/mutations*.json", "notes/*/*.out"]}
    judge = lambda command, cwd=tree, listed=part: rg.inplace_refusal(command, str(cwd), guarded, listed=listed)
    py = lambda code: "python3 - <<'EOF'\n" + code + "\nEOF"
    refused = ["echo b > README.md", "printf 'b' >> notes/PLAN-X.md", "python3 x.py > README.md",
               "date | tee notes/PLAN-X.md", "tee -a README.md < /dev/null", f"cp {scratch}/x.txt notes/PLAN-X.md",
               f"cp {scratch}/x.txt README.md && git status", f"cd {scratch} && cp x.txt {tree}/README.md",
               f"install -m 644 {scratch}/x.txt README.md", "truncate -s 0 README.md",
               "sort README.md > notes/m/../PLAN-X.md", "f=README.md; echo b > $f",
               "for f in notes/*.md; do echo b > $f; done",
               py("for f in ['a']:\n    p = f'notes/BRIEF-{f}.md'\n    open(p, 'w').write('b')"),    # #997's form
               py("open('notes/BRIEF-%s.md' % 'a', 'w')"), py("open('notes/' + name, 'w')")]
    for command in refused:
        why = judge(command)
        assert why and "[tracked-write]" in why and "Write or Edit tool" in why, command
    assert "cannot read whole" in judge(py("open(f'notes/BRIEF-{x}.md', 'w')"))
    whole = ["python3 -c \"open('README.md', 'w').write('b')\"",                   # read whole: every project's
             py("p = 'notes/PLAN-X.md'\ns = open(p).read()\np = 'notes/PLAN-X.md'\nopen(p, 'w').write(s)"),
             py("from pathlib import Path\n(Path('notes') / 'PLAN-X.md').write_text('b')"),
             py("import os\nopen(os.path.join('notes', 'PLAN-X.md'), 'w')"), py("open(f'notes/{\"PLAN-X\"}.md', 'w')"),
             py("from pathlib import Path\n(Path('notes') / 'PLAN-X.md').expanduser().write_text('b')"),
             py(f"p = 'notes/PLAN-X.md'\nopen(p, 'a')\np = '{scratch}/x.txt'\nopen(p, 'w')"),   # each value read
             py("import os\nopen(os.path.expanduser('~/tree/README.md'), 'w')"),     # ~ as HOME, below
             py("from pathlib import Path\nPath('~/tree/' + 'README.md').expanduser().write_text('b')"),
             # a parameter is its function's own: `def edit(p, ...)` beside `p = FILE` stays read (35 on the first
             # project's record, refused by main, had been let through by a first fix of NOTE 1)
             py("def edit(p, pairs):\n    open(p, 'w')\np = 'README.md'\nedit(p, [])")]
    monkeypatch.setenv("HOME", str(tmp_path))
    for command in whole:
        assert "[in-place]" in (judge(command) or ""), command
        assert "[in-place]" in (judge(command, listed=None) or ""), command
    # a name also stored by `+=`, a loop or a parameter is never read whole - its assignments are readable starts
    # (the verifier's NOTE 1, #1448: `p += ".bak"` had been refused as README.md's edit)
    mixed = [py("p = 'README.md'\np += '.bak'\nopen(p, 'w')"),
             py("p = 'README.md'\nfor p in ['out1.txt']:\n    open(p, 'w')"),
             py("for p in []:\n    pass\np = 'README.md'\nopen(p, 'w')")]
    for command in mixed:
        assert judge(command, listed=None) is None, command
        assert "cannot read whole" in (judge(command) or ""), command
    assert "README.md, a text file git tracks" in judge("echo b > README.md")
    let_through = ["echo b > loose.md", "echo b > notes/new.md", f"cp {scratch}/x.txt notes/new-plan.md",
                   f"cp {scratch}/new.png docs/board.png", "python3 count.py > notes/m/count.out",
                   "python3 -I - > notes/m/mutations.json", f"echo b > {scratch}/x.txt", "cat README.md > /dev/null",
                   "git diff > /dev/null 2>&1", "echo b >&2", "cat README.md",
                   f"S={scratch}; echo b > $S/x.txt", f"cp README.md {scratch}/x.txt",
                   py(f"S = '{scratch}'\nopen(f'{{S}}/x.txt', 'w')"),
                   py(f"import os\nopen(os.path.join('{scratch}', 'x.txt'), 'w')"),
                   py("import sys\nopen(sys.argv[2], 'w').write('b')"), py("import os\nopen(os.environ['OUT'], 'w')"),
                   py("p = 'notes/new.md'\nopen(p, 'w')"), py("s = open('README.md').read()"),
                   py("p = 'notes/m/mutations.json'\nopen(p, 'w')"), "sed -i '' 's/a/b/' notes/m/count.out"]
    for command in let_through:
        assert judge(command) is None, command
    for command in let_through[-2:]:                # a generated file takes any writer: the in-place rule's too
        assert "[in-place]" in judge(command, listed=None), command
    assert judge(f"cp x.txt {tree}/README.md", scratch) and judge("echo b > x.txt", scratch) is None
    for command in refused:                         # the part absent: as today
        assert judge(command, listed=None) is None, command
    assert rg.TRACKED_WRITES is None                # the placeholder config does not list it


def test_the_role_guard_keeps_the_file_tools_out_of_the_main_tree(tmp_path):
    """The reviewer, 2026-10-09: "A" (girsa-verifier's finding: the role guard ran on Bash only, so a role's Edit, Write and
    NotebookEdit changed the main tree's files unguarded). The hook now runs on the file tools too (.claude/settings.json's
    matcher) and refuses every role but the operator a file in a guarded tree - judged by the nearest existing folder,
    so a new file in a new folder is caught - and lets a worktree, a copy and anything outside a repository through."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    guarded = tmp_path / "main"
    (guarded / "docs").mkdir(parents=True)
    other = tmp_path / "worktree"
    other.mkdir()
    main_tree = lambda here: os.path.realpath(here).startswith(os.path.realpath(guarded))
    assert rg.edit_refusal("ex-verifier", str(guarded / "docs" / "brief.md"), main_tree)
    assert rg.edit_refusal("ex-verifier", str(guarded / "new" / "deeper" / "x.md"), main_tree)    # folders not there yet
    assert rg.edit_refusal(rg.NO_ROLE, str(guarded / "docs" / "brief.md"), main_tree)
    assert rg.edit_refusal("ex-operator", str(guarded / "docs" / "brief.md"), main_tree) is None
    assert rg.edit_refusal("ex-verifier", str(other / "brief.md"), main_tree) is None
    assert rg.edit_refusal("ex-verifier", "", main_tree) is None
    # (the project's settings that run the guard on the file tools are the project's to test: Girsa's stayed there)
    assert rg.FILE_TOOLS == {"Edit": "file_path", "Write": "file_path", "NotebookEdit": "notebook_path"}


def test_the_role_guards_corpus_roots_are_the_books_homes_list(tmp_path):
    """STEP5-TEST-COPY-NOTICE-PLAN.md revision 2 item 6 (DON'T REINVENT THE WHEEL): the role guard reads its corpus roots from the one
    list of homes, pipeline/book_homes.json - a root added there is guarded with no second edit. A missing, unreadable
    or misshapen list leaves the fallback guarded, never nothing; a home with no root adds the fallback beside the good
    roots (girsa-verifier's LOW on 71175b1d). Placeholder roots."""
    import importlib.util
    listed = os.path.join(REPO, "homes.json")       # the placeholder project's `guard.homes`, read at import
    with open(listed, "w", encoding="utf-8") as fh:
        json.dump({"homes": [{"title": "Book Z", "root": "~/placeholder-z", "url": "u"}]}, fh)
    try:
        spec = importlib.util.spec_from_file_location("role_guard_roots", os.path.join(PKG, "role_guard.py"))
        guard = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(guard)
    finally:
        os.unlink(listed)
    assert guard.CORPUS_ROOTS == ("~/placeholder-z",), guard.CORPUS_ROOTS
    homes = tmp_path / "book_homes.json"
    homes.write_text(json.dumps({"homes": [{"title": "Book A", "root": "~/placeholder-a", "url": "u"},
                                           {"title": "Book B", "root": "~/placeholder-b", "url": "u"}]}), encoding="utf-8")
    assert guard.corpus_roots(str(homes)) == ("~/placeholder-a", "~/placeholder-b")
    for broken in ("{not json", json.dumps({"homes": [{"title": "no root"}]}), json.dumps({"homes": []}), json.dumps([])):
        homes.write_text(broken, encoding="utf-8")
        assert guard.corpus_roots(str(homes)) == guard.FALLBACK_CORPUS_ROOTS, broken
    assert guard.corpus_roots(str(tmp_path / "missing.json")) == guard.FALLBACK_CORPUS_ROOTS
    homes.write_text(json.dumps({"homes": [{"title": "Book A", "root": "~/placeholder-a", "url": "u"}, {"title": "no root"}]}),
                     encoding="utf-8")
    assert guard.corpus_roots(str(homes)) == ("~/placeholder-a",) + guard.FALLBACK_CORPUS_ROOTS, "a good root kept"


def test_the_role_guard_refuses_a_stash_and_a_copy_of_a_worktree_in_every_tree_of_this_repository():
    """The reviewer, 2026-10-27: "sweep the rules for missing gates - widen rules exactly as much as needed, no more".
    Two LANES.md rules broken on record with a gap in the guard: `git stash` was refused only in the main tree and only
    to the other roles, but the stash list is shared by every worktree (2026-10-20: the demo operator popped the
    builder's, in their worktrees) - now refused to every role in the main clone and every worktree, `list` and `show`
    still free, a copy (its own .git) or another repository untouched; and a rehearsal copy of a worktree shares its
    index and HEAD (2026-10-02) - a recursive `cp` of a linked worktree's top folder is refused. Placeholder paths."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    main = lambda p: os.path.normpath(p) == "/work/book"
    ours = lambda p: os.path.normpath(p) in ("/work/book", "/work/book-builder")     # the main clone and a worktree
    no = lambda role, cmd, cwd: rg.refusal(role, cmd, cwd, main_tree=main, read=lambda p: None, project_tree=ours)
    for role in ("ex-operator", "ex-builder", rg.NO_ROLE):
        for cwd in ("/work/book", "/work/book-builder"):
            for stash in ("git stash", "git stash push -m x", "git stash pop", "git -C . stash apply"):
                assert "stash list is shared" in (no(role, stash, cwd) or ""), (role, cwd, stash)
            for fine in ("git stash list", "git stash show -p"):
                assert no(role, fine, cwd) is None, (role, cwd, fine)
        assert no(role, "git stash", "/tmp/copy") is None, role                         # a copy: its own stash
    worktrees = {"/work/book-builder"}
    cp = lambda cmd, cwd="/tmp": rg.copy_refusal(cmd, cwd, is_worktree=lambda p: os.path.normpath(p) in worktrees)
    for bad in ("cp -c -R /work/book-builder /tmp/c", "cp -cR /work/book-builder/ /tmp/c", "cd /work && cp -R "
                "book-builder /tmp/c", "S=/work/book-builder; cp -r $S /tmp/c", "cp --recursive /work/book-builder x"):
        assert "linked worktree" in (cp(bad) or ""), bad
    for fine in ("cp -c -R /work/book /tmp/c", "cp /work/book-builder/a.txt /tmp/", "cp -R /work/book-builder/docs x",
                 "echo 'cp -R /work/book-builder x'"):
        assert cp(fine) is None, fine


def test_land_stages_a_renamed_file_under_both_its_names(tmp_path):
    """land.py's commit compares what it staged with the names it was given (`_staged`): a file moved to a new name is
    two names - the old one removed, the new one added - and git's rename detection reported the new one alone, so a
    commit naming both was refused as "a name that is ignored, unchanged or misspelt" (C8's build, 2026-10-27: known
    session cases renamed fixed-). Placeholder files."""
    import subprocess
    import land
    git = lambda *a: subprocess.run(["git", "-C", str(tmp_path), *a], check=True, capture_output=True)
    git("init", "-q")
    (tmp_path / "one.txt").write_text("placeholder\n", encoding="utf-8")
    git("add", "one.txt")
    git("-c", "user.name=placeholder", "-c", "user.email=placeholder", "commit", "-q", "-m", "start")
    (tmp_path / "one.txt").rename(tmp_path / "renamed.txt")
    git("add", "--", "one.txt", "renamed.txt")
    assert land._staged(str(tmp_path)) == ["one.txt", "renamed.txt"]


def test_land_py_takes_a_name_that_is_not_ascii_and_names_what_is_uncommitted(tmp_path, monkeypatch):
    """#924: git writes such a name in octal escapes unless told not to, so the names staged never matched the names
    given, and a Hebrew file could not be committed. #521: a landing refused over uncommitted changes says which.
    Placeholder repository."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    message, name = tmp_path / "message.txt", "\u05d3\u05d5\u05d2\u05de\u05d4 one.txt"
    message.write_text("Placeholder change\n", encoding="utf-8")
    (tree / name).write_text("placeholder\n", encoding="utf-8")
    land.commit("ex-builder", "code", str(message), [name], tests="none", cwd=str(tree))
    assert git(tree, "show", "--name-only", "-z", "--format=", "HEAD").strip("\0\n") == name
    (tree / name).write_text("changed\n", encoding="utf-8")
    with pytest.raises(land.Refused) as refused:
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    # git's line whole: its first column blank, the change in the worktree and not in the index (#2959)
    assert "uncommitted changes" in str(refused.value) and f'\n M "{name}"' in str(refused.value), refused.value
    real = land.git
    monkeypatch.setattr(land, "git", lambda cwd, first, *a, **k: real(
        cwd, "no-such-command" if first == "status" else first, *a, **k))
    with pytest.raises(land.Refused, match="no-such-command") as refused:     # a git status that fails is no clean tree
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert "git status failed" in str(refused.value) and "has uncommitted" not in str(refused.value), refused.value
    assert calls["board"] == [], calls



def test_nothing_is_written_into_a_pin_by_any_role_and_the_checkouts_main_tree_is_the_operators(tmp_path, monkeypatch):
    """design-study/STEP-MISHMERET-MOVE-PLAN.md in Girsa, section 1, THE PIN: a pin (`<tree>/.pins/<sha>` of a tree in
    `guard.trees`) is the code every hook runs, so a file tool's write into it, or a git command there that changes a
    tree, is refused to every role, the operator too; a read passes, and so does a `.pins` folder of a tree not named.
    The checkout's own main tree is guarded like the project's: the operator's alone, its linked worktrees anyone's.
    Placeholder repositories in the placeholder project's checkout path."""
    import importlib.util
    import subprocess
    checkout = os.path.join(REPO, "checkout")              # the placeholder config's `guard.trees`
    git = lambda cwd, *a: subprocess.run(["git", "-C", str(cwd), "-c", "user.name=placeholder", "-c",
                                          "user.email=placeholder@example.org", *a], check=True, capture_output=True)
    os.makedirs(checkout)
    try:
        git(checkout, "init", "-q", "-b", "main")
        git(checkout, "commit", "-q", "--allow-empty", "-m", "placeholder")
        sha = subprocess.run(["git", "-C", checkout, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        pin = os.path.join(checkout, ".pins", sha)
        git(checkout, "worktree", "add", "-q", "--detach", pin, sha)
        git(checkout, "worktree", "add", "-q", "-b", "feature", os.path.join(checkout, "..", "checkout-feature"))
        spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
        rg = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rg)
        assert rg.pin_of(os.path.join(pin, "mishmeret", "role_guard.py")) == os.path.realpath(pin)
        assert rg.pin_of(os.path.join(checkout, ".pins")) is None and rg.pin_of(os.path.join(checkout, "x.py")) is None
        assert rg.pin_of(str(tmp_path / ".pins" / sha / "x.py")) is None, "a .pins folder of a tree not named"
        file_event = lambda role, path: {"tool_name": "Write", "agent_type": role,
                                         "tool_input": {"file_path": path, "content": "x"}}
        bash = lambda role, command, cwd: {"tool_name": "Bash", "agent_type": role, "cwd": cwd,
                                           "tool_input": {"command": command}}
        for role in ("ex-operator", "ex-builder", rg.NO_ROLE):
            assert rg.check(file_event(role, os.path.join(pin, "mishmeret", "board.py")), [""]) == 2, role
            for command, cwd in (("git checkout -q main", pin), (f"git -C {pin} reset --hard", REPO),
                                 (f"cd {pin} && git merge --ff-only main", REPO), ("git stash", pin)):
                assert rg.check(bash(role, command, cwd), [""]) == 2, (role, command)
            for command, cwd in (("git log -1", pin), ("git stash list", pin), (f"git -C {pin} status", REPO),
                                 (f"git -C {checkout} worktree add --detach .pins/{'1' * 40} main", REPO)):
                assert rg.check(bash(role, command, cwd), [""]) == 0, (role, command)
        # the checkout's main tree: the operator's alone; a linked worktree of it is anyone's
        assert rg.check(bash("ex-builder", "git checkout -q -b x", checkout), [""]) == 2
        assert rg.check(bash("ex-operator", "git merge --ff-only feature", checkout), [""]) == 0
        assert rg.check(bash("ex-builder", "git checkout -q -b x", os.path.join(checkout, "..", "checkout-feature")),
                        [""]) == 0
        assert rg.check(file_event("ex-builder", os.path.join(checkout, "README.md")), [""]) == 2
        assert rg.check(file_event("ex-operator", os.path.join(checkout, "README.md")), [""]) == 0
    finally:
        import shutil
        shutil.rmtree(checkout, ignore_errors=True)
        shutil.rmtree(os.path.join(REPO, "checkout-feature"), ignore_errors=True)


def test_a_role_writes_in_its_temp_folder_beside_the_board(tmp_path):
    """notes/PLAN-FENCE-HOMES.md, D: a fenced Claude Code role's scratch is `<board_dir>/tmp/<role>`, there since the
    guard closes the main clone, where its home is, to the file tools. A guard that closed the Board's folder too would
    leave it no scratch."""
    import subprocess as sp
    import fence
    from conftest import project_config
    book = tmp_path / "book"
    sp.run(["git", "init", "-q", str(book)], check=True)
    cfg = project_config(tmp_path)
    (book / ".mishmeret").mkdir()
    (book / ".mishmeret" / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MISHMERET_", "CLAUDE_"))}

    def judged(role, tool, path):
        event = {"tool_name": tool, "agent_type": role, "cwd": str(book),
                 "tool_input": {"file_path": path, "content": "x", "old_string": "", "new_string": "x"}}
        return sp.run([sys.executable, os.path.join(PKG, "role_guard.py")], input=json.dumps(event), text=True,
                      capture_output=True, env=dict(env, CLAUDE_PROJECT_DIR=str(book))).returncode
    for role in ("ex-builder", "ex-operator"):
        temp = fence.temp_of(cfg, role)
        os.makedirs(temp)
        for tool in ("Write", "Edit"):
            assert judged(role, tool, f"{temp}/m1.txt") == judged(role, tool, f"{temp}/new/m1.txt") == 0, (role, tool)
    assert judged("ex-builder", "Write", str(book / "m1.txt")) == 2, "the main clone stays closed"


def test_no_role_changes_a_foreign_repository_in_its_main_clone_or_any_worktree(tmp_path):
    """Board #153 B: a repository in `guard.foreign` (a Mishmeret session wrote into Girsa: d87aa497, through land.py)
    is refused to every role, the operator too, in its main clone AND every linked worktree - a file tool's write, a
    git command that changes a tree (merge --ff-only too), and land.py commit or land. A read passes; so does a copy with
    its own .git, and the same commands in a worktree of a repository not named. The placeholder config names none
    (the field is optional: absent, FOREIGN is empty); the test names its own. Placeholder repositories in tmp_path."""
    import importlib.util
    import subprocess
    foreign, other = str(tmp_path / "foreign"), str(tmp_path / "other")
    git = lambda cwd, *a: subprocess.run(["git", "-C", str(cwd), "-c", "user.name=placeholder", "-c",
                                          "user.email=placeholder@example.org", *a], check=True, capture_output=True)
    for repo in (foreign, other):
        os.makedirs(repo)
        git(repo, "init", "-q", "-b", "main")
        git(repo, "commit", "-q", "--allow-empty", "-m", "placeholder")
        git(repo, "worktree", "add", "-q", "-b", "feature", repo + "-wt")
    subprocess.run(["cp", "-R", foreign, str(tmp_path / "copy")], check=True)
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    assert rg.FOREIGN == ()
    rg.FOREIGN = (foreign,)
    file_event = lambda role, path: {"tool_name": "Write", "agent_type": role,
                                     "tool_input": {"file_path": path, "content": "x"}}
    bash = lambda role, command, cwd: {"tool_name": "Bash", "agent_type": role, "cwd": cwd,
                                       "tool_input": {"command": command}}
    for role in ("ex-operator", "ex-builder", rg.NO_ROLE):
        for tree in (foreign, foreign + "-wt"):
            assert rg.check(file_event(role, os.path.join(tree, "new", "x.md")), [""]) == 2, (role, tree)
            for command, cwd in (("git checkout -q -b x", tree), (f"git -C {tree} merge --ff-only main", REPO),
                                 (f"cd {tree} && ./venv/bin/python tools/land.py commit {role} code -F m x.py", REPO)):
                assert rg.check(bash(role, command, cwd), [""]) == 2, (role, command)
            for command, cwd in (("git log -1", tree), (f"git -C {tree} status", REPO), ("git stash list", tree)):
                assert rg.check(bash(role, command, cwd), [""]) == 0, (role, command)
        assert rg.check(file_event(role, str(tmp_path / "copy" / "x.md")), [""]) == 0, "a copy is not the repository"
    assert rg.check(file_event("ex-builder", os.path.join(other + "-wt", "x.md")), [""]) == 0
    assert rg.check(bash("ex-builder", "git checkout -q -b y", other + "-wt"), [""]) == 0
    assert rg.foreign_tree(foreign + "-wt") == foreign and rg.foreign_tree(other) is None


def test_a_repository_closed_by_this_machines_own_list_is_refused_from_every_tree(tmp_path):
    """notes/PLAN-FOREIGN-LOCAL.md: the main clone's local file closes a repository as `guard.foreign` does, beside the
    committed entry, and is found from a worktree's config too - whose own folder holds none, and one put there is not
    read. The refusal names the list. A broken file, or our own repository in either list, stops the writes and names
    the file; what only reads passes. The guard run as the hook runs it, on placeholder repositories."""
    import subprocess
    from conftest import minimal_config
    own, wt, listed, named, free = (str(tmp_path / n) for n in ("own", "own-wt", "listed", "named", "free"))
    git = lambda cwd, *a: subprocess.run(["git", "-C", cwd, "-c", "user.name=placeholder", "-c",
                                          "user.email=placeholder@example.org", *a], check=True, capture_output=True)
    for repo in (own, listed, named, free):
        os.makedirs(os.path.join(repo, ".claude"))
        git(repo, "init", "-q", "-b", "main")
        git(repo, "commit", "-q", "--allow-empty", "-m", "placeholder")
        git(repo, "worktree", "add", "-q", "-b", "feature", repo + "-wt")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MISHMERET", "CLAUDE"))}
    local = lambda tree: os.path.join(tree, ".claude", "mishmeret.local.json")

    def lists(committed, text, at=own):
        os.makedirs(os.path.join(wt, ".claude"), exist_ok=True)
        for tree in (own, wt):
            with open(os.path.join(tree, ".claude", "mishmeret.json"), "w", encoding="utf-8") as fh:
                json.dump(minimal_config(guard={"foreign": committed}), fh)
            if os.path.exists(local(tree)):
                os.unlink(local(tree))
        with open(local(at), "w", encoding="utf-8") as fh:
            fh.write(text if isinstance(text, str) else json.dumps(text))

    def refused(command, tree=own, role="ex-operator"):     # what it says, or None when it lets the command run
        write = {"tool_name": "Write", "tool_input": {"file_path": command, "content": "x"}}
        event = {**(write if command.startswith("/") else {"tool_name": "Bash", "tool_input": {"command": command}}),
                 "hook_event_name": "PreToolUse", "agent_type": role, "cwd": tree}
        out = subprocess.run([sys.executable, os.path.join(PKG, "role_guard.py")], input=json.dumps(event), text=True,
                             env=dict(env, MISHMERET_CONFIG=f"{tree}/.claude/mishmeret.json"), capture_output=True)
        assert out.returncode in (0, 2), out.stderr
        return out.stderr if out.returncode else None

    writes = lambda repo: (f"git -C {repo} tag x", f"git -C {repo}-wt commit --allow-empty -m x", f"{repo}/x.md")
    lists([named], {"guard": {"foreign": [listed]}})
    file = os.path.realpath(local(own))
    for tree in (own, wt):
        for command in writes(listed):
            assert f"(`guard.foreign` in {file})" in (refused(command, tree) or ""), (tree, command)
    for command in writes(named):
        assert "(its config's `guard.foreign`)" in (refused(command) or ""), command
    assert not [c for c in (*writes(free), f"git -C {listed} log", f"git -C {wt} tag y", f"{wt}/x.md") if refused(c)]
    lists([], {"guard": {"foreign": [listed]}}, at=wt)
    assert not [t for t in (own, wt) if refused(f"git -C {listed} tag x", t)], "one file, the main clone's"
    # a fault: each write is stopped by the file's name and the way out, and a read is not
    lists([], {"guard": {"foreign": [listed], "trees": []}})
    for command in (*writes(listed), f"git -C {wt} tag y"):
        said = refused(command) or ""
        assert file in said and "with `rm`" in said, (command, said)
    assert not [c for c in (f"git -C {listed} log", "ls", f"rm {local(own)}") if refused(c)]
    for committed, given, where in (([], [wt], file), ([wt], [], f"{own}/.claude/mishmeret.json")):
        lists(committed, {"guard": {"foreign": given}})
        said = refused(f"git -C {own} tag y") or ""
        assert f"{where}: guard.foreign names {wt}, this project's own repository" in said, said
        assert ("with `rm`" in said) == bool(given) and not refused(f"git -C {free} tag z"), said


FOREIGN_WRITES = ("tag -f x", "tag -d x", "tag -a x -m y", "push origin main", "fetch origin",
                  "fetch origin +refs/tags/t:refs/tags/t", "worktree add --detach {tree}/.pins/abc HEAD",
                  "worktree remove {tree}-wt", "branch x", "branch -f x", "branch -D feature",
                  "branch --set-upstream-to=origin/main", "notes add -m x", "reflog expire --all", "gc --prune=now",
                  "symbolic-ref HEAD refs/heads/x", "update-ref refs/heads/x HEAD", "pack-refs --all", "replace a b",
                  "remote prune origin", "config user.name x", "tag -d x --contains HEAD",
                  "branch -D feature --merged")
FOREIGN_READS = ("tag", "tag -l", "tag --list v*", "tag -n", "branch -a", "branch --show-current", "branch --list f*",
                 "branch -r --contains HEAD", "worktree list", "notes", "notes list", "notes show", "reflog",
                 "reflog show main", "remote -v", "remote get-url origin", "config --get user.name",
                 "symbolic-ref --short HEAD", "ls-remote origin", "merge-base --is-ancestor HEAD main",
                 "archive HEAD -o {scratch}/x.tar", "format-patch -1 -o {scratch}/p", "worktree add --help")


def test_every_write_in_a_foreign_repository_is_refused_and_its_reads_pass(tmp_path):
    """notes/PLAN-RELATIONSHIPS.md step 5 (measure 3, on the first project's pin with Mishmeret and the normalizer moved
    to `guard.foreign`: a tag, a push, a fetch and a pin's worktree passed - the rule read CHANGES_MAIN's verbs alone -
    and a tracked file's `sed -i` passed, the in-place rule reading guarded trees alone). Now in a foreign repository's
    main clone and any worktree, for every role, the operator too: every git write is refused - a fetch too
    (girsa-architect's D3: with a refspec it moves a tag) - and its reads pass: READS, the verbs that write only outside
    it, the list, show and get forms of the rest; an in-place edit of a tracked file is refused, an untracked one's
    passes. Placeholder repositories in tmp_path."""
    import importlib.util
    import subprocess
    foreign = str(tmp_path / "foreign")
    git = lambda cwd, *a: subprocess.run(["git", "-C", str(cwd), "-c", "user.name=placeholder", "-c",
                                          "user.email=placeholder@example.org", *a], check=True, capture_output=True)
    os.makedirs(foreign)
    git(foreign, "init", "-q", "-b", "main")
    (tmp_path / "foreign" / "tracked.txt").write_text("a\n", encoding="utf-8")
    git(foreign, "add", "tracked.txt")
    git(foreign, "commit", "-q", "-m", "placeholder")
    git(foreign, "worktree", "add", "-q", "-b", "feature", foreign + "-wt")
    for tree in (foreign, foreign + "-wt"):
        (tmp_path / os.path.basename(tree) / "untracked.txt").write_text("a\n", encoding="utf-8")
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    rg.FOREIGN = (foreign,)
    bash = lambda role, command, cwd: {"tool_name": "Bash", "agent_type": role, "cwd": cwd,
                                       "tool_input": {"command": command}}
    for role in ("ex-operator", "ex-builder", rg.NO_ROLE):
        for tree in (foreign, foreign + "-wt"):
            for words in FOREIGN_WRITES:
                command = f"git -C {tree} " + words.format(tree=foreign, scratch=tmp_path)
                assert rg.check(bash(role, command, REPO), [""]) == 2, (role, command)
            for words in FOREIGN_READS:
                command = f"git -C {tree} " + words.format(tree=foreign, scratch=tmp_path)
                assert rg.check(bash(role, command, REPO), [""]) == 0, (role, command)
            assert rg.check(bash(role, f"sed -i '' s/a/b/ {tree}/tracked.txt", REPO), [""]) == 2, (role, tree)
            assert rg.check(bash(role, f"sed -i '' s/a/b/ {tree}/untracked.txt", REPO), [""]) == 0, (role, tree)
            assert rg.check(bash(role, f"HOME={tmp_path} git -C {tree} worktree add -b y {tmp_path}/y", REPO),
                            [""]) == 2, (role, tree)
    # the same reads and writes in a repository not foreign: the operator's writes there are the other rules' as before
    rg.FOREIGN = ()
    assert rg.check(bash("ex-operator", f"git -C {foreign} tag -f x", REPO), [""]) == 0, "not foreign: as before"


def test_a_clean_rebase_leaves_its_stamp_so_a_rebase_by_hand_before_the_next_call_is_checked(tmp_path, monkeypatch):
    """girsa-verifier's LOW 2 on step 3: the stamp, dropped after a rebase that finished in the call, left a rebase run
    by hand in the worktree before the next call unchecked. Now it is kept marked clean: at the next call it is dropped
    while the branch still sits on what it was rebased onto (an amend after a red gate lands, step 3's case), and the
    hand rebase's replays are checked when main has moved under it - a wrong resolution refused. Placeholder repos."""
    import subprocess
    for case in ("amended", "by hand"):
        (tmp_path / case.replace(" ", "-")).mkdir()
        land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path / case.replace(" ", "-"), monkeypatch)
        (tree / "placeholder.py").write_text("def kept():\n    return 1\n\n\ndef added():\n    return 2\n",
                                             encoding="utf-8")
        git(tree, "commit", "-q", "-am", "placeholder: a function added")
        monkeypatch.setattr(land, "run_gate", lambda t, name, *_: 1)
        with pytest.raises(land.Red):                                   # rebased cleanly, then the gate is red
            land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
        monkeypatch.setattr(land, "run_gate", lambda t, name, *_: 0)
        if case == "amended":
            git(tree, "commit", "-q", "--amend", "-m", "placeholder: a function added, the message amended")
            head = land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
            assert git(main, "rev-parse", "main").strip() == head
            continue
        (main / "placeholder.py").write_text("def kept():\n    return 9\n", encoding="utf-8")
        git(main, "commit", "-q", "-am", "placeholder: main's change")
        assert subprocess.run(["git", "-C", str(tree), "rebase", "main"], capture_output=True).returncode != 0
        (tree / "placeholder.py").write_text("def kept():\n    return 9\n", encoding="utf-8")     # the branch's side lost
        git(tree, "add", "placeholder.py")
        subprocess.run(["git", "-C", str(tree), "-c", "core.editor=true", "rebase", "--continue"], check=True,
                       capture_output=True)
        with pytest.raises(land.Refused, match="left out by the rebase: the branch does not hold its change"):
            land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")


def test_a_rebases_stamp_is_its_own_branchs(tmp_path, monkeypatch):
    """The first project's finding of 2026-12-20 (#1598): a branch rebased cleanly and then refused left its stamp, and
    the worktree's next branch was checked against it - refused, with advice that would have put it on the other
    branch's commit. Each branch now has its own, so the second lands; and the first, whose conflict was resolved
    wrongly, is still refused after it. Placeholder repos."""
    import json
    import subprocess
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    go = lambda: land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")

    def main_moves(name, text):
        (main / name).write_text(text, encoding="utf-8")
        git(main, "add", name)
        git(main, "commit", "-q", "-m", f"placeholder: main's {name}")

    def second(name):
        git(tree, "switch", "-q", "-c", f"placeholder/{name}", "main")          # a slash, as a branch's name may hold
        (tree / f"{name}.txt").write_text("placeholder\n", encoding="utf-8")
        git(tree, "add", f"{name}.txt")
        git(tree, "commit", "-q", "-m", f"placeholder: {name}")
        head = go()
        assert git(main, "rev-parse", "main").strip() == head == git(tree, "rev-parse", "HEAD").strip()
    (tree / "placeholder.py").write_text("def kept():\n    return 1\n\n\ndef added():\n    return 2\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: a function added")
    monkeypatch.setattr(land, "run_gate", lambda t, name, *_: 1)
    with pytest.raises(land.Red):                                       # rebased cleanly, then refused
        go()
    monkeypatch.setattr(land, "run_gate", lambda t, name, *_: 0)
    main_moves("elsewhere.txt", "placeholder\n")
    second("after-a-clean-one")
    git(tree, "switch", "-q", "feature")
    main_moves("placeholder.py", "def kept():\n    return 9\n")
    with pytest.raises(land.Refused, match="the rebase stopped on a conflict"):
        go()
    (tree / "placeholder.py").write_text("def kept():\n    return 9\n\n\ndef added():\n    return 2\n", encoding="utf-8")
    land.check_conflict(["placeholder.py"], ["kept"], cwd=str(tree))    # at the stop, where HEAD names no branch
    with open(land._stamp_path(land.Where(str(tree))), encoding="utf-8") as fh:
        assert json.load(fh)["accept"] == {"placeholder.py": ["kept"]}
    (tree / "placeholder.py").write_text("def kept():\n    return 9\n", encoding="utf-8")     # the branch's side lost
    git(tree, "add", "placeholder.py")
    subprocess.run(["git", "-C", str(tree), "-c", "core.editor=true", "rebase", "--continue"], check=True,
                   capture_output=True)
    second("after-a-wrong-one")
    git(tree, "switch", "-q", "feature")
    with pytest.raises(land.Refused, match="left out by the rebase: the branch does not hold its change"):
        go()


def test_check_conflict_compares_three_versions_statement_by_statement():
    """land.merged_statement_faults (girsa-verifier's MEDIUM 2 on the landing plan): each top-level statement against the
    base and both sides. The keep-both merge that lost a test's last line (7d892135) is red; a function main deleted and
    the branch left alone is green when absent and red when kept; a module constant lost is red; a function both sides
    changed is named until accepted. Placeholder source."""
    land = _land()
    base = "LIMIT = 1\n\ndef shared():\n    return 1\n\ndef gone():\n    return 0\n"
    ours = "LIMIT = 1\n\ndef shared():\n    return 1\n\ndef test_a():\n    assert 1\n    assert 2\n"   # gone deleted
    theirs = base + "\ndef test_b():\n    assert 3\n"
    good = "LIMIT = 1\n\ndef shared():\n    return 1\n\ndef test_a():\n    assert 1\n    assert 2\n\ndef test_b():\n" \
           "    assert 3\n"
    assert land.merged_statement_faults(base, ours, theirs, good) == []
    lost_line = good.replace("    assert 2\n", "")
    assert land.merged_statement_faults(base, ours, theirs, lost_line) == [
        ("test_a", "differs from the side that changed it")]
    kept = good + "\ndef gone():\n    return 0\n"
    assert land.merged_statement_faults(base, ours, theirs, kept) == [
        ("gone", "present, where one side deleted it and the other left it")]
    assert land.merged_statement_faults(base, ours, theirs, good.replace("LIMIT = 1\n\n", "")) == [
        ("= LIMIT", "absent, where the merge keeps it")]
    both = theirs.replace("return 1", "return 2")
    ours_both = ours.replace("return 1", "return 3")
    resolved = good.replace("return 1", "return 3")
    assert [k for k, _w in land.merged_statement_faults(base, ours_both, both, resolved)] == ["shared"]
    assert land.merged_statement_faults(base, ours_both, both, resolved, accept=("shared",)) == []


def test_no_refusal_cites_one_projects_documents_board_items_or_dated_incidents():
    """Mishmeret is general-purpose (the reviewer in Girsa, 2026-11-01: "the next project will have different roles"):
    a refusal keeps its reason and its remedy, and cites no project's document, Board item, status id or dated incident
    (girsa-verifier's LOW on step 4; the words girsa-operator's). Every string a return or raise in the guard, the
    landing tool and the commit check builds; comments and docstrings are history and not read."""
    import ast
    cited = re.compile(r"Board #|LANES|START_HERE|WRITING\.md|\b0[A-Z]{2}\b|skill `|tools/land\.py|corpus root|"
                       r"rulings file|20\d\d-\d\d-\d\d")
    found = []
    for name in ("role_guard.py", "land.py", "time_precommit.py"):
        tree = ast.parse(open(os.path.join(PKG, name), encoding="utf-8").read())
        for node in ast.walk(tree):
            if isinstance(node, (ast.Return, ast.Raise)):
                for c in ast.walk(node):
                    if isinstance(c, ast.Constant) and isinstance(c.value, str) and cited.search(c.value):
                        found.append(f"{name}:{c.lineno}: {c.value}")
    assert not found, "\n".join(found)


def _fresh_guard():
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    return rg


def untagged(source):
    """Each string of `source` that says "refused by the role guard" without its rule's tag right after it, as
    `refused by the role guard [<tag>]:` (mishmeret-architect's condition 4, notes/design/check-wrapper-2026-12-03.md)."""
    import ast
    return [c.value for c in ast.walk(ast.parse(source)) if isinstance(c, ast.Constant) and isinstance(c.value, str)
            and "refused by the role guard" in c.value and not c.value.startswith("^")
            and not re.search(r"refused by the role guard \[[a-z-]+\]:", c.value)]


def test_every_refusal_names_its_rule_by_a_tag_at_one_place():
    with open(os.path.join(PKG, "role_guard.py"), encoding="utf-8") as fh:
        assert untagged(fh.read()) == []
    assert untagged("x = f'refused by the role guard: `{a}` no tag'")          # A SIGNAL THAT CANNOT DISAGREE
    assert untagged("x = 'refused by the role guard [Push]: a capital'")
    assert untagged("x = f'refused by the role guard [push]: {a}'") == []


def test_the_piped_and_check_status_refusals_print_the_wrapper_filled_in():
    """notes/PLAN-CHECK-WRAPPER.md, part 2: the refusal teaches the fix - the refused check as the wrapper's line, with
    no LOG; a check with shell syntax of its own through `bash -c`, one with an assignment through `env`."""
    rg = _fresh_guard()
    piped = lambda c: rg.piped_check_refusal(c, "/work/elsewhere", read=lambda p: None)
    status = lambda c: rg.check_status_refusal(c, "/work/elsewhere", read=lambda p: None)
    # the wrapper named: the guard's own check.py where the project has no shim, the project's shim where it has one
    # (mishmeret-verifier's LOW 1 on the plan)
    own = rg._home_as_tilde(os.path.join(PKG, "check.py"))
    assert f"`python3 {own} -n 5 -- pytest -q`" in piped("pytest -q | tail -1")
    shim = os.path.join(rg.HOOK_REPO, ".claude", "check.py")
    os.makedirs(os.path.dirname(shim), exist_ok=True)
    with open(shim, "w", encoding="utf-8") as fh:
        fh.write("# the project's shim\n")
    try:
        shim = rg._home_as_tilde(shim)
        # what stands before the check is kept as written (mishmeret-verifier's MEDIUM 1: a `cd` dropped ran the check
        # in another folder; a variable dropped left it empty); a redirect or a list of its own through `bash -c`
        for command, line in (("pytest -q tests/ 2>&1 | tail -5", "pytest -q tests/"),
                              ("cd /work/b && pytest -q 2>&1 | tail -3", "cd /work/b && #pytest -q"),
                              ("P=python3; $P -m pytest x | tail -1", "P=python3; #$P -m pytest x"),
                              ("X=1 pytest -q | tail -1", "env X=1 pytest -q"),
                              ("pytest -q $(cat args) | tail -1", "pytest -q $(cat args)"),
                              ("pytest -q > out.txt | tail -1", "bash -c 'pytest -q > out.txt'"),
                              ("cd /work/b && bash -c 'pytest x' | tail -1", "cd /work/b && #pytest x"),
                              ("python3 tools/check_draft.py d.txt | head", "python3 tools/check_draft.py d.txt")):
            before, _, check = line.rpartition("#")
            taught = f"{before}python3 {shim} -n 5 -- {check}"
            why = piped(command)
            assert why.startswith("refused by the role guard [piped-check]:"), why
            assert f"run it as `{taught}` - " in why, (command, why)
            assert piped(taught) is None and status(taught) is None, taught         # the line taught runs
            # a rule tied to how a result is used (the reviewer, message #46; Board #25)
            assert ("When you act on a command's result, write its output to a file, read its own status, then read "
                    "the file (with tail, head or grep, as much as you need); a read whose status you don't act on "
                    "may pipe.") in why
        why = status("cd /work/b; pytest -q; git commit -m x")
        assert why.startswith("refused by the role guard [check-status]:"), why
        assert f"`cd /work/b; python3 {shim} -n 5 -- pytest -q`" in why, why
        # a check inside a list the line would leave open: the check alone, put where it stands (mishmeret-verifier's
        # LOW 1 on the build); the line that parses keeps what comes before it, as above
        for command, alone in (("for x in a b; do pytest -q $x 2>&1 | tail -1; done", "pytest -q $x"),
                               ("if true; then pytest -q | tail -1; fi", "pytest -q"),
                               ("(cd /work/b && pytest -q | tail -1)", "pytest -q"),
                               ("for d in a; do r=$(pytest -q $d | tail -1); done", "pytest")):
            why = piped(command)
            line = f"python3 {shim} -n 5 -- {alone}"
            assert f"run it as `{line}`, put where the check stands" in why, (command, why)
            assert rg._parses(line) and piped(line) is None, line
        why = status("for x in a; do pytest -q $x; done; git commit -m x")
        assert f"`python3 {shim} -n 5 -- pytest -q $x`, put where the check stands" in why, why
        # a project whose shims are in .mishmeret/ is taught that one, before .claude/'s (#1204), and the line runs
        home = os.path.join(rg.HOOK_REPO, ".mishmeret")
        os.makedirs(home, exist_ok=True)
        try:
            with open(os.path.join(home, "check.py"), "w", encoding="utf-8") as fh:
                fh.write("# the project's shim\n")
            taught = f"python3 {rg._home_as_tilde(os.path.join(home, 'check.py'))} -n 5 -- pytest -q"
            why = piped("pytest -q | tail -1")
            assert f"run it as `{taught}` - " in why, why
            assert piped(taught) is None and status(taught) is None, taught
        finally:
            os.unlink(os.path.join(home, "check.py"))
    finally:
        os.unlink(os.path.join(rg.HOOK_REPO, ".claude", "check.py"))


def test_a_check_run_through_the_wrapper_is_judged_as_that_check():
    rg = _fresh_guard()
    status = lambda c: rg.check_status_refusal(c, "/work/elsewhere", read=lambda p: None)
    piped = lambda c: rg.piped_check_refusal(c, "/work/elsewhere", read=lambda p: None)
    assert status("python3 .claude/check.py -- pytest -q; git commit -m x")           # its status read by nothing
    assert status("python3 ~/w/.claude/check.py log -n 5 -- pytest -q; git commit -m x")
    assert status("python3 .claude/check.py -n 5 -- pytest -q && git commit -m x") is None
    assert status("python3 .claude/check.py -- ls; git commit -m x") is None             # not a check
    assert piped("python3 .claude/check.py -- pytest -q | tail -3")                       # its status piped away
    assert piped("python3 .claude/check.py -n 5 -- pytest -q") is None
    # a python's own flags before the wrapper (mishmeret-verifier's NIT 1)
    assert piped("python3 -I .claude/check.py -- pytest -q | tail -3")
    assert status("python3 -I -u .claude/check.py -- pytest -q; git commit -m x")


def test_a_command_after_a_runners_dashes_is_judged_as_it_is_bare():
    """mishmeret-verifier's #907, mishmeret-architect's #913 conditions 1 and 3 (notes/PLAN-CHECK-WRAPPER-HOLE.md): a
    command after check.py's `--` was judged by the check rules alone - `python3 .claude/check.py -n 5 -- git push
    origin main` passed where the push is refused. A shipped runner (RUNNERS) is a wrapper: behind each form of it, a
    command is refused as it is bare, with the same reason and tag, and a fine one runs. Placeholder paths."""
    rg = _fresh_guard()
    ours = lambda p: os.path.normpath(p).startswith("/work/book")
    main = lambda p: ours(p) and "/work/book-" not in os.path.normpath(p)
    say = lambda c, role="ex-builder", cwd="/work/book-builder": (
        rg.refusal(role, c, cwd, main_tree=main, read=lambda p: None, project_tree=ours, guarded=ours)
        or rg.tmux_refusal(c, "/work/elsewhere", lambda p: None))
    bad = {"git push origin main": "[push]", "tmux kill-server": "[tmux-live]", "pkill tmux": "[tmux-kill]",
           "git -C /work/book merge --ff-only x": "[through-land]", "git commit -m x": "[through-land]"}
    runners = ("python3 .claude/check.py -n 5 --", "python3 /work/book/.claude/check.py /tmp/log -n 0 --",
               "/work/book/.venv/bin/python -I .claude/check.py --", ".claude/check.py --", "python3 mishmeret/check.py --",
               "nohup python3 .claude/check.py --", "$PY .claude/check.py --", '"$PY" .claude/check.py --',
               "${PY} -u .claude/check.py --", '"python3" .claude/check.py --', 'python3 ".claude/check.py" --',
               "python3 -m mishmeret.check --", "sudo python3 .claude/check.py --",
               "python3 /work/pins/abc/mishmeret/check.py --", "python3 .claude/check.py -- env X=1",
               "python3 .claude/check.py -- timeout 5", "python3 .claude/check.py -- python3 .claude/check.py --",
               # Python's options as it takes them (the review's LOW 2 on 97cd24c)
               "python3 -W ignore .claude/check.py --", "python3 -Wignore .claude/check.py --",
               "python3 -X dev .claude/check.py --", "python3 -IB .claude/check.py --",
               "python3 -IW ignore .claude/check.py --", "python3 -u -B -I .claude/check.py LOG -n 0 --",
               # Python's `--` before the script, -m attached or ending a cluster (the verifier's LOW 1 on c67da5c)
               "python3 -- .claude/check.py --", "$PY -I -- .claude/check.py LOG --", "python3 -mmishmeret.check --",
               "python3 -Im mishmeret.check --", "python3 -Immishmeret.check --")
    for cmd, tag in bad.items():
        bare = say(cmd)
        assert bare and tag in bare, cmd
        for r in runners:
            assert say(f"{r} {cmd}") == bare, (r, cmd)
            assert say(f"{r} {cmd} 2>&1; echo done") == say(f"{cmd} 2>&1; echo done"), (r, cmd)
        assert say(f"bash -c 'python3 .claude/check.py -- {cmd}'") == bare, cmd
    # the operator's own: its push runs bare and wrapped alike; a commit in the main tree is refused both ways
    assert say("git push origin main", "ex-operator", "/work/book") is None
    assert say("python3 .claude/check.py -- git push origin main", "ex-operator", "/work/book") is None
    # the word reader's leads: env's -S string after the dashes (the review's NOTE 1)
    assert "[push]" in (say('python3 .claude/check.py -- env -S "git push origin main"') or "")
    for fine in ("pytest -q", "git status", "python3 -m pytest tests/ -q", "git log --oneline -3", "make test",
                 "echo git push origin main"):
        for r in runners:
            assert say(f"{r} {fine}") is None, (r, fine)
    # a python that runs no runner: `-c`'s code is the program, the script's name is an argument
    assert say("python3 -c 'print(1)' .claude/check.py -- git push origin main") is None
    # one parse per repeat (MEDIUM 1 on 7f50d2f): an option's argument is never a runner's head
    script = ("import sys; sys.path.insert(0, sys.argv[1]); import role_guard as rg\n"
              "for rep in ('stdbuf -oL python3 check.py -- ', 'stdbuf -oL $PY check.py x -- ',\n"
              "            'nice -n 5 python3 -I .claude/check.py LOG -n 5 -- '):\n"
              "    assert rg.tmux_refusal(rep * 40 + 'tmux kill-server', '/w', lambda p: None), rep\n"
              "    assert rg.tmux_refusal(rep * 40 + 'echo ok', '/w', lambda p: None) is None, rep\n")
    import subprocess
    subprocess.run([sys.executable, "-c", script, PKG], check=True, timeout=10)
    # the check rules step over a runner as every rule does (mishmeret-architect's #938 A): a gated step after one
    status = lambda c: rg.check_status_refusal(c, "/work/elsewhere", read=lambda p: None)
    assert "[check-status]" in (status("pytest; git push origin main") or "")
    for cmd in ("pytest; python3 .claude/check.py -- git push origin main",
                "python3 .claude/check.py -- pytest; python3 .claude/check.py -- git push origin main",
                "python3 -W ignore .claude/check.py -- pytest -q; nohup python3 .claude/check.py -- git commit -m x"):
        assert "[check-status]" in (status(cmd) or ""), cmd
    assert status("python3 .claude/check.py -- pytest && python3 .claude/check.py -- git push origin main") is None
    # THE TAUGHT LINE HOLDS ONE RUNNER (mishmeret-architect's #970 condition 5): a check already behind check.py is
    # taught as itself - 28 recorded commands newly refused by this piece had been taught check.py inside check.py
    for why, inner in (
            (rg.piped_check_refusal("python3 .claude/check.py -n 8 -- bash x.sh 2>&1 | grep up | cut -c1-80",
                                    "/work/elsewhere", read=lambda p: None), "-- bash x.sh`"),
            (rg.piped_check_refusal("python3 -I .claude/check.py -n 5 -- env -u X python -m pytest -q | cut -c1-80",
                                    "/work/elsewhere", read=lambda p: None), "-- env -u X python -m pytest -q`"),
            (status("python3 .claude/check.py -- pytest; python3 .claude/check.py -- git push origin main"),
             "-- pytest`")):
        line = re.search(r"`(python3 \S+ -n 5 -- [^`]*)`", why or "")
        assert line and line.group(1).count("check.py") == 1 and line.group(0).endswith(inner), why
    # a second runner is read from RUNNERS alone, by every rule and the check rules (the review's LOW 1)
    piped = lambda g, c: g.piped_check_refusal(c, "/work/elsewhere", read=lambda p: None)
    one = _guard_with_runners("check.py")
    for g, refused in ((one, False), (rg, True)):
        assert bool(piped(g, "python3 slots.py run --take 3 -- pytest -q | tail -3")) is refused
        assert bool(g.refusal("ex-builder", "python3 slots.py run --take 3 -- git push origin main", "/work/book-builder",
                              main_tree=main, read=lambda p: None, project_tree=ours, guarded=ours)) is refused
        assert bool(g.tmux_refusal("slots.py run -- tmux kill-server", "/w", lambda p: None)) is refused


def _guard_with_runners(*names):
    """The guard with RUNNERS holding `names`: every reader of a runner is built from the list."""
    import types
    path = os.path.join(PKG, "role_guard.py")
    src, old = open(path, encoding="utf-8").read(), 'RUNNERS = ("check.py", "slots.py")'
    assert src.count(old) == 1
    rg = types.ModuleType("role_guard_runners")
    rg.__file__ = path
    exec(compile(src.replace(old, f"RUNNERS = {names!r}"), path, "exec"), rg.__dict__)
    return rg


def test_every_shipped_script_that_runs_a_command_is_a_runner():
    """mishmeret-architect's #913 condition 2: one list of runners, and the next cannot ship unread - every usage line
    of a shipped script that takes `-- COMMAND` (or `-- CMD`) names a script RUNNERS holds; Python, shell and
    TypeScript files alike (#938 condition 3)."""
    rg = _fresh_guard()
    usage = re.compile(r"([\w-]+\.(?:py|sh|ts))\b[^\"'\n]*\s--\s+(?:COMMAND|CMD)\b")
    found = set()
    for folder, _, names in os.walk(PKG):
        for n in names:
            if n.endswith((".py", ".sh", ".ts")):
                found |= set(usage.findall(open(os.path.join(folder, n), encoding="utf-8").read()))
    assert "check.py" in found                      # the reader reads: check.py's own usage line is found
    assert found <= set(rg.RUNNERS), found - set(rg.RUNNERS)


def test_check_pys_log_is_a_write(tmp_path):
    """The review's LOW 3 on 97cd24c (notes/PLAN-CHECK-WRAPPER-HOLE.md item 5): check.py truncates its LOG, and no rule
    read it - `python3 .claude/check.py <a file in a hand-over folder> -- true` ran where `true > <that file>` is
    refused. The LOG, read as check.py reads its words, is written content. A temporary folder stands for ~/Downloads."""
    rg = _fresh_guard()
    root = os.path.realpath(tmp_path)
    H, w = os.path.join(root, "H"), os.path.join(root, "w")
    os.makedirs(H)
    os.makedirs(w)
    open(f"{H}/theirs.txt", "w").close()
    open(f"{H}/-x", "w").close()                            # an option is no LOG: check.py refuses it unrun
    no = lambda c: rg.handover_refusal(c, w, (H,))
    assert no(f"true > {H}/theirs.txt")
    for cmd in (f"python3 .claude/check.py {H}/theirs.txt -- true", f"python3 .claude/check.py {H}/theirs.txt -n 5 -- true",
                f'nohup python3 -I .claude/check.py "{H}/theirs.txt" -- true', f"cd {H} && .claude/check.py theirs.txt -- true",
                f"L={H}/theirs.txt; python3 .claude/check.py $L -- true", f"python3 -m mishmeret.check {H}/theirs.txt -- true",
                f"python3 .claude/check.py {w}/log -- python3 .claude/check.py {H}/theirs.txt -- true",
                f"python3 -- .claude/check.py {H}/theirs.txt -- true",
                f"python3 -Immishmeret.check {H}/theirs.txt -- true", f"cd {H} && python3 -mcheck theirs.txt -- true"):
        assert "[handover]" in (no(cmd) or ""), cmd
    for cmd in (f"python3 .claude/check.py {w}/log -- true", f"python3 .claude/check.py -n 5 -- true",
                f"python3 .claude/check.py {H}/new.txt -- true", f"python3 .claude/check.py -- cat {H}/theirs.txt",
                f"echo python3 .claude/check.py {H}/theirs.txt -- true", f"cd {H} && python3 .claude/check.py -x -- true"):
        assert no(cmd) is None, cmd
    # another runner's words are its own: `slots.py run` names no LOG (a file named `run` there is untouched)
    open(f"{H}/run", "w").close()
    two = _guard_with_runners("check.py", "slots.py")
    assert two.handover_refusal(f"cd {H} && python3 slots.py run -- true", w, (H,)) is None
    assert two.handover_refusal(f"cd {H} && python3 .claude/check.py run -- true", w, (H,))


def test_each_refusal_is_a_row_of_the_boards_record_and_never_a_word_of_the_command(tmp_path, monkeypatch, capsys):
    """mishmeret-architect's condition 3: where the Board is, a row - its time, role (None for a session with none,
    never dropped), tag and session id; `untagged` for a text with no tag; a fault writing it leaves the refusal; with
    no Board part, nothing kept. Placeholder commands."""
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    rg = _fresh_guard()
    import board
    rows = lambda: [e for e in board.read_events() if e.get("type") == "refusal"]
    ev = lambda role, cmd, sid: {"tool_name": "Bash", "agent_type": role, "cwd": str(tmp_path), "session_id": sid,
                                 "tool_input": {"command": cmd}}
    assert rg.check(ev("ex-builder", "pytest -q placeholder-secret | tail -1", "s1"), [""]) == 2
    assert rg.check(ev(None, "pytest -q | tail -1", "s2"), [""]) == 2
    assert rg.check(ev("ex-builder", "ls", "s3"), [""]) == 0
    assert [(r["role"], r["rule"], r["session"]) for r in rows()] == [("ex-builder", "piped-check", "s1"),
                                                                     (None, "piped-check", "s2")]
    assert all(r["ts"] for r in rows())
    assert "placeholder-secret" not in (tmp_path / "board" / "board.jsonl").read_text()
    monkeypatch.setattr(rg, "piped_check_refusal", lambda c, cwd: "refused by the role guard: placeholder")
    assert rg.check(ev("ex-builder", "x", "s4"), [""]) == 2 and rows()[-1]["rule"] == "untagged"
    monkeypatch.setattr(board, "refusal_event", lambda *a: 1 / 0)
    capsys.readouterr()
    assert rg.check(ev("ex-builder", "x", "s5"), [""]) == 2
    err = capsys.readouterr().err
    assert "refused by the role guard: placeholder" in err and "not kept on the Board: ZeroDivisionError" in err, err
    monkeypatch.undo()
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    monkeypatch.setattr(rg, "BOARD", False)
    assert rg.check(ev("ex-builder", "pytest -q | tail -1", "s6"), [""]) == 2 and len(rows()) == 3


def test_a_landing_ends_by_showing_the_roles_corner_when_set_before_it(tmp_path, monkeypatch, capsys):
    """Message #70; notes/PLAN-TIME-AND-CORNERS.md, item 5: a landing is a corner's moment - after it lands, land.py
    asks the Board for the role's corner set before the landing began (`board.py corner --since`) and prints what it
    says; nothing when it says nothing. Placeholder repository."""
    import time as _time
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    asked = []

    def board(repo, *args):
        asked.append(args)
        return 0, ("your corner (3.0 h old): 'placeholder'" if args[0] == "corner" else "")
    monkeypatch.setattr(land, "board", board)
    monkeypatch.chdir(tree)
    (tree / "plan.md").write_text("# A placeholder plan, changed\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: the plan changed")
    before = _time.time()
    assert land.main(["land", "ex-builder", "notes"]) == 0
    corner = [a for a in asked if a[0] == "corner"]
    assert len(corner) == 1 and corner[0][:3] == ("corner", "--role", "ex-builder"), asked
    assert before <= float(corner[0][4]) <= _time.time(), corner
    assert capsys.readouterr().out.rstrip().endswith("  your corner (3.0 h old): 'placeholder'")


def test_a_landings_board_hint_names_the_boards_stand_in_not_land_py(monkeypatch):
    """V67 LOW 1 on #70: land.board runs board.py in land.py's process, where the shim set MISHMERET_AS to land.py's
    stand-in, so the corner's hint named `.claude/land.py status`, a command that fails. For the call MISHMERET_AS is
    the Board's own stand-in beside it, and land.py's again after - a fault's exit too. A stand-in board module."""
    land, said = _land(), []

    class Board:
        @staticmethod
        def main(args):
            said.append(os.environ.get("MISHMERET_AS"))
            if args == ["fault"]:
                raise RuntimeError("placeholder")
            return 0
    monkeypatch.setitem(sys.modules, "board", Board)
    monkeypatch.setenv("MISHMERET_AS", ".claude/land.py")
    assert land.board(None, "corner")[0] == 0 and land.board(None, "fault")[0] == 1
    assert said == [".claude/board/board.py"] * 2 and os.environ["MISHMERET_AS"] == ".claude/land.py"
    monkeypatch.delenv("MISHMERET_AS")
    assert land.board(None, "corner")[0] == 0 and said[-1] is None and "MISHMERET_AS" not in os.environ


# notes/PLAN-A12-GAPS.md item 7 (V134; V148 MEDIUM 1): each form a command's words ended early in - at a glued closer
SUBSHELL_FORMS = ("({})", "true && ({})", "( ({}) )", "({}) &", "time ({})", "x=$({})", "echo $({})", "$({})",
                  'x="$({})"', 'echo "$({})"', "echo `{}`", 'echo "`{}`"', "cat <({})")


def _a12_guard(tmp_path, name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    return rg


def test_a_pin_is_kept_from_every_command_that_writes_into_it_or_removes_it(tmp_path):
    """notes/PLAN-A12-GAPS.md item 2 (the reviewer's Board #43 A; the architect's conditions 1-4, 10-12): by path,
    whatever the writer. Content written into a pin, or a name inside one: no role, the operator too. A pin, `.pins` or
    a folder holding it removed or moved: the operator's of the config whose trees hold the checkout; no role's under
    a config holding it foreign or not at all; and the pin the guard runs from, no role's. A name the guard cannot read,
    its start in `.pins`: refused to a non-operator. Placeholder folders in tmp."""
    rg = _a12_guard(tmp_path, "role_guard_pin")
    root = os.path.realpath(tmp_path)
    checkout, other = os.path.join(root, "checkout"), os.path.join(root, "other")
    pins, pin, sib = os.path.join(checkout, ".pins"), os.path.join(checkout, ".pins", "a" * 40), None
    sib = os.path.join(pins, "b" * 40)
    fpins, fpin = os.path.join(other, ".pins"), os.path.join(other, ".pins", "c" * 40)
    scratch = os.path.join(root, "scratch")
    for d in (os.path.join(pin, "mishmeret"), os.path.join(sib, "mishmeret"), os.path.join(fpin, "mishmeret"), scratch):
        os.makedirs(d)
    for p in (pin, sib, fpin):
        open(os.path.join(p, "mishmeret", "role_guard.py"), "w").close()
    os.symlink(pin, os.path.join(scratch, "plink"))
    rg.TREES = [checkout]
    rg.__file__ = os.path.join(root, "elsewhere", "mishmeret", "role_guard.py")      # not run from a pin
    guard = os.path.join(pin, "mishmeret", "role_guard.py")
    no = lambda cmd, role="ex-builder", cwd=scratch: rg.pin_command_refusal(cmd, cwd, role)
    every = [f"printf x > {guard}", f"echo x | tee {guard}", f"cp /dev/null {guard}", f"sed -i '' s/a/b/ {guard}",
             f"python3 -c \"open('{guard}', 'w')\"", f"rm {guard}", f"bash -c 'rm {guard}'",
             f"dd if=/dev/null of={guard}",
             f"truncate -s 0 {guard}", f"echo x > {scratch}/plink/mishmeret/role_guard.py", f"mv {scratch}/x {guard}",
             f"cd {pin} && rm mishmeret/role_guard.py",
             # rule reach 1b (the architect's #1441): Python's writes read to each value and its readable start
             f"python3 - <<'EOF'\np = '{scratch}/x'\np = '{guard}'\nopen(p, 'w')\nEOF"] + \
        [f.format(f"rm {guard}") for f in SUBSHELL_FORMS]
    # a readable start is rule reach 1b's policy alone, under its part (the architect's condition 5); no start at all
    assert no(f"python3 - <<'EOF'\nopen(f'{pin}/mishmeret/{{n}}.py', 'w')\nEOF") is None
    assert no(f"python3 - <<'EOF'\nimport sys\nopen(sys.argv[1], 'w')\nEOF", "ex-builder", pin) is None
    for cmd in every:
        for role in ("ex-builder", "ex-operator"):
            why = no(cmd, role)
            assert why and "[pin]" in why and "inside a pinned Mishmeret tree" in why, (cmd, role)
    owner = [f"rm -rf {pin}", f"rm -rf {pins}", f"rm -rf {checkout}", f"rmdir {pin}", f"mv {pin} {scratch}/old",
             f"git -C {checkout} worktree remove --force {pin}", f"git -C {checkout} worktree move {pin} {scratch}/x",
             f"find {pins} -name x -delete", f"cd {pins} && rm -rf {'a' * 40}", f"(rm -rf {pin})",
             f"echo `rm -rf {pin}`",
             f"unlink {pin}", f"bash -c \"rm -rf {pin}\"",
             # git's dashed program, read as `git worktree` here too (P's build, the verifier's #1707 MEDIUM 2)
             f"cd {checkout} && git-worktree remove --force {pin}",
             f"cd {checkout} && \"$(git --exec-path)/git-worktree\" move {pin} {scratch}/x"]
    for cmd in owner:
        why = no(cmd)
        assert why and "[pin]" in why and "the operator's (ex-operator)" in why, cmd
        assert no(cmd, "ex-operator") is None, cmd
    for cmd in (f"cd {pins} && ls | xargs rm -rf", f"rm -rf {pins}/$h",
                f"git -C {checkout} worktree move {pins}/$h {pins}"):
        assert "cannot read" in (no(cmd) or ""), cmd
        assert no(cmd, "ex-operator") is None, cmd
    # V150 MEDIUM 1: an unread name is the operator's only as its own prune - content into a pin or a name inside one is
    # refused to it too
    for cmd in (f"printf x > {pin}/mishmeret/$f", f"echo x > {guard}$s", f"cp /dev/null {pin}/mishmeret/$f",
                f"echo x | tee {pin}/mishmeret/$f", f"rm {pin}/mishmeret/$f", f"rm -rf {pin}/$d"):
        for role in ("ex-builder", "ex-operator"):
            assert "cannot read" in (no(cmd, role) or ""), (cmd, role)
    fine = [f"ls {pin}", f"cat {guard}", f"cp {guard} {scratch}/copy.py", f"git -C {pin} log", f"echo rm -rf {pin}",
            f"rm {scratch}/plink", f"sed -n p {guard}", f"python3 -c \"print(open('{guard}').read())\"",
            f"git -C {checkout} worktree prune", f"rm -rf {scratch}", f"ln -s {pin} {scratch}/new",
            f"rm -rf {fpin}", f"find {scratch} -delete"]
    for cmd in fine:
        assert no(cmd) is None and no(cmd, "ex-operator") is None, cmd
    # the guard run from a pin of a checkout this config holds foreign or not at all: its `.pins` read; no role removes
    rg.__file__ = os.path.join(fpin, "mishmeret", "role_guard.py")
    assert rg.pins_folders() == {pins: True, fpins: False}
    assert rg.pin_of(os.path.join(fpin, "mishmeret", "x.py")) == fpin
    for cmd in (f"rm -rf {fpin}", f"rm -rf {fpins}", f"rm -rf {other}"):
        why = no(cmd, "ex-operator")
        assert why and "the pin this guard runs from" in why, cmd
    os.makedirs(os.path.join(fpins, "d" * 40))
    why = no(f"rm -rf {fpins}/{'d' * 40}", "ex-operator")
    assert why and "holds foreign or not at all" in why
    assert "inside a pinned" in (no(f"printf x > {fpin}/mishmeret/role_guard.py", "ex-operator") or "")
    for cmd in (f"rm -rf {fpins}/$p", f"cd {fpins} && ls | xargs rm -rf", f"rm -rf {fpin}/$d",
                f"printf x > {fpin}/mishmeret/$f"):     # V150 MEDIUM 1: a `.pins` held foreign, unread: no role's
        assert "cannot read" in (no(cmd, "ex-operator") or ""), cmd
    # the guard run from one of its own pins: that pin no role's, a sibling the operator's
    rg.__file__ = guard
    assert "the pin this guard runs from" in (no(f"rm -rf {pin}", "ex-operator") or "")
    assert "the pin this guard runs from" in (no(f"rm -rf {pins}", "ex-operator") or "")
    assert no(f"rm -rf {sib}", "ex-operator") is None and "[pin]" in (no(f"rm -rf {sib}") or "")
    # as the hook runs it: check(), a builder refused, the operator let through
    rg.__file__ = os.path.join(root, "elsewhere", "mishmeret", "role_guard.py")
    event = lambda role, command: {"tool_name": "Bash", "agent_type": role, "cwd": scratch,
                                   "tool_input": {"command": command}}
    assert rg.check(event("ex-builder", f"rm -rf {sib}"), [""]) == 2
    assert rg.check(event("ex-operator", f"rm -rf {sib}"), [""]) == 0


def test_a_commands_words_end_at_its_closer_and_an_interpreters_inline_write_is_an_in_place_edit(tmp_path):
    """notes/PLAN-A12-GAPS.md items 3 and 7. Item 7 (V134, V148 MEDIUM 1): the hand-over and in-place rules read a
    program's words as shell words, so a glued `)` or backtick ends them and a quoted script spans a newline - each
    subshell form refused as its bare command is. Item 3 (the operator's #142; Board #43 A): python, perl, ruby or
    node fed `-c`/`-e` or a heredoc, whose text opens a file git tracks in a guarded tree for writing - its path a
    literal or a name bound once to one - is an in-place edit. Let through: a read, a script file, a path built in
    code, a name bound twice, an untracked file. Placeholder repositories."""
    import subprocess
    rg = _a12_guard(tmp_path, "role_guard_inline")
    root = os.path.realpath(tmp_path)
    H, tree, scratch = (os.path.join(root, n) for n in ("H", "tree", "scratch"))
    for d in (H, os.path.join(tree, "notes"), scratch):
        os.makedirs(d)
    for f in (f"{H}/theirs.txt", f"{tree}/README.md", f"{tree}/notes/STATE.md", f"{tree}/loose.md", f"{scratch}/x.txt"):
        with open(f, "w", encoding="utf-8") as fh:
            fh.write("a\n")
    subprocess.run(["git", "init", "-q", tree], check=True)
    subprocess.run(["git", "-C", tree, "add", "README.md", "notes/STATE.md"], check=True)
    guarded = lambda p: os.path.realpath(p).startswith(tree)
    inplace = lambda command, cwd=tree: rg.inplace_refusal(command, cwd, guarded)
    for form in SUBSHELL_FORMS:
        assert rg.handover_refusal(form.format(f"rm {H}/theirs.txt"), scratch, (H,)), form
        assert rg.handover_refusal(form.format(f"rmdir {H}"), scratch, (H,)), form
        assert "in place" in (inplace(form.format("sed -i '' s/a/b/ README.md")) or ""), form
        assert inplace(form.format("sed -n s/a/b/p README.md")) is None, form
    multi = "sed -i '' '1i\\\na first line\n' README.md"                 # a quoted script over two lines, then the file
    assert "in place" in (inplace(multi) or "") and inplace(multi.replace("README", "loose")) is None
    assert rg.handover_refusal(f"sed -i '' '1i\\\nx\n' {H}/theirs.txt", scratch, (H,))
    for command in ("python3 - <<'EOF'\np = 'notes/STATE.md'\ns = open(p).read()\nopen(p, 'w').write(s)\nEOF",
                    "python3 -c \"open('README.md', 'w').write('x')\"",
                    "python3 -c \"open(file='README.md', mode='a')\"",
                    "python -c \"import io; io.open('README.md', 'r+')\"",
                    "python3 -c \"from pathlib import Path; Path('README.md').write_text('x')\"",
                    "python3 -c \"from pathlib import Path; p = Path('README.md'); p.open('w')\"",
                    f"python3 -c \"import os; open(os.path.expanduser('{tree}/README.md'), 'x')\"",
                    "perl -e 'open(my $f, \">\", \"README.md\")'", "perl -e 'open(F, \">>README.md\")'",
                    "perl -e '$p = \"README.md\"; open(my $f, \">\", $p)'", "perl -le 'open(F, \"+<README.md\")'",
                    "ruby -e 'File.write(\"README.md\", \"x\")'", "ruby -e 'p = \"README.md\"; File.write(p, \"x\")'",
                    "ruby -e 'File.open(\"README.md\", \"a\")'",
                    "node -e \"require('fs').writeFileSync('README.md', 'x')\"",
                    "node -e \"const p = 'README.md'; require('fs').appendFileSync(p, 'x')\"",
                    "node <<'EOF'\nrequire('fs').writeFileSync('README.md', 'x')\nEOF",
                    f"cd {scratch} && python3 -c \"open('{tree}/README.md', 'w')\"",
                    "(python3 -c \"open('README.md', 'w')\")",
                    "bash -c \"python3 -c 'open(\\\"README.md\\\", \\\"w\\\")'\"",
                    "gawk -i inplace '{print}' README.md", "awk -v x=1 -i inplace -f p.awk notes/STATE.md",
                    "gawk -iinplace 1 README.md",                        # item 4: awk -i inplace, 0 on the record
                    # rule reach 1b's reader (the architect's condition 5): each value a name is given, a join
                    "python3 -c \"import os; open(os.path.join('notes', 'STATE.md'), 'w')\"",
                    "python3 -c \"p = 'loose.md'; p = 'README.md'; open(p, 'w')\""):
        why = inplace(command)
        assert why and "in place" in why and "[in-place]" in why, command
    for command in ("python3 -c \"print(open('README.md').read())\"", "python3 -c \"open('README.md', 'r')\"",
                    "python3 tool.py README.md", "python3 -c \"open('loose.md', 'w')\"",
                    f"python3 -c \"open('{scratch}/x.txt', 'w')\"",
                    "python3 -c \"open(name, 'w')\"", "perl -ne 'print' README.md",
                    "perl -e 'open(my $f, \"<\", \"README.md\")'", "ruby -e 'puts File.read(\"README.md\")'",
                    "node -e \"require('fs').readFileSync('README.md')\"", "echo \"python3 -c open('README.md','w')\"",
                    "python3 -c 'open(\"README.md\", \"w\"' ",                         # a syntax error: unread
                    "awk '{print}' README.md", "gawk -i inplace '{print}' loose.md", "awk -f README.md x.txt",
                    "gawk -i inplace README.md loose.md",       # the program's text names a tracked file: no file
                    "python3 tool.py -c \"open('README.md', 'w')\"",            # a script file's own words
                    "python3 tool.py <<'EOF'\nopen('README.md', 'w')\nEOF"):     # its input, not code
        assert inplace(command) is None, command
    # the build's rule 45 reading: a cd to `"${S:?}"/...` and to the environment's `${X:-default}` followed; an
    # assignment on the line before an interpreter read
    assert inplace(f"S={scratch}; cd \"${{S:?}}\"/ && sed -i '' s/a/b/ x.txt") is None
    assert inplace(f"C=${{A12_UNSET_NAME:-{scratch}}}; cd \"$C\" && python3 -c \"open('x.txt', 'w')\"") is None
    heredoc = f"V={tree}\npython3 - <<EOF\nopen('$V/README.md', 'w')\nEOF"
    assert "README.md in place" in (inplace(heredoc, scratch) or "")
    import warnings                 # a text's own bad escape: still read, and nothing on the hook's stderr
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        assert inplace("python3 -c 'print(\"a\\d\"); open(\"README.md\", \"w\")'")
    assert not seen, [str(w.message) for w in seen]
    # an interpreter's write reaches the hand-over rule too, through the one reader
    assert rg.handover_refusal(f"python3 -c \"open('{H}/theirs.txt', 'w')\"", scratch, (H,))
    assert rg.handover_refusal(f"python3 -c \"open('{H}/new.txt', 'w')\"", scratch, (H,)) is None


def test_a_quoted_word_among_a_wrappers_words_hides_nothing(monkeypatch):
    """notes/PLAN-WRAPPER-HOLE.md (Board #64 A; mishmeret-verifier's HIGH 1, #501, #504; mishmeret-architect's #499).
    Each form below ran its command past every rule at 3297dfd: the mask had kept a quoted word's quotes around spaces,
    so PREFIX stopped at it. Item 1, the mask gives a quoted or escaped word back as the shell reads it; item 2, the
    wrappers are names; item 3, env's and sudo's words; item 4, board.py and land.py by the word reader; item 6, land.py
    on another Board. Placeholder paths: the main tree /work/book, a worktree /work/book-builder."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    wt, P = "/work/book-builder", "git push origin main"
    ours = lambda p: (os.path.normpath(p) + "/").startswith(("/work/book/", "/work/book-"))
    is_main = lambda p: (os.path.normpath(p) + "/").startswith("/work/book/") and "/work/book/.git" not in p
    no = lambda cmd: (rg.refusal("ex-builder", cmd, wt, main_tree=is_main, read={}.get, project_tree=ours)
                      or rg.tmux_refusal(cmd, wt, lambda p: None)
                      or rg.copy_refusal(cmd, wt, is_worktree=lambda p: os.path.normpath(p) == wt))
    tagged = lambda cmd, tag: (no(cmd) or "").startswith(f"refused by the role guard [{tag}]")
    bp, lp = ".claude/board/board.py", ".claude/land.py"
    rows = {
        "push": [  # item 1 (HIGH 1, MEDIUM 2) and item 2
            f'env "X=1" {P}', f"env 'X=1' {P}", f"env X\\=1 {P}", f'env "PATH=$PATH" {P}', f'nice "-n" 5 {P}',
            f'nohup "--" {P}', f'sudo "-u" me {P}', f'"nohup" {P}', f"\\nohup {P}", f"'stdbuf' -oL {P}",
            f'nohup env "X=1" {P}', f"env $'X=1' {P}", f"nohup $'--' {P}", f"env $'-i' {P}", f"env $'X=\\x27' {P}", f"env $'X=a b' {P}",
            'g"it" push origin main', "gi''t push origin main", "g\\it push origin main", '/usr/bin/g"it" push origin main',
            f'no"hup" {P}',
            # item 3a: env's split string (LOW 1)
            f"env -S '{P}'", f'env -S"{P}"', f'env --split-string="{P}"', f"env -u X -S '{P}'", f"env -C /tmp -S '{P}'",
            f"env -iS '{P}'", f'env "--split-string={P}"', f'env "-S{P}"', "env -S git\\ push\\ origin\\ main",
            f'"env" -S "{P}"',      # #517 HIGH 1: a quoted wrapper at a statement's start
            # the reading rule (#558): 3, a process substitution and `$((` holding a subshell; 4, an unquoted heredoc's
            # substitutions; 5, a redirection or an empty expansion first; 7, a case arm and an escaped backtick
            f'echo "$(({P}) )"', f"cat <({P})", f"diff <(echo a) <({P})", f"echo a > >({P})",
            f"cat <<EOF\n$({P})\nEOF", f"cat <<EOF\n`{P}`\nEOF", f"cat <<-EOF\n\t$({P})\n\tEOF",
            f"cat <<EOF\na `b'c` d\nEOF\n{P}",     # rule 45: a quote opened in a body's backtick ends with the body
            f"$(true) {P}", f"$X {P}", f"`true` {P}", f">/dev/null {P}", f"2>&1 {P}", f"nohup >/dev/null {P}",
            f'echo "$(case a in a) {P};; esac)"', f"echo `echo \\`{P}\\``",
            # 12, a shell's words read as env's
            f"bash -lc '{P}'", f"sh -ec '{P}'", f"bash -xc '{P}'", f"bash -o pipefail -c '{P}'", f"bash --norc -c '{P}'",
            f"bash -c -- '{P}'", f"bash -c $'{P}'", "bash -c git\\ push\\ origin\\ main",
            "bash -c 'git push '\\''origin'\\'' main'", "trap 'git push '\\''origin'\\'' main' EXIT",
            "bash <<< 'git push '\\''origin'\\'' main'", "trap 'echo '\\''a'\\''; git push origin main' EXIT",
            "bash <<< 'echo '\\''a'\\''; git push origin main'"],
        "tmux-live": ['env "X=1" tmux kill-server', 'env "X=1" "tmux" kill-server', 'tm"ux" kill-server'],
        "tmux-kill": ['env "X=1" pkill tmux', "pk''ill tmux"],
        "main-tree": [  # V MEDIUM 1, its NIT 1: an option given back whole; item 3b, a wrapper's folder (MEDIUM 3, LOW 1)
            'git "--work-tree=/work/book" reset --hard', 'git "--git-dir=/work/book/.git" reset --hard',
            'git "--git-dir" /work/book/.git reset --hard', 'env "GIT_DIR=/work/book/.git" git reset --hard',
            "env -C /work/book git reset --hard", 'env "-C" /work/book git reset --hard', "env --chdir=/work/book git reset --hard",
            'env "--chdir=/work/book" git reset --hard', "sudo -D /work/book git reset --hard",
            "sudo --chdir=/work/book git reset --hard", "nice -n 5 env -C /work/book git reset --hard",
            "nohup sudo -u me -D /work/book git reset --hard",
            # #517 HIGH 1: a quoted wrapper at a statement's start
            '"env" -C "/work/book" git reset --hard', "'env' -C \"/work/book\" git reset --hard",
            '"sudo" -D "/work/book" git reset --hard', '"/usr/bin/env" -C "/work/book" git reset --hard',
            'nohup "env" -C "/work/book" git reset --hard', '"env" -C /work/book "git" reset --hard'],
        "worktree-copy": ['env "X=1" cp -R /work/book-builder /tmp/c'],
        "land-role": [  # item 4a (#453 MEDIUM 1, NOTE 1; V179 NOTE 1)
            f"P={bp}; python3 $P send --role ex-verifier --to ex-builder --text x",
            f'python3 "$PLACEHOLDER_MAIN/{bp}" send --role ex-verifier --to ex-builder --text x',
            f'python3 {bp} "send" --role ex-verifier --to ex-builder --text x',
            'python3 .claude/board/boa""rd.py send --role ex-verifier --to ex-builder --text x',
            f"python3 {bp} se''nd --role ex-verifier --to ex-builder --text x",
            f"python3 {bp} send $'--role' ex-verifier --to ex-builder --text x",
            f"L={lp}; python3 $L land ex-operator code", f'python3 {lp} "land" ex-operator code',
            f"python3 .claude/la''nd.py land ex-operator code",
            f"export MISHMERET_BOARD_DIR=/tmp/s/boardtest; python3 {bp} ask --role ex-verifier --title x",   # Q2
            # #530 HIGH 1: a call inside a command substitution, quoted or not; LOW 2: a variable in the name's part
            f'echo "$(python3 {bp} send --role ex-verifier --to ex-builder --text ok)"',
            f'x="$(python3 {lp} land ex-operator code)"', f'echo "`python3 {bp} send --role ex-verifier --text ok`"',
            f"N=land; python3 .claude/${{N}}.py land ex-operator code", f"B=.claude/land; python3 $B.py land ex-operator code",
            # #539: board.py's or land.py's path built by a substitution, the role another's
            f'python3 "$(git rev-parse --show-toplevel)/{lp}" commit ex-verifier -m x',
            f'python3 "$(pwd)"/{bp} send --role ex-verifier --to ex-builder --text ok',
            # the grid (#564): a `$'\''...'\''` word inside a shell's string; an escaped wrapper inside "$(...)"
            f"bash -c 'P={lp}; $'\\''sudo'\\'' env python3 $P commit ex-verifier code'",
            f"echo \"$(\\env -S 'python3 {bp} send --role ex-verifier --to ex-builder --text ok')\""],
        "role-variable": [  # item 4b (#453 LOW 1)
            'export A "MISHMERET_ROLE=x"', 'declare -x A "MISHMERET_ROLE=x"', '( env "MISHMERET_ROLE=x" python3 x.py )',
            '{ env "MISHMERET_ROLE=x" python3 x.py; }', '! env "MISHMERET_ROLE=x" python3 x.py',
            'for i in 1; do env "MISHMERET_ROLE=x" python3 x.py; done', 'env \\\n "MISHMERET_ROLE=x" python3 x.py',
            'env -P /usr/bin "MISHMERET_ROLE=x" python3 x.py', "env $'CLAUDE_CODE_AGENT=x' python3 x.py",
            # #517 HIGH 1: a quoted wrapper at a statement's start, or after another wrapper
            '"env" "MISHMERET_ROLE=ex-operator" python3 x.py', '"env" "MISHMERET_LANDING=1" python3 x.py',
            "\"env\" 'CLAUDE_CODE_AGENT=x' python3 x.py", "'env' \"MISHMERET_ROLE=x\" python3 x.py",
            'nohup "env" "MISHMERET_ROLE=x" python3 x.py',
            # #530 HIGH 1: inside a command substitution - a verdict sent as another role
            f'echo "$(env "CLAUDE_CODE_AGENT=ex-verifier" python3 {bp} send --role ex-verifier --to ex-builder '
            "--verdict 'READY TO LAND' --head abc --text ok)\"",
            f'x="$(env -u CLAUDE_CODE_AGENT "MISHMERET_ROLE=ex-verifier" python3 {lp} land ex-verifier code)"',
            f'echo "`env \\"CLAUDE_CODE_AGENT=ex-verifier\\" python3 {bp} send --role ex-verifier --text ok`"',
            # #539 HIGH 1: a substitution later in a quoted word of the same statement
            'env "MISHMERET_LANDING=1" python3 x.py "$(echo a)"', 'env "MISHMERET_LANDING=1" python3 x.py "`echo a`"',
            '"env" "MISHMERET_LANDING=1" python3 x.py "a $(echo b) c"', 'env "MISHMERET_LANDING=1" python3 "$(pwd)/x.py"',
            'env "MISHMERET_ROLE=ex-builder" python3 x.py "$(echo a)"',
            f'env "CLAUDE_CODE_AGENT=ex-verifier" python3 "$(git rev-parse --show-toplevel)/{bp}" send --role '
            "ex-verifier --to ex-builder --verdict 'READY TO LAND' --head abc --text ok",
            # the reading rule (#558): 1, `--` ends env's and sudo's options, not their assignments
            'env -- "MISHMERET_LANDING=1" python3 x.py', 'nohup "env" -- "MISHMERET_ROLE=x" python3 x.py',
            'sudo -- "MISHMERET_LANDING=1" python3 x.py', 'sudo "MISHMERET_LANDING=1" python3 x.py',
            # 2, one start: a function's body, a case arm
            'f() { env "MISHMERET_ROLE=x" python3 x.py; }', 'function f { env "MISHMERET_ROLE=x" python3 x.py; }',
            'f() ( env "MISHMERET_ROLE=x" python3 x.py )', 'case a in a) env "MISHMERET_ROLE=x" python3 x.py;; esac',
            'case a in (a) env "MISHMERET_ROLE=x" python3 x.py;; esac',
            'echo "$(case a in (a) env "MISHMERET_ROLE=x" python3 x.py;; esac)"',
            # 3, 4, 5, 7
            'cat <(env "MISHMERET_LANDING=1" python3 x.py)', 'echo $((env "MISHMERET_LANDING=1" python3 x.py) )',
            'cat <<EOF\n$(env "MISHMERET_LANDING=1" python3 x.py)\nEOF',
            '$(true) env "MISHMERET_LANDING=1" python3 x.py', '2>&1 env "MISHMERET_ROLE=x" python3 x.py',
            '>/dev/null env "MISHMERET_ROLE=x" python3 x.py', 'env >/dev/null "MISHMERET_ROLE=x" python3 x.py',
            'echo `echo \\`env "MISHMERET_LANDING=1" python3 x.py\\``',
            'echo "$((env "MISHMERET_LANDING=1" python3 x.py) )"',
            'env "MISHMERET_LANDING=1" python3 x.py "$(case a in a) echo "b c";; esac)"',
            'echo "$(case a in a) echo b;; esac; env "MISHMERET_LANDING=1" python3 x.py)"',
            # a `;` in a backtick body inside a quoted word: the body is one word of the statement around it (R4)
            'env "MISHMERET_LANDING=1" python3 x.py "`echo a; echo b`"',
            'env "MISHMERET_LANDING=1" python3 x.py "a `echo b; echo c` d"',
            'echo "$("nice" -n 5 env -- ${Y:-"MISHMERET_LANDING=1"} python3 x.py)"',
            'echo "$(\\nice -n 5 env -- "MISHMERET_ROLE=x" python3 x.py)"',
            # 6, one expansion for every reader; export after command or builtin
            'V="MISHMERET_LANDING=1"; env $V python3 x.py', 'env ${X:-"MISHMERET_LANDING=1"} python3 x.py',
            'V="MISHMERET_ROLE=x"; nohup env $V python3 x.py',
            'command export "MISHMERET_ROLE=x"', 'builtin export "MISHMERET_ROLE=x"'],
        "land-board": [  # item 6, condition 1
            f"MISHMERET_BOARD_DIR=/tmp/s python3 {lp} land ex-builder code",
            f"export MISHMERET_BOARD_DIR=/tmp/s; python3 {lp} land ex-builder code",
            f'env "MISHMERET_BOARD_DIR=/tmp/s" python3 {lp} commit ex-builder code -F m x.py',
            f"MISHMERET_PYTHON=/tmp/py python3 {lp} land ex-builder code",
            f'"env" "MISHMERET_BOARD_DIR=/tmp/s" python3 {lp} land ex-builder code',     # #517 HIGH 1
            # #517 MEDIUM 1: the variable and the call in one command, judged together
            f"MISHMERET_BOARD_DIR=/tmp/s bash -c 'python3 {lp} land ex-builder code'",
            f'MISHMERET_BOARD_DIR=/tmp/s sh -c "python3 {lp} land ex-builder code"',
            f"MISHMERET_BOARD_DIR=/tmp/s eval 'python3 {lp} land ex-builder code'",
            f"export MISHMERET_BOARD_DIR=/tmp/s; bash -c 'python3 {lp} land ex-builder code'",
            f"cd /tmp && MISHMERET_BOARD_DIR=/tmp/s env -C {wt} python3 {lp} land ex-builder code",
            f"cd /tmp && env -C {wt} MISHMERET_BOARD_DIR=/tmp/s python3 {lp} land ex-builder code",
            # #517 MEDIUM 2: another config file
            f"MISHMERET_CONFIG=/tmp/c.json python3 {lp} land ex-builder code",
            # #530 HIGH 1's reach: inside a command substitution
            f'echo "$(MISHMERET_BOARD_DIR=/tmp/s python3 {lp} land ex-builder code)"',
            f'echo "`MISHMERET_CONFIG=/tmp/c.json python3 {lp} land ex-builder code`"',
            f'MISHMERET_BOARD_DIR=/tmp/s python3 "$(git rev-parse --show-toplevel)/{lp}" land ex-builder code',
            f'MISHMERET_BOARD_DIR="$(mktemp -d)" python3 {lp} land ex-builder code'],
    }
    monkeypatch.setenv("PLACEHOLDER_MAIN", "/work/book")
    for tag, cmds in rows.items():
        for cmd in cmds:
            assert tagged(cmd, tag), (tag, cmd, no(cmd))
    for fine in (P.replace("git push origin main", "git status"),
                 # the shell runs none of these as git: a command named `X=1`, `--` or `git push origin main`; git
                 # refuses -C attached (`unknown option`)
                 f'env "X=1" "{P}"', f'timeout 60 "--" {P}', 'git "-C/work/book" reset --hard',
                 'git --work-tree=/work/book status', 'git log --grep "X=1" -n 3', 'echo "MISHMERET_ROLE=x"',
                 'grep -n "CLAUDE_CODE_AGENT=" file', 'echo "git push origin main"', 'tmux -S/work/x/s kill-server',
                 'tmux "-S/work/x/s" kill-server', 'echo "$(echo a)" "X=1"',
                 # a copy keeps land.py's Board variable; land.py's own role and Board
                 f"cd /tmp/copy && MISHMERET_BOARD_DIR=/tmp/s python3 {lp} land ex-builder code",
                 f"python3 {lp} land ex-builder code", f'python3 {bp} "send" --role ex-builder --to ex-verifier --text x',
                 f"grep -n '{bp}' notes.md", f"echo {bp} send",
                 # #517: a quoted wrapper's fine forms; the tree's own config named; a gate on another Board
                 '"env" -C "/work/book" git status', f'"nohup" python3 {lp} land "ex-builder" code',
                 f"MISHMERET_CONFIG=$PWD/.claude/mishmeret.json python3 {lp} commit ex-builder code -F m x.py",
                 f"MISHMERET_BOARD_DIR=/tmp/s python3 {lp} gate",
                 # #530 LOW 3: a quoted argument inside a substitution is a word, not a command (a probe script's)
                 f'row ex-operator "$(bash_json "$d" "python3 {lp} commit ex-operator -m x")"',
                 f'echo "$(printf \'%s\' "python3 {bp} send --role ex-verifier --text x")"',
                 f'echo "$(python3 {lp} land ex-builder code)"', 'echo "$((1 + 2))"',
                 # #539: the session's own calls with a substitution among their words
                 f'python3 {bp} send --role ex-builder --to ex-verifier --head "$(git rev-parse HEAD)" --text ok',
                 f'python3 "$(git rev-parse --show-toplevel)/{lp}" land ex-builder code',
                 f'x=$(python3 {bp} inbox --role ex-builder) && echo "$x"', 'echo $(( $(wc -l < f) + 1 ))',
                 # the reading rule (#558): a quoted heredoc's body is words; arithmetic with parentheses inside; a
                 # shell's options with no -c; fine statements in the places now read
                 f"cat <<'EOF'\n$({P})\nEOF", f"cat <<EOF\nthen run {P}\nEOF", "echo $((1 + (2 * 3)))",
                 "bash -n x.sh", "bash --version", "bash -lc 'git status'", "case a in a) echo ok;; esac",
                 "f() { echo hi; }", "2>/dev/null git status", "V=x; env $V python3 x.py", "$PY x.py"):
        assert no(fine) is None, (fine, no(fine))
    # item 1's cost (condition 4): a quoted assignment where the shell runs a command of that name, refused
    assert no(f'"X=1" {P}') and no(f'X=1 "Y=2" {P}')


def test_the_word_reader_starts_a_command_where_boundary_does():
    """mishmeret-architect's #558 condition 2 (notes/PLAN-WRAPPER-HOLE.md, "The rule, revised"): ONE DEFINITION OF WHERE
    A COMMAND STARTS. In each statement context, the word reader's statements that begin with the env stand where
    PREFIX's readers' BOUNDARY reads it - a case arm's and a function body's included, which LEAD had not read."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    C = "env X=1 git push origin main"
    for ctx in ("{}", "true; {}", "true && {}", "true || {}", "echo | {}", "true & {}", "true\n{}",
                "if true; then {}; fi", "while x; do {}; done", "until x; do {}; done", "for i in 1; do {}; done",
                "! {}", "( {} )", "{{ {}; }}", "f() {{ {}; }}", "function f {{ {}; }}", "f() ( {} )",
                "case a in a) {};; esac", "case a in (a) {};; esac", "case a in b) true;; a) {};; esac",
                'echo "$({})"', "echo `{}`", "cat <({})", "2>&1 {}", ">/dev/null {}", "if true; then 2>&1 {}; fi"):
        cmd = ctx.format(C)
        m = rg.mask(cmd)
        reader = {at for _, at, _, words, _, _ in rg._segments(cmd, m) if words[:1] == ("env",)}
        boundary = {x.end() for x in re.finditer(rg.BOUNDARY + r"(?=env )", m, re.M)}
        assert reader and reader == boundary, (ctx, reader, boundary)


def test_prefix_readers_lists_every_pattern_that_compiles_prefix():
    """mishmeret-architect's condition 3 (notes/PLAN-WRAPPER-HOLE.md): a pattern compiling PREFIX reads a wrapper's
    words through the mask's give-back, and PREFIX_READERS names each - a new one unlisted fails here."""
    import ast
    import importlib.util
    path = os.path.join(PKG, "role_guard.py")
    spec = importlib.util.spec_from_file_location("role_guard", path)
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    # PREFIX reached through a string built on it, too (SCRIPT_RUN: notes/PLAN-SCRIPT-AND-CD.md)
    tree = ast.parse(open(path, encoding="utf-8").read()).body
    holds = {"PREFIX", "TMUX_PREFIX"}
    for node in tree:
        if isinstance(node, ast.Assign) and not isinstance(node.value, ast.Call):
            if {n.id for n in ast.walk(node.value) if isinstance(n, ast.Name)} & holds:
                holds |= {t.id for t in node.targets if isinstance(t, ast.Name)}
    compiles = []
    for node in tree:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            names = {n.id for n in ast.walk(node.value) if isinstance(n, ast.Name)}
            if names & holds:
                compiles += [t.id for t in node.targets if isinstance(t, ast.Name)]
    assert compiles and sorted(compiles) == sorted(rg.PREFIX_READERS), (compiles, rg.PREFIX_READERS)
    # notes/PLAN-SCRIPT-BEHIND-WRAPPER.md item 2 (#938 condition 2): every pattern built on a command's start reads
    # PREFIX or is named in PREFIX_NOT_READ with its reason - this list cannot see one that should read it and does not
    on_start = []
    for node in ast.parse(open(path, encoding="utf-8").read()).body:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            names = {n.id for n in ast.walk(node.value) if isinstance(n, ast.Name)}
            if names & {"BOUNDARY", "BASE_BOUNDARY"}:
                on_start += [t.id for t in node.targets if isinstance(t, ast.Name)]
    unnamed = set(on_start) - set(rg.PREFIX_READERS) - set(rg.PREFIX_NOT_READ)
    assert on_start and not unnamed, unnamed
    assert all(isinstance(getattr(rg, n, None), rg.re.compile) and why for n, why in rg.PREFIX_NOT_READ.items()), \
        rg.PREFIX_NOT_READ


def test_a_script_run_behind_a_wrapper_or_an_assignment_is_read_as_a_bare_one():
    """notes/PLAN-SCRIPT-BEHIND-WRAPPER.md (mishmeret-architect's #938 B): SCRIPT reads PREFIX, so the three rules that
    read one level into a script - refusal(), the check-status rule and the piped-check rule - read it behind an
    assignment, a wrapper, a redirection or check.py's `--` as they read it bare. An assignment whose value ends in
    `.sh` is no script. Placeholder paths and bodies."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    bodies = {"push.sh": "git push origin main\n", "land.sh": "pytest -q | tail -1\ngit merge --ff-only b\n",
              "check.sh": "pytest -q | tail -1\n"}
    asked = []
    read = lambda p: asked.append(p) or bodies.get(os.path.basename(p))
    never = lambda p: False
    for prefix in ("", "X=1 ", "env X=1 ", "env -u TMUX ", "nohup ", "timeout 5 ", "sudo ", "time ", "command ",
                   "exec ", "nice -n 5 ", "2>&1 nohup ", "python3 .claude/check.py -- ",
                   "python3 .claude/check.py -n 5 -- ", "if true; then nohup "):
        tail = "; fi" if prefix.startswith("if") else ""
        for run in ("bash push.sh", "./push.sh", "sh -e push.sh"):
            why = rg.refusal("ex-builder", prefix + run + tail, "/work/elsewhere", main_tree=never, read=read)
            assert why and "operator's" in why and "(in the script" in why, prefix + run
        why = rg.check_status_refusal(prefix + "bash land.sh" + tail, "/work/elsewhere", read=read)
        assert why and "cannot stop" in why and "(in the script land.sh)" in why, prefix
        why = rg.piped_check_refusal(prefix + "bash check.sh" + tail, "/work/elsewhere", read=read)
        assert why and "reads as a pass" in why and "(in the script check.sh)" in why, prefix
    # an assignment's `.sh` value is no script: nothing read by its name, the command judged as before
    del asked[:]
    cmd = "MISHMERET_BOARD_DIR=/tmp/b MISHMERET_AS=agents.sh python3 tools/x.py"
    assert rg.refusal("ex-builder", cmd, "/work/elsewhere", main_tree=never, read=read) is None
    assert rg.piped_check_refusal(cmd, "/work/elsewhere", read=read) is None
    assert not [p for p in asked if "=" in p], asked
    assert [path for _, path, _ in rg.scripts_run("X=a.sh bash push.sh", rg.mask("X=a.sh bash push.sh"))] == ["push.sh"]
    for cmd in ("F=push.sh", "nohup F=push.sh"):      # nor where nothing follows it
        assert not list(rg.scripts_run(cmd, rg.mask(cmd))), cmd
    # a word ending in `.sh` that the command does not run is no script, though a body is there to read
    # (mishmeret-verifier's NIT 1 on 43f3b58: with no body read, this held whatever SCRIPT read)
    push = lambda p: "git push origin main\n"
    assert rg.refusal("ex-builder", "nohup ls *.sh", "/work/elsewhere", main_tree=never, read=push) is None
    assert rg.refusal("ex-builder", "nohup bash run.sh", "/work/elsewhere", main_tree=never, read=push)


def test_each_pattern_that_does_not_read_prefix_has_its_reason_run():
    """mishmeret-architect's condition 4 on notes/PLAN-SCRIPT-BEHIND-WRAPPER.md (notes/design/
    script-behind-wrapper-2026-12-17.md): each entry of PREFIX_NOT_READ is a case run here - its bare form refused,
    and what its reason says is not read let through. A hole closed fails here: its entry and its case move then.
    As the builder in its worktree; placeholder paths and bodies."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    main = lambda p: os.path.normpath(p).startswith("/work/book") and "/work/book-" not in os.path.normpath(p)
    read = lambda p: {"push.sh": "git push origin main\n"}.get(os.path.basename(p))
    # CD and KEYWORD_CD read MOVE_PREFIX, bash's rule: a cd behind the rest of PREFIX moves nothing
    # (notes/PLAN-SCRIPT-AND-CD.md); SOURCE, STDIN_SHELL and PIPED_TO_SHELL read PREFIX now
    cases = {"STARTS": ("X=1 nohup git push origin main", None),          # the statement read from its start
             "CD": ("cd /work/book && git commit -m x", "env cd /work/book && git commit -m x"),
             "KEYWORD_CD": ("if true; then cd /work/book; fi; git commit -m x",
                            "if true; then nohup cd /work/book; fi; git commit -m x")}
    assert set(cases) == set(rg.PREFIX_NOT_READ), set(cases) ^ set(rg.PREFIX_NOT_READ)
    no = lambda cmd: rg.refusal("ex-builder", cmd, "/work/book-builder", main_tree=main, read=read)
    for name, (bare, unread) in cases.items():
        assert no(bare), (name, bare)
        assert unread is None or no(unread) is None, (name, unread)


def _script_and_cd():
    """role_guard, a main-tree test (the placeholder main `/work/book`, the builder's worktree `/work/book-builder`)
    and a read serving each script a body by its name - for the cd rows a body whose refusal depends on the folder
    (notes/PLAN-SCRIPT-AND-CD.md; mishmeret-architect's #1294 condition 5)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    main = lambda p: os.path.normpath(p).startswith("/work/book") and "/work/book-" not in os.path.normpath(p)
    bodies = {"reset.sh": "git reset --hard\n", "libreset.sh": "r() { git reset --hard; }\n",
              "push.sh": "git push origin main\n", "lib.sh": "f() { tmux kill-server; }\n",
              "libg.sh": "g() { git push origin main; }\n", "kill.sh": "tmux kill-server\n",
              "wrap.sh": "builtin source kill.sh\n"}
    read = lambda p: bodies.get(os.path.basename(p))
    return rg, main, read


def test_a_cd_behind_a_prefix_is_read_as_bash_moves_the_shell():
    """notes/PLAN-SCRIPT-AND-CD.md (mishmeret-architect's #1294 condition 4): each form run in /bin/bash from `/`, its
    `pwd` read - the guard reads a cd where bash moves the shell and none where it stays, so a slip in MOVE_PREFIX's
    order is red here. Then, from the worktree, `<form>cd <main> && git reset --hard`: refused where bash moves."""
    import shutil
    import subprocess
    rg, main, read = _script_and_cd()
    moves = ("X=1 ", "2>/dev/null ", "command ", "command -p ", "builtin ", '"command" ', '"builtin" ', "time ",
             "time -p ", "time X=1 ", "time command ", "command builtin ", "X=1 command ", "")
    stays = ("env ", "nohup ", "\\time ", '"time" ', "X=1 time ", "2>/dev/null time ", "command time ",
             "command X=1 ")
    bash = shutil.which("bash") or "/bin/bash"
    for form in moves + stays:
        for verb in ("cd", "pushd"):
            line = f"cd /; {form}{verb} /tmp >/dev/null 2>&1; pwd"
            moved = subprocess.run([bash, "-c", line], capture_output=True, text=True).stdout.strip() != "/"
            assert moved == (form in moves), (form, verb, "bash")
            why = rg.refusal("ex-builder", f"{form}{verb} /work/book && git reset --hard", "/work/book-builder",
                             main_tree=main, read=read)
            assert bool(why) == moved, (form, verb, why)
    # a newline ends the prefix: the cd on the next line is a plain one (bash runs `\time` alone, then moves)
    for head in ("\\time\n", '"time"\n', "\\time \n", "env X=1\n", "nohup true\n"):
        assert rg.refusal("ex-builder", head + "cd /work/book && git reset --hard", "/work/book-builder",
                          main_tree=main, read=read), head
    # after a keyword, the same rule: a moving form may move, `env` and `\time` do not
    for form, refused in (("", True), ("X=1 ", True), ("time ", True), ("env ", False), ("\\time ", False)):
        cmd = f"if true; then {form}cd /work/book; fi; git reset --hard"
        assert bool(rg.refusal("ex-builder", cmd, "/work/book-builder", main_tree=main, read=read)) == refused, cmd
    # from the main tree: a moving cd into the worktree leaves the main tree; one that stays does not
    assert rg.refusal("ex-builder", "X=1 cd /work/book-builder && git reset --hard", "/work/book", main_tree=main,
                      read=read) is None
    for form in ("env ", "\\time ", '"time" '):
        assert rg.refusal("ex-builder", form + "cd /work/book-builder && git reset --hard", "/work/book",
                          main_tree=main, read=read), form


def test_a_cd_behind_a_prefix_moves_every_reader_of_the_place():
    """notes/PLAN-SCRIPT-AND-CD.md (mishmeret-architect's #1294 A, condition 5): a cd behind a moving prefix is a plain
    cd to every reader - a script run, a shell string, a sourced library's function, land.py - not git's alone; each
    served a body refused only in the main tree. From the worktree."""
    rg, main, read = _script_and_cd()
    no = lambda cmd: rg.refusal("ex-builder", cmd, "/work/book-builder", main_tree=main, read=read)
    assert no("bash reset.sh") is None and no("git reset --hard") is None          # the worktree's own: fine
    for prefix in ("", "X=1 ", "command ", "time "):
        for then in ("bash reset.sh", "bash -c 'git reset --hard'", "source libreset.sh && r",
                     "python3 .claude/land.py commit ex-builder notes -F m"):
            assert no(f"{prefix}cd /work/book && {then}"), (prefix, then)
    for prefix in ("env ", "nohup "):
        assert no(prefix + "cd /work/book && bash reset.sh") is None, prefix
    assert no("cd /work/book && source libreset.sh") is None          # sourced, never called: nothing runs


def test_a_script_is_read_by_its_word_after_any_head_and_a_sourced_one_as_a_library():
    """notes/PLAN-SCRIPT-AND-CD.md: one pattern for the script a command runs (SCRIPT), its word the guard's shell
    word - quoted, after `source` or `.`, behind `builtin` or a quoted head (the mask gives back `"source"`, `\\source`,
    `"."`: mishmeret-architect's #1294 condition 3). A sourced script is read as a library: its top level, and a
    function the command calls (condition 1); `source lib.sh; "f"` let through - the named cost. `bash -n` runs
    nothing. Read at each statement's start too (mishmeret-verifier's MEDIUM 1): a WORD begun inside a blanked
    multi-line quote does not swallow the script after it."""
    rg, main, read = _script_and_cd()
    no = lambda cmd: rg.refusal("ex-builder", cmd, "/work/book-builder", main_tree=main, read=read)
    tmux = lambda cmd: rg.tmux_refusal(cmd, "/work/book-builder", read=read)
    for cmd in ('bash "push.sh"', "bash 'push.sh'", '"./push.sh"', "source push.sh", ". push.sh", '"source" push.sh',
                "\\source push.sh", '"." push.sh', '"builtin" source push.sh', "builtin source push.sh",
                "builtin git push origin main", "nohup bash push.sh", "source libg.sh; g",
                'python3 -c "\nprint(1)"; bash push.sh; echo "done"', 'echo "a\nb"; ./push.sh; echo "x"'):
        assert no(cmd) and "[push]" in no(cmd), cmd
    for cmd in ("bash -n push.sh", "source libg.sh", 'source libg.sh; "g"', "nohup ls *.sh", "echo push.sh"):
        assert no(cmd) is None, cmd
    for cmd in ("source kill.sh", "source lib.sh; f", "source lib.sh && f", 'bash "kill.sh"',
                "bash wrap.sh"):                # a script's body sourcing behind a wrapper (SOURCE reads PREFIX)
        assert tmux(cmd), cmd
    assert tmux("source lib.sh") is None and tmux('source lib.sh; "f"') is None
    # the mask gives back every wrapper and SCRIPT's heads (RUN_NAMES: NAMES as read at run time)
    assert set(rg.WRAP_NAMES) | {"source", "."} <= rg.RUN_NAMES, set(rg.WRAP_NAMES) - rg.RUN_NAMES


def test_a_shell_fed_a_heredoc_or_a_pipe_behind_a_wrapper_is_read_as_a_bare_one():
    """notes/PLAN-SCRIPT-AND-CD.md (mishmeret-architect's #1294 condition 2; the reviewer's Board #106 A, the fifth
    form): STDIN_SHELL and PIPED_TO_SHELL read PREFIX, so a heredoc's body is read as commands behind a wrapper too."""
    rg, main, read = _script_and_cd()
    no = lambda cmd: rg.refusal("ex-builder", cmd, "/work/book-builder", main_tree=main, read=read)
    body = "\ngit push origin main\nEOF"
    for head in ("bash <<'EOF'", "nohup bash <<'EOF'", "timeout 60 bash <<'EOF'", "cat <<'EOF' | nohup bash",
                 "builtin source /dev/stdin <<'EOF'", "command . /dev/stdin <<'EOF'"):
        assert no(head + body), head
    assert no("nohup python3 - <<'EOF'\nprint('git push origin main')\nEOF") is None


def test_a_prefix_ends_at_a_newline_for_the_own_environment_tests():
    """notes/PLAN-SCRIPT-AND-CD.md (mishmeret-verifier's MEDIUM 2): an assignment on its own line is the shell's
    variable, not the next command's environment - `TMUX_TMPDIR=<t>` + newline + the kill reaches the live server."""
    rg, main, read = _script_and_cd()
    tmux = lambda cmd: rg.tmux_refusal(cmd, "/work/book-builder", read=read)
    for cmd in ("env -u TMUX TMUX_TMPDIR=/tmp/t1\ntmux kill-server", "TMUX= TMUX_TMPDIR=/tmp/t1\ntmux kill-server",
                "WEZTERM_UNIX_SOCKET=/tmp/w1\nwezterm cli kill-pane"):
        assert tmux(cmd.replace("/tmp/t1", PKG)), cmd           # a folder that is there: refused for the newline
    for cmd in ("env -u TMUX TMUX_TMPDIR=/tmp/t1 tmux kill-server", "export TMUX_TMPDIR=/tmp/t1; unset TMUX\n"
                "tmux kill-server", "WEZTERM_UNIX_SOCKET=/tmp/w1 wezterm cli kill-pane",
                # a line continued by `\` is one line to the shell (mishmeret-verifier's LOW 1 on f2c968a)
                "env -u TMUX TMUX_TMPDIR=/tmp/t1 \\\ntmux kill-server",
                "TMUX= TMUX_TMPDIR=/tmp/t1 \\\ntmux kill-server",
                "WEZTERM_UNIX_SOCKET=/tmp/w1 \\\nwezterm cli kill-pane"):
        assert tmux(cmd.replace("/tmp/t1", PKG)) is None, cmd              # a folder that is there (#2360)


def _hook(rg, monkeypatch, event):
    """main() as the hook runs it: the event on stdin, its exit status."""
    import io
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(event)))
    return rg.main(["role_guard.py"])


def test_a_miss_row_naming_another_writer_is_refused_through_the_hook(tmp_path, monkeypatch, capfd):
    """notes/PLAN-MISS-ROWS.md design 1 (mishmeret-verifier's MEDIUM 1 on 0c797be): `board.py miss --role <another>`
    refused [land-role] through role_guard's main(), as the hook runs it, with `env -u` too; `--role` its own let
    through. Placeholder Board."""
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    rg = _fresh_guard()
    ev = lambda cmd: {"tool_name": "Bash", "agent_type": "ex-builder", "cwd": str(tmp_path), "session_id": "s",
                      "tool_input": {"command": cmd}}
    bp = "python3 .claude/board/board.py miss"
    for cmd in (f"{bp} --role ex-verifier --of ex-builder --at '#3' --rule none --text-file m.txt",
                f"env -u CLAUDE_CODE_AGENT {bp} --role ex-verifier --rule none --text-file m.txt"):
        assert _hook(rg, monkeypatch, ev(cmd)) == 2, cmd
        assert "[land-role]" in capfd.readouterr().err, cmd
    assert _hook(rg, monkeypatch, ev(f"{bp} --role ex-builder --rule none --text-file m.txt")) == 0


def test_the_guard_refuses_a_call_it_has_not_judged_by_its_deadline_and_kills_what_it_started(tmp_path, monkeypatch,
                                                                                               capfd):
    """notes/PLAN-GUARD-TIMEOUT.md, design 1 (Board #104 A, fail closed; mishmeret-architect's conditions 1-2): main()
    judges in a forked child in its own process group; past DEADLINE the group is killed - a process the judging
    started is gone - and the call refused [too-long]; the child's own fault refused [guard-fault]; each a Board row
    (mishmeret-verifier's LOW 1). Ordinary calls: main()'s status is check()'s. Without fork it judges here."""
    import signal
    import subprocess
    import time
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    rg = _fresh_guard()
    import board
    rows = lambda: [e["rule"] for e in board.read_events() if e.get("type") == "refusal"]
    ev = lambda cmd, sid: {"tool_name": "Bash", "agent_type": "ex-builder", "cwd": str(tmp_path), "session_id": sid,
                           "tool_input": {"command": cmd}}
    for cmd in ("ls", "pytest -q | tail -1", "git status --short"):
        assert _hook(rg, monkeypatch, ev(cmd, "o")) == rg.check(ev(cmd, "o"), [""]), cmd
    capfd.readouterr()
    note = tmp_path / "pid"
    real = rg.check

    def hangs(event, argv):
        note.write_text(str(subprocess.Popen(["sleep", "30"]).pid))
        time.sleep(60)
        return 0
    monkeypatch.setattr(rg, "DEADLINE", 0.5)
    monkeypatch.setattr(rg, "check", hangs)
    began = time.time()
    assert _hook(rg, monkeypatch, ev("ls", "t1")) == 2 and time.time() - began < 5
    assert "refused by the role guard [too-long]" in capfd.readouterr().err
    time.sleep(0.3)
    pid = int(note.read_text())
    alive = subprocess.run(["ps", "-p", str(pid)], capture_output=True).returncode == 0
    if alive:
        os.kill(pid, signal.SIGKILL)
    assert not alive, "the sleep the judging started outlived the deadline"
    monkeypatch.setattr(rg, "DEADLINE", 12)
    monkeypatch.setattr(rg, "check", lambda event, argv: 1 / 0)
    assert _hook(rg, monkeypatch, ev("ls", "f1")) == 2
    assert "refused by the role guard [guard-fault]" in capfd.readouterr().err
    # the child killed by a signal: refused, not its status passed on (mishmeret-verifier's LOW 1 on 958d2dd)
    monkeypatch.setattr(rg, "check", lambda event, argv: os.kill(os.getpid(), signal.SIGKILL))
    assert _hook(rg, monkeypatch, ev("ls", "k1")) == 2
    assert "refused by the role guard [guard-fault]: the guard's judging stopped by SIGKILL" in capfd.readouterr().err
    assert rows()[-3:] == ["too-long", "guard-fault", "guard-fault"], rows()
    monkeypatch.setattr(rg, "check", real)
    monkeypatch.delattr(os, "fork")
    here = os.getpid()
    assert rg._judged_within(0.01, lambda: (time.sleep(0.05), os.getpid() == here)[1]) is True


def test_the_guards_child_never_refuses_without_words(tmp_path, monkeypatch, capfd):
    """notes/PLAN-GUARD-CHILD-FAULT.md (Board #137 A; mishmeret-verifier's #1633, Girsa's girsa-verifier's #1505): the
    child's own `setpgid` raising - under load, measured - leaves the call judged as check() judges it, not refused
    unsaid; and what escapes check() beyond Exception (SystemExit, KeyboardInterrupt) is refused [guard-fault] with
    its words and its Board row, never a bare exit 2."""
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    rg = _fresh_guard()
    import board
    rows = lambda: [e["rule"] for e in board.read_events() if e.get("type") == "refusal"]
    ev = {"tool_name": "Bash", "agent_type": "ex-builder", "cwd": str(tmp_path), "session_id": "c",
          "tool_input": {"command": "ls"}}
    real = os.setpgid

    def child_refused(pid, pgid):           # the child's own call refused, as measured; the parent's goes through
        if (pid, pgid) == (0, 0):
            raise PermissionError(1, "Operation not permitted")
        return real(pid, pgid)
    monkeypatch.setattr(os, "setpgid", child_refused)
    capfd.readouterr()
    assert _hook(rg, monkeypatch, ev) == 0, capfd.readouterr().err
    assert rg._judged_within(5, lambda: 7) == 7
    monkeypatch.setattr(os, "setpgid", real)
    for stop in (SystemExit(0), KeyboardInterrupt()):
        def check(event, argv, stop=stop):
            raise stop
        monkeypatch.setattr(rg, "check", check)
        assert _hook(rg, monkeypatch, ev) == 2, stop
        said = capfd.readouterr().err
        assert f"refused by the role guard [guard-fault]: the guard itself failed ({type(stop).__name__}" in said, said
    assert rows()[-2:] == ["guard-fault", "guard-fault"], rows()


def test_a_heredocs_own_text_copied_into_a_file_by_cat_or_tee_is_refused_first_naming_write_or_edit(tmp_path,
                                                                                                    monkeypatch):
    """notes/PLAN-GUARD-TIMEOUT.md, design 2 (the reviewer's Board #104 A, "all should use edit"; mishmeret-architect's
    conditions 4-6): cat or tee copying a heredoc's or a here-string's own text into a file, read behind a prefix and
    after other statements - the Write tool named for a new path, Edit for one that exists; a program's own output,
    /dev/, a descriptor, a quoted heredoc and echo or printf let through. First among the Bash rules: a heredoc that
    another rule refuses too is refused as [heredoc-write]. notes/guard-timeout/forms.py's forms."""
    monkeypatch.setenv("MISHMERET_BOARD_DIR", str(tmp_path / "board"))
    rg = _fresh_guard()
    cwd = str(tmp_path)
    (tmp_path / "old.md").write_text("x\n")
    b = "\nline one\nline two\nEOF"
    refused = ["cat > f.md <<'EOF'" + b, "cat >> f.md <<EOF" + b, "cat <<EOF > f.md" + b, "cat <<'EOF' >> f.md" + b,
               "tee f.md <<EOF" + b, "tee -a f.md <<EOF" + b, "/bin/cat > f <<EOF" + b, "X=1 cat > f <<-EOF" + b,
               "S=/x; cat > \"$S/msg.txt\" <<'EOF'" + b, "cd /x && cat > a.py <<'PY'\nprint(1)\nPY",
               "mkdir -p d && cat > d/f <<EOF" + b, "cat >f <<EOF" + b, "cat <<< \"x\" > f", "cat <<<x >> f",
               "tee f <<< \"x\"", "cat <<< \"$V\" > f", "cat <<< 42 > f",
               "nohup cat > f <<EOF" + b, "timeout 60 cat > f <<EOF" + b,
               "echo a; cat > f <<EOF" + b + "\necho b"]
    passed = ["cat <<EOF" + b, "cat <<EOF | python3" + b, "python3 - <<EOF" + b, "cat > /dev/null <<EOF" + b,
              "cat file > out", "git commit -F - <<EOF" + b, "cat <<EOF 2>/dev/null" + b, "cat 2>&1 <<EOF" + b,
              "tee <<EOF" + b, "echo x > f.md", "concat > f <<EOF" + b, "python3 - <<EOF > out.txt" + b,
              "board.py send --text-file f <<EOF" + b, "cat <<< x", "echo 'cat > f <<EOF'", "cat <<EOF >&2" + b,
              "python3 - <<'EOF'\nopen('f','w')\nEOF", "cat > f.md", "printf '%s' x > f.md",
              "python3 - $(cat files.txt) <<'EOF' > before.txt" + b]
    for cmd in refused:
        why = rg.heredoc_write_refusal(cmd, cwd)
        assert why and why.startswith("refused by the role guard [heredoc-write]:") and "Write tool" in why, cmd
    assert "Edit tool" in rg.heredoc_write_refusal("cat > old.md <<EOF" + b, cwd)
    (tmp_path / "sub").mkdir()                  # the path is the cd's: sub/old.md is new
    assert "Write tool" in rg.heredoc_write_refusal("cd sub && cat > old.md <<EOF" + b, cwd)
    for cmd in passed:
        assert rg.heredoc_write_refusal(cmd, cwd) is None, cmd
    ev = {"tool_name": "Bash", "agent_type": "ex-builder", "cwd": cwd, "session_id": "h",
          "tool_input": {"command": "cat > f.md <<'EOF'\npytest -q | tail -1, at 15:0x\nEOF"}}
    import board
    assert rg.check(ev, [""]) == 2
    assert [e["rule"] for e in board.read_events() if e.get("type") == "refusal"] == ["heredoc-write"]


def test_the_heredoc_rule_reads_the_sessions_own_words_never_a_script_it_runs(tmp_path):
    """notes/PLAN-GUARD-TIMEOUT.md (mishmeret-architect's condition 5): a script writing its file with `cat >
    "$PLIST" <<PLIST_END` (agents-morning.sh's way), run or sourced, is let through; the same lines typed are
    refused."""
    rg = _fresh_guard()
    lines = 'PLIST="$HOME/x.plist"\ncat > "$PLIST" <<PLIST_END\n<plist/>\nPLIST_END\n'
    (tmp_path / "morning.sh").write_text("#!/bin/bash\n" + lines)
    for cmd in (f"bash {tmp_path}/morning.sh", f"source {tmp_path}/morning.sh", "bash morning.sh"):
        assert rg.heredoc_write_refusal(cmd, str(tmp_path)) is None, cmd
    assert rg.heredoc_write_refusal(lines, str(tmp_path))
