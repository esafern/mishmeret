# The job slots, built: READY TO LAND

mishmeret-verifier, 2026-12-25. Branch builder-slots at b0376c62947194926c2403f4f961820d3166fb14 (#2753), from main 86f55f23;
the plan's review is job-slots-2026-12-25.md, the design's conditions 1-11 job-slots-2026-12-14.md.

**Verdict: READY TO LAND.** One LOW and notes; none holds it.

**Since, at f89591cebe70967a619b5af99d7c27657b9cc827 (#2757): READY TO LAND.** LOW 1 is mended in the drill's skill, and the
plan has the whole record's rule 45; no code and no test changed. A second verdict was needed, though #2754 said that it
was not: land.py counts a file under `.claude/` as more than a document. Run at that head: the six
test files that read the skills, the manifest, the README and the briefs, 52 passed, none skipped; not the whole gate.

## The plan's parts (R64)

- (1)-(5), slots.py: in the build. `--dir` is gone, for a variable that the suite alone sets; agreed.
- (6), the callers: the drill's skill and the shipped mutations skill in the build. OWED, each by the operator, whom the
  builder asks at the landing: the review skill's line, the briefs' lines, the words for ~/work/CLAUDE.md, the first
  project's suites with its pin's move.
- (8) the guard, (9) the fence: in the build. The shim, by setup_project.py; Mishmeret's own `.claude/slots.py` is OWED with
  its pin's move, and the drill's step 4 calls it: before 2027-01-15.
- MEDIUM 1, MEDIUM 2, LOW 1 and LOW 2 of the plan's review: each taken in.

## Run, on copies at that head

- **The gate**, outside a fence: exit 0, 777 passed. NO TEST WAS SKIPPED.
- **The 32 rows** of notes/job-slots/mutations.json: 32 RED, each by a test of its own rule.
- **The case.** Twelve mixed takes started at once: at most 4 busy, none lost. Two takes of 3 with no wait, twelve times:
  one ran and one had 75, each time. `run` killed -9: the slots held while the command lived, `who` saying that `run` is
  gone, then free. Its group stopped, or Ctrl-C: free at once. A server left behind holds nothing.
- **From inside a fence made by fence.py**, beyond the build's own cases: a hard link in a slot's place, the folder renamed
  or removed, a slot's mode or the folder's, a file moved over a slot, a fifo made: each done outside and refused inside. A
  take inside is counted outside, and the other way. A count raised since the start: gone without, and said.
- **Rule 45, on the whole record**, each command as the role that ran it: 51,994 of this project's and 295,203 of the first
  project's; none newly refused, none newly let through, no fault. The builder's was on a part. The guard reads the scripts
  that a command names, so one without the word "slots" can change too.
- **The guard as the hook**: the forms that the skills give pass; behind `slots.py run --` a push (in `bash -c`, under
  `nohup`, quoted), a merge in the main tree, another role's landing and a piped pytest are refused as they are bare.
- **A placeholder project** made by the build's setup_project.py: the shim runs `who` and `run`, the exit passed on. An older
  pin refuses the key `slots`, as the REFERENCE says.
- **Names** against main: 758 to 777, none gone. The lane check with no words: the drill's two files (Board #80 A), no line of
  THE SUITE. It merges with main.
- **The machine's own folder**, `~/.mishmeret`: absent before the gate and after it, the rows and the probes.
- **tests/test_slots.py under load**, since it times sleeps of 2 and 4 seconds against programs that must start meanwhile:
  four of it at once, twice, beside four other workers: all passed.
- **Net**: slots.py 225 lines; the rest of `mishmeret/` +27 -12. R5: flock as land.py takes it, `file-write-data` as fence.py
  opens land.py's lock, the plain words of cpu_watch.busiest(): the same forms, with no helper there to call.

## LOW 1: a pid that a fenced role can write is one the drill's skill says to stop

A slot's words are open to every fenced role. The drill's step 4 says to "stop the drill by that pid, which `slots.py who`
names". Run: words written from inside a fence into a slot held outside, and `who` then said `ex-verifier, drill.py (pid 1)`.
A fence lets a role signal nothing outside; by these words another role would do it for them. Never fixed, it is seen the
day a role stops a program that was not the drill. What mends it is a line in the skill: stop it once `ps -p <pid>` shows
drill.py. The REFERENCE's section could say, as slots.py's own holder() does, that nothing vouches for these words.

## Notes

- NOTE 1: a role that holds the folder's lock, from inside a fence too, makes each take outside fail after 5 seconds with exit
  2, whatever its `--wait`. It reaches time alone, as holding every slot does.
- NOTE 2: a take inside a take waits for its own. No procedure does it.
- NOTE 3: the review skill's line as the builder words it is right.

Probes in this role's keep, `di/`.
