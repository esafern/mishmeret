# Plan: a session is told to the scripts in plain characters (mishmeret-verifier's #2125, MEDIUM 1; Board #163)

The finding and its reach are the Board's #2125, not told here until the fix is on main.

## The case

`role_sessions.py` tells the scripts which sessions there are, in words read from files: a transcript's name, and a
running session's status, id and pid. The scripts split them at spaces and put them in lines that a shell reads. No
one looked at the words.

- REPRODUCED by mishmeret-verifier on a private tmux server, a placeholder project (#2125).
- ON THE RECORD: no such name. All 1,713 transcripts on this machine are named by a plain session id.

## The design

ONE PLACE, `role_sessions.py`, where both are first read, so that every caller has them plain; #2125's trial cut them
in `agents.sh`, at two of the callers.
1. `latest_sessions`: a file is a transcript when its name is a session's id, letters, digits, `_` and `-`, no dash
   first. Any other is passed over, however new, and the role's latest true one is found. A cut name would have named
   a session that is not there. NO DASH FIRST is this plan's own: such a name is plain characters and would be read as
   an option.
2. `role_info`: status, id and pid, each cut to the same characters; `-` when nothing is left. Three words always.

LOOKED AT, NOT CHANGED: a pi session's context and quiet, read from the same file, reach no typed line. Context
reaches a comparison, which refuses a word, and a message of the night run. Quiet reaches an arithmetic expression too
(agents-morning.sh:433); `pi_fact` gives it by int(), so it is a number.

## Files

mishmeret/role_sessions.py, tests/test_sessions.py, notes/plain-words/mutations.json,
.claude/skills/mutation-drill/manifest.json.

## The tests

tests/test_sessions.py, `in_plain_characters`: eleven names that are no session's id, each newer than the true one; a
running session's three words with quotes, spaces and signs, with nothing left, and true ones unchanged. 5 mutations,
each RED.
