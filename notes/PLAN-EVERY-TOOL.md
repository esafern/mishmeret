# Plan: every tool through the guard - Claude Code's and pi's

THE REVIEWER'S ANSWERS (2026-11-27, in mishmeret-builder's pane, each the recommended one): Q1 every tool through the
hook (`*`); Q2 a tool's owners in `guard.tools` - for the first project, its host's tools the two operators', Chrome's
and Claude Docs' left to any role; Q3 an unknown Claude Code tool refused (fail closed, as pi); Q4 the in-place edit
rule for every role, on a file git tracks in a guarded tree. NEXT: the prototype's measure (below) on these; then
girsa-verifier's one review, the design questions to girsa-architect.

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

1. EVERY CLAUDE CODE TOOL REACHES THE GUARD: the hook's matcher `*` (Q1) in what setup_project.py writes and in both
   projects' settings (each project's own commit: Mishmeret's girsa-operator's, the first project's at its pin bump).
2. MONITOR IS A SHELL: `check()` judges Monitor's `command` by the Bash rules, as Bash's. Its named cost: the 2 above.
3. A TOOL'S OWNERS (Q2): the config's OPTIONAL `guard.tools`, `{"<tool name glob>": ["<role>", ...]}` - a tool it names
   is refused to every other role (the first project's would name its host's tools for its two operators, Chrome's for
   girsa-operator; on the record it costs 0).
4. AN UNKNOWN TOOL (Q3): either let through as now, or refused - every tool not judged (1-3) nor on a list of those that
   only read, ask or talk, so that a tool Claude Code adds is refused until it is placed (pi's rule today).
5. THE EDIT TOOL, NOT THE SHELL (Q4): an in-place edit (`sed -i`, `--in-place`, `perl -i`, `ruby -i`, by any path
   to the program) of a file in a guarded tree is refused, "change it through the Edit tool"; a scratch file is not.
   Redirects, `tee`, `cp` and a script's write stay unread by path - the open item, its named cost.
6. PI: unchanged but said - a tool pi adds is blocked; on Windows its `powershell` is blocked, so a pi role there runs
   bash or nothing (unmeasured: the Windows run).

## The measure (a prototype, before the review)

- A prototype `check()` with items 2-5 on the reviewer's answers, run as rule 45 by role on the whole record: the
  178,587 shell commands, Monitor's 224, every MCP call - each newly refused one read, the counts by role.
- A placeholder project with the matcher `*`: a Monitor command and an MCP-shaped call reach the hook, as Claude Code
  runs it (its state, not its settings' text); pi's extension blocking a tool it does not know.
- The hook's time again under `*` in a live session.

## Questions for the reviewer

- Q1: every tool through the hook (`*`), or a list (`Bash|Monitor|Edit|Write|NotebookEdit|mcp__.*`)? `*` costs 32 ms a
  call and sees a new tool; a list costs nothing for Read and misses one.
- Q2: owners of a tool by the config's `guard.tools` - and for the first project, which roles own its host's tools,
  Chrome's and Claude Docs'?
- Q3: an unknown Claude Code tool refused (fail closed, like pi) or let through?
- Q4: the in-place edit rule for every role, or only those whose brief says the Edit tool? And a guarded tree's every
  file, or only a file git tracks?

## Files

- mishmeret/role_guard.py: `check()` - Monitor, `guard.tools`, the unknown tool, the in-place edit rule.
- mishmeret/config.py: `guard.tools` (OPTIONAL).
- mishmeret/setup_project.py: the matcher it writes.
- README.md: "The guard alone" and the guard's sections - the tools it judges and its costs; LESSONS.md unchanged.
- tests/test_guard.py, tests/test_setup_project.py, tests/test_config.py.
- Not this branch's: `.claude/settings.json` and the guard-measure skill's `rules.py` (the operator's lane, the new
  rules placed there); the first project's settings and `guard.tools` (its own, at its pin bump).

## Tests

Each rule's refused and let-through forms on placeholder paths - Monitor's command as Bash's, a tool's owner and
another role, an unknown tool both ways, each in-place form refused in a guarded tree and let through in a scratch
folder - each shown red with its rule taken out; setup_project.py's matcher; the config's field read and refused when
malformed.
