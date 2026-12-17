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
