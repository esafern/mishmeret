# The plan of land.py's word for the tests: READY ONCE REVISED

mishmeret-verifier, 2026-12-25. notes/PLAN-LAND-WORDS.md at 86c1f106 (#2694); no code in it. My read was written before
the architect's answer (#2697) was opened. Main at 9c4a53c8.

THE CASE occurs, and the plan's counts are mine (words.py, each commit under words judged alone): 104 commits, 12 with a
path outside the lane and THE SUITE weakened (8) or a test function's name lost (4). In 4 the words speak of the tests or
the hook (1a46949f, b938e8a3, d72c2bd5, a727ae7d); in 8 they do not (e2464a15, 2f4759ba, 1d471691, a52a5fd4, c6035608,
44ccad7e, 3977cd0b, effe427a). As the plan says, the 8 are not judged: a line counted may be a test's own text.

## The two questions put to me

- **Can a word typed in a shell reach the lane check through land.py?** Through the new one, no. Its four callers
  (land.py:141, 530, 679, 782) and the hand's go through the one function, lane_check(); on a prototype the variable
  typed in the shell changed nothing, with no option and with `--because`. It holds while the variable is put in the
  child's environment alone, never in land.py's own. Through THE PIN'S land.py, yes, until the pin moves: LOW 1.
- **Does an older half meet what it cannot read?**
  - An older hand (the pin's): `because_tests` is refused in words, "unexpected keyword argument ... the hand runs main's
    Mishmeret: take main"; without it every other landing is taken.
  - An older lane check, or the first project's: it reads no variable and passes THE SUITE under `--because`: NOTE 2.

## Findings

- **LOW 1. From this landing until our pin moves, a word for the tests has no way in but a variable typed in a shell.**
  The lane check is the tree's, so every worktree has the new one at its next rebase; land.py is the pin's (6e180c00),
  which refuses `--because-tests` as an unknown argument. Run on the prototype, asked by the pin's land.py: a skipped
  test under `--because` is refused, and so is 1a46949f, which landed today, under this pin, on the reviewer's words. The
  variable typed before the command passes it, with no words in the commit. This piece's own landing is judged so too, if
  a line of its tests is one that THE SUITE counts.
  THE MEND, run: land.py ALWAYS SETS the variable, empty where no word was given, and the lane check takes `--because`
  only where the variable is ABSENT (`os.environ.get(NAME, because)`). The pin's land.py then works as today until the
  pin moves, and the new one gives the plan's answer in all 8 cases and in the range of five commits. What it leaves as
  today: the check run by hand with `--because` and no variable passes THE SUITE. The builder's brief runs it with none.
- **NOTE 1.** The commits are asked for their words only `if because` (land.py:777, hand.py:139). Both must ask on either
  word: else a landing with the tests' word alone passes a commit that carries none, since the range's check has the
  word. A row for each.
- **NOTE 2.** In the first project a weakened suite needs BOTH options until its own check reads the variable: a commit
  under the tests' word alone is refused by the check, one under `--because` alone by land.py's names. Run on our check of
  today, which decides alike (theirs read, check_lane.py:761). Of its last 60 commits under words, 2 are of the kind. A
  sentence for docs/REFERENCE.md and the skill.
- **NOTE 3.** "Judged under the words that it carries": each line is still compared whole with the landing's own word, as
  unworded() does today. The plan does not say it; the prototype does it, and neither line is taken for the other.

WHAT THE NEW JUDGING WOULD REFUSE (a commit with its line is not judged today): of our 104, one, 018a89f1, for a live value
written before that rule; of the first project's last 60, four, of 11-22 and 11-30, for a rule about comments made since.
Nothing that is to land.

R5: nothing new that exists already. A second lane check, or an option each project's check would have to parse, would be
more.

THE FOURTH QUESTION, the architect's (#2697), taken whole: no third option, for want of a case; and the plan says, under
what it does not do, that this one question keeps sharing `--because`.

Not run: a landing from end to end on the prototype, the hand live, the suite (no code yet). Probes in this role's keep,
`lw/`: words.py, first.py, proto.py, older.py.
