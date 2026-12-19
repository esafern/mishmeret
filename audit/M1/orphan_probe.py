"""A message for a second session that has finished: who can mark it done?

usage: python3 -I audit/M1/orphan_probe.py MISHMERET_TREE WORKDIR
Writes a placeholder project's config and Board in WORKDIR only (tests/conftest.py's project_config)."""
import json
import os
import sys

tree, work = sys.argv[1], sys.argv[2]
sys.path[:0] = [os.path.join(tree, "tests"), os.path.join(tree, "mishmeret")]
import conftest  # noqa: E402
cfg = conftest.project_config(work)
path = os.path.join(work, "config.json")
with open(path, "w", encoding="utf-8") as fh:
    json.dump(cfg, fh)
os.environ["MISHMERET_CONFIG"] = path
for v in ("CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_AGENT", "MISHMERET_ROLE", "PI_SESSION_ID"):
    os.environ.pop(v, None)
import board  # noqa: E402

m = board.send("ex-operator", "ex-builder", "please do X", for_="ex-builder-2")
print("sent", m["msg"], "for", m.get("for"))
board.landed("ex-builder", "- done with Y", session="s2", address="ex-builder-2")   # the second session finishes
for who in ("ex-builder", None):
    try:
        board.done(m["msg"], "ex-builder", who)
        print(f"done by address {who or 'ex-builder (default)'}: marked")
    except ValueError as e:
        print(f"done by address {who or 'ex-builder (default)'}: refused - {e}")
print("open for ex-builder-2:", [x["msg"] for x in board.unacted("ex-builder", None, "ex-builder-2")])
print("the role's own inbox:", [x["msg"] for x in board.unacted("ex-builder", None, "ex-builder")])
print("inbox --all:", [x["msg"] for x in board.unacted("ex-builder")])
