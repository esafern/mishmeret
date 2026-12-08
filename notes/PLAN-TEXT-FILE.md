# Plan: the time check reads every Board message file (message #96)

mishmeret-operator's message #96, the reviewer's in the operator's pane (2026-12-08): the builder's finding outside #86
- `board.py send --text-file` is not time-checked, before or after #86 - is a piece; its turn after #83, before #66.
Asked: the time rule reads a Board message's --text-file, and board.py's other message files, as it reads a commit's
`-F` file, under #86's `_read`. A guard change: rule 45.

## The case

The time check (role_guard.time_refusal) reads the text a command posts: a commit's `-F` file, and board.py's
`--answer-file` and `--body-file`. board.py takes two more message files, `send --text-file` and `finished
--summary-file` (board.py:47, :38), and the check read neither: a time typed ahead in a Board message passed when the
message came from a file, the form the roles use most.

On the record (both projects' transcripts, the 2026-12-08 extracts; a command and its folder counted once; 217,539
judged), board.py's message-file options as written: `--text-file` 8,043, `--summary-file` 766, `--body-file` 649,
`--answer-file` 391. No prefix of one (argparse takes `--text-f` for `--text-file`) is on the record.

## What changes

1. `_TEXT_FILE_ARG` reads `--text-file` and `--summary-file` beside `--answer-file` and `--body-file`, and a prefix
   argparse takes for any of them (`--text-`, `--text-f`, `--text-fi`, `--text-fil`). `--text "..."` names no file.
   The file is read by `_read`, so a file that cannot be read or decoded is none (#86).
2. Its test: the read table of `test_the_time_check_reads_a_message_files_minus_f_alone_and_a_binary_file_as_none`,
   each new form and `--text` naming none.

## Files

- mishmeret/role_guard.py, tests/test_guard.py
- notes/PLAN-TEXT-FILE.md, notes/text-file/mutations.json, notes/LOG.md

## As built

THE BUILD'S RUN OF RULE 45: time_refusal is in guard-measure's LEFT_OUT (judged against the clock), so the measure is
#86's: the files the check reads, old guard (main 11727a2) against new, through a recording read, on every command of
both records - 217,539 judged, 0 faults; 8,559 commands' files newly read (each `--text-file` or `--summary-file`), 0
no longer read. Read against today's clock with each file as it is now: 37,030 board.py commands, 0 newly refused -
a count of the files that still exist (1,363 of the 7,867 board.py commands with a newly read file, V89 NOTE 1), and
of today's date's times alone; the posts as they were sent are mishmeret-verifier's probe4.py (V89: 0 of Mishmeret's
192 refused, 5 of Girsa's 7,335 - one a finished summary, its command not on the record read).

Mutations (notes/text-file/mutations.json, guard-measure's mutate.py): t1 without `text`, t2 without `summary`, t3
without the prefixes, t4 without a bare `--summary-` - each RED. The suite: 343 passed.

Order: the build was made before the plan's review, the change being one pattern; the plan and the build go to
mishmeret-verifier together.

## Rounds

- V89 (mishmeret-verifier, notes/reviews/text-file-2026-12-08.md): the plan READY, the build VERIFIED, LANDED-READY.
  NOTE 1 taken (the 0's scope, above); NOTE 2 (the order) said above; NOTE 3 (git's `--file=<f>` and an attached
  `-F<f>` not read; neither on the record) left open in the builder's state.
