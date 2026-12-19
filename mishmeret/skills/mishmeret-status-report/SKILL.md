---
name: mishmeret-status-report
description: Mishmeret's general procedure for the reviewer's big picture of a project run with Mishmeret - what is left in each piece and what is next, the loose ends, who waits on whom, and what waits on the reviewer - read from the project's config, its records and read-only counts; any role, when the reviewer asks; the project's own skill, if it has one, holds its particulars (its products, its releases).
---

Shipped with Mishmeret (`mishmeret/skills/`), linked into the project's `.claude/skills/` by `link_skills.py` from the
commit the project pins. It reads records and runs read-only counts; it changes nothing and proposes nothing new.

**Read, in the same turn as the report** (each name is a field of the project's config,
`.mishmeret/config.json`, or its old home `.claude/mishmeret.json` where that is absent):
1. The status file, `sizes.status_file`; every role's state file, `sizes.state_files`; the logs, `start_reads.logs` -
   each role's now, next, open and waiting lines. A newer state file beats an older status file on the same point,
   and the report says which it used.
2. What is LEFT, where it is written: the plan of each piece in flight, its case and its review; the latest log item's
   findings not fixed.
3. The Board, `board_dir`: `board.py list --open`, and each role's corner, its last `status` record; and how each
   role's last session left - its `"type": "session"` rows in board.jsonl: an end without its finish sentence, a
   start with no end, a finished role not started again (`not-started`, and why). In board.jsonl too: a waiting
   corner's message (its `waiting_on`) and whether it is marked done; who holds main (the last `hold` row with no
   `release` by its role after it); and each message for a second session (`"for": "ROLE-N"`) not marked done, while
   that session does not run (`board.py inbox --role ROLE --all` lists them).
4. The counts, run then: main against origin (`git rev-list --count origin/main..main`, said "not fetched" unless
   fetched in that turn); branches not merged; worktrees and whether a session runs in each; each tree's pin,
   main, origin/main and the Board's pid from `board.py facts` (every project pinning Mishmeret, read now), the pins
   against Mishmeret's main; the suite's size from `pytest --collect-only -q`, never a grep. A state file's pin, head
   or pid is not a count: it is stale by the time it is read (notes/PLAN-LIVE-FACTS.md in Mishmeret).

**The report, the reviewer's questions first:**
1. Each piece in flight: how much is left to land it - plan, review, build, check, merge, push - each by its record.
2. What is next, and its size: an estimate labeled as the role's, with the pace it rests on and what would make it
   wrong.
3. Loose ends and technical debt: open lines, review findings left for a later touch, tests red or skipped,
   housekeeping (commits not pushed, branches merged and not deleted), a message held for a second session that
   does not run.
4. Now: each role's piece, and who waits on whom and on which message, and who holds main and since when - a role
   waiting on an idle one or on a message already done, a corner older than its role's last commit, or a role whose
   last session left without its finish sentence, named first.
5. What waits on the reviewer: each item, why it is theirs, what happens on their answer, its Board item or path.

**The rules:**
- Each piece and each step is said by what it does for the reviewer or the roles, in a plain sentence, before any
  label or number: "a role restarted mid-step may push twice; a journal of its actions stops that", never "the action
  journal (#445)" alone. A piece's working name, a rule's number or a Board #N follows the sentence, never replaces
  it (the reviewer, 2026-12-19: "labels do not help, explain what the steps do instead of just naming them").
- Every count is copied with its source named, or run in that turn with its command named; a sentence of absence
  likewise.
- An estimate is a number with its basis; never a date no record holds. A list of what each role does is not an
  answer to "how much is left".
- It ends by naming what it rests on and what it did not check. The full report goes on the Board (`board.py qa`); the
  pane gets the answers in short and the Board's link.
