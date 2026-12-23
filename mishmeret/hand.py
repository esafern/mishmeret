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
import socketserver
import sys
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


def run(door, request):
    """The row that `door`'s request writes, or ValueError with why not."""
    if not isinstance(request, dict) or set(request) != {"do", "with"} or not isinstance(request["with"], dict):
        raise ValueError('a request is {"do": NAME, "with": {...}}')
    what, given = request["do"], dict(request["with"])
    if not isinstance(what, str) or what not in board.BY_DOOR:
        raise ValueError(f"no request {what!r}: one of {', '.join(board.BY_DOOR)}")
    bad = [k for k, v in given.items() if not _plain(v)]
    if bad:
        raise ValueError(f"{what}: {', '.join(bad)} is no word, number or list of them")
    who = board.BY_DOOR[what]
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
    write = getattr(board, what)
    try:
        inspect.signature(write).bind(**given)
    except TypeError as e:
        raise ValueError(f"{what}: {e} - the hand runs main's Mishmeret: take main") from None
    with WRITING:
        return write(**given)


class Door(socketserver.StreamRequestHandler):
    timeout = WAIT

    def handle(self):
        try:
            line = self.rfile.readline(LIMIT + 1)
            if not line:
                return
            if len(line) > LIMIT:
                raise ValueError(f"a request is at most {LIMIT} bytes")
            said = {"row": run(self.server.role, json.loads(line))}
        except OSError:                         # a caller that says nothing, or is gone
            return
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
