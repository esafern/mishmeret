"""The words before a command, and the commands inside a word, that the guard had not read (notes/PLAN-ENV-GAP.md;
mishmeret-verifier's #1726 HIGH 2, #1825, #1886; Board #147 A). In each form `@` is a push and `|N|` a line's end. The
refused forms were run in /bin/bash 3.2 with an echo in the push's place, and ran it. Placeholder paths: the main tree
/work/book, a worktree /work/book-builder."""
import importlib.util
import os
import re
import subprocess
import sys

from conftest import PKG

GUARD = os.path.join(PKG, "role_guard.py")
LOAD = ("import importlib.util, sys\n"
        f"sys.path.insert(0, {PKG!r})\n"
        f"spec = importlib.util.spec_from_file_location('role_guard', {GUARD!r})\n"
        "rg = importlib.util.module_from_spec(spec); spec.loader.exec_module(rg)\n")


def _guard():
    """The guard, and `said(form, role)`: its refusal of the form, or ""."""
    spec = importlib.util.spec_from_file_location("role_guard", GUARD)
    rg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rg)
    ours = lambda p: (os.path.normpath(p) + "/").startswith(("/work/book/", "/work/book-"))
    is_main = lambda p: (os.path.normpath(p) + "/").startswith("/work/book/") and "/work/book/.git" not in p
    bodies = {"/work/book-builder/push.sh": "git push origin main\n"}

    def said(form, role="ex-builder"):
        cmd = re.sub(r"(?<!\$)(?<!\[)@", "git push origin main", form).replace("|N|", "\n")
        return rg.refusal(role, cmd, "/work/book-builder", main_tree=is_main, read=bodies.get, project_tree=ours) or ""
    return rg, said


def test_every_word_env_or_bash_takes_as_an_assignment_is_stepped_over():
    """Fault A: PREFIX read `NAME=` alone. env takes any word with a `=`; bash has `X+=`, `X[0]=`, `X=( )` and values
    that hold blanks: arithmetic, `${Y:-a b}`, a nested substitution."""
    rg, said = _guard()
    for form in (
            # env's and sudo's: no identifier, a separator in the value, a substitution, a variable the command sets
            "env 'A%=1' @", "env A-B=1 @", "env 1=1 @", "env 'A B=1' @", "env 'A;B=1' @", r"env A\ B=1 @",
            "env $'A%=1' @", "env -u X 'A%=1' @", "env -C /tmp 'A%=1' @", "nohup env 'A%=1' @",
            "nice -n 5 env 'A%=1' @", "X=1 env 'A%=1' @", "if true; then env 'A%=1' @; fi", "(env 'A%=1' @)",
            "sudo 'A%=1' @", "env 'X=a;b' @", "env 'X=a|b' @", "env 'X=()' @", 'env "X=$(date)" @',
            'env "A%=$(echo "a b")" @', "V=X=1; env $V @", "V='A%=1'; env $V @", "env 'A%=1' env 'B%=1' @",
            "env 'A%=1' nohup env 'B%=2' @", "env 'A%=1' \\|N|@", "env -- 'A%=1' @", "env >/dev/null 'A%=1' @",
            "env - @", "env - 'A%=1' @", "env - - @", "env -i - X=1 @", "env $Z 'A%=1' @", "env $(true) 'A%=1' @",
            "env $Z $Z 'A%=1' @", "nice '-n;5' @", "env X=1 ls; env 'A%=1' @",
            # bash's own
            "X+=1 @", "X[0]=1 @", "X=(1 2) @", "X=() @", "X+=(1 2) @", "X=(a|N|b) @", "X=$((1+2)) @", "X=$[1 + 1] @",
            "X=$(echo $(echo 1)) @", "X=${Y:-a b} @", "X=<(true) @", "X=($(echo 1) 2) @", "X=(${Y:-(}) @",
            "X[1 + 1]=2 @", 'X["0"]=1 @', "X[Y[0]]=1 @", "X[$(echo 0)]=1 @", "X[1 | 1]=2 @",
            "if true; then X[1 | 1]=2 @; fi", "Y=1 X[1 | 1]=2 @", "X=(1 2) Y=$((2)) Z=${W:-a b} @", "env X=$((1+2)) @",
            "X=($((1+1)) 2) @", "X=($[1 | 1] 2) @", "X[$((1 | 1))]=2 @",
            # an expansion that may be empty: after a prefix, bash's special ones, two together, against the name
            "nohup $(true) @", "X=1 $V @", "nohup $Z X=1 @", "$@ @", "$* @", "$! @", "$Z$Z @", "nohup $* @",
            "`true`@", "$(true)@", "X=1 `true`@",
            # a wrapper's own argument, an expansion too
            "timeout 5 $Z @", "timeout $T @", "timeout -k $T $T @", "timeout -k 5 5 $Z @", "timeout --foreground $T @"):
        assert "[push]" in said(form), form
    # the word reader's: another role's name behind the same words
    for form in ("env 'A%=1' 'MISHMERET_ROLE=ex-operator' git status",
                 'env ${Y:-"MISHMERET_ROLE=ex-operator"} python3 x.py',
                 'X=(1 2) env ${Y:-"MISHMERET_ROLE=ex-operator"} python3 x.py',
                 "env $Z 'MISHMERET_ROLE=ex-operator' python3 x.py",
                 "X=(1 2) env MISHMERET_ROLE=ex-operator python3 x.py",
                 "X=$((1+2)) env 'MISHMERET_ROLE=ex-operator' python3 x.py"):
        assert "[role-variable]" in said(form), form
    # what runs no push, or only names one; `$PY` keeps its program
    for fine in ("env 'A%=1' git status", "env A-B=1 ls", "env 'A%=1' 'git push origin main'",
                 "echo env 'A%=1' git push", "grep -n 'a;b=c' f", "env FOO=1 'x;y=1'",
                 "X=(git status); \"${X[@]}\"", "echo $((1+2))", "env 'A=1;git push origin main' ls",
                 "X=1 $PY script.py", "env X=1 $PY tools/a.py b=c", "git add $U|N|X=1 git status",
                 "for x in ${X[@]}; do echo $x; done", "git log --grep env 'a=b'",
                 "env 'A%=1' echo 'MISHMERET_ROLE=ex-operator'", "env -C /work/book $U|N|git reset --hard"):
        assert not said(fine), fine
    # an expansion at a line's end is not stepped over: the next line's command begins there
    lines = "X=1 $U\ngit status"
    assert [lines[m.start():].strip() for m in rg._found(rg.GIT, lines, rg.mask(lines))] == ["git status"]


def test_a_command_inside_a_word_is_read():
    """Fault B: a pattern went on from the end of its last match, so `git log "$(git push origin main)"` matched the log
    and never read the push. Main's own forms, and the ones the first prototype had lost (#1825 HIGH 1), by shape."""
    _, said = _guard()
    for form in (
            'git log -1 "$(@)"', "git status $(@)", "git status `@`", "X=$(@) git status", "git -C $(@) status",
            "git status > $(@)", "git log <(@)", "cat <(echo $(@))", "git status $(git log $(@))",
            "echo $(echo $(echo $(@)))", 'echo "$(echo "$(@)")"', 'echo "$( (@) )"', "git log `echo \\`@\\``",
            "echo `git log \\`@\\``", "echo \"$('nohup' @)\"", 'echo "$(\\nohup @)"',
            "cat <<EOF|N|$(echo $(@))|N|EOF", "nohup $(@) git status", "X=1 $(@) git status", "env $(@) git status",
            "env - $(@) git status", 'env "X=$(@)" git status', 'env "A%=$(@)" git status', "X+=$(@) git status",
            "X[0]=$(@) git status", 'env "X=$( (@) )" ls', 'env "X=$(f() { @; }; f)" ls', "X=($(@)) git status",
            "X[$(@)]=1 git status", 'echo "${X:-$(@)}"', "echo $(( $(@ | wc -l) + 1 ))", "echo $[ $(@) ]",
            # the same words one level in (#1825 MEDIUM 1)
            "Z=$(env 'A%=1' @)", "echo \"$(env 'A%=1' @)\"", "echo `env 'A%=1' @`",
            "cat <<EOF|N|$(env 'A%=1' @)|N|EOF",
            # what a dashed program's own word runs, whatever the line's end (#1886 LOW 6)
            '"$(@; git --exec-path)/git-log"', '"$(@; git --exec-path)/git-log" -1 \\',
            '"$(@; git --exec-path)/git-log" <<EOF',
            # an array's value: `"${X[@]}"` runs it (rule 45 on the build, as another role)
            'X=(@); "${X[@]}"', 'X=(env @); "${X[@]}"', "X=(env 'A%=1' @); \"${X[@]}\"", 'X+=(@); "${X[@]}"',
            "${ true; @; }", "X=${| true; @; }", 'X=(-x|N|@|N|); "${X[@]}"',
            'echo "$(X=(@); "${X[@]}")"', "bash -c 'X=(@); \"${X[@]}\"'",
            # any other word that is folded, when a shell runs its text (#1987 HIGH 6)
            'bash -c "${Y:-true; @}"', 'eval "${Y:=true; @}"', 'trap "${HOME:+true; @}" EXIT', 'sh -c "${HOME/*/; @}"',
            'bash <<< "${Y:-true; @}"', "bash <<EOF|N|${Y:-true; @}|N|EOF", "cat <<EOF | bash|N|${Y:-true; @}|N|EOF",
            "${Y:-|N|@}", "nohup ${Y:-|N|@}", "env ${Y:-|N|@}", "X=1 ${Y:-|N|@}"):
        assert "[push]" in said(form), form
    assert "[land-role]" in said('X=(python3 .claude/land.py land ex-operator code); "${X[@]}"')
    assert "main tree" in said("cd /work/book && \"$(git reset --hard; git --exec-path)/git-log\"; cd /tmp")
    assert "main tree" in said("git -C /work/book status $(git -C /work/book reset --hard)")
    for fine in ('git log "$(git status)"', "X=$(git rev-parse HEAD) git show $X",
                 "diff <(git show a:b) <(git show c:b)", "git log --format='%h' $(git merge-base main HEAD)..HEAD",
                 "cat <<'EOF'|N|$(git push origin main)|N|EOF"):
        assert not said(fine), fine


def test_a_word_bash_does_not_read_as_one_hides_nothing():
    """What `_opaque` and `_levels` write in a word's place, where bash reads no such word: the command after it was
    taken with it (found by attacking the prototype; #1886 MEDIUM 4-7). Main refuses each: a guard on the build."""
    rg, said = _guard()
    for form in (
            "echo a[; @; echo b]=c", "echo X=1 a[; @; b=]=2", "test a[ ; @ ; echo ]=", "echo x >&a[; @; echo ]=",
            "echo x >|a[; @; echo ]=", "case 'a[' in q|a[) @;; esac; echo ]=", "echo ${X:-{}; @; echo }",
            "echo ${X:-${Y:-{}}; @; echo }", "echo $${; @; echo }", "echo $$[; @; echo ]", "echo $$$${; @; echo }",
            "X=(a | b|N|@|N|)", "X=(;|N|@|N|)", "X=(a > b|N|@|N|)", "echo a; `true`@", "$(`true`@)",
            "echo `echo \\`echo \\\\\\`@\\\\\\`\\``", "X=(${Y:-(}); case a in b) true;; a) @;; esac"):
        assert "[push]" in said(form), form
        # behind an odd word the folded reading alone finds it; `` `true`X=1 `` is no assignment
        assert "`@" in form or "[push]" in said(form.replace("@", "X=$((1+2)) @")), form
    assert rg._opaque("cat a[1].md", "cat a[1].md") == ("cat a[1].md",) * 2       # a glob keeps its text


def test_an_option_that_wants_a_word_at_a_statements_end_is_no_fault():
    """`env -u; ls`: _env_words counts the missing word, and the first build read past the statement (IndexError)."""
    _, said = _guard()
    for lead in ("env -u", "env -C", "sudo -u"):
        assert "[push]" in said(f"{lead}; @"), lead
        assert not said(f"echo `{lead}`"), lead


def test_a_shells_string_over_two_lines_is_read():
    """#1886 HIGH 4, Board #151 A: SHELL_C's `\\.` took no newline, so a string with a continuation in it matched
    nothing; and the word reader's region ended at a quoted newline, so `bash -lc` read no string over two lines."""
    _, said = _guard()
    for form in ('bash -c "true && \\|N| @"', 'sh -c "true && \\|N| @"', 'bash <<< "true && \\|N| @"',
                 'eval "true && \\|N| @"', 'trap "true && \\|N| @" EXIT', 'nohup bash -c "true && \\|N| @"',
                 'bash -lc "true && \\|N| @"', "bash -lc 'echo a|N|@'", "bash -o pipefail -c 'echo a|N|@'",
                 "bash -c -- 'echo a|N|@'", "bash -c $'echo a|N|@'", "bash -c $'echo \\'b\\'|N|@'",
                 "bash -lc 'echo a'|N|@"):
        assert "[push]" in said(form), form
    for fine in ("bash -lc 'echo a|N|echo git push'", "git log --grep 'bash -lc|N|@'", "bash -l|N|-ec '@'"):
        assert not said(fine), fine


def test_every_rule_reads_behind_the_same_words(tmp_path):
    """Each reader through PREFIX asks `_found`, not the mask: a script, a dashed program, a copy, a hand-over's write,
    a kill, inline code, a sensitive folder's read, what a command runs, what a script sources; then the check rules,
    the heredoc writer, the places a cd leaves, and a shell's heredoc."""
    rg, said = _guard()
    (tmp_path / "keys").mkdir()
    (tmp_path / "keys" / "k.json").write_text("{}")
    (tmp_path / "x.py").write_text("")
    piped = lambda lead: rg.piped_check_refusal(lead + "python3 -m pytest | tail", "/work", lambda p: None) or ""
    for lead in ("env 'A%=1' ", "X=(1 2) ", "X=$((1+2)) "):
        assert "[push]" in said(lead + "bash push.sh"), lead
        assert "[push]" in said(lead + "git-push origin main"), lead
        copied = rg.copy_refusal(lead + "cp -R /work/book-builder /work/copy", "/work", is_worktree=lambda p: True)
        assert copied, lead
        for kill in ("tmux kill-server", "pkill tmux", "wezterm cli kill-pane"):
            assert rg.tmux_refusal(lead + kill, "/work/elsewhere", lambda p: None), lead + kill
        for write in ("rm -rf /x/f", "git worktree remove /x/f"):
            assert any(p == "/x/f" for _, _, p in rg.write_targets(lead + write, "/work")), lead + write
        code = lead + "python3 -c 'print(1)'"
        assert rg.interpreter_texts(code, rg.mask(code)), lead
        listed = [str(tmp_path / "keys" / "k.json")]
        assert rg.sensitive_refusal(lead + f"grep -r x {tmp_path}/keys", "/work", "ex-builder", listed), lead
        assert any(str(x).endswith("/x.py") for x in rg._runs(lead + "python3 x.py", str(tmp_path))), lead
        libs = []
        rg._sourced(lead + "source lib.sh\n", "/work/a.sh", "/work", {"/work/lib.sh": "true\n"}.get, set(), libs)
        assert libs, lead
        assert "reads as a pass" in piped(lead), lead
        assert "heredoc-write" in (rg.heredoc_write_refusal(lead + "cat > f <<EOF\nx\nEOF", "/work") or ""), lead
    for lead in ("X+=1 ", "X[0]=1 ", 'env "A%=$(date)" ', "X=($((1+1)) 2) "):
        assert piped(lead), lead
    # a folded word a shell runs (#1987 LOW 9), and the check rule beside it
    run = 'eval "${Y:-true; python3 -m pytest%s}"'
    assert rg.piped_check_refusal(run % " | tail", "/work", lambda p: None)
    assert rg.check_status_refusal(run % "; git push origin main", "/work", lambda p: None)
    # no array, for the operator in it: bash runs its next line
    assert rg.piped_check_refusal("X=(a | b\npython3 -m pytest | tail\n)", "/work", lambda p: None)
    assert any(p == "/x/f" for _, _, p in rg.write_targets("V=X=1; env $V rm -rf /x/f", "/work"))
    # `claude mcp get` prints a server's headers, from the file listed
    own = [os.path.expanduser("~/.claude.json")]
    assert rg.sensitive_refusal("env 'A%=1' claude mcp get x", "/work", "ex-builder", own)
    # a cd behind bash's own words moves the shell; behind env's it runs in a child
    for lead in ("X=(1 2) ", "X=$((1+2)) ", "X=${Y:-a b} ", "X+=1 ", "X[0]=1 ", "X[1 + 1]=1 "):
        assert "main tree" in said(lead + "cd /work/book; git reset --hard"), lead
    assert "main tree" in said("echo $(X=(1 2) cd /work/book; git reset --hard)")
    assert not said("env 'A%=1' cd /work/book; git reset --hard")
    # a shell's heredoc: the words before the shell, on its line or the one before, and the shell a pipe feeds
    for form in ("env 'A%=1' bash <<'EOF'|N|@|N|EOF", 'env "FOO=1" bash <<\'EOF\'|N|@|N|EOF',
                 "X=(1 2) bash <<'EOF'|N|@|N|EOF", "cat <<'EOF' | env 'A%=1' bash|N|@|N|EOF",
                 "env 'A%=1' \\|N| bash <<'EOF'|N|@|N|EOF", "env 'A%=1' bash \\|N| <<'EOF'|N|@|N|EOF",
                 "bash \\|N| -s <<'EOF'|N|@|N|EOF"):
        assert "[push]" in said(form), form
    for fine in ("env 'A%=1' cat <<'EOF'|N|@|N|EOF", "X=(1 2) cat <<'EOF' | env 'A%=1' wc -l|N|@|N|EOF"):
        assert not said(fine), fine


def test_each_reader_reads_a_nested_or_an_empty_start_by_itself():
    """The drill of 2026-12-24's five GREEN rows: another reader does each line's work in the rules' answers, so no rule's
    test saw it go. Each is asked of its own reader here: a script inside a substitution, a program behind an expansion
    that may be empty (both ways), a git command by its file behind one, and a string's escaped quotes."""
    rg, _ = _guard()
    mask = rg.mask
    programs = lambda c: [c[m.start(2):m.end(2)] for m in rg.RUNS.finditer(mask(c))]
    assert "./b.sh" in programs("./a.sh $(./b.sh)") and programs("$X ./a.sh") == ["./a.sh"]
    assert [w[0] for _, w in rg._statements("$X git push", mask("$X git push"))] == ["$X", "git"]
    dashed = "$(git --exec-path)/git-push origin x"
    assert [m.group(m.lastindex) for m in rg.DASHED.finditer(mask(dashed))] == ["$(git --exec-path)/git-push"]
    string = 'bash -c "git commit -m \\"x\\" a\\b"'
    assert rg.shell_arg(rg.SHELL_C.search(string)) == 'git commit -m "x" a\\b'


def test_a_repeated_word_parses_one_way():
    """A word two of PREFIX's parts can take doubles the time with each repeat, and past the guard's deadline a call is
    refused unread. In a child with a limit: such a parse would run for hours at 40."""
    units = ("X=/usr/bin/time ", "X=/bin/env ", "$V X=1 $W env ", "timeout -k 5 $T ", "timeout -k 5 a=1 ",
             "timeout $T $Z ", "timeout -v 5 $T ", "flock -w 5 $L ", "env - ", "env -i - X=1 ", "nice -n 5 $Z ",
             "nice -n $Z ", "$Z$Z ", "env X=1 $A ")
    cmds = [u * 40 + "ls" for u in units] + ["a=1=1=1 " * 40 + "x a[;]=1", "cat <<A | " * 24 + "cat\n" + "A\n" * 24]
    code = LOAD + (f"for c in {cmds!r}:\n"
                   "    rg.refusal('ex-builder', c, '/work/elsewhere', main_tree=lambda p: False,\n"
                   "               read=lambda p: None, project_tree=lambda p: False)\n"
                   "    rg.tmux_refusal(c, '/work/elsewhere', lambda p: None)\n")
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr[-2000:]
