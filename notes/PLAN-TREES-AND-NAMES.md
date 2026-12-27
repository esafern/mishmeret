# Plan: the guard judges every tree a command names, and a name as the volume reads it

mishmeret-builder, 2026-12-27. One guard piece, its turn the reviewer's (Board #214 A). The findings are those of the
reviewer's audit of 2026-12-27; the forms are on the Board alone (#2157, #2895, #2896) until this is on main and the
projects' pins have moved, so this plan names none of them.

## The case

Three places where the guard judged another folder, file or ref than the one that the program goes on to use. The first is
MEDIUM: an agent types it by mistake, no ref moves, so the ref hook does not see it, and only a fence stops it. The other
two are LOW, and so is a fourth, left over from the piece before (#2851, LOW 1).

COUNTED on the record of the three projects, 359,295 commands: 1,333 have the first one's shape, 1,287 of them with every
name written out. All of those judged by main's guard and by this one, each as the role that ran it: no decision differs.
So the shape is common, no recorded use of it did harm, and the mend refuses no recorded work.

## What to build

1. `_folders()`: each folder that a word of git's or of a cd may name, where a word names more than one. It uses the list
   reader that the write rules have (`_loop_words`), which now keeps the words it can read when one beside them cannot be.
   `_globbed()` asks the disk. `_git_trees` and `_places_before` go through every folder.
2. `_git_dirs` remembers its answer for the one call that the process judges. Without it a wide read over the 78 folders of
   `~/work` took 1.4 s for each git command in it; with it 0.6 s in all. The limit is 12 s.
3. `pi_guard.ts` turns a path into a file as pi's own `normalizePath` does. One that pi cannot read is blocked.
4. `_owner`, which the ref hook asks too: a ref is compared as the volume compares it (`_fold`), but under a glob of
   `guard.refs` only where the ref is there already, so that a role's own new tag falls under no one else's.
5. `_as_named`: a worktree or a pin is compared by the file, as the sensitive rule does.
6. One line in `_leads`, the verifier's own mend (#2851).

## Files

- `mishmeret/role_guard.py`, `mishmeret/pi_guard.ts`.
- `tests/test_trees_and_names.py`, new; rows in `tests/test_ref_hook.py`, `tests/test_pi_role.py`, `tests/test_uv_run.py`.
- `notes/trees-and-names/mutations.json`, and its row in the drill's manifest.
- README's Limits and docs/REFERENCE.md: after the pins have moved, with the forms.

## What it costs

- A list that names a guarded tree and then steps over it by a test (`if`, `continue`) is refused: the guard does not run
  the test. None on the record.
- A git question for each folder named, once; for a ref that only `_fold` brings under a glob, one more.
- On a volume that keeps two such names apart, both are the operator's where one is.

## Not built

- A name that cannot be read, from a program's output or a file: it stays let through, as today. Refusing it would stop
  proper work; how often is on the Board.
- pi's other spellings of a file that is not there as written (spaces, quotes): the same folder, so the same tree. A
  sensitive path is the only one that could differ, and no config lists one with such a name.
- The audit's other LOWs: my small items, by the operator's #2896.

## Measured

- 28 rows, 28 RED, each where its rule is checked.
- Rule 45: to run, on the 35,122 recorded commands that the new code can read otherwise and one in 20 of the rest.
- Not measured: Linux, Windows. The tests stand in for the volume, so they do not depend on it.
