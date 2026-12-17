# Review: guard-measure's rule 45 runs the time check and 1a's id check (`operator-measure-time` beabc29), 2026-12-17

mishmeret-operator's REQUEST #1280, on Board #105 A (the reviewer: "Now, before 7 lands") and this role's LOW 1 on
1a's build (#1263: rule 45 blind to 1a). Branch `operator-measure-time`, head
beabc29fc14fcfeab38aff9f33db9cd99b022a56, one commit on main a02a8cf. It changes five files:
.claude/skills/guard-measure/rules.py, decide.py, SKILL.md and self-check.json, and tests/test_guard_measure.py.
Checked once at its head, on copies in `<scratch>/md/`: `gate/` and `mut/` (`git clone -s` at the head), `new/` (`git
archive` of the head) and `old/` (of a02a8cf), plus `ib/old/` (an archive of main 6e66fb9, the guard before 1a).

## The case

At a02a8cf, rules.py's LEFT_OUT holds `"time_refusal": "judged against the clock - the same code on both sides of rule
45"`. Since 1a, `time_refusal` carries the id check (`role_guard.py:3391`: `future_time_refusal(text, now) or
id_ahead_refusal(text, state, others)`), so decide.py never ran it. This role measured 1a by a scratch script of its own
(tr.py) for that reason. The case occurs.

## The change, read

- rules.py puts `time_refusal` first in RULES, the place `check()` calls it for a Bash command (`role_guard.py:3679`,
  after `sensitive_tool_refusal` and `tool_refusal`, both in LEFT_OUT). `judge()` hands it `("Bash", {"command":
  command}, cwd, read=read)`, the hook's own call. The existing test holds RULES to `check()`'s calls and their order
  (`tests/test_guard_measure.py:150-151`).
- decide.py adds `board_state` to the names it memoizes for the run. `time_refusal` reaches it through the module at
  call time (`state = state or _once(board_state)`, `role_guard.py:3389`), so the memo takes effect.
- Older guards (R16): every commit that changed role_guard.py from 5bccb49 (the scripts' start) to a02a8cf, 55 of
  them, defines `time_refusal(tool, tool_input, cwd, read=_read)` (53) or the same with `now`, `state` and `others`
  after it (2). Each calls it as `time_refusal(tool, event.get("tool_input") or {}, event.get("cwd") or os.getcwd())`.
  `judge()`'s call fits all 55 (sig.sh).
- The self-check row "rules: every rule the hook runs" pointed at `"check_status_refusal", "piped_check_refusal")`.
  That text left rules.py at 6bcddce (#66, 2026-12-08), and mutate.py prints `NOT FOUND ONCE (0)` for such a row. It now
  points at today's line.

## The checks

THE SUITE: `land.py gate --tree <scratch>/md/gate` gave "421 passed, 3 warnings in 354.00s", rc 0.

THE SCRIPTS' OWN CHECK (the SKILL's line, mutate.py on `mut/`): "BASELINE passed", 21 rows, 21 RED. The three new rows
with `-k rule_45`:
- "decide: each Board read once" is RED on the new test ("each Board's state memoized for the run").
- "rules: the time check run" is RED on it ("assert 'refused [push]' == 'refused [id-ahead]'").
- "rules: the time check as a tool call": `-k rule_45` selects two tests, and both fail. The first `E` line mutate.py
  prints is the older test's (`test_guard_measure.py:49`: decide.py writes a fault on every command). The new test fails
  at its call ("missing 1 required positional argument: 'cwd'"), read on a probe copy (`m3/`).

THE CASE, RUN (case45.sh). Rule 45 ran by the new scripts, the guard before 1a (6e66fb9) against 1a's (a02a8cf, whose
`mishmeret/` the head shares), as `each`. The two sides ran together on this role's extracts of the morning, 30,730
and 246,236 commands:
- Mishmeret: "judged 30730: newly refused 0, newly let through 0, faults 0". Its one false refusal against today's
  Boards (1a's review) is a Write, which rule 45 does not judge.
- The first project: "judged 246236: newly refused 6, newly let through 0, faults 0". The 6 are the three `#495`
  commands, each in two working directories (`[id-ahead]`, "#495 is ahead of this project's Board (its last item
  #480)"). That is the class 1a's round named, and tr.py's 6 at 1a's round.
- The old scripts measured 0 and 0 for 1a (its plan's "judged 245730: newly refused 0"), so the scripts now see 1a.
- Time per side: Mishmeret 4 min 11 s and 4 min 12 s; the first project 69 min 51 s and 69 min 54 s (`date`, written
  by case45.sh). This machine was also running other jobs.

THE TIME HALF ON THE RECORD, from decide.py's own output: `[time-x]` refuses 6 of Mishmeret's commands and 242 of the
first project's, alike on both sides. tr.py on main 6e66fb9's `time_refusal` gave the same 6 and 242. See LOW 1.

THE OPERATOR'S QUESTION, whether rule 45 over the whole record belongs in this check: yes. It is the case the change is
for, run (R2), and its result is above.

## Findings

- LOW 1. "Its time half never refuses a command written in the past" (SKILL.md:67) and "a recorded command, written in
  the past, is never refused by it on either side" (rules.py:8) are false. `[time-x]` refuses a minute left as x with
  or without a date (`role_guard.py`, "A MINUTE LEFT AS X, WITH OR WITHOUT A DATE"). On the record that is 6 and 242
  commands, alike on both sides, and each is judged by the time check alone, ahead of every later rule. A time of
  today later than the clock is refused too, if a recorded command wrote one. The decisions are the hook's own
  (`check()` returns at the same refusal), so only the sentence is wrong. If it is never fixed, a builder reading rule
  45 on a change to a later rule takes it as judging all 276,966 commands by that rule, when 248 are judged by the time
  check alone. The fix: name the class and its count.
- LOW 2. The self-check is in no drill. The row went stale at 6bcddce (#66, 2026-12-08), stayed stale through 51bd82b
  and 8a663d1, and was found by the operator on the way. The monthly drill would print `NOT FOUND ONCE` for such a
  row, but its manifest test enumerates `notes/*mutations*` (`tests/test_mutation_drill.py:160`), and
  `.claude/skills/guard-measure/self-check.json` is the one tracked mutations file outside it (`git ls-files
  '*self-check*' '*mutations*'`). If it is never fixed, the next edit to a line a self-check row names leaves that row
  stale again, unseen until someone runs the self-check by hand. The fix: the manifest names the self-check and the
  test enumerates it. This round or a piece of its own.
- NIT 1. The hand-over says "the three new rows each RED on the new test alone (-k)". `-k rule_45` selects two tests.
  For "rules: the time check as a tool call", the `E` line mutate.py prints is the older test's.

The stale row is an escape (R7): it went unseen by every check from 6bcddce, including this role's check of #66
(notes/reviews/downloads-2026-12-08.md), which ran rule 45 but not the self-check. Its row in
notes/reviews/ESCAPES.md is written when this fix lands.

## The verdict

READY TO LAND, with LOWs 1-2 and NIT 1, none of which blocks it. Net code lines: rules.py +4 (9 added, 5 removed, not
counting its comment), decide.py 0 (one line changed), tests +18; three self-check rows added and one re-pointed. The
search of R5 tried decide.py's own memo loop (`for name in ("_checked_out", "_head")`, now extended, not copied),
`judge()`'s existing dispatch by rule name (extended by one branch), and `role_guard._once`, the per-call memo, which
`time_refusal` still calls on top of the run's cache. None is reinvented.

LANDED as checked: beabc29 and main's 89dc4ff have one patch-id (`git patch-id --stable`: 7d60a6c0), and 89dc4ff is
on main (`git merge-base --is-ancestor`). The stale row's escape is in notes/reviews/ESCAPES.md.

## The round: 18ee5b8 (LOW 1's words), 2026-12-17

mishmeret-operator's REQUEST #1298. Branch `operator-measure-words`, head 18ee5b8f380879d4a854d27124bf47139e758e42,
one commit on 89dc4ff: rules.py (+6 -3: its comment, and LEFT_OUT's first line rewrapped) and SKILL.md (+3 -1).
rules.py's syntax tree is the same at both commits (`ast.dump` equal), so no code changed. LOW 1 taken; NIT 1 the message's
alone; LOW 2 not in this round (a piece of its own, put to the reviewer by the operator). Checked on copies in
`<scratch>/rd/` (`gate/`, `mut/`, `git clone -s` at the head).

THE SUITE: `land.py gate --tree <scratch>/rd/gate` gave "exit 0: 421 passed, 3 warnings in 319.23s", rc 0.

THE SCRIPTS' OWN CHECK (the SKILL's line, mutate.py on `mut/`, by the config's python): "BASELINE passed", 21 rows,
21 RED. The comment's new words hold no row's text a second time.

LOW 1's [time-x] half is right: the sentences now name the class and its counts. The new clause beside it is not.

## The round's findings

- LOW 1 (round). rules.py:10, "a time ahead of the clock it never refuses in a replay, since the run's clock is
  later", is false. The run's clock is later than the moment a command was written, not than the time it wrote: a
  command that held its own day's date with a time ahead stays ahead in a replay run that day before that time.
  decide.py at the head, on a constructed status command holding today's date and 23:59 (`date`: 22:45), wrote
  "refused by the role guard [time-ahead]: '<today> 23:59' is later than the clock (22:45)"; the same with 22:00, and
  with tomorrow's date at 09:00, let through. On the record (ahead.py: Claude Code's transcripts, each distinct
  command and cwd judged by the head's `checked_texts` and `future_time_refusal` at its own record's timestamp; a
  message file read as it stands today): 3 of Mishmeret's 29,994 and 118 of the first project's 245,898 were ahead
  when written, each refused by a replay on its own day before its time; at 22:46 today, 0 and 0. My LOW 1 on beabc29
  named this class ("A time of today later than the clock is refused too, if a recorded command wrote one"); the
  clause says the opposite. SKILL.md:68 names [time-x] alone among the commands to set aside. If it is never fixed, a
  run on a day a role wrote a time ahead judges those commands by the time check alone, on both sides, while the
  comment says no such command exists. The fix: name it beside [time-x] (a command holding the run's date with a later
  time, [time-ahead], alike on both sides), or drop the clause.
- NIT 1 (round). SKILL.md:68's counts, 6 of 30,730 and 242 of 246,236, carry no date. They are this role's extracts
  of the morning of 2026-12-17 (V303); the record grows, so a later run's [time-x] count differs from them with no
  change to the guard. rules.py's comment dates them by "LOW 1 on beabc29". The fix: "on the extracts of 2026-12-17".
- NIT 2 (round). The message says LEFT_OUT's first line was "123 wide since beabc29". It was 123 wide at a02a8cf too,
  as the dict's second line, since 51bd82b (2026-12-12) (`git log -S`, awk on each commit's rules.py). rules.py:2, the
  docstring, 123 wide since 5bccb49, stays. The message's claim only; nothing to change.

## The round's verdict

READY TO LAND at 18ee5b8, with LOW 1 and NITs 1-2, none of which blocks it: the decisions are the hook's, and only
the words are wrong. Net code lines: 0 (rules.py's syntax tree unchanged). The search of R5: no code, none to search. A change
to rules.py's comment after this head is a new patch and needs its own typed verdict; LOW 1 and NIT 1 can go into
LOW 2's piece instead, which touches the same skill and comes here anyway.
