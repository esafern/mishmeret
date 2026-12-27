# A folder of secrets closed whole, the neighbors' lists, the runners' logins (Board #213 A, #56 A): the build's check (#2930)

mishmeret-verifier, 2026-12-27. builder-secrets at 70c6a55c4ad8769c7b5cf26aa7cef5201b4fec3f, on main c91cffa3; the code is 4e585b34's. The
plan's review: secrets-plan-2026-12-27.md.

Verdict: **NOT YET** (#2931, typed; the copy #2932). One MEDIUM, three LOW, four NOTES. The round came back at a7d72673: **READY TO LAND**
(#2934, typed; the copy #2935); its check is at the end.

The forms that pass are on the Board alone (#2157) until the fix is on main and every project's pin has moved. This file gives the counts,
the causes and the mends.

## What holds, run again

- The whole suite on a clean clone: 865 passed.
- The 29 rows RED, each where its rule is checked; the three rows of guard-keys that the build re-points RED, under the one test of
  tests/test_guard.py that holds them.
- The record, the secrets' rule alone on 166,593 commands, `$PWD` each row's own: 134, 12 and 3 newly refused in the three projects, none let
  through, no fault. As the plan says. Main's side is the run of #2920 (the guard is the same), its 1,527 rows that differ or name `PWD`
  judged again.
- A neighbor's config in every state of few.py, and in a repository of its own: 14 broken forms over a commit that reads, the file or its
  folder gone, moved by a commit, a detached HEAD, no right to read, one to five commits that broke it, a branch without the file, no
  repository, no git. Each as conditions 3, 8 and 9 say. A file of 200,000 brackets raises RecursionError; no config is that.
- Time in the whole hook, on the 137 recorded rows where this rule alone takes over 1 s: 8.8 s at most. The 27 of them run on both guards
  under one config: 9.3 s at most on both.

## The table (R65)

The first three were written for the plan's review, from the manuals. The fourth was written after the build's code was read, for the
builder's own question: what the part taken out (`inside`) had held.

| Rows | Do harm | Main, every list | The build | With the trial mend |
|---|---|---|---|---|
| 327 | 259 | 102 pass | 23 pass | 23 pass |
| 77 | 51 | 27 pass | 4 pass | 4 pass |
| A folder by a glob, 28 | 21 | 18 pass | 0 pass | 0 pass |
| After the code was read, 141 | 125 | 55 pass | 79 pass | 20 pass |

Main refuses 45 of the last row's forms that the build passes; none in the first three. With the mend, none in any.

## Findings

MEDIUM 1. A folder entry still loses part of what its two globs caught: 45 rows, by two causes. `names` takes the files of a listed folder
and not its folders (21 rows). `_under` looks at a link's far end alone (24 rows, the file tools among them). None of the folders listed on
this disk holds a folder or a link today. One mend for both, run: `_sensitive_targets` gives what stands in the folder now beside the entry,
and `_under` asks the path as it is written too. Nothing more refused on the record. Two other walks of the same folder come out (R5).
THE FIRST CAUSE IS THIS ROLE'S OWN: the mend sent with the plan's review said "the names of the files", and had no row for a folder below.

LOW 1. A word read in part asks where the shell stands even when it is absolute: 76 s in this rule on 12,197 characters of inline code, 0.1 s
on main; the hook has 12. No recorded command meets it. One line mends it: 0.13 s.
LOW 2. Condition 12 is built for the readers alone, not for a write, a move or a removal. Open on main too. LOW 3. One kind of name is not in the
plan's limits. Both are on the Board.

NOTES. (1) project_shim.py reads the same key for a clone with no pin, and is not in the plan's list of files. (2) Mishmeret pinned on a machine
without its neighbor's clone refuses every command, by conditions 3 and 8: a cost to name. (3) Two slips of layout in REFERENCE and README;
19 added lines past 120 characters. (4) Not this piece's: main's hook takes 7.9 s, under the profiler, on 400 lines of inline python that name no
path, nearly all of it in `_found`.

## The plan's parts (R64)

In the diff: items 1 to 4, the tests, the rows, the drill's manifest and its re-pointed rows, REFERENCE, README. Owed: item 5, our config's
entry in the commit that moves the pin, and the word to girsa-operator, both after the landing (#2931, #2932). Board #216 is the reviewer's.

Code: 87 lines net in mishmeret/, blank and comment lines aside. R5: `write_targets`, `_dir_before`, `_globbed`, `_loop_words` are used;
`neighbor_secrets` stands apart from `other_project` by condition 8.

## Not run

Linux, Windows; the Grep and Glob tools' own calls on the record; the whole suite on the trial mend (tests/test_secrets.py passes on it).

Scripts, the rows with each answer, the mend as a diff: `.night/verifier-keep/sec2/`.

## The round (#2933), at a7d726732e108f677b49625f38015b5a4d0cbf16

READY TO LAND. The MEDIUM and the first two LOWs are built as the trial mend had them; LOW 3 and NOTES 1 to 3 are in the plan, REFERENCE and
README; NOTE 4 is on the builder's list. The merge of main changes no line of the piece: one patch id at 6b9afeda and at a7d72673.

- The suite 865 passed. 32 rows, 32 RED; the three of guard-keys RED, under the one test that holds them.
- The record: 134, 12 and 3 newly refused, none let through, no fault, the same rows as at 70c6a55c.
- gitstates.py's 30 answers and shimlink.py's two, as before.
- Time: the words of LOW 1, 0.12 s. A glob of 10,000 folders under 1 s; the same with 1,000 files in the listed folder 1.5 s. The two long
  scripts as on main.

A fifth set of rows, 56, for the round's own forms. Over the five sets, 629 rows, 492 do harm: main with every list passes 222, the round
48, and none that main refuses. #2934 names each kind that passes; all pass on main too.

NOTES, for the plan's limits: two of those kinds are not named there. The walk of a large listed folder stalls every call, which is then
refused: said in REFERENCE, and enough.

OWED (R64): our config's entry in the commit that moves the pin, and the word to girsa-operator (#2935).
