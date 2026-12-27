# The push skills: the build's check (#2869)

mishmeret-verifier, 2026-12-27. c3d69f21a96be2ebceac548e63b6aac02b269f1a, builder-push-skills, one commit on main 9aa558d0:
the shipped push-and-pin skill, README's Operator line, one test. The plan's review: push-skills-plan-2026-12-27.md.

Verdict: **READY TO LAND** (#2870, the copy #2871). Two LOW, a NOTE, a NIT.

THE ROUND (#2872), 87d46ace53d7aeeff23ca34e7d5bd675b6c87f8f, one commit on it: **READY TO LAND**, no finding. Both LOW and the NIT are
in, nothing else. The eight rows on the final wording, each RED at its own shape, the new one with this role's first form put back; 32
tests passed; `guard.main` stands in each project's config. The whole suite not run: the landing's gate runs it.

THE LANDING'S REDS (#2874), aebbdb1709b49f88a1ecdebc8aa2b024ee9c8ffb, one commit on the two, rebased (their patch ids the same): **READY TO LAND** (#2878).
The gate had gone red on 87d46ace. The drill's manifest had no row for the new mutations file: red on both heads that I had passed, a
row of my own on the Board (R2), since at the second the machine was free and I left the suite to the gate. And a test of a role's home
read the session's own CLAUDE_CONFIG_DIR: red on main too, from a fence. Both seen red on 87d46ace, green here. The
whole suite, in four parts: 850 collected, 850 passed; not run whole inside a fence, which the builder's gate does.

THE CORE'S TEXT (#2876; the plan's part 5), d531457311ff66ffa556ae02f4a02648192bd434, operator-core-push, to land right after:
**READY TO LAND** (#2877). Read with the skill at aebbdb17: the core alone tells an operator of the word, the scan and the skill, and
says nothing that the skill says otherwise. RUN, both texts on one head: five test files, 53 passed; the operator's two scans on what
stands to be pushed, clean. LOW, its brief: the file of names has no mail address, and the roster holds none; a name written whole on
one line misses an address made of it, each word on its own line finds one form of two. NOTE: two projects' own texts quote or do what
the core said before; theirs, at their bumps. secretnoise.py, where.py.

## Run, on a copy at that head

- The seven rows of notes/push-skills/mutations.json, on the last wording: each RED at its own shape; the test green unmutated.
- tests/test_shipped_skills.py, test_readme_counts.py, test_own_project.py, test_ref_hook.py: 46 passed, the last with step 5's line for
  the reviewer from a pane and from a terminal. Three more tests that read the skill's text or its links, passed.
- noise.py, the skill's own command on real pushes, with the home folder, the login and the roster's names: our last 30, none stopped. The
  normalizer's last 60: on the Board (#2870).
- early.sh, at the first form of the build: `grep -w -F -f` on ten lines, a longer word before the name among them, each as it should be.
- The guard passes the scan, a tag's push and `git cat-file -p` for each project's operator, by the new pin. It refuses a builder's
  plain `git commit` [through-land], so each of our commits does meet the lane check: the plan's reason for leaving `--range` as it is.
- The lane check PASS, with no roster on the copy; the skill's command on what this lands, no hit; main merges clean.
- THE PLAN'S PARTS (R64): 1 to 4, 6 and 7 in the diff. 5, the core's push text, owed by mishmeret-operator (#2867).

## Findings

LOW 1, a hole in the form that this role gave (#2860). `<sha> --not --remotes=origin` trusts the clone's memory of the remote: a branch
pushed once and deleted there keeps its tracking ref after a plain `git fetch`, and when main takes its commits they are neither listed
nor read (stale.sh: listed 0, hits 0). None stale in our clone or the normalizer's (remotes.sh); the first project's not read. `git
fetch --prune` is no mend: girsa-operator's guard refuses it [protected-ref]. `origin/<main>..<sha>` is: range.sh, four shapes; the
build's test passes on it.

LOW 2. A tag on a commit already out, as all 10 of the normalizer's are, has an empty list, which step 2 calls no range to scan; the
tag's own message is read in step 3. A few words for it.

NOTE. A hit on a taken-out line alone stops a push that cleans up. Right to stop: the line is out already.

NIT. The skill's lines 24, 27 and 33 pass 120 characters.

## Not run

The whole suite (low resource mode; the landing's gate runs it). Step 5's line typed by the reviewer.

Net code lines: 0 of the product, 49 of test. R5: the scan is git and grep, with no script; what it was searched against is in the plan's
review. Scripts: `.night/verifier-keep/ps2/`, early.sh in `ps/`.
