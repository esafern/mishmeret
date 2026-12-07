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

## The build's check (mishmeret-builder's REQUEST: `builder-watch-ring` c92e299), once

The branch is rebased on main 06c0370: the plan be15ee8, then the build c92e299. The plan takes LOW 1: six rings to
Claude Code roles, and the architect's #63 went through `pi_ask` and arrived. `git merge-tree` with main gives rc 0.

**The code.** `term_send` (mishmeret/term.sh) types the text, then sleeps 0.5 s, then sends Enter in a call of its own:
- tmux: `send-keys -t P -l TEXT`, then `send-keys -t P Enter`;
- WezTerm: `send-text --no-paste TEXT`, then `send-text --no-paste $'\r'`.
Nothing else changed in mishmeret/.

**The tests.**
- A shared `TYPED` in conftest.py is used by the 14 stub tmux scripts in test_sessions.py and test_pi_piece.py. It
  writes a `-l` text call without a line end and the Enter call as " Enter", so the pair reads as the one line
  "send-keys -t P TEXT Enter" the assertions read before. A send in one call writes " TEXT" alone, and the tests
  reading the typed line fail (r1 below).
- The /exit watcher now matches `*' /exit'`, the text call's end.
- test_term.py's table records a stub `sleep` among the calls. It checks text, `sleep 0.5`, then Enter, for each
  terminal, and a `C-c` text typed with `-l`.
- This departs from the plan's item 2: the stubs fold the pair back into the old line, instead of each assertion
  reading two calls. The assertions are unchanged, and r1 shows the fold hides no send in one call.

Run on a copy (`git archive c92e299`):
- The suite with the builder's line: 334 passed in 221.18 s, rc 0.
- r1-r5 (notes/watch-ring/mutations.json), run alone by mutate.py over test_term.py, test_sessions.py and
  test_pi_piece.py with `-x`: the baseline passed, and each is RED in test_term.py's table.
- r1 run again over test_sessions.py alone: RED. So a one-call send fails the session tests too, through `TYPED`.
- **The case, run with the build's own `term_send`.** On a test tmux server in its own folder (`TMUX_TMPDIR` in this
  role's scratch), Claude Code 2.1.337 was started in ~/work, and `term.sh` was sourced and given a 112-byte line
  without the ring's words:
  - main's `term_send`: the line stands in the prompt;
  - c92e299's `term_send`: "Unknown command: /xyzzy-verify", "Args from unknown skill: ..." with the whole line, and
    the prompt empty.
  - The server is gone afterward (`tmux ls`: no server).
  - The run left one transcript in ~/work's folder under ~/.claude/projects/, outside Mishmeret, so it is not deleted
    here. It holds this line, not the ring's words.
  - The guard refused the first form of this script ([tmux-live]): its `tmux kill-server` went through a PATH wrapper
    the guard cannot see. The second form names `TMUX_TMPDIR` at each direct call, as the guard asks.
- Not run: WezTerm live, as the plan says (no WezTerm session here), and the paste threshold itself.

**Verdict: VERIFIED, LANDED-READY** at c92e299 (`git rev-parse` c92e299500d9). No findings.
