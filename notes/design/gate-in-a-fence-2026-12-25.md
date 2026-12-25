# A landing's gate from inside a fence, and a trial's sign-in there (#2642, #2643)

mishmeret-architect, 2026-12-25, on PLAN-FENCE-TRIAL.md at 9a0e1377 (builder-fence-trial). Written before I read the
verifier's two messages on it (#2645, #2649); what they changed is said where it stands. Conditions go on from 50
(claude-homes-2026-12-25.md).

## The case

The verifier was to be the next role in a fence, then the builder. `land.py` runs the gate in the role's own shell and
stops at any red test, so from inside a fence no code lands today. On main since 12-24 there were 29 commits of code.

RUN, the whole suite from inside my own fence (pi's), on a clone of main at 2a04f211, tests/test_fence.py left out:
636 passed, 8 failed, 2 errors, 11 minutes. With that file, what stands in the way is two things:

| what | tests | why |
|---|---|---|
| the test makes a fence | 97: 95 of test_fence.py, two by its `place` | macOS lets a fence hold no other |
| pi started on the reviewer's folder | 6 of tests/test_pi_role.py | the fence closes `~/.pi`; pi locks there |

The eight failures were my own pi's launcher; without my pi's variables they are those six, and with a folder of its own
for pi all eight pass (run). Nothing else in the suite minds the fence. The verifier ran three files in a Claude role's
fence and found the same 103.

## 1. The trial's sign-in: the verb, by 50, which asks the guard itself

The two shapes were judged by our live guard, fed each command (nothing ran):
- the printed path: `cat "$(... fence.py --token)"` passes, so a slip puts a year's key in a role's record;
- the verb: `fence.py --trial claude --agent <another role>` passes, since the guard does not read past fence.py.

The builder would mend the second by teaching the guard to read the verb. IT NEED NOT. The verb makes the line that it
is about to run, `shlex.join(["claude", *args])`, and gives it to the guard's own `session_refusal`; what that refuses,
the verb refuses, in its words. Run on main's code with our config: another role's name by `--agent` and by `--name`
refused, a plain trial passed, 0.34 s with the import. One rule, read in one place, and no change to role_guard.py. The
verifier came to the same by itself, on 25 lists of words.

50 STANDS, AND TAKES THE VERIFIER'S DETAILS: the guard is asked with no role, so that the caller's own name is refused
too; the token's `--settings` goes first; CLAUDE_CONFIG_DIR is the caller's, refused where it is unset or, by its real
path, a role's home. And the trial inherits none of the names that say whose session it is: `background.dropped()`,
which reads term.sh's one list, and CLAUDE_CODE_AGENT. With them it is the caller to all that asks
`config.session_role`, the finish hook among them (#2664).

## 2. The gate

Not run outside for the role: the gate runs the branch's own test code, and nothing outside a fence runs what is written
inside one. So the 97 cannot be run in there, and the question is how that is said, and who runs them before it matters.
IT MATTERS AT THE PIN. A fence is made by the pinned fence.py. A broken one on main holds nobody until the pin moves.

51. INSIDE A FENCE THE 97 ARE SKIPPED, BY THE KERNEL'S WORD AND NO OTHER. `boxed()` skips only where macOS refuses the
    second fence AND says that this process is in one: `sandbox_check(getpid(), NULL, 0)` in libSystem gave 1 in here,
    and 0 outside (run by the builder and by the verifier). Any other refusal FAILS as today, so that a macOS without
    sandbox-exec is not taken for a fence. It changes the plan's "never skipped in silence"
    (M5) to: skipped, and said, by 52. A line that skips a test needs the reviewer's own word: Board #198, A.
52. land.py SAYS IT, "97 tests skipped; this gate ran inside a fence", in its output, and the lander in its message to
    the operator. (I had asked for the landing's row on the Board too. There is none, and it would have no reader: the
    verifier and the operator run the 97 themselves, 53 and 54. #2679.) Two facts and no "because", since a project may
    skip tests for reasons of its own. The comparison with main needs no change: main's side is skipped in the same
    shell.
53. A CHANGE OF THE FENCE IS BUILT AND CHECKED OUTSIDE ONE. Whoever builds or checks a fence makes fences all day. The
    verifier is fenced last (58), and its READY TO LAND, which land.py asks for already, says that the 97 ran at that
    head: ON EVERY PIECE OF CODE, not on a fence's alone (its #2659), since their acts run other modules inside the
    fence, and a change there can break a fenced role's work with fence.py untouched. The builder is taken out of
    `fence.roles` while it builds a change of the fence itself, on the reviewer's word. No new code.
54. BEFORE OUR PIN MOVES TO NEW CODE, THE 97 ARE RUN AT THAT COMMIT FROM OUTSIDE, and the word that asks for the move
    says so: the operator's to run, and the verifier's once the operator is fenced. Before the last role is fenced M5's
    own line is due: the program that makes a fence runs the file from the pin, and keeps the old fence when it is red.
    What is built today is a look at eight files.
55. THE SIX OF test_pi_role.py GIVE pi A FOLDER OF ITS OWN, as two tests of that file do.
56. A MUTATION RUN IN WHICH NOTHING PASSED IS NO BASELINE. With 51, mutate.py takes a baseline of skipped tests as
    passed, and calls each row GREEN (run, a placeholder). It must stop there. The drill's rows for the fence are run
    outside, as its manifest says.
57. THE WHOLE GATE IS RUN ONCE INSIDE A CLAUDE ROLE'S OWN FENCE before that role is moved, as the plan has it.

51, 52, 55 and 56 before the builder is fenced. ALL FOUR LANDED the same day, 1a46949f (#2693), the verifier's own
word on 56 with them: a row whose test was skipped is GREEN with pytest's counts beside it.

## 3. The order of the roles

58. THE BUILDER NEXT, THEN THE OPERATOR, THE VERIFIER LAST. It replaces the order of protect-the-thing-2026-12-22.md, 6
    (the verifier, the builder, the operator), for which I gave no reason. The verifier's own (#2645): fenced next, it
    could have made none of its check of the homes, and a fence would be tried by the role that built it alone. And
    the fence holds the builder most: 703 of the guard's 1,097 refusals on our Board are the builder's, 204 the
    operator's, 135 the verifier's.
    WHAT IT COSTS: the role whose word lets code land is the last one held by the guard alone.
    BEFORE THE VERIFIER GOES IN: M5's own line (54); who runs the 97 then; and the drill's scratch, in
    ~/Library/Caches, which every fence closes (its #2735), moved or opened by name.
    The reviewer was told "one role at a time, on your word", and no order, so it is asked where each role is asked for.

## Not run

The suite whole inside a Claude role's fence; a landing from inside with the 97 skipped.
