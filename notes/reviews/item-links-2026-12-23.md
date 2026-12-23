# The Board's links to an item (2026-12-23)

c073192c8b207a9832f23d37b68e5b2dba492f58 (builder-item-links, one commit on f5e7c30; mishmeret-builder's #2204, on Board
#165 A), read against notes/PLAN-ITEM-LINKS.md. Rebased before its landing to
9c23811b586daf802e0340d5480f66166521879b, on 929d92b: the same change by patch-id (fcda06fc), only notes beside it.

Verdict: **READY TO LAND** at 9c23811, two NOTES.

## The checks, each on a copy

- The gate at 9c23811: 515 passed, rc 0. The rest ran on c073192.
- THE CASE (links.py): a copy of our own Board's record, the real page in a headless browser, each of its 168 items'
  and 9 Q&As' links followed. Before, no item's link brought its card into view; at c073192 all 168 and all 9 do, with
  no error on the page. All 168 are answered or withdrawn; the builder's test opens the waiting and deferred lists.
- The mutations, run again alone: the builder's 6 RED, each for its own reason.
- The page's own refresh under a link (shift.py): the list stays; with one card more above, the card slides from 449 to
  744 pixels of 673. The page does so on every list, link or no link.
- What else leaves a view over a list (views.py): nothing. From the tokens' and the visitors' views each button that
  shows closes the view; "Deferred" is hidden there.

## Findings

- NOTE 1. The slide above: a reader on a long list loses the place when an item is answered or withdrawn meanwhile.
- NOTE 2. On an open page, a link to an item asked in the last 5 seconds does nothing and is not tried again. A link
  opened in a new tab reads the Board first, and works.

## The plan's parts (R64)

All four files are in the build. Net: 5 code lines added and 2 taken out in board_server.py. R5: goToQA is the one
function that opens a list at a card, and the build extends it.

Owed: the links work once our own pin moves to the commit and the Board's server is started again, the operator's.
Not run: Safari, Firefox, Girsa's Board.
