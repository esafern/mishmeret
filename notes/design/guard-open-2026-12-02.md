# The guard's refusal of `open` and its kin (mishmeret-architect, 2026-12-02)

mishmeret-operator's message #13 (23:31:43): the design for the reviewer's word "yes on the board - refuse dang opens",
the build mishmeret-builder's (the guard-measure skill), its turn the reviewer's. Asked: which forms of `open` are
dangerous and which pass; osascript, refused whole or by form, and how Mishmeret's own uses pass; what else hands a
file to LaunchServices or Terminal. Read with main 82cbc1f. No plan exists and no review was read.

## The case holds

- The reviewer's words are on the record: mishmeret-operator's transcript, 2026-12-02 23:30:57, "yes on the board -
  refuse dang opens." They answer the operator's question at 23:27:44: "A guard rule for `open` and `osascript`. Should
  I put it on the Board, so the architect designs it and the builder builds it?"
- THE HOLE, probed on main 82cbc1f's guard (guard-measure's `probe.py`, placeholder paths). 23 forms, every one let
  through, the operator's too: `open bg/x.command`, `open bg/x`, `open -a Terminal`, `open -b com.apple.Terminal`,
  `open X.app`, a `file:` URL, `ssh://`, `bash -c 'open ...'`, `env X=1 open`, `/usr/bin/open`, `xargs open`, osascript
  telling Terminal to `do script` and System Events to `keystroke`, `launchctl submit`, `crontab FILE`, `shortcuts run`,
  `automator`, `tmux new-window`.
- THE RECORD: guard-measure's `extract.py` over every folder of `~/.claude/projects` and `~/.pi/agent/sessions` gives
  1,373 transcripts and 199,924 distinct command-cwd-role triples. 195,755 of them are in Mishmeret's three folders and
  the first project's, the folders under the guard. Each launcher was counted in command position with the guard's own
  `mask`, `BOUNDARY` and `TMUX_PREFIX` (a scratch script). "Operator" below is a role named `*-operator`.

  | launcher | under the guard | operator | other roles | what they were |
  |---|---|---|---|---|
  | `open` | 72 | 35 | 37 | all the first project's: a file shown to the reviewer |
  | `osascript` | 11 | 8 | 3 | below, under osascript |
  | `osacompile` | 1 | 1 | 0 | an iTerm "write text" script compiled in a test, never run |
  | `qlmanage` | 1 | 1 | 0 | `-p` of a text draft |
  | `launchctl`, a write | 14 | 14 | 0 | bootstrap, bootout, kickstart, enable, start |
  | `launchctl`, a read | 79 | 63 | 16 | list, print, print-disabled, getenv |
  | `crontab` | 4 | 0 | 4 | all `-l` |
  | `automator`, `shortcuts`, `xdg-open`, `gio`, `cygstart`, `wslview` | 0 | | | |
  | `at`, `batch`, `start` | 0 | | | 81 matches, each a variable, a path or a shell function of that name |

- `open`'s 72, by form: 51 plain or `-g` of a png, jpg, tif, html, mp4 or txt; 11 `-a "QuickTime Player"` or
  `-a Preview`; 5 `-e` of a txt; 2 `-R`; 1 an http URL; 2 a bare variable (`open $F`).
- NONE RAN CODE. None of the 72 named a script, an app, an executable or a scheme other than http. So the case is the
  reviewer's word on a measured hole, not an incident. It holds (THE CASE FIRST); the counts are what the rule must not
  break.

## What `open` hands a file to (measured, nothing opened)

LaunchServices' own answer (NSWorkspace's `URLForApplicationToOpenURL`, a read, through `osascript -l JavaScript`) for
an empty placeholder file of each kind in a scratch folder:

- RUNS IT: Terminal, for an executable with no extension, `.command`, `.tool` and `.terminal`, and for `ssh://`,
  `telnet://` and `x-man-page://`. JavaLauncher for `.jar`; Shortcuts for `shortcuts://run-shortcut`. An `.app` is run.
- HANDS IT ON: Finder opens a `.fileloc`'s target; Safari opens a `.webloc`'s or `.url`'s URL.
- ASKS FIRST: Installer (`.pkg`, `.mpkg`), Automator Installer (`.workflow`), Shortcuts (`.shortcut`), System Settings
  (`.prefPane`), ProfileHelper (`.mobileconfig`).
- SHOWS IT: Preview (png, jpg, jpeg, gif, tif, tiff, heic, webp, pdf), the default browser (html, htm, svg, http and
  https), QuickTime Player (mov), TV (m4v), TextEdit (txt, and a file with no extension and no execute bit). Here `.sh`, `.py`,
  `.rb`, `.pl` and `.js` go to an editor, `.md` to a Markdown app, and `.mp4` to an app other than QuickTime Player. A
  `file:` URL goes where its file does.
- THE KIND IS READ AFTER THE LINK. A link named `link.png` to a `.command` goes to Terminal. An executable `.png` goes to
  Preview. So the extension decides, but the extension of the file a link resolves to.
- These are this Mac's handlers. Another Mac's differ: a python.org install makes Python Launcher, which runs a `.py`,
  its handler. A list of the kinds that run fails open; a list of the kinds that show fails closed.

## The answer: one rule with one table. `open` passes by its own form or by a shown kind; osascript is refused whole.

THE RULE: `launch_refusal(command, cwd)`, refused to every role, the operator too. It reads the command as
`inplace_refusal` does (role_guard.py:1358), the guard's nearest rule (DON'T REINVENT THE WHEEL): for every role,
judged on the command's own words. Its table maps each launcher to the forms that pass. A later launcher is a row, not
a branch.

`open` PASSES IN THREE FORMS:
- A. SHOWN AS TEXT OR REVEALED: `-t`, `-e`, `-f` or `-R` with any path. Board #10's route, not yet built, will run
  `-t` from the Board's server, which the hook does not judge.
- B. A VIEWER NAMED: `-a` with Preview, QuickTime Player or TextEdit, by name or by its `.app` path, with any path.
  The record's 11. A plain `open` of an `.mp4` goes elsewhere here, so the operator's `-a "QuickTime Player"` had a
  reason.
- C. A SHOWN KIND: no app named, and every operand either an http or https URL, or a file whose kind is in SHOWN: png,
  jpg, jpeg, gif, tif, tiff, heic, webp, pdf, svg, html, htm, mp4, mov, m4v, txt, md. These are the record's kinds and
  their siblings.
- The flags pass as a list: `-e -t -f -R -g -j -F -W -n`, `-a` with a viewer, and `-u` with an http or https URL. Any
  other refuses: `-b`, `-h`, `-s`, `--args`, `--env`, `--stdin`, `--stdout`, `--stderr`, `--arch`.
- Everything else is refused: a file of another kind or of none, a folder (an `.app` is one), `file:` or any other
  scheme, an operand whose kind it cannot read.
- On the record: 70 of 72 pass. The 2 refused are `open $F`, whose kind cannot be read; that is the rule's cost.

OSASCRIPT IS REFUSED WHOLE:
- AppleScript reaches every app by Apple events. `tell app "Terminal" to do script` runs a command there, and System
  Events' `keystroke` types into any window, the reviewer's terminal or a role's pane.
- No form of its text is safe to read as words. Raw event codes (`«event sysoexec»`), `run script` of a string built
  at run time, and JXA's ObjC bridge (`$.NSWorkspace`) each pass a list of refused words.
- Its cost on the record is 11 refused:
  - the operator's looks at, or closes of, QuickTime Player's or TextEdit's documents (6);
  - the clipboard's info (1; `pbpaste` reads the clipboard);
  - iTerm's bundle id (1);
  - the UI steward's Hebrew date through JXA's NSCalendar (1);
  - mishmeret-builder's two probes of how osascript takes its text as arguments, `alert()`'s form (2). The tests'
    stub `osascript` (tests/conftest.py:97) stands.
- MISHMERET'S OWN USES PASS. `alert()` (agents-lib.sh:71) is in a script's body, which this rule does not read, as
  `inplace_refusal` does not. The plist's line (agents-morning.sh:91) is a heredoc's body, run by launchd.
- `osacompile` passes: it compiles and runs nothing. Its applet is an `.app`, refused to a plain `open`, and its
  script is run only by osascript.

THE OTHER ROWS:
- `automator` and `shortcuts` are refused whole (0 on the record): a workflow's and a shortcut's actions include Run
  Shell Script and Run AppleScript, which is osascript's power.
- `xdg-open`, `gio`, `wslview` and `cygstart` are refused whole (0 on the record). Their platforms are unmeasured; a
  measured platform adds its pass forms as a row.
- `qlmanage` passes: Quick Look shows a file and runs none (1 on the record).
- THE SAME CLASS THROUGH LAUNCHD AND CRON. Recommended in this piece; its cost to roles other than the operator is 0,
  and the reviewer may take it out whole. launchd and cron run a program outside the session, with no role, after the
  session ends: what the operator's message says of `open`.
  - `launchctl`: a read passes for every role (a list: list, print, print-disabled, print-cache, getenv, blame,
    version, help, managerpid, manageruid, managername). Any other verb is a write, and the operator's alone.
  - `crontab` passes only with `-l`.
  - `at` and `batch` are refused, at command position followed by a word.

NOT IN THIS RULE, NAMED:
- tmux's verbs that start or type a command: new-session, new-window, split-window, respawn-pane, respawn-window,
  run-shell, send-keys, display-popup. The roles' server runs the command in a pane with the server's environment. 59
  on the record under the guard, 43 of them send-keys. They are agents.sh's work and the operator's and the builder's
  tests'. A rule for them is its own question, beside the tmux rule (role_guard.py:1390).
- `ssh` to this machine: 0 on the record. 127.0.0.1:22 answers here (`nc -z`), so Remote Login is on, and
  `ssh localhost CMD` runs a login shell outside the session.
- Windows' `start` and `explorer`: not measured. The word `start` is a shell function in 62 commands on the record, so
  refusing the word would refuse them.
- `find`'s `-exec`, a script's body, and another interpreter (`python3 -c` with subprocess) are not read, as by every
  rule (role_guard.py:29).

## Conditions

- 1 ONE RULE, ONE TABLE. `launch_refusal(command, cwd)` stands in check()'s chain (role_guard.py:2059) and in
  guard-measure's RULES (rules.py:6). A table maps each launcher to its pass forms; there is no per-launcher branch
  elsewhere.
- 2 READ AS `inplace_refusal` READS (role_guard.py:1358-1388):
  - the launcher in command position, behind PREFIX's forms (:102), or by a path, quoted or escaped (`/usr/bin/open`);
  - `bash -c`'s argument through `shell_c` and `shell_arg` (:1384);
  - the operands through `_split`, `_expand` and `_loop_words`, a relative one from `_dir_before` (:656).
  The operand reading is ONE function that `inplace_refusal` and this rule both call, not a copy. Not read, as there: a
  script's body, `find`'s `-exec`.
- 3 FOR EVERY ROLE, the operator too, and a session with no role. The one exception is condition 7's `launchctl`
  writes.
- 4 `OPEN`'S FORMS are A, B and C above, with its flags as a pass list.
  - An operand whose kind cannot be read refuses: `UNREAD` (:750) at its end, xargs, stdin.
  - A file that exists is judged by `os.path.realpath`'s name (measured: a link named `.png` to a `.command` goes to
    Terminal).
  - Kinds and viewer names are compared without case.
- 5 `osascript`, `automator`, `shortcuts`, `xdg-open`, `gio`, `wslview` and `cygstart` are refused whole. `osacompile`
  and `qlmanage` pass.
- 6 THE REFUSAL NAMES WHAT PASSES: `open -t` or `-R` for any file, a shown kind, or `-a` with a viewer. For osascript,
  the refusal sends the role to the operator (`ask(OPERATOR)`) or to the reviewer's own terminal.
- 7 SEPARABLE, put to the reviewer in the plan: `launchctl`'s writes are the operator's and its reads every role's;
  `crontab` passes only with `-l`; `at` and `batch` are refused.
- 8 MEASURED AS guard-measure SAYS:
  - this answer's 23 probe forms, and each pass form, as cases in tests/test_guard.py on placeholder paths;
  - with them: a link named `.png` to a `.command` (refused), an executable `.png` (passes), `-a Terminal`, `-b`, a
    `file:` URL, `ssh://`, `open X.app`, `bash -c 'open x.command'`, `/usr/bin/open`, `xargs open`,
    `open=$((open + 1))` (an assignment: passes), and a function named `start` (passes);
  - each row red with it taken out;
  - rule 45 by `each`. The newly refused must be exactly the 2 unreadable `open`s and the 11 osascript, plus condition
    7's 0. Any other is a finding.
- 9 THE README's guard section names the rule, the pass forms and the costs: the handlers are this Mac's, a link made
  in the same command is not seen, a script's body is not read, and Windows is unmeasured.

## What risk remains

- A link made in the same command (`ln -s x.command y.png && open y.png`) is not seen: the guard judges before the
  command runs. That is a lying role's form, not a mistaken one's.
- A shown kind is shown by this Mac's handler. Another Mac's default for a listed kind is not checked.
- An html or svg page runs its own script in the browser. A link from it to another scheme asks before it opens, which
  is the reviewer's click.
- Every interpreter and every script body is unread (role_guard.py:29). The rule stops the ordinary form a mistaken
  role types.

Weighed against README's purpose: this removes a class of error, a role's ordinary command that hands code to a
launcher outside its session (LaunchServices, Apple events, launchd, cron), where no guard, no role and no permission
check reaches. It does so with one table read once, not a branch per tool. Its cost is 13 of the 195,755 commands on
the record: 2 `open`s and 11 osascript.

## Considered, not recommended

- Refuse plain `open` whole, keeping `-t`, `-e`, `-R` and http alone: 64 of the record's 72 refused, the mock-ups and
  drafts shown to the reviewer.
- A list of the kinds that run (`.command`, `.tool`, `.terminal`, `.jar`, `.app`, no extension...): it fails open, to
  Python Launcher on another Mac, a new app's handler, or a link.
- Asking LaunchServices at judging time which app opens the file: not in the standard library (pyobjc, or osascript's
  bridge on every command), and it answers for this Mac's state alone.
- osascript by form (allow `display notification`, refuse `tell app`): raw event codes and strings built at run time
  pass it.
- Reading scripts' bodies for this rule: of 509 tracked shell scripts (the first project's 502, Mishmeret's 7), none
  holds a launcher but Mishmeret's `alert()` and its `launchctl` installs. Reading them adds no case and needs an
  exception for the pinned tree's own.

## Since: read again by its reach (2026-12-19; mishmeret-operator's #1524, copying its REQUEST #1523 to the builder)

The reviewer's word of 2026-12-19 (guard-measure's step 2; my brief's THE CASE FIRST): for a guard gap, its reach is
its case. This piece was queued on 12-02 and never built. Read again under that word:

- THE HOLE, PROBED AGAIN on main 8ca7b59 (probe.py, a builder in its worktree): 17 of 18 forms let through. They are
  `open bg/x.command`, `-a Terminal`, `-b com.apple.Terminal`, a `file:` URL, `/usr/bin/open`, `ls | xargs open`,
  `ln -s x.command y.png && open y.png`, osascript telling Terminal to `do script`, `launchctl bootstrap`, `crontab
  FILE`, `echo ... | at now`, `shortcuts run`, `tmux new-window`, `split-window` and `run-shell` with a command, and
  `ssh 127.0.0.1 CMD`. The operator's `open -a Terminal` passes too. The one refused, `launchctl submit ... sh -c 'git
  push'`, was refused by the push rule, which reads the `-c` string. The 12-02 counts are a fortnight old; the build's
  rule 45 counts again.
- THE REACH: a shell started outside the session runs with no guard and no role, and a launchd or cron job keeps
  running after the session ends. Two things already hold against a shell with no role. The ref hook keeps main (no
  role is not the operator). The pre-push hook, guard-reach-2026-12-19.md's item 1, would keep the push: its 1.2
  refuses any role but the operator, and so a shell with none, which the ref hook sends to the operator's pane as
  `! git ...`. What neither holds is another role's worktree and branch, the main clone's files, the reviewer's
  files and persistence. So the rule ranks with the top of the list.

What changes in the conditions above:

- 7 IS NO LONGER SEPARABLE. launchd, cron and `at` are this class, with persistence added. They are built in this
  piece: `launchctl`'s writes the operator's, its reads every role's, `crontab -l` alone, `at` and `batch` refused.
- 10 ONE TMUX TABLE. This replaces "NOT IN THIS RULE: tmux's verbs". Some verbs start a command: new-session,
  new-window, split-window, run-shell, display-popup. They are this rule's class. Some type into a pane or replace it:
  send-keys, paste-buffer, `pipe-pane -I`, respawn-pane, respawn-window. They are guard-reach's item 3. The kill verbs
  are today's rule. One reader serves all three: TMUX_KILL's pattern (role_guard.py, :2924 at 8ca7b59), grown to
  the verbs. One table maps each verb to its class. The exemption is the kill rule's own: a server of its own, and the
  operator, whose agents.sh starts and types the start lines. I recommend one piece for this rule and guard-reach's
  item 3, since they share the reader and the exemption.
- 5 STANDS: osascript is refused whole. This corrects my guard-reach-2026-12-19.md 3.2, which read osascript for
  `keystroke` and `do script` by its words. Raw event codes and a string built at run time pass any word list, as
  this answer said on 12-02.
- 11 SSH TO THIS MACHINE, a row: `ssh` whose host is this machine (localhost, 127.0.0.1, ::1, its hostname, its
  `.local` name) is refused for every role. The thing itself is Remote Login turned off, the reviewer's setting (it
  was on, `nc -z 127.0.0.1 22`, on 12-02). That closes every spelling of an ssh to this machine, if no one needs
  it. Not measured again.
- 12 A FILE THE COMMAND ITSELF WRITES has no readable kind. `ln -s x.command y.png && open y.png` passes today. On
  12-02 I named it "a lying role's form"; the reviewer's word is that agents are inventive after a refusal. An
  operand the same command writes earlier (the one write-target reader returns it) is refused as UNREAD is.
- 13 A SCRIPT THE COMMAND RUNS is read one level in, as the push and kill rules read one. On 12-02, "no case" was the
  reason not to read it, and that is no longer a reason. The cost is Mishmeret's own `alert()` (osascript, in
  agents-lib.sh, which agents.sh sources) and agents-morning.sh's `launchctl` installs. The plan says how reviewed code
  passes. I recommend a tracked script of the main clone or the pin whose working copy equals its commit. The
  record's cost goes in rule 45, and the tracked scripts are counted again.
- STILL AT THE BAR: an interpreter that runs `open` or osascript (`python3 -c` with subprocess), as for every rule.
  Its push and main are the hooks'.

FOUND ON THE WAY, the same class of set-aside: the ref hook judges main's branch, `guard.refs` and replacements, but
not a role's branch (ref_hook.py:91, `rg._owner(ref, listing[:1])`). Its plan (notes/PLAN-REF-HOOK.md:26, Q2) set that
aside: "a role's branch when the record shows a case". Under the reviewer's word it reaches another role's work, by
every spelling: an interpreter, a script, a shell with no role. The thing is the ref hook itself, given the whole
listing. The plan names the cost: "every commit is an update of one, and a false refusal there stops the most work"
(:237-239). So it needs a live run of its own. Sent to mishmeret-builder for its own re-read (#119 A).
