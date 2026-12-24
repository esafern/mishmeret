#!/usr/bin/env python3
"""Tokens per role per day, and each role's compactions (Q&A #56 ideas 3 and 4; the reviewer, 2026-10-25: "1. 2. 3. 4.
5. go"). pi's session files are read beside them by `_parse_pi` (notes/PLAN-PI-PIECE2.md). Read from the project's
session transcripts (<claude_projects>/<the project tree's path>/*.jsonl): a transcript's
role is its `agent-name` record, its subagents' transcripts sit in <session>/subagents/, an API call counts once (by
message id) on the local date of its timestamp, and a compaction is a `compact_boundary` record. `weighted` puts the
token kinds on one scale at their relative list prices on one model - input 1, cache write 2 (one-hour cache) or 1.25
(five-minute), cache read 0.1, output 5 - so roles compare; subagents are kept by model, since a Haiku or Sonnet token costs less (C).

    python3 role_usage.py [YYYY-MM-DD]      # the table, for that day (default today)

Each transcript is parsed again only when its size or mtime changed. Needs only Python's standard library."""
import argparse
import bisect
import functools
import glob
import json
import os
import re
import stat
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config  # noqa: E402

WEIGHTS = {"inp": 1, "cw": 2, "cw5": 1.25, "cr": 0.1, "out": 5}   # cw the one-hour cache's write, cw5 the five-minute's
_CACHE = {}   # path: ((size, mtime), parsed)


def project_dir():
    """Claude Code's transcripts folder for the project's tree (the config's root, so each worktree its own), under the
    config's claude_projects; MISHMERET_TRANSCRIPTS names the folder itself (a test's). None where the config gives
    Claude Code no folder (a project whose roles all run pi, or one with no sessions part: #123)."""
    if os.environ.get("MISHMERET_TRANSCRIPTS"):
        return os.environ["MISHMERET_TRANSCRIPTS"]
    cfg = config.load()
    return config.transcripts(config.root()) if "claude" in (cfg["transcripts"] if "transcripts" in cfg else {}) \
        else None


def transcript(session_id, role=None, any_tree=False):
    """The path of the transcript of a session of `role` (or ROLE-<n>) in this project, or None - the one place the
    Board finds it (girsa-verifier, 2026-10-26, LOW 3): in the reviewer's folder, then in that role's home and no
    other's (the architect's condition 33). Without a role, in the reviewer's folder alone."""
    found = session_id and claude_files(f"{glob.escape(os.path.basename(str(session_id)))}.jsonl", any_tree, role)
    return found[0] if found else None


@functools.lru_cache       # main_clone asks git, 10 ms, and the page looks for a transcript many times
def _homes_at(state_dir, root):
    return os.path.join(config.expand(state_dir, config.main_clone(root)), "homes")


def _homes():
    """The folder of the roles' homes, or None in a project with no sessions part (#123)."""
    cfg = config.load()
    return _homes_at(cfg["state_dir"], config.root()) if "state_dir" in cfg else None


def home_role(path):
    """The role in whose own home `path` is, or None."""
    homes = _homes()
    return path[len(homes) + 1:].split(os.sep)[0] if homes and path.startswith(homes + os.sep) else None


def whose(path, named):
    """`named`, the role or ROLE-<n> that a session file names, or None where the file lies in another role's home. A
    HOME IS ITS ROLE'S TO WRITE, so a file there counts for no other (the architect's condition 33)."""
    import role_sessions
    home = home_role(path)
    return named if home is None or named == role_sessions.address(home, named) else None


def _plain(path):
    """Whether a session file can be read as one: no link, folder or pipe under its name."""
    try:
        return stat.S_ISREG(os.lstat(path).st_mode)
    except OSError:
        return False


EVERY = object()        # every role's; never a string, which a session's name could be


def _files(runner_folder, theirs, tree, name, role):
    """One runner's session files by the pattern `name`, of sessions started in `tree`: `theirs`, the reviewer's folder,
    first, then the homes of the roles that have one (fence.py; condition 26) - each role's for EVERY, else `role`'s."""
    import board
    mine, homes = "*" if role is EVERY else glob.escape(board.address_role(role) or ""), _homes()
    folders = [glob.escape(theirs)] + ([os.path.join(glob.escape(homes), mine, runner_folder)] if mine and homes else [])
    return [p for f in folders for p in glob.glob(os.path.join(f, tree, name))]


def claude_files(name="*.jsonl", any_tree=False, role=EVERY, plain=True):
    """Claude Code's transcripts by the pattern `name`: the project's tree's, or any's; every role's, or `role`'s. Not
    `plain`: whatever has such a name, for the guard, since Claude Code follows a link."""
    folder = project_dir()
    if not folder:
        return []
    theirs, tree = os.path.split(folder)
    found = _files("projects", theirs, "*" if any_tree else glob.escape(tree), name, role)
    return [p for p in found if _plain(p)] if plain else found


def or_else(empty):
    """A reader of one session file, said on stderr and `empty` where it fails: what a role writes in its own file stops
    no reader of the others'."""
    def wrap(read):
        @functools.wraps(read)
        def safe(*a, **kw):
            try:
                return read(*a, **kw)
            except Exception as e:  # noqa: BLE001 (a file can hold anything)
                print(f"role_usage: {read.__name__} {a[0]!r}: {type(e).__name__}: {e}", file=sys.stderr)
                return empty
        return safe
    return wrap


def _pi(session_id):
    """The running pi session's presence row (role_sessions.pi_row), or None - not pi's, not running, or not read."""
    import role_sessions
    try:
        return role_sessions.pi_row(session_id)
    except role_sessions.Unreadable:
        return None


def tail_records(path, nbytes):
    """A transcript's main-chain records (dicts; subagents' sidechain records left out) in its last `nbytes`, newest
    first; a line that does not parse (the first, cut by the seek) is skipped."""
    with open(path, "rb") as fh:
        fh.seek(max(0, os.path.getsize(path) - nbytes))
        lines = fh.read().decode("utf-8", "replace").splitlines()
    for line in reversed(lines):
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if isinstance(rec, dict) and not rec.get("isSidechain"):
            yield rec


USAGE_KEYS = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")


def last_call(path, tail=4 * 1024 * 1024):
    """(time, context tokens) of a transcript's newest main-chain API call, or None - the one reader the status line
    and the night run share (the audit's item 9: three copies, which disagreed; the keep-alive check, a third, is
    retired). A record whose usage is all zeros is no call - a usage-limit or error notice Claude Code wrote itself -
    and is passed over: taken as the last call, it hid the corner's context."""
    for rec in tail_records(path, tail):
        u = (rec.get("message") or {}).get("usage") if rec.get("type") == "assistant" else None
        ctx = sum(u.get(k) or 0 for k in USAGE_KEYS) if isinstance(u, dict) else 0
        if not ctx:
            continue
        try:
            return datetime.fromisoformat(rec["timestamp"].replace("Z", "+00:00")), ctx
        except (KeyError, ValueError, AttributeError):
            return None
    return None


def synthetic_after(path, since, tail=256 * 1024):
    """The text of a transcript's newest assistant record when Claude Code wrote it itself, no call made (model
    `<synthetic>`: a usage-limit or error notice), at or after `since` (epoch seconds) - else None. A /land so answered
    is no landing (2026-10-30 and 10-31: the night run's /land answered "You've hit your weekly limit", then read as
    landed and asked to report back)."""
    for rec in tail_records(path, tail):
        if rec.get("type") != "assistant":
            continue
        m = rec.get("message") or {}
        try:
            when = datetime.fromisoformat(rec["timestamp"].replace("Z", "+00:00")).timestamp()
        except (KeyError, ValueError, AttributeError):
            return None
        if m.get("model") != "<synthetic>" or when < since:
            return None
        blocks = m.get("content") if isinstance(m.get("content"), list) else []
        return " ".join(b.get("text", "") for b in blocks if isinstance(b, dict)).strip() or "(no text)"
    return None


# THE TWO CLOSING SENTENCES a project's finish commands end with (the reviewer, 2026-11-10: "during the day I want to
# clear a session after landing, then exit and start a new one"; "add finish-and-exit and have the night run use
# that"): what is done after each - both are cleared and exited; "again" is then started again in its pane.
CLOSING = {"The session is ready to clear.": "again", "The session is ready to clear and exit.": "exit"}


def closing(text):
    """What a message's closing sentence asks for, "again" or "exit" - or None. THE SENTENCE ITSELF, whole, as the
    message's last line, its emphasis stripped - never the phrase anywhere (girsa-verifier, 2026-10-11, on f4f82233: "I
    am not ready to clear yet ...", or a message quoting the rule, matched it). The rule's one home: the Stop hook
    (finish_hook.py) asks it of the turn's last message, the night run (said_closing) of a transcript."""
    lines = [line for line in (text or "").splitlines() if line.strip()]
    return CLOSING.get(re.sub(r"[*_`]", "", lines[-1]).strip()) if lines else None


def said_closing(path, tail=4 * 1024 * 1024):
    """closing() of the last thing in a transcript, when that is the session's own message - a prompt put to it after
    its last words, and it has not said so (the reviewer, 2026-10-11, Board #12: "If the last thing in an agent's
    transcript is landed or ready to clear, don't wait for it to be idle")."""
    for rec in tail_records(path, tail):
        if rec.get("type") not in ("user", "assistant") or rec.get("isMeta"):
            continue
        c = (rec.get("message") or {}).get("content")
        blocks = [{"type": "text", "text": c}] if isinstance(c, str) else (c if isinstance(c, list) else [])
        text = " ".join(b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("type") == "text")
        if rec["type"] == "user":
            if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in blocks) or not text.strip():
                continue        # a tool's answer, not a prompt
            return None
        if text.strip():
            return closing(text)
    return None


def last_words(path, tail=4 * 1024 * 1024):
    """The text of a transcript's last message of the session's own, or "" - none, or no transcript (the record of a
    session that ended without its closing sentence, notes/PLAN-RELATIONSHIPS.md step 1)."""
    try:
        for rec in tail_records(path, tail):
            c = (rec.get("message") or {}).get("content") if rec.get("type") == "assistant" else None
            text = "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text") \
                if isinstance(c, list) else ""
            if text.strip():
                return text.strip()
    except OSError:
        pass
    return ""


@or_else(False)
def turn_ended(session_id, role=None, tail=256 * 1024):
    """True when the last turn of a session of `role` has ended - its transcript's last main-chain record is the turn's
    closing `system` record (`turn_duration`), with no prompt or answer after it - else False, unknown included
    (A WRONG VALUE IS WORSE THAN A "?"). `claude agents` calls a session busy while a background task of its own runs (a `board.py wait`, a watcher loop), though its
    turn has ended (the reviewer, 2026-10-26: "ui says working in the title bar but idle in the body"). A session run by
    pi has no such transcript: its presence says (notes/PLAN-PI-FIRST-CLASS.md, item 3). A COMPACTION'S SUMMARY IS NO
    TURN (notes/PLAN-MISSED-RING.md): an idle compaction writes it, a `user` record, after the turn's end - read as a
    turn, a session with a background wait read busy for hours and the watch rang nothing into it (the first project's
    girsa-builder, 2026-12-16); passed over, the walk reads what came before the compaction. A WALK THAT RUNS OUT reads
    4 MB, as the module's other tail readers do: the files a compaction attaches again after its summary ran past 256 KB
    in 12 of 73 idle compactions on the record (mishmeret-verifier's MEDIUM 1 on 46e6004)."""
    path = transcript(session_id, role)
    if not path:
        row = _pi(session_id)
        return bool(row) and row.get("status") == "idle"
    for size in (tail, 4 * 1024 * 1024):
        for rec in tail_records(path, size):
            if rec.get("isCompactSummary"):
                continue
            if rec.get("type") in ("user", "assistant"):
                return False
            if rec.get("type") == "system" and rec.get("subtype") == "turn_duration":
                return True
        if os.path.getsize(path) <= size:
            break
    return False


# A PROMPT, AS A ROLE'S POLICY READS IT (notes/PLAN-RELATIONSHIPS.md step 2): another session's message, or typed; a
# KEEP-ALIVE is a message whose text begins with the word KEEPALIVE (retired by Board #38 A: the guard and board.send
# refuse one; the record keeps 1,036, so the readers still skip them), and a background task's notice is Claude Code's
# own - neither is work
PING = re.compile(r"\s*KEEPALIVE\b")
NOTICE = "<task-notification>"
# A CPU-WATCH NOTICE'S RING (notes/PLAN-CPU-WATCH.md; mishmeret-verifier's NOTE 2 on the plan): board.rings types
# "the watch (not the reviewer): notice #N for you - ..."; its turn is no work and no request, as a keep-alive's
NOTICE_RING = "notice #"
RUNG_NOTICE = re.compile(r"\s*the watch \(not the reviewer\): " + re.escape(NOTICE_RING) + r"\d+ for you")


def _prompt(rec):
    """A record's prompt text - a user record's own words or another session's message - or None (a tool's answer, a
    meta record, a compaction's summary)."""
    if rec.get("type") != "user" or rec.get("isCompactSummary"):
        return None
    c = (rec.get("message") or {}).get("content")
    blocks = [{"type": "text", "text": c}] if isinstance(c, str) else (c if isinstance(c, list) else [])
    if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in blocks):
        return None
    text = "\n".join(b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("type") == "text")
    if not text.strip() or (rec.get("isMeta") and "cross-session-message" not in text):
        return None
    return text


def is_ping(text):
    """True when a prompt is a keep-alive: its message's text (after Claude Code's cross-session header) begins KEEPALIVE."""
    body = re.sub(r"(?s)^.*?<cross-session-message[^>]*>", "", text, count=1)
    return bool(PING.match(body))


@or_else(None)
def last_work_end(session_id, role=None, tail=4 * 1024 * 1024):
    """When the session's last turn that was not a KEEPALIVE's answer ended, as an aware datetime - the finish clock
    (girsa-verifier's MEDIUM 1 on the plan: a ping's turn had restarted it) - or None: in a turn now, or not read. A
    session run by pi: when its presence turned idle (pi_guard.ts; no keep-alive reaches it, so every turn is work)."""
    path = transcript(session_id, role)
    if not path:
        row = _pi(session_id)
        if row and row.get("status") == "idle" and isinstance(row.get("idleSince"), (int, float)):
            return datetime.fromtimestamp(row["idleSince"] / 1000, tz=timezone.utc)
        return None
    end = None
    for rec in tail_records(path, tail):
        if rec.get("type") == "system" and rec.get("subtype") == "turn_duration":
            end = end or rec.get("timestamp")
            continue
        text = _prompt(rec)
        if text is None:
            continue
        if end is None:
            return None                     # a prompt after the last turn's end: in a turn
        if not (is_ping(text) or RUNG_NOTICE.match(text)):
            break                           # the turn that ended at `end` was work
        end = None                          # a ping's or a notice's turn: the one before it
    try:
        return datetime.fromisoformat(end.replace("Z", "+00:00")) if end else None
    except ValueError:
        return None


def finishes():
    """(names, first lines): the forms of the config's night.finish_command and finish_exit_command a prompt takes -
    typed into Claude Code, recorded as `<command-name>/x</command-name>`; and as pi expands it, the text of the
    project's .claude/commands/x.md, known by its first line (V115 MEDIUM 1)."""
    night = config.load().get("night") or {}
    names = {night[k] for k in ("finish_command", "finish_exit_command") if night.get(k)}
    firsts = set()
    for name in names:
        try:
            with open(os.path.join(config.root(), ".claude", "commands", name.lstrip("/") + ".md"),
                      encoding="utf-8") as fh:
                body = re.sub(r"(?s)^---\n.*?\n---\n", "", fh.read()).strip()
        except OSError:
            continue
        if body:
            firsts.add(body.splitlines()[0])
    return names, firsts


def _kind(text, fin):
    """A prompt reaching a role whose turn has ended: "ping", "finish" or "notice" - none a request - else "work"."""
    tag = re.search(r"<command-name>(.*?)</command-name>", text)
    if is_ping(text):
        return "ping"
    if (tag.group(1).strip() if tag else text.strip()) in fin[0] or text.strip().split("\n")[0] in fin[1]:
        return "finish"
    return "notice" if NOTICE in text or RUNG_NOTICE.match(text) else "work"


def _when(ts):
    """A record's time, or None: also for one with no offset, which cannot be sorted among the others."""
    try:
        t = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None
    return t if t.tzinfo else None


@or_else((None, [], []))
def _claude_requests(path, fin):
    """(role, [request when], [working turn's end when]) of a Claude Code transcript (request_waits)."""
    role, ended, kind, whens, ends = None, True, "work", [], []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if '"turn_duration"' not in line and '"user"' not in line and role is not None:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            role = role or rec.get("agentSetting") or rec.get("agentName")
            if rec.get("isSidechain"):
                continue
            t = _when(rec.get("timestamp"))
            if rec.get("type") == "system" and rec.get("subtype") == "turn_duration":
                ended = True
                if role and t and kind in ("work", "notice"):
                    ends.append(t)
                continue
            text = _prompt(rec)
            if text is None or t is None:
                continue
            if ended:
                kind = _kind(text, fin)
                if role and kind == "work":
                    whens.append(t)
            ended = False
    return role, whens, ends


@or_else((None, [], []))
def _pi_requests(path, fin=((), ())):
    """(role, [request when], [working turn's end when]) of a pi session file (notes/PLAN-PI-PIECE2.md, item 3). A
    request: a user message whose nearest message above it in the tree (by parentId, past the entries that are no
    message - a cache warming, a compaction) is an assistant's that ended its turn (stopped by "stop", "aborted" or
    "error") or the system prompt, or that has none, and not a finish command (_kind). A user message under a tool's
    result was typed into a running turn: no request. A turn's end: an assistant message that ended it, unless the turn
    it ends was asked by a finish command - its request the nearest request above it."""
    role, by_id = None, {}
    for e in _entries(path):
        if e.get("type") == "session_info":
            role = role or e.get("name") or None
        by_id[e.get("id")] = e

    def msg(e):
        return (e or {}).get("message") if isinstance((e or {}).get("message"), dict) else {}

    def text(e):
        c = msg(e).get("content")
        return c if isinstance(c, str) else "\n".join(b.get("text", "") for b in c or () if isinstance(b, dict))

    def above(e):                           # the nearest message above an entry, past the entries that are none
        up, seen = by_id.get(e.get("parentId")), set()
        while up is not None and up.get("type") != "message" and id(up) not in seen:
            seen.add(id(up))
            up = by_id.get(up.get("parentId"))
        return up

    def ends_turn(e):
        return msg(e).get("role") == "assistant" and msg(e).get("stopReason") in ("stop", "aborted", "error")

    asked = {}                              # a request's id: its kind
    for e in by_id.values():
        if e.get("type") != "message" or msg(e).get("role") != "user" or not e.get("timestamp"):
            continue
        up = above(e)
        if up is None or msg(up).get("role") == "system" or ends_turn(up):
            asked[e.get("id")] = _kind(text(e), fin)
    whens, ends = [], []
    for e in by_id.values():
        t = _when(e.get("timestamp"))
        if t and asked.get(e.get("id")) == "work":
            whens.append(t)
        elif t and e.get("type") == "message" and ends_turn(e):
            up, seen = above(e), set()
            while up is not None and up.get("id") not in asked and id(up) not in seen:
                seen.add(id(up))
                up = above(up)
            if asked.get((up or {}).get("id")) not in ("finish", "ping"):
                ends.append(t)
    return role, whens, ends


WAIT_DAY, MIN_WAITS = 12 * 3600, 10     # a wait of 12 hours or more is the night's; under ten waits, no percentile


def request_waits():
    """{role: [its idle waits, whole seconds, sorted]} over every transcript of the project, Claude Code's and
    pi's pooled (notes/PLAN-IDLE-LIMIT.md; mishmeret-architect's condition 3, Board #37 A): for each request after the
    role's first, from the latest end of a working turn after the request before it, to it - what the finish clock
    counts (board.due: now - last_work_end). A request: a prompt reaching the role when its turn has ended, neither a
    KEEPALIVE, a background task's notice, nor a finish command. A working turn: one not asked by a KEEPALIVE or a finish
    command, so a wait the limit cut short is read whole, into the next session (V115 MEDIUM 1). Waits of WAIT_DAY or
    more are left out. Measured, notes/PLAN-RELATIONSHIPS.md: 17 s over two projects' folders, so kept once a day."""
    reqs, ends, fin = {}, {}, finishes()
    for path, reader in [(p, _claude_requests) for p in claude_files()] + [(p, _pi_requests) for p in pi_files()]:
        role, ts, es = reader(path, fin)
        role = whose(path, role)
        if role and (ts or es):
            reqs.setdefault(role, []).extend(ts)
            ends.setdefault(role, []).extend(es)
    out = {}
    for role, ts in reqs.items():
        ts.sort()
        es = sorted(ends.get(role, ()))
        waits = []
        for a, b in zip(ts, ts[1:]):
            i = bisect.bisect_left(es, b) - 1
            if i >= 0 and es[i] >= a and (b - es[i]).total_seconds() < WAIT_DAY:
                waits.append(int((b - es[i]).total_seconds()))
        out[role] = sorted(waits)
    return out


def percentile_wait(waits, p):
    """The p-th percentile of sorted `waits` by nearest rank, in integers (condition 4; V115 NIT 4), or None under
    MIN_WAITS."""
    return waits[-(-p * len(waits) // 100) - 1] if len(waits) >= MIN_WAITS else None


def _no_errors():
    return {"api": 0, "hook": 0, "refused": 0, "tool": 0}


def _blank():
    return {"calls": 0, "inp": 0, "cw": 0, "cw5": 0, "cr": 0, "out": 0}


def _count(t, inp, cw, cw5, cr, out):
    if not all(0 <= n < 10 ** 12 for n in (inp, cw, cw5, cr, out)):      # Infinity, NaN: the weighing would stop
        raise ValueError("a number of tokens that no call spends")
    t["calls"] += 1
    t["inp"] += inp
    t["cw"] += cw
    t["cw5"] += cw5
    t["cr"] += cr
    t["out"] += out


def _day(ts):
    """The local date of an ISO timestamp, or None."""
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d")
    except (AttributeError, ValueError):
        return None


def _entries(path):
    """A pi session file's entries (dicts), in file order; a line that does not parse is skipped."""
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if isinstance(e, dict):
                yield e


class _Read(tuple):
    """A session file's (role, days), unpacked as before - the day sums' callers and tests unchanged - and its
    `timeline` beside it (notes/PLAN-MISS-ROWS.md design 4): {"compactions": [epoch], "calls": [(epoch, model)]}, each
    counted call and compaction as the day sums count it."""
    def __new__(cls, role, days, timeline):
        read = super().__new__(cls, (role, days))
        read.timeline = timeline
        return read


def _epoch(ts):
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
    except (AttributeError, ValueError):
        return None


@or_else(_Read(None, {}, {"compactions": [], "calls": []}))
def _parse_pi(path):
    """_parse's shape for one pi session file (notes/PLAN-PI-PIECE2.md, item 1; mishmeret-architect's conditions 1, 4-6):
    its role the `session_info` entry's name; a call every entry carrying a usage object - an assistant message's, a
    `usage` entry's of any kind (pi's cache warming), a compaction's, a branch summary's - once per line, on every branch
    of the tree (a call on a branch left by /tree was spent all the same); its cache write split by its own field,
    cacheWrite1h the one-hour cache's; an API error an assistant message stopped by "error"; a tool's failure a
    toolResult message marked isError."""
    role, days, timeline = None, {}, {"compactions": [], "calls": []}
    for e in _entries(path):
        if e.get("type") == "session_info":
            role = role or e.get("name") or None
            continue
        day = _day(e.get("timestamp"))
        if day is None:
            continue
        d = days.setdefault(day, {"main": _blank(), "compactions": 0, "models": {}, "errors": _no_errors()})
        m = e.get("message") if isinstance(e.get("message"), dict) else {}
        if e.get("type") == "compaction":
            d["compactions"] += 1
            timeline["compactions"].append(_epoch(e.get("timestamp")))
        if m.get("role") == "assistant" and m.get("stopReason") == "error":
            d["errors"]["api"] += 1
        if m.get("role") == "toolResult" and m.get("isError"):
            d["errors"]["refused" if "refused by the role guard" in json.dumps(m.get("content")) else "tool"] += 1
        u = m.get("usage") if e.get("type") == "message" else e.get("usage")
        if not isinstance(u, dict):
            continue
        h = u.get("cacheWrite1h") or 0
        timeline["calls"].append((_epoch(e.get("timestamp")), m.get("model") or e.get("model") or "?"))
        for t in (d["main"], d["models"].setdefault(m.get("model") or e.get("model") or "?", _blank())):
            _count(t, u.get("input") or 0, h, (u.get("cacheWrite") or 0) - h, u.get("cacheRead") or 0,
                   u.get("output") or 0)
    return _Read(role, days, timeline)


@or_else(_Read(None, {}, {"compactions": [], "calls": []}))
def _parse(path):
    """(role or None, {date: {"main": totals, "compactions": n}}, {date: {model: totals}}) for one transcript file."""
    role, days, seen, timeline = None, {}, set(), {"compactions": [], "calls": []}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if '"agent-name"' in line and role is None:
                try:
                    role = json.loads(line).get("agentName")
                except ValueError:
                    pass
                continue
            if not any(m in line for m in ('"usage"', '"compact_boundary"', '"is_error":true', 'isApiErrorMessage":true',
                                            '"type":"hook_')):
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            try:
                day = datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d")
            except (KeyError, ValueError, AttributeError):
                continue
            d = days.setdefault(day, {"main": _blank(), "compactions": 0, "models": {}, "errors": _no_errors()})
            if r.get("type") == "system" and r.get("subtype") == "compact_boundary":
                d["compactions"] += 1
                timeline["compactions"].append(_epoch(r["timestamp"]))
                continue
            # ERRORS (Q&A #56 idea 2): a hook that failed, a call the API answered with an error, a tool call the role
            # guard refused, and any other tool call that failed
            att = r.get("attachment") if isinstance(r.get("attachment"), dict) else {}
            if r.get("type") == "attachment" and str(att.get("type", "")).startswith("hook_") and "error" in att["type"]:
                d["errors"]["hook"] += 1
                continue
            if r.get("type") == "assistant" and r.get("isApiErrorMessage"):
                d["errors"]["api"] += 1
                continue
            if r.get("type") == "user":
                for c in (r.get("message") or {}).get("content") or []:
                    if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("is_error"):
                        d["errors"]["refused" if "refused by the role guard" in str(c.get("content")) else "tool"] += 1
                continue
            m = r.get("message") or {}
            u = m.get("usage") if r.get("type") == "assistant" else None
            if not u or m.get("id") in seen:
                continue
            seen.add(m.get("id"))
            timeline["calls"].append((_epoch(r["timestamp"]), m.get("model") or "?"))
            # the cache write split by its own record (condition 2): the whole as the one-hour's where it is not split
            cc = u.get("cache_creation")
            cw, cw5 = ((cc.get("ephemeral_1h_input_tokens") or 0, cc.get("ephemeral_5m_input_tokens") or 0)
                       if isinstance(cc, dict) else (u.get("cache_creation_input_tokens") or 0, 0))
            for t in (d["main"], d["models"].setdefault(m.get("model") or "?", _blank())):
                _count(t, u.get("input_tokens") or 0, cw, cw5, u.get("cache_read_input_tokens") or 0,
                       u.get("output_tokens") or 0)
    return _Read(role, days, timeline)


def _parsed(path, reader=None):
    st = os.stat(path)
    key = (st.st_size, st.st_mtime)
    if path not in _CACHE or _CACHE[path][0] != key:
        read = (reader or _parse)(path)
        if isinstance(read, _Read):                 # a session file's; the Board's events are kept here too
            read = _Read(whose(path, read[0]), read[1], read.timeline)
        _CACHE[path] = (key, read)
    return _CACHE[path][1]


def pi_dir():
    """pi's session folder for the project's tree (config.transcripts' pi rule), or None where the config gives pi
    none."""
    cfg = config.load()
    return config.transcripts(config.root(), "pi") if "pi" in (cfg["transcripts"] if "transcripts" in cfg else {}) \
        else None


def pi_files(name="*.jsonl", role=EVERY):
    """pi's session files of the project's tree by the pattern `name`, every role's or `role`'s."""
    folder = pi_dir()
    if not folder:
        return []
    theirs, tree = os.path.split(folder)
    return [p for p in _files("sessions", theirs, glob.escape(tree), name, role) if _plain(p)]


def _pi_file(session_id, role=None):
    """The file of a pi session of `role`, by its id (a pi file's name ends with it), or None."""
    found = session_id and pi_files(f"*_{glob.escape(os.path.basename(str(session_id)))}.jsonl", role)
    return found[0] if found else None


def _sessions():
    """[(path, reader)] of the project's session files: Claude Code's transcripts and pi's session files."""
    return [(p, _parse) for p in claude_files()] + [(p, _parse_pi) for p in pi_files()]


def at_moment(role, t):
    """{"model", "compactions", "session"} of the session of `role` that was running at epoch `t`
    (notes/PLAN-MISS-ROWS.md design 4): the one session file of the role - for a role's own name its transcripts and
    its second sessions' (ROLE-<n>), for ROLE-<n> that session's alone - whose timeline's first and last times span
    `t`; its model the last counted call's at or before `t` (else the first after it), its compactions those before
    `t`. None spanning `t`: "session unknown" and "model unknown"; two: "ambiguous" - never guessed, never one
    picked."""
    spans = []
    for path, reader in _sessions():
        read = _parsed(path, reader)
        if not (read[0] == role or read[0] and re.fullmatch(re.escape(role) + r"-\d+", read[0])):
            continue
        tl = getattr(read, "timeline", None) or {"compactions": [], "calls": []}
        times = [x for x in tl["compactions"] + [c for c, _ in tl["calls"]] if x is not None]
        if times and min(times) <= t <= max(times):
            spans.append((path, tl))
    if len(spans) != 1:
        word = "ambiguous" if spans else "session unknown"
        return {"model": "ambiguous" if spans else "model unknown", "compactions": None, "session": word}
    path, tl = spans[0]
    calls = sorted((c, m) for c, m in tl["calls"] if c is not None)
    before = [m for c, m in calls if c <= t]
    return {"model": before[-1] if before else calls[0][1] if calls else "model unknown",
            "compactions": sum(1 for c in tl["compactions"] if c is not None and c < t),
            "session": os.path.basename(path)}


def weighted(t):
    return round(sum(t[k] * w for k, w in WEIGHTS.items()))


def _add(into, t):
    for k in t:
        into[k] += t[k]


def role_usage(day=None):
    """{role: {"main": totals + weighted, "compactions": n, "sessions": n, "sub": {model: totals + weighted}}} for `day`."""
    day = day or datetime.now().strftime("%Y-%m-%d")
    since = datetime.strptime(day, "%Y-%m-%d").timestamp()
    out = {}
    for path, reader in _sessions():
        if os.path.getmtime(path) < since:
            continue
        role, days = _parsed(path, reader)
        subs = [_parsed(p)[1].get(day) for p in glob.glob(os.path.join(path[:-6], "subagents", "*.jsonl"))
                if _plain(p) and os.path.getmtime(p) >= since]
        mine = days.get(day)
        if not mine and not any(subs):
            continue
        r = out.setdefault(role or "(no role)", {"main": _blank(), "compactions": 0, "sessions": 0, "sub": {},
                                                  "errors": _no_errors()})
        r["sessions"] += 1
        if mine:
            _add(r["main"], mine["main"])
            r["compactions"] += mine["compactions"]
            _add(r["errors"], mine["errors"])
        for s in filter(None, subs):
            for model, t in s["models"].items():
                _add(r["sub"].setdefault(model, _blank()), t)
    for r in out.values():
        r["main"]["weighted"] = weighted(r["main"])
        for t in r["sub"].values():
            t["weighted"] = weighted(t)
    return out


@or_else(None)
def _start(path, lines=400):
    """When a transcript began: its first timestamp, read from its first lines. Its role is _parsed's, read from the whole
    file (girsa-verifier, 2026-10-26, LOW 5: a session resumed into a role names it after line 400)."""
    with open(path, encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f):
            if i >= lines:
                break
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("timestamp"):
                return datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")).astimezone()
    return None


def session_facts(session_id, role=None):
    """For a landing (the reviewer, 2026-10-25: "include session length alongside completion time - and number of
    sessions today - we run through multiple builders against one architect"): {"started": ISO, "nth_today": n} - when
    the session began, and which of its role's sessions begun that day it was - or {} when its transcript is not found.
    A pi session's file is found by its own lookup: transcript() stays Claude Code's (mishmeret-verifier's LOW 2 on
    notes/PLAN-PI-PIECE2.md - its readers parse what it returns as Claude Code's records)."""
    path, reader = transcript(session_id, role), _parse
    if not path:
        path, reader = _pi_file(session_id, role), _parse_pi
    if not path:
        return {}
    role, start = _parsed(path, reader)[0], _start(path)
    if not start:
        return {}
    day0 = start.replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    starts = [start]
    for p, how in _sessions():
        if p == path or os.path.getmtime(p) < day0:      # a file last written before that day began none of its sessions
            continue
        s = _start(p)
        if s and s.date() == start.date() and _parsed(p, how)[0] == role:
            starts.append(s)
    return {"started": start.isoformat(timespec="seconds"), "nth_today": sorted(starts).index(start) + 1}


def role_week(day=None, n=7):
    """The `n` days ending on `day` (default today), oldest first: [(day, {role: weighted})] (Q&A #56 idea 3)."""
    from datetime import timedelta
    end = datetime.strptime(day, "%Y-%m-%d") if day else datetime.now()
    days = [(end - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(n - 1, -1, -1)]
    return [(d, {role: r["main"]["weighted"] + sum(t["weighted"] for t in r["sub"].values())
                 for role, r in role_usage(d).items()}) for d in days]


NIGHT = {"synthetic-after": ("path", "epoch"), "closing": ("path",), "context": ("path",),   # the night run's commands
         "transcript": ("session", "role")}


def _day_arg(text):
    """A DAY argument: a real date, YYYY-MM-DD, else argparse's one line and exit 2 (message #81; V72 NOTE 1)."""
    try:
        datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a date, YYYY-MM-DD: {text!r}")
    return text


def main(argv=None):
    # --HELP AND A MISSING ARGUMENT SAID IN ONE LINE, EXIT 2 (message #81, Girsa's #80; notes/PLAN-HELP.md): the table's
    # parser, and one of its own for each of the night run's commands
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] and argv[0] in NIGHT:
        night = argparse.ArgumentParser(prog=f"role_usage.py {argv[0]}")
        for name in NIGHT[argv[0]]:
            night.add_argument(name, type=float if name == "epoch" else str)
        a = night.parse_args(argv[1:])
    if argv[:1] == ["synthetic-after"]:      # the night run's: synthetic-after PATH EPOCH - the notice's text, or nothing
        print(synthetic_after(a.path, a.epoch) or "")
        return
    if argv[:1] == ["closing"]:              # the night run's: closing PATH - "again" or "exit"; exit 1 when not said
        said = said_closing(a.path) if os.path.exists(a.path) else None
        print(said or "")
        sys.exit(0 if said else 1)
    if argv[:1] == ["context"]:             # the night run's: context PATH - its last call's context, 0 when not read
        lc = last_call(a.path) if os.path.exists(a.path) else None
        print(lc[1] if lc else 0)
        return
    if argv[:1] == ["transcript"]:       # the scripts': transcript SESSION ROLE - its path, whatever tree it began in
        print(transcript(a.session, a.role, any_tree=True) or "")
        return
    ap = argparse.ArgumentParser(prog="role_usage.py", description="Tokens per role for a day, and its compactions.",
                                 epilog="The night run's own: synthetic-after PATH EPOCH, closing PATH, context PATH, "
                                        "transcript SESSION ROLE.")
    ap.add_argument("day", nargs="?", type=_day_arg, help="the local day, YYYY-MM-DD; today when none")
    day = ap.parse_args(argv).day
    rows = sorted(role_usage(day).items(), key=lambda kv: -kv[1]["main"]["weighted"])
    print(f"{'role':24} {'sessions':>8} {'calls':>6} {'weighted':>12} {'cache write':>12} {'cache read':>12} {'output':>9} "
          f"{'compactions':>11}  subagents (model: weighted)")
    for role, r in rows:
        m = r["main"]
        subs = ", ".join(f"{k}: {t['weighted']:,}" for k, t in sorted(r["sub"].items()))
        print(f"{role:24} {r['sessions']:>8} {m['calls']:>6} {m['weighted']:>12,} {m['cw'] + m['cw5']:>12,} {m['cr']:>12,} "
              f"{m['out']:>9,} {r['compactions']:>11}  {subs}")


if __name__ == "__main__":
    main()
