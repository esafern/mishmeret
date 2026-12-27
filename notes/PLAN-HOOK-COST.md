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
1. `_late`, a pattern compiled at its first use. Each pattern of the module's own is made with it. A fault in a pattern
   then shows at its first use and not at the start, so a test compiles every one.
2. `needs`: for a pattern on a program's name, the words of which every match holds one (`git`; `pkill`, `killall`,
   `taskkill`). `_found` passes over a text that holds none of a pattern's words. The words are looked for in the very
   text that the pattern would read, so what is passed over could not have matched.
3. `scripts_run` ends at once where the command, its quotes taken off, holds no `.sh`: it gives `.sh` files alone. A
   `$'...'` can spell the letters otherwise, so a command with one is read as today.

No rule changes, and no refusal's words.

## Measured, on a prototype

Eight calls, three runs of each side in turn, medians in ms on a busy machine; exits and words the same on all sides:

    call                               main   1 alone   all three
    ls                                  306       264         100
    Read                                312        79          86
    Edit                                326       101         130
    cd, git status, head                291       215         100
    grep, tail, python3                 320       259         138
    git push (refused)                  371       198         184
    git -C <main> reset (refused)       420       213         188
    tmux kill-server (refused)          377       177         136

NOT RUN YET: the record (below). It waits for a quiet machine.

## The checks

- A test compiles every `_late` pattern of the module.
- A test holds each `needs` to its pattern: every program that the pattern names holds one of the words.
- A row for each `needs`, a word taken out, and one for `scripts_run`'s line; each to be RED.
- THE RECORD, two ways. Every distinct command of the projects: where `needs` passes a text over, the pattern itself is
  asked and must find nothing. And rule 45, main's guard beside this one, on a sample of the commands.
- The three projects' table above, again.

## Not built, and why

- A shorter PREFIX: what it reads was each time a hole closed. To make it short is to write the readers again.
- Compiled patterns kept on disk: `re` gives no way to save one, and a kept file would be one more thing to guard.
- A guard that stays running: a hook is a process for each call, and one that hangs would hold every role.

## Files

- `mishmeret/role_guard.py`, `tests/test_hook_cost.py`, `notes/hook-cost/mutations.json`, `tests/test_guard.py` (one
  line: it asks for `re.Pattern` by type), `.claude/skills/mutation-drill/manifest.json`.

## Its limits

- A long command still compiles what it uses.
- `needs` is a second list beside a pattern: a program added to the pattern alone would be passed over. The test above is
  what holds the two together.
