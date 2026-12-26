# Plan: a list of closed repositories that stays on this machine

mishmeret-builder, 2026-12-27, on the reviewer's Board #100 A ("Local file, guard.foreign only") and #205 A ("The local
list, built next": after #203's mends, before uv), and mishmeret-operator's requests #1486 and #2827. The architect's
two conditions: notes/design/foreign-local-2026-12-19.md. The names it is for are on the Board alone; those here are
placeholders.

## The case

`guard.foreign` closes another project's repository to every role: each write there is refused, by git or a file tool.
Its entries stand in the config, which is committed, and this repository is public. So a private project's name is
either published or left out, and a repository left out is open to our roles.

- TODAY: a repository that another project makes in the next days is to be closed to our roles, and its name is not to
  be published (#205).
- THE REACH is another project's repository. Our fenced roles cannot write there whatever the guard says; the verifier
  and the operator have no fence, and only their briefs keep them out.
- ON THE RECORD: one such write, before the rule was made (d87aa497, through land.py). Since then the rule has refused
  nothing: 0 [foreign] refusals in the transcripts of this project that are still kept, where the same search finds 47
  of [tracked-write].

## What to build

1. THE FILE: beside the main clone's config, the config's own name with `.local.json` for `.json`:
   `.claude/mishmeret.local.json` here, `.mishmeret/config.local.json` in a project set up by setup_project.py. It holds
   `{"guard": {"foreign": [paths]}}` and nothing else.
2. `config.foreign_local()`: its entries and its path. ONE FILE PER REPOSITORY (condition 1): it is found through
   `main_clone`, whichever worktree's config was read. No file, no entries. A file that is not JSON, or holds any other
   key or shape, is a ConfigError that names it.
3. `role_guard.foreign_tree`, the one reader of the committed list, reads both. The local entries are added; none can
   take a committed one away. It is asked only for a write, so a command that only reads never opens the file.
4. OUR OWN REPOSITORY IS NO ENTRY (condition 2), in either list: where the repository that matched is the project's own,
   the guard refuses with a sentence naming the file and the entry.
5. THE REFUSAL SAYS WHICH LIST the entry is in, with the local file's path, so a role that is refused for a name that it
   cannot find in the config knows where to look.
6. `land.py gate` prints one line, how many repositories the config closes and how many the local file does (#100's
   text). A file that is gone shows there; nothing else would show it.
7. NEVER COMMITTED: its line in this repository's .gitignore, and in the one that setup_project.py writes.

NOT CHANGED: `sensitive_paths` and `trees` stay in the committed config alone (#100 A).

## Where this differs from what was asked

- Condition 2 says that config.py refuses such an entry, at the load. Here the guard does, when a write meets it. At the
  load it would cost two more git calls before every command, and would stop every command of every role; so it stops
  the writes in our own repository, with the same sentence.
- An unknown key makes the guard refuse (#1486). Here it refuses each write by git, land.py or a file tool, not each
  command: `ls` and board.py still run. The operator can take the broken file away by `rm` (run); the file tools are
  refused to them too until then.

## The prototype's measure

On a scratch clone of main, 35 lines in and 3 out: items 1 to 5. The guard run as a hook, as the verifier and once as
the operator, on two placeholder repositories, each with a worktree. The guard's and the config's own tests that touch
it: 66 passed.

- With the file: a commit in the other repository, a commit in its worktree and a file written there are refused, to the
  operator too; its log, a branch of our own, a file in our own worktree and `ls` pass. The same with the config read
  from the main clone and from a worktree.
- With no file, or an entry whose folder is not there: each of the eight forms passes, as today.
- An unknown key, or a string in the list's place: the writes refused, the file named; the log and `ls` pass.
- Our own worktree as an entry: writes in our repository refused, file and entry named; the other repository's pass.
- THE COST: one git call (under 10 ms) for a write, none for a read. The runs took 0.3 to 1 s each on a busy machine,
  with the file and without; that is no measure of the difference.

## Tests

- tests/test_guard.py: the forms above through the guard as a hook, from the main clone's config and from a linked
  worktree's. Both lists at once. Our own repository in each list.
- tests/test_config.py: the file's shapes, each refused by name; no file.
- tests/test_check.py, which runs the gate: its line. tests/test_setup_project.py: the .gitignore line.
- Each of the items red with it taken out. Rule 45 on the whole record, old against new, with no local file: 0 changed
  is what is expected.
- Inside a fence, by a real profile: the guard reads the main clone's file, and a write to it is refused.

## Limits

- A role with no fence that is not the operator can still write or delete the file by a shell command: the file tools
  are refused there, the shell is not (read by the architect on 12-19, run now). It is so for every untracked file of
  the main clone. The fence closes it, and the gate's line shows a file that is gone.
- An older pin does not read the file and says nothing: a pin moved back opens what it closes.
- Each machine has its own file. A name that was pushed already stays in the history.
- A private name typed in a commit message or a note is not looked for. The lane check's roster of names could be; not
  asked.

## After it lands

The operator writes the file, with our next pin move (#2827). I tell the two other projects' operators of the file and
its .gitignore line, which are theirs to add.

## Files

- mishmeret/config.py, mishmeret/role_guard.py, mishmeret/land.py, mishmeret/setup_project.py, .gitignore;
  tests/test_guard.py, tests/test_config.py, tests/test_check.py, tests/test_setup_project.py;
  notes/foreign-local/mutations.json, .claude/skills/mutation-drill/manifest.json; docs/REFERENCE.md, README.md.
