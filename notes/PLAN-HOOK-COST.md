# Plan: the guard compiles a pattern when it needs it

mishmeret-builder, 2026-12-28. The third of the operator's #2974, reported by the first project.

## The case

The guard runs at every tool call of every role, each time as a new process. The first project measured 80 to 100 ms
more a call after its pin moved from f58d2690 to 1a3fa371. Measured again here, a plain `ls`, the median of nine runs:

    config              f58d2690   f645bd89   1a3fa371
    the first project     210 ms     320 ms     332 ms
    Mishmeret             195 ms     284 ms     287 ms
    the third             179 ms     281 ms     280 ms

So the growth came before f645bd89, and the pieces since add little.

THE CAUSE, by the profiler: `re` compiling the guard's patterns, all 89 of them, at the start of every call. A dozen and
a half of them (PREFIX_READERS) each hold PREFIX whole, the wrappers that may stand before a program. PREFIX was 12,595
characters at f58d2690 and is 21,725 now, about 25 ms to compile each time it is held. A Read uses one short pattern of
the 89.

## What to build

In `mishmeret/role_guard.py`:
1. A pattern is compiled at its first use. `re` in this file is a small class of the same names, whose `compile` gives
   `_Late`; so no pattern's line changes, nor the stored rows that quote them. A fault in a pattern then shows at its
   first use and not at the start, so a test compiles every one.
2. `needs`: for a pattern on a program's name, the words of which every match holds one (`git`; `pkill`, `killall`,
   `taskkill`). `_found` passes over a text that holds none of a pattern's words. The words are looked for in the very
   text that the pattern would read, so what is passed over could not have matched.
3. `scripts_run` ends at once where the command, its quotes taken off, holds no `.sh`: it gives `.sh` files alone.
   A `$'...'` that spells the letters otherwise is not read as a script today, and is not here.

No rule changes, and no refusal's words.

## Measured

Eight calls under Mishmeret's config, seven runs of each side in turn, medians in ms, main at ff8136a5; exits and words
the same on both sides. The first column is the prototype with 1 alone, three runs on a busy machine, where main took 306
for the `ls`: it shows what 2 and 3 add.

    call                             1 alone      main    this build
    ls                                   264       236            73
    Read                                  79       225            49
    Edit                                 101       247            70
    cd, git status, head                 215       243            88
    grep, tail, python3                  259       251           103
    git push (refused)                   198       265           109
    git -C <main> reset (refused)        213       259           105
    tmux kill-server (refused)           177       241            84

RULE 45 on a sample, main's guard and this one, each command as the role that ran it: Mishmeret's, every fifth, 11,062;
the first project's, every twenty-fifth, 12,316. No decision differs and no fault, with 390 and 1,432 refused on each
side. NOT RUN: the rest of the record by both guards, and the third project's; the check below covers every command.

## The checks

- tests/test_hook_cost.py: every pattern compiles, and none but a few short ones does at the start; each program that a
  pattern names holds one of its `needs`, and each of the words is of a program; an `ls` and a Read compile no long
  pattern that they cannot need; a pattern is asked where its word stands, in a substitution too; a script is read
  however its name is quoted.
- 11 rows in notes/hook-cost/mutations.json, each RED. Three stored rows whose text moved have it in the drill's
  overrides.json.
- THE RECORD, every distinct command of the three projects, 325,883: where `needs` or `scripts_run`'s line passes a text
  over, the pattern was asked all the same. 2,829,785 texts passed over, and in none did it find anything. Asked on the
  prototype, whose words and line are the build's but for a command with `$'`; those, 2,257, on the build itself: none.

## Not built, and why

- A shorter PREFIX: what it reads was each time a hole closed. To make it short is to write the readers again.
- Compiled patterns kept on disk: `re` gives no way to save one, and a kept file would be one more thing to guard.
- A guard that stays running: a hook is a process for each call, and one that hangs would hold every role.

## Files

- `mishmeret/role_guard.py`, `tests/test_hook_cost.py`, `notes/hook-cost/mutations.json`, `tests/test_guard.py` (one
  line: it asks for `re.Pattern` by type), `.claude/skills/mutation-drill/manifest.json` and `overrides.json`.

## Its limits

- A long command still compiles what it uses.
- `needs` is a second list beside a pattern: a program added to the pattern alone would be passed over. The test holds
  the two together.
- `re` in this file is not the module: a name it lacks (`re.split`, say) is an AttributeError at that line's first use.
