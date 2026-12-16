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

ONE CLOSE FILE PER PANE, `<state_dir>/closing/<pane>`: the close that may act, and the session it closes. KEYED BY
THE PANE (mishmeret-architect's condition 1, #1122): a close acts on a pane, and a second session has its role's name
(config.session_role reads CLAUDE_CODE_AGENT), so a file per role would let a second session's close replace the base
session's.

1. THE CLOSE CARRIES ITS SESSION (#1110 item 1):
   - finish_hook.py writes `<session_id> <token>` to the pane's file, replacing what is there, then starts
     `agents.sh --next ROLE PANE [exit]` with the token. WRITTEN WHOLE (the architect's condition 2): a temporary file
     in the same folder renamed over the old one, the token uuid4().hex - never half a line read, never a token
     shared.
   - Before each step, `--next` reads the file: each second of its pause, before /clear, and pi's close request. A
     file that no longer holds its own token means it stands down, said in next.log: "a later close or a turn of its
     own took it over - nothing typed". It reads no more after /clear: the close's own /clear fires SessionStart,
     which removes the file (item 3), so a read before /exit would stand it down halfway (#1125). The close never
     removes the file (the architect's condition 3, #1145; "For the build").
2. ONE CLOSE PER PANE (item 2): a second Stop's close replaces the first one's line. The first stands down at its
   next read, and the second pauses its full 120 s, so the newest closing message stays readable. Nothing is killed:
   each close reads the file and stands down on its own.
3. A TURN AFTER THE CLOSING SENTENCE STANDS IT DOWN (item 3): board_hook.py, at UserPromptSubmit (a ring, or words
   the reviewer sends), removes its pane's file when the file names this session. At SessionStart (a session started
   in the pane by hand, or a /clear by hand), it removes its pane's file; another pane's close stands. The pane is the
   config's terminal's variable (config.TERMINALS), as finish_hook reads it. The close stands down at its next read,
   within a second. A turn that ends with a closing sentence starts a fresh close (2). One that ends without one
   leaves no close, and the session stays, as any idle session does. Under pi, pi_guard.ts already runs both events
   through the same hook, and its close's "busy" stays.
4. THE TEN-MINUTE RULE (item 4): with 1-3, a close never reaches start_bounded for a session it did not close, so
   its 3 ("finished again") counts only a successor's own finish. No change to the stamp; a test replays the first
   project's sequence: one start, no "twice".
5. THE WATCH INSIDE A PAUSE (item 5): A, ring as now (mishmeret-architect, #1122; notes/design/
   second-close-2026-12-16.md). The ring is a prompt, so 3 stands the close down, and the session reads the message
   with its context (on record, girsa-builder carried #7727 into its handover); its next closing sentence starts a
   fresh close. One reader decides, and a file left by a killed close holds nothing back: the next prompt or start
   removes it, the next close replaces it. Not B (the watch holding rings while a file stands).

THE LIMIT: between a close's last read and its /clear there is a gap of one command (the prompt read). A prompt sent
in that gap is not seen, as today: its session is cleared, and the message stays open on the Board for the new
session's start (none on record). A Stop with no pane, or a role not in a pane, writes no file (finish_hook's own
rule). The file is the state folder's, where finish_hook already writes: inside the project's tree and git-ignored
(Mishmeret's `.night`, the first project's `scratch/operator`; #1125 NOTE 1).

THE REVIEW: mishmeret-verifier's #1125 on e4682d7, READY ONCE REVISED - LOW 1 (the file keyed by role, a second
session's close replacing the base's: 31 such closes in the first project's next.log, none inside a base pause) is the
architect's condition 1, taken above; NOTE 1, the line above; NOTE 2, the measure at the build.

THE MEASURE, run at the build's first step (see "## The build"): the girsa-builder sequence replayed behind the stub
tmux of tests/test_sessions.py's `--next` test, the real Stop hook and board_hook run as Claude Code runs them, the
stub `sleep` as the clock.

## Files

- mishmeret/finish_hook.py: the pane's close file, written whole, and its token; the docstring.
- mishmeret/agents.sh: `--next` reads the file before each step, and removes it never; the header's usage line;
  the NEXT comment's rules.
- mishmeret/board_hook.py: UserPromptSubmit and SessionStart remove the pane's close file; the docstring.
- tests/test_sessions.py:
  - The Stop hook writes the file and passes the token (the existing Popen assertion widened).
  - `--next` stands down on another token, and on the file gone, in its pause and before /clear.
  - The girsa-builder sequence (two Stops, a ring between them, a start): one /clear, one start, no "twice".
  - The girsa-operator sequence: the second close types nothing into the new session.
  - A base session and its second session in two panes, both closing: each close acts on its own pane, and a start
    in one pane leaves the other's close standing (the architect's condition 1).
- tests/test_board.py: board_hook removes the pane's file at UserPromptSubmit for its own session only, and at
  SessionStart; another pane's file stays.
- Mutation rows in notes/second-close/mutations.json, each RED; their manifest entry (Board #80 A).
- README (the finish's lines, where the folder is), docs/REFERENCE.md (`--next`, board_hook's events).

## For the build (READY at 5226a36, #1139)

- THE CLOSE NEVER REMOVES THE FILE (mishmeret-architect's condition 3, #1145, on #1139 NOTE 3): a removal by the
  token's own close still reads, then unlinks, and a newer close's line renamed in between would go with it. The
  file's removers are board_hook alone (a prompt naming its session, a start in its pane - the close's own /clear is
  one) and the next close, which replaces it. A close ending with `exit` leaves it to the next start in its pane;
  a file left is read as pending only by a close holding its token, which has ended. Tests: the girsa-builder
  sequence, and a close standing down leaves the newer close's file as it was.
- THE WRITER MAKES ITS FOLDER (mishmeret-architect, #1134): finish_hook makes `<state_dir>/closing/` before its first
  write, and a failed write is said in next.log; no test fixture makes the folder first.
- Where the folder is, said in README or REFERENCE (#1139 NOTE 1; the plan's line says it since b4fd60b).

## The build

- THE MEASURE ON MAIN (c37e73b8's code, the test written first): the girsa-builder sequence - a closing sentence, at
  the 6-second pause's third second a ring (board_hook, UserPromptSubmit) and a second closing sentence (finish_hook,
  Stop) - typed `/clear` and `/exit` twice, the second close's line "... not started a second time": RED, as on the
  record. With the build: the first close stands down, one `/clear`, one start.
- THE TESTS: tests/test_sessions.py - the sequence's five cases (a ring and a second closing sentence; a ring alone; a
  start in its pane; a second session's close in its own pane, %4; a ring at the pause's last second, which only the
  read before /clear catches); the ring alone stands the close down at the third second, not at the pause's end; the
  first close leaves the second's file. The Stop hook: the file whole with a fresh token each time, the folder made
  by the hook (none before it), MM_CLOSE_TOKEN handed over, a pane name that is no plain word refused, a failed write
  said and no close started. tests/test_board.py - board_hook's removal by session and by pane; a subagent's event
  and another session's prompt leave it.
- The girsa-operator sequence is the same events as girsa-builder's (a ring in the pause, a second closing sentence);
  one test holds both.
- A close started with no token (by hand) acts as before: the --next test's thirteen cases run unchanged.
- THE MUTATIONS, notes/second-close/mutations.json: 15 rows (finish_hook 6, agents.sh 5, board_hook 4), 15 RED on a
  snapshot; the manifest's entry (Board #80 A).
