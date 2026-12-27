# Plan: a click on a file's path on the Board opens the file in the text editor

mishmeret-builder, 2026-12-27, on Board #10 A (the reviewer, 2026-12-02: "Open in the text editor"). The design and its
conditions 1 to 5 are mishmeret-architect's, notes/design/board-open-file-2026-12-02.md. The look is girsa-ui-steward's.

## The case

The reviewer reads a path on the Board and has no way to the file but to select it, copy it and open it by hand. Their
words: "when sharing a fullpath to a local file on the board - make it clickable"; "I need a good way to see the file".

Counted by `python3 notes/board-open/measure.py CONFIG...`, on both records, with the page's own pattern:

| Board | records with text on the page | that name a path to link | links | a file is there now |
|---|---|---|---|---|
| ours | 3,217 | 2,005 | 4,616 | 4,057 (88%) |
| the first project's | 14,887 | 7,172 | 14,240 | 12,361 (87%) |

Another project's roles name 37 relative paths on ours and 148 on the first project's: no tree here, so no link.

## What the prototype found

It is on this branch, and its tests pass.

1. A PATH WITH NO EXTENSION IS NOT LINKED. Of those from `~/` or `/`, 58 of 1,161 on our record are a file now, and 48 of
   3,655 on the first project's. The rest are folders, or nothing: a link on each would be a dead click.
2. A REAL LINK WOULD TAKE COPY ON SELECT AWAY from every path. A drag that starts in an `<a>` moves the link and selects
   nothing. Measured in Chromium and WebKit. The path is a `<span role="link">`.
3. CHROMIUM SELECTS NOTHING in inline text that can take the focus (`tabindex`); WebKit does. So a path drops its
   `tabindex` while the button is down. The keyboard keeps it: Tab, then Enter.
4. A FAULT ON MAIN, found on the way: a click on an address in an open option's text opens it AND sends the option as the
   reviewer's answer. 2 of the first project's 1,490 options hold an address, none of our 555. One condition mends it.

## What to build

1. THE PAGE, `linkify(s, role)`: the one pattern, beside the address's. A path has a folder and an extension, and starts
   from `~/`, from `/`, or in the tree of the role whose words they are. The link's text is what opens; a `:line` stays
   outside it as plain text. No link after a placeholder's end or a variable (`<pin>/x.py`, `$T/x.py`): none of the 158 on
   the two records was a file. Its six callers pass the role.
2. THE CLICK posts the path and the role to `/api/open`. A drag that selected text opens nothing. A path in an option
   opens, and does not answer the question; an address there no longer does either (4 above). THE LOOK is
   girsa-ui-steward's (#2883): the text's own color, a dotted underline in the muted color, solid under the pointer or
   the focus. A sign of its own at the window's foot, never over the options, says "Opened <the file>" for 4 seconds or
   "Not opened: <why>" for 8, to a screen reader too (`role="status"`). "Copied" stays as it is.
3. THE SERVER, `/api/open`, beside `/api/start` and behind the same checks: `open -t -- FILE`, an argument list, no shell.
   `named_file()` finds the file: links followed, a regular file alone. A relative path is looked for in each of the
   role's trees, in the config's order, and in the root for a role with none. A folder, a missing file, a file that
   cannot be read, a role with no tree, a machine that is not a Mac, `open`'s own refusal and its silence past 60
   seconds are each said to the page. A server that is gone, as at each restart, is said by the page itself.
4. A FILE THAT IS NOT TEXT IS REFUSED, in words: a NUL in its first 8,000 bytes, git's own test. The editor would show
   its bytes, and TextEdit saves by itself. 33 links on our record and 136 on the first project's name one (images,
   films, archives); the test refuses those 169 and no text file (the verifier's #2885, LOW 3).
   A FILE IN A PIN IS REFUSED TOO, in words (Board #212 A, 2026-12-27, after the landing): `/.pins/` in its real path,
   so a link that leads into one as well. Every role runs from a pin, and nothing would notice a stray key there.
5. WORDS ALREADY SELECTED DO NOT STOP A CLICK (its LOW 1): a click in a button never clears a selection, so a path in an
   option had opened nothing, and said nothing. Only a press that itself selects opens nothing.

## Files

- `mishmeret/board_server.py`: the page and the route.
- `tests/test_board.py`: two tests, one of the route with `open` stubbed, one of the real page in Chromium.
- `notes/board-open/measure.py`, `notes/board-open/mutations.json`, and its row in the drill's manifest.
- `README.md`, "The Board": one line. docs/REFERENCE.md describes no part of the page, so it gets none.

## The tests, each red with its rule taken out

`-t`; the origin check; a regular file alone; links followed; the later tree; the root for a role with none; another
project's role; the Mac alone; `open`'s refusal said; each part of the pattern (the extension, the placeholder, the
longer name, `:line`); the role's words alone; the option not answered, by a path and by an address; the drag; the Enter
key; the `tabindex` dropped, and given back; the role sent with the path; words selected before; a server gone; a file
that is not text, or cannot be read; `open` that never returns. AS RUN: 31 rows, 31 RED, each where its rule is checked. How long the sign stays, and the look, have no test.

## Not built

- A list of folders that may be opened, and going to the line (the design).
- A path in a corner's rows: they are cut to two lines, their whole text on hover.
- The main clone tried after a role's own trees: 44 more files on ours, but from another branch than the role named.
- A file that is not text opened in its own application: that is plain `open`.
- The same words for a server that is gone on Start, Later and an answer, as silent on main: another piece.
- A double-click held to one opening: in an option it posts twice, which with `-t` does no harm.

## What it costs

- TextEdit saves by itself, so a stray key changes the file; git shows it in a role's own folder. The reviewer took that
  risk. 20 of our links end inside a pin, 14 of them `.claude/briefs/core.md`: those open nothing now (4 above).
- A drag over a path in an option opens it, since a button's words cannot be selected.

## What is not measured

- `open -t` on a file that exists: it puts a window on the reviewer's screen. On a missing one it answers with words and
  exit 1, with `--` and without. The first click after the pin's move is the check, and the operator is told so.
- Firefox does not start in my fence; the verifier ran the click and the copy there, outside it. Linux and Windows: the
  route says that it opens nothing.
- A file with an extension that holds a secret shows on the screen when it is clicked. The path is shown before the
  click, and no role sees what opens.
