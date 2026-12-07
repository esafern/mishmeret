#!/usr/bin/env python3
"""What each session tells the Board, and the Board's budget notice (Q&A #56; the reviewer, 2026-10-25: "a and c - good.
go", then "1. 2. 3. 4. 5. go"). Runs on Notification, PostToolUse and UserPromptSubmit (.claude/settings.json):

- Notification asking for the reviewer in the pane (a permission prompt, a question dialog): recorded as the session's
  `prompt`, which the page shows on the role's corner; the next tool run or prompt clears it (idea 1).
- PostToolUse of Edit, Write or NotebookEdit: the file, recorded as the session's `editing` (idea 5).
- PostToolUse and UserPromptSubmit: once per plan window and reset at board.BUDGET_WARN percent, a sentence telling the
  session to keep its work landable and keep working (board.budget_notice).
- SessionStart and SessionEnd of a role's session: a row of its record (notes/PLAN-RELATIONSHIPS.md, step 1).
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
import board  # noqa: E402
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
    try:
        if event in ("SessionStart", "SessionEnd"):
            session(data, sid, event)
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
        said = [s for s in (now_line(sid, event, rec) if sid else None, board.budget_notice(sid)) if s]
    except (OSError, ValueError, KeyError, TypeError):
        return
    if said:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": "\n".join(said)}}))


def session(data, sid, event):
    """A role's session's start or end, as a Board row (board.session_event): the role is the hook input's
    `agent_type`, the one a session was started as (`claude --agent ROLE`), as the guard reads it - a subagent or a
    session with no role writes nothing (board.session_event refuses a name not the config's role, and main's catch
    keeps that silent). At an end, the closing sentence its transcript's last message holds, and its last words when
    it holds none (measured on Claude Code 2.1.332: each end but a killed process runs this hook)."""
    role = data.get("agent_type")
    if event == "SessionStart":
        board.session_event(role, "start", sid, source=data.get("source"), woken=os.environ.get("MISHMERET_WOKEN") or None,
                            limit=board.role_limit(role),    # step 2: the watch and the page read this one number
                            runner=data.get("runner"))       # a role run by pi: "pi <version>" (pi_guard.ts)
        return
    # A ROLE RUN BY PI HANDS OVER ITS LAST MESSAGE (pi_guard.ts; mishmeret-verifier's MEDIUM 4 on the pi plan: its
    # session file is not Claude Code's, and read as one it gave "no sentence, no words" for every end) - judged by the
    # same rule; Claude Code's end is read from its transcript, as before
    path, message = data.get("transcript_path"), data.get("last_assistant_message")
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
    board.session_event(role, "end", sid, reason=data.get("reason"), said=said, last=None if said else last)


if __name__ == "__main__":
    main()
