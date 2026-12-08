# Plan: a binary file after `-F` stops the guard (message #86)

mishmeret-operator's message #86, relaying girsa-operator's #82 (Girsa's 0PR; LOW - it fails closed). The reviewer
placed it "With #81"; #81 landed first, so it comes next, at the same later Girsa pin move, before #83's build.

## The case

The guard refuses a whole command, `[guard-fault] the guard itself failed (UnicodeDecodeError ... byte 0xcf in position
0)`, when the command names the Board script (or a git commit or tag) and has `-F <a binary file>` anywhere: `git grep
-F <a venv's python path>`. Seen by girsa-verifier twice and girsa-operator once; the operator reproduced it as
mishmeret-builder on a scratch Board, and live, with the text of a heredoc quoting that `git grep`.

Why: the time check (`time_refusal`, role_guard.py) reads, for such a command, every `-F WORD` anywhere in it as a
message file, through `_read`, which catches OSError alone. A venv's python is Mach-O (`cf fa ed fe`).

Reproduced on main (40972a3) by a copy of main's `mishmeret/` in the scratch folder, `time_refusal("Bash", ...)` on
three forms: `git grep -F <python> && python3 .claude/board/board.py inbox`, `git commit -F <python>`, and `echo 'git
grep -F <python>' | python3 board.py send x` - each `UnicodeDecodeError`.

On the record (both projects' Claude Code and pi transcripts, extract.py): 217,544 distinct command-cwd pairs; main's
time check reads a file for 9,980 of them; 6 of its reads are of a file that raises UnicodeDecodeError today.

## What changes

1. `_read` takes a file it cannot decode as unreadable, as for OSError: `except (OSError, UnicodeDecodeError)`. Its
   other callers read a `.sh` script a command runs (`_script`, `_sourced`) and a document a Write replaces: a binary
   one is now not read, as a missing one is, where it faulted before.
2. `_TEXT_FILE_ARG`'s `-F` is read only within the command of `git commit`, `git -C DIR commit`, `git tag` or
   `land.py commit` - up to the next `;`, `&`, `|` or newline. `--answer-file` and `--body-file` as before. A `grep -F`,
   `tmux ... -F FORMAT`, `awk -F SEP`, or a quoted text naming one, is no message file.

## Files

- mishmeret/role_guard.py: `_read`, `_TEXT_FILE_ARG`.
- tests/test_guard.py: `test_the_time_check_reads_a_message_files_minus_f_alone_and_a_binary_file_as_none` - a
  binary file reads as None; the four faulting forms pass; which files each form reads (a recording `read`): commit,
  `-C` commit, tag, land.py commit, --answer-file read; grep -F, git grep -F, tmux -F, awk -F and a grep after a commit
  not.
- notes/binary-f/mutations.json: b1-b6, one per rule.
- notes/PLAN-BINARY-F.md, notes/LOG.md.

## The measure

time_refusal is in rules.py's LEFT_OUT (judged against the clock), so decide.py does not run it. In its place, a
script in the scratch folder runs main's and the build's `time_refusal` on every pair with a recording `read` - which
files each side reads, clock-free - and opens each of main's reads (regular files alone) for a decode error.

THE BUILD'S RUN OF RULE 45, on the 217,544 pairs: 137 reads main makes the build does not, none the other way. The 6
reads that fault today are all of the first project's venv python, each gone. The lost reads by the first word of the
`-F`'s command: tmux 21, a loop's `do` 18, git 37, grep 8, and prose - a word in a heredoc's
or a quoted text (`The`, `NIT`, `its`, `cited:` ...). Each in a command that also holds a commit, a tag or a
`land.py commit`, read by its text: `-F` in a heredoc's or a test's quoted text, and `$PY $LAND commit ... -F <a
message>` - land.py run by a variable, its message read by land.py itself (land.py:264, its time_refusal before the
commit), so no message's time goes unchecked.

## Not in this piece

- `git commit --file=MSG` and `--file MSG` are not read, before or after; nor `board.py send --text-file` (found
  while writing this piece's request: `_TEXT_FILE_ARG` names `--answer-file` and `--body-file` alone).
- A message file named by a variable the command does not set is read as `_expand` leaves it, as before.
- The measure's first run hung on a read of `/dev/stdin`: one command on the record, `land.py commit ... -F
  /dev/stdin`, read by main and the build alike. In the hook, stdin is the event, read to its end before the check,
  so the guard's own read should find it empty: unmeasured live.

## As built

Built before the plan's review, as the fix is two lines: the build is the branch's next commit, the plan's review
first. b1-b6 each RED (mutate.py, the new test alone); suite 336 passed.

mishmeret-verifier (notes/reviews/binary-f-2026-12-08.md): the plan READY with NOTE 1, NOTE 2, NIT 1 (V78); the build
bd5c601 VERIFIED, LANDED-READY (V79). The round:
- NOTE 1, TAKEN: the new pattern stopped at a newline, so a commit's `-F` after a backslash-newline went unread, where
  main read it - this piece's own regression. Its suggested `(?:[^;&|\n]|\\\n)*?` in place of `[^;&|\n]*?`; two
  cases (a two-line commit's -F read, a two-line `git commit -m done` then `&& git grep -F` not); b6 rewritten, b7
  added; b1-b7 each RED; suite 336 passed. measure.py, main against the round's code, on the same 217,544 pairs: 134
  reads lost (137 before; the 3 two-line `land.py commit`s read again), none gained, the 6 faulting reads gone.
- NOTE 2, recorded: a script that does not decode is read as missing by the script rules; 0 of 38,353 .sh files
  under the work and temporary folders fail to decode (the verifier's count).
- NIT 1, not taken: `_TEXT_FILE_ARG` repeats TIME_CHECKED_COMMAND's `git\s+(?:-C\s+\S+\s+)?(?:commit|tag)`; a shared
  fragment is a change to a rule beyond this piece's.
