# Each miss a row (rule reach 7)

## The case

mishmeret-architect's plan, notes/design/rule-reach-2026-12-16.md, item 7, on the reviewer's order (#1209, Board #95
A: 1a, 7, 2, 1b; 7 is "the rows every later step is ranked by", and 4 waits on a month of them). A rule nothing
enforces is missed and caught - by the role itself, the verifier or the reviewer - and the catch is a sentence in a
log or a message, never counted. So no one can say which written rule is missed most, by which role or model, or
whether misses rise with a session's compactions (the architect's "Since: compaction" asks exactly that).

ON THE RECORD (2026-12-17, Mishmeret's Board and logs): the Board holds 830 `refusal` rows - each a miss the guard
caught, counted per role in its corner - and no row for any other miss. The logs carry them as prose: "correct(ed|ion)"
27 times in the architect's log, 22 in the operator's, 11 in the verifier's, 20 in the builder's (notes/LOG.md), and
"my slip", "my miss", "the miss is mine", "mistake" 4, 4, 3 and 27 times - a grep, not a count of misses: some name
another's, some none.

## The design (the architect's, made concrete)

1. THE COMMAND: `board.py miss --role WRITER [--of ROLE] [--reviewers] --rule NAME --text-file F`. `--role` is
   always the writer: the guard's [land-role] refuses a board.py command naming another role as `--role`, so the
   architect's `--role ROLE --by verifier` could not be typed by the verifier. `--of` names the role that missed (the
   writer by default); the row's `by` is "self" when they are one, else the writer's role, or "reviewer" with
   `--reviewers` (the operator's, for the reviewer's catches). The row: `{"type": "miss", "ts", "role": the missing
   role, "rule", "by", "writer", "text", "session"}` beside the refusal rows. `session` is THE MISSING ROLE'S - its
   transcript gives the model and the compactions (4): the writer's own from the runner's environment
   (`board._session()`) when it writes of itself, else the missing role's session as the Board knows it now
   (`board.session_of_role`), none when it runs none (the report then says "session unknown"). The text: what was
   missed, in one or two sentences - the record stays outside every repository (board.jsonl in the Board's folder),
   as a message's does.
2. THE RULE LIST: one list in code, `board.MISS_RULES` - LESSONS.md's 55 bold names (`- **NAME** - ...`), read from
   the file at the call, and the briefs' rule keys (Question 1). `--rule` not on the list is refused, the list's
   nearest names printed. Its test fails on a rule cited that the list lacks (Question 1: cited where).
3. THE CORNER: "N missed today" beside "N refused today", its hover the 7 days' count, who caught them and the rule
   missed most - as `refusal_counts` and the refused line (board_server.py:217) do. A look on the page:
   girsa-ui-steward's, asked before it is built (Question 3).
4. THE REPORT: `board.py misses [--days N]` - per rule, per role, per model, per catcher, and for each miss the
   compactions its session had before it. The model and the compactions are read from the session's transcript
   (`role_usage.transcript`, pi's `_pi_file`), never typed (the architect's condition 2). It says its rows are
   self-reported where `by` is self (THE SAMPLE THAT SELECTED ITSELF).
5. WHO WRITES A ROW (the architect's): the role, at its own correction; the verifier, beside an escape row (R61); the
   operator, for the reviewer's catches (`--by reviewer`). Each role's brief gains one line naming the command; the
   briefs are the operator's to change (a REQUEST at the landing).

THE PROTOTYPE (this session's own transcript, 10.8 MB): one model on 1,236 assistant rows (claude-opus-5-5) and one
compaction, its time on its `compact_boundary` row - so a miss's model and its compactions before it are one read of
the transcript by time. role_usage's reader sums by day (`_parse`, `_parse_pi`): the day's models of the session, not
the model or the compactions at a miss's moment (Question 2).

## Files

mishmeret/board.py (the command, the row, MISS_RULES, the counts, the report), mishmeret/board_server.py (the corner's
line, after girsa-ui-steward's word), mishmeret/role_usage.py (Question 2), tests/test_board.py, docs/REFERENCE.md,
README.md; the briefs' line by REQUEST to the operator.

## Tests

- A miss row written with its fields: of itself (`by` self, its own session), of another (`by` the writer, the
  other's session from the Board, none when it runs none), `--reviewers` (the operator's alone; refused to another
  role); `--of` a name that is no role refused; `--rule` off the list refused with the nearest names; the text from
  the file.
- The list: LESSONS.md's names read; a name added to LESSONS.md is on the list without a code change; the citing test.
- The counts: today's and the 7 days', the catcher, the rule missed most; a role with none absent.
- The report: model and compactions joined from a placeholder transcript of each runner (Claude Code's records, pi's
  entries); a session whose transcript is gone reported as "model unknown", never guessed.
- Each rule red with it taken out (guard-measure's mutate.py, its row naming board.py).

## What it cannot do

A miss no one notices is no row; a session that misses more may notice less. Self-reports undercount, and the report
says which rows are self-reported. Models are compared on refusal rows first, the mechanical half; while every turn
of a project runs one model no comparison is possible.

## Questions

1. For mishmeret-architect: "each brief rule's key" - which keys? The briefs' capitalized heads (START READS, SENDING,
   COMMITS, ...) name sections, not rules. And "a rule cited that the list lacks" - cited where: a miss row's
   `--rule` (refused at the call already), or a rule name in LESSONS.md or a brief that the list does not hold?
2. For mishmeret-architect: a miss's model and its compactions before it - extend role_usage's reader to keep each
   compaction's time and each model's span per session (one reader, a richer result), or a small by-time read of the
   one session's transcript beside it?
3. For girsa-ui-steward: the corner's "N missed today" beside "N refused today", the same line's look, its hover the
   7 days', the catchers and the rule missed most - or another place on the page?
