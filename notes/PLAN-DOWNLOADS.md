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

Read, the forms are one practice: a role hands a file to the reviewer as a link in ~/Downloads to the file in its own
tree (a draft, a review, a release zip under `~/work/<a project or its drafts>`), and when the draft is revised it
re-points the same name (`ln -sf`); when a name is finished with, it removes the link (`rm -f ~/Downloads/<name>`, 6).
#66's rules 2 and 4 as worded refuse those commands (158 with `ln -sf`, 6 with `rm`).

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

## What changes, once answered (A)

1. A rule in role_guard.py, every role, the operator too (the reviewer's "all roles in all projects"): a command that
   writes, moves, links over or removes a path in a hand-over folder is refused when the path is now a file or a
   folder - `ln -sf`/`-sfn` onto it, `cp`/`mv`/`rsync` onto it, `>`/`>>`/`tee` into it, `rm`/`unlink`/`mv` of it, a
   file tool's Write or Edit of it. A new name, a link's re-pointing or removal, and every read pass.
2. Its folders in the config: `guard.handover`, OPTIONAL, a list of paths (`~/Downloads` in each project's config);
   absent, no rule. setup_project.py writes it.
3. The guard-measure steps: the forms probed on placeholder paths first; a test per form, each rule red with it taken
   out; rule 45 on both projects' records, every newly refused command read.

## Not in this piece

- "Run what was downloaded": the guard cannot see it reliably (the briefs' rule stays the briefs').
- Other shared folders (~/Desktop, iCloud): none on the record asked.

## Files

- mishmeret/role_guard.py, mishmeret/config.py, mishmeret/setup_project.py, .claude/mishmeret.json
- tests/test_guard.py, tests/test_config.py, .claude/skills/guard-measure/rules.py
- README.md; notes/PLAN-DOWNLOADS.md, notes/LOG.md
