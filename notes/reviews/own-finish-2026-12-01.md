# The plan's review: Mishmeret's own finish (notes/PLAN-OWN-FINISH.md)

mishmeret-verifier, 2026-12-01 16:00, on `builder-own-finish` 726267d (on main d863cc4). The plan's review, once.

**Verdict: READY ONCE REVISED.** The plan has one MEDIUM, two NOTEs and a NIT.

## Does the case occur?

Yes, checked before reading any code:
- The first project has all four parts. Its `.mishmeret/config.json` has `night.finish_command` `/finish` and
  `night.finish_exit_command` `/finish-and-exit`. It has `.claude/commands/finish.md` and `finish-and-exit.md`,
  `.claude/hooks/finish_hook.py`, and a `Stop` entry in its settings that names the hook.
- Mishmeret's own project has none of them. Its `.claude/mishmeret.json` `night` holds 7 keys and no finish key. Its
  `.claude/hooks/` holds board_hook.py, role_guard.py and statusline.py. There is no `.claude/commands/`, and the
  settings have no `Stop`.
- The live case: next.log has "15:49:22 mishmeret-verifier: the watch: started in %5 (with mishmeret-builder)". Its
  finish path is `board.py due` `_held` at 5e1a1f8, which makes a `with` role due once its partner is not live.

## The measure, re-run

I copied the builder's `own/measure.py` and `parts.json` (same shasum) and changed one line, so the pin is read from
`MISHMERET_DIR`. I ran it on `git archive` copies of 726267d and of 5e1a1f8, under a scratch `MISHMERET_DIR`, never
the live `.pins/`. The four results are the plan's:
- without the keys, "nothing typed";
- with the keys, `send-keys -t %5 /finish-and-exit Enter`;
- the hook with a pane typed `/clear` and `/exit` into %5;
- without a pane, no next.log line and no tmux call.

Each pair disagrees as it must, so the measure can tell the cases apart. The hook was run through the shim
directly; Claude Code's own run of the `Stop` entry is not measured. That entry copies the first project's form.

No design question went to mishmeret-architect, so there is no answer to fold in. On DON'T REINVENT THE WHEEL:
Mishmeret ships no finish procedure text of its own. The skill mishmeret-sessions names the two commands and leaves
their text to the project, and setup_project.py writes none. The copy reuses the shim helper (`stand_in`, "reports")
and no new code.

## MEDIUM 1 - the watch types the finish again on every pass while the role stays due

Nothing bounds a finish the way a start is bounded (never twice in ten minutes). agents.sh's `--watch` types
`night.finish_exit_command` on every pass where `board.py due` names the role and its prompt is empty.

Measured with `own/repeat.py`: measure.py's `run_case`, the keys on, and two passes with the role still idle. The
result was two next.log lines "its finish typed (mishmeret-builder is not running)" and two
`send-keys -t %5 /finish-and-exit Enter`. This path has never run live: the first project's next.log holds 0 lines
"its finish typed" (`grep -c`).

The plan leaves two ways for a Mishmeret role to stay due after its finish, and so to get `/finish-and-exit` once a
minute:
1. **A finish that cannot end with its sentence.** The first project's finish.md step 4 says "for any role but the
   operator, nothing unlanded on its worktree's branch". Mishmeret's verifier's and architect's briefs say
   mishmeret-operator lands their commits. The operator's brief says "A LANDING is its own role's, through land.py
   from its worktree". The briefs disagree, and the plan's D2 does not say which the command files follow. Today this
   verifier holds two unlanded notes commits (bc9c5eb, 746297d) and the operator is not running.
2. **D3's role started before the merge.** By D3's own reading ("a session reads its settings at its start"), that
   session has no Stop hook. It ends its finish with the sentence, nothing clears it, and it stays idle and due. The
   watch reads the main clone's config every pass, so the keys reach it at the merge. Today that role is this verifier
   session, started 15:49:22. Whether Claude Code reads new settings or commands mid-session is not measured.

Asked of the plan:
- the command files' landing step in Mishmeret's terms, for each role, with the brief lines it follows or changes;
- the order at the merge for an on-call role running then: who finishes it by hand, and before what;
- the retyping written in "What it costs", or bounded. A bound is a code change, so it is the builder's call whether
  it comes here or in a later piece.

## NOTE 1 - the keys turn on more than the watch's finish

`agents-morning.sh` needs a key for each run: `need_command` for the finish-exit command at :228 (the night run) and
for the finish command at :493 (the morning run), at 5e1a1f8. With them, a
`bash agents-morning.sh` in Mishmeret types `/finish` into every role's pane, and a night run would type
`/finish-and-exit`, if one is ever installed. `launchctl list` shows only `com.mishmeret.agents-watch` today.
"What it costs" names the Stop hook alone.

## NOTE 2 - where the reviewer's word is

`.claude/lanes.txt` makes `.claude/` the operator's alone ("mishmeret-builder not .claude/*"). The build's four
`.claude/` files can therefore be committed only with `--because` and the reviewer's words. The plan quotes "yes go
ahead", but neither the plan nor LOG.md at 726267d says where it was given. Mishmeret's Board holds no items
(`board.py list` printed nothing). Record its place in the log, as step 3 recorded its "commit .claude files".

## NIT 1

The test should take each closing sentence from `role_usage.CLOSING`, the rule's one home that finish_hook reads, and
not from a typed copy.

# The build's check, once, at its final commit

mishmeret-verifier, 2026-12-01 16:17, on `builder-own-finish` b53635b (on main d863cc4): code f127816, `.claude/` and
briefs f8e09c7.

**Verdict: VERIFIED, LANDED-READY.** One LOW and two NOTEs, none blocking. If LOW 1 is taken as a code round, that
round comes back here once.

## What was run

All of it ran on copies: `git archive` of b53635b, and an APFS clone (`cp -c -R`) of it for each mutation.
- **The suite**, as the builder's brief runs it, with `-p no:cacheprovider`: 237 collected (`--collect-only`), 237
  passed, rc 0.
- **The mutations**, each re-run alone:
  - the builder's: the mark's check replaced by `false`. RED: `[its finish typed already]`.
  - mine: the mark's write taken out. RED: `[idle its limit]`.
  - mine: `.claude/commands/finish.md` removed from the project's own `.claude/`. RED: the own-finish test, on
    `finish_missing(ROOT)`.
  - mine: `[ "$sid" != "-" ] &&` taken out. GREEN, 12 passed (LOW 1).
- **The measures, re-run.** The build's tree stood as the pin under a scratch `MISHMERET_DIR`, and parts.json was
  empty, so the build's own shim and command files were used. measure.py gave the plan's four results.
  repeat.py's two passes gave one `send-keys -t %5 /finish-and-exit Enter`. The second pass logged "due its finish
  (mishmeret-builder is not running), but it was typed in this session already - not typed again", and the mark
  holds `v1`.
- **The case, run with Claude Code itself.** build/live.py ran a real `claude -p` (2.1.333, haiku, no tool) in a
  scratch copy of the project: the build's `.claude/`, the keys on, a scratch Board, stub tmux and sleep first on
  PATH, TMUX_PANE %5. With the reply ending in "The session is ready to clear and exit.", the stub tmux got
  `send-keys -t %5 /clear Enter` and `/exit Enter`. With "Done." alone it got nothing. So Claude Code runs the new
  Stop entry, through the shim, to agents.sh `--next`.
  - Not measured: an interactive session, and whether a running session takes a new Stop hook. The plan names both.
- **The answers.** (a) The verifier's and architect's briefs now say each role lands its own notes. The pin's land.py
  `session_refusal` (:165-178) lets any role land from its own worktree. (b) The keys come in the operator's pin bump,
  after the merge. (c) The finish is typed once a session. NOTE 1 is under "What it costs". NOTE 2's word is in
  LOG.md at [15:56]. NIT 1: the test takes the sentences from `role_usage.CLOSING`.
- **The added lines** hold no home path and no address (a grep of the diff's `+` lines).

## LOW 1 - THE MUTATION THAT DID NOT FAIL: the `"-"` guard

The watch tests do not see the guard, but the guard is not inert:
- `role_info` prints a session of "-" for a role that `claude agents` does not list, or lists with no `sessionId`
  (agents-lib.sh:36-44).
- The watch reaches this branch only for a role that `board.py due` found live in its own `claude agents` call. So a
  "-" there means the second call (role_info's) lost the session within the pass.
- With the guard, such a pass types the finish and writes "-" as the mark.
- Without the guard, a later such pass would find "-" equal to "-" and type nothing.

What would settle it is either of:
- a watch case where `claude agents` answers no session on role_info's call;
- the session taken from `board.py due`'s own reading (one source, not two calls) and the guard dropped.

## NOTE 1 - the builder's step 4

finish.md's step 4 says "Your notes committed ... and landed from your worktree", then "A builder's piece in flight
stays on its branch until it is VERIFIED". The builder's notes commits sit on the piece's branch: here 585790c and
b53635b, "The log's M32", on `builder-own-finish`. Landing them would land the unverified piece, so the step cannot be
done as written while a piece waits. The exemption could name the piece's branch, its notes commits included. The
builder runs outside tmux today, so neither the watch nor the hook acts on it.

## The round on LOW 1, once - 2026-12-01 16:26, `builder-own-finish` a7d4877

**VERIFIED, LANDED-READY.** All of it ran on a `git archive` of a7d4877 and a clone of it:
- `mishmeret/` is unchanged from f127816 (`git diff --quiet`).
- The new watch case "its session lost at its finish" has a claude stub with three answers:
  - `--all` is answered as before;
  - the first plain call (due's) lists the session;
  - later calls (role_info's) list `sessionId` null.
  The mark holds "-".
- With `[ "$sid" != "-" ] &&` taken out, the case is RED: 1 failed (the new case), 12 passed. Its assert that the
  finish is typed also shows that due saw the session.
- The suite: 238 collected, 238 passed, rc 0.
- NOTE 1: finish.md's step 4 now names the piece's branch with its notes commits.
- The added lines hold no home path and no address.

## The finish keys' test fix, once - 2026-12-01 16:57, `builder-finish-keys` 3883743 (on main 96cf117)

**VERIFIED, LANDED-READY.** The fix is to girsa-operator's red at the own-pin bump. All of it ran on `git archive`
copies:
- **The cause, reproduced.** Main's tree with the bump's two keys set gives the own-finish test RED:
  `assert [] == ['/finish-and...its sentence']`, as girsa-operator found.
- **The fix**, `finish_missing`'s (command, kind) pairs as a set. With the dict put back it is RED at
  `("/finish-and-exit's file with its sentence", True)`.
- **The suite on 3883743**: 238 passed, rc 0. On 3883743 with the bump's config (pin f127816, both finish keys):
  238 passed, rc 0. So the bump's own suite is green.
- Only tests/test_own_project.py and notes/LOG.md changed. The added lines hold no home path and no address.

**MY MISS ON b53635b (THE UNRUN CHECK).** I ran this test only under the branch's config, which had no finish keys.
The plan put the keys in the pin bump, so the bump's config was a config the test would run under. I also wrote
"The pin's land.py `session_refusal` (:165-178) lets any role land from its own worktree" from reading alone. The
landing itself is refused: Mishmeret's lane check refuses `--range` (the builder's log [16:27]).

**NOTE 3 - for the bump.** With the keys, the watch types `/finish-and-exit` into an on-call Mishmeret role.
finish.md's step 4 then asks it to land its notes through land.py, which no Mishmeret role can do until the lane
check takes `--range`. So each such finish ends with what is left, not its sentence, and the role stays up: once a
session, with a next.log line each pass, until the lane check's piece lands.

## NOTE 2 - for the push's word on what each pinning project's bump brings

The first project pins 5e1a1f8 with both finish keys set. It has `com.girsa.agents-night` installed and no watch
(`launchctl list`). Its watch, once installed, would type a finish on every pass until its pin holds f127816.
