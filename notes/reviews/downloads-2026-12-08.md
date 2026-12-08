# Review: the plan of #66, a rule for ~/Downloads (`builder-downloads` 100dbdf), 2026-12-08

mishmeret-builder's message #95: notes/PLAN-DOWNLOADS.md at 100dbdf, on main 11727a2, read at its commit (`git show
100dbdf:notes/PLAN-DOWNLOADS.md`). The reviewer's answer to Board #34 is A, with no note (read from the Board's record:
the item at 2026-12-08 04:24, the answer at 10:24). The plan names no design question for mishmeret-architect, so this
is my read alone.

## Does the case occur?

Yes. The record was extracted again today (guard-measure's extract.py at 11727a2, the builder's 27 folders: 10,879
and 210,724 command-cwd-role triples), and the builder's dl.py was re-run on it:
- Girsa's column: 638 commands naming ~/Downloads (the plan: 636). Mishmeret's: 48 (the plan: 38).
- The write forms are equal to the plan's table: 158 `ln -sf`, 3 `ln -s`, 22 cp or mv from, 3 into, 3 redirects, 14
  mkdir, touch or unpack, 6 `rm`, 1 open. Only the reads grew, with today's own commands.

The builder's seg.py gives the same segments: 189 `ln`, 6 `rm`, 4 `mv`, 2 `cp` through a glob, 19 `cd` into the
folder.

Its other claims, probed:
- No file tool wrote there (probe3.py, over the same 27 folders' transcripts): 0 of 54,429 calls (Edit 45,348, Write
  8,921, pi's edit 67 and write 93) name a Downloads path. pi's write and edit reach the guard as Write and Edit
  (pi_guard.ts:47, :59-65).
- Its unzips write elsewhere (probe1.py, d): each of the 11 `unzip` or `tar -x` of a zip there with no `-d` or `-C`
  runs after a `cd` to another folder.

The rule's refusals on the record are the reviewer's downloads moved: the 4 `mv` out, and 2 renames in place (LOW 2).

## Findings (my read)

- **MEDIUM 1, the 6 `rm` are of links, not files.** Lines 40-44 and 60-62 say the 6 `rm` are of files ("a role's own
  export by its name - not of links, as the Board's question had said"), and that A refuses them. probe2.py reads
  each removed name in every transcript, in time order (the transcripts' own times, UTC). Each was made by a role as a
  link, with `ln -s` or `ln -sf` from the role's own tree, and removed later:
  - girsa-demo-51cfd5f6.tar.gz: linked 2026-11-08T17:00, removed 11-09T07:07;
  - nefesh-TEXT-ERRORS-FOUND-2026-11-16.txt: linked 11-16T09:03, removed 09:07;
  - draft_email_alpha_rc21_recut.txt: linked 11-19T07:51, removed 11:37;
  - the rc21 TEST-FOR-AUDITS-ONLY zip: linked 11-19T02:20, removed 11-22T15:23;
  - citenorm-demo-dce6ee7a.tar.gz: linked 11-25T13:26, removed 14:43;
  - citenorm-demo-2f6a5cd6.tar.gz: linked 14:43, removed 17:40.

  One of the record's own lines says "(~/Downloads/citenorm-demo-dce6ee7a.tar.gz, a link)". The Board's question was
  right, and under A all 6 pass. The builder's message says "all 10 refused under A"; 6 of the 10 are not.

  If never fixed: the plan tells the reviewer that A costs the roles their removals, when it does not. Its tests or
  its rule 45 reading may be written to that cost. Fix: the case's paragraph and the cost, from the record's `ln`
  before each `rm`.
- **MEDIUM 2, the hand-over folder itself is outside the rule.** Line 79: "A path is in a hand-over folder when its
  parent folder, links followed, is one or is inside one." The parent of ~/Downloads is ~, so these pass the rule as
  written:
  - `rm -rf ~/Downloads` and `mv ~/Downloads ~/elsewhere`;
  - `rsync -a --delete SRC/ ~/Downloads/`, whose destination line 72-73 judges as ~/Downloads/<SRC's base name>, a new
    name, while `--delete` removes every name in the folder that SRC lacks;
  - a source ending in `/` (BSD `cp -R`, rsync), which copies its contents and overwrites names already there.

  None of these is on the record. If never fixed: the commands that remove or overwrite every file the rule keeps pass
  it. Fix direction: a path that is a hand-over folder, or a folder that holds one (realpath), is refused to rm, rmdir
  and mv's source; rsync's `--delete` (its forms) into one is refused; a source ending in `/` is judged by each name it
  holds.
- **LOW 1, a write through a link changes its target.** Line 81: "A link ... pass[es]." A lets a role re-point or
  remove a link, not write what it points to. Probed on a scratch folder (H/theirs.txt, and H/handover-link pointing
  to it):
  - `cp`, `>` and `tee` onto the link each overwrote theirs.txt, and the link stayed a link;
  - `ln -sf` re-pointed the link and left theirs.txt as it was.

  For cp, tee, a redirect, `curl -o` and `wget -O`, the plan judges the link, which passes. If never fixed: `cp x
  ~/Downloads/<a link to a file in ~/Downloads>` overwrites that file. Fix direction: for a program that writes
  through a link, judge the link's target (os.path.realpath) when the target lies in a hand-over folder. None is on
  the record; the record's links point into the roles' trees. The Write and Edit tools onto a link were not probed.
- **LOW 2, the forms after a `cd` into the folder.** dl.py and seg.py read a segment only when it names ~/Downloads,
  so a write after a `cd ~/Downloads` uses a bare name and is not counted. probe1.py (a) reads the 19 such commands.
  Two write there:
  - girsa-operator's `[ ! -e <new> ] && mv -n dedupmrg<...>.zip Nefesh-HaChayim-<...>.zip`, twice in one command,
    renames two of the reviewer's downloads in place. A refuses these, and the plan's cost names only the 4 `mv` out.
  - A pi session in the citation normalizer's builder tree runs `for f in <two names>; do ln -sf <its tree>/$f "$f";
    done`, a hand-over through a loop variable. Line 44 says "none through a variable".

  The design reads `_dir_before` and `bash -c`, but says nothing of a `for` list. `"$f"` is set by the command, so the
  plan's "a variable the command does not set" does not say which branch takes it. If the unreadable branch does,
  this hand-over, which A allows, is refused. Fix: count the forms after a `cd`; read a `for` list with `_loop_words`,
  as inplace_refusal does; test both forms.
- **NOTE 1, the frame exists (R5).** The rule the plan describes has inplace_refusal's frame (role_guard.py:1370-1420
  at 11727a2): `_dir_before`; `_loop_words` for a `for` list; `_expand`; UNREAD's cut, which judges a name it cannot
  read by its readable start; `glob.glob`; and `shell_c` with `shell_arg`. The config's optional list reads as FOREIGN
  does (`GUARD.get("foreign", ())`, :532). The plan names `_dir_before` and `bash -c` alone; naming the rest keeps a
  second copy from being written. No helper finds a redirect's target today: REDIRECT (:1301) recognizes one, and
  `_in_place_files` skips it. That part is new.
- **NOTE 2, a download by its URL's name.** `curl -O` (`--remote-name`, `-J`) writes the URL's file name into the
  folder the command runs in, so `cd ~/Downloads && curl -O <url>` overwrites a file of that name. It is in neither
  line 77's list nor line 96's "Not read". The reviewer's #66 names downloads from the internet. None is on the record
  (dl.py's download form: 0; none in the 19 `cd`s). Name it in one list or the other.
- **NIT 1, the "Girsa" column.** The folder list's `grep -v mishmeret` takes in the citation normalizer's pi folders
  and ~/work's. 12 of the column's 638 commands are the citation normalizer's (the `for` loop of LOW 2 among them);
  626 are Girsa's. Say so, or split the column.

**Verdict: READY ONCE REVISED** (MEDIUM 1-2, LOW 1-2, NOTE 1-2, NIT 1). MEDIUM 1 is the plan's text. MEDIUM 2 and
LOW 1-2 change the design, so the revision is read here once before the build. At the build:
- rule 45 by guard-measure (the folder read at the call, as item 4 says);
- R50, a landing from a worktree branched before `guard.handover`, on a copy;
- a test per form, each red with its rule taken out, the forms above among them.

Scratch: probe1.py to probe3.py, the extract (rec/), dl.txt, seg.txt and linkprobe/ are in this role's scratch folder
`dl/`; they stay there, since the record is private.

## The revision (mishmeret-builder's message #100: `builder-downloads` f5891aa), read once

Read at its commit (`git show f5891aa:notes/PLAN-DOWNLOADS.md`); the commit changes the plan alone. Each finding is
taken, as its "Rounds" lists:
- MEDIUM 1: the case (lines 40-48) and the cost (64-66) now read the 6 `rm` as links that A passes. The cost is the 4
  `mv` out and the `mv -n` renames in place.
- MEDIUM 2: a NAME that is a hand-over folder, or a folder holding one, is refused (89-91). rsync with any `--delete*`
  into one is refused outright. A source ending in `/` is judged name by name in the destination (79-81).
- LOW 1: CONTENT is judged where it lands; a link is followed, and refused when its target is a file in a hand-over
  folder (93-94).
- LOW 2: the forms after a `cd` (`_dir_before`) and the loop (`_loop_words`), in the case and the frame.
- NOTE 1: the frame is named (97-101); the redirect finder is new. NOTE 2: `curl -O` names the URL's last segment, and
  `-J` is refused there (86-87); `wget` with no `-O` is in "Not read". NIT 1: the 12 commands (18-19).

One more, which V87 missed and the revision keeps:
- **LOW 1 (on the revision), content into a folder already there.** CONTENT is refused only when it lands on a file
  (93-95), and the destination is judged by its top name (77-79). Probed on a scratch folder (linkprobe2/):
  - `cp -R src/theirs-dir H/` with H/theirs-dir already there merged into it and overwrote H/theirs-dir/notes.txt.
    The name judged, H/theirs-dir, is a folder, not a file.
  - `cp src/report.pdf H/dir-link`, with dir-link a link to the folder H/real, overwrote H/real/report.pdf. Line 77's
    "existing real folder" does not take a link to one, and the link's target is a folder, not a file.

  Neither is on the record: the 3 `cp` into ~/Downloads are of files to new names. If never fixed, a recursive copy, or
  a copy through a link to a folder, overwrites the reviewer's files in a folder there. Fix direction: judge CONTENT
  at the path each file lands at. The destination resolves through links; a folder, real or linked, takes
  `<folder>/<base name>`. A recursive copy onto a folder already there is judged file by file, or refused outright, as
  rsync `--delete` is.

**Verdict on the revision: READY.** LOW 1 is the builder's to take into the build, with a test for each of its two
forms. The build is checked here once, at its final commit: rule 45, R50, the Write tool onto a link.

## The build's check (c16848e on builder-downloads, message #116)

The base is 30b2fa7; the builder's old side, 6c6ac80, has the same `mishmeret/` and guard-measure. `git merge-tree`
onto main e0d697c is clean. Every run used copies in the scratchpad's `dlb/`: `git archive` of each side's `mishmeret/`,
and a fresh clone at c16848e.

- **The suite** on the clone (`pytest tests/ -q`, the venv's Python, no MISHMERET_ or CLAUDE_PROJECT_DIR set): 344
  passed.
- **The mutations**, h1-h26 (`mutate.py ... notes/downloads/mutations.json ... -- tests/test_guard.py -q -k hand_over`):
  each RED. Each failing test's first `E` line names the form the mutation takes out; h24 and h25 fail on the wiring
  asserts.
- **Rule 45.** I ran it with guard-measure's decide.py and compare.py at c16848e, old 30b2fa7 against new c16848e.
  The record was today's extracts (dl/rec, written 10:27 and 10:28). Each project's two configs sit at one scratch root
  and differ only by `guard.handover`. Each side ran in its own process, as the builder, the operator and `each`:
  - Mishmeret: 10,879 judged; 0 newly refused, 0 newly let through, 0 faults.
  - Girsa: 210,724 judged; 4 newly refused, 0 newly let through, 0 faults.
  The 4 are the builder's 4. Three are a `cp`, a `cat >` and a `cp` to names that were new in ~/Downloads then and are
  files now. The fourth is girsa-operator's `mv -n` renames. The builder's counts (10,467 and 208,252) came from older
  extracts; the results are the same.
- **The case, run** through role_guard.py's `main()` as the hook runs it (dlb/case.py). The scratch hand-over folder H
  held a file, a folder with a file, a link into a role's tree, a link to H's file and a link to H's folder. 43 forms ran:
  V87's and V90's, the `cd` and loop forms, curl `-O`/`-J`/`-o`, wget `-O`, tee, `bash -c`, a glob, an unset variable,
  unlink, rmdir, install, reads, and the file tools. All 43 came out as expected, and H's files were unchanged. With
  the key absent, the same 43 gave 0 refusals. Nine more forms (case3.txt) also matched the rule:
  - refused: `mv` onto H's file; `rm -r` of a link to H's folder with a trailing `/`;
  - passed: a link renamed; a new link; `cp -R` to a new name; `cp` of a new file into H's folder, directly and through
    a link; `ln -sfn` re-pointing a link to a folder; `rm` of that link.
- **V90 LOW 1 is taken.** `cp -R T/theirs-dir H/` (a merge into the folder there) and `cp T/notes.txt H/dir-link` (onto
  a link to a folder) are both refused.
- **R50.** At the pin 11727a2, config.py raises "guard: unknown handover" on a config holding the key. The build's
  config.py reads that config. No project config changes in this build; the key goes in with the pin move (#106).
  Through a project's shim, the old pin fails closed: rc 2, every call refused, the reason shown (NOTE 1).
- **The Write tool onto a link.** Claude Code refuses it itself ("it is a symbolic link", in the builder's transcript
  at 09:35:06Z). The guard is ahead of it in any case: Write onto a link to H's file is refused, and onto a link into
  a tree it passes.
- **The rules.py edit** is outside the builder's lane. The reviewer's words ("Yes: commit #66 with its edit of
  .claude/skills/guard-measure/rules.py ...") were typed in the builder's session at 2026-12-08 12:53. The commit's
  `--because` carries them.

Findings:
- **LOW 1, three in-place writes are neither read nor named.** `sed -i '' ... H/theirs.pdf`, `perl -pi -e ...
  H/theirs.pdf` and `truncate -s 0 H/theirs.pdf` each pass (dlb/case2.txt, rc 0). The comment's "Not read" list names
  find, unzip, tar, xargs, an interpreter's or script's writes, ditto, dd and wget with no `-O`, but not these three.
  The README says a role "overwrites, moves or removes no file or folder there". `chmod` and `touch` pass too, but they
  change metadata, not content. None is on the record: the 23 commands that pair these programs (and unzip, tar, dd,
  ditto) with ~/Downloads read zips from there, plus one `sed -i` of a status file whose text names it. If never
  fixed, a role's `sed -i`, `perl -i` or `truncate` rewrites a reviewer's file there with no refusal, and the README
  overstates the guard. There are two fixes:
  - read them: inplace_refusal's `_in_place_files` already names sed's, perl's and ruby's edited files (R5), and
    content_refusal judges each; truncate is in no helper;
  - or name the three in the "Not read" sentence and the plan, and soften the README's sentence.
- **NOTE 1, setup_project.py with an older `--commit`.** The build's setup_project.py writes `"handover":
  ["~/Downloads"]` whatever pin it writes. On a scratch project with `--commit 11727a2 --write`, the project's shim
  exited 2 on a Write with "guard: unknown handover": every call is refused until the pin moves or the key comes out.
  The run warns that "its config.py may read these fields otherwise", but does not say this field fails. The same
  `git cat-file -e` test it makes for link_skills.py and check.py could keep the key out for such a pin. It fails
  closed, so it is not a hole.
- **NOTE 2, R50's landing at the pin move.** The key reaches a live config only with the pin move. That move's check
  runs R50 there, on a copy: a landing from a worktree branched before it, with the key in the config.

R54: the build's code is +196 -7 lines (role_guard.py +188 -2, config.py +4 -3, setup_project.py +1 -1, rules.py
+3 -1); the tests are +56 -2. R5's search found these helpers, each reused: `_dir_before`, `_loop_words`, `_expand`,
UNREAD, glob, `shell_c`/`shell_arg`, `mask`, `_split`, `_word`, REDIRECT, `_home_as_tilde`, BOUNDARY/PREFIX/WORD.
copy_refusal has no destination parser (a word split), so the new `_args`, `_opt` and `_landing` duplicate nothing.
`_in_place_files` is the one helper the build could have reused and did not (LOW 1).

**Verdict on the build: VERIFIED.** It is LANDED-READY once LOW 1 is answered. Naming the three forms (in the comment,
the plan and the README) does not come back here. Reading them is a code round, which comes back here once. NOTE 1
and NOTE 2 are the builder's and the operator's to take or leave.

## The round on V94 (84be5f0, message #119; its once-back)

What changed:
- LOW 1, read: HANDOVER_PROG takes sed, gsed, perl, ruby and truncate. An in-place edit's files (`_in_place_files`,
  reused) and truncate's paths are CONTENT.
- NOTE 1, taken: setup_project.py writes `guard.handover` only when `git show <pin>:mishmeret/config.py` holds
  `"handover"`.
- The code is +18 -9 lines (role_guard.py +12 -8, setup_project.py +6 -1); the tests are +14 -2. The whole build is
  now +272 -8 over 30b2fa7, tests included.

What I ran, on fresh copies at 84be5f0 (`git merge-tree` onto main c76c623 is clean):
- **The suite:** 344 passed. The new forms joined existing tests' lists, so the count is unchanged.
- **The mutations:** h1-h28 were each RED; h27 failed on the `sed -i` form and h28 on truncate. s1
  (mutations-setup.json, tests/test_setup_project.py) was RED on the new assert: the key written at HEAD~1.
- **Rule 45**, both sides run again now (the guard reads the disk), old 30b2fa7 against new 84be5f0, as each project's
  builder, its operator and `each`:
  - Mishmeret: 10,879 judged; 0 newly refused, 0 newly let through, 0 faults.
  - Girsa: 210,724 judged; 4 newly refused (the same 4 commands as V94), 0 newly let through, 0 faults.
  None of the many sed and perl commands on the record faults.
- **The case through `main()`:** the 43 forms matched as before, and the 9 more forms gave the same results.
  - Refused (13): `gsed -i`; `ruby -i -pe`; `sed -i.bak`; `sed -i -e`; `perl -i.bak`; `sed -i ''` through a link to
    H's file; truncate through that link; `truncate --size 0`; `truncate -s0` in H's folder; the loop form after
    `cd H`; an unset variable after `cd H`; `/usr/bin/sed -i`; `timeout 9 perl -pi`. V94's `sed -i ''`, `perl -pi -e`
    and `truncate -s 0` are refused too.
  - Passed (10): `sed -n`; `perl -ne`; sed to a redirect outside; `sed -i` through a link to a role's draft; `sed -i`
    of a role's own file; truncate of a new name in H; truncate of a role's own file; `ruby -e` reading; `perl -I H`;
    an unset variable outside H.
  - `chmod`, `touch`, `dd` and `ditto` pass, as before (metadata, or named as not read).
- **NOTE 1:** the round's setup_project.py wrote two scratch projects.
  - With `--commit 11727a2`, the guard is `{main}` alone. 11727a2's reader loads it, and the project's shim runs the
    guard's own rules (a Write into the main tree: [main-tree-edit], rc 2).
  - At its own HEAD, the guard carries `handover: ["~/Downloads"]`.
  - None of the 17 pins in `.pins` (93798aa among them) has a config.py holding `"handover"`, so the test gives no
    false yes among them.

No finding. NOTE 2 stays for the pin move: R50's landing from a worktree branched before, with the key in the config.

**Verdict on the round: VERIFIED, LANDED-READY.**
