# Plan: every tool through the guard - Claude Code's and pi's

THE REVIEW (girsa-verifier, 2026-11-30, messages #3660 and #3666, at a7069c8; the first project's
design-study/step5-verification/mishmeret-every-tool-plan-2026-11-30/REVIEW.md): READY on LOW 1; NOTEs 1-2. THE DESIGN
ANSWERS (girsa-architect, the first project's ee96ddb22, design-study/MISHMERET-EVERY-TOOL-ARCHITECT.md): Q-A refused as
unknown, `["*"]` in `guard.tools` read as every role of the config; Q-B in Mishmeret's code; Q-C by the readable start;
Q-D every guarded tree, no carve-out for a role's worktree. Each half written before reading the other; the verifier's
Q-A read (let through) withdrawn for the architect's. What the build takes:
- Q-A: an MCP tool `guard.tools` does not name is refused as unknown (46 on the record, 0 once the first project's
  `guard.tools` names Chrome's and Claude Docs' tools `["*"]`); `["*"]` is every role of the config - a subagent and a
  session with no role are refused it.
- LOW 1: tools the first project's agent files grant that the prototype refused as unknown - ReportFindings (girsa-
  verifier's; by its own text it reports code-review findings to the host's screen and writes no file) and
  ArtifactComments (girsa-operator's read, #3661: reads a page's comments and replies) to PASSES; ArtifactData (reads
  and writes a page's stored data, which its viewers see) is not placed in the code: the first project's `guard.tools`
  gives it to its two operators at its pin bump. Its limit: neither Artifact tool's own text was read - not loaded in
  girsa-operator's session or this one; placed from their names and the artifacts server's matching tools. And the
  check LOW 1 asks: `role_guard.py --tools` names each tool a role's agent file (`.claude/agents/<role>.md`, where
  Claude Code reads it) grants that the guard refuses as unknown, exit 1 when any - a step of the shipped pin bump
  (mishmeret-push-and-pin), so a tool is placed with the bump that would refuse it. A grant of a whole MCP server
  (`mcp__<server>`) is placed only when one `guard.tools` glob covers every tool of it.
- NOTE 1: the in-place rule takes `_dir_before`, so a subshell's `(cd book; sed -i ...)` is judged by the folder before
  it, and `bash -c "sed -i ..."` is not read; 0 of each on the record - named in the open item, with find's -exec.
- NOTE 2: Monitor's WebSocket form has no `command`; judged as "" and let through - a test keeps it so.
- The architect's correction: of the 47 `.py` edits read as mutations, at most 42 are (5 delete an unused import); all
  47 are refused either way.

THE CHECK (girsa-verifier, 2026-11-30, message #3726, at 040eb11; the first project's
design-study/step5-verification/mishmeret-every-tool-build-2026-11-30/CHECK.md): VERIFIED, NOTEs 1-2 - the suite 212
on a copy, the 32 mutations RED, its plan-review probes, `--tools` on the first project's agent files, rule 45 run again
by it (the counts below, each newly refused set equal to the builder's index for index). THE ROUND:
- NOTE 2 TAKEN: inplace_refusal reads `bash -c "..."`'s argument through shell_c(), as the four other rules do; two
  refused cases and two let through; its mutation RED, the build's 32 RED again (33 of 33). Rule 45's new side on it,
  from the old side's folder: every decision file byte-equal to 040eb11's - no command on the record changes.
- NOTE 1 NOT TAKEN: `--tools` reads `<root>/.claude/agents/<role>.md`, not the config's `agent_files` - agents.sh starts
  each Claude Code role as `claude --agent ROLE`, so the tools a role is granted are the file Claude Code itself finds
  there (THE GUARD THAT TESTS A PROXY); `agent_files` is where Mishmeret's scripts read the effort and pi's prompt, and
  is a field of the sessions part, which a guard-alone config lacks. Its limit, said: an agent file at user scope
  (`~/.claude/agents/`) is not read.

THE BUILD'S RUN OF RULE 45 (2026-11-30; the guard-measure skill's scripts with RULES + inplace_refusal; main 108599f
against the build, each side's guard a snapshot; today's configs; the prototype's extract of the record):
- Newly refused, by the role that ran each: the first project 1,097 (956 as its builder, 1,053 as its operator),
  Mishmeret 8, the normalizer 4 (7, 12); Monitor's 224 commands 0 (the 2 both sides refuse, as before). Newly let
  through 0, faults 0. Each newly refused set is the prototype's, command for command; Mishmeret's, the normalizer's and
  Monitor's decision files the prototype's byte for byte - so the prototype's reading above stands for the build.
- The first project's files moved since the prototype's run in 8, 6 and 6 rows, the same rows on both sides: merges,
  adds and commits in the normalizer's main clone, refused since that project's `guard.trees` named it (a5dbae332); and
  a `cp` of `"$PWD"` judged a copy of a linked worktree - the guard expands a variable the command does not set from its
  own environment, and this run's was this worktree's (the open item).
- THE TOOL RULES on the build: the first project's config as it is today, 617 of 30,656 calls refused - every MCP call;
  with the `guard.tools` its pin bump adds (its host's tools and ArtifactData its two operators', Chrome's and Claude
  Docs' `["*"]`), 0; Mishmeret 0 of 702. `role_guard.py --tools` on the first project's agent files: exit 1, naming
  ArtifactData, `mcp__claude-in-chrome` and the host's server for each of its two operators; 0 with that `guard.tools`;
  Mishmeret's 0.
- MUTATIONS: 32 of 32 RED (each tool rule, each in-place reading, `--tools`, config.py's field, setup's matcher, RULES);
  five cases added first, each a reading no case had seen (BSD's `-i ''`, a redirect, each `-e`'s code, xargs beside a
  named file, a tracked file outside a guarded tree). The suite 212.

THE REVIEWER'S ANSWERS (2026-11-27, in mishmeret-builder's pane, each the recommended one): Q1 every tool through the
hook (`*`); Q2 a tool's owners in `guard.tools` - for the first project, its host's tools the two operators', Chrome's
and Claude Docs' left to any role; Q3 an unknown Claude Code tool refused (fail closed, as pi); Q4 the in-place edit
rule for every role, on a file git tracks in a guarded tree. NEXT: girsa-verifier's one review, the design questions
(below) to girsa-architect; then the build.

THE PROTOTYPE'S MEASURE (2026-11-30; items 2-5 in scratch copies of `mishmeret/`, three rounds; the scripts and every
decision file in this session's scratchpad, 78289493 tools/ and r45/; the guard-measure skill's scripts, its RULES with
the new rule):
- THE RECORD, extracted again: 203,245 tool calls; the distinct shell commands 176,806 (the first project), 2,668
  (Mishmeret), 627 (the normalizer, pi's); Monitor's 223 + 1.
- LIVE, Claude Code 2.1.332 (`claude -p --model haiku`, a placeholder project, the matcher `*`, a stdio MCP server of
  its own): ToolSearch, Read, the MCP tool and Monitor each reached the hook, Monitor's input with its `command`; with
  the hook refusing Monitor and MCP tools, neither ran - the server logged no call, Monitor's file was not made - and
  Read did.
- THE TOOL RULES (items 3, 4), every Claude Code call that is not a shell's or a file tool's, as the role that made it
  (a subagent's as a subagent's), the first project's config with `guard.tools` giving its host's tools to its two
  operators: 0 refused of 30,656, and of Mishmeret's 702. The host's 571 calls are those two operators' alone, none a
  subagent's. Were an MCP tool `guard.tools` does not name refused as unknown (Q-A below): 46 - Chrome's 32
  (girsa-operator), Claude Docs' 14 (girsa-verifier).
- MONITOR (item 2): its 224 commands under the Bash rules - 2 refused, as main's rules would (girsa-operator's loop
  piping a restart script into grep); the in-place rule none.
- THE IN-PLACE RULE (item 5), rule 45, main 108599f against the prototype, newly refused: the first project 956 as its
  builder, 1,053 as its operator, 1,097 as the role that ran each; Mishmeret 8, 8, 8; the normalizer 7, 12, 4. Newly let
  through 0; faults 0. Of the first project's 1,097: 1,090 name a file git tracks (541 `.md`, 347 `.py`, 67 `.txt`, 38
  `.sh`, 97 other), 7 a file the rule cannot name (two `git grep -l | xargs sed -i` renames, five loops over a list it
  cannot read); by role girsa-builder 403, girsa-operator 254, girsa-verifier 243, girsa-ui-steward 97,
  girsa-architect 48, girsa-demo-operator 29, no role 22, a session named otherwise 1. 47 of the `.py` edits read as a
  mutation (a line made `if False:`, `pass` or a `return`, or deleted), to show a test red - refused too; mutate.py's
  copy is the way (DO NOT MUTATE A TREE YOU ARE EDITING). Mishmeret's 8 are 5 commands, each an in-place edit of this
  builder's own notes. The normalizer's 12 are each a tracked file. READ: each of the 16 forms (the program, its prefix
  words, its options) with an example, a random 25 of the 1,090, the 7, the 17 the last round changed, Mishmeret's
  and the normalizer's all - not each of the 1,090.
- WHAT THE RECORD FOUND IN THE PROTOTYPE, each fixed and the new side run again: a loop variable in a scratch path the
  command sets (`$S/x$i.txt`) judged by the cwd; a redirect's word read as a file; an assignment the guard's PREFIX takes
  into the match (`S=<scratch>` on the line before) not read; a `for f in LIST` not read; `${S:?}` not read as `$S`.
  Those three judged 75 by the cwd: read, 68 name their files - 53 tracked (still refused), 15 a scratch or untracked
  file (let through) - and 7 are left; 2 more loops, let through before, name a tracked file.
- ITS LIMIT: rule 45 judges a file as git tracks it NOW - one copied in, edited, then committed counts (2 among the
  changes read), one deleted since does not.
- PI (item 6): tests/test_pi_role.py already blocks a tool the extension does not know.
- THE HOOK'S TIME (20 fresh runs each, Mishmeret's config, the median, main's then the prototype's): a Read 32 and
  33 ms - every such call pays it once `*` brings it to the hook; Monitor's `git status` 32 and 47 ms, now judged as
  Bash; Bash's `git status` 45 and 46 ms.

## The case

The reviewer, 2026-11-27, in mishmeret-builder's pane: "is there a guard to prevent sed use in favor of the Edit tool"
- none; then "what are the tools alongside edit avail in claude code and py" ("pi"); then "give me the plan to cover
all tools in both pi and c-c with guards".

What the guard sees today:
- CLAUDE CODE: both projects' `.claude/settings.json` run the guard on `PreToolUse` for `Bash|Edit|Write|NotebookEdit`
  alone, and `role_guard.check` lets any other tool through (role_guard.py, `if tool != "Bash": return 0`).
- PI: `pi_guard.ts` puts bash, edit and write to the same guard, lets read run, and blocks every other tool (pi's
  `grep`, `find`, `ls`, an MCP tool, and on Windows `powershell`) - it fails closed already.
- THE SHELL: a file changed by `sed -i` is not a file tool's call - the guard's file rules (the main tree, a pin), the
  first project's draft check (`PostToolUse` on `Edit|Write`) and the Edit tool's read-before-edit never see it. Three
  roles' briefs say a file is changed through the Edit tool (mishmeret-builder's; girsa-builder's L58;
  girsa-verifier's 13 and 40); no rule holds it, and this log records it broken four times.

THE RECORD (both projects' transcripts and the normalizer's, Claude Code's and pi's; this session's scratchpad,
tools/): Claude Code 201,021 tool calls - the guard judged 169,577 (Bash 146,342, Edit 18,199, Write 5,036, no
NotebookEdit) and saw 31,444. Of those, what acts:
- `Monitor` - 250 calls, each a shell command run in the background, never judged: 224 distinct; the Bash guard as on
  main would refuse 2 (girsa-operator's, both one loop piping a restart script into `grep` - the piped-check rule).
- A remote hosting server's MCP tools (`mcp__<host>__*`: a shell, file writes, deletes, moves, cron) - 571 calls,
  girsa-demo-operator 351 and girsa-operator 220, no other role.
- Chrome's MCP tools 32 (girsa-operator); Claude Docs' 14 and an Artifact 2 (girsa-verifier); a scheduled prompt
  (CronCreate) 1 (girsa-verifier) - its prompt's calls are judged when it runs.
- `Agent` 165 - a subagent's own calls reach the hook, judged as no role's (role_guard.py's WHO).
- Read 16,343, SendMessage 10,289, WebFetch 773, WebSearch 101 and the session's own tools (ToolSearch, Skill,
  ListAgents, TaskStop, AskUserQuestion, tasks) - they read, ask, talk or keep the session's own tasks; none writes a
  file (a fetch's URL does go out).

pi: 667 calls - bash 535, read 68, write 41, edit 23; no other tool asked for.

In-place shell edits (`sed -i`/`--in-place`, `perl -i`, `ruby -i`): at least 2,524 of the 178,587 distinct shell
commands, every role - 1,046 naming no scratch place (/tmp, a scratchpad), the rest a scratch file. A proxy: which of
the 1,046 change a file in a guarded tree is the prototype's to count, and the pattern misses a path-prefixed
`/usr/bin/sed -i` (179 commands hold `sed` and a later `-i`, not all in place).

The guard's cost a call: 32 ms (20 runs each, a Read and a `git status`, Mishmeret's own hook) - on the record's 31,444
calls it does not see, about 17 minutes in all.

## The change

1. EVERY CLAUDE CODE TOOL REACHES THE GUARD: the hook's matcher `*` (Q1) in what setup_project.py writes and in each
   pinning project's settings - Mishmeret's, the first project's, the normalizer's (each its own commit: Mishmeret's
   girsa-operator's, the others' at their pin bump). Either order is safe: an older pin under `*` lets every other tool
   through, as now; this pin under the old matcher never sees Monitor or an MCP call.
2. MONITOR IS A SHELL: `check()` judges Monitor's `command` by the Bash rules, as Bash's. Its named cost: the 2 above.
3. A TOOL'S OWNERS (Q2): the config's OPTIONAL `guard.tools`, `{"<tool name glob>": ["<role>", ...]}` - a tool it names
   is refused to every other role (the first project's names its host's tools for its two operators, and Chrome's and
   Claude Docs' nowhere - Q2; on the record it costs 0).
4. AN UNKNOWN TOOL (Q3): refused - every tool not judged (1-3) nor on role_guard.PASSES, the tools that only read, ask,
   talk or keep the session's own tasks, so that a tool Claude Code adds is refused until it is placed (pi's rule
   today). PASSES: the record's 16 such names (Read, WebFetch, WebSearch, SendMessage, ListAgents, ToolSearch, Skill,
   AskUserQuestion, TaskStop, Agent - a subagent's own calls are judged -, SubagentHandback, SendFeedback, CronCreate,
   CronList, CronDelete - its prompt's calls are judged when it runs -, Artifact); three this Claude Code names in its
   tools' own text (EnterPlanMode, ExitPlanMode, PushNotification); and Glob and Grep, Claude Code's read-only search
   tools, on neither the record nor this build's list (placed from what is known of them, not seen). A tool
   `guard.tools` names is placed. Its words name the tool and send a role to the operator to place it.
5. THE EDIT TOOL, NOT THE SHELL (Q4): refused for every role, the operator too - an in-place edit (sed or gsed with -i,
   -I or --in-place, perl or ruby with -i, by any path to the program, behind the guard's PREFIX words) of a file git
   tracks in a guarded tree (`in_guarded_repo`: this repository's trees, the corpus roots, `guard.trees`), "change it
   through the Edit tool"; a scratch file, or one git does not track, is not. Its files are read as the shell would:
   the program's options letter by letter (`-e` and `-f` take the code, BSD sed's bare `-i` a suffix only when the next
   word is `''` or `.bak`-like), a redirect dropped, the command's assignments, a `for VAR in LIST` before it, `~` and
   a glob. A name it cannot read whole (`"$f"` from a `while read`, a list from `$(...)`, xargs's) is judged by the folder
   its readable start names: refused there when that folder is in a guarded tree. Redirects, `tee`, `cp`,
   `awk -i inplace`, find's `-exec` (1 on the record) and a script's own write stay unread by path - the open item.
6. PI: unchanged but said - a tool pi adds is blocked; on Windows its `powershell` is blocked, so a pi role there runs
   bash or nothing (unmeasured: the Windows run).

## The measure (a prototype, before the review - run: the head)

- A prototype `check()` with items 2-5 on the reviewer's answers, run as rule 45 by role on the whole record: the
  178,587 shell commands, Monitor's 224, every MCP call - each newly refused one read, the counts by role.
- A placeholder project with the matcher `*`: a Monitor command and an MCP-shaped call reach the hook, as Claude Code
  runs it (its state, not its settings' text); pi's extension blocking a tool it does not know.
- The hook's time again under `*` in a live session.

## Questions for the reviewer (answered, the head)

- Q1: every tool through the hook (`*`), or a list (`Bash|Monitor|Edit|Write|NotebookEdit|mcp__.*`)? `*` costs 32 ms a
  call and sees a new tool; a list costs nothing for Read and misses one.
- Q2: owners of a tool by the config's `guard.tools` - and for the first project, which roles own its host's tools,
  Chrome's and Claude Docs'?
- Q3: an unknown Claude Code tool refused (fail closed, like pi) or let through?
- Q4: the in-place edit rule for every role, or only those whose brief says the Edit tool? And a guarded tree's every
  file, or only a file git tracks?

## Design questions for girsa-architect

- Q-A: an MCP tool `guard.tools` does not name - let through (the prototype: an MCP server is the project's own,
  configured where its tools are; Q2 leaves Chrome's and Claude Docs' to any role by naming them nowhere), or refused
  as unknown (Q3's fail closed taken to MCP, as pi does: 46 on the record, and a project then names every server it
  uses, an any-role one by listing each role)?
- Q-B: PASSES in Mishmeret's code (a tool Claude Code adds waits for a Mishmeret commit, or the project's
  `guard.tools` listing every role), or in each project's config?
- Q-C: a name the in-place rule cannot read whole - judged by the folder its readable start names (refused in a
  guarded tree: 7 on the record), or let through as unread?
- Q-D: the 47 mutations by sed are refused with the rest - or is a role's own worktree its own, and only the main
  tree, a pin and the corpus roots held to the Edit tool? (Q4's answer reads as every guarded tree. Of the 1,090: a
  worktree 813 - the first project's roles' 797, the Mishmeret checkout's 16 -, the main clone 270, the corpus roots 7.)

## Files

- mishmeret/role_guard.py: `check()` - Monitor, `guard.tools`, the unknown tool (PASSES), `inplace_refusal`.
- mishmeret/config.py: `guard.tools` (OPTIONAL: `{"<tool name glob>": ["<role>", ...]}`, each a role of the config).
- mishmeret/setup_project.py: the matcher it writes.
- mishmeret/skills/mishmeret-push-and-pin/SKILL.md: the pin bump runs `role_guard.py --tools` (LOW 1).
- .claude/skills/guard-measure/rules.py: `inplace_refusal` in RULES, in check()'s order, and `tool_refusal` in
  LEFT_OUT - tests/test_guard_measure.py fails on a check() rule in neither. `.claude/` is the operator's lane
  (`.claude/lanes.txt`): the skill was built by this role under the reviewer's words (M16, 5bccb49, `--because`), and
  this change needs words of its own.
- README.md: "The guard alone" and the guard's sections - the tools it judges and its costs; LESSONS.md unchanged.
- tests/test_guard.py, tests/test_setup_project.py, tests/test_config.py.
- Not this branch's: `.claude/settings.json` (the operator's lane); the first project's and the normalizer's settings
  and `guard.tools` (their own, at their pin bumps).

## Tests

Each rule's refused and let-through forms on placeholder paths - Monitor's command as Bash's, a tool's owner and
another role, an unknown tool both ways, each in-place form refused in a guarded tree and let through in a scratch
folder - each shown red with its rule taken out; setup_project.py's matcher; the config's field read and refused when
malformed.
