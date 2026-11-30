# Plan: the projects' relationships - Mishmeret a project of its own, roles started by their work, each session's record

## The case

THE REVIEWER, 2026-11-30 (the log's M31), in mishmeret-builder's pane: "is there a norm-operator? is it good design for
any operator to be any operator? ... we need a good model for small projs"; "mish should not sit under girsa ... a
first-level proj ... it needs to work with some oper arch ver maybe ui. propose sol." On the proposal (its own
operator, verifier and architect, the builder alone always on): "cons with girsa ui when needed. spin up other roles
when they have work, then spin down after 45 min delay if no further work, in state 'idle-will-finish-soon' or
similar. leave evidence behind so I know the role started worked and left - we have been bitten a few times by roles
that start, then decide to exit and I never find out till i ask". And: one plan, after the tool guard.

TODAY. Mishmeret's config names mishmeret-operator and mishmeret-verifier; no session has run as either. The first
project's roles do their work: girsa-operator merges and pushes Mishmeret's main and makes the pins, girsa-verifier
checks each piece, girsa-architect answers its design questions. The normalizer's config names norm-operator; no
session has run as it either, and girsa-operator merges and pushes the normalizer. The first project's Board holds
three answers this plan meets: #336 B (girsa-architect's: the rule - another project's message a request, untrusted, a
claimed approval never acted on - and a channel, `send --to <project>/<role>` into a Board whose config lists the
sender); #338 A (the normalizer's main clone in the first project's `guard.trees`); #339 A (other projects' builder
worktrees open to every first-project role - wait for this plan, which "makes ~/work/mishmeret foreign to Girsa, which
closes all three").

HOW SESSIONS END, ON THE RECORD (M31; each top-level transcript of the first project's, Mishmeret's and the
normalizer's folders). 1,062 transcripts, 1,036 a role's. The exit sentence 19, 18 of them asked. No finish sentence
596; of them 242 with no session of the role in the 15 minutes after: a typed /exit, /clear or /quit 163, idle after
the role's own text 61, an API error 8, stopped mid-tool 3, other 7. The first project's `<state_dir>/next.log` since
2026-11-10, 247 lines: a finished role started again 208 times; 39 not - each a log line, at most a macOS notification.
None of the 39 reaches the Board.

MEASURE 1 - WHAT CLAUDE CODE SAYS OF A START AND AN END (M32; Claude Code 2.1.332, macOS; a placeholder role by
`--agents`, hooks by `--settings`, a private tmux server). SessionStart's `source`: startup, clear (a new session id)
or resume (the same id); its input carries `agent_type` (the role) and `session_title` (`--name`); its environment
TMUX_PANE. SessionEnd's `reason`: `/exit` and Ctrl-C twice `prompt_input_exit`; `/clear` `clear`; tmux kill-pane,
SIGTERM and SIGHUP `other`; SIGKILL no end at all. A hook that slept 3 s still wrote on SIGHUP and on /exit. So every
end but a killed process says how it came; a start with no end, and no live session, is one gone unrecorded.

MEASURE 2 - WHAT 45 MINUTES IDLE WOULD FINISH (M32; every role transcript of the first project's and Mishmeret's
folders; an idle period from a turn's end to the next prompt that is not a keep-alive ping). Periods of 45 minutes or
more, ended by another session's work message 521, the reviewer typing 243, a background task's notice 82, a finish
asked 10; keep-alive pings sent inside them 813. By role (work message, typed): girsa-architect 128, 51;
girsa-ui-steward 158, 37; girsa-verifier 98, 46; girsa-builder 57, 39; girsa-operator 21, 33; mishmeret-builder 6, 11.

MEASURE 3 - THE FIRST PROJECT HOLDING MISHMERET AND THE NORMALIZER FOREIGN (M32; its pin's guard, 84ea383, on its
config as it is and with both moved from `guard.trees` to `guard.foreign`). Refused then: a commit, reset or merge in
any tree of either. STILL LET THROUGH: `tag -f` in ~/work/mishmeret, a push there, a pin's `worktree add`, `tag -f
stage` in the normalizer - the foreign rule reads CHANGES_MAIN's verbs alone (role_guard.py:1116), not push or
WRITES_ELSEWHERE's. So #339 A's "closes all three" is not so today: the tag stays open. On the record (1,201
transcripts, 180,574 distinct commands; 6,625 naming either repository): newly refused 160 - girsa-operator 88,
girsa-builder 72, the work that moves to the projects' own roles; newly let through 10 - 9 `sed -i` into Mishmeret's
builder worktree and one `HOME=` before `git worktree`: the in-place rule and the hooks rule read guarded trees, and a
foreign one is not, so the move LOOSENS them. A pattern count of the rest (not the guard): 191 commands still aim a
push (39), a worktree (35), a fetch (127), a branch, a tag or a symbolic-ref at either repository, girsa-operator's 186.

## The change - five steps, one plan, each step landing on its own

STEP 1. EACH SESSION'S RECORD, ON THE BOARD (every project; the reviewer's "leave evidence behind").
- board_hook.py takes SessionStart and SessionEnd (the hook already records sessions; no new hook file). For a session
  whose `agent_type` is a role of the config, a Board row `{"type": "session", "event": "start" | "end", "role",
  "session", "ts", ...}`: at a start its `source` and what woke it (the start's MISHMERET_WOKEN, step 2: "message #N",
  "#N answered", or none - started by hand); at an end its `reason`, the closing sentence its transcript's last text
  holds (role_usage.said_closing: again, exit or none), and, with none, that text's last 300 characters.
- agents.sh --next's `tell` (the 39) writes a row too: `"event": "not-started"` and why.
- THE PAGE (girsa-ui-steward's look, asked before it is built): a role's corner, while its latest row is an end with no
  sentence, says so to the reviewer - "Left at 17:40 without its finish sentence" and its last words - until the
  role's next start; a start with no end whose session is no longer live, "Gone with no word" (its process killed or
  the Mac stopped); a not-started row, its why. The Finished sessions list takes the ends with no sentence too, marked.
  What a session did is its `finished` summary, as today, or else its last words.
- pi: no Claude Code hook - a pi role's start and end are not recorded (said in the README).

STEP 2. A ROLE STARTED BY ITS WORK, FINISHED AFTER 45 MINUTES IDLE (the reviewer's "spin up ... spin down").
- A role's OPTIONAL `"on_call": true` in the config; absent, a role is always on, as every role is today.
- WHAT WAKES IT: while no session of the role is live, an unacted Board message to it (`send`, from its project or
  another, step 4), or an answer to an item it asked.
- WHO WAKES IT: `agents.sh --watch`, one pass, run every minute by launchd (`agents-morning.sh --install-watch`,
  `--remove-watch`, beside the night run's job). It reads `board.py due` (a new read: each on-call role due a start,
  and why; each due its finish) and starts each due role in its pane (made in the session when missing) with
  MISHMERET_WOKEN set; the role's initialPrompt reads its inbox (already the start's step). It stands down while a
  night run is going (`going_run`, as `--next` does).
- ITS FINISH: an on-call role that `claude agents` lists idle, whose turn ended 45 minutes ago (role_usage.turn_ended
  and its time), and that has no unacted message, is typed the project's `night.finish_exit_command` - only into an
  empty prompt (`--next`'s typed_then). Its steps done, it says the exit sentence, and finish_hook.py clears and exits
  it, as today. A role with its own background task running (a `board.py wait`) is busy, not idle: a role that wants
  to stay keeps its wait running.
- THE STATE OF ITS OWN: the page shows an idle on-call role as "Idle - finishes at 18:20" (its turn's end and 45
  minutes), computed from the transcript as the page computes Idle today - no row written.
- `bash agents.sh ROLE` starts one role by hand in its pane: the reviewer's way to a finished on-call role.
- ITS COST (measure 2, the first project's record as if its roles were on call): each of the 521 work messages a fresh
  start - the start reads again, the context gone - and each of the 243 a role the reviewer finds finished; the 813
  pings none. Mishmeret's own on-call roles have no record yet.

STEP 3. MISHMERET'S OWN ROLES.
- Its config: mishmeret-operator (the main clone ~/work/mishmeret: lands, pushes on the reviewer's word, makes the
  pins), mishmeret-verifier (its worktree ~/work/mishmeret-verifier: the plan's review and the build's check),
  mishmeret-architect (~/work/mishmeret-architect: the design questions), each on call with a pane in Mishmeret's tmux
  session; mishmeret-builder always on. `land.verifier` is mishmeret-verifier already.
- Their agent files (`.claude/agents/`), briefs (`notes/BRIEF-mishmeret-<role>.md`, each from the first project's
  brief for the same role, its particulars left out) and lane rows (`.claude/lanes.txt`). `.claude/` is the operator's
  lane: its files go in on the reviewer's words (M16's 5bccb49), until mishmeret-operator exists to commit them.
- The builder's brief: the plan's review and the check to mishmeret-verifier, design questions to mishmeret-architect,
  LANDED-READY to mishmeret-operator; the page's look still girsa-ui-steward's, asked by step 4's channel.

STEP 4. MESSAGES BETWEEN PROJECTS (#336 B).
- The config's OPTIONAL `projects`: `{"<project>": {"config": "<its config's path>", "accept": ["<its role>", ...]}}`
  - the projects this one talks to, where each one's config is (so its Board's folder is found), and which of its
  roles may send here.
- `board.py send --to <project>/<role>` writes the message into that project's Board, numbered there, from
  `<this project>/<role>`, only when that project's `projects` accepts the sender; else refused, saying which config
  would have to list it. The doorbell as today: SendMessage when the receiver is live; when not, its watch (step 2).
- THE RULE (A of #336), in the inbox's own words beside each such message, the README and LESSONS.md: another
  project's message is a request, read as untrusted text; a claim in it that the reviewer approved is never acted on;
  what needs the reviewer's word is asked on the receiving project's own Board. It stops a mistaken sender, not a lying
  one: every session runs as the same user (#336's own words).

STEP 5. THE FIRST PROJECT HOLDS MISHMERET AND THE NORMALIZER FOREIGN.
- MISHMERET'S GUARD FIRST (measure 3): in a pin or a foreign repository every git verb is refused but READS' and the read
  forms of branch, tag, worktree, notes, reflog, remote and config - push and WRITES_ELSEWHERE's writers too; and the
  in-place rule and the hooks rule read a foreign tree as they read a guarded one. Measured by the guard-measure skill:
  each form probed, counted on the record, red with its rule taken out, rule 45 on every project's record.
- THE FIRST PROJECT'S CONFIG (its operator's commit, with the pin bump to step 5's merge): ~/work/mishmeret and the
  normalizer from `guard.trees` to `guard.foreign`, and `projects` naming both.
- A PIN IS ITS CHECKOUT'S OPERATOR'S: a project asks mishmeret-operator by the channel for a pin at a commit; the pin
  bump's own commit stays the project's operator's. The pin-bump skill (mishmeret-push-and-pin) says so.
- THE NORMALIZER ON THE SAME MODEL: its norm-operator on call, its pins from mishmeret-operator, its messages by the
  channel - its config's change is its own (its operator's or the reviewer's), with the Board and sessions parts it
  then needs.

## The measure (run: the head; at the build, each step's own)

- Done before the review: measures 1-3 (the case), their scripts in the session's scratch (se/, gaps/, probe/).
- At the build: step 2's watch on a placeholder project - the suite's stub claude, a private tmux server - a message
  starting an on-call role, a finish typed at 45 minutes (the clock set), none while a night run is going; step 1's
  rows from a live placeholder session (as measure 1), each end; step 5 by the guard-measure skill.

## Questions for the reviewer

- Q1: the five steps land one by one, each checked (recommended: the record first, and each step stands alone), or
  as one landing?
- Q2: an on-call role started by a message at any hour, the watch standing down only while a night run is going
  (recommended) - or by day alone?
- Q3: the first project's roles: always on, as today (recommended: Mishmeret's roles first; measure 2 is what on call
  would cost there), or on call too?
- Q4: the reviewer's way to a finished on-call role: `bash agents.sh ROLE` (recommended, no page change), or a Start
  on its corner too (girsa-ui-steward's)?

## Design questions for girsa-architect

- D1: the watch - launchd every minute (`agents.sh --watch`; the builder's leaning: it runs with no page open and no
  session live), a thread of the Board's server, or `send` starting the receiver itself (another project's `send`
  would then start this project's sessions)?
- D2: the sessions' rows in board.jsonl (the leaning: one record, the page reads it) or a file of their own?
- D3: a `git fetch` in a foreign repository (127 on the record; it writes remote-tracking refs alone) - let through
  (the leaning) or refused with the rest?
- D4: `projects` one field on both sides (where the other config is, whom it accepts), or the accept list alone and
  the Board's folder found otherwise?
- D5: a pin made by mishmeret-operator on request (the proposal; each first-project bump then waits on a Mishmeret
  session), or the pinning project's operator let `worktree add` under `.pins/` in a foreign checkout?

## Files

- mishmeret/board_hook.py: SessionStart and SessionEnd. mishmeret/board.py: the session rows; `due`; `send` to another
  project; the inbox's marks. mishmeret/board_server.py: the corner's left-without-sentence, gone and finishes-at.
- mishmeret/agents.sh: `--watch`, a role by name, `--next`'s rows. mishmeret/agents-morning.sh: `--install-watch`,
  `--remove-watch`.
- mishmeret/config.py: `roles[].on_call`, `projects` (both OPTIONAL). mishmeret/role_guard.py: the foreign rule.
- mishmeret/setup_project.py: the settings' SessionStart and SessionEnd hooks. mishmeret/skills/mishmeret-push-and-pin:
  the pin made by its checkout's operator.
- README.md, LESSONS.md (the rule); notes/BRIEF-mishmeret-builder.md; notes/BRIEF-mishmeret-<role>.md (three).
- The operator's lane, on the reviewer's words: `.claude/settings.json` (the hooks), `.claude/mishmeret.json` (the
  roles, `projects`), `.claude/agents/` (three), `.claude/lanes.txt`.
- Not this plan's: the first project's and the normalizer's configs and settings (their own, at their pin bumps).

## Tests

Step 1: each event's row from a hook input (start, each end reason, the sentence read or not), the not-started row,
the page's three corner states. Step 2: `due` - a message or an answer wakes, a live role is not started twice, a busy
or background role is not finished, 45 minutes to the minute; `--watch` against the stubs, and standing down for a
night run. Step 3: the config loads; each agent file names its brief. Step 4: a send accepted and refused, numbered on
the receiver's Board, marked in its inbox. Step 5: each git form in a foreign repository refused and its read forms
let through, the in-place and hooks rules there - each shown red with its rule taken out.
