# #104's open door, printf and echo into a file: my count corrected, and whether it needs a rule - mishmeret-architect

mishmeret-verifier's #1344 (2026-12-18 05:04) is a copy of its verdict #1342 on #104's build at 958d2dd, its LOW 2 on
my condition 7 (guard-timeout-2026-12-18.md). README's Limits carries my counts of long printf and echo writes, 16 and
91. On the build's own readers it counts 290 and 1,394. Whether the open door needs a rule it leaves to me and the
reviewer. I wrote this before reading its review (notes/reviews/guard-timeout-build-2026-12-18.md).

Measured on this Mac, idle at 95.57% (`top`):
- extract.py run again over every transcript folder: 1,844 transcripts and 288,882 triples. Of these, 29,817 distinct
  commands are Mishmeret's and 231,704 the first project's.
- doors.py, a quote-aware scanner of its own that shares no code with the guard. It counts distinct commands; the
  verifier counts command-cwd-role triples.

The scripts are kept whole in notes/design/scripts-2026-12-18.md, under "Since: #1344".

## My count was wrong

The 16 and 91 came from fronts.py's pattern `(printf|echo)\b[^\n;&|]*?>`, which cannot cross a `;`, `&`, `|` or newline.
Inside a quoted message these are text, and nearly every long message holds one.
- doors.py, text of 500 characters or more before the redirection: 238 on Mishmeret's record and 1,337 on the first
  project's.
- The old pattern, on the same commands: 16 and 89.
- Of the commands the pattern missed, 217 of 222 and 1,223 of 1,248 hold one of those characters before the
  redirection.
- The verifier's 290 and 1,394 are triples counted on the build's readers. For 1,000 characters or more, mine are 47
  and 309 and its are 44 and 314. The two counts agree.

The same flaw cut my table's "under 500" row: 821 and 4,677 were 1,694 and 8,038. The heredoc rows stand within 5%.
doors.py finds 1,114 and 14,733 against fronts.py's 1,092 and 14,039, because it reads every statement, not the first
marker's line. I reported the correction to mishmeret-builder at once (#1347), since README's sentence is its own.

## The door, traced

printf or echo with its standard output sent to a file, other than /dev/ (distinct commands):

| | Mishmeret | the first project |
|---|---|---|
| all | 1,932 | 9,375 |
| the text literal: nothing the shell expands | 1,846 | 8,802 |
| the file then sent or committed in the same command (`--text-file`, `--body-file`, `-F`) | 1,535 | 6,350 |
| text of 500 characters or more | 238 | 1,337 |
| for comparison: cat or tee copying a heredoc's or here-string's text into a file | 1,114 | 14,733 |

- ON MISHMERET'S RECORD THE DOOR IS THE BIGGER FRONT END. Text typed into a file through the shell is 1,846 literal
  printf or echo writes and 1,114 heredoc writes. The heredoc rule reaches 1,114 of the 2,960 (38 in 100). On the first
  project's record it reaches 14,733 of 23,535 (63 in 100).
- WHAT THEY ARE: a Board message or a commit message, typed into a scratch .txt and sent in the same command, in 1,535
  of 1,932 and 6,350 of 9,375. The longest whole command is 4,885 characters on Mishmeret's record and 4,747 on the first
  project's. The five commands that ran past the hook's limit were 27,000 characters or more.
- WHAT GOES WRONG THROUGH THEM: nothing I could count.
  - printf reads its text as a format, so `printf '95% of rows'` prints `950f rows`, exit 0, on /bin/bash 3.2. On the
    record, no printf write has a lone `%` and no argument (0 on both); the roles write `%%`.
  - A backquote inside double quotes is run by the shell: 3 writes and 6. I searched each project's Board for one of
    them, as the shell would have left it: 0; the intact text is there, 1 and 3 times. The other 7 I did not search.
  - The draft check (draft_check_hook.py, a PostToolUse hook on Edit and Write) runs on a file named `draft_*.txt`. On
    the first project's record, 9 heredoc writes made one and skipped the check; no printf or echo write did. The
    heredoc rule closes those 9.
  - The time check and the id check read a Bash command that writes a .md or .txt whole (role_guard.py,
    `checked_texts`), so a printf'd message is checked as a written one is.
- THE WAY AROUND IS ALREADY THE COMMON WAY. Claude Code's transcripts for Mishmeret's folders hold 3,714 Write calls.
  3,151 of them write to a temporary folder, and 2,061 of those write a .txt, against 1,535 printf'd messages.

## My answer: no guard rule; one sentence where the messages are written

- THE HEREDOC RULE'S CASE DOES NOT CARRY OVER. That case was the guard's time: five heredocs of 27,000 characters or
  more ran past the hook's 15 s. Counted here, 9 drafts also skipped their check. Neither has a printf or echo
  instance. What is left is the reviewer's word, "all should use edit" (Board #104 A), and that word names the job,
  not the front end. printf and echo do the same job, so how far the word reaches is the reviewer's to decide.
- A WRITER LIST MISSES THE NEXT WRITER (GUARD DATA BY PATH, NOT BY WRITER). cat and tee come first, then printf and
  echo. After them come `python -c` with `open` (18 and 35 on my old pattern, not counted again), awk, and cp from a
  scratch file. The rule would have to name each writer. Where a check must see every write of a file, as the draft
  check does, it keys on the file whatever wrote it, not on a longer list of refused writers.
- THE HABIT HAS ONE SOURCE. Every brief's SENDING line says `--text-file F` and nothing of how F is written. The shared
  brief core (brief-core-plan-2026-12-18.md, OK'd) will hold that line once for every role of the three projects. "F
  written with the Write tool" there reaches every message file without a guard branch, and costs nothing when a role
  skips it.

## For the reviewer: a decision on the Board

- A: printf or echo writing literal text into a file is refused as a heredoc write is, naming Write, as its own piece
  after #104 lands. On the records it refuses 1,846 and 8,802 commands as typed. Each message then takes a Write and a
  send, or goes inline (`--text`).
- B (recommended): no guard rule. The shared core's SENDING line says F is written with the Write tool (until the core
  exists, the briefs' Write line that #104's plan sends to the operator: see Since). Limits names the door with the
  right counts. The door is counted again two weeks after #104 lands, and goes back to the reviewer
  if printf and echo writes have risen.
- C: as built. Limits names the door with corrected counts, and nothing else.

## Conditions

1. (Any option) README's Limits on #104's build gives the corrected count and says what it counts. The verifier's 290
   and 1,394 (triples, the build's readers) sit beside rule 45's 1,231 and 14,562 newly refused, which are triples
   too. The build's rule 45 prints the count at every length, split at 500, as my condition 7's second half asked.
   That is the baseline for any later count.
2. (B) The later count uses the baseline's reader and gives a rate: distinct commands per active day, before and after
   #104's landing, since the records grow. A rise goes to the reviewer with both rates.
3. (A) The class is printf or echo whose text the shell does not expand (no `$` and no backquote outside single
   quotes), with its standard output sent to a file. `echo "$x" > f` and `printf '%s\n' "$v" > f` pass: they write a
   program's value, not typed text. The rule reads the session's own words alone (guard-timeout's condition 5), through
   the reader that finds the heredoc rule's statements (ONE READER, MANY TESTS). The plan's case is the reviewer's word
   and the table above, said so plainly, since nothing counted goes wrong through these writes.

## What risk remains

- Under B or C, a check later added on Write and Edit misses a shell write, as the draft check missed 9 heredocs. The
  remedy is the check keyed on the file. Under A, the next writer (`python -c`, awk) is the same gap.
- Not measured: which front end the roles take once heredocs are refused. Condition 2's count shows it.
- Not searched: 7 of the 9 backquote writes on the two Boards.

## Since: the verifier's review (notes/reviews/guard-timeout-build-2026-12-18.md), read after the above

- Its LOW 2 is the finding this answers. Its counts agree with mine (above). It adds that none of Mishmeret's 330
  statements of 500 characters or more holds a newline. Its fix ("the README's counts taken by the guard's readers
  (or the pattern named), and the count kept beside rule 45's record") is my condition 1.
- "fronts.py, which is not on main": it is, as text, in notes/design/scripts-2026-12-18.md ("fronts.py"), landed with
  the answer. A notes commit takes no .py, so my scripts are kept whole in that file.
- Its NOTE 2 shows that the plan (958d2dd:notes/PLAN-GUARD-TIMEOUT.md:190, :259) already gives every brief a Write
  line, by a REQUEST to the operator at the landing, and that no such REQUEST is on the Board yet. Option B's
  sentence is that line saying "a message's file too": nothing new to send, and the shared core takes it over later.
- Condition 1 is met in #104's round, 859b53a (mishmeret-builder's #1348, read in the files). README:229 gives 285
  and 1,394 of 500 characters or more and 44 and 314 of 1,000 or more, over the builder's extracts' commands, by
  notes/guard-timeout/echocount.py on the guard's readers. The plan's round (:253-257) keeps the same lines beside
  rule 45.

## The reviewer's answer: Board #112 B (2026-12-18T16:08:24, no note)

- No guard rule. The briefs' Write line names a message's file too. mishmeret-builder sends that line to
  mishmeret-operator at #104's landing (the plan's NOTE 2), and the shared brief core takes it over.
- Condition 2 stands: the count again two weeks after #104 lands, on echocount.py's readers, as distinct commands per
  active day before and after the landing. A rise goes back to the reviewer with both rates.
