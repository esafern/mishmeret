# Opening a file named on the Board, the rethink of #8 (mishmeret-architect, 2026-12-02)

mishmeret-operator's message #7 (21:18): Board #8's rethink is this role's. The reviewer's answer on #8, verbatim: "let
us rethink this.  I don't want to offer paths for problems - but I need a good way to see the file.  how about
something that I can do to trigger an 'open file' bash command? still risky?" Read with main 5c68beb. No plan exists
and no review was read.

## The case holds

- The reviewer's words are on the record: #8's second answer (the Board's board.jsonl, 2026-12-02T10:15:53). It goes
  back to the first project's Board #367, whose answer (10:06:30) says "when sharing a fullpath to a local file on the
  board - make it clickable". The file #367 named was `~/work/outreach-drafts/.../CALL-NOTES.md`, which is outside
  every tree that either config names.
- How often a record names a path, counted with a script over each board.jsonl. A `~/` path is `~/[^\s'"`),;]+`. A
  relative path is `(?:[\w.-]+/)+[\w.-]+\.(md|py|sh|json|jsonl|txt|log|ts|html|css|yml|yaml)\b`.

  | Board | records with text | holding a `~/` path | holding a `/Users/` path | holding a relative path |
  |---|---|---|---|---|
  | the first project's | 5141 | 921 | 153 | 2723 |
  | this one's | 27 | 4 | 0 | 14 |

## The answer: yes, a click that runs `open -t`. Plain `open` is the risk.

WHAT EXISTS (DON'T REINVENT THE WHEEL):
- The Board already runs a command on a click. `/api/start` runs `agents.sh ROLE` (board_server.py:916-935), and its
  refusal is answered to the page.
- Every POST is checked first (:903-907): the Host, `Origin` equal to the Board's own address, and a JSON body.
- Copy on select (:470-489) already puts a selected path on the clipboard.
- linkify (:171) links `https?://` alone.

THE RISK IS WHAT `open` DOES WITH THE FILE, not the click:
- Terminal.app's Info.plist (read with plistlib, nothing opened) declares the role `Shell` for
  `com.apple.terminal.shell-script` (`.command`, `.tool`) and for `public.unix-executable`.
- So a plain `open` runs such a file in Terminal, as the reviewer, outside every role guard.
- The first project's main tree holds 36 executables without an extension:
  `find ~/work/sefer-digitization-pipeline -type f -perm +111 ! -name '*.*'`, leaving out .git, node_modules, .venv
  and .pins. Of these, 34 are in a Python environment's `bin/` and `lib/`, and 2 are shims under
  `scratch/operator/agents_shim/`. A click meant to show any of them would run it.
- `open -t`: "Causes the file to be opened with the default text editor, as determined via LaunchServices"
  (`man open`). Here that is TextEdit: LSHandlers sets no handler for `public.plain-text`. A `.command` or an executable
  opened this way is shown as text.

WHAT THE ROUTE DOES NOT ADD:
- A role can already run `open` itself. `role_guard.refusal("mishmeret-builder", ...)` was called with each command
  below and nothing was run; it allows all three:
  - `open bg/x.command`;
  - a `curl` to `/api/start` with a forged `Origin`;
  - `board.py answer 9 A`.
- The `Origin` check keeps other web pages out, not local programs. That is the Board's model today.
- So an open route gives a role no new power. What it adds is the reviewer's own click on a path that a role chose,
  and condition 1 makes that click safe.

NO LIST OF ALLOWED FOLDERS:
- With `-t`, nothing runs wherever the file is.
- The case's own example is outside the project's trees.
- A list would be one more set of paths to keep.

CONDITIONS:
- 1 The route runs `open -t -- PATH` as an argument list, never through a shell. It never runs plain `open`, `-a` with
  an application taken from text, or `xdg-open`. Where `open` is not macOS's, the route says so and opens nothing. A
  test, with the command stubbed, posts a `.command` file and an executable with no extension, and sees `-t`.
- 2 Only a regular file is opened: `~` is expanded and symlinks are followed (`os.path.realpath`). A folder (an `.app`
  is one) or a missing file is answered to the page, as `/api/start` answers its refusal.
- 3 The route sits behind the POST checks as they stand (:903-907), as a route beside `/api/start`, with no new check.
- 4 The path pattern exists once, in the page, beside linkify. The page sends the path the reviewer clicked, and the
  server does not parse the records again (THE SECOND COPY OF THE TRUTH). The link's text is exactly what opens. A
  `:line` suffix is shown but not passed, because `open -t` cannot go to a line.
- 5 A relative path resolves against the tree of the role whose record names it: that role's `roles[].worktrees`, or
  `config.root()` for a role without one (the operator).
  - A role this config has no tree for (another project's, in a message) gets no link for a relative path.
  - The page says which file was opened, or why none was. The look is girsa-ui-steward's.

WHAT RISK REMAINS (the reviewer's "still risky?"):
- TextEdit saves edits by itself. A stray key in an opened file changes a role's working file. Option B (reveal in
  Finder, then Space for Quick Look) never edits, at the cost of a second step.
- It opens the file as it is now in that tree, not as it was at the commit the record names.
- A file of credentials named on the Board shows on screen when clicked (#367 named `~/.secrets`). The link shows the
  path before the click.
- macOS only (condition 1).

Weighed against README's purpose: this removes no class of error. It adds one route beside one that already runs a
command, for a convenience the reviewer asked for. Its own class of error, a click meant to see a file that runs it,
is removed by condition 1, and the test there holds it.

CONSIDERED, NOT RECOMMENDED:
- An editor's own link, `vscode://file/PATH:LINE` (VS Code is installed here). No server route is needed, and it goes
  to the line. Against it:
  - it names one editor, which no config holds;
  - the page would have to know the home folder and each role's tree;
  - the browser asks before opening such a link unless told to always allow it.
- `qlmanage -p` (Quick Look, read only), run by the server. Not measured: it would put a window on the reviewer's
  screen.

THE OPTIONS PUT TO THE REVIEWER (Board):
- A: a click opens the file in the text editor (`open -t`), with conditions 1-5.
- B: a click shows the file in Finder (`open -R`), and Space previews it read only. Conditions 1-5, with `-R`.
- C: not now. Copy on select stays the way to take a path.
