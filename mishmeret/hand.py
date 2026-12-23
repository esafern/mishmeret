"""THE HAND (notes/PLAN-FENCE.md, piece 1; Board #154 A): one process outside every session writes the Board's record
for the roles that the config's `fence.hand` names. Each has a DOOR to it, a Unix socket of its own in
<state_dir>/doors, and who asks is the door's role, never the request's word. A request is one line of JSON,
{"do": NAME, "with": {...}}, NAME one of board.py's writing functions on its list (board.BY_DOOR); the reply is one
line, {"row": ...} or {"no": why}.

    python3 hand.py            open the doors and serve, until it is stopped

The caller's side is board.py's: it sends a session's writes here when the start line gave the session a door
(MISHMERET_DOOR), and writes by itself when not. Both take the record's own lock, so they work side by side. IT CLOSES
NOTHING ALONE: until a role's fence is up, that role can still write the record directly."""
import inspect
import json
import os
import re
import socketserver
import sys
import tempfile
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import board    # noqa: E402
import config   # noqa: E402

LIMIT = 1 << 20         # bytes in a request
WAIT = 5                # seconds a silent caller is waited for
PATH_LIMIT = 103        # bytes of a socket's path: macOS holds 104, its end mark among them (Linux 108)
WRITING = threading.Lock()      # one request at a time: the functions read the record's kept parse before its lock


def door_of(role, cfg):
    """The path of `role`'s door, in the main clone's state folder."""
    return os.path.join(config.expand(cfg["state_dir"], config.main_clone(config.root())), "doors", role + ".sock")


def _plain(value):
    """Whether `value` is a word, a number, a yes or no, nothing, or a list of these: what board.py's functions take."""
    return value is None or isinstance(value, (str, int)) or \
        isinstance(value, list) and all(x is None or isinstance(x, (str, int)) for x in value)


def _answered(because):
    """ValueError unless `because` begins with an item of the Board and the reviewer's answer to it, "Board #N X", as
    the page took it. An answer that a role relayed is that role's word: any door can write one."""
    m = re.match(r"Board #(\d+) ([A-Z])\b", because)
    said = (board.items().get(int(m.group(1))) or {}).get("answer") if m else None
    if not said or said.get("via") or not re.match(re.escape(m.group(2)) + r"\b", said["answer"]):
        raise ValueError(f"--because {because!r} names no answer of the reviewer's on the Board's page: it begins "
                         "\"Board #N X\", an item and its answer - ask on the Board, and wait for the click there")


def _verified(lander, role, tip, sha, because):
    """ValueError unless the verifier's READY TO LAND to `role` covers `sha` on `tip`: git remakes the rebase of a head
    that the verdict names, and what it makes is `sha`'s own tree, or differs from it in documents alone."""
    if role == lander.VERIFIER:
        if not because:
            raise ValueError(f"{role} verifies the others' code, not its own: its landing names the reviewer's answer")
        return
    last = {m["head"]: m["verdict"] for _, m in sorted(board.messages().items())        # a later word on a head counts
            if m.get("role") == lander.VERIFIER and m.get("to") == role and m.get("head")}
    top = config.main_clone(config.root())
    for head in [h for h, word in reversed(last.items()) if word == board.LANDS]:
        base = lander.git(top, "merge-base", head, tip)
        made = base.returncode == 0 and lander.git(top, "merge-tree", "--write-tree", "--merge-base",
                                                   base.stdout.strip(), tip, head)
        if made and made.returncode == 0:       # 1: a conflict, solved by hand in the branch - the verifier's again
            other = lander.said(top, "diff", "--name-only", "--no-renames", made.stdout.split()[0], sha).split("\n")
            if all(f.endswith(".md") for f in other if f):
                return
    raise ValueError(f"no READY TO LAND from {lander.VERIFIER} to {role} covers {sha[:8]}: rebased by git on main, no "
                     f"head it names gives this code - send {lander.VERIFIER} this head")


def land(role, branch, sha, kind, plan=None, because=None, session=None):
    """THE LAST STEP OF A LANDING (item 4 of the plan): `sha`, which `branch` holds, made main's tip in the main clone.
    Each question is asked here again, with main's own code, lanes and record: land.py ran in the role's session, and
    its word is the role's. No test is run: it would run a branch's code outside every fence."""
    import land as lander
    top = config.main_clone(config.root())
    try:
        where = lander.Where(top)
        main, named = where.main_branch, config.load()["guard"].get("main")
        if named and main != named:
            raise ValueError(f"the main clone has {main} checked out, not {named}")
        tip = lander.said(top, "rev-parse", f"refs/heads/{main}")
        if kind not in ("notes", "code"):
            raise ValueError(f"a landing is of notes or of code, not {kind!r}")
        if lander.git(top, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}").stdout.strip() != sha or \
                branch == main:
            raise ValueError(f"no branch {branch!r} is at {sha}")
        if lander.git(top, "merge-base", "--is-ancestor", tip, sha).returncode:
            raise ValueError(f"{main} moved: it is at {tip[:8]}, which {branch} does not hold - land again")
        if because:
            _answered(because)
        if kind == "code" and lander.LAND_VERDICT:
            _verified(lander, role, tip, sha, because)
        rng = f"{tip}..{sha}"
        with tempfile.TemporaryDirectory() as copy:
            if kind == "code" and role == lander.BUILDER and not plan:
                raise ValueError(f"a code landing of {role} names its plan")
            if plan:                                # as the branch has it: main's tree has no new plan yet
                text = lander.said(top, "show", f"{sha}:{plan}")
                plan = os.path.join(copy, os.path.basename(plan))
                with open(plan, "w", encoding="utf-8") as fh:
                    fh.write(text + "\n")
            bare = lander.unworded(top, role, rng, because) if because else []
            if bare:
                raise ValueError(f"outside {role}'s lane without the words {because!r}: {', '.join(bare)}")
            failed, said = lander.lane_check(top, role, doc_only=kind == "notes", rng=rng, because=because, plan=plan)
        if failed:
            raise ValueError(f"main's lane check refused {rng}:\n{said}")
        with lander.main_lock(where, f"{role}'s landing of {branch}, by the hand"):
            if lander.said(top, "rev-parse", f"refs/heads/{main}") != tip:
                raise ValueError(f"{main} moved while the landing was checked: land again")
            held = board.hold_refusal(board.held(), role, session)
            if held:
                raise ValueError(held)
            # the token on this one git process alone, as land.py gives it (the ref hook)
            merged = lander.git(top, "merge", "--ff-only", sha, env=dict(os.environ, MISHMERET_LANDING=sha))
        if merged.returncode:
            raise ValueError(f"git merge --ff-only refused: {(merged.stderr or merged.stdout).strip()}")
    except lander.Refused as e:
        raise ValueError(str(e)) from None
    return {"landed": [tip, sha]}


OWN = {"land": land}            # what the hand does itself, each asked for by `role`; the rest is board.BY_DOOR


def run(door, request):
    """What `door`'s request gives - the row it writes, a landing's two shas - or ValueError with why not."""
    if not isinstance(request, dict) or set(request) != {"do", "with"} or not isinstance(request["with"], dict):
        raise ValueError('a request is {"do": NAME, "with": {...}}')
    what, given = request["do"], dict(request["with"])
    if not isinstance(what, str) or what not in board.BY_DOOR and what not in OWN:
        raise ValueError(f"no request {what!r}: one of {', '.join([*board.BY_DOOR, *OWN])}")
    bad = [k for k, v in given.items() if not _plain(v)]
    if bad:
        raise ValueError(f"{what}: {', '.join(bad)} is no word, number or list of them")
    who = board.BY_DOOR.get(what, "role")
    named = given.pop(who, None)
    if named not in (None, door) and what != "answer":
        raise ValueError(f"this door is {door}'s: it takes nothing as {named!r}")
    given[who] = door                           # an answer relayed carries the role that relayed it (19)
    for key in ("address", "sender"):           # a second session's, of this role alone
        if given.get(key) is not None and board.address_role(given[key]) != door:
            raise ValueError(f"{key} is {door} or a second session of it, not {given[key]!r}")
    if what == "send" and given.get("verdict") == board.LANDS:
        verifier = config.load()["land"]["verifier"]
        if door != verifier:
            raise ValueError(f"{board.LANDS} is {verifier}'s word, not {door}'s")
    write = OWN.get(what) or getattr(board, what)
    try:
        inspect.signature(write).bind(**given)
    except TypeError as e:
        raise ValueError(f"{what}: {e} - the hand runs main's Mishmeret: take main") from None
    if what in OWN:             # a landing's checks take seconds: no Board write waits for them
        return write(**given)
    with WRITING:
        return write(**given)


class Door(socketserver.StreamRequestHandler):
    timeout = WAIT

    def handle(self):
        try:
            line = self.rfile.readline(LIMIT + 1)
        except OSError:                         # a caller that says nothing, or is gone
            return
        if not line:
            return
        try:
            if len(line) > LIMIT:
                raise ValueError(f"a request is at most {LIMIT} bytes")
            said = {"row": run(self.server.role, json.loads(line))}
        except ValueError as e:
            said = {"no": str(e), "kind": type(e).__name__}
        except Exception as e:                  # one bad request never takes the hand down
            said = {"no": f"the hand's own fault, {type(e).__name__}: {e}"}
        try:
            self.wfile.write((json.dumps(said, ensure_ascii=False) + "\n").encode())
        except OSError:
            pass


class Server(socketserver.ThreadingUnixStreamServer):
    daemon_threads, request_queue_size = True, 64


def open_doors(cfg):
    """[a server for each role of `fence.hand`], each serving in a thread of its own."""
    roles = cfg["fence"]["hand"] if "fence" in cfg else []
    long = [door_of(r, cfg) for r in roles if len(os.fsencode(door_of(r, cfg))) > PATH_LIMIT]
    if long:
        raise ValueError(f"a door's path is at most {PATH_LIMIT} bytes, and this one is longer: {long[0]}")
    servers = []
    for role in roles:
        path = door_of(role, cfg)
        os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
        if os.path.lexists(path):               # the last hand's: a socket's file outlives its process
            os.unlink(path)
        server = Server(path, Door)
        server.role = role
        threading.Thread(target=server.serve_forever, daemon=True).start()
        servers.append(server)
    return servers


def main():
    os.environ.pop("MISHMERET_DOOR", None)      # the hand writes by itself
    try:
        servers = open_doors(config.load())
    except (ValueError, OSError) as e:
        print(f"hand: {e}", file=sys.stderr)
        return 2
    print(f"hand: {len(servers)} doors open", flush=True)
    threading.Event().wait()


if __name__ == "__main__":
    sys.exit(main())
