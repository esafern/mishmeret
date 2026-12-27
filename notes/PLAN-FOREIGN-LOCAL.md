# Plan: a list of closed repositories that stays on this machine

mishmeret-builder, 2026-12-27, on the reviewer's Board #100 A ("Local file, guard.foreign only") and #205 A ("The local
list, built next": after #203's mends, before uv), and mishmeret-operator's requests #1486 and #2827. The names it is
for are on the Board alone; those here are placeholders. REVISED on the verifier's READY ONCE REVISED (#2833, #2836;
notes/reviews/foreign-local-plan-2026-12-27.md) and the architect's conditions 1 to 4 (#2830;
notes/design/foreign-local-2026-12-19.md).

## The case

`guard.foreign` closes another project's repository to every role: each write there is refused, by git or a file tool.
Its entries stand in the config, which is committed, and this repository is public. So a private project's name is
either published or left out, and a repository left out is open to our roles.

- TODAY: a repository that another project makes in the next days is to be closed to our roles, and its name is not to
  be published (#205).
- THE REACH is another project's repository. Our fenced roles cannot write there whatever the guard says; the verifier
  and the operator have no fence, and only their briefs keep them out. Once those two are in their fence the file is a
  second hold for us, and the only one for a project with private names and no fence.
- ON THE RECORD: one such write, before the rule was made (d87aa497, through land.py). Since then the rule has refused
  nothing: 0 [foreign] refusals in the transcripts of this project that are still kept, where the same search finds 47
  of [tracked-write]; and 0 in the Board's 1,201 refusal rows since 12-07 (the verifier's count).

## What to build

1. THE FILE: beside the main clone's config, the config's own name with `.local.json` for `.json`:
   `.claude/mishmeret.local.json` here, `.mishmeret/config.local.json` in a project set up by setup_project.py. It holds
   `{"guard": {"foreign": [paths]}}` and nothing else.
2. `config.foreign_local(path)`: its entries and its path. ONE FILE PER REPOSITORY (condition 1): it is found through
   `main_clone`, whichever worktree's config was read. No file, no entries. A file that is not JSON, that holds any
   other key or shape, or an entry that is not absolute once `~` is expanded, is a ConfigError that names the file.
3. `role_guard.foreign_tree`, the one reader of the committed list, reads both. The local entries are added; none can
   take a committed one away. It is asked only for a write, so a command that only reads never opens the file.
4. OUR OWN REPOSITORY IS NO ENTRY (condition 2), in either list: where the repository that matched is the project's own,
   the guard refuses with a sentence naming the file and the entry.
5. THE REFUSAL SAYS WHICH LIST the entry is in, with the local file's path, so a role that is refused for a name that it
   cannot find in the config knows where to look. A fault in the local file (2, 4) names the way out too: take it away
   with `rm`, then write it again.
6. `board.py facts` says for each project what its two lists close, in counts and never by name (conditions 3 and 4):
   "guard.foreign: 2 in the config, 1 in the local file", "no local file", "1 names no repository here", or the file's
   fault. An entry whose folder is not there closes nothing, and a slip in a path looks the same; this line is the one
   place that shows it.
7. NEVER COMMITTED: its line in this repository's .gitignore, and in the one that setup_project.py writes.
8. A TEST OF OUR OWN CONFIG (tests/test_own_project.py): no entry of its `guard.foreign` stands in its `guard.trees`
   too. Our own repository in the committed list would land today, and then every landing, and the mend itself, would be
   refused; only a shell write mends it (the verifier's LOW 3). By name, since the gate runs in a clone.

NOT CHANGED: `sensitive_paths` and `trees` stay in the committed config alone (#100 A).

## Where this differs from what was asked

- Condition 2 said that config.py refuses such an entry, at the load. Here the guard does, when a write meets it, so
  `ls` and the Board still run. The architect and the verifier agree.
- An unknown key makes the guard refuse (#1486). Here it refuses each write by git, land.py or a file tool, not each
  command. The operator can take the broken file away by `rm` (run); the file tools are refused to them until then.
- #100 names "land.py gate (or the status report)" for the line. It is in `facts`, which the status report reads: the
  operator ran it 55 times on the record, and `land.py gate` once.

## The prototype's measure

On a scratch clone of main, 35 lines in and 3 out: items 1 to 5, without the absolute path and the way out. The guard
run as a hook, as the verifier and once as the operator, on two placeholder repositories, each with a worktree. The
guard's and the config's own tests that touch it: 66 passed. The verifier ran the same change on clones of its own.

- With the file: a commit in the other repository, a commit in its worktree and a file written there are refused, to the
  operator too; its log, a branch of our own, a file in our own worktree and `ls` pass. The same with the config read
  from the main clone and from a worktree.
- With no file, or an entry whose folder is not there: each of the eight forms passes, as today.
- An unknown key, or a string in the list's place: the writes refused, the file named; the log and `ls` pass.
- Our own worktree as an entry: writes in our repository refused, file and entry named; the other repository's pass.
- THE COST, the verifier's count of git calls, on main / with no file / one entry / three: `git branch x` 7, 8, 9, 11;
  three tags in one command 21, 24, 27, 33; `git log` 3 throughout; `ls` 0. Under 10 ms each; no cache.

## Tests

- tests/test_guard.py: the forms above through the guard as a hook, from the main clone's config and from a linked
  worktree's, its Board a folder of the test's own. Both lists at once. Our own repository in each list.
- tests/test_config.py: the file's shapes, each refused by name; a relative entry; no file.
- tests/test_board.py: the line of `facts`, in each of its four forms; a file beside a worktree's config is "no local
  file". tests/test_setup_project.py: the .gitignore line. tests/test_own_project.py: item 8.
- Each of the items red with it taken out. Rule 45 on the whole record, old against new, with no local file: 0 changed
  is what is expected.
- Inside a fence, by a real profile: the guard reads the main clone's file, and a write to it is refused.

## The build, 2026-12-27

- As planned: 57 lines in and 4 out in config.py, role_guard.py and board.py.
- Mutations: notes/foreign-local/mutations.json, 15 rows, each red at the rule's own test. One stored row re-pointed,
  red (brief-core's c22). Items 7 and 8 have no row, since mutate.py copies no `.claude/`: on a clone, the test of each
  is red with the .gitignore line taken out, and with our own repository in the committed list.
- Inside a real fence, for both runners: the file is read, and taking it away is refused.
- The whole suite, 2026-12-27: 844 passed, main's 839, none gone.
- Rule 45, main's guard against this one, each command as the role that ran it, with no local file: the whole record of
  2026-12-26, 356,849 commands. None is decided otherwise, no fault; 392 are refused by [foreign] on both sides. It
  judges Bash commands alone: a file tool's write is in the new test. land.py in a closed tree is tried by the older
  test, for the config's list; both lists are read by the one function that each write asks, `foreign_tree`.

## Limits

- A role with no fence that is not the operator can still write or delete the file by a shell command: the file tools
  are refused there, the shell is not. It is so for every untracked file of the main clone. The architect and the
  verifier agree to leave it to the fence.
- A session whose config is read from a second clone, or from a copy outside git, finds no file and says nothing. Our
  five trees are worktrees of one clone.
- An older pin does not read the file and says nothing: a pin moved back opens what it closes.
- Each machine has its own file. A name that was pushed already stays in the history.
- A refusal prints the entry to the role, whose log may then carry it. The lane check holds that where the name stands
  in the main clone's `.claude/roster.local.json`, as the operator has put it (#2839).

## After it lands

The operator writes the file, with our next pin move (#2827), reads the line of `facts` after it, and again once the
repository is there. I tell the two other projects' operators of the file, its .gitignore line and the roster's, which
are theirs to add.

## Files

- mishmeret/config.py, mishmeret/role_guard.py, mishmeret/board.py, mishmeret/setup_project.py, .gitignore;
  tests/test_guard.py, tests/test_config.py, tests/test_board.py, tests/test_setup_project.py,
  tests/test_own_project.py; notes/foreign-local/mutations.json, .claude/skills/mutation-drill/manifest.json;
  docs/REFERENCE.md.
