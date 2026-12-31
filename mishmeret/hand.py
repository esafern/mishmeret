"""THE HAND (notes/PLAN-FENCE.md, piece 1; Board #154 A): one process outside every session writes the Board's record
for the roles that the config's `fence.hand` names. Each has a DOOR to it, a Unix socket of its own in
<state_dir>/doors, and who asks is the door's role, never the request's word. A request is one line of JSON,
{"do": NAME, "with": {...}}, NAME one of board.py's writing functions on its list (board.BY_DOOR); the reply is one
line, {"row": ...} or {"no": why}.

    python3 hand.py            open the doors and serve; run from a pin, give way to the next one the config names
    python3 hand.py --check    asked of a new pin before that: it reads the config, and a door of it answers
    python3 hand.py --ask      the watch's question: does the hand that runs answer at each door

The caller's side is board.py's: it sends a session's writes here when the start line gave the session a door
(MISHMERET_DOOR), and writes by itself when not. Both take the record's own lock, so they work side by side. IT CLOSES
NOTHING ALONE: until a role's fence is up, that role can still write the record directly."""
import glob
import inspect
import json
import os
import re
import select
import shlex
import signal
import socket
import socketserver
import subprocess
import sys
import tempfile
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import board    # noqa: E402
import config   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
EVERY = 20              # seconds between two looks at the pin that the config names
PRUNE_AFTER = 14        # days that a pin no config names is kept
LIMIT = 1 << 20        # bytes in a request
WAIT = 5                # seconds a silent caller is waited for
FSCK = 80               # seconds for git's answer on the objects: three fit in land.HAND_REPLY; one took 32 (#3090)
PATH_LIMIT = 103        # bytes of a socket's path: macOS holds 104, its end mark among them (Linux 108)
DOING = threading.Lock()        # one landing, or one of the small ones, at a time
WRITING = threading.Lock()      # one request at a time: the functions read the record's kept parse before its lock


CALLER = threading.local()      # .end: the connection that this thread answers


def _gone():
    """Whether the caller closed its end: it has stopped waiting, or was stopped."""
    try:
        return bool(select.select([CALLER.end], [], [], 0)[0]) and not CALLER.end.recv(1, socket.MSG_PEEK)
    except OSError:
        return True


def _say(line):
    """A line of the hand's own log, its output."""
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {line}", flush=True)


def door_of(role, cfg):
    """The path of `role`'s door, in the main clone's state folder."""
    return os.path.join(board.in_state_dir(cfg, "doors"), role + ".sock")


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
        raise ValueError(f"{because!r} names no answer of the reviewer's on the Board's page: it begins "
                         "\"Board #N X\", an item and its answer - ask on the Board, and wait for the click there")


def _verified(lander, role, tip, sha, because):
    """ValueError unless the verifier's READY TO LAND to `role` covers `sha` on `tip`: git remakes the rebase of a head
    that the verdict names, and what it makes is `sha`'s own tree, or differs from it in documents alone. Of the words
    that cover `sha` so, whatever head each names, the newest counts (Board #180 A)."""
    if role == lander.VERIFIER:
        if not because:
            raise ValueError(f"{role} verifies the others' code, not its own: its landing names the reviewer's answer")
        return
    words = [(m["head"], m["verdict"]) for _, m in sorted(board.messages().items(), reverse=True)
             if m.get("role") == lander.VERIFIER and m.get("to") == role and m.get("head")]
    top = config.main_clone(config.root())
    for head, word in words:
        base = lander.git(top, "merge-base", head, tip)
        made = base.returncode == 0 and lander.git(top, "merge-tree", "--write-tree", "--merge-base",
                                                   base.stdout.strip(), tip, head)
        if made and made.returncode == 0:       # 1: a conflict, solved by hand in the branch - the verifier's again
            other = lander.said(top, "diff", "--name-only", "--no-renames", made.stdout.split()[0], sha).split("\n")
            if all(f.endswith(".md") for f in other if f):
                if word == board.LANDS:
                    return
                raise ValueError(f"no READY TO LAND from {lander.VERIFIER} to {role} stands for {sha[:8]}: its last "
                                 f"word on this change is {word}, on {head[:8]}")
    raise ValueError(f"no READY TO LAND from {lander.VERIFIER} to {role} covers {sha[:8]}: rebased by git on main, no "
                     f"head it names gives this code - send {lander.VERIFIER} this head")


def _sound(top, sha):
    """ValueError unless git finds each object of its store to be what its name says: a merge and a checkout do not ask
    (notes/PLAN-FENCE-AUDIT.md, 4). `sha` is named, since with no commit named git reads every worktree's branches and
    index too, and calls the store unsound while another role commits."""
    for _ in range(2):          # once more: git's own tidying may take a pack away while it is read (#3098)
        try:
            did = subprocess.run(["git", "-C", top, "fsck", "--no-dangling", "--no-progress", sha],
                                 capture_output=True, text=True, timeout=FSCK)
        except subprocess.TimeoutExpired:       # a ValueError, as each refusal: a landing made says "not pinned" by it
            raise ValueError(f"git fsck gave no answer in {FSCK} s, so {sha[:8]} is neither merged nor "
                             "pinned") from None
        if not did.returncode & ~8:             # 8 is the refs' alone: a `.DS_Store` there, which the Finder leaves
            return
    raise ValueError(f"git fsck finds the repository's objects unsound (exit {did.returncode}), so {sha[:8]} is "
                     f"neither merged nor pinned: {(did.stderr + did.stdout).strip()[-300:]}")


def land(role, branch, sha, kind, plan=None, because=None, session=None, because_tests=None):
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
        _sound(top, sha)                    # before the questions below read them, and again before the merge
        for words in filter(None, (because, because_tests)):
            _answered(words)
        if kind == "code" and lander.LAND_VERDICT:
            _verified(lander, role, tip, sha, because)
        rng = f"{tip}..{sha}"
        # in the state folder, which no fence opens, and not in scratch, which each does
        with tempfile.TemporaryDirectory(dir=board.in_state_dir(config.load(), "")) as copy:
            if kind == "code" and role == lander.BUILDER and not plan:
                raise ValueError(f"a code landing of {role} names its plan")
            if plan:                                # as the branch has it: main's tree has no new plan yet
                text = lander.said(top, "show", f"{sha}:{plan}")
                plan = os.path.join(copy, os.path.basename(plan))
                with open(plan, "w", encoding="utf-8") as fh:
                    fh.write(text + "\n")
            given = " and ".join(repr(w) for w in (because, because_tests) if w)
            bare = lander.unworded(top, role, rng, because, because_tests) if given else []
            if bare:
                raise ValueError(f"refused by the lane check without the words {given}: {', '.join(bare)}")
            failed, said = lander.lane_check(top, role, doc_only=kind == "notes", rng=rng, because=because, plan=plan,
                                             because_tests=because_tests)
        if failed:
            raise ValueError(f"main's lane check refused {rng}:\n{said}")
        with lander.main_lock(where, f"{role}'s landing of {branch}, by the hand"):
            _sound(top, sha)                # first: it takes seconds, and what is asked after it is asked late
            if lander.said(top, "rev-parse", f"refs/heads/{main}") != tip:
                raise ValueError(f"{main} moved while the landing was checked: land again")
            held = board.hold_refusal(board.held(), role, session)
            if held:
                raise ValueError(held)
            if _gone():                         # its hold is released, and no one would run the gate on main after
                raise ValueError("land.py stopped waiting for this landing: it is not made")
            # the token on this one git process alone, as land.py gives it (the ref hook)
            merged = lander.git(top, "merge", "--ff-only", sha, env=dict(os.environ, MISHMERET_LANDING=sha))
        if merged.returncode:
            raise ValueError(f"git merge --ff-only refused: {(merged.stderr or merged.stdout).strip()}")
    except lander.Refused as e:
        raise ValueError(str(e)) from None
    did = {"landed": [tip, sha]}
    if kind == "code" and os.path.isdir(os.path.join(top, ".pins")):
        try:
            did.update(pin(role, sha))
        except ValueError as e:                 # it has landed: a pin that fails is said, and asked for again
            did["not pinned"] = str(e)
    return did


# THE SMALL ONES (item 5; the architect's condition 10): each is harmless whoever asks for it, the rule for adding one.
def _top(pins=False):
    top = config.main_clone(config.root())
    if pins and not os.path.isdir(os.path.join(top, ".pins")):
        raise ValueError("this project keeps no pins: they are in Mishmeret's own checkout")
    return top


def _git(top, *args):
    did = subprocess.run(["git", "-C", top, *args], capture_output=True, text=True)
    if did.returncode:
        raise ValueError(f"git {' '.join(args[:2])}: {(did.stderr or did.stdout).strip()}")
    return did.stdout.strip()


def _on_main(top, ref):
    """(the main clone's branch, whether it holds `ref` in full)."""
    main = _git(top, "symbolic-ref", "--short", "HEAD")
    return main, subprocess.run(["git", "-C", top, "merge-base", "--is-ancestor", ref, f"refs/heads/{main}"],
                                capture_output=True).returncode == 0


def pin(role, sha):
    """`sha`, a commit on main, given the worktree that projects run it from, `.pins/<sha>`."""
    top = _top(pins=True)
    if not re.fullmatch(r"[0-9a-f]{40}", str(sha)) or not _on_main(top, sha)[1]:
        raise ValueError(f"a pin is the full sha of a commit on main, not {sha!r}")
    at = os.path.join(top, ".pins", sha)
    if not os.path.isdir(at):
        _sound(top, sha)
        _git(top, "worktree", "add", "--detach", at, sha)
    return {"pinned": sha}


def _named(top):
    """The pins that a config names: each worktree's of this project and of every project beside it. A config that
    cannot be read stops the prune, since its pin is not known."""
    # shortcut: a project kept elsewhere is not seen, nor the pin of a program started through a shim (ps shows the
    # shim). The age spares both a while, and the shim's own words give the line that makes a pin again; a list of the
    # projects in the config, when one is kept elsewhere
    trees = {top}
    for tree in glob.glob(os.path.join(glob.escape(os.path.dirname(top)), "*", "")):
        if board._fact_config(tree)[0]:
            trees.add(tree.rstrip(os.sep))
    for tree in [t for t in trees if os.path.exists(os.path.join(t, ".git"))]:
        trees |= {line[len("worktree "):] for line in _git(tree, "worktree", "list", "--porcelain").splitlines()
                  if line.startswith("worktree ")}
    named = set()
    for tree in trees:
        if f"{os.sep}.pins{os.sep}" not in tree:
            path, cfg = board._fact_config(tree)
            if not isinstance(cfg, dict):
                raise ValueError(f"{path} cannot be read, so the pin it names is not known: nothing was removed")
            named.add(cfg.get("mishmeret_commit"))
    return named


def prune(role):
    """The pins removed that no config names, that no running command shows and that are PRUNE_AFTER days old, and git's
    records of worktrees that are gone. git itself keeps a pin that holds a file of its own."""
    top = _top(pins=True)
    named, pins = _named(top), os.path.join(top, ".pins")
    ps = subprocess.run(["ps", "-axo", "command="], capture_output=True, text=True)
    if ps.returncode or not ps.stdout:
        raise ValueError("ps did not say what is running: nothing was removed")
    _git(top, "worktree", "prune")
    removed, kept = [], []
    for sha in sorted(os.listdir(pins)):
        at = os.path.join(pins, sha)
        made = os.path.join(at, ".git")         # written once, at the pin's making
        if not re.fullmatch(r"[0-9a-f]{40}", sha) or sha in named or at in ps.stdout or HERE.startswith(at + os.sep) \
                or not os.path.isfile(made) or time.time() - os.path.getmtime(made) < PRUNE_AFTER * 86400:
            continue
        try:
            _git(top, "worktree", "remove", at)
            removed.append(sha)
        except ValueError:
            kept.append(sha)
    return {"removed": removed, "git kept": kept}


def drop(role, branch):
    """A branch deleted that main holds in full; git refuses one that a worktree has checked out."""
    top = _top()
    main, whole = _on_main(top, f"refs/heads/{branch}")
    if branch == main or not whole:
        raise ValueError(f"{branch!r} is no branch that {main} holds in full")
    was = _git(top, "rev-parse", f"refs/heads/{branch}")
    _git(top, "branch", "-d", "--", branch)
    return {"dropped": branch, "was": was}


def _server():
    """(the pids that listen on the Board's port, the command of each)."""
    pids = board.board_pid(config.load()["board_port"])
    if pids is None:
        raise ValueError("lsof did not say what listens on the Board's port")
    return pids, [subprocess.run(["ps", "-o", "command=", "-p", p], capture_output=True, text=True).stdout
                  for p in pids]


def serve(role):
    """This project's Board's server stopped, and started from the hand's own Mishmeret, once that is seen to load."""
    pids, runs = _server()
    if any("board_server.py" not in r for r in runs):
        raise ValueError(f"the Board's port is held by another program: {' '.join(runs).strip()[:200]}")
    top = os.path.realpath(_top())
    for p in pids:          # every project's Board has that name: this project's runs in its main clone (#2243)
        at = subprocess.run(["lsof", "-w", "-a", "-p", p, "-d", "cwd", "-Fn"], capture_output=True, text=True,
                            timeout=60).stdout.partition("\nn")[2].strip()
        if at != top:
            raise ValueError(f"the Board's port {config.load()['board_port']} is held by a Board that runs in "
                             f"{at or 'a folder that lsof did not say'}, not in {top}: nothing was stopped")
    line = [sys.executable, os.path.join(HERE, "board_server.py")]
    tried = subprocess.run([*line, "--help"], capture_output=True, text=True, timeout=60)
    if tried.returncode:
        raise ValueError(f"the new server does not load, and the old one stays: {tried.stderr.strip()[-300:]}")
    for p in pids:
        os.kill(int(p), signal.SIGTERM)
    until = time.monotonic() + 10
    while _server()[0]:
        if time.monotonic() > until:
            raise ValueError("the old server was told to stop, and still listens")
        time.sleep(0.1)
    began = subprocess.run([*line, "--detach"], cwd=_top(), stdin=subprocess.DEVNULL, capture_output=True, text=True,
                           timeout=60)
    if began.returncode:
        raise ValueError(f"NO SERVER RUNS NOW, the new one did not start: {began.stderr.strip()[-300:]}")
    until = time.monotonic() + 10
    while not _server()[0]:                     # it detached; it is served once it is seen to listen
        if time.monotonic() > until:
            raise ValueError("NO SERVER RUNS NOW: the new one started and does not listen - read server.log")
        time.sleep(0.1)
    return {"served": f"http://127.0.0.1:{config.load()['board_port']}/"}


# what the hand does itself, each asked for by `role`, one at a time; the rest is board.BY_DOOR
OWN = {"land": land, "pin": pin, "prune": prune, "drop": drop, "serve": serve}


def run(door, request):
    """What `door`'s request gives - the row it writes, a landing's two shas - or ValueError with why not."""
    if not isinstance(request, dict) or set(request) != {"do", "with"} or not isinstance(request["with"], dict):
        raise ValueError('a request is {"do": NAME, "with": {...}}')
    what, given = request["do"], dict(request["with"])
    if not isinstance(what, str) or what not in board.BY_DOOR and what not in OWN:
        raise ValueError(f"no request {what!r}: one of {', '.join([*board.BY_DOOR, *OWN])}")
    if not door:                                # the one that `--check` opens (check)
        raise ValueError(f"this door is no role's: it does nothing, and so no {what}")
    bad = [k for k, v in given.items() if not _plain(v)]
    if bad:
        raise ValueError(f"{what}: {', '.join(bad)} is no word, number or list of them")
    if what not in ("hold", "release"):         # theirs is a list; another row's, as one, breaks the page's readers
        bad = [k for k in ("session", "rule") if not isinstance(given.get(k, ""), (str, type(None)))]
        if bad:
            raise ValueError(f"{what}: {', '.join(bad)} is a word")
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
        with DOING:
            try:
                did = write(**given)
            except Exception as e:
                _say(f"{door} asked {what} {given}: refused, {e}")
                raise
            _say(f"{door} asked {what} {given}: {did}")
            return did
    with WRITING:
        row = write(**given)
    if what not in ("session_event", "refusal_event"):      # those come at every tool call
        _say(f"{door}: {what}")
    return row


class Door(socketserver.StreamRequestHandler):
    timeout = WAIT

    def handle(self):
        try:
            line = self.rfile.readline(LIMIT + 1)
        except OSError:                         # a caller that says nothing, or is gone
            return
        if not line:
            return
        CALLER.end = self.connection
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
    return [_open(door_of(role, cfg), role) for role in roles]


def _open(path, role):
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    if os.path.lexists(path):                   # the last hand's: a socket's file outlives its process
        os.unlink(path)
    server = Server(path, Door)
    server.role = role
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def answers(door):
    """ValueError unless a hand answers at `door`: asked for what it does not do, it says so."""
    try:
        board._ask_hand(door, "check", {})
    except ValueError as e:
        if "no request 'check'" in str(e):
            return
        raise
    raise ValueError(f"{door} answered what it refuses")


def check():
    """`--check` (item 7): it touches nothing of the project's. It loads what the hand loads later, too."""
    config.load()
    import land, ref_hook, role_guard   # noqa: E401, F401
    with tempfile.TemporaryDirectory(dir="/tmp", prefix="mh-") as at:
        _open(os.path.join(at, "d.sock"), "")
        answers(os.path.join(at, "d.sock"))


def settle(top):
    """What a new pin or a new Python leaves behind, brought to this one, each apart; one that fails is the operator's
    to mend, told by a message that starts it."""
    for bring in (_hooks, _follow):
        try:
            bring(top)
        except (ValueError, OSError, subprocess.SubprocessError) as e:
            _say(f"not brought to this pin: {e}")
            with WRITING:
                board.notice(f"The hand started from {os.path.dirname(HERE)}. Not brought to it: {e}",
                             config.load()["operator"], starts=True)


def _follow(top):
    """The Board's server started again where another Mishmeret started it."""
    pids, runs = _server()
    if pids and not all(HERE in r for r in runs):
        _say(f"the Board's server: {serve('')}")


def _hooks(top):
    """The git hooks written again by their own install."""
    hooks =os.path.join(_git(top, "rev-parse", "--path-format=absolute", "--git-common-dir"), "hooks")

    def text(name):
        path = os.path.join(hooks, name)
        if not os.path.isfile(path):
            return ""
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    old = text("reference-transaction"), text("pre-push")
    import ref_hook
    shim = re.search(r"^s=(.+)$", old[0], re.M) if ref_hook.MARKER in old[0] else None
    if shim:                                    # a project that installed none gets none
        did = subprocess.run([sys.executable, shlex.split(shim[1])[0], "--install"], cwd=top, capture_output=True,
                             text=True, timeout=60)
        if did.returncode:
            raise ValueError(f"the git hooks were not installed again: {did.stderr.strip()[-300:]}")
        new = text("reference-transaction"), text("pre-push")
        _say(f"the git hooks are installed again: their text {'as it was' if new == old else 'changed'}")


def _text():
    with open(config.path(), encoding="utf-8") as fh:
        return fh.read()


def successor(top, running, was):
    """(the pin that the main clone's config names, why it cannot take over), each or None: when that pin is not
    `running`, or the config is not `was`, its text at this hand's start - a role added to it needs a door."""
    try:
        text = _text()
        new = os.path.join(os.path.dirname(running), json.loads(text)["mishmeret_commit"])
    except (OSError, ValueError, KeyError) as e:
        return "the config's pin", f"{type(e).__name__}: {e}"
    if new == running and text == was:
        return None, None
    try:
        did = subprocess.run([sys.executable, os.path.join(new, "mishmeret", "hand.py"), "--check"], cwd=top,
                             capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return new, "its check did not end in 60 seconds"
    return new, ((did.stderr or did.stdout).strip()[-300:] or "it said nothing") if did.returncode else None


def keep_up(top, running, was):
    """Until this hand gives way (item 7; the verifier's M6), which launchd answers by starting what the config names. A
    pin that fails its check does not take over: the operator is told, once."""
    told, operator = None, config.load()["operator"]       # read now: a config broken later is one of the faults
    while True:
        time.sleep(EVERY)
        new, why = successor(top, running, was)
        if new and why:
            if new != told:             # not by its words, which may differ at each look (#2269)
                _say(f"{new} does not take over: {why}")
                with WRITING:
                    board.notice(f"The hand stays on {running}. {new} did not pass `hand.py --check`: {why}",
                                 operator, starts=True)
                told = new
        elif new or not os.path.exists(sys.executable):     # a Python upgraded away: the git hooks name it too
            with DOING, WRITING:
                _say(f"gives way to {new or 'a new Python'}")
                os._exit(0)
        else:
            told = None


def main(argv=()):
    os.environ.pop("MISHMERET_DOOR", None)      # the hand writes by itself
    try:
        if list(argv) == ["--check"]:
            check()
            return 0
        if list(argv) == ["--ask"]:
            cfg = config.load()
            at = [door_of(role, cfg) for role in cfg["fence"]["hand"]] if "fence" in cfg else []
            made = [d for d in at if os.path.exists(d)]         # a role just named gets its own at the next start
            if at and not made:
                raise ValueError("the hand has made no door")
            for door in made:
                answers(door)
            return 0
        if argv:
            raise ValueError(f"no option {' '.join(argv)}")
        was = _text()               # before it is read for the doors: a change between the two is one
        servers = open_doors(config.load())
    except (ValueError, OSError) as e:
        print(f"hand: {e}", file=sys.stderr)
        return 2
    print(f"hand: {len(servers)} doors open", flush=True)
    import role_guard
    running, top = role_guard._running_pin()[1], config.main_clone(config.root())
    if not running:                             # run by hand from a tree: there is nothing to give way to
        threading.Event().wait()
    settle(top)
    keep_up(top, running, was)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
