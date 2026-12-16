## The case

mishmeret-operator's #1110 (Girsa's #1109): a role's finish closed the session started after it. The first
project, 2026-12-16, pin 5f8c0e4; the code is unchanged on main bd5010e.

THE RECORD, read in next.log and the transcripts (the times local; the transcripts read in scratch, not copied):

- girsa-builder:
  - 22:39:57: session 60842d53 ends with its closing sentence, and its close pauses 120 s.
  - 22:41:25: the watch rings it (#7727) inside that pause. It works, and at 22:41:51 ends with its closing sentence
    again: a second `agents.sh --next`, a second pause, 22:41:54.
  - 22:42:12-22:42:22: the first close types /clear and /exit and starts session 2a4356da.
  - About 22:43:56: the second close's pause ends. It finds an empty prompt and types /clear and /exit into the new
    session, at its first piece.
  - 22:44:13: start_bounded's ten-minute stamp (set by the first close's start) answers 3, and the close says
    "finished again within ten minutes", which is wrong.
- girsa-operator, an hour before, the same way:
  - 21:45:49: session 17533e9e ends with its closing sentence; the ring #7686 at 21:47:37 wakes it, and it closes
    again at 21:47:46.
  - 21:48:13: the first close starts 968d9349.
  - 21:50:07: the second close clears it, and at 21:51:14 says "not back at its shell a minute after /exit".
  - Both were started again by hand.

THE CLASS, counted in both projects' next.log (a scratch script: a role's second pause begun within 122 s of its
first): the first project, 1,360 lines, 18 pauses, 3 overlapping; Mishmeret, 1,596 lines, 30 pauses, 1
overlapping. Each of the 4 began with a ring inside the first pause. Two closed a successor (the two above, both
12-16). In the other two (girsa-verifier 12-16 04:35; mishmeret-verifier 12-14 19:16), the first close stood down
on words in the prompt, and one close went through. Of the first project's 7 "finished again within ten minutes",
this is the one with an overlap before it.

WHY (main bd5010e):

- finish_hook.py:98 starts a detached `agents.sh --next ROLE PANE [exit]` on every Stop that ends with a closing
  sentence. It passes no session id, and nothing stops a second close while a first one waits.
- agents.sh:227 checks only the pane's @role. The pause (:243-251) reads the prompt for typed words, so a ring sent
  between two reads, or a turn after the closing sentence, goes unseen by a Claude Code pane's close. pi's close
  answers "busy" (:259).
- `--next` asks no `claude agents` (tests/test_sessions.py asserts it; agents.sh:74, :270), so "the pane's session"
  is not read there today.

## The design

ONE CLOSE FILE PER ROLE, `<state_dir>/<role>.closing`: the close that may act, and the session it closes.

1. THE CLOSE CARRIES ITS SESSION (#1110 item 1):
   - finish_hook.py writes `<session_id> <token>` (a fresh token) to the file, replacing what is there, then starts
     `agents.sh --next ROLE PANE [exit]` with the token.
   - Before each step, `--next` reads the file: each second of its pause, before /clear, and pi's close request. A
     file that no longer holds its own token means it stands down, said in next.log: "a later close or a turn of its
     own took it over - nothing typed". The file is removed when the close ends.
2. ONE CLOSE PER ROLE (item 2): a second Stop's close replaces the first one's line. The first stands down at its
   next read, and the second pauses its full 120 s, so the newest closing message stays readable. Nothing is killed:
   each close reads the file and stands down on its own.
3. A TURN AFTER THE CLOSING SENTENCE STANDS IT DOWN (item 3): board_hook.py, at UserPromptSubmit (a ring, or words
   the reviewer sends), removes the file when it names this session. At SessionStart (a session started in the pane
   by hand, or a /clear by hand), it removes the file for the role. The close stands down at its next read, within a
   second. A turn that ends with a closing sentence starts a fresh close (2). One that ends without one leaves no
   close, and the session stays, as any idle session does. Under pi, pi_guard.ts already runs both events through
   the same hook, and its close's "busy" stays.
4. THE TEN-MINUTE RULE (item 4): with 1-3, a close never reaches start_bounded for a session it did not close, so
   its 3 ("finished again") counts only a successor's own finish. No change to the stamp; a test replays the first
   project's sequence: one start, no "twice".
5. THE WATCH INSIDE A PAUSE (item 5), the architect's question:
   - A, recommended: ring it as now. The ring is a prompt, so 3 stands the close down. The session reads the message
     with its context (on record, girsa-builder carried #7727 into its handover), and its next closing sentence
     starts a fresh close.
   - B: the watch holds a ring while a fresh close file stands for the role, and the new session reads its inbox at
     its start. This costs a second rule in the watch and up to 2.5 minutes of delay.

THE LIMIT: between a close's last read and its /clear there is a gap of one command (the prompt read). A prompt sent
in that gap is not seen, as today. A Stop with no pane, or a role not in a pane, writes no file (finish_hook's own
rule). The file is the state folder's, and outside every repository.

THE MEASURE, not yet run (the build's first step, its test RED on main before any change): the girsa-builder
sequence replayed behind the stub tmux of
tests/test_sessions.py's `--next` test:
- On main: two closes, the second typing /clear into the new session (RED).
- With 1-3: the first stands down, one start (GREEN).
- The ring as a UserPromptSubmit through board_hook.py, the start as a SessionStart.

## Files

- mishmeret/finish_hook.py: the close file and its token; the docstring.
- mishmeret/agents.sh: `--next` reads the file before each step and removes it at its end; the header's usage line;
  the NEXT comment's rules.
- mishmeret/board_hook.py: UserPromptSubmit and SessionStart remove the role's close file; the docstring.
- mishmeret/agents.sh `--watch`, only if the architect answers B.
- tests/test_sessions.py:
  - The Stop hook writes the file and passes the token (the existing Popen assertion widened).
  - `--next` stands down on another token, and on the file gone, in its pause and before /clear.
  - The girsa-builder sequence (two Stops, a ring between them, a start): one /clear, one start, no "twice".
  - The girsa-operator sequence: the second close types nothing into the new session.
- tests/test_board.py: board_hook removes the file at UserPromptSubmit for its own session only, and at SessionStart
  for the role.
- Mutation rows in notes/second-close/mutations.json, each RED; their manifest entry (Board #80 A).
- README (the finish's lines), docs/REFERENCE.md (`--next`, board_hook's events).
