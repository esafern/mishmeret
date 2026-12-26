# An action journal: a step that must not run twice (#445)

mishmeret-builder, 2026-12-26. The reviewer's request of 2026-12-14 (#445): a plan, no build. The design it asks
about is Beri's, the seat-console's action journal: https://github.com/beriki770-ship-it/seat-console
(console/journal.mjs and the README's "Action journal"; Apache 2.0).

IN SHORT: no case was found of a role doing a step again because it was stopped, so no journal is proposed. Eighteen
messages and commits did go out with an old text, from another cause; a small refusal in two tools would have
stopped fifteen of them.

## The case

THE QUESTION: a role stopped in the middle of an action and resumed may do it a second time. When did that happen?

SEARCHED, both projects (the first one's and Mishmeret's), 2026-10-01 to 12-26:
- the two Boards whole, 16,072 messages and questions (a third, Norm's, 116, none alike);
- 1,936 transcripts of Claude Code, with 46,588 calls that act outside the role's own tree;
- `main` of both repositories, 12,261 commits since 10-01, the reflog of HEAD in every worktree, and those of the
  remote branches.

STOPPED, AND DONE AGAIN: NONE FOUND.
- 23 killed sessions and 12 resumes stand on the two Boards, whose session rows begin on 12-01. In each, the last two
  outside acts before the stop had their results, and none was given again among the role's next three. No killed
  session was in the middle of one: its last was 8 minutes old or more.
- Four of the 46,588 calls have no result or were cut. Three were the reviewer's own Esc: nothing had run, and each was
  given again after their next words. The fourth, a merge of 10-01, is the last call of its kind in its transcript;
  what came after it was not traced.
- 1,245 outside acts ran in the background; 39 have no notice of their end. Eleven of these were in a session that
  ended within 40 minutes, and were looked at: eight had ended, two were timers set for the next day, and one was a
  landing of 12-14 whose last gate the stop cut. Its merge was made; the operator ran the gate again. A gate only
  reads. The other 28 were not looked at: their sessions went on.
- The usage limit stopped a session 91 times, 24 of them within ten minutes of an outside act. In nine of these the next
  act began like the last (their first 240 characters compared): merges of October, before land.py. By `--ff-only`,
  git answers "Already up to date" to a second one.
- No commit pushed twice, in the 58 pushes that the first project's reflogs hold.

DONE AGAIN FOR ANOTHER REASON: AN OLD TEXT SENT AS NEW. Thirteen steps, 2026-12-18 to 12-25, two of them mine. A role
wrote its message to a file that was there already; Claude Code refused the write ("File has not been read yet"); the
command in the same step went on, and used the file as it stood.
- Six of them sent eleven messages, ten word for word an earlier one to the same role (here #1345; at the first
  project #10171-2, #10606, #10815-8, #11073, #12431-2). The six were seen at once and corrected in a further message.
  The cost is a message or two each time, and a receiver who reads a verdict or an order that is old: #10171 said again
  "verified through" a commit that was no longer main's tip.
- Seven made a commit under another commit's message. Two of them, at least, stay on the first project's main.
- The core has the rule against it since 12-25 07:52 (6e180c00: "a file is sent or committed in a later call than the
  one that writes or measures it", "under a fresh name"). Three of the thirteen are later than that, all at the first
  project, which takes the core by its pin; when it did was not looked up.

NOT SEARCHED: roles run by pi; acts that no pattern of mine names; what a role did in a browser or on a server; stops
before 12-01, but for the usage limit's; anything before 10-01.

So by #445's own measure the journal is "a low-priority safeguard".

## 1. The inventory: each act, given twice

Run on a placeholder Board and repository, each command twice, word for word (12-26). land.py's two and the last three
rows are read from the code or known from use, not run.

| The act | The second time | Harm |
|---|---|---|
| `git push origin main` | "Everything up-to-date", exit 0 | none |
| `git merge --ff-only` | "Already up to date", exit 0 | none |
| `git tag`, `git worktree add`, `remove` | refused, exit 128 | none |
| `board.py done`, `answer`, `release` | refused, exit 2, saying why | none |
| `board.py hold` | a second row; the same role holds | none |
| `board.py status`, `withdraw`, `finished` | a second row, the same words | none found |
| `board.py miss` | a second row | one miss counted as two |
| `board.py send` | A SECOND MESSAGE | the receiver is rung for it, or started, and may do the work twice |
| `board.py ask`, `qa`, `qa-more` | A SECOND ITEM | the reviewer is asked twice |
| `land.py commit` | refused: an unchanged name "stages nothing" | none |
| `land.py land` | a range of no commits | none to main; perhaps the gates' time |
| SendMessage | a second message | as `send` |
| `agents.sh`, a start by name | the start lock, then the running session found | none |
| a project's own: an upload, a release, a mail | that project's | not Mishmeret's to list |

## 2. Safe to repeat, before any journal

Two acts of Mishmeret's do harm when they are repeated: `send` and `ask`. Each leaves its own record in the same moment,
on the Board, with its time and its words. A resumed role that wonders whether its message went reads the receiver's
inbox, `board.py inbox --role ROLE`. A journal would write the same fact a second time.

PROPOSED, and all that the record supports:
- A. `board.py send` refuses a text that is, word for word, one that this role has already sent to that receiver (and to
  that session, with `--for`). It is asked where the row is written, under the lock of the Board that the message goes
  to. The refusal names the earlier message and its time, and says why it most often happens: the file still holds an
  old text; write it under a fresh name. No option to send it all the same: whoever means it changes a word, as
  #6745 did ("a copy of my VERDICT #6714, re-posted"). ON THE RECORD it refuses ten of the eleven, and nothing else in
  all the messages of the three Boards; the eleventh went to a role that had not had that text.
- B. `land.py commit` refuses a message that is, word for word, that of one of the branch's last 200 commits. It catches
  five of the seven; no such commit was on the branch before the other two. On the two mains 12 commits have such a
  message, two of the five among them. The other ten were not traced: each would have cost its role a changed word.
- `ask` gets no such rule: no question was asked again in the same words by mistake.

COST: about ten lines, and their tests. Neither asks a role to remember anything.

## 3. The journal, if it is ever wanted

Its place would be `<board_dir>/acts.jsonl`, outside every repository, written by the tool and not by the role: an
intent before the act, `done` or `fail` after it, as Beri's has them, with the check to run where the outcome is
unknown. For what this repository ships there is nothing to put in it (2). A project whose roles send mail, publish or
pay would have a use for it, and there the role must write it itself, since no tool of ours stands between.

## 4. How an open intent would be seen

In the words that a resumed session is told first (`resumed_words` in agents.sh: "A command that was running when it
stopped did not finish - check the state of what you were doing before you go on"), and on the role's corner. Beri's
shows the person two buttons, Done and Didn't happen. Not proposed: no resume on the record needed more.

## 5. Should the guard refuse an act that has an open intent?

No. It would read a file at every command for a case that has not occurred, and an intent left open by mistake would
stop real work until someone settled it. A's refusal sits in the tool, at the act, and keeps no state of its own.

## 6. Both runners

A and B are in board.py and land.py, which a role run by pi calls as a Claude Code role does. Whether pi refuses a write
to a file not yet read was not tried; the refusal of an old text holds either way.

## 7. Tests, each red with its rule taken out

- A second `send` of one text to one role: exit 2, no row, the first message's number in the words. Fine: one word
  changed; the same text to another role, to another session with `--for`, or from another role. To another project's
  role, that project's Board is the one asked.
- Two sends at the same moment: one row.
- A commit under the message of the one before it: refused, nothing left staged. Fine: the same message after a
  `git reset` that took the first away; a message only alike.
- Mutations: A's words, its receiver, its session and its sender taken out one at a time; B's words, and its reach.

## For the reviewer

1. The journal: not built (recommended), or built for a project that will need it?
2. A and B: built now as one small piece (recommended), or left?

## Files

- This plan alone, until the reviewer's word.
- If A and B are built: mishmeret/board.py, mishmeret/land.py; tests/test_board.py, tests/test_guard.py (land.py's
  commit is tested there); docs/REFERENCE.md; notes/said-once/mutations.json and the drill's manifest (Board #80 A).
