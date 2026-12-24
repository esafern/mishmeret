#!/usr/bin/env python3
"""A finished session is cleared, exited and started again in its pane - no hand step (the reviewer, 2026-11-10, the
first project's Board #183: "during the day I want to clear a session after landing, then exit and start a new one";
then "add finish-and-exit": after that command's sentence it is cleared and exited and nothing is started). Runs on
Stop (the project's .claude/settings.json).

When the turn's last message ends with a closing sentence (role_usage.closing, the rule's one home) and this is the
session of a role with a pane, running in one of the config's terminal (its pane variable, config.TERMINALS: tmux's
TMUX_PANE, WezTerm's WEZTERM_PANE), it starts `agents.sh --next ROLE PANE [exit]` detached and
returns. Every rule about what is then typed is that script's: only the pane agents.sh gave the role, and never while
a night run is going. A finish with a step undone ends with what is left, not with a sentence, and is left alone.

The message is the hook's own `last_assistant_message`: measured on Claude Code 2.1.322, the transcript does not yet
hold it when Stop runs. Silent always; never blocks.

ONE CLOSE PER PANE (notes/PLAN-SECOND-CLOSE.md; #1110: a ring inside a close's pause, a second closing sentence, and
the second close cleared the session the first had started): before it starts the close, the hook writes
`<state_dir>/closing/<pane>` - "<session> <token>", whole (a temporary file renamed over it), the folder made first -
and hands the close its token (MM_CLOSE_TOKEN). The close acts only while the file holds its token: a later close's
line replaces it, and board_hook.py removes it at a prompt of that session or a start in that pane. The close never
removes it. A write that fails is said in next.log, and no close is started.

A FENCED ROLE (the config's `fence.roles`; notes/PLAN-FENCE.md, item 13) writes its close file alone, the message in it,
and starts nothing: the watch puts the message in the history and starts the close (`--take`), within a minute. A prompt
in that minute removes the file, as it stands any close down, and that message is then in no history.

THE HISTORY (message #74; notes/PLAN-TIME-AND-CORNERS.md, item 11): every role's finish - a closing sentence, a pane
or not - appends its whole closing message to `<state_dir>/history/<role>.md` under "## <date> <HH:MM> - session
<id>", the id the Board's finished row carries; not committed (a hook commits nothing). The Board's server serves a
session's sections (`section`) as plain text. Its home is the config's root: the main clone for every role agents.sh
starts; a session started by hand in a worktree writes that worktree's, which the page does not read."""
import json
import os
import re
import subprocess
import sys
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)   # config.py and role_usage.py are beside it
import config  # noqa: E402
import role_sessions  # noqa: E402
import role_usage  # noqa: E402


def history_file(role):
    """The role's history file, or None: no state_dir (no sessions part), or a name that is no config role."""
    cfg = config.load()
    if role not in config.role_names() or "state_dir" not in cfg or not cfg["state_dir"]:  # get() raises on an absent part
        # (V84 LOW 1)
        return None
    return os.path.join(config.expand(cfg["state_dir"]), "history", f"{role}.md")


def keep(role, sid, message):
    path = history_file(role)
    if not path or not sid or not re.fullmatch(r"[\w-]+", sid):
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(f"## {time.strftime('%Y-%m-%d %H:%M')} - session {sid}\n\n{message.strip()}\n\n")


HEADER = r"(?m)^## (\d{4}-\d\d-\d\d \d\d:\d\d) - session ([\w-]+)$"     # a section's first line, as keep() writes it


def _read(role):
    path = history_file(role)
    if not path or not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def section(role, sid):
    """Every section of session `sid` in the role's history, as text; None when there is none."""
    if not sid:
        return None
    text = _read(role)
    heads = list(re.finditer(HEADER, text))
    found = [text[h.start():(heads[i + 1].start() if i + 1 < len(heads) else len(text))]
             for i, h in enumerate(heads) if h.group(2) == sid]
    return "".join(found).strip() + "\n" if found else None


def sessions(role):
    """The sessions the role's history has a section for (the page draws "whole message" for those alone, #117)."""
    return sorted({sid for _, sid in re.findall(HEADER, _read(role))})


def fenced(role):
    cfg = config.load()
    return "fence" in cfg and role in cfg["fence"].get("roles", ())


def place_of(role, sid):
    """Where the close of session `sid` is done: its pane, by the config's terminal's variable, or None. In a project
    with `background` (notes/PLAN-BACKGROUND.md, item 5) the session's own `kind` says it first: a background session is
    at `bg.<role>`, agents.sh's name for that, and its pane variable may be another role's, held by whoever started the
    process that such sessions share. A second session of the role has another name and is closed by hand."""
    cfg = config.load()
    if cfg.get("background"):
        try:
            row = next((r for r in role_sessions.running() if sid and r.get("sessionId") == sid), {})
        except role_sessions.Unreadable as e:
            _logged(role, f"its session could not be found ({e}) - no close started")
            return None
        if row.get("kind") == "background":
            return f"bg.{role}" if row.get("name") == role else None
    return os.environ.get(config.TERMINALS[cfg.get("terminal", "tmux")])


def close_file(pane, role=None):
    """The pane's close file, `<state_dir>/closing/<pane>`; None with no state_dir or a pane name that is no plain
    word (tmux's %3, WezTerm's 3). A fenced role's is in the folder it can write, `closing/<role>/<pane>`, "-" for no
    pane."""
    cfg = config.load()
    own = [role] if fenced(role) else []
    pane = pane or ("-" if own else "")
    if "state_dir" not in cfg or not cfg["state_dir"] or not re.fullmatch(r"[\w%.-]+", pane):
        return None
    return os.path.join(config.expand(cfg["state_dir"]), "closing", *own, pane)


def begin_close(pane, sid, role=None, message=""):
    """The pane's close is this one: "<sid> <token>" written whole over what was there (renamed over it, so a close
    reading each second never reads half a line), its folder made first; a fenced role's `message` after it. -> the
    token."""
    path = close_file(pane, role)
    if not path:
        raise OSError(f"no close file for pane {pane!r}")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    token = uuid.uuid4().hex
    part = f"{path}.{token}.part"
    with open(part, "w", encoding="utf-8") as fh:
        fh.write(f"{sid or '-'} {token}\n{message}")
    os.replace(part, path)
    return token


def _logged(role, text):
    """A line of next.log, as agents.sh's `say` writes it; nothing when it cannot be written."""
    try:
        path = os.path.join(config.expand(config.load()["state_dir"]), "next.log")
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {role}: {text}\n")
    except (config.ConfigError, KeyError, TypeError, OSError):
        pass


def start_close(role, pane, token, said):
    subprocess.Popen(["bash", os.path.join(HERE, "agents.sh"), "--next", role, pane] + ["exit"] * (said == "exit"),
                     start_new_session=True,    # its own session: it outlives the session it exits
                     env=dict(os.environ, MM_CLOSE_TOKEN=token),
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def take(role, path, live, pane):
    """THE WATCH'S HALF OF A FENCED ROLE'S FINISH (notes/PLAN-FENCE.md, item 13): its close file `path` read once - its
    first line kept in `closing/<role>.taken`, which no role writes - its message put in the history, and the close
    started in `pane` where the session is `live`: both the watch's own finding, as the role is the folder's name."""
    # the role writes this file: a link in its place is an error, and a pipe is not waited on and reads as nothing
    with open(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), encoding="utf-8", errors="replace") as fh:
        first, _, message = fh.read(1 << 20).partition("\n")
    with open(os.path.dirname(path) + ".taken", "a", encoding="utf-8") as fh:
        fh.write(first + "\n")
    sid, _, token = first.partition(" ")
    said = role_usage.closing(message)
    if not said or not re.fullmatch(r"[0-9a-f]{32}", token):
        raise ValueError(f"{path} holds no finish")
    keep(role, sid.strip("-"), message)
    if pane and sid == live:          # a second session of the role is closed by hand, as today
        start_close(role, pane, token, said)


def main():
    if sys.argv[1:2] == ["--take"]:
        return take(*sys.argv[2:])
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    message = data.get("last_assistant_message") if isinstance(data, dict) else None
    said = role_usage.closing(message) if isinstance(message, str) else None
    role = config.session_role()
    try:
        if said and fenced(role):          # all that it may write; the watch does the rest within a minute (take)
            begin_close(place_of(role, data.get("session_id")), data.get("session_id"), role, message)
            return
        if said:
            keep(role, data.get("session_id"), message)
    except (config.ConfigError, OSError):
        pass
    try:
        if not said or role not in config.role_names(tmux=True):
            return
        pane = place_of(role, data.get("session_id"))
        if not pane:
            return
    except config.ConfigError:
        return
    try:
        token = begin_close(pane, data.get("session_id"))
    except (config.ConfigError, OSError) as e:
        _logged(role, f"its close file could not be written ({type(e).__name__}: {e}) - no close started; type /clear "
                      f"and /exit in its pane, then: bash agents.sh")
        return
    start_close(role, pane, token, said)


if __name__ == "__main__":
    main()
