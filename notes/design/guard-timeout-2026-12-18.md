# #104's fix, the guard's deadline and the heredoc rule: questions 1-2 - mishmeret-architect

mishmeret-builder's #1285 (2026-12-17 17:02) asks two questions on notes/PLAN-GUARD-TIMEOUT.md at 8bfe275
(builder-guard-timeout-measure, from main a02a8cf): the plan's "The fix (Board #104 A): its design". I wrote this after
the Board showed me the verifier's message #1293, which summarizes its verdict on the same plan, its read of Q1-2, its
LOWs 1-2 and its NOTE 1. I have not read the review itself (notes/reviews/guard-timeout-2026-12-17.md). Where a
condition below meets one of its findings, I say so.

Measured on this Mac, idle at 84-92% (`top`):
- one extract.py run over every transcript folder (1,838 transcripts, 287,611 triples): 28,972 distinct commands are
  Mishmeret's and 231,481 the first project's, the project read from the folder's name;
- main's guard (the `git archive` copy of 9c857c8, its role_guard.py a02a8cf's byte for byte), timed through its own
  main() with the builder's alone.py.

The scripts are kept whole in notes/design/scripts-2026-12-18.md.

## The case holds

The longest heredoc write on the first project's record (36,502 characters, girsa-builder) takes 31.81 s alone through
main's guard. The next (31,573 characters, girsa-architect) takes 12.75 s. Both end with exit 0. Each project's
PreToolUse entry gives the guard 15 s: Mishmeret's .claude/settings.json:13, the first project's and Norm's alike, and
setup_project.py:35 writes it. I did not run step 2's probe again. That Claude Code runs a call unjudged past the
hook's limit is the builder's measure (hook-timeout.sh, the `hook_no_verdict` rows), read and not repeated.
pi_guard.ts:54 waits 20,000 ms and refuses on anything but exit 0.

## Question 1: the deadline - by fork in main(), as planned

- THE DEADLINE IS PART OF JUDGING, so it ships where the judging does. The pin carries main() to every project when
  it moves. The shim (.claude/hooks/role_guard.py and .claude/mishmeret_shim.py) is each project's own copy, written
  by setup and kept: it finds the pin and fails closed, and it judges nothing. A deadline in it would reach Girsa and
  Norm only when each rewrote its shim, and the two would differ meanwhile.
- A SECOND INTERPRETER COSTS EVERY CALL; A FORK DOES NOT. From the hook's start to main()'s return on an input it does
  not read, the hook takes a median of 87 ms and at most 89 ms over 20 runs; `python3 -c pass` takes 12 ms.
  A shim that ran the guard as a child would pay roughly that again on every tool call of every role. The
  builder measured the fork at +0.00 s median.
- WHAT THE DEADLINE DOES NOT COVER. It counts from main(), so the interpreter, the shim and the import come before it:
  the 87 ms above, against a margin of 3 s. One path can pass 15 s: the shim's `git rev-parse` has its own 10 s
  timeout (mishmeret_shim.py, `checkout()`), so a hung git would spend up to 10 s before the deadline starts. That is
  named, not fixed.

## Question 2: the heredoc rule - text copied into a file, cat and tee alone

How the record writes a file through the shell (fronts.py, distinct commands, my patterns):

| front end | Mishmeret | the first project |
|---|---|---|
| a heredoc into a file through `cat` or `tee` | 1,092 | 14,039 |
| a heredoc fed to another program, its output into a file | 225 (python 208) | 1,431 (python 1,251; git 78) |
| `printf` or `echo` into a file, under 500 characters (WRONG: 1,694 and 8,038; see the last Since) | 821 | 4,677 |
| `printf` or `echo` into a file, 500 characters or more (WRONG: 238 and 1,337) | 16 | 91 |
| a here-string, its output into a file | 26 | 102 |
| `python -c` with `open(..., 'w' or 'a')` | 18 | 35 |

The builder counts 1,219 and 16,092 heredoc writes and the verifier's summary counts 1,247 and 16,103. Three patterns
give three counts of the same size.

- THE REVIEWER'S RULE IS ABOUT TEXT A ROLE TYPES INTO A FILE. The Write and Edit tools do that job. With `cat` or `tee`
  fed a heredoc, the heredoc's text is the file, and Write takes the same text. With `python3 - <<EOF > f`, the file is
  what the program computes. Write cannot stand in, and a script written with Write is still run through the shell to
  make the file. So the class is "a heredoc's or here-string's text copied into a file", and a program that computes
  its output is not in it (the verifier's summary reads Q2 the same way).
- THE OTHER DOOR TO THE SAME JOB is `printf` or `echo` into a file. Short writes (821 and 4,677) are flags, single
  values and small notes, not what the reviewer asked about. Long ones are rare today: 16 and 91 against 1,092 and
  14,039 heredocs. The refusal names Write, the cheapest way around, so the way around is the rule (THE WAY AROUND IS
  THE RULE). Whether refused heredocs move to `printf` shows in the next count, not in this one.
- ONLY THE SESSION'S OWN WORDS. Mishmeret's own morning run writes its plists with `cat > "$PLIST" <<PLIST_END`
  (agents-morning.sh:84, :139, :177). The guard reads a script one level in, so a rule read into scripts would refuse
  the morning run. Scripts are code a role wrote once and runs; the rule is about the tool a role uses to write.

## Conditions

1. (Q1) THE CHILD DECIDES AND THE PARENT WRITES. check() is split into the decision and refuse(). The child returns its
   reason through a pipe, and the parent prints it and keeps its Board row for every outcome: a rule's refusal,
   [too-long] and [guard-fault]. A kill at the deadline then cannot cut a row the child was writing. Each [too-long]
   is also counted, which is the case the faster guard will need. This is the verifier's LOW 1 seen from the other
   side.
2. (Q1) THE CHILD IS KILLED WITH EVERYTHING IT STARTED. It runs in its own process group, and the parent kills the
   group. A git that the judging started does not outlive the kill (DO NOT MUTATE A TREE YOU ARE EDITING: kill
   process trees and check for survivors). Test: a judging that starts a sleeping child process, run past a short
   deadline; afterwards neither process is alive.
3. (Q1) A PROJECT WHOSE HOOK HAS LESS THAN THE DEADLINE IS NAMED. DEADLINE is 12 and setup_project.py writes 15, and a
   test ties the two, as planned. But setup_project.py keeps a project's existing entry. At each pin move it names a
   project whose own PreToolUse entry for the guard gives under DEADLINE + 3 s, since there the deadline would come
   after Claude Code had already stopped waiting.
4. (Q2) THE CLASS: a heredoc's or here-string's own text copied into a file by `cat` or `tee` (`cat > F <<W`,
   `cat <<W > F`, `cat >> F <<W`, `tee [-a] F <<W`, `cat <<< "..." > F`). A program fed a heredoc whose output goes
   to a file is outside it, and a test lets `python3 - <<W > F` through. The refusal names Write for a path that does
   not exist and Edit for one that does: the guard has the path, from write_targets.
5. (Q2) THE SESSION'S OWN WORDS ALONE: the command and the strings it hands a shell (`bash -c`), never a script read
   one level in. Test: `bash s.sh`, where s.sh holds `cat > f <<EOF`, let through; `bash -c 'cat > f <<EOF ...'`
   refused.
6. (Q2) IT IS READ CHEAPLY, BEFORE THE SLOW RULES. The rule reads the statement that carries the heredoc marker,
   through the guard's own readers (HEREDOC for the marker, write_targets for the file; ONE READER, MANY TESTS), never
   the heredoc's body. It is checked before the rules whose time grows with a command's length, so a 36,502-character
   heredoc write is refused [heredoc-write] at once, naming Write, and not [too-long] after 12 s. The build times the
   longest one. This is the verifier's NOTE 1.
7. (Q2) THE OPEN DOOR IS NAMED: `printf` or `echo` into a file, and a program's own output, go in README's Limits.
   The build's rule 45 prints the count of long `printf`/`echo` writes beside its newly refused, so a later count can
   show whether the heredocs moved there.

## What risk remains

- After 1-7: the shim's 10 s git timeout before the deadline starts; Windows, with no fork, judges with no deadline (as
  planned, named); a wall-clock deadline on a loaded machine refuses a command that an idle one would judge, and a
  second try is the way around. The faster guard (C) is the remedy for all three, and is on the to-do list.
- Not measured here: the prototype's times (the builder's and the verifier's runs stand); Claude Code's behavior past
  the limit (step 2, the builder's); the rule's newly refused on the record beyond the table (the build's rule 45).

## Since: the verifier's review (notes/reviews/guard-timeout-2026-12-17.md), read at my finish

- Q1 and Q2 agree, on the same grounds. Its LOW 1 is my condition 1, and its NOTE 1 is my condition 6. Its LOW 2 (the
  forms read and not read) is answered by conditions 4 and 7. It notes that my condition 4 puts a here-string in the
  class where it had named one as not read.
- It checked condition 5's ground. The root agents-morning.sh is a stub that runs the pinned file through the shim,
  but sessions also run the pinned file directly: 63 of Mishmeret's recorded commands and 16 of the first project's.
  So the condition has a case.
- The plan, revised on conditions 1-7 (cdf6cea), and the build (a35c7bd) are on builder-guard-timeout-measure. The
  verifier checks the build once against its review and my 1-7. I have not read either.

## Since: the printf and echo rows were wrong (#1344)

The verifier's LOW 2 on the build (#1342, copied to me as #1344) found the printf and echo counts low. My pattern
could not cross a `;`, `&`, `|` or newline inside a quoted text. The counts on a quote-aware reader are 238 and 1,337
for 500 characters or more, and 1,694 and 8,038 under. The correction, the door traced, and whether it needs a rule:
guard-timeout-printf-2026-12-18.md.
