# An id written ahead of its Board's record is refused (rule reach 1a)

## The case

mishmeret-architect's plan, notes/design/rule-reach-2026-12-16.md, item 1a, on the reviewer's order (#1209, Board
#95 A: 1a, 7, 2, 1b, each its own plan to the architect and the verifier). A role writes `#N` - a message or an item
on a Board - before the Board has issued it: guessed ("#401?", "#349?"), or written in a corner, a notebook or a
commit just before the send that makes it ("SENT #1133 (builder), #1134 (verifier)"). The guessed number is often
wrong, and nothing catches it: a reader follows it to another message, or none.

ON THE RECORD (the architect's numbers.py, notes/design/scripts-2026-12-16.md, re-run 2026-12-17 on every text the
time check reads - an Edit's or Write's added lines in a .md or .txt, a Bash command naming board.py or git
commit/tag, or one writing a .md/.txt - against each Board's last message and item at that moment; Claude Code's and
pi's records of both projects, prefiltered by rg): with the architect's window and floor (ahead by 1 to 20, on a
Board past 200 messages), Mishmeret 28 numbers (the architect: 26, the record has grown) and the first project's 91
(the architect: 91). I read Mishmeret's 28: every one the class.

## The design

0. ONE GATHERER (the architect's #1242, condition 1): `time_refusal`'s branches become one function,
   `checked_texts(tool, tool_input, cwd, read)`, that yields each text the time check reads - an Edit's or Write's
   added lines, a Bash command, each message file it names - and `time_refusal` runs both checks on each:
   `future_time_refusal(text) or id_ahead_refusal(text)`. What it reads is unchanged.
1. `id_ahead_refusal(text, state=None)` in role_guard.py, on each text the gatherer yields - the time check's own
   reader, not a second one (condition 1). `state(name)` gives a Board's (last message, last item, messages), `name`
   None for this project's; its default reads the Boards live (below). THE BUILD'S REPLAY CALLS THE BUILT FUNCTION
   with each Board's state at each write's moment, as proto1a's (the verifier's LOW 1: decide.py judges Bash alone,
   and Edits and Writes are 15 of Mishmeret's 25 refusals and 55 of the first project's 89). For each `#N`
   (numbers.py's pattern: `(?<![\w&#])#(\d{1,6})(?![\w;])`):
   - ITS BOARD: this project's, unless a name in the config's `projects` stands as a word in the 60 characters
     before it - not inside a path (`.mishmeret/board.py`) nor a role's name (`girsa-builder`): then that project's,
     read through `config.other_project(name)["board_dir"]`. Of two names there, THE NEAREST to the number (the
     verifier's NIT 1; the prototype took the config's first - moot with one other project, pinned by a test).
   - ITEM OR MESSAGE: an item when `Board`, `item`, `decision` or `question` ends the text before it; else a message.
   - REFUSED when its Board has more than FLOOR (200) messages, and N is above the last item (an item) or above both
     the last message and the last item (a message) by 1 to WINDOW (20). Further ahead is no id of that Board: a
     count, an issue number, a color.
   - THE BOARDS are read through `board.read_events` (its folder for another project's), `board.messages` and
     `board.items` (condition 1), only when a checked text holds a `#N`, once per call. Measured on today's records:
     the first project's 16.5 MB Board parsed in 0.07 s, Mishmeret's 3.1 MB in 0.01 s; the import of board 0.02 s.
   - WINDOW, FLOOR and the 60 characters named once, as module constants.
2. The refusal: `refused by the role guard [id-ahead]: #N is ahead of <Board> (its last message #M | item #I) - a
   number is copied from what board.py printed, never written before it is issued: send first, then write it; a
   search for a number goes in a call of its own` (the last clause the architect's condition 2: the read's way
   around).
3. Every role, the operator too, as the time check. pi's extension calls the same hook, so both runners.

THE PROTOTYPE: notes/id-ahead/proto1a.py, the rule as above with each Board's state passed in, so a replay can give it
the state at each write's moment; notes/id-ahead/replay.py, numbers.py's reader and timelines with its count replaced
by the prototype, each text judged once.

## Measure

The replay of the prototype, every text the time check reads on both records:

- Mishmeret: "texts 7945 refused 25". The first project's: "texts 32568 refused 89".
- AGAINST THE ARCHITECT'S COUNT: numbers.py takes only a number above this project's last message, so two forms were
  never counted - an item (`Board #37`, written before it was asked: Mishmeret 1, the first project's 8, each read,
  each the class) and a number on the smaller Board written with its project's name. Each text is counted once here
  (`#464-#466` is one text, two numbers).
- FALSE, READ ONE BY ONE: a first prototype read a name anywhere and refused two more - `through girsa-builder, Board
  #416` (Mishmeret's message #416: a role's name and "Board") and a `grep '#311'` after `.mishmeret/board.py list` (a
  path's part). The name read as a word alone (design 1) let both through. It also lets through one true slip:
  `girsa-operator is told (#7208)`, a message on the first project's Board written two before it was issued - a role
  name no longer names its project's Board (What it still cannot read).
- ONE FALSE REFUSAL LEFT: the first project's - a read naming board.py, `board.py list | grep -E ...; grep -n
  '...#2806...' <a status file>`. The time check reads every command naming board.py (the architect's "one a read").
- THE COST: one parse of each Board a checked text's `#N` names (0.01 to 0.07 s on today's records).
- A WRITE WHOLE (the verifier's NOTE 1): time_refusal judges a Write by the lines the file did not already hold; the
  replay has no file before the write, so it judges a Write whole - 2 of Mishmeret's refusals and 10 of the first
  project's are Writes, a ceiling for those. The build's replay says the same of its count.

## The build

b136165 (3b281e9 before its rebase on B's landing, 6e66fb9; the drill's manifest the one conflict, both entries
kept), then this section.
- role_guard.py: `checked_texts` (the gatherer), `time_refusal` running `future_time_refusal(text, now) or
  id_ahead_refusal(text, state, others)` on each, `board_state` (the live read), `_once` (each Board read once a
  call), `id_ahead_refusal`; ID_WINDOW, ID_FLOOR, ID_NAME_BEFORE named once.
- Tests: three, each form of Tests above - test_an_id_written_ahead_of_its_boards_record_is_refused,
  test_the_time_check_and_the_id_check_read_the_same_texts,
  test_the_id_check_reads_the_live_boards_and_stays_quiet_without_one.
- Mutations (notes/id-ahead/mutations.json): 15 rows, 15 RED, at 3b281e9 and again at b136165. A first run showed
  six GREEN: its -k missed the first test's name; selected, each RED.
- THE BUILD'S REPLAY (notes/id-ahead/replay.py with GUARD_DIR, the built role_guard on a copy of 3b281e9): Mishmeret
  "texts 7945 refused 25", the first project's "texts 32568 refused 89" - the same texts as the prototype's, one by
  one. A Write judged whole (NOTE 1): 2 and 10 of them. Bash: 10 and 34.
- RULE 45 (main 9949794 against 3b281e9, decide.py `each`, both records whole): "judged 30427: newly refused 0,
  newly let through 0, faults 0" and "judged 245730: newly refused 0, newly let through 0, faults 0" - decide.py
  judges against today's Boards, behind which every recorded number now is: the run shows the gatherer changed no
  decision. Time: 241 s to 243 s and 3,931 s to 3,937 s in all; the most added to one command 0.36 s; the same five
  over 15 s.
- The suite at 3b281e9: "418 passed in 299.74s". At b136165: tests/test_guard.py, test_mutation_drill.py,
  test_guard_measure.py, test_readme_counts.py "100 passed".

## Files

mishmeret/role_guard.py; tests/test_guard.py; README.md (the guard's rules); docs/REFERENCE.md (the time check's
section); notes/id-ahead/ (the prototype and its replay); a mutations file and the drill's manifest entry.

## Tests (condition 1's forms, placeholder Boards written by the test)

- Ahead by 1 and by 20 refused; by 21 let through; at or below the last let through.
- A Board of 200 messages: nothing refused; 201: refused.
- Another project's prefixed number judged against that Board (`Girsa #N`, `Girsa's #N`); `.girsa/board.py #N` and
  `girsa-builder #N` judged against this project's.
- An item word against items: `Board #N` ahead of the last item refused, the same N as a message let through.
- Two projects' names before one number: the nearest names its Board (two other projects in the test's config).
- Each place the time check reads: an Edit's added lines (an old line kept is not judged), a Write, a Bash
  `board.py status --now`, a `--text-file`, a `git commit -F`. The architect's condition 1: an Edit, a `board.py
  send --text-file` and a `git commit -F`, each holding a future time and an id ahead - both checks see each (each
  refused by one with the other taken out).
- The role-named slip (`<other>-operator is told (#N)`, N ahead on the other Board) LET THROUGH, the test naming it
  the rule's known miss (condition 3).
- No Board configured (`board_dir` absent), or another project's unreadable: nothing refused, no fault.
- Each rule red with it taken out (guard-measure's mutate.py); rule 45 on both records whole (decide.py judges Bash
  only: its count is checked against the replay's Bash refusals at the build); the replay (notes/id-ahead/replay.py,
  moved to call role_guard.id_ahead_refusal with its `state`) on both records, its count against the prototype's.

## What it still cannot read

A number behind the record (1a', not built: the architect's "only on its own count"). A number more than 20 ahead. A
number on another project's Board written with a role's name and no project's (`girsa-operator is told (#7208)`), or
with none. A number in a file the time check does not read (a .py, a .json) or written by a command it does not read.
A Board of 200 messages or fewer. A read that names board.py is judged as a write.

## Questions for mishmeret-architect - ANSWERED (#1242; notes/design/id-ahead-2026-12-17.md, ebe5d8b)

1. A role's name before the number (`girsa-operator is told (#N)`): read it as that project's Board? It would catch
   the one true slip and refuse `through girsa-builder, Board #416` - which meant this project's message.
   NO: board.py numbers a message on its receiver's Board, so a role named before `#N` may be the receiver or the
   sender, and only the prose says which. Its replay of that variant on both whole records: Mishmeret 27 against 25
   (the one true, the one false), the first project's the same 89. The slip stays a named miss (Tests).
2. The one read refused: leave it (the time check's filter, as for times), or skip a `#N` inside a grep's or rg's
   pattern? LEAVE IT: 1 of 32,701 texts, the only refused Bash command in either replay that searches with grep or
   rg; a 1a-only skip would be a second reader (condition 1) and a branch per form. Sparing reads, if ever, narrows
   the shared filter for both checks by board.py's read-only verbs, measured first, as its own change. The refusal
   names the way around (design 2).
Its re-run with notes/id-ahead/ on today's records: "texts 7957 refused 25", "texts 32701 refused 89". Its condition
1's `_other_projects()`: met by `config.other_project(name)`, which that function itself calls.

## The review

mishmeret-verifier's #1245 on e291e69 and 387f7f8: READY ONCE REVISED (notes/reviews/id-ahead-2026-12-17.md). Its
re-run on an archive of e291e69: "texts 7957 refused 25", "texts 32571 refused 89", each refusal read - the class but
the one read; two of Mishmeret's (`Girsa #7111`, `Girsa #7136`) wrong guesses, issued 6 and 10 minutes later between
the first project's own roles. The cost re-run holds (0.062 to 0.078 s). Q1 and Q2 as the architect's. Each taken:
LOW 1 in design 1 and Tests (the built function takes `state`; the build's replay calls it); NIT 1 in design 1 and
Tests (the nearest name); NOTE 1 in Measure (a Write judged whole, 2 and 10 of the refusals).
