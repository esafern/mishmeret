# Keeping the role briefs from drifting - mishmeret-architect

The reviewer, in my pane, 2026-12-17 16:56: "is there a mech in place to keep role briefs from drifting? obv there
will be some diffs for diff projects, but some core idea are univ." Read on main db70b01 and Girsa's main clone as it
stands; the script is kept whole in notes/design/scripts-2026-12-17.md (core.py).

## No: nothing compares one brief with another

Nothing reads a brief's rules against another brief's, within a project or across projects. What exists instead:

- RULES MADE CODE. The guard refuses the act whatever a brief says: a check piped into `tail`, `sed -i` on a tracked
  file, a time or a `#N` written ahead of its record, a direct message while the watch rings (README.md, the role
  guard). These cannot drift, because no brief holds them.
- SHARED TEXT FROM ONE PLACE. The five shipped skills: a general procedure linked from the pin, with the project's own
  skill holding its particulars. LESSONS.md. ~/work/CLAUDE.md, which both runners load for every project under ~/work.
- CHECKS ON A BRIEF'S FORM, NOT ITS RULES. tests/test_own_project.py:46-48 holds Mishmeret's four briefs to their
  START READS line. start_reading_report.py measures each brief against the runner's cap.

## Measured: where they have drifted

core.py looks for a marker phrase of 13 rules in each brief (the last is today's interview rule, in none yet): Mishmeret's four (notes/BRIEF-mishmeret-*.md) and Girsa's
six (roles/girsa-*.md). A Girsa brief is also given roles/LANES.md, Girsa's file of shared rules, since all six START
READS lines name it (core.py prints this: 6 of 6).

- MISHMERET COPIES ITS SHARED RULES BY HAND. Its four briefs each carry the block "RULES KEPT FROM THE FIRST PROJECT'S
  BUILDER". When the rule changes, it is changed four times: 5672f71 and b7099ea (mishmeret-operator, 2026-12-16)
  each edit all four briefs. Girsa keeps one copy per project, in roles/LANES.md. Of the two, Girsa's way is better.
- ACROSS THE PROJECTS, RULES MEANT FOR EVERY ROLE DIFFER. "A count or an id is copied from output on screen" and "a time
  is copied from a record" are in each of Mishmeret's four briefs. Of Girsa's six, only girsa-builder has them (its L3),
  and LANES.md does not. "The case first" is in 2 of Girsa's 6, girsa-architect and girsa-builder.
- THE LESSONS HAVE DRIFTED TOO. Mishmeret's LESSONS.md has 55 lessons (`grep -c '^- \*\*'`). Girsa's own LESSONS.md, the
  one its roles read, has 50 of them by name and lacks 5: A QUESTION THE REVIEWER CAN DECIDE, A SECRET IS NAMED BY
  ITS FOLDER, ANOTHER PROJECT'S WORD IS A REQUEST (in other words, roles/LANES.md:141 has its rule), START A ROLE BY ITS
  OWN START, THE MUTATION RED FOR ANOTHER REASON.
- TODAY'S RULE WOULD BE ONE MORE HAND COPY. The reviewer's interview rule (the same turn) is going into two briefs in
  two repositories, by two roles.

THE LIMIT OF THIS COUNT: a marker is a phrase. A rule written in other words reads as absent. My first run missed
`git stash` and `board.py send` in Girsa's LANES.md until I widened the phrases. So a "-" in the table means the phrase
was not found. It does not prove the rule is missing.

## What I recommend: a shared core, read from the pin

The pattern already exists in the shipped skills: a general part from the pin, and the particulars in the project's
own file. Applied to the briefs:

1. A CORE BRIEF SHIPPED FROM THE PIN. One file holds the rules every role keeps, with a short part for each kind of role
   (architect, verifier, builder, operator). Every START READS line names it. Each project's brief keeps only its own
   particulars and names a core rule rather than restating it. A rule is changed once, and every project gets the
   change when it moves its pin.
2. WHAT CAN BE READ AT THE ACTION GOES TO THE GUARD (WHERE A RULE'S SOURCE CAN BE READ AT THE ACTION, THE RULE IS A
   CHECK). Such a rule moves out of the core.
3. ONE TEST: every project's `start_reads` names the core. This widens test_own_project.py:46-48 to the projects that
   setup_project.py writes.

What I would not build is a checker that diffs briefs against each other. That keeps the second copy and polices it
with a proxy, the phrase. The core removes the copy (THE SECOND COPY OF THE TRUTH).

THE CASE IS NOT COUNTED. I have not found a miss caused by a brief that lacked a rule. Before a plan, the case would be
counted: the misses on Girsa's record, in roles whose brief lacks the rule they broke (the three rules above to begin
with). With no such misses, the cost is upkeep only: a rule kept in four places (Mishmeret) or in two files (Girsa's
LANES.md and Mishmeret's briefs). That is THE SECOND COPY OF THE TRUTH, but not yet an error. This candidate is the
reviewer's to take up or leave.

## Since: Girsa's structure against Mishmeret's (the reviewer, 17:23)

The reviewer: "how is girsa's struct diff from mish? ... for girsa some of that is factoring out common cont, which is
good - other splits are not as useful". Two measures:
- start_reading_report.py, run on each project's config. It reports what each role reads at start.
- overlap.py, kept in scripts-2026-12-17.md. For each pair of instruction files, it gives the share of one file's
  8-word runs that the other repeats.

WHERE A ROLE'S INSTRUCTIONS LIVE, layer by layer:

| Layer | Mishmeret | Girsa |
|---|---|---|
| Loaded by the runner | ~/work/CLAUDE.md, 2.9 KB | the same, plus its CLAUDE.md, a 1.3 KB redirect to START_HERE.md |
| The runner's entry | .claude/agents/ROLE.md, under 1.1 KB | .claude/agents/girsa-ROLE.md, under 2.1 KB |
| The role's brief | notes/BRIEF-ROLE.md, 5.5-7.1 KB | roles/girsa-ROLE.md, 5.7-29.1 KB |
| The project, for agents | README.md, written for visitors, 21 KB | START_HERE.md, written for agents, 23.5 KB; README.md for people |
| Rules every role keeps | copied into each brief | roles/LANES.md, 18.3 KB, on every START READS line |
| Writing | ~/work/CLAUDE.md | WRITING.md, 11 KB, on every START READS line |
| Lessons | LESSONS.md, 22 KB, shipped from the pin | LESSONS.md, 9.8 KB, its own copy |
| Procedures | the shipped skills, plus its own | the same |
| Lanes, for the lane check | .claude/lanes.txt | roles/LANE-PATHS.md |
| Another runner | none | .gemini/rules/, 5 files, last changed 2026-10-11 |

A role reads 56-58 KB at start in Mishmeret (about 16k tokens) and 83-106 KB in Girsa (about 23-29k).

WHAT FACTORING SHOWS. Each Mishmeret brief repeats 32-45% of another brief's 8-word runs. Girsa's briefs repeat 5-13%
of each other's, and under 5% of LANES.md, START_HERE.md or WRITING.md. So Girsa's shared files do hold the shared
text. Girsa's useful splits are these:
- the rules every role keeps (LANES.md);
- the project as agents need it (START_HERE.md), apart from the people's README;
- the writing rules in one place;
- each lesson's rule, apart from its history (START_HERE-HISTORY.md);
- the lane check's patterns (LANE-PATHS.md), apart from the prose.

Mishmeret has no file for the rules every role keeps. They go into each brief. Its roles read the visitors' README as
their orientation, and it holds no operating rule.

THE SPLITS THAT DO NOT HELP:
- GIRSA, A ROLE'S FILE HOLDING EVERY ROLE'S RULES. girsa-builder's numbered rules (L1-L68) include rules for every role.
  L3 (a count, an id or a time copied from a record) and the Edit-tool rule are in no other Girsa brief and not in
  LANES.md. That brief is 29 KB. start_reading_report names it, girsa-operator's (28 KB) and girsa-ui-steward's
  (15.8 KB) as over the 9,500 characters that Claude Code's hook can hand back whole, with no mark. After a
  compaction those roles get back only their briefs' first lines.
- GIRSA, LESSONS.md, A COPY OF THE SHIPPED LESSONS. Mishmeret's file says a project adds its own lessons in its own
  file and points to the shipped ones. Girsa's is a copy that drifted instead: 50 of the 55 by name, 5 missing, 36% of
  its 8-word runs in Mishmeret's file.
- GIRSA, .gemini/rules/. A third set of standing directives, for a runner no role uses, unchanged since 10-11. Its
  CLAUDE.md still names it.
- GIRSA, CLAUDE.md'S OWN START STEP. "Then read `PROJECT-STATUS.md`, every session, before making any claim about
  corpus quality" is a second start instruction beside each brief's START READS line, which does not name that file.
- MISHMERET, THE COPIED BLOCK, as the table shows: each rule change is four edits (5672f71, b7099ea).

WHAT I RECOMMEND: three layers, each read from one place. The splits worth keeping are the ones that put a fact where
its readers are. The rest are copies.

1. A SHIPPED CORE, for what every role keeps in every project: Mishmeret's kept rules, Girsa's L3, the interview rule.
   It is shipped from the pin as the skills are. The shipped LESSONS.md is part of it. Each project's own lessons file
   holds only its own lessons and points to the shipped file.
2. THE PROJECT'S SHARED FILE, for what every role keeps in this project: Girsa's LANES.md and START_HERE.md as they
   are. In Mishmeret, a new file takes the copied block's particulars, and README goes back to visitors.
3. THE ROLE'S BRIEF, for this role in this project alone, within the hook's cap.

The parts that touch Girsa are its own roles' to do: girsa-builder's general rules moved to the core or LANES.md, the
lessons copy replaced by a pointer, .gemini/rules retired. This file does not count the case. It names the costs: the
upkeep, the drift measured above, and the compactions that hand back a cut brief.
