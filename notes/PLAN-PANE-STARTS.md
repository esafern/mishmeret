# Plan: a role's start given to a pane

mishmeret-builder, 2026-12-28. The operator's #2974, its first, from the first project's operator; the reviewer's answer
is Board #219 A: refused for all but the project's operator. The forms are on the Board alone until this is on main and
every project's pin has moved.

## The case

A session's role, and so what it may do, is taken from the name it is started under, and the guard refuses a role that
starts one under another's (Board #185 A). It read the start that a role runs itself, and not one that it hands to
another terminal pane to run. On the record of the three projects, 3,541 commands with tmux or wezterm in them, 42 hand
a pane such a start, 38 of them distinct. All 42 are the first project's operator's, who starts a role for the reviewer
that way. (Board #219 said 36, two of them by that project's verifier: those two were strings in a test of the guard.)
No other role has done it. The case is its reach: any role could take the operator's or the verifier's rights.

## What to build

1. What tmux's own commands in a line give to a pane is read as a command of its own: the text typed there, for each
   pane its pieces in order, and the command a new pane, or tmux with no pane, is started with. It is judged for a
   role's start alone, by the rule that is there, `session_refusal`: another role's name is [others-name], one that
   cannot be read [session-unread].
2. The project's operator is let by for its own project's roles, and for a name that cannot be read. Another project's
   role is refused to it. A start that it runs itself stays refused, as #185 has it.
3. A script that hands a pane a start whose role is a variable is let through, as `agents.sh` has it.
4. `re` in role_guard.py is a copy of the whole module with `compile` changed, mishmeret-verifier's NIT of #2995: a flag
   that the ten names lacked stopped the guard at its import while this was written.

## Not built, and why

- A stop, or words, for another role's session, handed to a pane: #219 asked of starts.
- WezTerm's own commands that do the same: none on the record.

## Files

- `mishmeret/role_guard.py`, `tests/test_guard.py`, `notes/pane-starts/mutations.json`, `notes/PLAN-HOOK-COST.md` (its
  last limit), `.claude/skills/mutation-drill/manifest.json` and `overrides.json` (one row re-pointed).
- docs/REFERENCE.md: its sentence on `send-keys` into another role's pane, after every project's pin has moved.

## Measured

Old guard against new, `session_refusal` alone, each of the 3,541 commands as the role that ran it under its project's
config: 0 newly refused, 0 newly let through, 0 faults; 12.1 s in all on main and 12.7 here. The first project's 1,930
again, as a role that is no operator: 42 refused, and none that is no start.

## Its limits

- It reads the command as it is written, and one level into a script that it runs or gives to a pane: a guard on the
  ordinary forms. By kind, not read (#3018): tmux behind a variable, a function's own argument, a text from a program's
  output or a file, keys given by number, a redirect in the middle of the command, and those of tmux's commands that
  keep or run a text or a command of their own (#3029).
- A text typed to a role's own session is refused where a line of it, or a bracket in it, stands as such a start would
  as a command. In a sentence it passes. None on the record.
- The guard cannot tell whether the reviewer asked the operator for a start.
