# Plan: the six tests that block 1.0

mishmeret-builder, 2027-01-01. Board #244 A, its first part. Tests alone: no line of `mishmeret/` changes. Plan and build
go to the verifier together.

## The case

The full audit broke each promise of the code on a copy and ran the whole suite. For nine of them the suite stayed
green, or only the drill's bookkeeping failed, though the break lands unchecked code, tells a refusal as done, or opens
what a document says is closed (V-7m.md, tests 2 to 7; its test 1 landed in 58155c98). The code is right today. A later
change could undo any of them, and no one would be told.

## The tests

| Audit's | The promise | The test |
|---|---|---|
| 2 (S-step-5) | the Board's page listens on this Mac only | `test_board.py`, `..._listens_on_this_mac_alone`: the address that the server's real socket holds |
| 3 (L-step-25) | a notes commit in the main tree takes documents only | `test_guard.py`, `..._in_the_main_tree_as_notes`: a real lane check, run whole; HEAD and the index unmoved |
| 3 (L-site-18) | a red gate stops a code commit there | `test_guard.py`, `..._fails_its_gate_...`: the same, and main's hold released |
| 4 (L-step-76) | a config with no `land.verdict` asks for the verdict | `test_guard.py`, `..._silent_on_the_verdict_...`: land.py read on such a config |
| 5 (L-site-49) | git's refusal of a commit is not told as made | `test_guard.py`, `..._git_refuses_is_not_told_as_made`: a pre-commit hook that refuses |
| 5 (H-site-17) | git's refusal of the hand's merge is not told as landed | `test_hand.py`, `..._git_refuses_is_not_told_as_landed`: an unsaved edit in main's tree |
| 6 (G-step-11, G-step-13, G-kind-46) | no tool reads or names a login file, backups included | `test_secrets.py`, the logins' test, widened: Read, cat, Grep and Glob on each path; a login added to the guard's list must be added here |
| 7 (R-step-9) | the push hook takes nothing from the command's settings | `test_ref_hook.py`, `..._none_of_the_commands_settings`: the ref hook's own table, now shared (`SETTINGS`), nine settings |

## Files

- `tests/test_board.py`, `tests/test_guard.py`, `tests/test_hand.py`, `tests/test_secrets.py`, `tests/test_ref_hook.py`
- `notes/blocking-tests/mutations.json` and its row in the drill's manifest (Board #80 A)

## Measured

Each of the audit's nine breaks, planted again as it wrote it (b9 takes the path out of the list), and one more (b11: a
backup matched by no file): 11 rows, 11 red, each where its promise is.

## Not in it

- What V-7m.md calls worth having and not blocking: the exit status of `gate` and of a red landing, HEAD moved during
  the gate, xfail in the comparison, the night run's lines.
- A new project's starter lane check, which lets code through as notes: found while writing test 3, asked on the Board.
- The ref hook's rows are the same nine commands as before, now made from the shared table.

## What a project brings at its pin move

Nothing.
