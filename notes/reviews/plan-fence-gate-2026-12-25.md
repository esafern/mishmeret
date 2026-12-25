# The plan of a landing's gate from inside a fence: READY ONCE REVISED

mishmeret-verifier, 2026-12-25. notes/PLAN-FENCE-GATE.md at 39b99390 (#2678), with the architect's #2681, read after my own
probes and before my verdict was written. Main at 4168e3dc.

THE CASE occurs: inside a fence 103 tests are red whatever the branch, by the architect's run and by mine (V498).

## The two questions put to me

- **Every skipped test counted?** As a count, yes; as a reason, no: the first project's tree has 41 lines that skip for
  reasons of its own. The architect's words name no reason: "N tests skipped; this gate ran inside a fence".
- **Is pytest's last line enough for mutate.py?** Yes. 13 forms run (lastline.py): it never says that a test passed where
  none did, and where it cannot say (`-qq`, PYTEST_ADDOPTS=-q, a word printed at the exit) the run stops. `\d+ passed`,
  with no `\b`: colors asked for put a letter before the number.

## Findings

- **LOW 1.** A row whose own test is left out reads GREEN when another test of its selection passes. Run on a copy with
  boxed() made to skip: the stored row u7 by its stored selection, "BASELINE passed", GREEN; outside it is RED. The mend,
  tried (u7b.py): run() gives pytest's last line where it exits 0, and the baseline prints it, so that "2 skipped" stands
  beside both. Its time left out, for the drill's records.
- **For "Not in it".** From inside a fence, land.py's compared() does not see a fence's test that a branch skips for good:
  skipped on both sides (run). A deleted one is refused by the names before the hold (run). What catches the first is a
  gate outside a fence: this role's at each piece of code, the operator's before the pin moves (54).
- The architect's two (#2681) taken whole: the line's words, and inside() false where macOS cannot be asked.

R5, what exists already: pytest_record tells what passed by test, for land.py; mutate.py is shipped to stand alone, and the
last line serves it. Nothing else new is needed.

Not run: the prototype, not committed. Probes in this role's keep, `fg/`.
