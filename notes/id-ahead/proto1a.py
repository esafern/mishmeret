"""Rule reach 1a's prototype: an id written ahead of its Board's record is refused (notes/PLAN-ID-AHEAD.md;
notes/design/rule-reach-2026-12-16.md). id_ahead_refusal(text, state, others): state(name) -> (last message, last
item, messages) for name None (this project's Board) or another project's name; others: the config's `projects`
names."""
import re

NUM = re.compile(r"(?<![\w&#])#(\d{1,6})(?![\w;])")
ITEM_WORD = re.compile(r"(?:Board|item|decision|question)\s*$")
BEFORE = 60          # "within a few words before": the characters read before a `#N` for a project's name
WINDOW = 20          # ahead by 1..WINDOW is a slip; further is no id of that Board (a count, an issue, a color)
FLOOR = 200          # a Board with fewer messages: its numbers are too close to every other number written


def id_ahead_refusal(text, state, others):
    for m in NUM.finditer(text or ""):
        n, before = int(m.group(1)), text[max(0, m.start() - BEFORE):m.start()]
        # the project's name as a word: not a path's part (`.mishmeret/board.py`), nor a role's (`girsa-builder`)
        # the name just before the number (mishmeret-verifier's LOW 2 on 08b63e6), as role_guard's ID_NAME_TO_NUMBER
        to_number = r"(?:'s|:)?\s+(?:(?:Board|item|message|decision|question)\s+)?\(?$"
        name = next((o for o in others if re.search(r"(?i)(?<![\w./-])" + re.escape(o) + to_number, before)), None)
        last_msg, last_item, count = state(name)
        if count <= FLOOR:
            continue
        item = bool(ITEM_WORD.search(before))
        last = last_item if item else max(last_msg, last_item)
        if 1 <= n - last <= WINDOW:
            board = f"{name}'s Board" if name else "this project's Board"
            kind = f"item #{last_item}" if item else f"message #{last_msg}"
            return (f"refused by the role guard [id-ahead]: #{n} is ahead of {board} (its last {kind}) - a number is "
                    f"copied from what board.py printed, never written before it is issued: send first, then write it")
    return None
