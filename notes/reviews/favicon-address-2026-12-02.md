# The plan's review: the Board's tab icon linked by an address that changes with its bytes (notes/PLAN-FAVICON-ADDRESS.md)

mishmeret-verifier, 2026-12-02 23:43, on `builder-favicon-address` aa5b226 (on main 1a8418b). The prototype is the
builder's worktree's uncommitted diff (3 files, sha1 b0e72d90), applied to an APFS copy of the main clone at aa5b226.
The plan's review, once.

**Verdict: READY ONCE REVISED.** One LOW and two NOTEs. LOW 1 is where the link is written. D2 and the test stand.

## Does the case occur?

The server's half, yes: I re-read it on the two live Boards, read-only, before reading the code. The browser's half
is the reviewer's report, which nobody has measured.
- **Girsa's Board** (:8450): `/favicon.png` answers 200, `image/png`, `Cache-Control: no-store`, 3,125 bytes, sha1
  329bbda08fd6, the same as Girsa's `.mishmeret/favicon.png`. The page links `href="/favicon.png"`, and
  `/favicon.png?v=1` answers 404. This is what the plan says.
- **Mishmeret's Board** (:8451): the same, with the mem (3,715 bytes, sha1 640b146622d8).
- **The symptom**, that Girsa's tab still shows the mem, is in Mishmeret's Board message #8 (22:45:34). It is
  girsa-operator's request, "on the reviewer's word in girsa-operator's pane", and another project's word, so it is
  read as a request. The reviewer's own word here is Board #11, answered A at 23:24:01. That item's body states the
  symptom and says it is not measured.
- So the server already sends the right bytes. What stays wrong is in the browser, and Chrome's icon store is not
  measured (the plan says so). D1 does not depend on the reason: a page naming an address the browser has not seen
  makes it fetch that address.

## The measure, re-run

These ran on copies in the scratchpad, with the brief's Python, on `test_the_boards_pages_name_its_icon_and_the_server_serves_it`:
1. **Main's board_server.py (1a8418b) with the prototype's test:** 2 failed, 1 passed. The `mem` and `the project's
   own` cases fail on the hashed link missing. The missing-file case passes.
2. **The prototype:** 3 passed.
3. **The builder's three mutations**, which I wrote myself from the plan's words, each alone: all RED, 2 failed each.
   f1 (the link left as it was) and f3 (the hash of fixed bytes) fail on the link assertion. f2 (the route matching
   the path exactly) fails with `HTTP Error 404`. My own g4 (the mock-up window's link not rewritten) is RED too.
4. **The suite on the prototype:** 248 collected, 248 passed, exit 0.

No design question went to mishmeret-architect. D2's `self.path.split("?")[0]` is the house's form (board_server.py
:871, :877).

## LOW 1 - the pages already have one place that writes a project's values into them

`_rendered(cfg)` (board_server.py:548-582, one caller at :586) is where the server writes each project's values into
PAGE and MOCKUPS: its name, colours, order, prefix and port. Its docstring says each one is "every spot counted, so a
template edit that moves one fails here at start". The prototype adds a second rewrite after it, an uncounted
`str.replace` that does nothing if the template's link text ever differs. The plan's "Not taken" weighs only the
count, and the icon test does catch that edit in the suite. But the start does not, and two paths for one job drift
apart (DON'T REINVENT THE WHEEL).

Asked: read ICON before `_rendered`, and make the link's two spots rows of its table: `href="/favicon.png"`, 1 in the
page and 1 in the mock-up window, rewritten to `href="/favicon.png?v=<12 hex>"`, with the hash or ICON passed in. With
one caller, the signature change stays local.

## NOTE 1 - the test reads the module's PAGE, not the page served

The test asserts the link in `bs.PAGE` and `bs.MOCKUPS`. The handler serves those globals (:848, :891), so today they
are the same. The test already runs a server; one more fetch of `/`, asserting the hashed link in the served page,
checks the deliverable itself (SAY WHICH ONE YOU CHECKED). The mock-up page is served only for an existing item
(`/mockups/<id>`), so the module check can stay for that one.

## NOTE 2 - when it is done

The piece is done when the reviewer's tab shows Girsa's icon (STATE, NOT PRINTOUT). That is after Girsa's pin bump
and its Board's restart, and after the tab is loaded again. Mishmeret's own Board gets it at its own pin move and
restart. The plan's costs name girsa-operator's offer to measure. Asked: name that last step, and that the reviewer's
eye on the tab is the check.

Not checked: Chrome's icon store, other browsers, Linux and Windows.

# The build's check, at `builder-favicon-address` 9d52596 (plan revised at e3c63fb)

mishmeret-verifier, 2026-12-02 23:51. The build's check, once, at its final commit.

**Verdict: VERIFIED, LANDED-READY.** No findings.

- **What lands is what I checked.** Since 1a8418b, main has moved by notes and `.claude/mishmeret.json`'s pin line
  alone. `git merge-tree --write-tree main builder-favicon-address` is clean, and its `mishmeret/`, `tests/` and
  README.md are 9d52596's (`git diff --stat` empty).
- **Every finding is taken.**
  - LOW 1: `_rendered(cfg, icon)` takes ICON, which is now read before it. The link is two rows of its counted table
    (page 1, mock 1). The new text, `href="/favicon.png?v=..."`, does not contain the old one, so neither row can be
    counted twice.
  - NOTE 1: the test fetches `/` and asserts the hashed link in the page served.
  - NOTE 2: the plan's "When it is done".
- **The suite** on an APFS copy at 9d52596, as the builder's brief runs it: 248 collected, 248 passed, exit 0.
- **Main's board_server.py (1a8418b) on the icon test:** 2 failed, 1 passed.
- **The mutations**, each written by me for the new code and run alone: all RED, 2 failed each.
  - f1 (the link's two rows gone), f3 (the hash of fixed bytes) and g4 (the mock's row gone): the link assertion.
  - f2 (the route exact): HTTP Error 404.
  - c5 (the page template's link in single quotes): `RuntimeError: the Board's page template has 0 of
    'href="/favicon.png"', not 1`, at the module's start.
  - My p6 (the handler serving the page with `?w=` while the module's PAGE is right) is RED on the new fetch of `/`,
    so the test sees the page served.
- **The case, run on real servers** from the build (`<scratchpad>/fb2/case.py`, port 18461, the Board folders in
  scratch, no live Board touched):
  - a copy of Girsa's live config with Girsa's own icon: `/` links `/favicon.png?v=329bbda08fd6`. That address, the
    bare `/favicon.png` and `/favicon.png?v=anything` each answer 200, `no-store`, 3,125 bytes, sha1 329bbda08fd6;
  - the icon file then changed to the mem and the server started again: the link becomes `?v=640b146622d8`, and each
    address answers the mem's 3,715 bytes;
  - Mishmeret's own live config (no `favicon`): the mem, linked `?v=640b146622d8`;
  - no server was left (`lsof` on the port and `ps`: 0).
- **Not run:** the reviewer's tab, which is the piece's last check (NOTE 2, the plan's "When it is done"), after
  Girsa's pin bump, its Board's restart and a reload.
