"""term.sh (notes/PLAN-TERMINAL-ADAPTER.md): every terminal step of the session scripts, in tmux's form or WezTerm's,
the config's `terminal` choosing. Behind stubs that record each call - no test reaches a live tmux server or WezTerm
(conftest.py) - each call as the probe ran it on a private server (the plan's head); the real servers are the plan's
measure."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

import pytest

from conftest import PKG, write_project

# Each stub records a call as its words apart, so a word split or two joined is seen (girsa-verifier's LOW 2 on the
# build: "$*" joined them with spaces, and `send-keys -t "$1" $2 Enter` passed here, failing 7 of 22 checks on a real
# server). WezTerm's: spawn and split-pane make the next pane (its id), list answers the panes made, in the workspace
# each was spawned in (a split's, its first pane's), as `wezterm cli list --format json` does
WEZ = """#!{py}
import json, os, sys
d = os.environ["STUB_DIR"]
with open(os.path.join(d, "calls"), "a", encoding="utf-8", newline="") as fh:
    fh.write("\\x1f".join(["wezterm"] + sys.argv[1:]) + "\\n")
panes = os.path.join(d, "panes.json")
made = json.load(open(panes)) if os.path.exists(panes) else []
verb = sys.argv[3] if len(sys.argv) > 3 else ""
if verb in ("spawn", "split-pane"):
    ws = sys.argv[sys.argv.index("--workspace") + 1] if "--workspace" in sys.argv else (made[0]["workspace"] if made else "")
    made.append({{"pane_id": len(made), "workspace": ws, "size": {{"cols": 10}}, "tty_name": "/dev/ttys-none"}})
    json.dump(made, open(panes, "w"))
    print(len(made) - 1)
elif verb == "list":
    print(json.dumps(made))
elif verb == "get-text":
    print("0123456789\\nabc\\npad       \\nend")       # a full line, wrapped; a line padded to the width, not
"""
TMUX = """#!/bin/sh
{ printf 'tmux'; for a in "$@"; do printf '\\037%s' "$a"; done; printf '\\n'; } >> "$STUB_DIR/calls"
[ "$1" = -L ] && { server=$2; shift 2; }
[ "$1$server" = has-sessiondefault ] && [ -e "$STUB_DIR/on-default" ] && exit 0
[ "$1" = new-session ] && env | grep -E '^(MISHMERET_|CLAUDE_CODE_AGENT=)' | cut -d= -f1 | sort > "$STUB_DIR/new-env"
case "$1" in new-session|split-window) echo %7 ;; has-session) exit 1 ;; esac
exit 0
"""


def stubs(tmp_path, panes=None):
    """The two stubs first on PATH, their record in `tmp_path`; `panes` the WezTerm panes already there."""
    d = tmp_path / "bin"
    d.mkdir(exist_ok=True)
    for name, text in (("wezterm", WEZ.format(py=sys.executable)), ("tmux", TMUX)):
        (d / name).write_text(text, encoding="utf-8")
        (d / name).chmod(0o755)
    if panes is not None:
        (tmp_path / "panes.json").write_text(json.dumps(panes), encoding="utf-8")
    return dict(os.environ, PATH=f"{d}{os.pathsep}{os.environ['PATH']}", STUB_DIR=str(tmp_path), TERM="dumb")


def calls(tmp_path):
    """Each stub call, as its words."""
    p = tmp_path / "calls"
    if not p.exists():
        return []
    with open(p, encoding="utf-8", newline="") as fh:       # a typed line's own \r kept, not read as a line's end
        return [line.split("\x1f") for line in fh.read().split("\n")[:-1]]


def C(words, *more):
    """A call's words: `words` split at its spaces, then each of `more` as one word."""
    return words.split() + list(more)


def term(tmp_path, terminal, script, panes=None, **env):
    """`script` run by bash with term.sh sourced, under `terminal`; (its result, each stub call)."""
    e = dict(stubs(tmp_path, panes), MM_TERMINAL=terminal, SESSION="ex", MM_STATE_DIR=str(tmp_path / "state"), **env)
    out = subprocess.run(["bash", "-c", f'. "{PKG}/term.sh"; {script}'], env=e, capture_output=True, text=True,
                         stdin=subprocess.DEVNULL, timeout=30)
    return out, calls(tmp_path)


def test_each_terminal_step_makes_its_terminals_own_call(tmp_path):
    """Each function of term.sh, under each terminal: tmux's call as the scripts made it before (the adapter a refactor
    there), and WezTerm's as the probe ran it - a session its workspace, a pane's tags a line of the session's file."""
    ex = [{"pane_id": 3, "workspace": "ex", "size": {"cols": 10}, "tty_name": "/dev/ttys-none"},
          {"pane_id": 4, "workspace": "other", "size": {"cols": 10}, "tty_name": "/dev/ttys-none"}]
    W = "wezterm cli --no-auto-start "
    LIST = C(W + "list --format json")
    (tmp_path / "bin").mkdir()                              # a stub sleep, recorded in its place among the calls
    (tmp_path / "bin" / "sleep").write_text('#!/bin/sh\nprintf "sleep\\037%s\\n" "$1" >> "$STUB_DIR/calls"\n',
                                            encoding="utf-8")
    (tmp_path / "bin" / "sleep").chmod(0o755)
    cases = [  # script, tmux's calls, WezTerm's calls
        ("term_has ex", [C("tmux has-session -t ex")], [LIST]),
        ("term_panes ex", [C("tmux list-panes -s -t ex -F #{pane_id}")], [LIST]),
        ("term_split 3 across /d", [C("tmux split-window -h -t 3 -c /d -P -F #{pane_id}")],
         [C(W + "split-pane --pane-id 3 --right --cwd /d")]),
        ("term_split 3 down /d", [C("tmux split-window -v -t 3 -c /d -P -F #{pane_id}")],
         [C(W + "split-pane --pane-id 3 --bottom --cwd /d")]),
        # message #79: the text, half a second, then Enter in a call of its own - a long line typed with its Enter in
        # one burst stands unsent in Claude Code's prompt; `-l`, a text that is a key's name typed as its letters
        ("term_send 3 'echo hi'", [C("tmux send-keys -t 3 -l", "echo hi"), C("sleep 0.5"), C("tmux send-keys -t 3 Enter")],
         [C(W + "send-text --pane-id 3 --no-paste", "echo hi"), C("sleep 0.5"),
          C(W + "send-text --pane-id 3 --no-paste", "\r")]),
        ("term_send 3 C-c", [C("tmux send-keys -t 3 -l C-c"), C("sleep 0.5"), C("tmux send-keys -t 3 Enter")],
         [C(W + "send-text --pane-id 3 --no-paste C-c"), C("sleep 0.5"), C(W + "send-text --pane-id 3 --no-paste", "\r")]),
        ("term_capture 3 -e", [C("tmux capture-pane -e -p -t 3")], [C(W + "get-text --pane-id 3 --escapes")]),
        ("term_capture 3 200", [C("tmux capture-pane -p -J -S -200 -t 3")],
         [LIST, C(W + "get-text --pane-id 3 --start-line -200")]),
        # #47: the tty's foreground process, for both (tmux's pane_current_command named the shell behind a pager)
        ("term_cmd 3", [C("tmux display-message -p -t 3 #{pane_tty}")], [LIST]),
        ("term_tag 3 role 'ex builder'", [C("tmux set-option -p -t 3 @role", "ex builder")], []),
        ("term_tag_of 3 role", [C("tmux show-options -pv -t 3 @role")], []),
        ("term_list ex", [C("tmux list-panes -s -t ex -F", "#{pane_id} #{@role}")], [LIST] * 2),
        ("term_label ex", [C("tmux set-option -w -t ex pane-border-status top"),
                           C("tmux set-option -w -t ex pane-border-format", " #[fg=#{@colour},bold]#{@role}#[default] ")],
         [LIST, C(W + "set-tab-title --pane-id 3 ex")]),
        ("term_layout ex", [C("tmux select-layout -t ex tiled")], []),
        ("term_focus 3", [C("tmux select-pane -t 3")], [C(W + "activate-pane --pane-id 3")]),
        ("term_attach ex", [C("tmux attach-session -t ex")], []),
        ("term_kill ex", [C("tmux kill-session -t ex")], [LIST, C(W + "kill-pane --pane-id 3")]),
    ]
    for script, by_tmux, by_wez in cases:
        for terminal, want in (("tmux", by_tmux), ("wezterm", by_wez)):
            (tmp_path / "calls").unlink(missing_ok=True)
            out, made = term(tmp_path, terminal, script, panes=ex)
            assert made == want, (terminal, script, made, out.stderr)
            # with a server of the project's own (`tmux_socket`), every call names it, and WezTerm's are as they were
            (tmp_path / "calls").unlink(missing_ok=True)
            made = term(tmp_path, terminal, script, panes=ex, MM_TMUX_SOCKET="own")[1]
            assert made == [["tmux", "-L", "own", *c[1:]] if c[0] == "tmux" else c for c in want], (terminal, script, made)
    # the conf: tmux's loaded when there; WezTerm reads its own
    conf = tmp_path / "t.conf"
    conf.write_text("", encoding="utf-8")
    for terminal, want in (("tmux", [C(f"tmux source-file {conf}")]), ("wezterm", [])):
        (tmp_path / "calls").unlink(missing_ok=True)
        assert term(tmp_path, terminal, f"term_conf {conf}")[1] == want, terminal
    # the new session: tmux's detached session; WezTerm's a window in the server the command runs in, never outside one
    # - started without a project's config or a role (notes/PLAN-SESSION-FAULTS.md), each removed from the session, and
    # its first pane, made before the removal, made again (V144 LOW 1)
    drop = ["MISHMERET_CONFIG", "MISHMERET_CONFIG_BY_SHIM", "MISHMERET_AS", "CLAUDE_CODE_AGENT", "MISHMERET_ROLE",
            "MISHMERET_WOKEN", "MISHMERET_DOOR"]
    out, made = term(tmp_path, "tmux", "term_new ex /d", MM_PROJECT="An #1 project at 100%", MM_NICKNAME="Ex 1",
                     **{n: "other" for n in drop})
    assert out.stdout.strip() == "%7" and made[-12][:6] == C("tmux new-session -d -s ex -x") and \
        made[-12][-5:] == C("-c /d -P -F #{pane_id}"), made
    # then the terminal's title, the project's full name, and the window's, its nickname (notes/PLAN-WINDOW-TITLE.md
    # item 2) - each of this session alone, `-t`, never `-g`: the projects share one server (the verifier's LOW 1);
    # tmux reads `#` as a format and `%` as strftime's, so each is doubled (NIT 1)
    assert made[-11:] == [C(f"tmux set-environment -t ex -r {n}") for n in drop] + [
        C("tmux respawn-pane -k -c /d -t %7"), C("tmux set-option -t ex set-titles on"),
        ["tmux", "set-option", "-t", "ex", "set-titles-string", "An ##1 project at 100%%"],
        ["tmux", "rename-window", "-t", "%7", "Ex 1 (tmux)"]], made
    held = (tmp_path / "new-env").read_text().split()           # the names new-session's own environment held
    assert not set(held) & set(drop), held
    (tmp_path / "calls").unlink()
    out, made = term(tmp_path, "wezterm", "term_new ex /d", panes=[], WEZTERM_UNIX_SOCKET=str(tmp_path / "sock"))
    assert out.returncode == 0 and made == [C(W + "spawn --new-window --workspace ex --cwd /d")], (made, out.stderr)
    (tmp_path / "calls").unlink()
    out, made = term(tmp_path, "wezterm", "term_new ex /d", WEZTERM_UNIX_SOCKET="")
    assert out.returncode == 1 and "run this from a WezTerm window" in out.stderr and made == [], out.stderr


def test_a_session_is_made_on_the_projects_own_server_once_the_default_one_has_none(tmp_path):
    """notes/PLAN-TMUX-SERVERS.md, step 2: term_new past the shell function (`env ... tmux`) names the socket too, first
    call and last; while tmux's default server still holds a session of that name it makes nothing and says how to end
    it - a second set of panes, each role twice. With no socket named, that server is not asked: it is the one used."""
    own = dict(MM_PROJECT="Example", MM_TMUX_SOCKET="own")
    out, made = term(tmp_path, "tmux", "term_new ex /d", **own)
    assert out.stdout.strip() == "%7" and made[0] == C("tmux -L default has-session -t =ex"), (made, out.stderr)
    assert made[1][:6] == C("tmux -L own new-session -d -s") and all(c[:3] == C("tmux -L own") for c in made[1:]), made
    (tmp_path / "on-default").touch()
    (tmp_path / "calls").unlink()
    out, made = term(tmp_path, "tmux", "term_new ex /d", **own)
    assert out.returncode == 1 and out.stdout == "" and made == [C("tmux -L default has-session -t =ex")], made
    assert "tmux -L default kill-session -t '=ex'" in out.stderr, out.stderr
    (tmp_path / "calls").unlink()
    out, made = term(tmp_path, "tmux", "term_new ex /d; term_pane_of_pid ex $$", MM_PROJECT="Example")
    assert out.stdout.strip() == "%7" and not [c for c in made if "-L" in c], made


def test_each_call_to_tmux_ends_at_its_limit_but_the_attach(tmp_path):
    """notes/PLAN-TIMEOUT-MANAGER.md, A (Board #203 A): a stopped server held the watch for 16 hours. Its client waits,
    and has handed its output to the server: a stub that does both, so that a client killed is not enough. Each call is
    read by $(...) as the scripts read it, all at one time, and ends at the limit with nothing said."""
    from concurrent.futures import ThreadPoolExecutor
    calls_ = ["term_has ex", "term_panes ex", "term_split 3 down /d", "term_send 3 hi", "term_capture 3 -e",
              "term_capture 3 200", "term_cmd 3", "term_tag 3 role r", "term_tag_of 3 role", "term_list ex",
              "term_pane_of_pid ex $$", "term_kill ex", "term_focus 3", "term_layout ex", "term_new ex /d",
              "MM_TMUX_SOCKET=own; term_new ex /d"]
    ends_142 = {"term_has ex", "term_panes ex", "term_split 3 down /d", "term_send 3 hi", "term_capture 3 -e",
                "term_capture 3 200", "term_tag_of 3 role", "term_pane_of_pid ex $$"}

    def timed(n):
        at = tmp_path / str(n)
        (at / "bin").mkdir(parents=True)
        env = dict(stubs(at), MM_TERMINAL="tmux", SESSION="ex", MM_STATE_DIR=str(at), MM_PROJECT="Ex",
                   MM_TMUX_LIMIT="3")
        recorded = "".join(TMUX.splitlines(True)[:2])
        (at / "bin" / "tmux").write_text(recorded + "/bin/sleep 25 2>/dev/null & exec /bin/sleep 25\n",
                                         encoding="utf-8")
        t = time.monotonic()
        out = subprocess.run(["bash", "-c", f'. "{PKG}/term.sh"; said=$({calls_[n]}); rc=$?; echo "$rc:$said"'], env=env,
                             stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
        return calls_[n], time.monotonic() - t, out, calls(at)
    with ThreadPoolExecutor(5) as pool:
        for script, took, out, made in pool.map(timed, range(len(calls_))):
            rc, said = out.stdout.strip().split(":", 1)
            assert took < 20 and said == "" and len(made) == 1, (script, took, out, made)
            assert script not in ends_142 or rc == "142", (script, rc)
            assert "term_new" not in script or rc == "1", (script, rc)
            assert "SOCKET" not in script or "gave no answer" in out.stderr, out
    # the attach stays; and what tmux says, and its own exit, come through as they are
    env = dict(stubs(tmp_path), MM_TERMINAL="tmux", MM_TMUX_LIMIT="3")
    (tmp_path / "bin" / "tmux").write_text('#!/bin/sh\ncase "$*" in *attach*) /bin/sleep 5; echo attached ;; '
                                           "*) printf 'one\\ntwo'; echo why >&2; exit 3 ;; esac\n", encoding="utf-8")
    for script, want in (("term_attach ex", (0, "attached\n", "")), ("term_split 3 down /d", (3, "one\ntwo", "why\n")),
                         ("term_send '' hi", (1, "", ""))):       # no pane: tmux, not asked, would take the active one
        out = subprocess.run(["bash", "-c", f'. "{PKG}/term.sh"; {script}'], env=env, stdin=subprocess.DEVNULL,
                             capture_output=True, text=True, timeout=30)
        assert (out.returncode, out.stdout, out.stderr) == want, (script, out)


def test_a_pane_holding_a_pager_is_not_at_its_shell(tmp_path):
    """#47 (2026-12-06, pane %8): `git diff | more` stood in a pane, git had exited, and tmux's pane_current_command
    named the shell - so a start line was typed into the pager. term_cmd reads the tty's foreground process for tmux
    as for WezTerm, and the pager is that process (the verifier's probe on a private server: `less` there). Behind a
    stub tmux answering as that pane did, and conftest's ps stub answering its tty."""
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin" / "tmux").write_text('#!/bin/sh\ncase "$*" in *pane_tty*) echo /dev/stub-more ;; '
                                           "list-panes*) echo '%8 ex-builder' ;; *) echo zsh ;; esac\n",
                                           encoding="utf-8")
    (tmp_path / "bin" / "tmux").chmod(0o755)
    env = dict(os.environ, PATH=f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}", SESSION="ex")
    env.pop("MM_TERMINAL", None)
    out = subprocess.run(["bash", "-c", f'. "{PKG}/term.sh"; term_cmd %8; term_list ex'], env=env, capture_output=True,
                         text=True, stdin=subprocess.DEVNULL, timeout=30)
    assert out.stdout.splitlines() == ["more", "%8 ex-builder more"], (out.stdout, out.stderr)


def test_a_new_tmux_session_is_its_terminals_size_or_a_fixed_one_with_no_terminal(tmp_path):
    """term_new's detached session: the size of the terminal it runs from (`bash agents.sh`), tput reading it through
    stderr, its stdout a pipe inside $(...); 200x50 with no TERM, as launchd runs the watch (the log's M32: tmux refused
    `-x ""`). girsa-verifier's LOW 1 on 09d9dbe: tput's stderr sent to /dev/null read no terminal - 80x24."""
    import fcntl
    import pty
    import struct
    import termios
    run = lambda env, err: subprocess.run(["bash", "-c", f'. "{PKG}/term.sh"; term_new ex /d'], env=env, stdout=subprocess.PIPE,
                                          stderr=err, stdin=subprocess.DEVNULL, timeout=30)
    master, slave = pty.openpty()
    try:
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 150, 0, 0))     # rows, cols
        run(dict(stubs(tmp_path), MM_TERMINAL="tmux", TERM="xterm"), slave)
    finally:
        os.close(slave)
        os.close(master)
    env = dict(stubs(tmp_path), MM_TERMINAL="tmux")
    env.pop("TERM")
    run(env, subprocess.DEVNULL)
    assert [c[5:9] for c in calls(tmp_path) if c[1] == "new-session"] == [["-x", "150", "-y", "40"],
                                                                          ["-x", "200", "-y", "50"]], calls(tmp_path)


def test_wezterms_tags_are_its_sessions_file_begun_afresh_and_its_capture_joins_a_wrapped_line(tmp_path):
    """WezTerm keeps no option of a pane's own (the probe), so a pane's tags are lines of <state_dir>/panes-<session>.tsv,
    the latest of a key the one read; the file begun afresh by term_new and gone with the session (girsa-architect's
    Q2: pane ids repeat across servers - a file a server left behind gave a new pane a role not its own). And a
    capture's line as wide as its pane is joined to the next, as tmux's -J does (the measure: two 19-column panes)."""
    ex = [{"pane_id": 1, "workspace": "ex", "size": {"cols": 10}, "tty_name": "/dev/ttys-none"}]
    tags = tmp_path / "state" / "panes-ex.tsv"
    tags.parent.mkdir()                                     # term_new makes it, as its session's first step
    out, _ = term(tmp_path, "wezterm", "term_tag 1 role ex-builder; term_tag 1 role ex-verifier; term_tag 1 colour '#16a34a';"
                  " echo \"$(term_tag_of 1 role) $(term_tag_of 1 colour) [$(term_tag_of 2 role)]\"", panes=ex,
                  WEZTERM_UNIX_SOCKET="x")
    assert out.stdout.strip() == "ex-verifier #16a34a []", out.stderr
    # a file left behind, its pane ids the next session's: only the new session's tags read
    out, _ = term(tmp_path, "wezterm", "term_new ex /d >/dev/null; term_tag 0 role ex-operator; echo \"[$(term_tag_of 1 role)]\"",
                  panes=[], WEZTERM_UNIX_SOCKET="x")
    assert out.stdout.strip() == "[]" and tags.read_text(encoding="utf-8") == "0\trole\tex-operator\n", out.stderr
    term(tmp_path, "wezterm", "term_kill ex", panes=ex)
    assert not tags.exists()
    out, _ = term(tmp_path, "wezterm", "term_capture 1 200", panes=ex)
    assert out.stdout.split("\n")[:3] == ["0123456789abc", "pad       ", "end"], out.stdout


def test_agents_sh_starts_the_roles_in_a_wezterm_window_as_it_does_in_tmux(tmp_path):
    """agents.sh under the config's `terminal: wezterm`: one window spawned in the roles' workspace, its panes split
    across and down in the page's order, each tagged with its role and colour, each role's start typed into its own
    pane, the tab titled, the operator's pane focused - and no tmux call at all. Run outside a WezTerm window it stops,
    nothing spawned (girsa-architect's Q4)."""
    root = tmp_path / "p"
    cfg = write_project(root, terminal="wezterm")
    env = dict(stubs(tmp_path, panes=[]), MISHMERET_CONFIG=cfg, WEZTERM_UNIX_SOCKET=str(tmp_path / "sock"))
    out = subprocess.run(["bash", os.path.join(PKG, "agents.sh")], env=env, capture_output=True, text=True,
                         stdin=subprocess.DEVNULL, timeout=60)
    made = calls(tmp_path)
    assert out.returncode == 0 and not [c for c in made if c[0] == "tmux"], (out.stderr, made)
    W = "wezterm cli --no-auto-start "
    assert made[1] == C(W + f"spawn --new-window --workspace ex --cwd {root}"), made
    splits = [c for c in made if "split-pane" in c]
    assert splits == [C(W + f"split-pane --pane-id {i} {s} --cwd {root}")
                      for i, s in enumerate(("--right", "--bottom", "--right", "--bottom"))], splits
    order = ["ex-ui-steward", "ex-architect", "ex-operator", "ex-verifier", "ex-builder"]       # the page's order
    lines = (tmp_path / "p" / "scratch" / "state" / "panes-ex.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in dict.fromkeys(lines)]          # a start tags its pane again
    assert sorted(r for r in rows if r[1] == "role") == sorted([str(i), "role", n] for i, n in enumerate(order)), rows
    assert len([r for r in rows if r[1] == "colour" and r[2].startswith("#")]) == 5, rows
    typed = [c for c in made if "send-text" in c]           # each its pane, its start whole, one word, then its Enter
    for i, name in enumerate(order):
        mine = [t for t in typed if t[:7] == C(W + f"send-text --pane-id {i} --no-paste") and len(t) == 8]
        assert [t[7] for t in mine][-1:] == ["\r"] and [t for t in mine if f" claude --agent {name} " in t[7]], \
            (name, typed)
    assert C(W + "set-tab-title --pane-id 0 ex") in made and made[-1] == C(W + "activate-pane --pane-id 2"), made
    # outside a WezTerm window: said, and nothing spawned
    (tmp_path / "calls").unlink()
    (tmp_path / "panes.json").write_text("[]", encoding="utf-8")
    out = subprocess.run(["bash", os.path.join(PKG, "agents.sh")], env=dict(env, WEZTERM_UNIX_SOCKET=""),
                         capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
    assert out.returncode == 1 and "run this from a WezTerm window" in out.stderr, out.stderr
    assert not [c for c in calls(tmp_path) if "spawn" in c or "send-text" in c], calls(tmp_path)


def test_no_session_script_names_a_terminal_outside_term_sh():
    """girsa-architect's Q5 answer: the three scripts call no tmux or wezterm command themselves - read as the role
    guard reads a command (its mask: words in quotes, comments and heredocs' bodies are not commands)."""
    import role_guard
    for name in ("agents.sh", "agents-morning.sh", "agents-lib.sh"):
        text = open(os.path.join(PKG, name), encoding="utf-8").read()
        found = [m.group(0) for m in re.finditer(r"(?<![\w.-])(tmux|wezterm)(?![\w-])", role_guard.mask(text))]
        assert found == [], (name, found)
        # nor a background session's own commands, which are background.py's (notes/PLAN-BACKGROUND.md)
        found = re.findall(r"claude (?:--bg|attach|stop|logs|rm)\b", role_guard.mask(text))
        assert found == [], (name, found)
    assert 'term_kill() {' in open(os.path.join(PKG, "term.sh"), encoding="utf-8").read()


def test_the_first_pane_holds_no_project_config_on_a_server_another_started(tmp_path):
    """V144 LOW 1 (notes/PLAN-SESSION-FAULTS.md): a stub cannot see it. tmux's new-session makes the first pane from the
    server's global environment before any `set-environment -r` - so on a PRIVATE server (TMUX_TMPDIR its own folder,
    TMUX unset, killed at the end; never the live one) started holding the six names, term_new's first pane, made
    again, writes its own environment, and it holds none of them. A pane split after it holds none either."""
    real = shutil.which("tmux", path=os.pathsep.join(
        p for p in os.environ["PATH"].split(os.pathsep) if "stub" not in p))
    if not real:
        pytest.skip("no tmux on this machine")
    drop = ["MISHMERET_CONFIG", "MISHMERET_CONFIG_BY_SHIM", "MISHMERET_AS", "CLAUDE_CODE_AGENT", "MISHMERET_ROLE",
            "MISHMERET_WOKEN", "MISHMERET_DOOR"]
    bin_dir, home = tmp_path / "bin", tmp_path / "home"
    tmpdir = tempfile.mkdtemp(prefix="mmt-")        # short: a socket's path holds at most 104 bytes on macOS
    for d in (bin_dir, home):
        d.mkdir()
    os.symlink(real, bin_dir / "tmux")
    env = {k: v for k, v in os.environ.items() if k != "TMUX"}
    env.update(PATH=f"{bin_dir}{os.pathsep}/usr/bin:/bin", TMUX_TMPDIR=str(tmpdir), HOME=str(home), SHELL="/bin/sh",
               TERM="dumb", ENV="", **{n: "other" for n in drop})
    tmux = lambda *a: subprocess.run(["tmux", *a], env=env, capture_output=True, text=True, timeout=20,
                                     stdin=subprocess.DEVNULL)
    try:
        assert tmux("new-session", "-d", "-s", "other-project").returncode == 0     # the server another project started
        out = subprocess.run(["bash", "-c", f'. "{PKG}/term.sh"; term_new ex "{tmp_path}"'], env=env,
                             capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
        first = out.stdout.strip()
        assert out.returncode == 0 and first.startswith("%"), (out.returncode, out.stderr)
        second = tmux("split-window", "-t", first, "-P", "-F", "#{pane_id}").stdout.strip()
        for pane in (first, second):
            written = tmp_path / f"env{pane[1:]}"
            # the names alone: the values hold the reviewer's keys, and this file outlives the run (#2116)
            tmux("send-keys", "-t", pane, "-l",
                 f"awk 'BEGIN {{ for (k in ENVIRON) print k }}' > {written}.tmp && mv {written}.tmp {written}")
            tmux("send-keys", "-t", pane, "Enter")
            for _ in range(40):
                if written.exists():
                    break
                time.sleep(0.25)
            names = set(written.read_text().splitlines())
            assert "PATH" in names and not names & set(drop), (pane, sorted(names & set(drop)))
        _each_projects_session_titles_the_terminal_and_names_its_window(env, tmp_path)   # the same private server
    finally:
        tmux("kill-server")
        shutil.rmtree(tmpdir, ignore_errors=True)


def _each_projects_session_titles_the_terminal_and_names_its_window(env, tmp_path):
    """notes/PLAN-WINDOW-TITLE.md item 2, on the private tmux server of the test above (its skip when no tmux):
    term_new's session titles the terminal with its project's full name (tmux's set-titles, `#` and `%` read
    literally) and names its window "<nickname> (tmux)", kept while a program runs in it. Two projects share one
    server, as ours do (the verifier's LOW 1): each session keeps its own, and the server's global set-titles stays
    off, its string not either project's."""
    tmux = lambda *a: subprocess.run(["tmux", *a], env=env, capture_output=True, text=True, timeout=20,
                                     stdin=subprocess.DEVNULL).stdout.strip()
    made = {}
    for session, project, nickname in (("a", "project-a #1 at 100%", "A"), ("b", "project-b", "B")):
        out = subprocess.run(["bash", "-c", f'. "{PKG}/term.sh"; term_new {session} "{tmp_path}"'],
                             env=dict(env, MM_PROJECT=project, MM_NICKNAME=nickname), capture_output=True,
                             text=True, timeout=30, stdin=subprocess.DEVNULL)
        assert out.returncode == 0 and out.stdout.strip().startswith("%"), (out.returncode, out.stderr)
        made[session] = (out.stdout.strip(), project, nickname)
    tmux("send-keys", "-t", made["a"][0], "-l", "sleep 5")
    tmux("send-keys", "-t", made["a"][0], "Enter")
    time.sleep(1)
    for session, (pane, project, nickname) in made.items():
        assert tmux("show-options", "-v", "-t", session, "set-titles") == "on", session
        assert tmux("display-message", "-p", "-t", pane, "#{T:set-titles-string}") == project, session
        assert tmux("display-message", "-p", "-t", pane, "#W|#{automatic-rename}") == f"{nickname} (tmux)|0", session
    assert tmux("show-options", "-gv", "set-titles") == "off"
    assert tmux("show-options", "-gv", "set-titles-string") not in {p for _, p, _ in made.values()}
