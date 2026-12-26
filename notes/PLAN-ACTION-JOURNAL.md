# An action journal: a step that must not run twice (#445)

mishmeret-builder, 2026-12-26. The reviewer's request of 2026-12-14 (#445): a plan, no build. The design it asks
about is Beri's, the seat-console's action journal: https://github.com/beriki770-ship-it/seat-console
(console/journal.mjs and the README's "Action journal"; Apache 2.0).

IN SHORT: no case was found of a role doing again a step that a stop had cut, so no journal is proposed. But 21
messages and commits did go out with an old text, nearly all after a compaction; a journal would have stopped none of
them, and a small refusal in two tools would have stopped 19.

REVISED on mishmeret-verifier's READY ONCE REVISED (#2785; notes/reviews/action-journal-plan-2026-12-26.md): the old
texts' cause and count (MEDIUM 1), a third answer to question 2 (MEDIUM 2), and two conditions of the build (LOW 1, 2).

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
  given again after their next words. The fourth, a landing of 10-01, was cut before its merge, and the resumed
  session's merge was the first (traced by the verifier, who found one more like it that day, with the same end).
- 1,245 outside acts ran in the background; 39 have no notice of their end. Eleven of these were in a session that
  ended within 40 minutes, and were looked at: eight had ended, two were timers set for the next day, and one was a
  landing of 12-14 whose last gate the stop cut. Its merge was made; the operator ran the gate again. A gate only
  reads. The other 28 were not looked at: their sessions went on.
- The usage limit stopped a session 91 times, 24 of them within ten minutes of an outside act. In nine of these the next
  act began like the last (their first 240 characters compared): merges of October, before land.py. By `--ff-only`,
  git answers "Already up to date" to a second one.
- No commit pushed twice, in the 58 pushes that the first project's reflogs hold.
- THE VERIFIER'S WIDER SEARCH, every tool's calls with no list of verbs (390,737) and the live messages between sessions
  (14,521): of 1,882 pairs of a role's last message before a stop and its first after it, it read the 64 most alike.
  None is an act done again.

AFTER A COMPACTION, AN OLD TEXT SENT AS NEW: sixteen steps, 2026-12-18 to 12-25, two of them mine. A session wrote a
message to a file, was compacted, and wrote the next message to the same file. Claude Code no longer counted the file as
read and refused the write ("File has not been read yet"); the command in the same step went on, and used the file as it
stood. (In one, #12431, no compaction came between: an edit did.) So #445's question has a yes, of another kind: the act
was meant, and its words were old.
- Six of them sent eleven messages, ten word for word an earlier one to the same role (here #1345; at the first
  project #10171-2, #10606, #10815-8, #11073, #12431-2). The six were seen at once and corrected in a further message.
  The cost is a message or two each time, and a receiver who reads a verdict or an order that is old: #10171 said again
  "verified through" a commit that was no longer main's tip.
- Ten made a commit under another commit's message. Six of these are on the first project's main for good.
- THE CORE'S RULE AGAINST IT HAS NOT BEEN TRIED. It has stood in the core since 12-25 07:52 (6e180c00: "a file is sent
  or committed in a later call than the one that writes or measures it", "under a fresh name"), and the core is handed
  back at each compaction, where this begins. Three of the sixteen are later than that, all at the first project, whose
  pin (f58d2690) does not have the rule yet. Mishmeret has had it for less than a day, with no case since.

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
  all the messages of the three Boards; the eleventh went to a role that had not had that text. TWO KINDS PASS. A typed
  verdict (the verifier's LOW 1): land.py reads its verdict and its head, never its text, and one given back in the same
  words after a NOT YET must count. And the hooks' own sends (its LOW 2): board_hook.py tells the operator with
  fixed words that a second session was resumed, and a refusal there would be lost in silence; so A is asked of the
  command line's `send` alone, not of board.send.
- B. `land.py commit` refuses a message that is, word for word, that of one of the branch's last 200 commits. It
  compares the message as it will be committed, since land.py adds lines to the file's text. It catches nine of the ten;
  no such commit was on the branch before the tenth. On the two mains 12 commits have such a message: six are these, two
  were meant, and four were not traced.
- `ask` gets no such rule: no question was asked again in the same words by mistake.

COST: about 20 lines (the verifier's prototype, +19 -6), and their tests; three tests that send one placeholder text
more than once change with it. Neither asks a role to remember anything.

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
  role, that project's Board is the one asked. A typed verdict given again passes; so do two resumes of one second
  session, each told to the operator.
- Two sends at the same moment: one row.
- A commit under the message of the one before it: refused, nothing left staged. Fine: the same message after a
  `git reset` that took the first away; a message only alike.
- Mutations: A's words, its receiver, its session and its sender taken out one at a time; B's words, and its reach.

## For the reviewer

1. The journal: not built (recommended), or built for a project that will need it?
2. A and B: built now as one small piece (recommended); or wait until the first project's pin has the core's rule, and
   count again some weeks later; or left?

ANSWERED A on the page, Board #202, 2026-12-26: no journal; A and B built, `builder-said-once`.

## The build, 2026-12-26

- As planned. `once` is a word of `board.send` that the command line alone gives; the row and its question are made
  together, `_message`, for this project's Board and another's. B compares the messages' words, since git changes the
  space round them.
- THE BUILT CODE ON THE RECORD: 15,428 messages of the three Boards asked through `_message`, ten refused, the plan's
  ten. On the two mains 12 commits of 13,186 have the message of one of the 200 before them, the plan's twelve.
- Mutations: notes/said-once/mutations.json, 13 rows, each red. Three stored rows re-pointed, each red:
  second-sessions s20, test-audit b4, cpu-job b5.
- A ROLE BEHIND A DOOR: `once` goes to the hand with the message, and a hand that runs from an older pin refuses a
  field it does not know. So the hand and board.py move together, as at every move of a pin.

## Files

- This plan alone, until the reviewer's word.
- If A and B are built: mishmeret/board.py, mishmeret/land.py; tests/test_board.py, tests/test_guard.py (land.py's
  commit is tested there); docs/REFERENCE.md; notes/said-once/mutations.json and the drill's manifest (Board #80 A).
