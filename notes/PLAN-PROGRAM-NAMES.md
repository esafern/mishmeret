# A program's name as the shell reads it, and a tmux text to its own end

mishmeret-builder's plan, 2026-12-28. The findings are girsa-verifier's (#3027) and mishmeret-verifier's (#3033); the
order is mishmeret-operator's (#3035). The forms are on the Board alone until every project's pin has moved.

## The case

1. The rules on files (the reviewer's in a hand-over folder, a tracked one edited in place, a closed one read by its
   folder) name 28 programs besides `cp`, and do not know them in every spelling that the shell reads as that name. The
   rules on git, tmux and claude do. #3027 found it for the readers; the writers have it too.
   On the record: 365,155 commands, all three projects'. In 71 the mask now reads such a name. By the whole hook 70 of
   the 71 get the same answer, and one is newly refused, rightly: an interpreter's edit of a tracked file.
2. The kill rule reads tmux's words short on one kind of line, and a stop of the live server can pass (#3033). It ends
   every role of a project at once. None on the record.

## What to build

1. `FILE_NAMES`, the programs those rules know, beside `RUN_NAMES`, and the mask reads both. A test holds the list
   to the three patterns that name them.
2. `_after_name`: where a rule's words start after such a name. claude's rule had this by itself.
3. `_tmux_given`: tmux's words, read to the shell's own end of the command. The pane rule had this by itself (#219);
   the kill rule takes it too.

## Files

- `mishmeret/role_guard.py`, `tests/test_program_names.py`, `notes/program-names/mutations.json`,
  `.claude/skills/mutation-drill/manifest.json` and `overrides.json` (five rows of other pieces, their lines moved).

## Measured

- Old guard against new, the whole hook, on the 71 commands: above. The kill rule and the pane rule, on the 3,541
  recorded commands that name tmux or wezterm: the same answer on each, no fault.

## Its limits

- A name that a variable, a brace list or a program's output gives is not read, as before.
- A check's own name (`guard.checks`) is not in the list: a slip there costs a wrong reading of a status, no file.
