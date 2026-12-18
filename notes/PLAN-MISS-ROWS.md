# Each miss a row (rule reach 7)

## The case

mishmeret-architect's plan, notes/design/rule-reach-2026-12-16.md, item 7, on the reviewer's order (#1209, Board #95
A: 1a, 7, 2, 1b; 7 is "the rows every later step is ranked by", and 4 waits on a month of them). A rule nothing
enforces is missed and caught - by the role itself, the verifier or the reviewer - and the catch is a sentence in a
log or a message, never counted. So no one can say which written rule is missed most, by which role or model, or
whether misses rise with a session's compactions (the architect's "Since: compaction" asks exactly that).

ON THE RECORD (2026-12-17, Mishmeret's Board and logs): the Board holds 830 `refusal` rows - each a miss the guard
caught, counted per role in its corner - and no row for any other miss. The logs carry them as prose: "correct(ed|ion)"
29 times in the architect's log (any case; the verifier's NIT 1), 22 in the operator's, 11 in the verifier's, 20
in the builder's (notes/LOG.md), and "my slip", "my miss", "the miss is mine", "mistake" 4, 4, 3 and 27 times - a
grep, not a count of misses: some name another's, some none.

## The design (the architect's, made concrete)

1. THE COMMAND: `board.py miss --role WRITER [--of ROLE] [--reviewers] [--at WHEN] --rule NAME --text-file F`.
   `--role` is the writer, ENFORCED BY THIS PIECE (the verifier's MEDIUM 1: today nothing would - [land-role] reads
   `send` and `ask` alone, role_guard.py:1841, and board.py's as_self only its AS_ROLE verbs, board.py:1305; a
   `board.py miss --role <another>` would pass both): `miss` joins AS_ROLE (a session naming another `--role` is
   refused by board.py), and [land-role] reads `miss` beside `send` and `ask`, so `env -u` does not open it - a row
   about a role's conduct is written only as oneself, as a verdict is. Its cost: the record holds no `miss` command
   (the verifier's probe), so none refused that ran before. `--of` names the role that missed (the writer by
   default), a role of the config or its second session `ROLE-<n>` (REFERENCE, A SECOND SESSION; the verifier's LOW
   2); the row's `by` is "self" when they are one, else the writer's role, or "reviewer" with `--reviewers` (the
   operator's, for the reviewer's catches). THE MISS'S MOMENT (the architect's condition, #1261: a catch comes after
   the miss, often in a later session, so the live session is the wrong one): `--at` a commit, a Board message `#N`
   of this project's Board or an ISO time from a record, resolved to a time - a commit by its AUTHOR date (%aI; the
   verifier's LOW 1: a rebase moves the committer date and keeps the author's - B's build commit, authored 10:51:50,
   was committed 12:10:24 as e5dbe99 and 13:41:37 as 3206da9); another project's `#N` is out of scope, its time
   given instead. The row's own time when a role writes of itself and gives none; REQUIRED when writing of another.
   The row: `{"type": "miss", "ts", "at", "role": the missing role, "rule", "by", "writer", "text"}` beside the
   refusal rows - no session in the row: the report finds it from `at` (4). The text: what was missed, in one or
   two sentences - the record stays outside every repository (board.jsonl in the Board's folder), as a message's
   does.
2. THE RULE LIST (#1261 Q1), read from the files at the call, never typed in code: LESSONS.md's 55 names; the review
   skill's ids R1-R64; `BRIEF <HEAD>` of the missing role's own brief (the config's start_reads.briefs - sections, not
   rules: coarse, and said so; finer keys are item 4's); and `none`. THE HEADS' PARSE (the verifier's LOW 3; the
   architect's #1272): a line's or a bullet's run of capitals ending in `:`, an optional parenthesized source before
   the colon, `^(?:- )?([A-Z][A-Z0-9' ,()/-]{3,}[A-Z)])(?: \([^)]*\))?:` with re.M - on today's briefs the
   architect's 8, the builder's 5, the operator's 8, the verifier's 9 (THE CASE FIRST among the architect's; run
   here). Runs that end in no colon (ROLE-N, READY ONCE REVISED, SKILL) are no heads; a head inside a line (the
   builder's "SENDING (#124, #125; ...):") is not read, a limit. Of 107
   bullets in the four logs naming a slip, a mistake or a correction (the architect's grep), 79 cite no rule: refusing
   a keyless row forces a guess, and `none` rows show item 4 the rules to write. `--rule` off the list is refused, the
   nearest names printed. ITS REACH'S TEST: every rule name the shipped text cites - a LESSONS-shaped name in the
   briefs, skills, README and REFERENCE, an `R<n>` in a skill or a brief - resolves to a key; a case of each shape
   shows it can fail (a renamed lesson, a dropped R-id). A named limit: a project's own lessons file, or its own
   numbered rules, are in no config - "rule 45", cited in the verifier's brief and agent file and three times in
   guard-measure's SKILL.md, is the first project's numbered rule and neither shape the test reads (the verifier's
   NOTE 1; the architect's #1272).
3. THE CORNER (girsa-ui-steward's answer, #1259): ONE item in the corner's head, the refused line's quiet look - "3
   refused, 1 missed today"; "1 missed today" when nothing was refused; as now when nothing was missed; shown only
   when today's count is above 0. No color, no pill, no bold. Its hover: the refused line's words, then "Missed: 1
   today, 4 in the last 7 days; caught by the role itself 2, the verifier 1, the reviewer 1; most often <rule>".
   From `miss_counts`, as `refusal_counts` feeds the refused line (board_server.py:217).
3b. THE HEAD WRAPS (a fault on the page before this plan, found by girsa-ui-steward at 1229 wide; the count would
   make it worse): the corner's head is one line that does not wrap, so what passes the corner's edge is cut - the
   open-messages pill to a sliver of its number, the age to "rep". `.chead{flex-wrap:wrap}` and the open pill
   `flex:none`, landed with the count. girsa-ui-steward reads the built page at both sizes, with a miss row in the
   fixture, before the landing.
4. THE REPORT: `board.py misses [--days N]` - per rule, per role, per model, per catcher, and for each miss the
   compactions its session had before it. ROLE_USAGE'S READER EXTENDED (#1261 Q2): `_parse` and `_parse_pi` already
   define a compaction and a call's model (once per message id; pi's entry kinds); each also keeps the session's
   timeline from the rows it reads - each compaction's time, each counted call's time and model, as epochs (the
   transcript's UTC against the Board's offset). One function answers a role's model and compactions at moment T:
   the session is the missing role's transcript whose timeline spans T (`role_usage._sessions()`, the timeline's
   first and last times) - its transcripts and its second sessions' (`ROLE-<n>`, whose agent-name `_parse` takes as
   its role: LOW 2) - else "session unknown" and "model unknown", never guessed; two spanning T, "ambiguous", never
   one picked. The day sums and their tests
   are unchanged. It says its rows are self-reported where `by` is self (THE SAMPLE THAT SELECTED ITSELF).
5. WHO WRITES A ROW (the architect's): the role, at its own correction; the verifier, beside an escape row (R7,
   R61); the operator, for the reviewer's catches (`--reviewers`). AN ESCAPE'S RECORD IS notes/reviews/ESCAPES.md
   (the verifier's NOTE 2, R5): its row stays the record of what escaped, which stage and which test; the miss row
   is only the count by rule, role and model, its text naming the ESCAPES row's date and `what`, its `--at` the
   verdict that let the fault through (that READY TO LAND's `#N`), not the fix. Each role's brief gains one line
   naming the command; the briefs are the operator's to change (a REQUEST at the landing).

THE PROTOTYPE (this session's own transcript, 10.8 MB): one model on 1,236 assistant rows (claude-opus-5-5) and one
compaction, its time on its `compact_boundary` row - so a miss's model and its compactions before it are one read of
the transcript by time. role_usage's reader sums by day (`_parse`, `_parse_pi`): the day's models of the session, not
the model or the compactions at a miss's moment - so it keeps a timeline too (design 4).

## Files

mishmeret/board.py (the command, the row, AS_ROLE, the rule list, the counts, the report), mishmeret/role_guard.py
([land-role] reads `miss`), mishmeret/board_server.py (the corner's item and its hover; the head's wrap),
mishmeret/role_usage.py (the timeline), tests/test_board.py, tests/test_guard.py, tests/test_role_usage.py,
docs/REFERENCE.md, README.md; the briefs' line by REQUEST to the operator.

## Tests

- A miss row written with its fields: of itself (`by` self, `at` the row's time or the given one), of another (`by`
  the writer; without `--at` refused), `--reviewers` (the operator's alone; refused to another role); `--at` a
  commit (by its author date: a rebased commit, its committer date later, resolves to the author's), a `#N` and a
  time each resolved; `--of` a name that is no role refused, `--of ROLE-2` taken; `--rule` off the list refused with
  the nearest names; the text from the file.
- `--role` the writer (MEDIUM 1): `miss` in AS_ROLE - a session naming another `--role` refused by board.py; and
  through role_guard's main(), `board.py miss --role <another>` refused [land-role], with `env -u` too, `--role` its
  own let through.
- The list: LESSONS.md's names, R1-R64, the missing role's `BRIEF <HEAD>`s and `none` read; a name added to
  LESSONS.md is on the list without a code change. The heads' parse on both projects' briefs, the keys pinned, and
  ROLE-N, READY ONCE REVISED and SKILL its failing cases (LOW 3). The reach's test, and its two cases that fail it.
- The counts: today's and the 7 days', the catcher, the rule missed most; a role with none absent.
- The corner (the page's browser tests, both sizes): "3 refused, 1 missed today", "1 missed today", the line as now
  with no miss; the hover's second line; at 1229 wide the head wraps and neither the open pill nor the age is cut.
- The report: model and compactions joined from a placeholder transcript of each runner (Claude Code's records, pi's
  entries) by `at`; the architect's case - two sessions of one role on two models, a miss written in the second
  about a moment in the first, reported with the first's model and compactions; a moment in neither, "session
  unknown"; a second session's transcript (`ROLE-2`) found as the role's; two transcripts spanning the moment,
  "ambiguous"; the day sums' tests unchanged.
- Each rule red with it taken out (guard-measure's mutate.py, its row naming board.py).

## What it cannot do

A miss no one notices is no row; a session that misses more may notice less. Self-reports undercount, and the report
says which rows are self-reported. Models are compared on refusal rows first, the mechanical half; while every turn
of a project runs one model no comparison is possible.

## Questions

1. For mishmeret-architect: "each brief rule's key" - which keys? The briefs' capitalized heads (START READS, SENDING,
   COMMITS, ...) name sections, not rules. And "a rule cited that the list lacks" - cited where: a miss row's
   `--rule` (refused at the call already), or a rule name in LESSONS.md or a brief that the list does not hold?
   ANSWERED (#1261; notes/design/miss-rows-2026-12-17.md, 3913771): design 2.
2. For mishmeret-architect: a miss's model and its compactions before it - extend role_usage's reader to keep each
   compaction's time and each model's span per session (one reader, a richer result), or a small by-time read of the
   one session's transcript beside it? ANSWERED (#1261): extend it (design 4); its condition, the miss's own moment
   (design 1).
3. For girsa-ui-steward: the corner's "N missed today" beside "N refused today", the same line's look, its hover the
   7 days', the catchers and the rule missed most - or another place on the page? ANSWERED (#1259; its shots at both
   sizes kept in the first project's ui scratch): one item, "3 refused, 1 missed today" - two spans cut the head at
   1229 wide; and the head made to wrap (design 3, 3b).

## The review

mishmeret-verifier's #1269 on 0c797be: READY ONCE REVISED (notes/reviews/miss-rows-2026-12-17.md) - MEDIUM 1, LOWs
1-3, NOTEs 1-2, NIT 1; mishmeret-architect took LOWs 1-3 and read NOTE 1 (#1272; notes/design/miss-rows-2026-12-17.md,
"## Since", 0e0c5ab). Each taken: MEDIUM 1 in design 1, Files and Tests (`miss` in AS_ROLE, and [land-role] reads it
- my choice, said); LOW 1 in design 1 and Tests (the author date; another project's `#N` out of scope); LOW 2 in
design 1, 4 and Tests (`ROLE-<n>`, "ambiguous"); LOW 3 in design 2 and Tests (the parse named, run, its failing
cases); NOTE 1 in design 2 (the limit); NOTE 2 in design 5 (ESCAPES.md the record, the row's `--at` the verdict);
NIT 1 in The case (29).

## The build

As designed, on main 57d3229. Where it differs from the plan or makes it concrete:

- THE ROW: `board.miss_event`; `--of ROLE-<n>` is any `-<digits>` of a config role (no check that such a session
  ran: a second session's address is a name, not a record). `--at` an ISO time must carry its offset (one without is
  refused: the Board's times are aware). A blank text refused; the text trimmed.
- THE LIST: `board.miss_rules(role)`; the brief is the one `start_reads.briefs` file named the role or ending
  `-<role>`, else none. The heads today: the architect's 9, the builder's 6, the operator's 8, the verifier's 9 - the
  architect's and the builder's each gained A NEW IDEA FROM THE REVIEWER since the plan's count (8, 5). 126 keys for
  mishmeret-builder: 55 lessons, R1-R64, 6 heads, `none`.
- THE REACH'S TEST (`test_every_rule_the_shipped_text_cites_resolves_to_a_key`): the shape read is a parenthesized run
  of capitals - measured on the briefs, the skills (shipped and .claude's), README and REFERENCE: 13 such citations,
  11 lesson names and 2 brief heads (START READS, SENDING), every one resolved; every `R<n>` in a skill or a brief an
  id. A lesson cited outside parentheses is not read, a limit beside "rule 45". Its two failing cases: a lesson renamed
  (SWEEP THE SIBLINGS) and R1 dropped.
- THE TIMELINE: `_parse` and `_parse_pi` return a tuple subclass, (role, days) unpacked as before - the day sums'
  callers and their tests unchanged - with `.timeline` beside it: each counted call's time and model, each
  compaction's time, as epochs. `role_usage.at_moment(role, t)`: the session's model is its last counted call's at
  or before `t`, else its first after (a moment between a compaction and the first call).
- THE CORNER: the catchers on hover by their role's name ("ex-verifier 1"), "the role itself" and "the reviewer" for
  self and reviewer. A cornerless role's misses on its line under the corners, as its refusals are.
- TESTS: all in tests/test_board.py and tests/test_guard.py - the plan's tests/test_role_usage.py does not exist; the
  role_usage tests live in test_board.py. The browser test runs at 1229x673 and 1864x1033 and checks its own fixture:
  without the wrap, the crowded head (Not restarted, 4 open messages, the count, Start, the age) is cut at 1229.
- MUTATIONS: notes/miss-rows/mutations.json, 50 rows, through guard-measure's mutate.py on board.py, role_guard.py,
  role_usage.py and board_server.py (`-- tests/test_board.py tests/test_guard.py -q -x -k "miss or only_as_itself or
  rule_list or cites_resolves or refusals_are_counted"`; the drill's manifest has the entry): all 50 RED - 49 in one
  run, m1 alone after AS_ROLE was rewrapped. Answered on the way: m11 GREEN (the test's message and its miss in one
  second; the message now dated earlier), and two rules deleted, not tested - `_base`'s second-session check and
  `at_moment`'s split by a `-<n>` name, each the same as the line beside it. m45 (the open pill's `flex:none`) is RED
  by the page's text alone: with the head wrapping, no fixture squeezes the pill - girsa-ui-steward's, kept as asked.

## The shared core's heads (mishmeret-architect, #1400, on 912eaa8)

The brief core's step 2 moves every role's text out of the briefs into the pin's mishmeret/briefs/, and its copy
check faults a brief that keeps it, so heads that stand in two or more briefs today (START READS, SENDING, NOT YOURS
...) would leave the list. Its conditions, built:
- 4: `config.core_parts(role, core_dir)` names the parts a role is handed: core.md and its kinds' files, and the kinds
  with none. `start_reading_report.core_back` and board.py's rule list both call it. The list adds the heads of those
  parts, read from the pin's own tree (board.py's CORE_DIR, never the .claude/briefs/ link); with no core at the pin it
  is as built. In config.py, beside kinds(), because start_reading_report reads start_reads at import. The architect's
  offer (b) taken too: `config.brief_file` is the one brief finder, start_reading_report.brief_of and board.py's
  `_brief` both its callers.
- 5: the reach test's files gain mishmeret/briefs/*.md (none at this pin yet), and its failing cases a fixture core
  whose head is cited and found there alone: resolved with the core read, unresolved with the list reading the briefs
  alone.
- Not taken: offer (a), checking each citation against its own brief's role's keys; the architect says condition 4
  closes it at step 2.
- Rows: brief-core's c3, c4 and c40, brief-hook's b6, and miss-rows' m18 and m19 moved with their lines (config.py;
  the drill's selections for config.py added or widened); m55-m57 added. All 10 RED.

## The built page (girsa-ui-steward, Mishmeret #1399, on 912eaa8's shots)

The head item and its wrap kept. Two changes:
- At 1229, the wrapped head pushed the corner's NEXT row out of view in its fixed-height corner ("a row pushed out of
  view says nothing is there"). Now the corner grows instead:
  - The rows are each `minmax(<their share of 54vh>, auto)`, and `.corner{contain:size}`, so a corner's content never
    sizes its row and `fitCorners()` still clamps against the share.
  - A corner still cut at one line gets a `min-height` that fits it, padding included, so only its row grows. Its
    neighbor stays level with it; the other rows keep their share, and the 1864 window does not move.
  - The browser test checks all of it: the last row inside the 9px padding, only the wrapped corner grown, the other
    rows at their share, and the line under the corners below the last corner.
- The hover's "most often none" read like a catcher's name. The rule key `none` now reads "most often no rule named".
Rows m51-m54 added (m51b, the padding): 55 in all. m53 (the fixed rows back) was GREEN until the test checked the
other rows' share, because with a fixed height the grown row takes its space from them. All 12 board_server.py rows
were RED on the round's code; the suite passed, 445.

## The verdict (mishmeret-verifier, #1406, on 4646c2e)

READY TO LAND, with four findings for one code round, which goes back to the verifier once
(notes/reviews/miss-rows-build-2026-12-18.md):
- LOW 1, board._brief duplicating start_reading_report.brief_of: fixed at 17ba558 by `config.brief_file`, which both
  call (the architect's offer b) - not the lazy import the finding suggested, since start_reading_report reads
  start_reads at import.
- LOW 2, `.chead>[data-msgs]{flex:none}` inert (measured: the pill the same width with the rule in or out, cut below
  about 300 px either way by .stall's max-width): taken out, with its text assertion and m45. girsa-ui-steward told.
- NOTE 1, the core's heads: the architect's conditions 4-5, built at 17ba558.
- NIT 1, "1 misses": "1 miss", its case in the report test, m58 RED.
