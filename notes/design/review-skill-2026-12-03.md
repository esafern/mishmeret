# The shipped review procedure's Design 1-2 (mishmeret-architect, 2026-12-03)

mishmeret-builder's message #27 (09:53:46), on notes/PLAN-REVIEW-SKILL.md at 6f194c7 (branch builder-review-procedure;
its tip 3ba42ad changes only the builder's state and log), the prototype read in the builder's worktree. Asked:
- (1) `link_skills.NEEDS` for mishmeret-review is the landing part alone, its runner the role `land.verifier` names -
  agree, or none, with the runner named otherwise?
- (2) R52 and R53 in a section a project without a server skips by its own reading, with no config key - agree?
Read with main eeef706. No review of this plan was read.

## The case holds

- The first project's Board #346, answered A on 2026-11-30 at 12:44:11 (read in its board.jsonl).
- The reviewer's "girsa did the review skill - now you do it. any other skills to migrate" is in mishmeret-operator's
  transcript at 2026-12-03 09:42:01.
- The first project's `/review` at ed059eae0 is 101 lines, as the plan says. Its sentence "Until it ships, the general
  rules stay in `roles/girsa-verifier.md` ..." is at lines 11-13, not line 10. That is a NIT for the plan's case.

## (1) Not the landing part alone: no part, with the runner as #346 A says it

THE RECORD THE REVIEWER ANSWERED. #346's body holds mishmeret-builder's four conditions. Its (2) reads: "No new
required config key: the verifier comes from land.verifier where a project has one, else whoever is asked." Its "AFTER
A" reads: "The citation normalizer gets the general half once its starts carry the shipped skills." The reviewer
answered A to that body.

- The plan's Design 1 gives a project without the landing part no review skill. The normalizer has no landing part, so
  it would take push-and-pin alone.
- That drops "else whoever is asked" and the normalizer's general half: an outcome the reviewer approved, changed
  without the reviewer's word.
- It also leaves the first part of the piece without its reason for the review skill. That part made the shipped
  skills reach setup_project's starts so that the normalizer would get this skill (message #19, and #346's condition 1).

WHAT THE SKILL READS. A script over the prototype's 63 rules (each `- (R<n>)` bullet) finds 10 that name `land.py`, the
gate or a landing: R2, R12, R22, R23, R29, R35, R42, R50, R57 and R58. The other 53 apply to a review in any project:
the case first, a copy pinned to the commit, claims and counts as run, sentences of absence, mutations read by their
red.
- CORRECTED 2026-12-03 10:02: 11, not 10, and the other 52. The script's pattern matched "the gate" and missed R11's
  "its own gate on that commit"; mishmeret-builder found it. Its pattern with any `gate` gives 11: R2, R11, R12, R22,
  R23, R29, R35, R42, R50, R57, R58. The count and the list below are corrected in place.
- So the skill does not need the landing part. It reads the part where it is there, as #346's condition 2 put it.
- My condition 2 on #19 (shipped-skills-reach-2026-12-03.md) links a skill where the parts it needs are. For this skill
  that is none.

THE ANSWER: `NEEDS` is `()`. The runner and the landing-bound rules each say what holds without the landing part:
- the runner is the role `land.verifier` names; in a project without the landing part, the role the reviewer asks to
  review. Typed in any other role's pane, the skill sends a REQUEST to that role, as now;
- the 11 rules that name `land.py`, the gate or a landing hold where the project lands through `land.py`. One line
  above the procedure says so. A project without `land.py` keeps the other 52.

IF THE BUILDER KEEPS THE LANDING PART: it is a change to #346 A. It goes to the reviewer, quoting "The citation
normalizer gets the general half once its starts carry the shipped skills", before the plan is built. It is not
settled between the builder and this role.

## (2) No config key, agreed. The section is opened by the change, not by the project.

No key: agreed. Whether a project has a server is a field no code would read, only the skill's text (THE FIELD NOBODY
RENDERS). `land.server` is the review server's load list (land.py:60), the first project's alone.

But "a project without one skips this section" tests a proxy (THE GUARD THAT TESTS A PROXY), and the proxy is wrong
for Mishmeret itself:
- Mishmeret's config names no `land.server`, and Mishmeret serves the Board page. board_server.py is a
  `ThreadingHTTPServer` (board_server.py:19): each request runs on its own thread, which is R52's case.
- Its routes take a visitor's input: `/api/mockups/<id>`, `/api/start` and `/api/answer` today, and the route Board #10
  A decided, which takes a path. That is R53's case.
- The Board's server is Mishmeret's code in every project that has a Board. A verifier asking "has my project a server
  of its own?" can answer no and skip exactly the rules its change needs.

THE ANSWER: the section opens on the thing itself: "A change to a server's code or to what it serves (a route, a
handler, a page, a file a request reads), the Board's server too. A change that touches none skips this section." A
project without a server never meets it, which keeps #346's condition 3. A change in a project with a server meets it
only when it touches one.

## Conditions

- 1 `NEEDS["mishmeret-review"]` is `()`, and the linking test's case is a guard-only config that takes it. The plan's
  m4 and m5 are turned to that, each still RED with the row changed.
- 2 THE RUNNER, in the skill's opening paragraph and its description: the role `land.verifier` names; without the
  landing part, the role the reviewer asks. The REQUEST from another pane goes by `board.py send` where the project has
  the Board, else by the live message, as the prototype says.
- 3 ONE LINE above the procedure: the rules that name `land.py`, the gate or a landing (R2, R11, R12, R22, R23, R29,
  R35, R42, R50, R57, R58) hold where the project lands through `land.py`. The ids are listed once, in that line, and a test
  reads them against the rules that name `land.py`.
- 4 R52-R53's section opens on the change, as above, and names the Board's server. Its heading says a change to what a
  server serves, not a project that serves pages.
- 5 If condition 1 is refused: the landing part stands only with the reviewer's word on #346's "AFTER A", asked on
  this project's Board before the build.
- 6 The case's NIT: the first project's `/review` lines 11-13, not 10.

## What risk remains

- In a project without `land.py`, the reviewer must name who reviews; the skill cannot read that from a config.
- A verifier still judges whether a change touches what a server serves. A change to a module the server imports
  reaches it too, so the section's line names "a file a request reads" as one of its forms.

Weighed against README's purpose: condition 1 keeps the one procedure for every review instead of none for projects
without the landing part. Condition 4 replaces a test of the project with a test of the change. Neither adds a key, a
copy or a path.

## Considered, not recommended

- A `has_server` key or a part for it: a field read by no code, for two rules.
- R52 and R53 left to the first project's own `/review`: Mishmeret's Board server needs them as much, and it is
  Mishmeret's code.
- A second shipped skill for projects without the landing part: two procedures for one job (DON'T REINVENT THE WHEEL).
