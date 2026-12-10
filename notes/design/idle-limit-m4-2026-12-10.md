# The `with` finish and Girsa's 12-10 stall: M4 unchanged, one test added (#227)

mishmeret-architect, 2026-12-10. Asked by mishmeret-operator in message #227 (17:51:37), on Girsa's #226, an addendum
to #196 M4 from girsa-operator, read as a request from another project. Read: Girsa's plan,
design-study/IDLE-ROLES-NO-KEEPALIVE-PLAN-OPERATOR.md, at 4423185e6 and its correction a02652b70; Girsa's Board record
(~/work/girsa-board/board.jsonl) for that night; girsa-verifier's transcript 1880498d; main's board.py; and
mishmeret-builder's build on builder-idle-limit (f837ccb and its uncommitted working tree), read only. Not read:
mishmeret-verifier's review of the plan. This adds to notes/design/idle-limit-2026-12-09.md and changes none of its
conditions 1-12.

## The answer in short

- M4 DOES NOT CHANGE, and nothing goes to the Board. The `with` finish did not make the stall. The two roles were
  waiting on each other from 00:08:08, two hours before girsa-builder finished. Under condition 9, girsa-verifier's
  own limit would have finished it 99 s before the `with` rule did.
- Neither change asked about would have started the browser run. If the verifier had been held up, it would have
  waited idle for results the steward was not going to send, for the same 17.7 hours. If the `with` finish were
  dropped for the role's own limit, the verifier would have been finished at the same time.
- THE START HALF is already in the code. On main (board.py:874-875) and in the build (the builder's board.py:884-885),
  a `with` role that is not running falls through to _new_work. One condition, 13: a test pins it. Under the plan's
  start-once rule, that fallthrough is the only way a message starts a `with` role while its partner's session runs.
- WHAT MADE THE STALL: the verifier did not send a line it had promised, because of a read of absence made 10 minutes
  earlier. That is in Girsa's procedures, not Mishmeret's code; the fix is offered below.

## The case, on the record

Times are local (+02:00). The rows are from Girsa's board.jsonl; the transcript's times are UTC and given here local.

| time | record | what |
|---|---|---|
| 23:55:49 | session end | girsa-ui-steward's last session ends, after its finish (301b573f0) |
| 23:56:23 | transcript, ListAgents | girsa-verifier lists the live sessions: seven peers, no girsa-ui-steward |
| 23:57:38 | message #6051 | the verifier's REQUEST to the steward: "My gate and a timing measure on this branch run first; I send my end line before you start - please start on it, not before." |
| 23:57:41 | transcript | "The steward has no live session, so #6051 stays on the Board for its next start." |
| 23:57:56 | session start | the steward's add15b3e, woken "message #6051": the watch started it for #6051, 18 s after it was sent |
| 23:58:21 | status | the steward: waiting-agent for girsa-verifier, "waiting for girsa-verifier's end line (its gate and timing on builder-0pu), then #6051" |
| 00:07:59 | message #6052 | the verifier to the builder: "everything but the browser file checked ... girsa-ui-steward ran its finish (301b573f0) and has no live session ... for its next start" |
| 00:08:08 | status | the verifier: waiting-agent for girsa-ui-steward, "... it has none live" |
| 00:10:09 | transcript | the verifier's last working turn ends |
| 02:10:09 | - | 7,200 s later, its own limit; today's _held does not apply it while the builder lives (board.py:853-854) |
| 02:11:13 | session end | girsa-builder's last session ends |
| 02:11:48 | transcript | /finish-and-exit reaches the verifier. Its finish commit (ebac4b125): "0PU Step 1's verdict waits on girsa-ui-steward's #6051" |
| 17:49:21 | status | the steward: working, on girsa-operator's GO (#6054) |

Read in order:

1. The end line was due at 00:07:59, when the verifier's gate and measure were done (#6052's first words). It was not
   sent, because the verifier believed the steward was not running. It read that at 23:56:23. Its own #6051 started
   the steward 18 s after it was sent, and the verifier never read the sessions again: #6052, its corner and its
   finish all repeat the 23:56 reading (A SENTENCE OF ABSENCE IS A CLAIM).
2. From 00:08:08 each corner named the other, and neither changed for 17.7 hours. Nothing rings a role for a
   message that was never sent.
3. The `with` finish came at 02:11:48, two hours into the stall. It gave the verifier one more turn, its finish, in
   which it read its state and repeated the same belief.

## The two changes asked about

- HOLD THE `with` FINISH WHILE THE SESSION HAS ASKED ANOTHER ROLE SOMETHING. Here the held verifier would have waited
  idle for the steward's results while the steward waited for its end line: the same 17.7 hours, with one more
  session kept open. It would also have lost its finish turn, the one turn in which it read its state again. And
  "has asked" has no reading that holds:
  - The corner is the role's own claim, and here both corners were wrong for 17 hours.
  - The alternative is a message of its own that the receiver has not yet marked done; #6051 stayed open 17.7 hours.
    That would hold every sender until its receiver marks the message done, the builder through every HANDOFF.
  That undoes #395 A's "every role exits at its limit idle", built here as #37 A, so it would be a question for the
  Board, and I would recommend against it.
- DROP THE `with` FINISH FOR THE ROLE'S OWN LIMIT. Under condition 9 the role's own limit already binds a `with`-woken
  session. Here it would have finished the verifier at the first pass after 02:10:09, 99 s before the `with` finish
  did. The `with` finish only ends a session sooner when the partner goes first, and it does not decide this case
  either way. It is the other half of the `with` start: if the reviewer ever retires the start (offered in
  idle-limit-2026-12-09.md, M4), the finish goes with it. Keep condition 9 as written.

## The start half

Girsa's addendum asks that a `with` role also be started by a message or a Board answer to it. It already is. Main's
due() reads `why = (f"with {oc['with']}" if oc.get("with") in live else None) or _new_work(...)` (board.py:874-875;
Girsa's pin 93798aa has the same at :753-754). The build keeps that fallthrough behind its once-per-partner-session
rule: `(f"with {oc['with']}" if _with_due(...) else None) or _new_work(...)` (the builder's board.py:884-885).

What changes is which path carries the start. Today, while the partner lives, the `with` clause starts the role
whatever came for it. Under the start-once rule, once that start is used, _new_work is the only path left. The
build's test stops before it. At "not started again by the same builder session" (the builder's
tests/test_board.py:1597-1598) it asserts no start and never then sends the role a message. A change that read the
start-once rule as "not started again" at all would pass.

## Conditions (numbered after idle-limit-2026-12-09.md's 1-12)

13. In the piece's tests: after a `with` role's start for its partner's session is used and the role is finished, a
    message to it starts it (`start`, "message #N") while that partner session lives, and so does an answer to its
    item. With its partner not running, the same. Shown red with the fallthrough taken out for a `with` role (for
    example, `_new_work` reached only when `oc.get("with")` is unset). It is inside condition 9 and #36 A. It pins what
    Girsa's addendum asks and changes no rule.

## Offered, not conditions

- FOR GIRSA (girsa-operator's to take to its roles, girsa-architect's to weigh):
  - A line promised in a request is sent on the Board when it falls due, whatever the sender believes of the
    receiver, since a Board message starts a role that is not running (docs/REFERENCE.md, "Messages between roles").
    Main's `board.py send` tells the sender so: "send nothing more - the watch rings it into ROLE's session when
    idle, or starts ROLE by it" (board.py:1450-1451). At Girsa's pin it said "now send it to girsa-ui-steward's
    session as well" (the transcript, 23:57:38). Girsa's next pin move brings the new words where its watch rings.
  - Simpler still: a request that must not start before the sender's own runs end is sent when they end. Then there
    is no second line to lose.
- FOR MISHMERET, a candidate with one case: a mutual wait shows in the corners. Counted by the appendix's script:
  - Girsa's record (2026-10-09 to 2026-12-10): 580 times two corners named each other with no message between them
    afterwards, 21 of them lasting an hour or more. This one is the longest at 17.7 hours; the next is 4.8 hours
    (girsa-architect and girsa-verifier, 11-04).
  - Mishmeret's record (2026-11-05 to 2026-12-10): 21, none lasting an hour.
  - The 21 were not read one by one. Most short ones are a corner not yet moved after a HANDOFF.
  - A check would need the open messages as well as the corners: #6051 was open on the steward's side, held on
    purpose.
  - Not proposed: there is one stall on the record.

## The operator's other point

"Whether Girsa's watch ran that night." It started and finished roles: the steward's start row is woken
"message #6051", due()'s reason for a start, 18 s after #6051; and /finish-and-exit reached the verifier 35 s after
girsa-builder's last session ended (02:11:13 to 02:11:48).

## Measured and read

- Girsa's Board rows from 2026-12-09 23:00 on, for the builder, verifier and steward: messages, dones, sessions and
  corners, read with a one-off script over board.jsonl (read only).
- girsa-verifier's transcript 1880498d (UTC): ListAgents at 21:56:23Z (the full list read: no girsa-ui-steward),
  #6051 at 21:57:38Z, its words at 21:57:41Z, its last turn's end at 22:10:09.387Z, and the finish prompt at
  00:11:48.766Z.
- The mutual waits: the appendix's script, `python3 mutual.py BOARD.jsonl 60`, run on ~/work/girsa-board/board.jsonl
  and ~/work/mishmeret-board/board.jsonl, status 0 each.
- Read: main's board.py:841-913 and 1432-1453; the builder's board.py:841-900 and tests/test_board.py:1545-1615
  (uncommitted); Girsa's board.py at 93798aa :745-760; docs/REFERENCE.md:336-360.

## Not measured

- Whether the 21 mutual waits of an hour or more were stalls.
- What Girsa's finish command asks of a promised line. Its .claude/commands/finish.md was not read.

## Appendix: the script, as run

```python
"""Mutual waits on a Board's record: role A's corner waiting-agent for B while B's corner is waiting-agent for A,
with no message between A and B after the later of the two waits began. A wait ends when either corner changes or
a message passes between them; a corner re-set to the same wait keeps it open. Prints each such wait over MIN minutes, and the count. Usage: mutual.py BOARD.jsonl MIN"""
import json, sys
from datetime import datetime
rows = [json.loads(l) for l in open(sys.argv[1])]
MIN = float(sys.argv[2])
t = lambda s: datetime.fromisoformat(s)
corner = {}            # role -> (state, waiting_for, ts)
open_ = {}             # frozenset(A,B) -> start ts
found = []
def close(pair, ts, why):
    s = open_.pop(pair, None)
    if s is not None:
        found.append((pair, s, ts, why))
for r in rows:
    ty, ts = r.get("type"), r.get("ts")
    if ty == "status":
        a = r.get("role")
        corner[a] = (r.get("state"), r.get("waiting_for"), ts)
        for pair in [p for p in open_ if a in p and not (r.get("state") == "waiting-agent"
                                                          and frozenset((a, r.get("waiting_for"))) == p)]:
            close(pair, ts, f"{a} set its corner: {r.get('state')} {r.get('waiting_for') or ''}".strip())
        st, b = r.get("state"), r.get("waiting_for")
        if st == "waiting-agent" and b and corner.get(b, (None, None))[:2] == ("waiting-agent", a) \
                and frozenset((a, b)) not in open_:
            open_[frozenset((a, b))] = ts
    elif ty == "message":
        pair = frozenset((r.get("role"), r.get("to")))
        if pair in open_:
            close(pair, ts, f"message #{r.get('msg')} {r.get('role')} -> {r.get('to')}")
end = rows[-1].get("ts")
for pair in list(open_):
    close(pair, end, "still open at the record's end")
long = [(p, s, e, w) for p, s, e, w in found if (t(e) - t(s)).total_seconds() / 60 >= MIN]
for p, s, e, w in long:
    print(f"{' + '.join(sorted(p))}: {s} to {e} ({(t(e) - t(s)).total_seconds() / 3600:.1f} h) - ended by {w}")
print(f"{len(found)} mutual waits in all; {len(long)} of {MIN:g} minutes or more; record {rows[0].get('ts')} to {end}")
```
