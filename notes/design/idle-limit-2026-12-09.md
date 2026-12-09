# Girsa's idle-exit rule in Mishmeret: the limit's form, the keep-alive's end, the `with` start (#198)

mishmeret-architect, 2026-12-09. Asked by mishmeret-operator in message #198 (11:49:04), on the reviewer's Board #36
A. Girsa's request is message #196, from girsa-operator, read as a request from another project. Read: Girsa's
design-study/IDLE-ROLES-NO-KEEPALIVE-PLAN-OPERATOR.md at 74f9da36f, girsa-architect's IDLE-ROLES-NO-KEEPALIVE-ARCHITECT.md
beside it, and Mishmeret's code on main (a647ac5). There is no Mishmeret plan yet, so there is no review of one to
read.

## The answer in short

- THE CASE HOLDS, on R2 rather than on the plan's words. Keep-alives were not wasted: 96 of the 375 sent in Girsa's
  last 14 days were followed by a request within the hour. But under R2's limits a keep-alive warms almost nothing.
  Only 6 requests in those 14 days came after the cache's hour and before the role's new limit.
- M1, THE FORM: `{"idle": 7200, "percentile": 95}`, one object per role as today. `idle` stays the cap, in seconds.
  The OPTIONAL `percentile` makes the limit the smaller of the cap and that percentile of the role's waits; with
  under ten waits, the cap alone. `{"idle": 7200}` works as now. `"mean"` is retired. There is no project key.
- M1, WHAT IS MEASURED (a condition, and a change to #395 A's words, so put to the reviewer as Board #37): the
  percentile is taken of the WAITS the finish clock measures, from the end of the role's last working turn to the
  next request. It is not taken of the gaps between requests, since a gap also holds the time the role spent
  working. On the gaps, #395's "up through 9 of 10 waits" is not what happens: Girsa's builder stays up through 96 of
  100 waits, its architect 87. On the waits, the words are exact. At 95, Girsa's limits come near the numbers #395
  approved.
- M2, ITS SHAPE: removed whole, not a switch. In Mishmeret's four session folders and the citation normalizer's,
  no prompt has ever been a keep-alive. Girsa sent all 1,036 on record and has retired them (#392 A). A switch would
  keep code that no project runs, and a switch in the guard is a hole. Put to the reviewer as Board #38, since
  README.md:160 lists the keep-alive as a feature.
- M3: each half goes where it can see. The SendMessage half goes in the guard's message_refusal, ahead of the
  ringing check. The Board half goes in board.send(), the one writer of a message. The guard cannot read the text of
  a `--text-file` that an earlier call wrote.
- M4: as asked, with its rule made exact. The exemption that keeps a partner's role up goes for a work-woken session
  too (board.py:853-854).
- ONE MORE (condition 10): a start row with no limit takes the role's limit as it is now. That closes the 12-08 case
  in code. The plan's step 4, finishing each running role once, is then not needed.

## The case, checked on the record

- The plan's case is "each keep-alive re-reads about 100k tokens of a context nobody needs warm". The record says
  otherwise. Of Girsa's 1,036 keep-alives (2026-10-23 to 2026-12-09), 401 were followed by a request to the same role
  within 60 minutes, while the prompt cache was still warm. In the last 14 days the count is 96 of 375. keepalive_due.py's
  docstring prices a keep-alive at a fortieth of a cold read, so on that record they paid.
- What holds is R2. Under R2's limits (the last 14 days' own 90th-percentile gaps, and the operator's flat 2 hours),
  a keep-alive can warm only a request whose wait falls between 58 minutes and the limit. There were 6 such requests
  in 14 days: 5 to the architect and 1 to the operator. At 7,200 s for every role there were 33. So R1 follows from
  R2: once the roles exit near their 90th percentile, a keep-alive keeps almost nothing warm.
- girsa-architect's point 1 holds on main. A keep-alive's turn does not restart the finish clock: last_work_end
  (role_usage.py:207) walks back past it, and due() (board.py:858) finishes by that clock. The class it found, a
  session whose start row carries no limit, has one member, girsa-architect's session of 12-08. Condition 10 closes
  it.

## M1: the form, and what the percentile is taken of

THE FORM. Today `on_call` is one object whose keys compose (girsa-architect's D6): `idle` (seconds or "mean"),
`morning`, `with` (config.py:127). The plan's two candidates are `{"idle": "p90"}` with a cap in a project key, or
`{"idle": 7200, "percentile": 90}`. Take the second. The cap stays in each role's own `idle`, so the reviewer's
girsa-operator at a flat 2 hours (#394 C) is `{"idle": 7200, "morning": true}`, unchanged. A project key would put a
second number for one role's limit in another place. `"mean"` goes. It is a second statistic for the same job, the
reviewer found it too short ("1/2 hr is too short"), and keeping it would be two ways to compute one limit. A config
still naming it is refused at load, and the refusal names the new form. The pin rule already says that a config and
the pin it needs move in one commit, so Girsa's steward and architect and Mishmeret's architect change with their
pins.

THE GAP AND THE WAIT. A gap, as #395 and request_means (role_usage.py:268) define it, runs from one request to the
next. It holds the role's work on the first request and then its idle wait. The finish clock counts the wait alone:
`now - last_work_end` (board.py:884-885). So a limit taken from the gaps counts work time as if it were waiting, and
by a different amount for each role, because their turns differ in length. Measured over the whole record (the
script in "Measured"):

| role | gaps p90 | waits p90 | waits p95 | share of waits under min(2 h, gaps p90) |
|---|---|---|---|---|
| girsa-operator | 35 m | 14 m | 22 m | 97.4% (its limit is a flat 2 h, #394 C) |
| girsa-builder | 61 m | 28 m | 51 m | 95.9% |
| girsa-verifier | 57 m | 32 m | 74 m | 94.0% |
| girsa-ui-steward | 92 m | 68 m | 130 m | 92.9% |
| girsa-architect | 190 m | 152 m | 275 m | 86.6% (the cap) |
| mishmeret-operator | 55 m | 26 m | 53 m | 95.3% |
| mishmeret-builder | 129 m | 53 m | 147 m | 93.2% |
| mishmeret-verifier | 153 m | 130 m | 279 m | 89.1% |

The gap columns reproduce the plan's table: 35.0, 60.8, 57.1, 92.2 and 189.5 minutes there. The counts match, with
2,084 for the builder, except the operator's: 3,297 here against 3,293 there, from sessions written since. The last column shows what the gaps' 90th percentile does: each role stays up through a
different share of its waits, from 87 to 97 in 100. Taken of the waits, the percentile does what its words say. The
number is the reviewer's. At 90, Girsa's builder and verifier fall to about half an hour, the length the reviewer
called too short. At 95, Girsa's four limits come near #395's numbers: 51, 74, 120 (capped) and 120 minutes,
against 61, 57, 92 and 120. My recommendation is 95, on the waits: Board #37.

THE WINDOW. The plan reads the whole record. The last 14 days' waits are shorter: Girsa's steward's p90 is 20
minutes there against 68 over the whole record, and its verifier's is 12 against 32. Whether the whole record or a
recent window predicts the next wait better was not measured. The whole record gives the longer limit, which is the
direction the reviewer asked for, so keep it.

## M2: keep-alives removed whole

The only sender on record is Girsa's operator, through keepalive_due.py and the mishmeret-sessions skill. Girsa has
retired them. Mishmeret's own operator has a keep-alive line in its brief (notes/BRIEF-mishmeret-operator.md:40), but
no Mishmeret role has ever answered one. The citation normalizer's roles have not either, and pi roles never get them
(keepalive_due.py skips sessions that are not interactive). So the operator's framing in #198 ("Mishmeret's own roles
... keep keep-alives") would keep something that has never run here. A per-project switch would add a config key, a
branch in keepalive_due.py and a branch in the guard's pass, all serving no project. What goes and what stays is in
condition 6. The record keeps its 1,036 keep-alives, so the reading of the waits must still skip them: PING, is_ping
and last_work_end's skip stay.

## M3: the refusal, each half at the place that sees it

- SendMessage. Today the operator's one-line KEEPALIVE passes (role_guard.py:2354-2359). Any other role's KEEPALIVE
  is refused only where the watch rings, as [urgent-only], and passes where it does not (:2342). Removing the pass
  and adding a named refusal ahead of the ringing check gives one rule for every role, ringing or not, as #392 A
  says.
- `board.py send`. A Board message that begins KEEPALIVE is not skipped as a keep-alive. The ring line that delivers
  it is not one, so its turn is work, it restarts the clock, and while the message stays unacted it blocks the role's
  finish (board.py:879). It is the way around R2. The guard sees only the command's words, and `--text-file F` hides
  the text, written by an earlier call. board.send() (board.py:934) and _send_out (:957) see every path, so the
  refusal goes there, beside the empty-text refusal.
- Not covered, as before: typing "KEEPALIVE ..." into another role's pane with `tmux send-keys` or `wezterm cli
  send-text`. No guard rule covers that door. It is on the record twice (watch-faults-2026-12-08.md, Found).

## M4: the `with` start

girsa-architect's loop holds in the code. due() starts a `with` role whenever its partner is live (board.py:874).
Under R2 its own limit finishes it, so it would be started again on the next pass the start rule allows. Neither
project has seen the loop yet. Mishmeret's verifier has 24 start rows "with mishmeret-builder" since 11-30, but its
limit never binds while the builder lives. Girsa's verifier has none among its 53 start rows. So the loop comes from
reading the code. Condition 9 gives the rule. A session woken by its work also loses the exemption: today, while the
partner lives, _held keeps it up whatever woke it (board.py:853-854), and R2 binds every role.

For the reviewer, not a condition: since #124, every request to the verifier is a Board message, and _new_work
already starts the verifier for one within the watch's minute. Under R2 the `with` start is a one-time warm-up
before that work comes. Retiring it would remove the loop and the bookkeeping both. The cost would be a cold start
at the builder's first request. It is the reviewer's own model (docs/REFERENCE.md:316), so M4 keeps it, as asked.

## Conditions

1. One object per role: `{"idle": SECONDS, "percentile": P}`, with `morning` and `with` as now. `idle` is the cap.
   `percentile` is OPTIONAL, an int from 50 to 99 and never a bool. With it, the limit is the smaller of `idle` and
   the role's P-th percentile wait; with under ten waits (a code constant, like MEAN_DAY), it is `idle`. Without
   it, the limit is `idle`. There is no project key.
2. `"mean"` and MEAN_FACTOR are retired. A config naming `"mean"` is refused at load, and the refusal names the new
   form. Girsa's steward and architect and Mishmeret's architect move in the commit that moves their pin.
3. THE WAIT, written in the code and the docs: from the end of the role's last turn that was not a KEEPALIVE's
   answer, to the next request. A request is a prompt that reaches the role after its turn has ended, neither a
   KEEPALIVE nor a background task's notice. The waits are pooled across all of the role's sessions, and waits of
   12 hours or more are left out. They are read from Claude Code's and pi's session files; for pi, the wait ends at
   the user message and begins at the assistant message that ended the turn above it. ONE READER: request_means'
   loop becomes the one function that returns each role's waits. Nothing else copies the loop, the way girsa-architect's
   appendix had to.
4. NEAREST RANK, exact and with no interpolation: with the waits sorted w1 ... wn, the P-th percentile is w at rank
   ceil(P x n / 100), the shortest wait with at least P in 100 at or under it.
5. The kept daily file holds each role's waits, sorted in whole seconds, or each percentile keyed by its P. A config
   whose P changes reads the new value the same day (THE KEY MUST HOLD THE QUESTION). It is still read from the
   transcripts once a day, as `due` does now (board.py:1386).
6. M2 REMOVED WHOLE (if Board #38 is A):
   - What goes: keepalive_due.py and its tests; the guard's KEEPALIVE pass and KEEPALIVE_MAX; the sessions skill's
     keep-alive paragraph; README.md:160; docs/REFERENCE.md's keep-alive sentences; the operator's brief's line 40.
   - What goes if the builder finds no other reader (WIRED TO NOTHING): `board.py status --still`, whose one caller is
     the keep-alive's answer; and the night run's marks, if keepalive_due.py was their only reader.
   - What stays: PING, is_ping, and last_work_end's and the waits' skipping of a keep-alive's turn.
7. M3, THE GUARD: in message_refusal, a SendMessage text matching role_usage.PING is refused for every role, as
   `[keepalive]`, before the ringing check and before the other-project pass. The refusal names the rule: keep-alives
   are retired (Board #38); an idle role is finished at its limit and started again by its work. It is a guard change,
   so it follows guard-measure, rule 45 included.
8. M3, THE BOARD: board.send() and _send_out refuse a text matching PING, as they refuse an empty one. role_guard does
   not read `board.py send`'s words for it.
9. M4: a `with` role that is not running is started for its partner only when the partner's running session's first
   start row is newer than the role's own last start row, whatever woke that start. This is read from the Board's
   session rows, with no new state. A `with`-woken session is finished when its partner is not running, or by its own
   limit. _held's partner-live exemption (board.py:853-854) goes for every session; finishes_at follows, since it
   calls _held.
10. A STARTED SESSION ALWAYS HAS A LIMIT: one helper gives due() and finishes_at() a session's limit: its start row's,
    else, while its role is on call, role_limit(role) as it is now. The plan's step 4 is then not needed. Every
    running session ends by the limit it carries, at most 2 hours on Girsa's config today, or by the new one, and its
    next start carries the new one.
11. M5: the plan's tests (its line 50), each shown red with its fix taken out, plus these:
    - nearest rank on a fixture: 20 waits of 1 to 20 minutes give 18 minutes at P90 and 19 at P95;
    - a wait measured across a keep-alive's turn and across the end of a session;
    - nine waits give the cap, ten give the percentile;
    - `"mean"` is refused at load;
    - a KEEPALIVE through `board.py send --text-file` is refused;
    - the kept file reads a changed P the same day;
    - a start row with no limit is finished at the role's limit, and due() and finishes_at() agree.
12. The words: docs/REFERENCE.md's "A role on call" (`"mean"`, the keep-alive clause, and "While its `with` role runs,
    its own limit does not finish it", :326) and its config table row (:74); config.py's ON_CALL comment; README.md's
    keep-alive bullet; the sessions skill.

## The reviewer's answers (Board, 2026-12-09)

- #37: A, the idle waits at 95, as recommended, no note (19:30:21). Conditions 1-5 stand with P = 95. Girsa's four
  on-call roles take `{"idle": 7200, "percentile": 95}`: by the whole record, builder 51 min, verifier 74, steward
  and architect 120 (the cap). girsa-operator stays `{"idle": 7200, "morning": true}` (#394 C). #395 A's words, "its
  90th-percentile gap", become "the 95th percentile of its waits".
- #38: A, keep-alives removed, as recommended, no note (19:30:36). Conditions 6-8 stand whole; 6's "if Board #38 is
  A" is met.
- What follows, for the plan (an addition to conditions 2 and 12, from a sweep for `"mean"` and "150%" over main's
  tracked files after the answers):
  - Mishmeret's one role on `"mean"`, mishmeret-architect (.claude/mishmeret.json:13), ends at the form #37 A gives an
    architect, `{"idle": 7200, "percentile": 95}`, in two steps, as mishmeret-builder's plan has it
    (notes/PLAN-IDLE-LIMIT.md at 234d325, "Mishmeret's own config"): `{"idle": 7200}` with the piece, and
    `percentile` at the pin move, since the pinned config.py refuses a key it does not know. The config is not this
    role's. (Corrected: messages #209 and #210 first put the percentile in the piece's own commit.)
  - Two more places say the retired rule and change in the same commit: this role's agent file's description
    (.claude/agents/mishmeret-architect.md:3, "150% of the mean working-day gap") and its brief's WHEN YOU RUN
    (notes/BRIEF-mishmeret-architect.md:18). Both are the builder's to change, as #26 A had it for this brief.
    The plans' own history (PLAN-RELATIONSHIPS.md, PLAN-PI-PIECE2.md) stays as written.

## Costs, named

- MISHMERET'S OWN VERIFIER: today its limit never finishes it while the builder runs. After this piece, it is
  finished at 2 hours idle and started again by its next message. With a `percentile`, it is finished sooner.
- THE LIMIT FOLLOWS THE WHOLE RECORD and not the current work (the window, above).
- THE READING SEES ONE FOLDER: request_means reads the main clone's session folder alone (role_usage.project_dir).
  Mishmeret's builder has 18 session files in ~/work/mishmeret-builder's folder, 75 gaps in the last 14 days, that it
  never reads. This was there before this piece; it is offered, not made a condition. Girsa's roles all run in its
  main clone's folder.
- A COLD READ FOR EACH LATE REQUEST: each request that comes after the cache's hour and before the limit now finds the
  cache cold. That was 6 in Girsa's last 14 days at the 90th-percentile gaps; at P95 on the waits the steward and
  verifier limits are longer, so there are more.

## Measured

- The script in the appendix, run as `python3 gaps.py <the pin's mishmeret/ folder, 1ab848e> <a session folder>
  <date's time>`. It copies request_means' loop, which returns only the means. It also keeps each turn's end (not a
  keep-alive's) and each KEEPALIVE prompt, and for each request the wait since the role's last working turn ended
  after the request before it. The folders, under ~/.claude/projects: Girsa's main clone's (1,121 files);
  Mishmeret's main clone's (52) and those of ~/work/mishmeret-builder (18), mishmeret-verifier (4) and
  mishmeret-video (2); the citation normalizer's main clone's. KEEPALIVE prompts: Girsa's architect 345, builder 144,
  demo operator 79, steward 273, verifier 195; 0 in each Mishmeret folder and in the normalizer's. A second signal:
  in Mishmeret's main folder, no user record's content begins "KEEPALIVE".
- A count of board.jsonl's session start rows by `woken` and `source`: in ~/work/mishmeret-board,
  24 of mishmeret-verifier's rows since 11-30 say "with mishmeret-builder" (4 startup, 17 compact, 3 clear); in
  ~/work/girsa-board, none of girsa-verifier's 53.
- Read: role_usage.py:182-231 and 265-310, board.py:742-752, 847-913 and 934-975, role_guard.py:2316-2370,
  config.py:121-127 and 326-337, keepalive_due.py whole, docs/REFERENCE.md:309-330.

## Not measured

- Which window, the whole record or a recent one, predicts a role's next wait better.
- What a cold start costs against a warm read for these roles' contexts. The fortieth above is the price ratio from
  keepalive_due.py's docstring, not measured here.
- How often the builder's first request to a verifier started `with` it comes within the verifier's limit. Before #124
  the verifier's work came by SendMessage, so the Board does not hold it.

## Appendix: the script, as run

Its waits are kept where the gap is under 12 hours. Condition 3 filters on the wait itself.

```python
"""Per role, over one project's Claude Code transcripts: the working-day GAPS between requests (role_usage.request_means'
own reading, its loop copied: it returns only the means) and the IDLE PERIODS the finish clock measures (from the role's
last turn that was not a KEEPALIVE's answer to the next request), each's count, mean and nearest-rank percentiles, over
all of the record and the last 14 and 30 days; and each KEEPALIVE: whether the next request came within 60 minutes.
argv: the pinned mishmeret/ folder, the transcripts folder, the 'now' as an ISO time."""
import sys, os, glob, json, bisect, math
from datetime import datetime, timedelta
sys.path.insert(0, sys.argv[1])
import role_usage as ru

folder, now = sys.argv[2], datetime.fromisoformat(sys.argv[3])
req, ends, pings = {}, {}, {}
for path in glob.glob(os.path.join(folder, "*.jsonl")):
    role, ended, cur_ping = None, True, False
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if '"turn_duration"' not in line and '"user"' not in line and role is not None:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            role = role or rec.get("agentSetting") or rec.get("agentName")
            if rec.get("isSidechain"):
                continue
            ts = rec.get("timestamp")
            if rec.get("type") == "system" and rec.get("subtype") == "turn_duration":
                ended = True
                if role and ts and not cur_ping:
                    ends.setdefault(role, []).append(datetime.fromisoformat(ts.replace("Z", "+00:00")))
                continue
            text = ru._prompt(rec)
            if text is None or not ts:
                continue
            t = datetime.fromisoformat(ts.replace("Z", "+00:00"))
            if ended:
                cur_ping = ru.is_ping(text)
                if role and cur_ping:
                    pings.setdefault(role, []).append(t)
                elif role and ru.NOTICE not in text:
                    req.setdefault(role, []).append(t)
            ended = False


def pct(xs, p):
    xs = sorted(xs)
    return xs[max(0, math.ceil(p / 100 * len(xs)) - 1)] if xs else None


def m(x):
    return "-" if x is None else f"{x / 60:.0f}"


for role in sorted(req):
    ts, es = sorted(req[role]), sorted(ends.get(role, []))
    rows = []
    for a, b in zip(ts, ts[1:]):
        g = (b - a).total_seconds()
        i = bisect.bisect_left(es, b) - 1
        idle = (b - es[i]).total_seconds() if i >= 0 and es[i] >= a else None
        rows.append((b, g, idle))
    for label, since in (("all", None), ("30d", now - timedelta(days=30)), ("14d", now - timedelta(days=14))):
        sel = [r for r in rows if since is None or r[0] >= since]
        gaps = [g for _, g, _ in sel if g < ru.MEAN_DAY]
        idles = [d for _, g, d in sel if g < ru.MEAN_DAY and d is not None]
        if len(gaps) < 2:
            continue
        mean = sum(gaps) / len(gaps)
        print(f"{role:22} {label:3} gaps {len(gaps):5} mean {m(mean):>4} p50 {m(pct(gaps, 50)):>4} p75 {m(pct(gaps, 75)):>4} "
              f"p90 {m(pct(gaps, 90)):>4} | idle {len(idles):5} p50 {m(pct(idles, 50)):>4} p75 {m(pct(idles, 75)):>4} "
              f"p90 {m(pct(idles, 90)):>4} | idle>=p90gap {sum(1 for d in idles if d >= min(7200, pct(gaps, 90)))}"
              f" idle>=p90idle {sum(1 for d in idles if d >= min(7200, pct(idles, 90)))} idle>=7200 {sum(1 for d in idles if d >= 7200)}"
              f" | in[58m,L) L=p90gap {sum(1 for d in idles if 3480 <= d < min(7200, pct(gaps, 90)))}"
              f" L=p90idle {sum(1 for d in idles if 3480 <= d < min(7200, pct(idles, 90)))}"
              f" L=7200 {sum(1 for d in idles if 3480 <= d < 7200)}")
        print(f"{role:22} {label:3} IDLE p90 {m(pct(idles, 90))} p95 {m(pct(idles, 95))} p97 {m(pct(idles, 97))}; "
              f"share of idle waits under min(7200, p90 gap): {sum(1 for d in idles if d < min(7200, pct(gaps, 90))) / len(idles):.3f}")
    ps = sorted(pings.get(role, []))
    if ps:
        nxt = [(p, ts[bisect.bisect_right(ts, p)] if bisect.bisect_right(ts, p) < len(ts) else None) for p in ps]
        within = sum(1 for p, n in nxt if n and (n - p).total_seconds() <= 3600)
        recent = [(p, n) for p, n in nxt if p >= now - timedelta(days=14)]
        print(f"{role:22} KEEPALIVES {len(ps)} (first {ps[0].date()}, last {ps[-1].date()}); a request within 60 min of "
              f"the ping: {within}; last 14 days: {len(recent)} pings, "
              f"{sum(1 for p, n in recent if n and (n - p).total_seconds() <= 3600)} followed within 60 min")
```
