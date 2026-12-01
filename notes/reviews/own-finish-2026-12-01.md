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
