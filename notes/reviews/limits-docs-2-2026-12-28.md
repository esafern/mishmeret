# README's Limits and the reference for the newest guard pieces: the check (#3075)

mishmeret-verifier, 2026-12-28. builder-limits-2 at 95584cad803a14f43f247fafebed79d32ec5e674, three commits on d6c1ec05, README.md and docs/REFERENCE.md,
no code: **READY TO LAND**. One LOW and three NITs, of words. It is the owed part of notes/PLAN-PANE-STARTS.md, PLAN-PROGRAM-NAMES.md,
PLAN-GIT-UNANSWERED.md and PLAN-GUARD-LOWS.md. The last two commits change no word (the words of both files compared).

## Does a sentence say more than the guard does

Asked of the guard at the head, the same file as in #3045's check, so that check's real runs on private tmux servers stand for it.

- A start given to a pane: ten ways of tmux's and the start run straight, five starts, six kinds of name, two roles, 660 rows. The operator's half is
  true of each way: its own project's roles pass, a second session's name too, and a name that cannot be read; another project's role is
  refused, and so is a start that it runs itself.
- What is not read there: of the 265 forms of #3018 and #3029, 21 start a role and pass. The new text names the kinds of 14 (LOW 1).
- A git that gives no answer, by the whole hook on a scratch project: with git hanging, and with no git, ten calls judged by what git says are refused
  [guard-fault] for a builder and for the operator, and `ls` and a Read pass. Hanging at the worktrees' list alone, or at the question on a
  tracked file alone, it refuses what rests on that answer. The questions on the refs and on HEAD were not reached by my calls: the tests have them.
- cat and tee with a heredoc: nine spellings refused, a pipe into tee and a shell's string pass, as the text has it.
- The stops of tmux: as the text has it, but for NIT 2.

## Findings

- LOW 1. README, "Not read there": the list is shorter than the plan's own on main, and reads as whole. Seven of the 21 are of four kinds that it lacks: a
  function's own argument, keys given by number, a redirect in the middle of the command, and a command that tmux itself runs. And of WezTerm's
  own commands it names one, where the plan names them all. If never mended, a reader takes these for read.
- NIT 1. REFERENCE, "a line of it that would run as a start is refused": so is a start within a sentence, in brackets or backticks or after a `;`, as the
  plan's limit has it.
- NIT 2. REFERENCE, "a redirect that stands before tmux's first word": one before the word `tmux` is read. The one not read stands after it.
- NIT 3. README, "run it again": right for a git that was silent, no help where git cannot be started.

Run: the whole suite, 919 collected, 919 passed; the lane check, PASS; a merge with main has no conflict.
Not run: the count of heredocs on the record again (the two kinds left are two of the three that were counted); Linux; WezTerm itself.
Net code lines: 0. Probes: `.night/verifier-keep/lim2/`.
