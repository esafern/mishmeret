"""What a shell is given to run, and where a cd leaves the shell (notes/PLAN-SHELL-FORMS.md; Board #151 A). In each
form `@` is a push, `#R` a hard reset, `|N|` a line's end, <M> and <T> the main tree and another folder. The forms are
the plan's and its review's, run in bash 3.2 and 5.3 with a stub in git's place. Placeholder paths, as
test_env_gap.py's."""
import subprocess
import sys
from pathlib import Path

from test_env_gap import LOAD, _guard

BOOK = {"/work/book/reset.sh": "git reset --hard\n"}


def _said():
    rg, said = _guard()
    return rg, lambda form: said(form.replace("#R", "git reset --hard").replace("<M>", "/work/book")
                                 .replace("<T>", "/tmp"))


def test_a_shells_string_is_read_by_its_words():
    """HIGH 3, #1937: the option, or eval's and trap's name, quoted; the string after a continuation, inside a quoted
    substitution, or before a comment that holds a quote."""
    _, said = _said()
    for form in (
            "bash '-c' '@'", 'bash "-c" "@"', r"bash \-c '@'", "bash '-lc' '@'", "sh '-c' '@'", "bash '-l' -c '@'",
            "nohup bash '-c' '@'", "env 'bash' '-c' '@'", "'eval' '@'", r"\eval '@'", r"e\val '@'", "eval -- '@'",
            "'trap' '@' EXIT", r"\trap '@' EXIT", "'trap' -- '@' EXIT", "bash -c \\|N| '@'", "bash \\|N| -lc '@'",
            'X="$(bash -lc \'@\')"', 'X="$(bash -c -- \'@\')"', "bash -lc '@' # it's", "bash -ec '@' # it's|N|echo",
            r"$X $X \eval '@'", "$X $X 'trap' '@' EXIT", "bash $X -c '@'",
            "bash $(true) -x $X -c '@'", "bash -c $X '@'",
            "bash '-s' <<< '@'", "bash -s a <<< '@'", "bash /dev/stdin <<< '@'"):
        assert "[push]" in said(form), form
    for fine in ("bash '-c' 'git status'", "echo 'eval' '@'", "bash x.sh '-c' '@'", "trap - EXIT",
                 "bash -lc 'git status' # @", "git log --grep \"bash '-c' '@'\""):
        assert not said(fine), fine


def test_a_shell_that_reads_its_input_runs_the_heredoc():
    """HIGH 3 and #2043 MEDIUM 3: `-`, -s and /dev/stdin with the script's own words, any option of bash's, and a
    redirection of its output."""
    _, said = _said()
    body = " <<'EOF'|N|@|N|EOF"
    for shell in ("bash -s a", "bash -", "bash -x -", "bash /dev/stdin", "bash /dev/fd/0 a", "bash -s -- a b",
                  ". /dev/fd/0", "bash -euo pipefail", "bash --norc", "bash --rcfile f -s a", "bash +x", "bash > f",
                  "bash -s a 2>/dev/null"):
        assert "[push]" in said(shell + body), shell
    for shell in ("bash -s a", "bash -", "bash /dev/stdin", "bash 2>/dev/null", "bash -euo pipefail"):
        assert "[push]" in said(f"cat <<'EOF' | {shell}|N|@|N|EOF"), shell
    assert "[push]" in said("cat <<'EOF' |& bash|N|@|N|EOF")
    for fine in ("bash x.sh", "bash --norc x.sh", "bash -o pipefail x.sh a", "cat", "cat -s a"):
        assert not said(fine + body), fine


def test_a_command_in_a_funsub_is_read():
    """bash 5.3 runs `${ command; }`: anywhere a `$( )` is read; a quoted one that never ends hides nothing."""
    _, said = _said()
    for form in ("${ @; }", "echo ${ @; }", 'echo "${ @; }"', "bash -c '${ @; }'", 'echo "a ${ true; @; } b"',
                 'echo "${ "git" push origin main; }"', "cat <<EOF|N|${ @; }|N|EOF", 'echo "${ x" ; @',
                 'echo "${ x; }"; @', 'echo "${ {x; } }"; @', 'echo "${ f() { x; }; @; }"',
                 "echo $(echo ${ x ); @", "git log ${ @; }",
                 'echo "${ echo "}"; @; }"', "nohup ${ { :; }; } @", "eval ${ { :; }; } '@'"):
        assert "[push]" in said(form), form
    for fine in ("echo ${ git status; }", "echo \"${ git status; } '@'\"", "echo '${ @; }'"):
        assert not said(fine), fine


def test_scripts_log_may_be_named_as_an_assignment():
    """#2010 LOW 10: main read `f+=` as script's file, the env gap's build as no file; and it still parses one way."""
    _, said = _said()
    for form in ("script f+= @", "script -q f+= @", "script f=1 @", "script -q f+= X=1 @", "script f @"):
        assert "[push]" in said(form), form
    cmds = [u * 40 + "ls" for u in ("script -t f a=1 ", "script -q a=1 b=1 ", "script a+=1 ", "bash -o a ",
                                    "bash -s > f ")]
    code = LOAD + (f"for c in {cmds!r} + ['bash -o a ' * 40 + '<<E|N|x|N|E'.replace('|N|', chr(10))]:\n"
                   "    rg.refusal('ex-builder', c, '/work/elsewhere', main_tree=lambda p: False,\n"
                   "               read=lambda p: None, project_tree=lambda p: False)\n")
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr[-2000:]


def test_a_cd_in_a_shell_of_its_own_moves_no_one_after_it():
    """HIGH 5: a subshell's, a substitution's, a pipe's part's, a background list's: the reset runs in the main tree."""
    rg, said = _said()
    for form in (
            "(cd <T>)", "N=$(cd <T> && ls | wc -l)", "(cd <T> && ls)", "`cd <T>`", "cat <(cd <T>; ls)",
            'echo "$(cd <T>)"', "f() (cd <T>); f", "cd <T> | cat", "ls | cd <T>", "cd <T> && ls & wait",
            "(ls; (cd <T>))", "pushd <T> | cat"):
        assert "main tree" in said(f"cd <M>; {form}; #R"), form
    assert "main tree" in said("cd <M>; cd <T> & #R")
    # every other rule that asks where a command stands: a script, a shell's string
    ours = lambda p: (p + "/").startswith("/work/book/")
    for run in ("bash reset.sh", "bash -c 'git reset --hard'"):
        why = rg.refusal("ex-builder", f"cd /work/book; (cd /tmp); {run}", "/work/book-builder", main_tree=ours,
                         read=BOOK.get, project_tree=lambda p: True)
        assert "main tree" in (why or ""), run
    # inside its own shell the cd counts, and what never enters the main tree is fine
    for fine in ("cd <M>; (cd <T>; #R)", "cd <M>; (cd <T> && #R)", "(cd <T>); #R"):
        assert "main tree" not in said(fine), fine


def test_every_rule_that_asks_where_a_command_stands_reads_the_line_twice():
    """Each rule check() runs on a command but the time check, which asks no folder (rules.py's RULES)."""
    rg, _ = _said()
    sys.path.insert(0, str(Path(__file__).parent.parent / ".claude/skills/guard-measure"))
    from rules import RULES
    assert [r for r in RULES if not hasattr(getattr(rg, r), "__wrapped__")] == ["time_refusal"]


def test_one_judgment_asks_a_question_once_and_keeps_no_answer_for_the_next():
    """notes/PLAN-SLOW-GUARD.md: a line of many commands searched for its cds once a reading of it, not once a command;
    a pattern's matches in one text kept; and nothing kept from one judgment to the next."""
    import collections
    rg, said = _said()
    asked = collections.Counter()

    class Counted:
        """A pattern that counts its searches of each text."""
        def __init__(self, name):
            self.name, self.p = name, getattr(rg, name)

        def finditer(self, *args):
            asked[(self.name, *args)] += 1
            return self.p.finditer(*args)

        def __getattr__(self, name):
            return getattr(self.p, name)
    for name in ("CD", "KEYWORD_CD", "GIT"):
        setattr(rg, name, Counted(name))
    line = "cd <T>; " + "git status; (cd <T>); " * 6 + "git log"
    assert not said(line)
    assert {k[0] for k in asked} == {"CD", "KEYWORD_CD", "GIT"} and set(asked.values()) == {1}, asked.most_common(3)
    assert rg._found.cache_info().currsize and rg._in.cache_info().currsize
    rg.check({"tool_name": "Read", "tool_input": {"file_path": "/tmp/placeholder"}, "cwd": "/tmp"}, ["g"])
    assert not rg._found.cache_info().currsize and not rg._in.cache_info().currsize


def test_no_refusal_is_lost_to_the_second_reading():
    """#2043 MEDIUM 1 and 2: where the cd does move the shell, and part 5 alone would say it does not."""
    _, said = _said()
    for form in (
            "ls | { cd <M> && #R; }", "ls | if cd <M>; then #R; fi", "echo a | while cd <M>; do #R; break; done",
            "X=${ cd <M>; }; #R", "X=${ ls && cd <M>; }|N|#R", "zsh -c 'ls | cd <M>; #R'",
            "cd <M> && echo ${X/&/b}; #R", "cd <M> && echo $[1&2]; #R", "cd <M> && X[1&1]=2; #R",
            "cd <M> >| f; #R", "Y=${X#(}; cd <M>; Z=${X%)}; #R",
            "cd <M> && (ls & wait); #R", "cd <M> && { ls & }; #R", "cd <M> && ls | cat; #R", "ls & cd <M>; #R",
            "(cd <M> && #R) | cat", "case x in x) cd <M>;; esac; #R"):
        assert "main tree" in said(form), form
