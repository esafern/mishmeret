"""The guard, the time check at a commit, and the landing (mishmeret/role_guard.py, time_precommit.py, land.py),
with their tests, moved from Girsa at 6fdfe821 (design-study/STEP-MISHMERET-MOVE-PLAN.md there, step 4): each on
placeholder input against the placeholder project (conftest.py) - its roles `ex-*`, its tmux session `ex`, its ledger
`rulings.jsonl`. The halves of these tests that read Girsa's own files stayed there."""
import json
import os
import re
import sys

import pytest

from conftest import PKG, REPO  # noqa: F401  (REPO: the placeholder project's root)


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
]


def test_a_ref_is_judged_by_the_repository_not_the_folder():
    """notes/PLAN-PROTECTED-REFS.md (the first project's Board #304 A, #310 A): a command that moves a ref is judged by
    the ref it moves, wherever in the shared repository it runs - main's branch the operator's, a `guard.refs` ref its
    owner's alone, the branch checked out in a role's worktree that role's and the operator's, and the worktree too; the
    forms the guard cannot read and the repository-wide writes to the operator alone; `maintenance register` and `init
    --separate-git-dir` to no role. With girsa-verifier's MEDIUM 1 (a git write in another role's worktree), MEDIUM 2
    (fetch's and pull's forms, a prefix, a cluster, `--`, a worktree's last part), LOW 1 (a substitution, a brace list,
    a split value, `$@`, xargs), LOW 2 (an unreadable worktree list refused) and NIT 1 (a copy reads its first name);
    and a function's body, read at last. Each case of REF_CASES, as the probe judged it."""
    import importlib.util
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
    # (2) setting either variable land.py reads (config.session_role: MISHMERET_ROLE, else Claude Code's), in any form
    for var in ("CLAUDE_CODE_AGENT", "MISHMERET_ROLE"):
        for sets in (f"{var}=ex-operator python3 tools/land.py land ex-operator code", f"export {var}=ex-operator",
                     f"env {var}=ex-operator python3 x.py", f"X=1 {var}=ex-builder python3 tools/land.py land ex-builder code"):
            for role in ("ex-builder", "ex-operator"):
                why = no(role, sets)
                assert why and f"may not set {var} -" in why, (role, sets)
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
               f"ruby -i -pe 1 {H}/theirs.txt", f"truncate -s 0 {H}/theirs.txt"]
    fine = [f"ln -sf {own}/draft.txt {H}/link", f"ln -sfn {own} {H}/ownlink", f"rm -f {H}/link", f"rm {H}/tolink",
            f"ln -s {own}/draft.txt {H}/new", f"cp {own}/draft.txt {H}/new.txt", f"cp {H}/theirs.txt {own}/",
            f"cat {H}/theirs.txt", f"echo x > {H}/new.txt", f"echo x > {H}/link", f"mkdir {H}/newdir",
            f"cd {H} && for f in a b; do ln -sf {own}/$f \"$f\"; done", f"rm {own}/draft.txt", f"rm -rf {own}/sub",
            f"echo x 2>&1 >/dev/null", f"cd {H} && curl -O {url}/new.txt", f"rsync -a --delete {src}/ {w}/",
            f"cp -R {src}/ {w}", f"ls {H} > {w}/list.txt", f"git -C {w} rm -q x", f"echo 'rm {H}/theirs.txt'",
            f"cat <<'EOF' > {w}/n.md\nrm {H}/theirs.txt\nEOF", f"cp {own}/draft.txt {H}/dir",     # a new name in a folder
            f"ln -sfn {own}/report.pdf {H}/dirlink", f"rm {own}/dl",     # -n: the link itself; a link's name its own
            f"rsync -a {root}/fresh/ {H}/", f"sed 's/a/b/' {H}/theirs.txt", f"perl -ne print {H}/theirs.txt",
            f"sed -i '' 's/a/b/' {H}/link", f"truncate -s 0 {own}/draft.txt"]      # reads; a link to a role's own draft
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


def test_the_role_guard_keeps_every_role_off_the_live_tmux_server():
    """The reviewer, 2026-10-11, the Board #14: "A - Add the guard". Every role runs in a pane of the roles' tmux
    server, where $TMUX is set and tmux follows it ahead of TMUX_TMPDIR: a test's `TMUX_TMPDIR=<folder> tmux
    kill-server` stopped the live server and all five roles. Refused for every role, the operator too: kill-server, and
    kill-session / kill-window on the roles' session (no target, or one the guard cannot read, counts) - unless the
    command reaches a server of its own (-S, -L other than default, or $TMUX cleared AND TMUX_TMPDIR set), also one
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
                    "bash roles.sh --restart", "TMUX_TMPDIR=/tmp/x bash ./roles.sh", "bash -c 'tmux kill-server'",
                    "cd /tmp && /usr/bin/tmux kill-server", 'TMUX_TMPDIR=/tmp/x tmux -2 kill-session -t "$T"'):
        why = no(refused)
        assert why and "LIVE tmux server" in why, refused
    for fine in ("env -u TMUX TMUX_TMPDIR=/tmp/x tmux kill-server", "tmux -S /tmp/x/sock kill-server",
                 "tmux -L testsock kill-server", "env -u TMUX TMUX_TMPDIR=/tmp/x bash roles.sh --restart",
                 "unset TMUX; export TMUX_TMPDIR=/tmp/x; tmux kill-server", 'TMUX= TMUX_TMPDIR="$T/s" tmux kill-server',
                 "tmux kill-session -t scratch-test", "tmux list-sessions", "echo 'tmux kill-server'",
                 "grep -n 'kill-server' x.py", 'git commit -m "never tmux kill-server"',
                 "cat <<'EOF'\ntmux kill-server\nEOF\n", 'cat <<"EOF"\ntmux kill-server\nEOF\n',
                 "bash -n roles.sh", "echo x  # then tmux kill-server"):
        assert no(fine) is None, fine
    # the repository's own agents.sh, read from disk: run against the live server it is refused (its --restart kills
    # the roles' session); in a test server's environment, or only syntax-checked, it runs
    assert "in the script agents.sh" in rg.tmux_refusal("bash agents.sh --resume", PKG)
    # its kill is term.sh's, which agents-lib.sh sources (notes/PLAN-TERMINAL-ADAPTER.md): each terminal's refused with
    # the other's private environment set (girsa-verifier's NOTE 2 on the plan), and a run with both let through
    assert "WezTerm's LIVE panes" in rg.tmux_refusal("env -u TMUX TMUX_TMPDIR=/tmp/x bash agents.sh --resume", PKG)
    assert "LIVE tmux server" in rg.tmux_refusal("WEZTERM_UNIX_SOCKET=/tmp/x/w bash agents.sh --resume", PKG)
    assert rg.tmux_refusal("env -u TMUX TMUX_TMPDIR=/tmp/x WEZTERM_UNIX_SOCKET=/tmp/x/w bash agents.sh --resume",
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
        assert no(fine) is None, fine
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
    assert "WezTerm's LIVE panes" in at("env -u TMUX TMUX_TMPDIR=/tmp/x bash roles.sh")
    assert at("env -u TMUX TMUX_TMPDIR=/tmp/x WEZTERM_UNIX_SOCKET=/tmp/x/w bash roles.sh") is None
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
    monkeypatch.setattr(land, "run_gate", lambda tree, name: calls["gate"].append(tree) or gate_rc)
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

    def moved_back(cwd, *a):
        trace.append((a[:2], bool(held and held[-1])))
        run = real(cwd, *a)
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
                handed.append((kw["message"], fh.read()))
            return rc, "placeholder"
        return check
    monkeypatch.setattr(land, "lane_check", lane(1))
    with pytest.raises(land.Refused, match="the lane check refused"):
        land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="none", because="placeholder words",
                    cwd=str(tree))
    assert "Placeholder change" in handed[-1][1] and "The reviewer's words: placeholder words" in handed[-1][1]
    monkeypatch.setattr(land, "lane_check", lane(0))
    (tree / "test_red.py").write_text("def test_red():\n    assert False\n", encoding="utf-8")      # untracked, unstaged
    with pytest.raises(land.Red, match="the tests named exited 1"):
        land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="test_red.py", cwd=str(tree))
    land.commit("ex-builder", "code", str(message), ["placeholder.py"], tests="none", cwd=str(tree))
    assert len(handed) == 3 and not any(os.path.exists(path) for path, _ in handed), "the message file, on every exit"
    body = git(tree, "log", "-1", "--format=%B")
    assert body.startswith("Placeholder change") and "No test was run (--tests none)." in body
    assert git(tree, "diff", "--cached", "--name-only") == ""
    # the operator in the main tree: the gate runs, `--tests none` is not read and writes no line
    monkeypatch.setenv("CLAUDE_CODE_AGENT", "ex-operator")
    (main / "placeholder.py").write_text("def kept():\n    return 3\n", encoding="utf-8")
    land.commit("ex-operator", "code", str(message), ["placeholder.py"], tests="none", cwd=str(main))
    assert calls["gate"] == [str(main)] and "No test was run" not in git(main, "log", "-1", "--format=%B")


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
    mp.setattr(land, "run_gate", lambda t, name: wait() if "-land-" in str(t) else 0)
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
    monkeypatch.setattr(land, "run_gate", lambda t, name: calls["gate"].append(t) or 1)
    calls["board"].clear()
    with pytest.raises(land.Red):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert git(main, "rev-parse", "main").strip() == tip and calls["board"] == ["hold", "release"]
    # main moves with a change to the same function: the rebase stops, the file stamped, the hold released
    (main / "placeholder.py").write_text("def kept():\n    return 9\n", encoding="utf-8")
    git(main, "commit", "-q", "-am", "placeholder: main's change")
    monkeypatch.setattr(land, "run_gate", lambda t, name: calls["gate"].append(t) or 0)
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
    with open(os.path.join(git_dir, land.STAMP), encoding="utf-8") as fh:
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
    monkeypatch.setattr(land, "run_gate", lambda t, name: calls["gate"].append(t) or seen.append(
        open(os.path.join(t, "rulings.jsonl"), encoding="utf-8").read() if "example-land-" in t else None) or 0)
    calls["gate"].clear()
    head = land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
    assert git(main, "rev-parse", "main").strip() == head
    assert "  the servers load: restart - page/look.js\n" in capsys.readouterr().out
    assert calls["board"][-2:] == ["hold", "release"] and len(calls["gate"]) == 2      # the worktree, then main's copy
    assert calls["gate"][0] == str(tree.resolve()) and "example-land-" in calls["gate"][1]
    assert seen[-1] == (main / "rulings.jsonl").read_text(encoding="utf-8")
    assert not os.path.exists(os.path.join(git_dir, land.STAMP))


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

    def unwritable(role):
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
    with open(os.path.join(git_dir, land.STAMP), encoding="utf-8") as fh:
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
    assert envs[0] is None and envs[1] is None


def test_land_because_covers_only_the_commits_made_under_the_reviewers_words(monkeypatch):
    """tools/land.py land --because (the Mishmeret move's step 2, Board #114 A): the words reach the range's lane check
    only when every commit of the range that goes outside the lane on its own carries them, as `commit --because`
    writes them - a commit in the lane needs none, one outside without them is named. Placeholder commits."""
    land = _land()
    bodies = {"aaaa1111": "x\n\nThe reviewer's words: Board #1 A", "bbbb2222": "in the lane",
              "cccc3333": "outside, no words", "dddd4444": "x\n\nThe reviewer's words: Board #2 B"}
    monkeypatch.setattr(land, "said", lambda top, *a: " ".join(bodies) if a[0] == "rev-list" else bodies[a[-1]])
    monkeypatch.setattr(land, "lane_check", lambda top, role, rng=None, **k: (0 if rng == "bbbb2222^..bbbb2222" else 1,
                                                                          ""))
    assert land.unworded("placeholder", "ex-builder", "a..b", "Board #1 A") == ["cccc3333", "dddd4444"]
    # the line compared whole (girsa-verifier's LOW 2 on 0e730ccf): words that begin a commit's words do not cover it
    assert land.unworded("placeholder", "ex-builder", "a..b", "Board #1") == ["aaaa1111", "cccc3333", "dddd4444"]
    bodies.pop("cccc3333"), bodies.pop("dddd4444")
    assert land.unworded("placeholder", "ex-builder", "a..b", "Board #1 A") == []


def test_land_because_refuses_an_unworded_commit_first_and_passes_the_words_to_the_range_check(tmp_path, monkeypatch):
    """girsa-verifier's LOW 1 on 0e730ccf (its mutations U4, U5 stayed green): `land --because` is driven end to end.
    A range with a commit outside the lane that does not carry the words is refused before the range's lane check,
    the gate and the merge - main unmoved, the hold released; once every such commit carries them, the words reach the
    range's lane check and the branch lands. Placeholder repository; every commit is outside the lane here."""
    land, main, tree, git, calls = _placeholder_clone_and_worktree(tmp_path, monkeypatch)
    tip = git(main, "rev-parse", "main").strip()
    asked = []
    monkeypatch.setattr(land, "lane_check", lambda repo, role, rng=None, **kw: (
        1, "FAIL placeholder") if rng and "^.." in rng else (asked.append(dict(kw, rng=rng)) or (0, "PASS")))
    (tree / "placeholder.py").write_text("def kept():\n    return 2\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: worded\n\nThe reviewer's words: Board #1 A")
    (tree / "placeholder.py").write_text("def kept():\n    return 3\n", encoding="utf-8")
    git(tree, "commit", "-q", "-am", "placeholder: not worded")
    bare = git(tree, "rev-parse", "HEAD").strip()[:8]
    with pytest.raises(land.Refused, match=f"outside the lane without them: {bare}$"):
        land.land("ex-builder", "code", cwd=str(tree), plan="plan.md", because="Board #1 A")
    assert asked == [] and calls["gate"] == [] and calls["board"] == ["hold", "release"]
    assert git(main, "rev-parse", "main").strip() == tip
    git(tree, "commit", "-q", "--amend", "-m", "placeholder: worded too\n\nThe reviewer's words: Board #1 A")
    head = land.land("ex-builder", "code", cwd=str(tree), plan="plan.md", because="Board #1 A")
    assert git(main, "rev-parse", "main").strip() == head
    assert asked[-1]["because"] == "Board #1 A" and asked[-1]["rng"] == f"{tip}..HEAD", asked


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


def test_where_the_watch_rings_a_sendmessage_is_an_urgent_messages_pointer_alone(tmp_path):
    """#124 (the reviewer: "go. and the guard enforces it. mid-turn sendmess only when the message is marked URGENT:");
    notes/PLAN-WATCH-FAULTS.md item 12, mishmeret-architect's conditions 1-11, V98 MEDIUM 1. Run as the hook runs, on a
    placeholder project with a Board and another project in `projects`: while its rings.txt is fresh, a role's
    SendMessage passes as `URGENT: message #N` alone - N on the Board, this role's, to that receiver by name, not done,
    its own text marked "URGENT:" - each check refused by name; to another project's role by its exact name it passes
    (the scaffold), any other address is this project's. With no fresh rings.txt (no watch ringing) it passes, as does
    a session with no role. A KEEP-ALIVE is refused first, as [keepalive], from every role, ringing or not, to any
    address (notes/PLAN-IDLE-LIMIT.md item 7; condition 7, Board #38 A) - a session with no role is unchanged."""
    import subprocess
    import time as _time
    from conftest import project_config, write_project
    b_cfg = tmp_path / "b" / ".mishmeret" / "config.json"
    b_cfg.parent.mkdir(parents=True)
    b_cfg.write_text(json.dumps({"project": "Bproj", "board_dir": str(tmp_path / "b" / "board"),
                                 "roles": [{"name": "b-operator"}],
                                 "projects": {"Example": {"config": "x", "accept": ["ex-builder"]}}}), encoding="utf-8")
    # Cproj's config cannot be read (V103 LOW 2, v5): every message is still judged, never the guard failing closed
    cfg = write_project(tmp_path / "a", projects={"Bproj": {"config": str(b_cfg), "accept": ["b-operator"]},
                                                  "Cproj": {"config": str(tmp_path / "gone.json"), "accept": []}})
    board_dir = tmp_path / "a" / "board"
    board_dir.mkdir()
    rows = [{"type": "message", "msg": 1, "role": "ex-builder", "to": "ex-verifier", "text": "URGENT: stop the landing"},
            {"type": "message", "msg": 2, "role": "ex-builder", "to": "ex-verifier", "text": "a routine note"},
            {"type": "message", "msg": 3, "role": "ex-operator", "to": "ex-verifier", "text": "URGENT: the operator's"},
            {"type": "message", "msg": 4, "role": "ex-builder", "to": "ex-verifier", "text": "URGENT: acted on"},
            {"type": "message-done", "msg": 4, "role": "ex-verifier"}]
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
        ("b-operator [a1]", "a note"): "does not begin",                            # the scaffold: the exact name alone
    }
    for (to, message), said in refused.items():
        rc, why = run(to, message)
        assert rc == 2 and why.startswith("refused by the role guard [urgent-only]:") and said in why, (to, message, why)
        assert "`python3 .claude/board/board.py send --role ex-builder --to <role> --text-file F`" in why, why
    for to, message, role in (("ex-verifier", "URGENT: message #1", "ex-builder"),
                              ("ex-verifier", "URGENT: message #1 - stop: a gist", "ex-builder"),
                              ("ex-verifier [a1]", "URGENT: message #1", "ex-builder"),    # ListAgents' name [ref]
                              ("b-operator", "a note to another project's role", "ex-builder"),
                              ("ex-verifier", "a session with no role", None)):
        assert run(to, message, role) == (0, ""), (to, message, role)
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
        monkeypatch.setattr(land, "run_gate", lambda t, name: 1)
        with pytest.raises(land.Red):                                   # rebased cleanly, then the gate is red
            land.land("ex-builder", "code", cwd=str(tree), plan="plan.md")
        monkeypatch.setattr(land, "run_gate", lambda t, name: 0)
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
