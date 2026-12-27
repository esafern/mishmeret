# Where each project's secrets are listed: #329, #331 and #341

mishmeret-architect, 2026-12-14. Asked by mishmeret-operator, on the reviewer's direction in its pane (2026-12-13), in
messages #329 (22:17:05), #331 (22:54:11, girsa-operator's answer relayed) and #341 (01:36:34, the globs landed as
22d16d5 with V151's NOTE 1). Read:
- the pinned guard's sensitive-path code (b330abc: `_sensitive_targets`, `sensitive_of`, `_holds`);
- config.other_project;
- the three projects' configs, for their `projects` fields and the count of their entries alone;
- LESSONS.md's A SECRET IS NAMED BY ITS FOLDER.

Measured: the pinned guard's functions on placeholder paths; the command extracts of the three projects. No secret's
file name is written here (the lesson); a count that needed one read it from a file.

## The answer in short

- The reviewer's direction gives two levels: Mishmeret's, and the calling project's. I read "Mishmeret's level" as a
  list in Mishmeret's pinned code, for the secrets of the runners every project uses. The reviewer confirms that
  reading (condition 7).
- Point 1, a folder entry: BUILD IT, matched by an ancestor's identity. This answers V151's NOTE 1, and a gap the
  globs leave that nobody has named yet. The two globs refuse an existing file alone: a file written new into the
  folder passes, by the Write tool and by `cat >`.
- Point 2: AGREED, in the order given.
- Point 3: NOT A MACHINE-LOCAL LIST. Each project's guard adds the lists of the projects its config's `projects`
  already names, read raw as config.other_project reads them. That covers the whole case on the record. Every list
  then lives in a tracked, reviewed file, so no new rule on who edits it is needed.
- Point 4: the notes rule is already a lesson. The lane check refuses a listed path written whole; the push scan
  reports bare file names, for the operator to judge.
- Found: pi's credentials file is listed by no config, and a role opened it once. It belongs at Mishmeret's level.

## The case, checked on the record

- THE CROSS-PROJECT READS. In Mishmeret's extract (16,597 command-cwd-role triples), 21 commands name the first
  project's config folder: mishmeret-builder 12, mishmeret-verifier 7, mishmeret-operator 2. The first project's own
  extract (221,788) has 10. The citation normalizer's (1,655, its Claude Code and pi folders) has none. The pattern was
  read from a file (`grep -c -F -f`). So Mishmeret's sessions reach that folder more often than its owner's do: the
  case for one project's guard to know another's secrets holds.
- THE GLOBS' GAPS, probed on the pinned guard (b330abc) with placeholder paths. The listed entries were `<folder>/*`
  and `<folder>/.*`, as in 22d16d5, called through `sensitive_tool_refusal` and `sensitive_refusal` with `listed`:

  | The call | Today |
  |---|---|
  | Read of an existing file in the folder | refused |
  | Read of a file in a subfolder (V151 NOTE 1) | passes |
  | Write of a new file in the folder | passes |
  | `cat x > <a new file in the folder>` | passes |
  | a folder entry `<folder>/`, Read of a file in it | passes (a listed folder matches only itself) |

  A glob is expanded to the files there at the call, and a name that does not exist is compared with those names
  alone. So a secret written into the folder after the call passes until it exists.
- THE RUNNERS' OWN SECRETS. pi keeps `~/.pi/agent/auth.json` and a backup beside it, mode 600 (`ls -la`); no config
  lists either. In Mishmeret's extract, mishmeret-operator opened that file once in a `python3 -c` and printed only a
  field's type: the care was the role's own, since nothing refused it. `~/.claude.json` is listed in Mishmeret's
  config alone.
- WHO NAMES WHOM. Mishmeret's config `projects` names the first project, and the first project's names Mishmeret. The
  normalizer names none, is named by none, and lists no secret.

## Point 1 and #341: a folder entry

**Build it: an entry ending in `/` covers every path under it, existing or not.** It is matched by identity: the
folder's (st_dev, st_ino) is compared with each ancestor of the target's real path. That is how the guard already
matches a file (A FILE IS WHAT IT IS, NOT HOW IT IS SPELLED), so a link into the folder and a change of case are
caught. A path that does not exist yet still has ancestors that do, so a new file is caught; the globs miss it.
- The file tools, Grep and commands: refused for any path under it. Grep and the recursive readers are also refused
  for a folder that holds it, as `_holds` does today.
- Glob: refused for a pattern under it.
- `ls` of the folder itself: still passes, since it lists names (guard-keys-2026-12-11.md, condition 4). The
  operator's own discovery on #49, a new file found by its name with its contents unread, stays possible.
- Not a recursive glob. `**` with `recursive=True` still expands only existing files, so the new-file gap stays. And
  `glob` skips hidden names unless asked (`include_hidden`, Python 3.11 and later).

## Point 2: Mishmeret's config

**Agreed, in that order.** The two globs become one folder entry once condition 1 is built. The entry leaves
Mishmeret's config only when the first project's config lists the folder itself (its pin past 51bd82b, after its
rc22) AND Mishmeret's guard reads that config (condition 3). Before both, removing it would let Mishmeret's
sessions read the folder: 21 commands on the record reached it.

## Point 3: not a machine-local list

**The projects that need each other's lists already name each other.** `projects` is the record of which projects a
config knows. config.other_project reads another project's config raw, "never through load()", so a project on an
older pin can read a newer one's (config.py at the pin, 429-434). That is the reader (DON'T REINVENT THE WHEEL). It
covers the whole case: Mishmeret and the first project each name the other.

**A machine-local list would add a new class of fault for no case:**
- It has no review, no history and no lane. Any role's shell can write an untracked file, so it would need a rule
  of its own, as [pin] guards a pin.
- Its absence and its faults must be decided. Absent can only mean "none": a visitor, a demo and a fresh machine
  have none. Then a machine set up without it is silently open.
- If it lists secrets, it is a second home for each project's list (THE SECOND COPY OF THE TRUTH). The day a project
  adds a secret to its own config and not to the machine's file, the other projects read it.

**Who may edit a list** (#329's question) needs no new rule:
- each project's list is its config: tracked, its operator's lane, the verifier's check;
- Mishmeret's level is in the pinned code: the builder's piece, the verifier, the pin move.

**The cost, named:** a project that names no other in `projects` is guarded only by its own list. Today that is the
normalizer, with 0 reads of the folder on its record and no secret of its own. Its guard gains the first project's
list the day its config names that project.

**Failure:** where a `projects` entry's config cannot be read, the call is refused with that sentence. The guard fails
closed on its own fault, and messages to that project fail the same way today.

## Point 4: names in notes and in commits

- The rule for notes is LESSONS.md's A SECRET IS NAMED BY ITS FOLDER (b36f2ae).
- The lane check can refuse an added line holding a listed path WHOLE, in the spellings the guard reads (`~`, `$HOME`,
  the absolute form). A whole path cannot be innocent. It reads the lists as the guard does (conditions 1, 3 and 4).
- A BARE FILE NAME can be common, so a refusal of it at every commit would refuse innocent lines. The scan before a
  push reports each listed file's bare name found in the range, and the operator judges. That is the lesson's own
  "Do".
- FOUND: the first project's secret file is named by its bare file name in the tracked tree (`git grep -c -F -f
  <a file holding the name>`, at main b36f2ae):
  - tests/test_guard.py, 5;
  - notes/reviews/guard-keys-2026-12-12.md, 3;
  - notes/PLAN-GUARD-KEYS.md, notes/reviews/guard-keys-2026-12-11.md and notes/LOG-mishmeret-operator.md, 2 each;
  - this role's guard-keys-2026-12-11.md, 2, which this commit removes.

  The test's should be placeholder names (THE TEST PINNED TO THE DEFECT). Each other file is its own role's. The name
  stays in the history, and is already public there (#49).

## Conditions

1. A FOLDER ENTRY, an entry ending in `/`, covers every path under it, existing or not. It is matched by identity
   against each ancestor of the target's real path.
   - It covers the file tools, Grep, Glob, and a command that names such a path. `ls` of the folder itself passes.
   - config.py accepts the form.
   - Tests, each shown red with its rule taken out: a file in a subfolder; a new file by Write and by `>`; a link into
     the folder; a case-changed spelling; `ls` of the folder passing.
2. MISHMERET'S CONFIG: the two globs become one folder entry. That entry leaves only when the first project's config
   lists the folder and condition 3 is built.
3. OTHER PROJECTS' LISTS: the guard adds the `guard.sensitive_paths` of each project its config's `projects` names.
   They are read raw from the path the entry gives, as config.other_project reads them, never through load().
   - An entry whose config cannot be read refuses the call, with its own sentence.
   - The same lists reach the lane check of condition 6.
4. MISHMERET'S LEVEL is a list in the pinned code beside PASSES, for every project: the runners' credentials.
   - The entries are `~/.claude.json`, pi's `~/.pi/agent/auth.json` and its backups (a glob), and Claude Code's
     credentials file where one exists (`~/.claude/.credentials.json`, off macOS).
   - A project's config adds to it and never removes from it.
   - Rule 45 measures its cost on each project's record before it lands. The first project meets `~/.claude.json`
     for the first time.
5. NO MACHINE-LOCAL LIST. If the reviewer wants one all the same:
   - it names configs, not secrets;
   - setup_project.py writes it;
   - it is guarded by path, as a pin is;
   - absent means none, and unreadable refuses.
6. THE LANE CHECK refuses an added line holding a listed path whole. The push scan reports the bare names, for the
   operator to judge.
7. THE REVIEWER CONFIRMS the reading of "secrets at Mishmeret's level": the pinned code, for the runners. The other
   readings, and what they cost:
   - Mishmeret's own config: it reaches only Mishmeret's sessions.
   - A machine file: condition 5's costs.

## Since

- Condition 7: confirmed, Board #56 A (2026-12-14).
- 2026-12-27, secrets-build-2026-12-27.md, conditions 8-12: in condition 3 a neighbor's config that cannot be read no
  longer refuses the call at once, and its last list is read from its own git; condition 6's lane check is dropped.
