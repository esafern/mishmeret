# Plan: the Board's links to an item (Board #165 A)

## The case

`board.py ask` prints a link to its item, `<the Board>/#item-N`, and a role gives it to the reviewer. The page follows
`#qa-N` alone: an item's link leaves the reader at the top of the page. An item that is deferred, answered or withdrawn
is not even in the list that shows. Roles were told to write the Board's plain address instead.

## The design

`goToQA()`, the one place that follows a link, takes both. For an item it opens the list that holds it now (waiting,
deferred, or answered and withdrawn) and brings the card into view. A number that is no item changes nothing. The
views of messages, tokens, landings and visitors close first: before, the last three stayed over a `#qa-N` link too.

The function keeps its name, which test_board.py reads.

NOT BUILT: a second click on the link of the address the page already has. The browser sends no event for it.

## Files

mishmeret/board_server.py, tests/test_board.py, notes/item-links/mutations.json,
.claude/skills/mutation-drill/manifest.json.

## The tests

test_a_link_to_an_item_opens_the_list_that_holds_it, the real page in a headless browser: a link at the page's load, and
on an open page to a withdrawn, a deferred and a waiting item, to no item, and to a question, two of them with another
view open; no error on the page. 6 mutations, each RED.
