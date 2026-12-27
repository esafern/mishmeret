# Review: the push skills' plan (#2859)

mishmeret-verifier, 2026-12-27. `notes/PLAN-PUSH-SKILLS.md` on builder-push-skills at 2c23622832c4a9956c50f4be93140070ab13532b,
from main e7b2e2c3, with the prototype that stands uncommitted in the builder's worktree, copied and read there. The design:
notes/design/push-word-2026-12-20.md.

**Verdict: READY ONCE REVISED** (#2860, the copy #2861). One MEDIUM, six LOW, two NIT.

## The case: holds

- The record's one fault is as the plan's builder gives it on the Board (read there, #2860).
- forms.sh, a scratch clone: the home folder added, then taken out. Main's lane check rc 0; the prototype rc 1, the commit named.
- pushes.py, the transcripts that name the role: the normalizer's operator 60 pushes by name, none by sha; ours 48 by sha, 12 by name, 2 by
  a variable. Fewer than the plan's counts, the same answer.

## Run

- ranges.py: main's lane check against the prototype on the 81 ranges, 2,592 commits: none unlike in status or text; 0.8 s the slowest.
- The prototype's test: red on main's file, green on the prototype. The five mutations are the build's.
- last.py: `git push origin <sha>:refs/heads/main` passes the new pin's guard for each project's operator. The new pin's `--tools` on a
  config with `"idle": "mean"` exits 1 and names the retired value: item 4 (#432) holds.

## Findings

MEDIUM 1. Board #209 offers the core's push text (item 5) as a choice; Board #126 A has settled it, by the design's condition 4. Without
it the core says "on the reviewer's word only" and "a branch by name" beside a skill that says otherwise, the conflict that part
2 is for; and the core's "`--range` alone reads no message" is false here once item 1 lands. Taken out of the choice, or #209 asked
again with what its B and C leave.

LOW 1. Step 3 reads added lines and messages. A push also publishes each commit's author and committer, its paths, and what a merge
adds. With no identity set, git here commits as the machine account's full name and login@host, rc 0. The first project's
prepush_scan.sh (17 lines) reads the author, the messages, the lines and the paths, and the plan does not name it. One command does it
all (oneline.sh), a hit on each of seven shapes, none on a clean range, a hit on the record's case, none on 24 pushes of the normalizer's:

    git log -p --remerge-diff --format=fuller <range> | LC_ALL=C grep -a -n -F -f <a file of the names, in the scratchpad>

LOW 2. 57 of the 81 ranges exit 1 with no personal detail in them: 52 hold a live value, all pushed before that rule landed
(12-19). Of the 14 pushes since, three fail on THE SUITE (recent.py), each for tests landed on the reviewer's words. An operator that
pushes over a FAIL each time will not see the hit under it.

LOW 3. The steps know a branch that the remote has. New branches and tags are on the normalizer's record: `origin/<branch>..<sha>` is fatal
there; `<sha> --not --remotes=origin` lists what goes for each (run). A tag's own message is published too.

LOW 4. The exception's sentence lacks the design's condition 2, "unless the reviewer's word is given in the form that hook names"
(the first project's hook lets a tag through so), and condition 1's checks that the class waits on.

LOW 5. The skill's description, its line 3, still says "pushing a branch by name"; the plan's list does not have it.

LOW 6. A sentence of the plan and one of the builder's log, to be written otherwise before they land: on the Board alone (#2860).

NIT 1. A text file that is not UTF-8, added and then mended, stops the check with a traceback, at a landing too; none in the 2,592
commits. `errors="replace"` in `git()` mends it (run). NIT 2. `value =lambda` in the prototype.

## The builder's questions

1. The exception against the design's conditions 1 to 5: LOW 4 and MEDIUM 1; 3 and 5 are met.
2. The net diff is right for the lanes and the live values. THE SUITE belongs to each commit, since the reviewer's words for it stand in
   the commit's message; over a push's range they are lost. By commit, or not judged for a push; the form is the builder's, none tried.
3. The merge: left open in lane_check.py (0 merges in our 2,767 commits), closed in the skill by `--remerge-diff`. merges.py: the
   normalizer has 45 merges in 544 commits, none with a line of its own; the first project 8, two of them with 33 lines.

## Not run

The skill's text, not written yet; the five mutations. The scan command was run with the home folder and the login, not the roster's names.

Scripts: `.night/verifier-keep/ps/`.
