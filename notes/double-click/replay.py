"""The double click's replay (notes/PLAN-DOUBLE-CLICK.md), the full audit's geo.py written again for any tree's page.

    <the config's python> replay.py TREE RECORD SCRATCH SHARD SHARDS

For each real answer in RECORD (a Board's board.jsonl, read only) given on the page with another question open: that
moment's cards drawn by TREE's page, the option really chosen clicked, then a second press - with the pointer still,
4 px down from the option's lower edge, 4 px up from its upper one. Counts those that answered another question, and,
where one was held off, whether a press after a move is taken. Nothing is written but in SCRATCH, which is emptied."""
import collections
import importlib.util
import json
import os
import pathlib
import shutil
import sys

tree, record, scratch, shard, shards = sys.argv[1:4] + [int(x) for x in sys.argv[4:6]]
for k in list(os.environ):
    if k.startswith(("MISHMERET", "CLAUDE", "TMUX")):
        del os.environ[k]
pkg = os.path.join(os.path.abspath(tree), "mishmeret")
sys.path[:0] = [pkg, os.path.join(os.path.abspath(tree), "tests")]
from conftest import write_project  # noqa: E402

shutil.rmtree(scratch, ignore_errors=True)
os.makedirs(os.path.join(scratch, "board"))
os.environ["MISHMERET_CONFIG"] = str(write_project(pathlib.Path(scratch)))
os.environ["MISHMERET_BOARD_DIR"] = os.path.join(scratch, "board")
spec = importlib.util.spec_from_file_location("board_server", os.path.join(pkg, "board_server.py"))
bs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bs)
bs.LIVE.get = lambda: {}
base = json.loads(json.dumps(bs.board_view(), ensure_ascii=False))


def moments():
    """(the item answered, the letter, the cards open then) for each such answer."""
    st, out = {}, []
    with open(record, encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh if line.strip()]
    for e in rows:
        t, i = e.get("type"), e.get("id")
        if t == "item":
            st[i] = dict(e, answer=None, withdrawn=None, deferred=None, earlier=[], mockup_pages=0)
        elif t == "withdraw":
            st.pop(i, None)
        elif t == "defer" and i in st:
            st[i]["deferred"] = {"ts": e["ts"]} if e.get("on") else None
        elif t == "answer":
            if i in st and not e.get("via") and not st[i]["deferred"]:
                shown = [x for x in st.values() if not x["deferred"]]
                if len(shown) > 1 and any(o["key"] == e["answer"] for o in st[i]["options"]):
                    out.append((i, e["answer"], json.loads(json.dumps(shown))))
            st.pop(i, None)
    return out


state = {}


def route(r):
    u = r.request.url
    if "/api/board" in u:
        r.fulfill(status=200, headers={"X-Board-Hash": "x"}, json=dict(base, items=state["items"]))
    elif "/api/answer" in u:
        d = json.loads(r.request.post_data)
        state["sent"].append(d["id"])
        state["items"] = [x for x in state["items"] if x["id"] != d["id"]]
        r.fulfill(status=200, json={"ok": True})
    elif u.endswith("/"):
        r.fulfill(status=200, content_type="text/html; charset=utf-8", body=bs.PAGE)
    else:
        r.fulfill(status=404, body="")


def main():
    from playwright.sync_api import sync_playwright
    got = collections.Counter()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1300, "height": 1100})
        page.route("**/*", route)
        for i, key, shown in moments()[shard::shards]:
            got["moments"] += 1
            for how, edge, shift in (("still", 0.5, 0), ("down 4 px", 1, 4), ("up 4 px", 0, -4)):
                state.update(items=shown, sent=[])
                page.goto("http://127.0.0.1:8999/")
                o = page.locator(f'.opt[data-id="{i}"][data-key="{key}"]')
                o.wait_for()
                o.scroll_into_view_if_needed()
                b = o.bounding_box()
                x, y = b["x"] + 60, b["y"] + min(max(b["height"] * edge, 2), b["height"] - 2)
                page.mouse.click(x, y)
                page.wait_for_function(f"!document.getElementById('item-{i}')")
                page.wait_for_timeout(30)
                meets = page.evaluate("([x, y]) => !!(document.elementFromPoint(x, y) || document.body)"
                                      ".closest('.opt')", [x, y + shift])
                page.mouse.move(x, y + shift)
                page.mouse.down()
                page.mouse.up()
                page.wait_for_timeout(40)
                other = len(state["sent"]) > 1
                got[f"{how}: on an option"] += meets
                got[f"{how}: answered another"] += other
                if meets and not other:
                    page.mouse.move(x + 20, y + shift)
                    page.mouse.move(x, y + shift)
                    page.mouse.down()
                    page.mouse.up()
                    page.wait_for_timeout(40)
                    got[f"{how}: taken after a move"] += len(state["sent"]) == 2
        browser.close()
    print(json.dumps(got))


main()
