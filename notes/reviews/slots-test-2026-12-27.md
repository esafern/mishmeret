# Two tests of the slots wait for the holder's words: the check (#2969)

mishmeret-verifier, 2026-12-27. builder-slots-test at 99daae2361251b12e7dd71a826c14b3106e2c047, from main ecc391a7; notes/PLAN-SLOTS-TEST.md.

Verdict: **READY TO LAND**. One LOW and one NOTE, both older than this commit; neither holds it.

- THE SUITE, in four parts at once: 875 passed, none skipped.
- THE CASE: main's gate at b4b663fa, 1 failed, by the builder's word; its log not read. Main's file failed here once too by itself, in that
  test, on the starved machine; the failure's words were not kept.
- THE CAUSE IS THE ONE NAMED. Each start of slots.py slowed by 1.5 s, nothing put between the command's start and its words: main fails in one
  run of four, each held slot "?, ? (pid ?), since ?, by `run` ?". With 1 s between the two steps, both tests fail on main, in those words.
- THE MEND HOLDS: with that 1 s, the file's 10 tests pass; with each start slowed by 1.5 s the first test passes, four runs of four.
- THE OTHER TESTS OF THE FILE, each read: none reads a holder's words after waiting for the lock alone.
- slots.py NEEDS NO CHANGE: a slot with no words yet is printed with `?`, as holder() says, and is held all the same.
- THE ROWS: the 25 of notes/job-slots/mutations.json that change slots.py, against the two tests, on main and on the mend: the same six RED, at
  the same assertions. The other eight tests are the same text. Not run: the seven rows of other files.

LOW. A SECOND RACE IN THE FILE, not this one, and older: test_a_wait_ends_when_a_place_is_free holds four slots for `sleep 2` and starts two
programs meanwhile. With each start slowed by 1 s, it fails on main in the one run, and on the mend four runs of five: the second job finds
its place free and says no "waits for". At 1.5 s it passed once on each, at 0.7 s each time. A start took 0.04 to 0.10 s here at 0% idle, so it needs one ten times slower. If never fixed, a gate on a machine
starved further is red again. With `sleep 5` it passes: three runs at 1 s, two at 1.5 s, one as it stands.

NOTE. tests/test_fence.py:184, "a slot, its words written", reads the words 1 s after the command's start: the same fault, with that margin.
Run: with the words 1 s late it passes, 1.5 s late it fails.

Probes: `.night/verifier-keep/st/`.
