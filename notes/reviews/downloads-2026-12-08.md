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
