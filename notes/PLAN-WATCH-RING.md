# Plan: the watch's ring typed but not sent (message #79)

mishmeret-operator's message #79, the reviewer's report in the operator's pane (2026-12-07): "watch messages are
showing up on the builder's pane but w/o hitting enter in the pane". Its turn, on the reviewer's "Next, after LOW 1":
after V67 LOW 1, before ~/Downloads (#66).

## The case

THE RECORD (next.log, and every Claude Code transcript searched for the ring's words "the watch (not the reviewer)"):
- next.log, 2026-12-07: the watch "rang it" seven times - six to a Claude Code role: mishmeret-operator for #58
  (11:10:29), #60 (11:27:38), #61 (11:51:51), #65 (12:48:21); mishmeret-builder for #64 (12:36:13) and #77
  (16:37:53). The seventh, mishmeret-architect's #63 (12:31:11), went to a pi role through its extension (pi_ask)
  and arrived in its pi session within a second (V69 LOW 1) - the route that works.
- The transcripts: 4 files held the words when counted. The only entries that are rings arriving are the builder's
  own two, each a `queued_command`: #64 at 13:14:16 (38 minutes after its ring), #77 at 20:01:12 (3 h 23 min
  after). The rest are the words in code, plans and briefs. Each of the two reached the session only when its line,
  standing in the prompt, was sent later by some other key; the operator's four are in no transcript.
- next.log's 11:47:49 and 11:48:50: "a ring due (message #61), not typed (words)" - the operator's prompt still held
  #60's line, typed 20 minutes before.
- The watch's finish, `/finish-and-exit`, typed the same way, has been sent (the operator's reading: "its finish
  typed", a session that then closed).

THE PROBE (Claude Code 2.1.337, tmux 3.8; a test tmux server `-L mmprobe`, Claude Code started in the trusted
`~/work`, which has no hooks of its own; each case typed an unknown slash command, which Claude Code answers without
the model; one fresh server per case; the script and its output in the session's scratch folder):

| how it was typed | sent? |
|---|---|
| `send-keys -t P "/xyzzy-short" Enter` (12 bytes, as the finish is typed) | yes, the prompt empty |
| `send-keys -t P "<a 106-byte line>" Enter` (term_send today) | no: the line stands in the prompt |
| `send-keys -t P -l "<the line>"$'\r'` (one literal write) | no: the line stands in the prompt |
| `send-keys -t P -l "<the line>"`, `sleep 0.5`, `send-keys -t P Enter` | yes, the prompt empty |
| the same with `sleep 0.1` | yes: "Unknown command: /xyzzy-probe", its args shown |

So the cause is the burst: Claude Code reads the text and the Enter, arriving together, as one paste, and the
paste's return is a character of it, not a send. A short line is under its threshold. The threshold itself is not
measured; nor is wezterm, whose `send-text --no-paste "$2"$'\r'` is the same single write.

THE REACH: term_send (mishmeret/term.sh:71-74) is the one way every script types into a pane - the watch's ring and
its finish (type_to), the starts and resumes (agents.sh), /clear and /exit at a finish (typed_then), the morning's
lines (agents-morning.sh:244, :539). A start typed into zsh is sent either way (the operator's reading).

## What changes

1. term_send types the text literally, waits half a second, then sends Enter in a call of its own:
   tmux `send-keys -t "$1" -l "$2"`, `sleep 0.5`, `send-keys -t "$1" Enter`; wezterm `send-text --no-paste "$2"`,
   `sleep 0.5`, `send-text --no-paste $'\r'`. `-l`: a text that is a key's name ("Enter", "C-c") is typed as its
   letters, not pressed. The pause is 0.5 s, five times the 0.1 s measured to work: each call to term_send waits it
   once (a night run of four roles, two seconds). No config knob: nothing has asked for one.
2. The tests' stand-ins record two calls where they recorded one: test_term.py's table row, and the assertions on the
   typed line in test_sessions.py (:380, :430, :931, :1095, :1101, :1123, :1372) - each the text call, then Enter.
3. A test that term_send's Enter is a call of its own, after the text, with a `sleep` between (the stand-in records
   the order); red with the Enter folded back into the text's call.

## Not in this piece

- Measuring Claude Code's paste threshold, or wezterm live (no wezterm session here).
- The lines standing unsent in panes now: whoever reads a pane sends or clears them by hand; the next ring of a role
  whose prompt holds words is "not typed (words)" until then, as today.
- pi: its roles are sent through their extension (pi_ask), not typed.

## Files

- mishmeret/term.sh (term_send)
- tests/test_term.py, tests/test_sessions.py, and any other test whose tmux stand-in the suite shows reading the
  typed line (test_pi_piece.py records send-keys too)
- notes/PLAN-WATCH-RING.md, notes/LOG.md

## As built

- The plan reviewed by mishmeret-verifier (V69, READY ONCE REVISED): LOW 1 taken - six rings to Claude Code roles;
  the architect's #63 went through pi_ask and arrived.
- term.sh's term_send as item 1.
- Item 2 otherwise than planned: the 14 stub tmux scripts in test_sessions.py and test_pi_piece.py recorded `"$*"`
  per call; each now records through conftest.py's `TYPED`, which folds the pair (`-t P -l TEXT`, then `-t P Enter`)
  into the one line they read before, "send-keys -t P TEXT Enter" - their 20 failing tests' assertions unchanged. A
  send of one call again records its text alone as a line of its own, and they fail (r1 against test_sessions.py
  alone: RED). The stub that watched for `' /exit '` in a send watches for `' /exit'`, the text call's end.
- Item 3 in test_term.py's table: term_send's calls under each terminal, a stub `sleep` recorded among them - the
  text, `sleep 0.5`, then Enter; and a text that is a key's name, `C-c`, typed with `-l`. The WezTerm start test reads
  each pane's start, then its `\r` as the last of its pane's sends.
- Mutations: `notes/watch-ring/mutations.json`, r1-r5 (tmux one call, no pause, no `-l`; wezterm one call, no
  pause), each RED (mutate.py, baseline passed). Suite 334 passed.
