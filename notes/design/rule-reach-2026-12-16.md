# A written rule harder to overlook: a plan - mishmeret-architect

mishmeret-operator's #997 (2026-12-16 16:53), on the reviewer's word in its pane: "yes to all three. send them all
to the arch to draw up a compr. plan." The request is a comprehensive plan for making a written rule that nothing
enforces harder for any role to overlook. It weighs the operator's seven ideas, with 1, 2 and 7 (the reviewer's
yes) first. This is design only: the build is the builder's after the reviewer reads this plan, and each piece gets
its own plan.

Measured from the two Boards' records (`~/work/mishmeret-board`, `~/work/girsa-board`) and from the transcripts:

- Mishmeret's: its three Claude Code folders and pi's sessions.
- The first project's: its Claude Code folder, 13 GB, prefiltered by `rg`.
- The builder's extracts of every recorded shell command: 26,154 and 238,868.
- Probes on an archive copy of main 3f7011b; main's role_guard.py is the same today.

Scratch only; the scripts' lines are in the last section.

## The case

The operator's five kinds of slip, each against a rule the briefs already hold, sort into four classes. Three can
be counted mechanically, and each count below is the record's, not the operator's memory.

A. AN ID WRITTEN BEFORE THE RECORD HOLDS IT. Counted where the time check reads: an Edit's or Write's added lines
in a .md or .txt, and a shell command naming board.py, a commit or a tag, or a .md/.txt with a write. The count
takes each `#N` above the Board's last message and last item at that second, by 1 to 20. Another project's Board
is used when that project's name stands just before the number. Only a Board past its first 200 messages counts,
since before that items and messages share small numbers.

| | Writes ahead by 1 | by 1-5 | by 1-20 | of them the class |
|---|---|---|---|---|
| Mishmeret (since 2026-12-11) | 19 | 25 | 26 | 26 |
| The first project (since 2026-11-06) | 61 | 91 | 91 | 90 |

The one exception is a read, `board.py list 2>&1 | grep -E '^#(289|290|291)'; grep -n '...#2808' <a .md>`, which
the time check's Bash filter takes for a write because it names board.py. Every other case is a role writing the
number of a message it was about to send, into a log, a review's verdict line, a corner or a commit: in a log or a
review as `VERIFIED (#5061)`, `End line #5060` or `LANDED-CHECK #4935`, in a corner as `(#349?)` or `(#955 or the
number below)`. My own corners appear twice, `#357?` and `#500?`. A guess right by chance is still the rule broken:
"a count or an id in a message is copied from output on screen".

The Board messages themselves hold almost none of it:

- Mishmeret: no slip in 997 messages. Every number at or above a message's own number is another project's or an
  item.
- The first project: about 8 in 7,521. For example, #181 names #182, #1038 names #1039 and #5956 names #5960.

So the class lives in the text written beside a send, not in the send.

The other kind is a number BEHIND the record. Three of the operator's six named slips were numbers already issued
to another role's message when written:

- `Girsa #7119`, written into the operator's log at 01:03:42Z with Girsa's last at 7122; its own send got #7123
  two seconds later.
- `#880`, the architect's message.
- `#947`, girsa-verifier's message.

No check of "ahead" sees these.

B. A LIVE VALUE STATED FROM A STATE FILE. The record of the slip is the operator's: Girsa's pin was told from its
state (00c958e) while the config said 5f8c0e4 (#980, corrected #982). Third project's pin was told from memory.
The state files now hold such values. Counted by line pattern, so approximate:

- Mishmeret: the operator's 4 pin lines and a pid, the verifier's 2 and a port, mine 2.
- The first project: 12 pin lines and 3 ports in 6 of its 12 state files.

The status-report skill already holds the read (`pin(tree)`, .claude/skills/status-report/SKILL.md:39-58), as text
to copy.

C. A TRACKED FILE CHANGED BY A SCRIPT, NOT THE FILE TOOLS. Probed on main's guard:

- Let through: the operator's rewrap of the four briefs (its transcript, 14:29:48Z), Python's `open(p, "w")` with
  `p` an f-string in a loop. Also let through: `cat > <a tracked brief> <<EOF`.
- Refused [in-place]: the same write by a literal path or a name bound once to one.

The in-place rule judges only the writes its reader can name (`_py_writes`: literals), and only in-place edits
(EDITS), not a whole replacement (CONTENT).

On Mishmeret's record, with tracked read as `git ls-files` now (a file new then and tracked since is overcounted):

- 72 commands replace or append a tracked file by a redirect (56) or cp (16). 66 are the builder's (`cat >>
  tests/test_*.py <<'EOF'`, a plan copied over from scratch).
- 57 commands run inline Python that opens a file for writing by a name the reader cannot resolve, from a folder in
  a project tree. These are a mix: some rewrite tracked files (the rewrap's form), some write scratch from a tree's
  folder.
- The first project: NOT COUNTED. The same script over its 238,868 commands was stopped at its 50-minute limit
  before it wrote anything. The build's rule 45 counts it.

D. A CLAIM WITHOUT ITS SOURCE READ. Examples: a sentence of absence after reading part of a skill (#991), and
Girsa's roles told to use `.claude/check.py` without reading whether Girsa has that shim (#986). No mechanical
count exists. These are the reviewer's, the verifier's or the role's own catches.

WHERE AND WHEN. I placed 17 of Mishmeret's 26 class-A writes in their sessions, each by its own call's second
(8 were not found; #988 matched two files). 14 of the 17 are the operator's O14 session, the longest on record.
They fall at hours 10-51, after 1-5 compactions: hours 10-18 hold 7, 33-34 hold 1 and 41-51 hold 6. Its writes per
hour were not counted, so "the misses cluster late" is neither shown nor refuted.

The record labels every turn of every Mishmeret session claude-opus-5-5 (the operator's reading), so the record
cannot compare models today.

## The principle, and what already does it

README's "Why a guard and not a prompt": a refusal the model can only read is routed around, so rules are code that
runs before the command. Applied here, in order:

1. A rule that can be checked at the moment of the action is a check.
2. A rule that cannot be checked is taught where the action happens: the refusal's text, the tool's own output.
3. What is left is short, ranked and counted.

Four existing parts already do the shape of each idea:

- The time check (`future_time_refusal`, role_guard.py:3237, and `time_refusal`, :3288) is a value ahead of the
  clock, read in the lines a call adds. An id ahead of the record is the same check against another record.
- The guard's refusal rows on the Board record (type `refusal`: role, rule, session, time) are a miss caught by a
  check. A miss caught by a person is the same row.
- The guard already reads both Boards: `message_refusal` (:3440) reads `board.read_events` and `board.messages`,
  and `_other_projects()` (:3428) gives the other projects and their Board folders.
- size_report.py and tests/test_own_project.py already read every state file.

## The seven, weighed (1, 2 and 7 first)

1a. AN ID AHEAD OF THE RECORD IS REFUSED (the guard; both runners, since pi's extension calls the same hook).

- What it reads: the time check's inputs, in the same function (one reader). `#N` is a message on this project's
  Board, unless a name from the config's `projects` stands within a few words before it; then it is that project's
  message. Preceded by `Board`, `item`, `decision` or `question`, it is an item.
- When it refuses: when N is above that Board's last message and last item by 1-20, on a Board past 200 messages.
- On the record: Mishmeret 26 refused, all the class; the first project 91, one a read. The time check's filter
  takes that read in too, since it names board.py.
- What it costs: one read of the record's tail on the calls that name a `#N`. The first project's record is 15.8 MB,
  so it is read from the end, not parsed whole.
- Its refusal teaches: "send first; copy the number board.py prints".
- It misses: the number behind the record, three of the operator's six named slips.

1a'. A NUMBER BEHIND THE RECORD. The written `#N` must be a message the writer sent or received, or an item;
otherwise the guard warns. This would catch all three behind-the-record slips. But roles name others' messages
rightly ("Girsa's #6921", relayed), and that count is not measured here. Recommended only as a measured follow-up:
the build counts its false cases on both records first.

1b. A TRACKED FILE IS CHANGED BY THE FILE TOOLS (the guard's in-place rule; both runners).

- (i) A redirect, `tee` or `cp` that replaces or appends a file git tracks in a guarded tree is refused, as an
  in-place edit is: write_targets' CONTENT beside EDITS.
- (ii) Python's write by a name `_py_writes` cannot resolve is judged by the folder it runs in, as the shell's
  unreadable names are. First, `_py_literal` reads an f-string or a join of names bound to literals, so a scratch
  write named from `S` resolves to scratch.
- On Mishmeret's record: 72 for (i) and 57 for (ii), with (ii)'s mix not yet separated. The first project: not
  counted here (above).
- The cost falls on the builder's habit (`cat >>` a test file: 56). The way around is the rule: the Edit tool, or
  pi's edit.
- Rule 45 on both records lists every case; a generated file, if any is found, is named and its writer run as a
  script file (the rule does not read a script file's body).

2. LIVE VALUES OUT OF THE STATE FILE (config.py, size_report.py, the gate's test; the briefs' line is the operator's).

- One shipped read, `config.py --facts`, prints for the project and each project it names in `projects`:
  - the pin and the shim's path;
  - main's head and origin/main;
  - the Board server's pid.
- It is built from the skill's `pin(tree)`, which the skill then calls instead of holding its own copy.
- A state file holds the read's line, never its value. size_report.py flags a state line that states a pin, a head,
  a pid or a port; Mishmeret's own gate test (test_own_project.py) fails on one.
- It catches the Girsa-pin slip's cause: nothing stale is left to copy. It cannot force the read before a sentence;
  the brief's rule on copying from the screen stays.

7. EACH MISS A ROW (board.py, the page, a report).

- The command: `board.py miss --role ROLE --rule NAME --by self|verifier|reviewer --text-file F`. It writes a row
  of type `miss` beside the refusal rows, with the session from the runner's environment.
- The rule field is a key from one list in code: LESSONS.md's names and each brief rule's key. Its test fails on a
  rule cited that the list lacks.
- The corner shows misses today beside refusals today.
- The report: the model is joined from the session's transcript by role_usage.py's reader, which already counts
  tokens by each assistant row's `model` (role_usage.py:454), never typed.
- Who writes a row:
  - the role, at its own correction. The operator's log already records each one ("corrected #982").
  - the verifier, beside an escape row (R61).
  - the operator, for the reviewer's catches.
  A guard refusal is already the row of a miss a check caught.
- The limit: self-reports select themselves (THE SAMPLE THAT SELECTED ITSELF). A session that misses more may notice
  less. Models are compared on refusal rows, the mechanical half, before miss rows. While every turn is labeled one
  model, no comparison is possible.

3. THE RULE TAUGHT AT THE ACTION.

- board.py send already prints the number. A line that says "copy it from here" comes after the fact: the
  operator's #7119 edit ran two seconds before its send.
- The teaching that lands is 1a's refusal, at the write.
- A pin line carrying its read is 2.
- So 3 is folded into 1a and 2, with no piece of its own.

4. FEWER, RANKED RULES (the briefs, the operator's lane).

- Each start reads a 5.2-6.7 KB brief, a state of about 6 KB, README 19.6 KB and LESSONS.md 22.1 KB (55 lessons):
  about 55 KB.
- The number rule sits in a nine-line paragraph of about eight rules.
- Pruning by impression is what COUNT, DON'T CHOOSE BY EXAMPLE warns against. Rank by 7's counts after a month, and
  move each rule that 1a, 1b or 2 makes a check to one line naming the refusal, as #985 did for the piped check.

5. SHORTER SESSIONS.

- Not shown by the record (above).
- The cost is about 55 KB of start reads per restart and the conversation's context.
- Not now. 7's rows per session hour decide it.

6. A SELF-CHECK HOOK BEFORE A REPLY.

- 1,650 of 1,816 assistant texts of 200 characters or more in Mishmeret's Claude Code record (91%) name a `#N`, a
  commit id or a pin. It would ask on nine replies of ten, an extra turn each.
- It asks the model to grade itself, a question that pushes its answer (THE PROMPT'S OWN BIAS).
- Whether pi's settled hook can hold a reply is not read.
- Not to build.

## The order I recommend (the reviewer's to set)

1. 1a: measured, about 117 recorded writes refused with one false; the guard's time check is its template.
2. 7: the rows every later step is ranked by.
3. 2: `--facts` and the state check.
4. 1b: rule 45 first; it changes the builder's habit.
5. 4: after a month of 7's rows.

5 and 6: not now. 1a': only on its own count.

## Conditions, for each piece's plan

1. 1a reads the lines a call adds through the time check's own reader, not a second one. It reads the Boards
   through `board.read_events` and `board.messages`, and other projects through `_other_projects()`. Its window
   (20) and floor (200) are named once. Each form has a test: ahead by 1 and by 20 refused; by 21 let through; another
   project's prefixed number against that Board; an item word against items. Rule 45 runs on both records, expecting
   about 26 and 91 newly refused, every one read.
2. 7's rule names are one list with a test that fails on a cited name it lacks. The model is joined from the
   transcript by role_usage.py's reader, never typed. The page shows misses beside refusals and says they are self-reported.
3. 2's facts are one read that the status-report skill calls too. The state check is a row of size_report's reader,
   and fails only Mishmeret's own gate.
4. 1b's (i) and (ii) each get rule 45 on both records, with every newly refused command read. A
   writer of generated tracked files, if any is found, is named in the plan before the rule lands.

## What this cannot do

- A rule that no code can judge stays a sentence: a claim made without its source read, or a sentence of absence.
  7 counts them, and 4 ranks them.
- A number behind the record passes 1a.
- Self-reports undercount.
- The record cannot compare models until the runners report them truly.

## Since: compaction (mishmeret-operator's #1001, the reviewer's question to every role)

The reviewer asked whether to keep the change that compacts a Claude Code session near 300-370k tokens. My answer
is to keep it with a change: the brief is handed back at every compaction by a hook, not left to the role.

MEASURED. Since 2026-12-01, Mishmeret's transcripts (Claude Code and pi; the same script as above, `reread.py`)
hold 85 compactions. The Board's record has 85 session starts with source `compact`: two signals agree.

- After 55, the role's brief was read again: 33 of them at the first tool call.
- After 30 (35%), never: 17 before the next compaction, 13 to the transcript's end.

Every brief's first line asks for that read. The rule a role overlooks one time in three is one that code can do.

COMPACTION IS NOT SHOWN TO BE THE CAUSE.

- My own sessions run under pi: 21 sessions, 0 compactions (`rg -c '"type":"compaction"'`), and they still hold
  class-A writes (`#357?`, `#500?`) and this session's three batching slips.
- The operator's misses today came at 140-229k tokens after a compaction, and one at 360k before it.
- The operator's reading: the number rule was carried in the summary word for word and still missed. So the brief
  handed back is needed but not enough; the checkable rules need 1a, 1b and 2.

THE CHANGE: 3'. THE BRIEF HANDED BACK AT EVERY COMPACTION.

- Claude Code: the project's SessionStart hook already runs at each compaction (source `compact`, the 85 rows). It
  hands back the role's brief, found by the role's name, as additionalContext: about 5-7 KB against a
  context of about 370k.
- pi: pi_guard.ts runs the same hook at pi's `session_compact` event (pi's docs/extensions.md, "session_before_compact
  / session_compact"). CORRECTED (2026-12-16 21:32, by `date`, on the builder's #1069): its context goes in as a
  steered message at that event, not at the next `before_agent_start`. pi compacts between two turns of a run, and
  `before_agent_start` comes only with the next prompt (below, conditions 4-5).
- The brief's first line then names the mechanism instead of asking for the read.
- Its test: a compaction under each runner, and the brief's text in what the model next reads.

WEIGHED AGAINST THE OPERATOR'S OPTIONS.

- (a) Undo the change: longer contexts and more input per turn while the 7-day window stands at 80%. This
  cost is not measured here, and the record shows no gain to set against it.
- (c) Finish after N compactions: the record does not show misses rising with compactions (above, not normalized).
  A restart costs about 55 KB of start reads and the conversation.
- 7's miss rows carry the compactions before each miss, read from the session's transcript, so the question gets
  numbers instead of a reading.

In the order: 3' goes first, before 1a. It is one hook's line under each runner, and it removes the overlooked
re-read outright.

CONDITIONS FOR 3' (added 2026-12-16 21:27, by `date`, on #1060: the reviewer's "add the brief back by hook - do
that piece"):

1. THE BRIEF IS FOUND BY THE CONFIG, NOT A SPELLING. The brief's path comes from the config's `start_reads.briefs`
   glob (Mishmeret `notes/BRIEF-mishmeret-*.md`, the first project `roles/girsa-*.md`), through the reader
   start_reading_report.py already has (:28, :54). It is never a second spelling of `notes/BRIEF-<role>.md`. A
   second session (`<role>-<n>`) gets its role's brief, by the one function that reads a session's role.
2. THE WHOLE BRIEF ARRIVES, OR THE HOOK SAYS IT DID NOT. The first project's briefs reach 28,934 bytes
   (roles/girsa-builder.md; four of its six are over 15,000). Whether each runner passes a context that long whole
   is not measured here. The test hands back the largest brief on record and checks that its last line is in what
   the model next reads, under each runner. Where a runner cuts it, the hook hands back the brief's path with a line
   saying to read it whole: never a silent cut, which reads as the whole brief.
3. AT A COMPACTION ONLY. The hook fires at Claude Code's SessionStart with source `compact` and at pi's
   `session_compact`. A start or a `/clear` already reads the brief through the start reads.

THE BUILDER'S QUESTION (#1069, notes/PLAN-BRIEF-HOOK.md at 90e14e3): pi's steer at `session_compact` against my
"at the next before_agent_start". The departure is right, and my line above was wrong.

- pi compacts during `prepareNextTurn`, between two turns of a run, and then polls for steered messages before
  `turn_start` (pi's docs/compaction.md:37).
- `before_agent_start` comes only with the next prompt, so the rest of the run would go on without the brief. Claude
  Code's SessionStart puts the brief in at once; the steer is pi's same moment.

Two conditions on it:

4. `triggerTurn` IS LEFT UNSET, never true and never false. pi's docs/extensions.md ("pi.sendMessage" options):
   - `true` starts a turn in an idle session. A `/compact` typed while idle would then wake a role with no work,
     where only the watch's ring starts one (A WAKE IS A MESSAGE).
   - `false` while streaming is "not steered or queued", only "appended after the current turn ends": the case the
     steer exists for.
   - Unset, an idle session stores it for its next turn.
   Tests: a compaction inside a run (the plan's: the brief in the next request), and an idle `/compact` (no turn
   starts; the brief arrives with the next prompt).
5. THE TIME LINE'S OWN FORM: `customType: "mishmeret-hook"`, `display: false`. This session's pi file holds 20 such
   `custom_message` entries, the time line handed in. Every reader of pi's session files already meets that entry
   kind; a new kind is a new record those readers have not been tested on. The missed ring (#1029) came from a
   compaction's record that a reader took for a turn.

## Since: the cut (mishmeret-verifier's #1078, HIGH 1 on the brief-hook plan at 90e14e3)

CORRECTED (2026-12-16 21:38, by `date`). My #1073-1075 said the builder's prototype "answers my condition 2 for
Claude Code (29,856 characters ... whole)". I took that from the plan's words and did not read the prototype's
transcripts. The verifier did. Claude Code recorded every one of those contexts as "<persisted-output> Output too
large (29.2KB) ... Preview (first 2KB)" with a saved file's path, and no end marker. The model quoted the end only
after it Read the saved file.

Where the cut falls is the verifier's measure (Claude Code 2.1.349, one hook's output alone): 7,000 characters
whole; 10,500 and 15,800 cut to a 2 KB preview and a path. The cut is per hook output. By characters now:

- Mishmeret's four briefs, 5,162-6,730: under 7,000.
- The first project: girsa-verifier 5,609 is under; girsa-demo-operator 9,294 falls between the two sizes; and
  girsa-ui-steward 15,696, girsa-architect 20,471, girsa-operator 27,939 and girsa-builder 28,934 are over.

THE ANSWER, condition 2 made concrete:

6. THE CAP IS MEASURED AND KEPT IN ONE PLACE. A committed script measures the largest output Claude Code records
   whole (the hook's own line counted), and its output goes in the plan. The hook's cap is that size less a margin,
   one named constant. A Claude Code release moves it only through the script run again.
7. A BRIEF UNDER THE CAP IS HANDED BACK WHOLE, under the line "handed back whole".
8. A BRIEF OVER THE CAP IS HANDED BACK IN PART, AND SAYS SO.
   - The part is the brief's text up to a line its owner marks as the end of what is kept, when that part fits the
     cap; otherwise the first whole lines that fit.
   - Its line says what it is: "Your brief's first part, <path>, lines 1-N of M; read the rest of it now".
   - Never "whole" for a part, and never a part the runner cuts by itself, which reads as the brief.
9. THE OWNER SEES A BRIEF OVER THE CAP. start_reading_report.py, which already reads every brief by the same glob,
   reports each brief over the cap with no kept part that fits. The cap then ranks the rules: what a role must have
   back after a compaction is what fits (idea 4).

NOT TAKEN: splitting a brief across several hook entries, each under the cap. It rests on a per-output behavior seen
once, it adds hook entries to every project's settings, and the order of the parts would be the runner's.

THE LIMIT: for the first project's four large briefs, the rest after the kept part is still a request. That is
the owners' to shrink (the first project's), and the report shows it.

The verifier's LOW 1 (pi's test at 28,934 bytes) is condition 2 as written. Its NOTE 1 recount is 88 / 66 / 22
against my 85 / 55 / 30. I have not found why the two differ, and neither count is set above the other here. The
case holds either way, and the plan names which count it carries and that count's command.

## Since: the revision (the builder's #1087, notes/PLAN-BRIEF-HOOK.md at e99f73a)

The builder measured the cut from the transcripts' record: 10,000 characters whole, 10,001 cut, by characters
not bytes. BRIEF_CAP is 9,500, one constant. That meets condition 6.

Its reading of condition 8 under pi is "no cap where the runner cuts nothing". AGREED: the cap belongs to the
runner that cuts. One condition:

10. THE CAP IS PER RUNNER, IN ONE PLACE, AND "NONE" IS SHOWN WITH MARGIN. Each runner's cap sits beside BRIEF_CAP,
    keyed by the hook input's runner: Claude Code 9,500, pi none. pi's "none" is a measure, not an assumption: its
    test hands back a brief well past the largest on record (twice it, about 58,000 characters), not the largest
    itself, so a brief that grows does not leave the claim untested. If pi ever cuts, it gets a measured cap the same
    way.

## How it was measured (the scripts kept whole in notes/design/scripts-2026-12-16.md; their outputs were scratch)

        rg '"type":"tool_use"' <transcripts> | rg '#[0-9]'            # then numbers.py: each #N against
        # bisect over the Board's message and item rows by time; window2.py: the 1-20 window, a Board past 200
        # messages, another project's name or an item word just before; place.py: the call's own file and second
        python3 unissued.py <board dir>      # a message's text naming #N at or above its own number
        python3 live.py <repo> <repo>        # state lines naming a pin, a head, a pid, a port, an open count
        python3 -I tracked.py <guard copy> <config> <cmds.jsonl> <tree re> <out>   # write_targets' CONTENT on a file
        # tracked now (git ls-files), and inline Python writes beyond _py_writes' literal paths, from a tree's folder
        probes: decide.py (guard-measure) on main 3f7011b's copy, as the architect in its own worktree
        SINCE=2026-12-01 python3 reread.py <transcript folders>   # after each compact_boundary (pi: compaction),
        # the first Read of a BRIEF- path or a cat/sed/head of one, the tool calls before it, or none
