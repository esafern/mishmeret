# The shipped review procedure: mishmeret-review

The second part of the piece mishmeret-review. The first project's Board #346, answered A on 2026-11-30 ("Both"):
Mishmeret ships the general review procedure, the first project's `/review` holds its particulars, and only the
verifier runs it. Its first part, the shipped skills reaching every start, landed (6c22d2a; notes/PLAN-SKILLS-REACH.md).
The reviewer's "girsa did the review skill - now you do it" (2026-12-03, relayed by mishmeret-operator as message #24).

## The case

- The first project's verifier runs its `/review` today (`.claude/skills/review/SKILL.md`, its commit ed059eae0, 101
  lines; read 2026-12-03, read-only). Its lines 11-13 say the general procedure waits for this skill: "Until it ships,
  the general rules stay in `roles/girsa-verifier.md` (WHAT IS YOURS, LEARNT); then they move there, Girsa's numbers
  mapped to its own in a table here."
- Those general rules are 60 lines of that role file - 7 WHAT IS YOURS bullets and 53 LEARNT lines (the measure below
  counts them) - plus 3 lines its `/review` holds with general forms (its 89, 90, 92). girsa-verifier's sort (its log,
  the 23:51-00:03 entry of 2026-12-03, "mishmeret-builder's mishmeret-review: my sort, the numbers"): its 19 Girsa-only
  entries moved to its `/review`, the rest general; the shipped skill numbers its own, the first project maps to them.
- #346's AFTER A (the first project's Board, read 2026-12-03): "The citation normalizer gets the general half once its
  starts carry the shipped skills" - a guard-only project, no landing part.
- Mishmeret's own verifier has the short form in its brief (notes/BRIEF-mishmeret-verifier.md, THE PLAN'S REVIEW and
  THE BUILD'S CHECK) and no procedure beyond it.

## Files

- `mishmeret/skills/mishmeret-review/SKILL.md` (new, 63 rules R1-R63).
- `mishmeret/link_skills.py`: `NEEDS` gains `"mishmeret-review": ()`.
- `tests/test_shipped_skills.py`: the shipped names; a guard-only config takes push-and-pin and review; two new tests -
  every lesson a shipped skill cites is a name `LESSONS.md` has, none by a number; and every review rule naming
  `land.py` or a gate is on the skill's line of rules that hold only with `land.py`, which names no other id.
  `tests/test_sessions.py`: the shipped names in two places; the pi line's count of `--skill` read from the folder.
  `tests/test_setup_project.py`: a guard-only project's start links and pi line carry review too.
- `README.md`: the skills section (five skills; review's part).

## The design (mishmeret-architect's notes/design/review-skill-2026-12-03.md, main b3f59dc, folded in)

1. WHO RUNS IT, AND WHERE IT IS LINKED (#346 condition 2: no new required config key). The verifier is the role
   `land.verifier` names, else the role the reviewer asks - #346's own words, "else whoever is asked". Typed in another
   role's pane, the skill sends that role a REQUEST - `board.py send` where the project has the Board, then the live
   message - and stops. Its `NEEDS` is no part, so the normalizer takes it, as #346's AFTER A says. 10 rules name
   `land.py` or its gate (R2, R11, R12, R22, R23, R29, R35, R42, R50, R57); one line above the procedure says that
   where the project does not land through `land.py`, the parts of them naming it or its gate are skipped (a gate
   there is the project's own test run) and the rest of each holds - not the whole rule (mishmeret-verifier's MEDIUM
   1: R2 is 9 sentences, 8 hold anywhere). A test reads that line against every rule: each naming `land.py` or a gate
   listed, each listed naming one. (My first answer, the landing part, is withdrawn: it would have given the
   normalizer no skill, against #346 A.) The architect's list had 10; R11 is added ("its own gate on that commit"),
   R58 (it names neither) taken off.
2. A CHANGE TO A SERVER (#346 condition 3). The two rules about load and visitors' paths (R52, R53) stand in a section
   opened by the change: "a change to a server's code or to what it serves (a route, a handler, a page, a file a request
   reads) - the Board's server too; a change that touches none skips this section". No config key. (My first answer,
   "a project without a server skips it", tested a proxy: Mishmeret names no `land.server`, yet `board_server.py` is a
   threading server whose routes take a visitor's input, in every project with a Board.)
3. LESSONS BY NAME (#346 condition 4). A lesson is cited in bold capitals, as `LESSONS.md` names it; a test fails on a
   name `LESSONS.md` lacks and on "Lesson N". The first project's "Lesson 63, THE PROBE CALLS THE SERVED PATH" is not in
   Mishmeret's `LESSONS.md`: R27 says the rule in words.
4. NUMBERS. The skill's own ids, R1-R63, never reused; the first project's `/review` maps its numbers to them (its
   table, girsa-verifier's to write; the mapping below is the source). Each first-project line keeps its own R-id.
5. GENERAL FORMS. Each rule is the first project's line without its particulars (its paths, its books, its page, its
   scripts - each project's own skill names its own); Mishmeret's names stay where they are Mishmeret's. Changed in
   substance, said: R33 reads every rule `role_guard.py`'s `main()` runs for the tool, "read from its `main()` at the
   pinned commit", where the first project listed five (six run for Bash: role_guard.py:2059-2061 at main eeef706);
   R42's "an Apply" (a run that rewrites the first project's books) is "a run that rewrites the data"; R50's
   older-worktree landing is said as what it does; R63 keeps "the project's own limit" where the first project's is
   400k tokens.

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

Its `/review`'s general forms: (89) R52; (92) R53; (90) R54. Its 94 stays its own (93 was taken out on 2026-12-03).
What the general forms leave out (R2's soak and chains, R6's measure script, R22's live ledger, R35's run on the book,
R42's served row, R58's `known-good`) stays in its `/review` - girsa-verifier's side.

## The reviews of the plan

girsa-verifier's read (Mishmeret's message #28; its record in its worktree,
design-study/step5-verification/mishmeret-review-mapping-2026-12-03/READ.md): the mapping right, line by line; no
line filed general that is its project's. Every change it found, taken: R42 "a run that rewrites the data"; R2 no
longer adds "the builder's mutations re-run" (R35 re-runs a red an owner reports); R3 keeps "a small piece ... gets
one review"; R13 keeps "against the queue that owns it"; R62 keeps (81)'s scope - Mishmeret's pieces are Mishmeret's
verifier's, the project's own pin bump and config change stay its own verifier's; R5 keeps "performs an action
existing code could perform"; R26 keeps "its panes a profile-less shell, the stubs first"; R63 keeps "with nothing
queued, that the session stays open"; R33 "its `main()` at the pinned commit"; the stale 93. Not taken: R23's first
sentence moved under the server section - each first-project line keeps one id, and the sentence binds only where a
measure runs against a server anyway.

mishmeret-architect's answer to #27 (above, Design 1-2): conditions 1-4 and 6 taken; 5 (the reviewer's word if 1 were
refused) not needed.

mishmeret-verifier's review (#29; notes/reviews/review-skill-2026-12-03.md, main 6fd24e3): READY ONCE REVISED, all
taken. MEDIUM 1, the `land.py` line dropped whole rules where only a part needs it: scoped to the parts, R58 off it,
and the test fails a listed rule naming neither (m9, m10). LOW 1, R26's private-server form names
`WEZTERM_UNIX_SOCKET=<a socket of its own>` too (the guard refuses agents.sh without it). NOTE 1, the worktree's five
untracked files: not this piece's, never named in a commit. NIT 1, test_sessions counts `--skill` from the test's
own list, not the folder. NIT 2, the lessons check reads "Lessons 60" too (m11).

## The measure (run on the prototype, 2026-12-03)

`notes/review-skill/coverage.py ROLE_FILE GIRSA_REVIEW SHIPPED_SKILL`: reads the first project's role file and `/review` read-only, and the
prototype's skill; every LEARNT line (by its number group, a repeated group by its order) and every WHAT IS YOURS
bullet maps to exactly one R-id, every R-id of the skill is mapped once. Run after both reviews: 53 LEARNT lines, 7
bullets, 60 mapped, 3 architect lines; nothing unmapped, nothing mapped twice, 63 R-ids each mapped - rc 0. With one
mapping removed ("70"): rc 1, `unmapped: ['70']`, R45 unmapped.

Mutations (`bash notes/review-skill/mutations.sh <a scratch folder> <a Python with pytest>`), each alone on an APFS
copy, `tests/test_shipped_skills.py` run, each RED on the test named: m1 the lesson
check returns nothing - the lessons test (its own wrong cases); m2 "Lesson 60" in the skill - the lessons test; m3 an
unknown lesson name - the lessons test; m4 review needs the landing part - the linking test (a guard-only config no
longer takes it); m5 review out of `NEEDS` - the linking test (the table against the folders); m6 a `land.py` option
the script lacks - the drift test; m7 R11 off the `land.py` line - the line's test, `['11']`; m8 the line's check
returns nothing - the line's test (its own wrong cases); after mishmeret-verifier's review: m9 R58 put on the line -
the line's test, `['58']`; m10 the check no longer reads a listed rule naming neither - the line's test (its own wrong
case, `['2']`); m11 "Lessons 60" in the skill - the lessons test. All eleven RED, re-run by 13:10 on 2026-12-03.

## Its costs

- The skill is 63 rules, 184 lines, read when a check starts, not at a session's start.
- A guard-only project's roles now get two shipped skills; its verifier, where it has one, skips the parts of 10 named
  rules that name `land.py` or its gate.
- Two sources, until the first project's side lands: its role file keeps the general rules until girsa-verifier moves
  them out and writes its table (at its pin bump); Mishmeret's verifier's brief keeps its short form.
- Not measured: a session reading the skill (it is text; the linking is 6c22d2a's, measured there).

## When it is done

Landed; the first project's pin past it and its `/review`'s table and role file changed by girsa-verifier; Mishmeret's
own pin past it, so mishmeret-verifier's start links it; the normalizer's pin past it (its operator's, its reviewer's
word). Whether Mishmeret's verifier's brief points to the skill is for that brief's owner and the reviewer - asked, not
done here.
