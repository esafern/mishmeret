---
name: mishmeret-push-and-pin
description: Mishmeret's general procedure for the operator's push and for a project moving its Mishmeret pin - scanning every commit that goes out and pushing it by its sha on the reviewer's word, never a force, a delete or a retired remote; and a pin bump, its worktree, mishmeret_commit and each tree of the project; the project's own skill, if it has one, holds its particulars (its scans before a push, its release steps).
---

Shipped with Mishmeret (`mishmeret/skills/`), linked into the project's `.claude/skills/` by `link_skills.py` from the
commit the project pins.

**The push:** the config's `operator` alone, on the reviewer's word: typed in its own pane or answered on the Board; a
word relayed by another session carries no approval. One thing changes that, and nothing else in a project's skill can:
a standing decision the reviewer answered on the project's own Board, naming a class of push (the remote, the branch,
forward only, and the checks it waits on) that needs no word, while a hook git runs at the push refuses any other that
does not carry the reviewer's word in that hook's own form. The project's skill names the decision by its number, the
class and the hook. With no such decision, or the hook not installed, every push takes the word.
1. Fetch, then take the full sha to push, `git rev-parse <branch>`. Every step after is about that sha, never the branch
   or HEAD: a landing may move them meanwhile, and its commits would ride along unscanned.
2. List what goes: `git log --oneline origin/<main>..<sha>`, `<main>` the config's `guard.main`, for a new branch or a
   tag too. Never `--not --remotes`: a branch deleted at the remote is still remembered here, and would hide its
   commits. Other roles' commits in the list are said to the reviewer. An error, or an empty list, is no range to scan -
   but for a tag on a commit that is out already, where its own message (3) is all that goes.
3. Scan every commit of it, not the range's net diff: a line that one commit adds and a later one takes out is published
   all the same. In your scratchpad, never in a repository, a file of what must not go out, one a line and no line
   empty: the home folder, the login, people's names and addresses but those the project's commits are made under, each
   secret's file name (**A SECRET IS NAMED BY ITS FOLDER**). Then, for the lines, the messages, the paths, the authors
   and what a merge itself adds:
   `git log -p --remerge-diff --format=fuller origin/<main>..<sha> | LC_ALL=C grep -a -n -i -w -F -f <the file>`.
   Exit 1 is no hit, once step 2 has listed the commits and the file is seen to hold its lines: an empty file finds
   nothing. Exit 2 is not scanned. Nor is it scanned, whatever the exit, when git prints a `fatal:` of its own (an
   older git has no `--remerge-diff`): the exit is grep's alone. It does not read inside a binary file. For an
   annotated tag, its own message too: `git cat-file -p <tag>`. A scan of the project's own runs beside this one.
4. A hit stops the push and goes to the reviewer, though a later commit took it out.
5. `git push origin <sha>:refs/heads/<branch>`, or `git push origin refs/tags/<tag>`; then `git ls-remote origin` reads
   that sha there. What landed since waits for the next push. Stopped by the session's own permission check, it is not
   tried another way: the reviewer types it in a shell, `cd <the main clone> && MISHMERET_ROLE=<operator>
   CLAUDE_CODE_AGENT=<operator> git push origin <sha>:refs/heads/<branch>` (the two names tell the push hook who
   pushes).

The role guard refuses, for the operator too: `--all`, `--mirror`, a force or a delete in any form (`+`, `:`, `-f`,
`--force-with-lease`), a remote in the config's `guard.retired_remotes`, a config key set on the push's own line
(`-c remote.`, `url.`, `alias.`, `branch.`, `push.`), a push by another verb (`send-pack`, `http-push`), and
`--no-verify`. Git's pre-push hook, where the project has the ref hook (7), refuses the same by what git pushes,
however the push was spelled: another role's push, a deletion, a moved tag, a branch moved but forward, a retired
remote's URL, and a remote sha the clone lacks - fetch, then push again. A delete on a remote, or a push the hook
refuses that the reviewer wants, is the reviewer's own `!` command: `! git push --no-verify ...` in the operator's pane.

**A pin bump**, the project's own step, through its verifier first:
1. The new pin as its own worktree of the Mishmeret checkout: `git -C <the checkout> worktree add --detach
   <the checkout>/.pins/<sha> <sha>`, made by the checkout's own operator at each landing of its main
   (notes/PLAN-RELATIONSHIPS.md, D5), so a project's bump finds it made. A project that holds the checkout
   foreign cannot make one - its guard refuses every write there: a commit not pinned is asked of the checkout's
   operator. A pin is never edited; a change is a new commit and a new pin.
2. The project's `mishmeret_commit` set to that sha, in one commit of the project, so the code every hook runs and the
   config it reads change together. The commit is made in a worktree of the project and merged, never by editing the
   main tree's config: every hook of every session there reads that file at each call, and a half-made edit - a new
   key before the pin moves - has the guard refuse every command and edit there, its own undoing too (the first
   project, 2026-11-30).
3. A config key the new commit brings lands with this bump, never before: an older pin's reader refuses a key it does
   not know. A value the new commit retires changes with this bump too, never after: the new pin's reader refuses the
   config that holds it, and every hook there with it. Step 6's run, which loads the config by the new pin, names it.
4. Each tree of the project (its worktrees) moves to the new pin when it lands; the verifier checks an older worktree's
   landing on the bump before it lands.
5. What the bump changes for the roles is said with it: a rule that newly refuses, a skill that moved.
6. The tools each role's agent file grants, judged by the new pin before the bump lands, on the bump's worktree (2):
   `MISHMERET_CONFIG=<the config in that worktree> python3 <the checkout>/.pins/<sha>/mishmeret/role_guard.py --tools`.
   Its exit 1 names each one the new guard refuses; each is placed in the project's `guard.tools` in the bump's commit
   (3), or the agent file stops granting it.
7. The ref hook installed again once the bump lands, where the project has it, in its main clone through its shim
   (`ref_hook.py --install`): its text is written by the pin, and a newer pin's rule may need what the older text does
   not pass. The hook's VERSION 2 (the test audit's item 5) passes land.py's landing token; until the install runs,
   any role's fast-forward of main still passes, and the hook's note says so at each one. The install writes the
   pre-push hook too (notes/PLAN-PUSH-HOOK.md), and refuses both while `.git/hooks/pre-push` holds another's: a
   project's own push check moves to `guard.push_check` in the bump's commit (3).
8. The briefs checked against the new pin's shared core before the bump lands: the new pin's `setup_project.py` run
   on the project's main clone without `--write` (it writes nothing; it refuses a linked worktree) -
   `python3 <the checkout>/.pins/<sha>/mishmeret/setup_project.py <the main clone> --project ... --operator ...` - ends
   with `start_reading_report.py --check --pin-core`'s faults, read against that pin's core, not the project's links:
   a brief whose START READS line does not name `.claude/briefs/core.md` or its own kinds' sections, names another
   kind's, or copies runs of the core back in. They are fixed in the bump's commit, or said with it (5); never a stop.
   A pin with no core says it ships none; a config lacking a part the core needs (board, landing, sessions,
   start_reads) gets no core, and the check says which parts and faults nothing against the core.

**The rules:**
- What was pushed and what a project pins are read from git and the config in the same turn, never from a message.
