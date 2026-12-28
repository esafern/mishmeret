# "A missing pin" in docs/REFERENCE.md: the check (#3051)

mishmeret-verifier, 2026-12-28. One paragraph, owed by notes/PLAN-SHIM-READER.md, builder-missing-pin-text at b7c7eeb72aaf8d4f7dd838e251624d75b9d081ae on main
e233e703: **NOT YET** (#3052). Two sentences say more than the programs do; words were offered for both.

- LOW 1: setup_project.py says that a shim differs from the shipped one, not where, and looks for it in `.claude/` alone.
- LOW 2, older words: with a closed entry inside the clone, ToolSearch passes still. It reads no file; the shims are right, the sentence is not.
- THE REST HOLDS, asked of the hook itself with the pin missing, by our own shim and by mishmeret/project_shim.py, 14 cases each, every answer alike.
- "Every project's shim has the lines": read in all three, on each main.

## The second head, e958847098880597f0bbda9ad540d8be89c8b222 (#3053): READY TO LAND

Both sentences in the words offered, and nothing else. The tests that read the document: 46 passed. The whole suite at b7c7eeb7: 918 collected, 918 passed, none skipped.

Not run: a real session with its pin missing. One NOTE, the guard's too, on the Board alone. Probes: `.night/verifier-keep/pn/` (pintext.py, setupsays.py).
