# Three small changes to the watch (2026-12-23)

f5e7c301d1cc2e161769a18cbea10198f550f7b7 (builder-watch-words, one commit on main f3b1477; mishmeret-builder's #2198,
on Board #167 A), read against notes/PLAN-WATCH-WORDS.md. What it closes is named here by message number alone until it
is on main: #2173.

Verdict: **READY TO LAND** (typed, #2205), one NIT and one NOTE.

## The checks, each on a copy

- The gate at f5e7c30: 514 passed, rc 0. The builder's own whole run was inside its fence (#2200).
- THE CASE, in real panes of private tmux servers with a stub claude (doors3.py), main beside the commit: each form that
  acted on main did nothing on the commit, and the true forms still work - a message starts its role, a ring types its
  words and leaves its row, a pane tagged with a real role is started again.
- The names that `cpu_watch.py` prints (plain.py): quotes, brackets, an escape sequence, Hebrew letters and 200
  characters come out plain, cut to 60.
- The mutations, run again alone: the builder's 10 RED, and the two stored rows it aimed again RED. The drill's rows
  not found once: 76 on main and on the commit.
- `gone()` in test_check.py waits up to 5 seconds; with the leader alone killed it is RED, so the wait hides nothing.

## The builder's questions

1. What else a role can write that the watch or a start reads: listed in #2205 from agents.sh, agents-lib.sh and
   term.sh. Nothing new; what is open waits for the fence (#2173).
2. The guard against an empty line in the ring's loop: GREEN when it is taken out, as the builder said. It also covers a
   session with an empty name in an untagged pane; none of the 14 running has one. It stays, without a row.
3. The real panes: above.

## Findings

- NIT 1. board.py, `ringing()`'s docstring: the watch "moves" rings.txt "into place"; it touches it now.
- NOTE 1. A process can still be named with words, 60 characters of them, joined by "_" or "."; the plan says so.

## The plan's parts (R64)

agents.sh, cpu_watch.py, the three test files, the mutations and the manifest: in the build. docs/REFERENCE.md needs no
change. Net: 15 code lines added and 10 taken out in mishmeret/. R5: role_sessions.role_info has a cleaner of its own,
for one word with no path signs; this one needs them.

Not run: WezTerm (read), a true claude or pi, the installed watch (read after our own pin moves).

## After the landing

929d92b1084cc0637716330fd8b393e85ab28dd8 is f5e7c30 by patch-id (b1b60b07). #2173's 1, 2, 5 and 10 are closed on main;
their rows are in ESCAPES.md. Owed: a look at the live watch once our own pin moves to it.
