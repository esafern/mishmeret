# The builder out of `fence.roles` for one piece: the check (#3088)

mishmeret-verifier, 2026-12-31. operator-builder-outside at f717c0214278f5d168fc883a95fa601546d56989, one commit on main 8f9ce9f9. **READY TO LAND**. No
finding; two NOTES on the order of the steps.

The case: Board #233, answered A by the reviewer on the page (no `via` in the answer's row): the change to the fence itself is built outside it, and the
builder's name goes back when that piece has landed.

## Run

- The two configs read as data: `fence.roles` alone differs, without mishmeret-builder. `fence.hand` still names both roles.
- By the live pin 3a127965 and by the head's own code, on that config: config.py --shell 0, `MM_FENCED` the architect alone and `MM_HAND` both;
  role_guard.py --tools 0; hand.py --check 0, which the running hand asks of a changed config before it gives way.
- tests/test_own_project.py on a copy: 18 passed. The whole suite there, outside any fence, in three parts: 919 collected, 919 passed.

## The operator's question: when to land it

Read as the operator reads it, in finish_hook.py (`main`, `close_file`) and agents.sh (`--watch`), not run: with the line on main while the builder's
fenced session is up, `fenced("mishmeret-builder")` is no longer true. The Stop hook then writes to three places that the session's fence closes (its history,
`closing/<pane>`, next.log), so no close begins and nothing says so. The watch no longer looks in `closing/mishmeret-builder/`. So: land it once the
builder has finished AND its pane is back at its shell. A close file written a moment before the landing would be left there unread.

- NOTE 1. It has to be a finish. A session that was killed is resumed by its id at the next start, and its transcript is in the builder's own home, which a
  start outside the fence does not name: the resume would most likely find nothing (read in agents.sh's `start_role`, not run).
- NOTE 2. The way back has the same order: the builder finished and its pane at its shell, then the line. Its sessions of these days stay in the reviewer's
  folder, where role_usage.py looks first, so the reports lose none.

What stays as it was: the start line still gives the builder its door (`fence.hand`), so its Board writes and its landings go by the hand, which asks for my
verdict. The lane check does not read `fence.roles`; the guard does for SendMessage alone, by which an `URGENT:` message reaches the builder again.

# The way back (#3103)

operator-builder-inside at 0e728eb102e9f31e9987b200a60c2c8b24c068f3, one commit on main 7a578fd6. **READY TO LAND**, after the fence's first fix (0453d8f9) and with the
order of NOTE 2. No finding; one NOTE.

- NOTE 3. While this line is in its landing's gate, main still has the old list, and whatever wakes the builder then (an answer to an item of its own, a message) starts it
  OUTSIDE. The way out had the same: committed 16:18:33, on main 16:34:24, and #234's answer started the builder by the old list at 16:28:09 (next.log, main's reflog). So
  the message that starts it says, as #3094 did the other way round: where `fence.inside()` is False, build nothing, finish and exit.
- The case: Board #233 A, "outside, for this fix only", and that fix has its verdict (#3101).
- The diff is one line, `fence.roles`. The config is then byte for byte the one of 8f9ce9f9, before the way out.
- By the live pin 3a127965 and by the first fix's code, on that config: config.py --shell 0, `MM_FENCED` and `MM_HAND` both roles; role_guard.py --tools 0; hand.py --check 0.
- The builder's fence, printed by the pin's code for the live folders: the same as the file its last fenced start left, and macOS takes it. The first fix's code changes its
  two folders' lines alone, and macOS takes that too.
- tests/test_own_project.py on the head alone: 18 passed. The whole suite on a merge of this head with 0453d8f9, which is what main will hold, outside any fence, in three
  parts: 934 collected, 934 passed.

Not run: the builder's start itself, inside; the first one after the landing is that test. Until the pin moves, its fence is the pin's, without the first fix.
