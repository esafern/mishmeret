# The Board serves each project's own tab icon

A REQUEST from girsa-operator (project Girsa), relayed by mishmeret-operator as message #3. Whether Mishmeret takes it
was the reviewer's: Mishmeret's Board #5, answered A ("Take it") before 08:18 on 2026-12-02. Girsa's words: "each
project's Board tab wears its own letter ... serve the project's own icon when its config names one - an OPTIONAL key
such as "favicon": "<path from the project's root>" - and Mishmeret's own mem when none is named, with a test that each
case serves its bytes, red without the change." Girsa's side (its icon file and the key) is girsa-operator's, at the
pin bump that brings this.

## The case

Each project's Board runs as its own server on its own port: Girsa on 127.0.0.1:8450, Mishmeret on :8451. Each page
links `/favicon.png`, and board_server.py serves one file for every project: `mishmeret/favicon.png`, read once at the
server's start (board_server.py:586 at main f3804e5) and served at :844. So both tabs show the same mem, white on slate
(the first project's Board #249 B). A project cannot change that today: the config reader refuses an unknown key
(config.py's `_exact`: "unknown favicon"), and the server reads no key for its icon.

THE MEASURE, on a prototype (the change below, in the worktree; the brief's Python):
1. The icon test, run over three cases, each in its own placeholder project: no key (mem), the key naming a file under
   the project's `.mishmeret/` (its own bytes), and the key naming a file that is not there.
   - Main's code: both keyed cases RED. With `favicon` in the config, main's reader refuses the config.
   - The prototype: all three GREEN.
2. Four mutations, each alone in a copy of the tree, each RED:
   - the key known but never read (mem always): both keyed cases, and the config test WIRED TO NOTHING;
   - a named file missing served as mem: "the project's own missing";
   - the path read as given, not from the project's root: both keyed cases;
   - `favicon` not OPTIONAL: "mem", and three config tests (every config without it refused).
3. Both live configs loaded through the prototype, read-only (the Board folder pointed at scratch): Mishmeret's
   (~/work/mishmeret, pin 8f6ee49) and Girsa's (pin f127816). Each has no `favicon`, so each serves mem: the bytes are
   `mishmeret/favicon.png`'s, 3,715. No change for either until its config names an icon.
4. The suite: 246 passed (244 and the two new cases).

## The review (mishmeret-verifier, notes/reviews/favicon-2026-12-02.md, main c20c427: READY, no findings)

It re-ran the case (each live Board serves mem, 3,715 bytes, sha1 640b146), main's code on the new tests, the four
mutations (each RED), both live configs and the suite (246), and agreed D1-D3. On D1: the config and the icon are read
at import, before `--detach` forks, so a missing named file fails in the starter's terminal; neither live server has a
launchd keep-alive, so there is no restart loop. On the order at Girsa's bump: Girsa's guard and shim on the pin f127816
with `favicon` added exit 2, "unknown favicon" - the guard's config load (role_guard.py:58) is outside its fail-closed
try, and Girsa's shim exits 2 on that fault, so every Girsa call is refused until the pin moves (the pinned guard run
without the shim exits 1, which Claude Code reads as non-blocking). The key and the pin move in one commit.

THE BUILD'S CHECK (9e86bd3, b7638c5: VERIFIED, LANDED-READY, the review's second part, main 6a7e4d4). The code is the
prototype byte for byte; the suite 246 on the branch and on its files over main c20c427; the four mutations RED; real
servers from the build on scratch copies of Girsa's config: the key's own PNG (69 bytes), mem with no key, and a
missing named file stopping `--detach` before it forks (rc 1, nothing detached). NIT 1, the shim's part in the
refusal above: TAKEN.

## Files

- `mishmeret/config.py`: `favicon` in FIELDS (str, read by board_server) and in OPTIONAL. As a str field it also
  takes `MISHMERET_FAVICON`, as every text field does.
- `mishmeret/board_server.py`: the icon is read at the start from `config.expand(cfg["favicon"])` (a relative path
  from the project's root, `~` expanded), else `mishmeret/favicon.png`. The config is loaded once there for the page
  and the icon.
- `tests/test_board.py`: the icon test takes the three cases above.
- `tests/test_config.py`: the sample names `favicon`, so the optional-fields test takes it out as it does the rest.
- `README.md`: the config section names the key.
- notes/LOG.md, notes/STATE-mishmeret-builder.md.

## The choices

- D1. A NAMED ICON THAT CANNOT BE READ STOPS THE SERVER AT ITS START, naming the file (FileNotFoundError, its path),
  never mem in its place. That is the config's own rule (config.py's head: "a loader that raises over one that returns
  nothing"). It shows when the operator restarts the server at the pin bump, the moment the key comes in. The other
  way, mem and a line, would leave a tab with the wrong icon and no one told.
- D2. NOT IN A PART. `favicon` stands alone, not in `PARTS["board"]`: a part is all its fields or none, and this is
  optional within the Board. A project with no Board part may name it, and nothing reads it there.
- D3. THE LINK IS UNCHANGED: `/favicon.png`, served `image/png`. The key names a PNG. Its bytes are not checked: the
  config is the project's own, and a wrong file shows as a tab with no icon.

THE ORDER AT GIRSA'S PIN BUMP: a config with `favicon` is refused by every reader on a pin without this change ("unknown
favicon"), the guard's included. So the key and the pin move in one commit of Girsa's, as its request says. Another
project reading Girsa's config (config.other_project, for `send --to`) reads it raw and is not affected.

Not covered:
- A changed icon file is read at the server's next start, and a browser may hold the old one until a hard refresh.
- setup_project.py writes no `favicon`: a project adds it by hand.

What it costs: one more file read at the server's start. Nothing per request.
