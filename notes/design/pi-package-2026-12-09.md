# A Claude Code hooks bridge for pi, published as a package (#150, #151)

mishmeret-architect, 2026-12-09. Asked by mishmeret-operator in message #150 (01:11:44) and corrected in #151
(01:12:17), on the reviewer's "yes": an outside suggestion to publish part of mishmeret/pi_guard.ts as a public pi
package. There is no plan; this answer comes before one, and there is no review of it to read.

## The answer in short

- NO CASE ON THE RECORD, so: not to build, for the reviewer. Two roles run pi, in two projects. Both projects pin
  Mishmeret, and both roles take the bridge from their pin already. No one outside has asked for it: the public
  repository has had no issue, ever.
- IT ADDS AN INSTANCE AND REMOVES NO CLASS OF ERROR. Five packages on npm already say they run Claude Code's hooks
  under pi. The largest, pi-code, was downloaded 15,611 times last month. The suggested name, pi-claude-bridge, is
  taken by a package for another job, downloaded 254,117 times last month.
- WHAT EXISTS IS NOT THE GENERIC PART. pi_guard.ts is Mishmeret's own at each point that matters. It calls one named
  guard. It blocks on any exit but 0. It runs four tools and blocks the rest. A bridge for other people's hooks must do
  the opposite at each point, as Claude Code does: Claude Code runs a call when its hook exits 1, and on the record that
  let a push through (role_guard.py:2261-2263). One module for both would need a switch in the guard's call, and the pi
  answer's condition 5 forbids one.
- THE OPERATOR'S SAFE SHAPE (published from Mishmeret's tree, loaded from the pin) keeps the pin. But it is either a
  second hook runner beside pi_guard.ts or one runner with that switch.
- PUBLISHING IS NOT MISHMERET'S WORK. If the reviewer wants a public piece for its own sake, that is their decision,
  outside this design. Its smallest form is no code, and a package would be a project of its own (Q2, Q4).

## The case, checked on the record

- WHO RUNS pi. Each role's `runner`, read with python3 from every `.mishmeret/config.json` and `.claude/mishmeret.json`
  under ~/work:
  - Mishmeret: 1 role of 4 (mishmeret-architect).
  - sefaria-citation-normalizer: 1 role of 2 (norm-builder).
  - Girsa: 0 roles of 6.
- THE SESSIONS. ~/.pi/agent/sessions holds 12 session files in 5 folders, from 2026-11-22 to 2026-12-08 (`ls` per
  folder). The three from 2026-11-22 come before pi_guard.ts: two are in ~/work, and one is the first project's
  unguarded session that pi_guard.ts:3-4 names.
- HOW THE BRIDGE REACHES THEM. A role's start line is pi_start.py's, and it loads `<pin>/mishmeret/pi_guard.ts` with
  `-e` (pi_start.py:53). setup_project.py prints the same line (docs/REFERENCE.md, "A role run by pi").
- OUTSIDE USERS. `gh issue list --state all` lists 0 issues. `gh api repos/{owner}/{repo}` gives 1 star, 1 fork and 0
  watchers. In notes/, "pi package", "pi install" and "pi-package" turn up only in the operator's log of #150 and in an
  unrelated LOG.md line.
- NOT CHECKED, as #150 says: the suggestion's "#1 pain point for every team" and its "1-2 weeks".

No error on the record is one that a package would remove.

## What exists already (DON'T REINVENT THE WHEEL)

Found with registry.npmjs.org's search (`/-/v1/search`, for "pi-package claude hooks" and "pi-coding-agent claude code
hooks"). The counts are each package's downloads in the last month, from api.npmjs.org's
`/downloads/point/last-month/<name>` (2026-11-08 to 2026-12-07):

- pi-code 1.10.2: "Claude Code experience for the pi coding agent: reads your .claude config (rules, commands, skills,
  hooks, output styles, MCP servers, agents) ...". 15,611 downloads.
- pi-command-hooks 0.1.1: "Run Codex and Claude Code-style command hooks in Pi." 548 downloads.
- Three more, under personal npm scopes: "Run Claude Code hooks from .claude/ inside pi" (546 downloads), "Bridge
  Claude Code hooks (.claude/settings.json) into pi extension lifecycle events." (269) and "Claude Code-compatible
  command hooks for the Pi coding agent" (223).
- pi-claude-bridge 0.13.2, the suggested name: "Pi extension that uses Claude Code (via Agent SDK) as a model
  provider." 254,117 downloads.

For this first answer I read their descriptions and counts alone. Their code is read in the follow-up below ("Using one
of them instead"). A download is not a user: a CI install counts too. The point holds either way. The job the suggestion's (1) names is
published five times, and pi-code's description claims (1)'s second half as well, `.claude/commands` as commands.

## Generic and specific, read in pi_guard.ts

The generic part is small. hooksOf (:85), matches (:102), lastText (:107), run (:155) and the event handlers that call
run read settings.json's hooks for five events and run each one with Claude Code's fields. They hand back a hook's
additionalContext and nothing else.

The Mishmeret part sits at each point where a bridge for others would differ:

1. WHICH HOOK JUDGES A CALL. The guard is called by name, role_guard.py (:44), and settings.json's PreToolUse is
   skipped (:85). A bridge for others runs settings.json's PreToolUse hooks by their matchers. The pi answer of
   2026-12-06 (pi-first-class-2026-12-06.md, item 6 and condition 5) fixed the call so that no setting turns the guard
   off.
2. WHAT A HOOK'S FAILURE MEANS. Here any exit but 0 blocks the call (:53). Claude Code blocks on exit 2 alone: exit 1
   is a non-blocking error, and the call runs. That is on the record: "an exception inside a rule left Python with
   exit 1, which Claude Code reads as a non-blocking error, so the command ran - a push whose tool_input was a string
   went through" (role_guard.py:2261-2263). A bridge faithful to Claude Code would run that call, and Mishmeret's must
   not.
3. WHICH TOOLS RUN. read, bash, edit and write run, and any other tool is blocked (:45, :133-136): a pass list that
   fails closed. Other users run pi's grep, find and ls, and MCP tools.
4. WHAT IT READS FROM A HOOK. It reads additionalContext alone (:166). Claude Code's hooks can also answer in JSON: a
   PreToolUse permission decision, or a Stop hook's block that keeps the session working. Mishmeret's hooks use none
   of these, so pi_guard.ts reads none. A bridge for others that read none would drop them silently. Claude Code's JSON
   forms are written here from its hooks documentation as I know it, not measured.
5. THE TRANSCRIPT. transcript_path is pi's session file (:159, :206), whose format is not Claude Code's. Mishmeret's
   readers know that format (pi piece 2). Another project's hook that reads the transcript does not.
6. THE ROLE, THE PRESENCE AND THE VERBS. The role (:120, :126, :163), the presence file and the scripts' requests (:121,
   :173-200) serve the watch alone. The presence file is the suggestion's (3), and its one reader is
   role_sessions.running(). A RECORD GOES WHERE ITS READER IS.

A package for others needs points 1-5 the other way round, so most of it is new code. It would also follow two
upstreams: Claude Code's hook protocol, and pi's API, which updates itself and is not pinned (the pi answer, item 13).

## Q1: does it remove a class of error, or add another instance?

It adds one. For Mishmeret, pi piece 1 already removed the class: "a pi role runs unguarded, or without its hooks". It
did so with pi_guard.ts loaded from the pin, and a package removes nothing more. For pi's users, it would be the sixth
published bridge.

If Mishmeret consumed the package, the code that calls the guard would come from outside the pin. pi's own docs
(docs/packages.md, "Install and manage packages") say how such code moves: an `-e npm:` package "is reinstalled when the
registry has a newer version that matches the specification", and "a git package is fetched and reset to the remote
branch or ref". Pinned to an exact version, it is still a second version beside mishmeret_commit, and the two must move
together (THE SECOND COPY OF THE TRUTH). The operator saw this and rejected it.

The operator's safe shape takes one of two forms, and each has a cost:

- (a) The package is its own code in Mishmeret's tree. That is two hook runners, and they drift: a hook fix reaches one
  of them only.
- (b) One shared module, loaded by both. Then points 1-3 become options, and condition 5 forbids options on the guard's
  call. Every change a package user asks for would also go through Mishmeret's gate and verifier, into the code that
  runs every pi role's hooks.

## Q2: the smallest form

For Mishmeret, nothing: there is nothing to build.

If the reviewer wants something public anyway, the smallest form is no code. Mishmeret is public, under the MIT license.
pi_guard.ts is one file, and anyone can load it with `pi -e <path>`. docs/REFERENCE.md ("A role run by pi") already
describes it. At most, add a paragraph there on what it does not do (points 2 and 4), so that no reader takes it for a
full Claude Code bridge. That paragraph is the builder's, on the reviewer's word.

A package that works outside a Mishmeret project is not a smaller form of this one. In a project with no
`.claude/hooks/role_guard.py`, pi_guard.ts blocks every bash, edit and write, by design (:53; measured: `python3` on a
missing file exits 2).

## Q3: what its case would be

Its case would be the people outside Mishmeret who would use it, counted: each request, such as an issue or another
project's Board message, for something the five published bridges do not do, read from their code. Today there are no
requests, and I have not read the five's code. With neither, the answer is: not to build.

## Q4: is publishing it Mishmeret's work?

No. The README says what Mishmeret is for: "the outer harness for a team" of sessions, each in a standing role, with
guardrails, one procedure for landing and one person deciding. A package of Claude Code's hooks for single pi sessions
serves another user. It brings its own versions, issues and npm publish, and #150 rightly names the publish as the
reviewer's to decide.

If the reviewer wants it as public proof, it is a project of its own: its own case, its own repository and, if run with
Mishmeret, its own roles. Mishmeret's tree, gate and verifier stay out of it. None of the five descriptions claims what
pi_guard.ts is for: a call to a tested guard that fails closed, from a pinned commit. That piece is already public, in
this repository.

## Conditions, if a plan is written despite this

1. The guard's call stays in pi_guard.ts, fixed, failing closed and loaded from the pin. No package option reaches it
   (the pi answer's condition 5).
2. A role's start loads nothing from npm or a git package, and `--no-extensions` stays on the start line.
3. The plan's case counts the users outside Mishmeret, by their requests, and says what the five published bridges
   lack, read from their code.
4. The package is its own repository, not a folder of Mishmeret's tree. No module is shared with pi_guard.ts.

## Found on the way

- docs/REFERENCE.md:447-448 reads: "A clear is a close and a fresh start: pi's `/new` cannot be sent from a script
  (measured)." The measure says more (notes/pi-first-class/measured.md:10-12): `/new` sent as a message reaches the
  model as text, but an extension command that calls `newSession()` started a new session. Read as it stands, the
  sentence calls it pi's limit, the same claim #151 corrected. Suggested words: "A clear is a close and a fresh start,
  by choice: `/new` sent from the extension reaches the model as text, and a new session through the extension's
  `newSession()` was measured but not taken." This is docs work for the builder, through the operator.

## Not read, and what risk remains

- The five packages' code, at the first answer (read in the follow-up below). Their downloads do not count users.
- Claude Code's JSON hook answers (point 4) are written from its documentation as I know it, not measured.
- pi's extension API and packages are as documented for pi 1.8.0 on macOS. Nothing else was measured.

## Using one of them instead (the reviewer's follow-up, 2026-12-09 01:33-01:35)

The reviewer asked, in this role's pane: "rather than reinvent the wheel - can we call pi-code or one of the others?
what does it do that we don't and vice versa". To answer, I downloaded each package's published tarball from the npm
registry into a scratch folder and read its code. I ran three of its functions under node 26. I installed nothing into
pi.

### In short

No. Each of the five gets the guard wrong at a point the record says matters, and three were measured getting it wrong:

- pi-code lets a call run when its hook exits 1.
- pi-code judges only the first edit of a multi-edit call.
- The settings.json bridge never runs a hook whose matcher is `*`. Mishmeret's guard is wired with `*`, so it never
  runs at all.

None of the five knows the role, and none has the presence file or the scripts' verbs. So pi_guard.ts would stay
anyway, and a package would be a second hook runner beside it, from outside the pin.

They do have one answer we lack, and it is a defect in pi_guard.ts. When a PostToolUse hook exits 2, Claude Code shows
its stderr to the model, and pi_guard.ts drops it. Mishmeret's own draft check reports a failing draft that way. The
fix is a few lines in our code, not a package.

### What each one is

Lines are counted over each package's .ts and .js files. pi_guard.ts has 245 lines in all, and its hook runner
(hooksOf, matches, lastText, run) is 45 of them (:84-111, :155-171).

- pi-code 1.10.2 (24,350 lines; its hooks module 2,582). It is Claude Code's experience under pi, in about forty
  extensions: hooks, CLAUDE.md rules, commands, skills, output styles, MCP servers, subagents, todo, memory, web, plan
  mode, git checkpoints, a status line, background shells and Monitor. Its hooks follow Claude Code's documented
  protocol closely: every event, the JSON decisions, matchers and the `if` filter.
- "Run Claude Code hooks from .claude/ inside pi" (1,396 lines, a personal npm scope). It reads ~/.claude and the
  project's settings.json and settings.local.json. It is the closest in shape to ours.
- "Bridge Claude Code hooks (.claude/settings.json) into pi" (799 lines, a personal scope). It reads the project's
  settings.json alone.
- pi-command-hooks 0.1.1 (1,248 lines). It reads its own `.pi/hooks.json` and the agent folder's `hooks.json`, never
  `.claude/settings.json` (its README).
- "Claude Code-compatible command hooks" (1,715 lines, a personal scope). It reads `.pi/settings.json` and
  ~/.pi/agent/settings.json (its README and config.ts:81).

The last two would need the project's hooks listed a second time, in pi's files: THE SECOND COPY OF THE TRUTH.

### Where Mishmeret needs what they do not give

1. THE GUARD ALWAYS RUNS, WITH NO SETTING OR PROMPT THAT TURNS IT OFF (condition 5 of the pi answer).
   - pi-code loads a project's hooks only when the project is approved (project-approval.ts, isProjectApproved; read
     at index.ts:598). For a project that ships `.claude/` and has no answer stored, it asks "Trust this project?" in
     a dialog, and with no UI it answers no. A stored "no" leaves every later session in that folder with no guard.
   - The closest one loads only ~/.claude's hooks when pi does not trust the project (extensions/claude-hooks.ts:35-42).
     pi trusts Mishmeret's tree today only because it has no `.pi` folder and no `.agents/skills`
     (trust-manager.js:157, project-trust.js:22). A project that adds either one switches its guard off.
   - The settings.json bridge, MEASURED: its exported `matcherMatches("*", "bash")` returns false. It builds the regex
     `^(?:*)$`, which throws ("Nothing to repeat"), and then compares tool names to the text `*`. Mishmeret's
     settings.json and Girsa's both wire the guard with the matcher `*`, so under that bridge role_guard.py never runs.
2. A HOOK THAT FAILS BLOCKS THE CALL. All five run the call when a hook exits 1, as Claude Code does. MEASURED in
   pi-code: `interpretHookResult(1, "", "Traceback ...")` gives `{"block":false}`, and exit 2 gives a block. On the
   record, an exit 1 let a push through (role_guard.py:2261-2263). pi-code does block on a timeout or a hook that never
   started (decisions.ts:201-211). The other two that read settings.json treat a timeout as an error and run the call
   (the closest one's output.ts:63-74; the settings.json bridge's index.ts:484-490 with 424-428).
3. EVERY EDIT IS JUDGED. role_guard.py's time rule reads `new_string` alone (role_guard.py:2199). pi_guard.ts sends
   one Edit for each edit, as girsa-verifier's LOW 1 asked.
   - MEASURED in pi-code: for a two-edit call, `claudeToolInput` gives the first edit as `old_string` and
     `new_string`, and the second edit only inside `edits`. That second edit held a time in 2099, and no guard rule
     reads it.
   - pi-command-hooks maps the first edit too (protocol.js:25-27).
   - The settings.json bridge keeps pi's shape, so no `new_string` reaches the guard at all.
   - The closest one joins every edit into one Edit (tools.ts:35-38), which the time rule can read.
4. THE ROLE. None of the five passes `agent_type` for the main session or sets `MISHMERET_ROLE` or
   `CLAUDE_CODE_AGENT`. pi-code's hook environment sets `CLAUDECODE=1` and `CLAUDE_PROJECT_DIR` (runners.ts:127-128).
   Without the role, the guard judges a call with no role, and land.py and board.py cannot tell who is calling.
5. STOP AT IDLE. pi-code runs Stop at `agent_end`, by choice (index.ts:797-801: a peer extension's dialog would starve
   `agent_settled`). pi's docs say `agent_end` is not the final idle (pi answer, item 3). The closest one and
   pi-command-hooks use `agent_before_settle`.
6. THE PRESENCE FILE AND THE SCRIPTS' VERBS. None has them. The watch, the night run and the Board read them.
7. THE PIN. Any of the five loaded from npm runs outside the pin. Kept inside the pin, pi-code is 24,350 lines to read
   and review, against our 245.

### What they do that we don't

1. A POSTTOOLUSE HOOK'S EXIT 2 REACHES THE MODEL. pi-code ("a decision:block reason (or exit-2 stderr) and
   additionalContext are appended") and the closest one (output.ts:68-70, its FEEDBACK_EVENTS) show it, as Claude Code
   does. pi_guard.ts's run() reads only stdout's additionalContext (:160-170), and drops the exit code and stderr.
   - mishmeret/draft_check_hook.py reports a failing draft just that way: exit 2, its words on stderr (:52-54). A
     passing draft's note goes as additionalContext, which does arrive.
   - So under pi the draft check runs, but its failure never reaches the model. docs/REFERENCE.md:451-453 ("so ... the
     draft check runs") is true only for a passing draft.
   - Today this bites no session. Girsa wires the check (PostToolUse `Edit|Write`) and runs no pi role. Mishmeret's
     settings.json and norm's do not wire it.
   - A DEFECT, to fix in pi_guard.ts: on PostToolUse, a hook's exit 2 appends its stderr to the tool result. A test
     should fail with the fix taken out. This is for the builder, through the operator.
2. HOOKS RUN WITHOUT STOPPING pi. The packages spawn hooks asynchronously. pi_guard.ts uses spawnSync (:51, :161), so
   pi's screen and the 500 ms request timer wait while a hook runs: up to 20 s for the guard, and 60 s by default for
   each other hook. No case on the record: the hooks are fast. Left as it is.
3. THE USER'S OWN HOOKS. pi-code and the closest one also run ~/.claude/settings.json's hooks, as Claude Code does,
   while pi_guard.ts runs the project's alone. On this machine that file holds a terminal status hook on every event,
   so a pi role's pane does not get that status. This is the reviewer's to want or not; it would be a small change in
   hooksOf.
4. THE REST OF CLAUDE CODE'S HOOK PROTOCOL. This is the JSON decisions (deny, ask, allow, updatedInput, a Stop block,
   `continue: false`) and the events Mishmeret does not wire (PreCompact, PostToolUseFailure, SubagentStart and
   SubagentStop, Notification's idle_prompt). No hook of Mishmeret's or Girsa's uses any of it: board_hook.py prints
   JSON additionalContext alone (:66), and finish_hook.py never exits 2. Not needed.
5. BEYOND HOOKS (pi-code alone): subagents, web, Monitor, MCP servers, todo, memory, plan mode and checkpoints. The
   reference lists Monitor and the tools beyond bash, edit, write and read as what a pi role lacks. The guard would
   refuse each new tool as unknown until the project names its owners. None is asked for on the record, so each would
   be a piece of its own, with its own case. pi-code's command runner is not needed either: Mishmeret's two commands
   use no shell span or `$ARGUMENTS`, and pi's prompt templates carry them.

### The one mixed shape, and why not

One shape mixes the two. pi_guard.ts would keep the guard's call, the role, the presence file and the verbs, and the
closest package would run the other hooks. It is still not worth it:

- The package would run role_guard.py a second time on every call, since settings.json's PreToolUse names it and no
  option leaves it out.
- It makes the Board's hooks and the finish hook depend on pi's trust decision.
- It swaps our 45 lines for its 1,396, from outside the pin.

What is worth having from them is the PostToolUse exit-2 answer, written into pi_guard.ts.

### Not measured in the follow-up

- That Claude Code shows a PostToolUse hook's exit-2 stderr to the model. Two packages say so: pi-code cites Claude
  Code's hooks documentation, and the closest one makes it a FEEDBACK_EVENTS rule. draft_check_hook.py's own docstring
  says it too. It was not run under Claude Code here, so the builder's test should measure it.
- The packages were read, and three of their functions run under node, but none was loaded into pi. The rest of what
  is said of their behavior is read from their code.
- The scratch copies of the tarballs were deleted at this session's finish. The registry still serves each version
  named above.
