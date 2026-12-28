"""A program's name read as the shell reads it, by the rules on files too, and the kill rule's text read to its own end
(notes/PLAN-PROGRAM-NAMES.md). Placeholders alone."""
import re

import pytest

from test_guard import _fresh_guard


@pytest.fixture
def judge(tmp_path, monkeypatch):
    """Whether the rule on `kind` refuses a command: in a home with one file of the reviewer's in ~/Downloads, a tracked
    file in ~/w and closed ones in ~/w/deep and ~/w e."""
    monkeypatch.setenv("HOME", str(tmp_path))
    rg, home = _fresh_guard(), str(tmp_path)
    for p in ("Downloads/a b.txt", "Downloads/theirs.txt", "w/t.md", "w/deep/k.json", "w e/k.json"):
        (tmp_path / p).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / p).write_text("a\n")
    rules = {"theirs": lambda c: rg.handover_refusal(c, home, (home + "/Downloads",)),
             "tracked": lambda c: rg.inplace_refusal(c, home + "/w", guarded=lambda *a: True,
                                                     tracked=lambda *a, **k: True),
             "closed": lambda c: rg.sensitive_refusal(c, home, "ex-builder", (home + "/w/deep/k.json",
                                                                              home + "/w e/k.json"))}
    return lambda kind, command: bool(rules[kind](command))


ROWS = [("theirs", "rm", "Downloads/theirs.txt"), ("theirs", "rm", "-f 'Downloads/a b.txt'"),
        ("theirs", "mv", "Downloads/theirs.txt x"), ("theirs", "cp", "x Downloads/theirs.txt"),
        ("theirs", "tee", "Downloads/theirs.txt"), ("theirs", "ln", "-sf x Downloads/theirs.txt"),
        ("theirs", "dd", "if=x of=Downloads/theirs.txt"), ("theirs", "curl", "-o Downloads/theirs.txt u"),
        ("tracked", "sed", "-i s/a/b/ t.md"), ("tracked", "perl", "-pi -e s/a/b/ t.md"),
        ("tracked", "python3", "-c \"open('t.md','w').write('x')\""),
        ("tracked", "python3", "- <<'EOF'\nopen('t.md','w').write('x')\nEOF"),
        ("closed", "grep", "-rn x w"), ("closed", "grep", "-rn 'x y' w"), ("closed", "grep", "-rn x 'w e'"),
        ("closed", "rg", "x w"), ("closed", "tar", "cf x w"),
        ("closed", "find", "w -exec cat {} +"), ("closed", "zip", "-r x w"), ("closed", "ditto", "w x")]


@pytest.mark.parametrize("kind, name, rest", ROWS)
def test_a_programs_name_is_read_as_the_shell_reads_it(judge, kind, name, rest):
    for said in (name, f"'{name}'", f'"{name}"', f"\\{name}", f'{name[0]}"{name[1:]}"', f"/usr/bin/'{name}'",
                 f"env X=1 '{name}'", f'"$V/bin/{name}"', f"'/usr'/${{V}}/{name}"):
        assert judge(kind, f"{said} {rest}"), said
    assert not judge(kind, f"echo '{name}' {rest.splitlines()[0]}"), "the words of an echo"
    assert not judge(kind, f"git commit -m '{name} {rest.splitlines()[0].replace(chr(39), '')}'"), "a message's words"


def test_every_program_that_a_rule_on_files_names_is_given_back():
    """A program added to a pattern alone would be read only where its name stands plain."""
    rg = _fresh_guard()
    assert all(rg.FILE_NAMES.fullmatch(n) for n in (*rg.HEREDOC_WRITERS, "pushd", "popd"))
    for pattern in (rg.HANDOVER_PROG, rg.READS_UNDER, rg.INTERPRETER):
        names = re.search(r"[^()]+", pattern.pattern.rpartition(r"(?:\S*/)?(")[2]).group().split("|")
        assert len(names) > 3 and set(names) <= set(rg.FILE_NAMES.pattern.split("|")), names


def test_a_heredocs_writer_and_a_change_of_folder_are_read_so_too(judge):
    rg = _fresh_guard()
    for said in ("cat", "'cat'", r"\cat", "'tee'"):
        assert rg.heredoc_write_refusal(f"{said} > n.md <<'EOF'\nx\nEOF", "/work/x"), said
    for said in ("cd", "'pushd'", r"\pushd"):
        assert judge("theirs", f"{said} Downloads && rm theirs.txt"), said


def test_a_stop_of_tmux_is_read_past_a_text_of_two_lines():
    rg = _fresh_guard()
    says = lambda c: rg.tmux_refusal(c, "/work/x", lambda p: None)
    for cmd in ('tmux display-message "a\nb" \\; kill-server', "tmux set-buffer 'a\nb' \\; kill-session",
                "tmux display-message $'a\\'b' \\; kill-server",
                # a bracket outside quotes, a redirect with & or | in it (#3043)
                "tmux display-message $((1+2)) \\; kill-server", "tmux display-message <(true) \\; kill-server",
                "tmux display-message ${x:-(a)} \\; kill-server",
                'tmux display-message "$(echo "a\nb")" \\; kill-server',
                "tmux ls 2>&1 \\; kill-server", "tmux ls &> x \\; kill-server", "tmux ls >| x \\; kill-server"):
        assert "tmux" in (says(cmd) or ""), cmd
    for fine in ("tmux display-message 'a\nkill-server'", 'tmux send-keys "a\nb" Enter\ntmux ls',
                 "(cd /x; tmux )", 'tmux "open', "tmux ls 2>&1; echo kill-server",
                 "(tmux ls) & echo kill-server",
                 "tmux ls && echo kill-server", "tmux ls | grep kill-server"):
        assert says(fine) is None, fine
