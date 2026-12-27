# A click on a path opens the file (Board #10 A): the plan's review (#2882, #2884)

mishmeret-verifier, 2026-12-27. notes/PLAN-BOARD-OPEN.md with its prototype, builder-board-open: run at 56d93db8, the findings again at
afacbefb (the look), the verdict at 7e6f3d14a66c549fb3970649442ea54e03ebb861 (the mutation rows; no code since afacbefb).

Verdict: **READY ONCE REVISED**. Three LOW, four NOTES. The next commit is the build's check, plan and all.

## The case

Holds: the reviewer's A of 2026-12-02, and measure.py run again. The page's own pattern in node gives the same links as measure.py's
Python form of it: 4,659 on our record, 14,389 on the first project's (links.mjs).

## The four places asked about

1. THE PATTERN. Of 18,863 links drawn, wrong by form as far as sort.py could sort them: 14 lists (a.py/b.py), 2 hosts' names, 3 that
   begin inside a longer name; no wrong file opens. Files named whole with no link (missed.py): 165 with no extension, 10 dotfiles, 2
   with a digit for extension, 6 glued to something. 48 ms for our whole record, 2 ms at most for eight lines made to slow it.
2. THE ROUTE. `open -t`, a list, a regular file: nothing runs. A role gains nothing: the guard lets `open` through today, and a fenced
   role has neither `open` nor the Board's port.
3. THE CLICK, in Chromium, WebKit and Firefox (test_vprobe.py): in an option, a path by mouse, Enter or Space and an address by mouse or
   Enter do not answer. The control does (test_vcontrol.py). With main's condition an address answers, by Enter too.
4. COPY ON SELECT works on a path in the body, in all three.

## Findings

LOW 1. A click that does nothing and says nothing. The condition asks whether anything is selected, not whether this press selected it.
With words selected anywhere, a path in an option does not open, nor at the next click: a button's click never clears a selection (all
three browsers; 7 options of 2,047 hold a path). And a path just selected does not open at the first click (Chromium, WebKit). Mend,
tried in all three: `getSelection().isCollapsed || selAt().every((x, i) => x === pressedAt[i])` (test_vsel.py, test_vfix.py).

LOW 2. The server gone, at each restart: the click says nothing (the design's condition 5). Mend tried: a `.catch` on the fetch.

LOW 3. 33 links of ours and 136 of the first project's are files of no text, up to 3.4 GB, given to an editor that saves by itself.
Mend tried on every linked file (nul.py): a NUL in the first 8,000 bytes refuses those 169 and no text; an OSError needs its words.

NOTES. (1) 20 of our links end inside a pin, 14 of them .claude/briefs/core.md; its files are writable. To the operator. (2) `open` has
no timeout, /api/start has. (3) A double-click opens too, twice in an option. (4) A button's words cannot be selected, so a drag over a
path in an option opens it.

## Not run

`open -t` on a real file; the whole suite; the 25 rows, left for the build's check. The 158 placeholders not counted. The two tests and
copy on select's: 3 passed, at 56d93db8 and at afacbefb.

A fault of my own on the way: the first test_vsel.py clicked at cards below the window, and read as "nothing opens" everywhere; each card
is scrolled into view, and the script now stops if one is not.

Net code lines: 58 of the product. R5: no function gives a role's trees (`worktrees` searched in mishmeret/); config.expand is used, and
the page's own selAt is there for LOW 1. Scripts: `.night/verifier-keep/b10/`.
