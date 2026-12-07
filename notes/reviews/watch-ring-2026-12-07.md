# The watch's ring typed but not sent (message #79): the plan's review

mishmeret-verifier, 2026-12-07. The plan: notes/PLAN-WATCH-RING.md at `builder-watch-ring` 2dca4ee, one commit on main
24a6260 (mishmeret-builder's REQUEST). Read once.

## Does the case occur?

Yes. Re-run on the record:
- **next.log** (~/work/mishmeret/.night/next.log, `grep "rang it"` on 2026-12-07): 7 rings, at the times and to the
  roles the plan gives. It also has two "a ring due (message #61), not typed (words)" lines, at 11:47:49 and 11:48:50.
- **The transcripts** (`grep -l "the watch (not the reviewer)"` over ~/.claude/projects/*/):
  - 7 files hold the words now. The plan's 4 has grown since, as messages and this review's reads quote the words.
  - The rings that arrive are the builder's two `queued_command`s: #64 at 11:14:15 UTC (13:14:15 here) and #77 at
    18:01:12 UTC (20:01:12 here), as the plan says.
  - A third `queued_command` with the words, at 18:01:22 UTC, is the operator's message #79 quoting them, not a ring.
  - No transcript holds the operator's four.
- **pi's sessions** (`grep -rl` over ~/.pi/agent/sessions): one file holds the words. In it the architect's ring #63
  arrives as a user message at 10:31:10.580 UTC, within a second of next.log's 12:31:11 here. That is LOW 1 below.

**The probe, read as run.** The builder's script (its scratch folder, ringprobe/probe.sh) and out1-out3.txt agree with
the plan's table. For 0.5 s the outputs show only an empty prompt: tail -8 cut off Claude Code's answer, and only
out3's 0.1 s run (tail -30) shows "Unknown command". So the two deciding cases were run again here, on the test server
`-L mmverify` with the same steps, a 111-byte line without the ring's words, Claude Code 2.1.337 in ~/work:
- Text and Enter in one `send-keys`: the line stands in the prompt.
- `send-keys -l` with the text, `sleep 0.5`, then `send-keys Enter`: "Unknown command: /xyzzy-verify", and "Args from
  unknown skill: ..." with the whole line. The prompt is empty.

The server is gone after the runs (`tmux -L mmverify ls`: no server). The second run left one transcript in
~/work's folder under ~/.claude/projects/, outside Mishmeret, so it is not deleted here. It holds this line, not the
ring's words.

## The design

- **One function.** `term_send` (mishmeret/term.sh:71-74) is the one typing path, and the change is there. No other
  code calls `send-keys` or `send-text` (`grep` over mishmeret/).
- **`-l` changes no caller.** Every caller passes a line of text:
  - agents.sh:101-131: the start, resume and echo lines;
  - agents.sh:156 and :164, `typed_then` and `type_to`: /clear, /exit and the rings;
  - agents-morning.sh:244, `type_in`: its finish line, /clear and /exit (:257, :263, :438);
  - agents-morning.sh:539: `$FINISH`.
  None passes a key's name, so no meaning changes.
- **The pause's cost.** It is 0.5 s at each call. A day's close of `/clear`, then `/exit`, waits 1 s more, and a night
  run of four roles about 2 s, as the plan says.
- **The plan's limits.**
  - wezterm is not measured. Its `send-text --no-paste "$2"$'\r'` is the same single write, and the plan splits it the
    same way.
  - The paste threshold is not measured.
  - Lines standing unsent in panes now are cleared by hand.
  These are said in the plan, and none is a design question.

## Findings

- **LOW 1, the case counts the architect's ring as a Claude Code role's.** "Seven times to a Claude Code role" and "the
  operator's four and the architect's one are in no transcript" include #63 (12:31:11, mishmeret-architect). The
  architect runs under pi, so its ring went through its extension (`type_to`'s `pi_ask`). The ring arrived in its pi
  session at 10:31:10 UTC, at once. The case is six rings to Claude Code roles: the operator's four and the builder's
  two, two of which arrived late. The architect's one is the route that works, which agrees with "pi: not in this
  piece". This is a fix to the case's words, and it does not come back here.

**Verdict: READY ONCE REVISED**, for LOW 1, a fix to the case's words alone, which does not come back here. Its build is
checked here once.
