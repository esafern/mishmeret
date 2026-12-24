#!/usr/bin/env python3
"""What each session tells the Board, and the Board's budget notice (Q&A #56; the reviewer, 2026-10-25: "a and c - good.
go", then "1. 2. 3. 4. 5. go"). Runs on Notification, PostToolUse and UserPromptSubmit (.claude/settings.json):

- Notification asking for the reviewer in the pane (a permission prompt, a question dialog): recorded as the session's
  `prompt`, which the page shows on the role's corner; the next tool run or prompt clears it (idea 1).
- PostToolUse of Edit, Write or NotebookEdit: the file, recorded as the session's `editing` (idea 5).
- PostToolUse and UserPromptSubmit: once per plan window and reset at board.BUDGET_WARN percent, a sentence telling the
  session to keep its work landable and keep working (board.budget_notice); and once per change of the CPU watch's
  mode, its words (board.cpu_notice, notes/PLAN-CPU-MODE-LINE.md), again after a compaction. Not to a subagent.
- SessionStart and SessionEnd of a role's session: a row of its record (notes/PLAN-RELATIONSHIPS.md, step 1).
- SessionStart with source `compact`: the role's brief handed back (`compacted`, notes/PLAN-BRIEF-HOOK.md).
- UserPromptSubmit naming the session in its pane's close file, and SessionStart in that pane: the file removed, so a
  close waiting in its pause stands down (`stand_down_close`, notes/PLAN-SECOND-CLOSE.md, item 3).
- THE TIME HANDED IN (notes/PLAN-TIME-AND-CORNERS.md, item 2; message #68, Board #32 A): "Now: <date> <HH:MM>", the
  clock read when the hook runs - at each UserPromptSubmit, and at PostToolUse when NOW_EVERY seconds have passed since
  the session's last one (kept in its record; a subagent shares its session's id, so its parent's 10 minutes). A
  session has no clock: the time it writes was an estimate, and the guard refused it.

Silent otherwise; never blocks."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # board.py is beside it


def back(mode, data):
    """THE BRIEF OR THE SHARED CORE HANDED BACK AT A COMPACTION (notes/PLAN-BRIEF-HOOK.md, notes/PLAN-BRIEF-CORE.md item
    2; mishmeret-architect's conditions 1, 7): at SessionStart with source `compact` - Claude Code's, and pi's
    `session_compact` through pi_guard.ts - a role's own session (its `agent_type` one of the config's roles; a
    subagent carries an `agent_id`) is handed its brief (`--brief`, and the plain entry's `compacted`) or the shared
    core and its kinds' sections (`--core`), by start_reading_report. None otherwise: a start or a clear reads them
    through START READS, a resume keeps its context. A fault is said, never silent. Imports no Board."""
    if data.get("source") != "compact" or data.get("agent_id"):
        return None
    what = "shared core" if mode == "--core" else "brief"
    try:
        import config
        role = data.get("agent_type")
        if role not in config.role_names():
            return None
        # A CONFIG LACKING THE CORE'S PARTS is told so before the report is imported: it reads start_reads at import
        # (mishmeret-verifier's LOW 1 on notes/PLAN-CORE-GATE.md - it had told the role to read a core it lacks)
        if mode == "--core" and config.no_core():
            return config.no_core()
        import start_reading_report
        return (start_reading_report.core_back(role, data.get("runner")) if mode == "--core" else
                start_reading_report.handed_back(role, data.get("runner")))
    except Exception as e:      # a hook never blocks; the role is told what did not come back
        return f"No {what} handed back after the compaction ({type(e).__name__}: {e}): read your {what} again now."


# `--core` AND `--brief` BRANCH HERE, BEFORE THE BOARD'S IMPORTS (mishmeret-architect's condition 1): board.py reads
# the Board part at import, so a project without it stops there, and neither runner tells the model
if __name__ == "__main__" and sys.argv[1:] in (["--core"], ["--brief"]):
    try:
        _event = json.load(sys.stdin)
    except ValueError:
        sys.exit(0)
    _said = back(sys.argv[1], _event) if _event.get("hook_event_name") == "SessionStart" else None
    if _said:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": _said}}))
    sys.exit(0)

import board  # noqa: E402
import config  # noqa: E402
import finish_hook  # noqa: E402
import role_sessions  # noqa: E402
import role_usage  # noqa: E402

FOR_THE_REVIEWER = ("permission_prompt", "elicitation_dialog")
EDITS = ("Edit", "Write", "NotebookEdit")
NOW_EVERY = 600          # seconds between two time lines after tool calls (Board #32 A: at most once per 10 minutes)


def now_line(sid, event, rec, now=None):
    """The time line for this event, or None; a line given at PostToolUse is noted in the session's record."""
    now = time.time() if now is None else now
    if event == "PostToolUse" and now - (rec.get("now_said") or 0) < NOW_EVERY:
        return None
    if event == "PostToolUse":
        board.record_session(sid, now_said=int(now))
    return "Now: " + time.strftime("%Y-%m-%d %H:%M", time.localtime(now))


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    sid, event = data.get("session_id"), data.get("hook_event_name", "PostToolUse")
    if event in ("UserPromptSubmit", "SessionStart"):
        stand_down_close(data, event)
    try:
        if event in ("SessionStart", "SessionEnd"):
            back = compacted(data) if event == "SessionStart" else None
            try:
                if data.get("source") == "compact" and not data.get("agent_id") and \
                        board.session_record(sid).get("cpu_on"):
                    board.record_session(sid, cpu_on=-1)    # told before the compaction: told again (cpu_notice)
                session(data, sid, event)       # last: it raises for a session with no role
            finally:        # the brief whatever the Board row meets
                if back:
                    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": back}}))
            return
        if event == "Notification":
            if data.get("notification_type") in FOR_THE_REVIEWER:
                board.record_session(sid, prompt={"message": str(data.get("message") or "")[:200], "ts": int(time.time())})
            return
        fields = {"prompt": None}
        path = (data.get("tool_input") or {}).get("file_path") or (data.get("tool_input") or {}).get("notebook_path")
        if event == "PostToolUse" and data.get("tool_name") in EDITS and path:
            fields["editing"] = {"path": path, "ts": int(time.time())}
        rec = board.session_record(sid)
        if rec.get("prompt") or "editing" in fields:
            board.record_session(sid, **fields)
        if rec.get("start_untold") and not data.get("agent_id") and data.get("transcript_path"):
            name = role_sessions.address_of(data["transcript_path"])      # readable from the first tool use (measured)
            if name:
                board.record_session(sid, start_untold=None)
                tell_operator(name, sid, f"started ({rec['start_untold']})")
        said = [now_line(sid, event, rec) if sid else None]
        if not data.get("agent_id"):        # a subagent has its parent's id: told there, the parent never hears it
            said += [board.budget_notice(sid), board.cpu_notice(sid)]
        said = [s for s in said if s]
    except (OSError, ValueError, KeyError, TypeError):
        return
    if said:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": "\n".join(said)}}))


def stand_down_close(data, event):
    """A TURN AFTER THE CLOSING SENTENCE STANDS ITS CLOSE DOWN (notes/PLAN-SECOND-CLOSE.md, item 3; #1110): the pane's
    close file (finish_hook.close_file) removed at a prompt of the session it names - a ring, words sent - or at any
    start in that pane (one started by hand, a /clear, the close's own /clear after its last read). A subagent's
    event, another pane's file: left alone. Silent; a fault leaves the file, as before this hook. A background role's
    file (`bg.<role>`, finish_hook.place_of) goes at its own session's events alone: a second session of the role starts
    under the same role, and --next looks which session runs."""
    if data.get("agent_id"):
        return
    try:
        cfg, role = config.load(), config.session_role()
        places = [(os.environ.get(config.TERMINALS[cfg.get("terminal", "tmux")]), event == "UserPromptSubmit")]
        if cfg.get("background") and role:
            places.append((f"bg.{role}", True))
    except (config.ConfigError, KeyError):              # no config: nothing to stand down
        return
    for place, only_its_own in places:
        try:
            path = finish_hook.close_file(place, role)
            if not path:
                continue
            if only_its_own:
                with open(path, encoding="utf-8") as fh:
                    if fh.read().split()[:1] != [data.get("session_id")]:
                        continue
            os.remove(path)
        except (config.ConfigError, OSError, KeyError):     # no file: none pending
            continue


def compacted(data):
    """The plain entry's brief at a compaction (the reviewer's order, #1059): `back`'s, one gate for both."""
    return back("--brief", data)


def session(data, sid, event):
    """A role's session's start or end, as a Board row (board.session_event): the role is the hook input's
    `agent_type`, the one a session was started as (`claude --agent ROLE`), as the guard reads it - a subagent or a
    session with no role writes nothing (board.session_event refuses a name not the config's role, and main's catch
    keeps that silent). At an end, the closing sentence its transcript's last message holds, and its last words when
    it holds none (measured on Claude Code 2.1.332: each end but a killed process runs this hook)."""
    role = data.get("agent_type")
    path = data.get("transcript_path")
    # THE SESSION'S NAME (notes/PLAN-SESSION-REQUESTS.md design 2, #955): its address by the one reader; left out
    # where its transcript is not there yet - a startup's, measured - never the role's in its place
    name = role_sessions.address_of(path) if path else None
    if event == "SessionStart":
        board.session_event(role, "start", sid, source=data.get("source"), woken=os.environ.get("MISHMERET_WOKEN") or None,
                            limit=board.role_limit(role),    # step 2: the watch and the page read this one number
                            runner=data.get("runner"),       # a role run by pi: "pi <version>" (pi_guard.ts)
                            name=name)
        if data.get("source") in REAL_STARTS:
            if name:
                tell_operator(name, sid, f"started ({data.get('source')})")
            else:                       # a startup's name is not readable yet (measured): told when it is
                board.record_session(sid, start_untold=data.get("source"))
        return
    # A ROLE RUN BY PI HANDS OVER ITS LAST MESSAGE (pi_guard.ts; mishmeret-verifier's MEDIUM 4 on the pi plan: its
    # session file is not Claude Code's, and read as one it gave "no sentence, no words" for every end) - judged by the
    # same rule; Claude Code's end is read from its transcript, as before
    message = data.get("last_assistant_message")
    if isinstance(message, str):
        said = role_usage.closing(message)
        words = "" if said else message.strip()
    else:
        said = role_usage.said_closing(path) if path and os.path.exists(path) else None
        words = "" if said or not path else role_usage.last_words(path)
    last = words[-board.LAST_WORDS:]
    # from a word's start (girsa-verifier's NIT 1 on 9b93924): a cut inside a word drops that word's end; a cut on a
    # word's first letter, or on the space after a word (its NIT 2 on a065191), keeps the next word whole
    if len(words) > board.LAST_WORDS and not words[-board.LAST_WORDS - 1].isspace() and not last[:1].isspace() \
            and len(last.split(None, 1)) > 1:
        last = last.split(None, 1)[1]
    last = last.lstrip()
    board.session_event(role, "end", sid, reason=data.get("reason"), said=said, last=None if said else last, name=name)
    if said or last:                    # a stop with words; a finish's empty session is none
        untold = board.session_record(sid).get("start_untold")
        tell_operator(name, sid, (f"started ({untold}) and " if untold else "") + f"stopped ({data.get('reason')})")


REAL_STARTS = ("startup", "resume")     # not a compaction's or a /clear's (the verifier's MEDIUM 1, #1464)


def tell_operator(name, sid, what):
    """A SECOND SESSION'S START OR STOP, TOLD TO THE OPERATOR (notes/PLAN-SESSION-REQUESTS.md design 4; the reviewer's
    Board #116 A): a message to the config's operator, from the session's role, for a second session alone - the
    roles' own are read through `board.py sessions`. Nothing for a first session or an unread name."""
    role = board.address_role(name)
    if not name or not role or name == role:
        return
    try:
        operator = config.load()["operator"]
    except (config.ConfigError, KeyError):
        return
    board.send(role, operator, f"{name} {what} - session {str(sid)[:8]}. Every session's starts and stops: board.py "
               f"sessions", sender=name)


if __name__ == "__main__":
    main()
