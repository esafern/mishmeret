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
girsa-demo-operator 40, girsa-verifier 34, girsa-ui-steward 8, no role or another 22; 12 of the 636 are the citation
normalizer's, its pi folders - V87 NIT 1). By form, a command counted under each form it holds:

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

The 6 `rm` remove LINKS: each name was made by a role with `ln -s` or `ln -sf` from its own tree and removed later
(V87 MEDIUM 1, mishmeret-verifier's probe2.py, each name read in every transcript in time order: a demo archive, a
text, an email draft, a test zip, two archives; one record line calls its name "a link"). An earlier revision of this
plan read them as files by their names' endings; that was wrong, and the Board's question was right. The 4 `mv` move
the reviewer's downloads (a `.jsonl`, two `.json`, two `.zip` in one) out of ~/Downloads into a project's folder.
After a `cd ~/Downloads` (19 commands; V87 LOW 2), two more write there by bare names: girsa-operator's `mv -n`
renaming two of the reviewer's downloads in place, and a pi session's `for f in <two names>; do ln -sf <tree>/$f "$f";
done`, a hand-over through a loop variable. Every other name the writes give is plain (`~/Downloads/<name>` or its
full path); 2 `cp` from it through a glob.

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

The reviewer's answer (Board #34, 2026-12-08): "A - A link may be re-pointed or removed by any role". Its cost on the
record: the 4 `mv` of the reviewer's downloads out and the `mv -n` renaming two in place are refused - a role copies a
download out (`cp`, the file stays) and renames none. The 158 `ln -sf`, the loop's `ln -sf` and the 6 `rm` pass.

## What changes (A)

THE HOLE ON MAIN: no rule names ~/Downloads or a hand-over folder (`grep -n Downloads mishmeret/role_guard.py`: none),
so every form below passes today; no probe is needed to show it.

1. `handover_refusal(command, cwd, folders=HANDOVER)` in role_guard.py, a Bash rule for every role, the operator too
   (the reviewer's "all roles in all projects"), tag `[handover]`. Each simple command (BOUNDARY and PREFIX, as the
   copy and in-place rules find theirs) names the paths it would change, each in one of two kinds - a NAME changed
   (made over, moved, removed) or a file's CONTENT written:
   - `ln`: the destination, a name - the last path word, or `-t DIR`'s; an existing real folder (without `-n`) makes it
     `<folder>/<each source's base name>`;
   - `cp`, `install`, `rsync`: the destination as `ln`'s, its content; a source ending in `/` (BSD `cp -R`, rsync)
     copies what it holds, so each name in the source is judged in the destination; rsync with any `--delete*` into a
     hand-over folder is refused outright, since it removes names the source lacks (V87 MEDIUM 2);
   - `mv`: the destination as `ln`'s and each source, names;
   - `rm`, `unlink`, `rmdir`: each path word, a name; `tee`: each path word, its content;
   - a redirect anywhere in the command (`>`, `>>`, `>|`, `&>`, `&>>`): its target's content - a finder of its own, the
     guard's REDIRECT (:1301) only recognizes one (V87 NOTE 1);
   - `curl -o`/`--output`, `wget -O`/`--output-document`: the file's content; `curl -O`/`--remote-name`: the URL's last
     segment in the folder it runs in; with `-J` the server names it, a name the guard cannot read (V87 NOTE 2).

   A path is in a hand-over folder when its parent folder, links followed, is one or is inside one. A NAME is refused
   when, not followed (`os.lstat`), it is now a file or a folder, or when it is a hand-over folder or a folder holding
   one (`rm -rf ~/Downloads`, `mv ~/Downloads <elsewhere>` - V87 MEDIUM 2). A link's name passes: re-pointed or
   removed, as A grants; a trailing `/` follows a link, so `rm -r link/` is the folder it points to. CONTENT is judged
   where it lands: a link is followed, and refused when its target, links followed, is a file in a hand-over folder -
   `cp`, `>` and `tee` onto a link write its target (V87 LOW 1, probed); a link to a role's own tree passes. A name not
   there, every read and every other program pass.

   The frame is inplace_refusal's (role_guard.py:1370-1400), named so no second copy is written (V87 NOTE 1): the
   folder before it by `_dir_before` (a `cd ~/Downloads` first, its bare names); a `for` list by `_loop_words` (the
   loop's `ln -sf ... "$f"`); a variable the command sets by `_expand`; a glob by `glob.glob`, each match judged; a
   name it cannot read (UNREAD: a variable the command does not set, a substitution) refused when its readable start is
   in a hand-over folder - none on the record once the loop is read; `bash -c "..."` by `shell_c`/`shell_arg`.
2. The file tools: Write, Edit and NotebookEdit of a path in a hand-over folder that is now a file, or a link whose
   target, links followed, is a file in a hand-over folder, are refused, every role; a new name passes. In check()'s
   file-tool branch, ahead of the pin and main-tree rules. The Write tool onto a link, probed at the build (Claude
   Code, this session, a scratch link to a scratch file): Claude Code refuses it itself ("it is a symbolic link. Write
   to the link's target path instead") - the rule's link case is for another runner (pi).
3. The config: `guard.handover`, OPTIONAL, a list of folders, read as FOREIGN is (`GUARD.get`, :532); absent, no
   rule. setup_project.py writes `["~/Downloads"]` for every new project. Mishmeret's own config gains it WITH ITS PIN
   MOVE, not in this landing (found at the build, R50): config.py refuses a key it does not know, so the pinned
   11727a2 would refuse a config carrying `guard.handover` ("guard: unknown handover", shown on a copy) and every hook
   of every Mishmeret role would fail closed until the pin moved. The operator adds it in the pin-move commit; Girsa's
   config is girsa-operator's, the same at its pin move, named in the notice.
4. rules.py: `handover_refusal` in RULES, after `inplace_refusal`. It reads the folder as it is at the call, so rule 45
   judges the record against today's ~/Downloads on both sides: a name that was a file then and is gone now passes,
   and a name that is a file now was perhaps a link then. The newly refused are read with that said.
5. The guard-measure steps: a test per form on a temporary hand-over folder (a file, a link, a folder in it, a link
   to a file there), V87's forms among them, each rule red with it taken out; rule 45 on both projects' records, every
   newly refused command read; R50, a landing from a worktree branched before `guard.handover`, on a copy.

Not read, said in the rule's comment: `find -delete` and `-exec`, `unzip -o` or `tar -x` into the folder, `xargs`, an
interpreter's or a script's own writes (`python -c`, `shutil`), `ditto`, `dd of=`, `wget` with no `-O` (it makes a
new name, `<name>.1`, beside one there). None of them on the record writes into ~/Downloads (the scratch's seg.py and
V87: the `unzip`s with no `-d` all `cd` elsewhere first).

## As built

THE BUILD'S RUN OF RULE 45 (guard-measure's decide.py and compare.py; old: main 6c6ac80 by `git archive`, new: a copy
of this branch's `mishmeret/`; the extracts of 2026-12-08). Each project's config was copied to one scratch root for
both sides - the old side's without `guard.handover`, the new side's with `["~/Downloads"]` - since the guard takes the
project's root from its config's place and the real config cannot carry the key before the pin moves (3. above); so
the main-tree rules judge both sides alike, not as they do live. Each side as the builder, the operator and `each`:
- Mishmeret, 10,467 judged under each role: 0 newly refused, 0 newly let through, 0 faults.
- Girsa, 208,252 judged under each role: 4 newly refused, 0 newly let through, 0 faults - the same 4 under all three:
  a `cp` of a PDF, a `cat >` of a review and a `cp` of a CSV, each a new name in ~/Downloads then and a file there now
  (run again, each would overwrite it: intended); and girsa-operator's `mv -n` renaming two downloads in place (the
  cost named above). The 4 `mv` out pass today: their files are gone. The 158 `ln -sf` and the 6 `rm` pass.

Mutations (notes/downloads/mutations.json, guard-measure's mutate.py, `tests/test_guard.py -k hand_over`): h1-h26,
each rule taken out, all RED. h6 (rsync --delete) was first GREEN - the case's source also put a name over a file, so
the content rule refused it; a case with new names alone was added. One condition (content landing on the hand-over
folder itself) was deleted: no command reaches it. The suite: 344 passed.

## Rounds

- V87 (mishmeret-verifier, notes/reviews/downloads-2026-12-08.md): READY ONCE REVISED. Taken, each above: MEDIUM 1 (the
  6 `rm` are of links - the case and the cost corrected), MEDIUM 2 (the folder itself, rsync `--delete`, a source
  ending in `/`), LOW 1 (content through a link judged at its target), LOW 2 (the forms after a `cd`; the loop through
  `_loop_words`), NOTE 1 (inplace_refusal's frame named), NOTE 2 (curl `-O`, `-J`), NIT 1 (12 commands the
  normalizer's).
- V90: READY, LOW 1 - content into a folder already there (`cp -R` merging into one, `cp` onto a link to one). Taken
  at the build: CONTENT is judged where each file lands, a destination folder - real or a link to one - taking each
  source's base name, and content landing on a folder already there (a recursive merge) refused.
- V94 (the build check at c16848e): VERIFIED, LANDED-READY once LOW 1 is answered. LOW 1 - `sed -i`, `perl -pi` and
  `truncate -s 0` onto a file there passed - read, a code round back to the verifier once: sed, gsed, perl and ruby's
  in-place files (inplace_refusal's `_in_place_files`) and truncate's files are CONTENT. NOTE 1 taken:
  setup_project.py writes `guard.handover` only where the pin's config.py knows the key (`git show <pin>:
  mishmeret/config.py`), so a project pinned before it does not fail closed. NOTE 2: R50's landing from a worktree
  branched before runs at the pin move that adds the key. The round: h27 (in-place) and h28 (truncate) RED, s1 (the
  setup's pin check, tests/test_setup_project.py) RED; rule 45's new side again under `each` (a fresh copy): Mishmeret
  10,467 judged, 0 changed; Girsa 208,252 judged, the same 4 newly refused, 0 let through, 0 faults. Suite 344.
- V95 (the round at 84be5f0): VERIFIED, LANDED-READY - h1-h28 and s1 RED; rule 45 both sides again on today's
  extracts (Mishmeret 10,879, 0; Girsa 210,724, the same 4); setup_project.py at 11727a2 writes no key. NOTE 2 stays
  for the pin move.

## Not in this piece

- "Run what was downloaded": the guard cannot see it reliably (the briefs' rule stays the briefs').
- Other shared folders (~/Desktop, iCloud): none on the record asked.

## Files

- mishmeret/role_guard.py, mishmeret/config.py, mishmeret/setup_project.py (.claude/mishmeret.json at the pin move)
- tests/test_guard.py, tests/test_config.py, tests/test_setup_project.py, .claude/skills/guard-measure/rules.py
- README.md; notes/PLAN-DOWNLOADS.md, notes/downloads/mutations.json, notes/LOG.md
