# The Board's tab icon linked by an address that changes with its bytes

A REQUEST from girsa-operator (project Girsa), Mishmeret's Board message #8 (2026-12-02 22:45). Whether and when was
the reviewer's: Board #11, answered "A - After #7" (land.py's release, landed 82cbc1f). Girsa's words: "link the icon
by an address that changes with the file, e.g. href="/favicon.png?v=<sha1 of the bytes, short>" ... the route answers
the same bytes whatever the query."

## The case

Since the OPTIONAL `favicon` (notes/PLAN-FAVICON.md, 2cfa795) a project's Board serves its own icon - but both pages
link the one address `/favicon.png` (board_server.py:30 and :496 at main 1a8418b), and Girsa's tab still shows
Mishmeret's mem. Girsa's reading: Chrome keeps a tab's icon in its own store by address and does not honour
`no-store` there, so an address that once gave the mem keeps showing it.

READ ON GIRSA'S LIVE BOARD (127.0.0.1:8450, read-only, 2026-12-02, before 23:37): `/favicon.png` answers 200, 3,125 bytes,
`Cache-Control: no-store`, sha1 329bbda - Girsa's `.mishmeret/favicon.png` byte for byte; the page links
`href="/favicon.png"`; `/favicon.png?v=1` answers 404 (the route matches the path exactly, :849). NOT MEASURED HERE:
Chrome's icon store itself - the claim is Girsa's; this plan does not depend on why the old icon stays, only on a new
address being fetched afresh, which is how a browser treats an address it has not seen.

## The change

- D1. At the server's start, after it reads the icon (ICON, :591-592), both pages' link becomes
  `/favicon.png?v=<sha1 of ICON, 12 hex>`: the address changes exactly when the bytes do. The pages themselves are
  served `no-store` (`_send`, :838), so a load always meets the current link.
- D2. The route serves the icon whatever the query (`self.path.split("?")[0]`, the house's form at :871 and :877); the
  bare `/favicon.png` too, for a page or bookmark that names it.
- D3. README's `favicon` line says it.

Not taken: a count check of the link in the templates at start (the `_rendered` table's way) - the icon test fails
on the same template edit, and the start needs no second guard for one string.

## The measure (a prototype of D1-D2 in the worktree; the brief's Python)

1. The icon test (`test_the_boards_pages_name_its_icon_and_the_server_serves_it`, three cases) now asks for the hashed
   link in both pages, computed in the test from the file's own bytes, and fetches both the linked and the bare
   address. Main's board_server.py: the two serving cases RED (the link without `?v=`); the prototype GREEN.
2. Three mutations, each alone in a copy of the tree, each RED in both serving cases:
   - f1, the link left as it was: the hashed link missing;
   - f2, the route matching the path exactly: the linked address 404;
   - f3, the hash of fixed bytes, not ICON's: the link's `?v=` wrong.
3. The suite: 248 collected, 248 passed (the test changed, none added).

## Files

- `mishmeret/board_server.py`: the link rewritten after ICON is read; the route's path without its query.
- `tests/test_board.py`: the icon test, above.
- `README.md`: the `favicon` line.

## Its costs and what it does not cover

- Each Board's address changes once, at the first start on a pin holding this - Mishmeret's mem too; the browser
  fetches the icon afresh then. A changed icon file still needs the server's restart (ICON is read at start, as
  before); after it, the next load shows it.
- It reaches a project at its pin: Girsa's at girsa-operator's bump (it offered to measure it on Girsa's Board).
- A tab already open keeps its icon until it is loaded again.
- Not measured: Chrome's own store (above), any other browser; Linux and Windows (nothing here is platform-specific).
