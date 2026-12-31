# Where a landing's copies are made: the build's check (#3121)

mishmeret-verifier, 2026-12-31. builder-gate-place-code at e4cf3a57aff201f0760ee78732e6505d648299dd, one commit on main 3f2cd93f: the third place of Board #234 (#235 A), by
notes/PLAN-GATE-PLACE.md as revised on #3112. This review says what is built and no more (#3084); the rest is in a private file on this machine.

THE ROUND (#3124), at 2bf75dc14b813d10ab60b7e277bc9e10816e61f7: **READY TO LAND**, no finding; its section is the last one here. What follows first is the check of the first build.

**NOT YET**: one MEDIUM, one LOW, one NOTE. The place itself is right in every form run; what is missing is one line in the shipped demo, one in a test, and the assertion that sees it.

## What was run outside a fence, as asked

The builder's fence closes these to them.

- THE WHOLE SUITE at the head, on a copy, in four parts: 939 collected, 939 passed, none skipped.
- LANDINGS IN THE REAL PLACE: land.py's own `land` on placeholder projects, no MISHMERET_TEST_COPIES; the copies, the clones, the names' collection and pytest in each gate real; the
  lane check and the Board the fixture's stand-ins.

| The landing | Its copies | The place after it |
|---|---|---|
| landed | all three gates and the names' clone in its own folder in the place, mode 700 | empty |
| its gate red | the same | empty; main not moved |
| stopped in its last gate, with time (SIGTERM) | the same | empty; the hold released first |
| stopped, then killed in the removal (SIGKILL after 1.47 s) | the same | its folder left, 440 KB |
| the next one | its own folder | "also in ...: example-land-..., of 2026-12-31: a landing that was stopped, unless one is running"; the leftover still there |
| two at once | each its own; the later one names the earlier | each took away its own alone |
| inside the builder's fence, by its last start's profile | in the temp folder | the place not asked, nothing left |

What I made there is taken away again.

## How the two findings were met

`~/Library/Caches/mishmeret-land` was not there before the suite, and was there, empty, after it. So the suite ran once more, on a copy whose land.py writes down who reaches the real place: three tests of
939 do, and no other. Two run the shipped demo (tests/test_visitor.py), one is the ref hook's (tests/test_ref_hook.py). The writing down was itself tried on the last: it named it.

## MEDIUM 1: the demo writes outside its folder, which it says it does not

mishmeret/demo.py:9: "Nothing is written outside the folder: the project's Mishmeret checkout and pin, its home folder and its Board all live in it, and it is removed at the end". It sets a HOME of its own for
that. The new place is found by the account's home and never $HOME, which is right for a real landing, so the demo's landing now makes its copies in the real `~/Library/Caches/mishmeret-land/`, and the folder
stays there after the demo's own is removed. On main its copies lay in its own folder, by the TMPDIR it sets.
test_the_demo_runs_to_its_end_and_leaves_nothing_behind passes all the same: it looks in the HOME it gave and in its temp folder.
If never fixed: whoever tries Mishmeret by README's first command, on a Mac, has a folder made in their own caches that the demo says it does not make; a demo stopped in its landing leaves its copies in it.
The mend, run: in the demo's environment (:92)

    "MISHMERET_TEST_COPIES": os.path.join(tmp, "copies"),

and in that test, after the count of REFUSED

    ran = re.findall(r"gate \(landing\).* in (/\S+):", out)
    assert len(ran) == 3 and all(t.startswith(os.path.realpath(tmp_path) + os.sep) for t in ran), ran

With both, tests/test_visitor.py: 12 passed, the real place not reached. The test's lines against the demo as built: RED, the three folders named. `_copies_place`'s sentence "The tests alone name another" then names
the demo too; whether the variable keeps its name is the builder's.

## LOW 1: a test lands in the reviewer's real folder

tests/test_ref_hook.py:58 makes an environment with every `MISHMERET_` name dropped, the tests' own place among them, and a row of its table (:109) is a real `land.py land ex-builder code`.
If never fixed: each run of the suite outside a fence makes a placeholder landing in the reviewer's own caches; it takes its copies away, but a suite killed in that moment leaves a folder,
and a real landing begun then names it.
The mend, run: `MISHMERET_TEST_COPIES=os.environ["MISHMERET_TEST_COPIES"]` in the `env.update` of :59: 15 passed, the real place not reached.

Both escaped the plan's review, which is mine: it ran the landing tests of one file and said "the suite's own landing tests" (R16).

## The question left to me: the variable that names the tests' place

A landing reads it from its own environment. Asked by access(2) from inside each of the two fences, of each file and folder on this machine that such an environment or its program comes from: none can be
written, and the project's tmux server is not reached. So no fenced role can set it for a landing outside. It is the form that MISHMERET_TEST_SLOTS has already.

## The forms (R65)

Written before the build's code was read. Source: mkdtemp(3), mkdir(2), symlink(2), Python's expanduser and mkdtemp, and each moment at which a landing can end.

| Form | The build |
|---|---|
| a Mac, outside a fence; inside one; another system | the place; the temp folder; the temp folder (the builder's test, Linux by a set name) |
| every maker of a landing's copies in land.py | one, `_copies_folder`; `gate` and `commit` make none |
| $HOME elsewhere; the variable empty | the account's own place |
| a link in the place's stead; a file; a parent that cannot be written | refused, in words, before the hold |
| the place there already and open to all | used as it is; its parent is the account's alone (700) |
| the place closed to its owner | a fault, not words; nothing makes that |
| a leftover: none; one; two; a file; a link; a closed folder; another landing running | no line; a line each for folders; none for a file or a link; named |
| a landing that lands, is red, is stopped, is killed | above |

Not run: the disk full while copying, another volume, Linux, a landing of a real project by this code: our pin has it at its next move.

## The builder's rows, and mine

- notes/gate-place/mutations.json: 12 of 12 RED, each at its own assertion. The double click's d1 to d7: RED; d7 is the break of #3117's LOW 1, at the line asked for. Its other 17 rows were not run again: the page's
  code has not changed.
- Five of mine on land.py's new lines: one RED; four GREEN on the piece's one test, not run on the whole file, so NOTE 1 and no finding: a place that cannot be made not put in words; another landing's folder gone
  between the listing and its date; one leftover named and not each; one folder shared by all landings. The build does each right, as run above but for the second.

## The plan's parts (R64)

In the build, each: `land`, `_copies_place`, `_copies_folder`; the tests' place in conftest.py; the test; REFERENCE.md's sentences, true as run; the rows and the manifest's entry; #3117's lines, row d7 and README's sentence. The plan's
"LOW 2" is the line at each landing. What a project brings: nothing, read in the diff.
R5: the folder is made by `fence.made`, the account's home read as slots.py does. Net lines in land.py: 29.

## The round (#3124): READY TO LAND

builder-gate-place-code at 2bf75dc14b813d10ab60b7e277bc9e10816e61f7, two commits on e4cf3a57. MEDIUM 1 and LOW 1 are taken with the mends above; the plan and `_copies_place`'s sentence name the demo. land.py is the same code but
for that docstring (its syntax trees compared), so the landings in the real place and the twelve rows were not run again.

- The whole suite at the head, on a copy, outside a fence, in four parts: 939 collected, 939 passed, none skipped. `~/Library/Caches/mishmeret-land` was not there before it and was not there after it; a landing that
  reaches the place makes that folder and leaves it, so none did.
- The demo as README has it run (`--no-wait`), outside a fence: rc 0, its three gates in its own folder, the real place not made.
- Row g13, by the drill's own `on_clone` and tests: unmutated passed, the place not made; mutated RED at the new line, the three folders of the real place named. In the manifest it stands as a clone's row, RED outside a fence alone,
  on a Mac, and says so. The drill's run of it makes the empty folder.

The plan's parts (R64): as above, and demo.py. Not run: as above.
