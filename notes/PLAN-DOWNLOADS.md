# Plan: a rule for ~/Downloads (message #66)

mishmeret-operator's message #66, a new rule from the reviewer in the operator's pane (2026-12-07): "rule - all roles
in all projects can read from ~/Downloads; create symlinks/aliases there; consider roles that need to write new files -
trigger downloads from the internet or otherwise; overwrite existing symlinks or change target location?" Its turn,
the builder's, after pi piece 2 (and, on the reviewer's later turns, after #81, #86 and #83), with no architect
reading first. The operator's reading, put to the reviewer and not yet decided: 1. read: every role; 2. links: a new
name only, `ln -sf` over an existing name refused; 3. new files: new names only, a download into its own new folder;
4. overwrite or retarget a link, or delete a file: refused to every role.

## The case

Today the guard has no rule for ~/Downloads: every role may read, write, link, overwrite and delete there.

On the record (both projects' Claude Code and pi transcripts, extracted 2026-12-08 by guard-measure's extract.py;
a command counted once): 674 distinct commands name ~/Downloads - Mishmeret's 38 (mishmeret-operator 30,
mishmeret-builder 6, no role 2), Girsa's 636 (girsa-operator 379, girsa-architect 106, girsa-builder 47,
girsa-demo-operator 40, girsa-verifier 34, girsa-ui-steward 8, no role or another 22). By form, a command counted
under each form it holds:

| form | Mishmeret | Girsa |
|---|---|---|
| read or other (ls, cat, diff, a path named) | 38 | 538 |
| `ln -sf` over a name | 0 | 158 |
| `ln -s`, a new name | 0 | 3 |
| cp or mv from ~/Downloads | 0 | 22 |
| cp or mv into ~/Downloads | 0 | 3 |
| a redirect or tee into it | 0 | 3 |
| mkdir, touch, unpack | 0 | 14 |
| rm | 0 | 6 |
| open | 0 | 1 |

No file tool (Write, Edit, MultiEdit, NotebookEdit) wrote under ~/Downloads: 0 of the 27 transcript folders' tool
calls.

Read, most of the writes are one practice: a role hands a file to the reviewer as a link in ~/Downloads to the file in
its own tree (a draft, a review, a release zip under `~/work/<a project or its drafts>`), and when the draft is revised
it re-points the same name (`ln -sf`). #66's rules 2 and 4 as worded refuse the 158 `ln -sf`.

Read again after the reviewer's answer (each write segment naming ~/Downloads, 2026-12-08; the scratch's seg.py): the
6 `rm` are of FILES - a `.tar.gz` (3), a `.txt` (2), a `.zip` (1), a role's own export by its name - not of links, as
the Board's question had said. The 4 `mv` move the reviewer's downloads (a `.jsonl`, two `.json`, two `.zip` in one) out of
~/Downloads into a project's folder. The 189 `ln` segments, the 6 `rm`, the `cp`/`mv` into it: every name written
plain (`~/Downloads/<name>` or its full path), none through a variable; 2 `cp` from it through a glob.

## The question for the reviewer (the Board)

What may a role change that is already in ~/Downloads? The guard can tell, at the call, what a name is now: a link
(and where it points), a file, a folder.
- A (recommended): a LINK may be re-pointed or removed by any role - the hand-over practice; a FILE or FOLDER already
  there is the reviewer's: never overwritten, moved or removed. New names - a link, a file, a download into its own
  new folder - every role. Read: every role. Cost: a hand-over made as a copy (3 on the record) is not replaced; the
  next revision takes a new name. A link the reviewer made by hand could be re-pointed by a role. The record's
  `ln -sf` and `rm` pass, as far as each was of a link (the record holds the commands, not what each name was then).
- B: #66 as worded - nothing there is changed or removed; each revision is a new name (`-v2`, `-v3`). The 158
  `ln -sf` and 6 `rm` on the record are refused.
- C: a record of which role made each name; a role changes or removes only its own. A ledger file outside the
  repositories, written by the guard at each new name; more code, and a name made before it has no owner.

The reviewer's answer (Board #34, 2026-12-08): "A - A link may be re-pointed or removed by any role". Its cost, as read
again above: the 6 `rm` of a role's own file and the 4 `mv` of the reviewer's downloads are refused - a role copies a
download out (`cp`, the file stays) and leaves a file it put there for the reviewer to remove.

## What changes (A)

THE HOLE ON MAIN: no rule names ~/Downloads or a hand-over folder (`grep -n Downloads mishmeret/role_guard.py`: none),
so every form below passes today; no probe is needed to show it.

1. `handover_refusal(command, cwd, folders=HANDOVER)` in role_guard.py, a Bash rule for every role, the operator too
   (the reviewer's "all roles in all projects"), tag `[handover]`. Each simple command (BOUNDARY and PREFIX, as the
   copy and in-place rules find theirs) names the paths it would change:
   - `ln`, `cp`, `install`, `rsync`: the destination - the last path word, or `-t DIR`'s; an existing real folder
     (and `ln` without `-n`) makes it `<folder>/<each source's base name>`;
   - `mv`: that destination, and each source;
   - `rm`, `unlink`, `rmdir`, `tee`: each path word;
   - a redirect anywhere in the command (`>`, `>>`, `>|`, `&>`, `&>>`): its target;
   - `curl -o`/`--output`, `wget -O`/`--output-document`: its file.

   A path is in a hand-over folder when its parent folder, links followed, is one or is inside one. Refused when such
   a path, not followed, is now a file or a folder (`os.lstat`; a trailing `/` follows a link, so `rm -r link/` is the
   folder it points to). A link, a name not there, every read and every other program pass. A glob is expanded and
   each match judged; a name the guard cannot read (a variable the command does not set, a substitution) whose readable
   start is a hand-over folder is refused - none on the record. The folder before it is `_dir_before`'s (a `cd`
   first); `bash -c "..."`'s argument is read as a command.
2. The file tools: Write, Edit and NotebookEdit of a path in a hand-over folder that is now a file (not a link) are
   refused, every role; a new name passes. In check()'s file-tool branch, ahead of the pin and main-tree rules.
3. The config: `guard.handover`, OPTIONAL, a list of folders; absent, no rule. `~/Downloads` in Mishmeret's own
   config; setup_project.py writes `["~/Downloads"]` for every new project; Girsa's config is girsa-operator's,
   named in the pin notice.
4. rules.py: `handover_refusal` in RULES, after `inplace_refusal`. It reads the folder as it is at the call, so rule 45
   judges the record against today's ~/Downloads on both sides: a name that was a file then and is gone now passes,
   and a name that is a file now was perhaps a link then. The newly refused are read with that said.
5. The guard-measure steps: a test per form on a temporary hand-over folder (a file, a link, a folder in it), each
   rule red with it taken out; rule 45 on both projects' records, every newly refused command read.

Not read, said in the rule's comment: `find -delete` and `-exec`, `unzip -o` or `tar -x` into the folder, `xargs`, an
interpreter's or a script's own writes (`python -c`, `shutil`), `ditto`, `dd of=`. None of them on the record writes
into ~/Downloads (the scratch's seg.py: its `unzip`s all read a zip there and write elsewhere).

## Not in this piece

- "Run what was downloaded": the guard cannot see it reliably (the briefs' rule stays the briefs').
- Other shared folders (~/Desktop, iCloud): none on the record asked.

## Files

- mishmeret/role_guard.py, mishmeret/config.py, mishmeret/setup_project.py, .claude/mishmeret.json
- tests/test_guard.py, tests/test_config.py, tests/test_setup_project.py, .claude/skills/guard-measure/rules.py
- README.md; notes/PLAN-DOWNLOADS.md, notes/LOG.md
