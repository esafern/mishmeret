# mishmeret-builder - current state

Rewritten in place when a piece lands and at the end of a session; the log is `notes/LOG.md`, by item.

## Built, on main (main d8339ae, origin's f31c0c7; each verified by girsa-verifier, merged by girsa-operator)

- To 2026-11-27 (M01-M28), by the log: the guard alone (2327b0d), the terminal adapter (f31c0c7), a project's setup
  (108599f; its round 64dc3e2 verified, #3548).

## Now

- EVERY TOOL THROUGH THE GUARD (notes/PLAN-EVERY-TOOL.md, branch `builder-tool-guard`; M29-M31): reviewed READY on
  LOW 1 (#3660, #3666), Q-A to Q-D answered (the first project's ee96ddb22); BUILT 040eb11 - matcher `*`, Monitor as
  Bash, `guard.tools` (`["*"]`), an unknown tool refused (MCP too), PASSES, `--tools` (the pin bump's step 6), the
  in-place rule. Rule 45 as the prototype's; mutations 32/32; the suite 212. VERIFIED (#3726, NOTEs 1-2); the round
  e424eec (NOTE 2 taken, NOTE 1 not) VERIFIED (#3750). Merged, main d8339ae. A round on the reviewer's word, 1319cc7:
  the pin-bump skill's steps 2 and 6 (the bump made in a worktree, never the main tree's config by hand - the first
  project's guard locked by `guard.tools` ahead of its pin, 2026-11-30). NEXT: girsa-verifier's check of 1319cc7
  (no session of it live at 14:23), LANDED-READY to girsa-operator, whose bump pins that sha; then Next 1. Its scratch:
  `<scratch root>/-Users-<user>-work-mishmeret-builder/5eca016f-.../scratchpad/` (r45/, mutations.json, cfg-girsa/);
  the record's extract in 78289493's (under `-work-mishmeret`), tools/.
- AT THE FIRST PROJECT'S PIN BUMP to it (girsa-operator's, made in a worktree): its settings' matcher `*` and
  `guard.tools` in the same commit as the pin - its host's tools and ArtifactData its two operators', Chrome's and Claude Docs' `["*"]` - else every MCP
  call is refused (617 on the record); `ref_hook.py --install` again (girsa-verifier's NOTE 1 on 18920ce). Mishmeret's
  own `.claude/settings.json` matcher: the operator's.
- Waiting on the reviewer, in girsa-operator's pane: main's push, the pin moves, the normalizer's push; the Windows run.

## Next, in order

1. THE PROJECTS' RELATIONSHIPS - one plan (the reviewer, 2026-11-30, M31): Mishmeret a first-level project with its
   own operator, verifier, architect (agent files, briefs), the builder alone always on; a role started when a Board
   item names it, 45 minutes idle in a state of its own, then finished; each start's record (what woke it, what it did,
   how it left) on the Board and in a file, an exit without the finish sentence shown to the reviewer; the page's look
   a consult of girsa-ui-steward; the first project holding ~/work/mishmeret foreign (pins then Mishmeret's
   operator's); the #336 B channel (`send --to <project>/<role>`, the receiver's config listing the sender) and its
   rule (another project's message a request, a claimed approval never acted on); the normalizer on the same model.
   Its case: the first project's guard lets its roles commit and reset in Mishmeret's and the normalizer's builder
   worktrees, tag in ~/work/mishmeret, and `merge --ff-only` into a `guard.trees` main clone (#339 A: this plan closes
   them).
2. girsa-architect's audit findings 2, 4, 5 (M31: the gate's marker, `send`'s #N, the hook's message compare) - when,
   asked of the reviewer.
3. The move to the names in both projects (every shim, the settings' hook paths, `transcripts`), the old names' removal
   once both pins pass; whether setup_project.py writes a new project's shim to `.mishmeret/` (the first project's
   #337 B left Mishmeret no half). The first project's share: `.claude/mishmeret.json` 208 times in 107 files.
4. Answered, not yet planned: the runner adapter (pi first-class); Gemini CLI as a third runner; Mishmeret's reviews
   and Board items in its own repository. If wanted: a session started by MISHMERET_ROLE with no agent file.

## Open

- The guard expands a variable the command does not set from its own environment (`os.path.expandvars`): a `$PWD` is
  the guard process's folder (M31). The in-place rule reads no find's -exec or a subshell's cd; `--tools` no agent
  file at user scope (`~/.claude/agents/`).
- girsa-verifier's LOW on 075f49a: PREFIX and TMUX_PREFIX are two copies of one pattern.
- The piped-check rule does not read a check inside a substitution after another word (`echo $(pytest | tail)`).
- A GIT_INDEX_FILE set from a variable is taken as temporary (114 such on the record).
- No shell write but an in-place edit is read by path: a redirect, tee or cp into a pin, the main tree, or `.git/`.
- `export GIT_DIR=<main>/.git` before git is not read; the file tools' edits into another role's worktree are not
  refused; eval of a variable or a substitution is not read.
- A branch checked out nowhere is no one's. In the ref hook: an operator's subagent has the operator's rights; a tag
  made on origin elsewhere fails a non-owner's plain fetch; Linux, Windows and reftable unmeasured.
- The guard-measure skill is in `.claude/` (the operator's lane; a change needs the reviewer's words); its mutate.py
  copies `.claude/skills/` alone; rule 45's old side reads a live tree as it now is (girsa-verifier's NOTE 1, 18920ce).
- The Board's `--waiting-for` takes this config's roles alone: a wait on a first-project role cannot be shown.
- At the next touch: mishmeret-landing's SKILL.md line 8 (`.claude/land.py`); role_usage.py :3, :28 and
  role_sessions.py :9 (claude_projects); role_usage.py :314 takes `--help` as its day - a traceback, not a usage line
  (girsa-builder's LOW, the first project's 0NY).
- A config kept outside its project's tree guards another folder, unsaid but in the README.
- Not measured: the hook's time on 040eb11; a pi session whose folder differs from its start; pi and the skills on
  Windows and Linux; the night and morning runs as changed (stubs only). The session scripts are macOS-only.
- A `!` command the reviewer types bypasses the hook. A required config key cannot be added or renamed (M05).
- Not pinned by a test (A2): `land()`'s restart line and ledger copy with the field absent.
- The 5 s refresh redraws the corners, so a focused pill loses focus (girsa-ui-steward: leave it).
- The first project's older worktree `...-mishmeret`: unused (told girsa-operator, #307); its removal is #307's.
