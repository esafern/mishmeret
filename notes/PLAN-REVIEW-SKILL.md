# The shipped review procedure: mishmeret-review

The second part of the piece mishmeret-review. The first project's Board #346, answered A on 2026-11-30 ("Both"):
Mishmeret ships the general review procedure, the first project's `/review` holds its particulars, and only the
verifier runs it. Its first part, the shipped skills reaching every start, landed (6c22d2a; notes/PLAN-SKILLS-REACH.md).
The reviewer's "girsa did the review skill - now you do it" (2026-12-03, relayed by mishmeret-operator as message #24).

## The case

- The first project's verifier runs its `/review` today (`.claude/skills/review/SKILL.md`, its commit ed059eae0, 101
  lines; read 2026-12-03, read-only). Its line 10 says the general procedure waits for this skill: "Until it ships, the
  general rules stay in `roles/girsa-verifier.md` (WHAT IS YOURS, LEARNT); then they move there, Girsa's numbers mapped
  to its own in a table here."
- Those general rules are 60 lines of that role file - 7 WHAT IS YOURS bullets and 53 LEARNT lines (the measure below
  counts them) - plus 3 lines its `/review` holds with general forms (its 89, 90, 92). girsa-verifier's sort (its log,
  the 23:51-00:03 entry of 2026-12-03, "mishmeret-builder's mishmeret-review: my sort, the numbers"): its 19 Girsa-only
  entries moved to its `/review`, the rest general; the shipped skill numbers its own, the first project maps to them;
  91 general, 89, 90 and 92 general forms, 93 and 94 the first project's.
- Mishmeret's own verifier has the short form in its brief (notes/BRIEF-mishmeret-verifier.md, THE PLAN'S REVIEW and
  THE BUILD'S CHECK) and no procedure beyond it.

## Files

- `mishmeret/skills/mishmeret-review/SKILL.md` (new, 63 rules R1-R63).
- `mishmeret/link_skills.py`: `NEEDS` gains `"mishmeret-review": ("landing",)`.
- `tests/test_shipped_skills.py`: the shipped names; a new test, every lesson a shipped skill cites is a name
  `LESSONS.md` has, and none is cited by a number. `tests/test_sessions.py`: the shipped names in two places; the pi
  line's count of `--skill` read from the folder, not written as a number.
- `README.md`: the skills section (five skills; review's part).

## The design

1. WHO RUNS IT (the first project's #346 condition 2: no new required config key). The verifier is the role
   `land.verifier` names. Typed in another role's pane, the skill says to send that role a REQUEST - `board.py send`
   where the project has the Board, then the live message - and stop. So its `NEEDS` is the landing part: a project
   without one names no verifier, and is not handed the skill. A guard-only project (the normalizer) still takes
   push-and-pin alone.
2. A PROJECT THAT SERVES PAGES (condition 3). The two rules about load and visitors' paths (R52, R53) stand in a
   section the skill opens with "a project without one skips this section". No config key: whether a project has a
   server of its own is not one today (`land.server` is the review server's load list, the first project's alone), and
   adding one for two rules is a field nobody else reads.
3. LESSONS BY NAME (condition 4). A lesson is cited in bold capitals, as `LESSONS.md` names it; the new test fails on a
   name `LESSONS.md` lacks and on "Lesson N". The first project's "Lesson 63, THE PROBE CALLS THE SERVED PATH" is not in
   Mishmeret's `LESSONS.md`: R27 says the rule in words instead.
4. NUMBERS. The skill's own ids, R1-R63, never reused; the first project's `/review` maps its numbers to them (its
   table, girsa-verifier's to write; the mapping below is the source). Each first-project line keeps its own R-id, so
   the table is one line to one id.
5. GENERAL FORMS. Each rule is the first project's line without its particulars: its file paths, its books, its page
   and its scripts go (each project's own skill names its own); Mishmeret's names stay where they are Mishmeret's
   (`land.py gate --tree`, `MISHMERET_CONFIG_BY_SHIM`, `role_guard.py`'s main). Changed in substance, said: R33 reads
   "every rule `role_guard.py`'s main runs for that tool, read from main" where the first project listed five
   functions (main runs six for Bash, `inplace_refusal` added since: role_guard.py:2059-2061 at main eeef706); R50's
   older-worktree landing is said as what it does, the first project's script left to its skill; R63 keeps "the
   project's own limit" where the first project's is 400k tokens.

## The mapping (the first project's line -> R-id)

WHAT IS YOURS: the case first R1; once at the final commit R2; a plan's review R3; a plan accepted R4; don't reinvent
R5; the measure read as run R6; escapes counted R7.

LEARNT, by the line's number group: (15, 24, 29, 48, 50) R8; (10, 52, 53, 57, 59, 70, 74) R9; (68) the time R10; (17,
34, 61, 75) R11; (32, 43) R12; (16, 25, 63, 69) R13; (82) R14; (87) R15; (31, 50, 51, 56, 65, 66, 71) R16; (4, 46)
R17; (7) R18; (17, 30) R19; (41) R20; (20, 48, 62) R21; (36) R22; (40) R23; (34) R24; (16, 27) R25; (88) R26; (63) the
served path R27; (55) R28; (44) R29; (53) R30; (28) R31; (47) R32; (79, 80) R33; (18) R34; (2, 11, 35, 38, 45, 67, 72)
R35; (1, 58) R36; (3, 15, 52) R37; (26) R38; (27) R39; (35, 69) R40; (60) R41; (64) R42; (67) a plan's condition R43;
(68) marked rows R44; (70) R45; (71) R46; (72) R47; (85) R48; (83) R49; (23, 24, 43) R50; (14) R51; (91) R55; (13, 40)
R56; (33) R57; (50) R58; (67) the other half R59; (63) a note at the next touch R60; (20) R61; (81) R62; (42) R63.

Its `/review`'s general forms: (89) R52; (92) R53; (90) R54. Its 93 and 94 stay its own.

## The measure (run on the prototype, 2026-12-03)

`coverage.py` (this role's scratchpad, `rv/`): reads the first project's role file and `/review` read-only, and the
prototype's skill; every LEARNT line (by its number group, a repeated group by its order) and every WHAT IS YOURS
bullet maps to exactly one R-id, every R-id of the skill is mapped once. Run: 53 LEARNT lines, 7 bullets, 60 mapped,
3 architect lines; nothing unmapped, nothing mapped twice, 63 R-ids each mapped - rc 0. With one mapping removed
("70"): rc 1, `unmapped: ['70']`, R45 unmapped.

Mutations, each alone on an APFS copy, `tests/test_shipped_skills.py` run, each RED on the test named:
m1 the lesson check returns nothing - the new test (its own wrong cases); m2 "Lesson 60" in the skill - the new test;
m3 an unknown lesson name - the new test; m4 review needs no part - the linking test (a guard-only config takes it);
m5 review out of `NEEDS` - the linking test (the table against the folders); m6 a `land.py` option the script lacks -
the drift test. The suite: 250 passed.

## Its costs

- The skill is 63 rules, 175 lines, read when a check starts, not at a session's start.
- A project without the landing part gets no review skill, even with a verifier role of its own.
- Two sources, until the first project's side lands: its role file keeps the general rules until girsa-verifier moves
  them out and writes its table (its side, at its pin bump); Mishmeret's verifier's brief keeps its short form.
- Not measured: a session reading the skill (it is text; the linking is 6c22d2a's, measured there).

## When it is done

Landed; the first project's pin past it and its `/review`'s table and role file changed by girsa-verifier; Mishmeret's
own pin past it, so mishmeret-verifier's start links it. Whether Mishmeret's verifier's brief points to the skill is
for that brief's owner and the reviewer - asked, not done here.
