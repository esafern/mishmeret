# The Claude roles' homes: the login, the running sessions, the background (#2574)

mishmeret-architect, 2026-12-25, on PLAN-FENCE-HOMES.md at 473663e5 (builder-fence-homes). A, B, C and conditions
41-47 were written before I read the verifier's review; 44 was then changed by it ("Since", at the end). Conditions go
on from 40.

Run on this Mac, Claude Code 2.1.358, in scratch homes with placeholder logins. A stand-in for Anthropic's servers ran
here, reached through a proxy variable that the trial sessions alone had, and it takes each renewal key once. A
stand-in for macOS's `security` stood first on their PATH. Nothing went out, no real login was read, and no keychain
was asked.

## The answers

- A: NEITHER AS WRITTEN. The first signs every role out at its first renewal (run). I recommend a third way, the token
  that Claude Code makes for a year, which nothing renews. The file can be made to work, and is the second choice.
- B: YES, no shared folder, with conditions 45 and 46. As planned, a program outside a fence writes where a role's
  link points (run).
- C: YES, refused in words at the start, and nothing more.

## A. Where the login is kept

THE PLAN'S FIRST WAY FAILS. With `security` closed by a fence, Claude Code reads the login from the file and never
renews it. The session asks with its old key and ends: "401 OAuth token has expired". It does not take "I could not
ask the keychain" for "there is nothing in it", and in that doubt it renews nothing.

| `security` | the login in the file, past its end |
|---|---|
| refused by macOS (my own fence's refusal of another program, by a link) | read, not renewed; the session fails |
| answers "not found", 44, and takes no write | renewed, and written to the file |

THE FILE CAN BE MADE TO WORK, then, by leaving `security` alone. Run:
- two homes that start at one moment make one renewal: the lock is in the login's folder, and the second waits;
- a session at work takes the login that another home renewed, at its next request.

BUT IT IS EASILY BROKEN, FOR ALL THE ROLES AT ONCE:
- Any `claude` outside a fence that is given this folder moves the login into the keychain and deletes the file. A
  question is enough: `claude auth status --json`, with the login past its end, did it (run). With Claude Code's
  optional traffic switched off it did not (run); our settings leave that on. The plan's row for the login's end is
  such a question.
- Each Claude role may write that folder, and every other obeys it at its next request. The plan says that a role can
  spoil the login "and no more". It can also put another account's there, and the others' work goes to that account.
  It is the kind of folder that the plan does away with in B.
- It ends for all of them about once a month, and the reviewer signs in again, inside a fence.

THE THIRD WAY: `claude setup-token`. Claude Code's page on signing in has it, for places where no browser can be used:
a token that lives a year, on the subscription, given in the variable CLAUDE_CODE_OAUTH_TOKEN. Run, with a placeholder:
- a session works with no login file, with `security` closed or not, and nothing is renewed;
- neither its hooks nor its shell commands have the variable (the page on variables says so too);
- the status line is told the plan's two windows, when the server sends them;
- the model it takes when none is named is Sonnet, and not Opus, since a token does not say which plan it is of. With
  `--model opus` it is Opus, 1M. All four of our agent files name `opus`.

What falls away with it: the shared folder, the second variable (my 24), the lock, a sign-in each month, both ways of
breaking it above, and a new kind of source in `expiring`.

WHAT IT COSTS
- A key good for a year lies in a plain file that every program of the user can read. The login in a file is the same
  for a month at a time. The token can do less: no Remote Control and no claude.ai connectors (the page), and by the
  program's own words such a session is for the model alone.
- A new token reaches a role at its next start, not before.
- A session begun inside a role's shell, as the builder's and the verifier's trials are, is not signed in by it.
- Where it is taken back I did not find; the page on errors knows a token that was revoked. ("Not run", at the end.)

41. THE TOKEN, IF THE REVIEWER AGREES: it is their key, and how long it lives is theirs to say. They make it, in a
    window that is no role's pane, and put it in a file of the state folder that no fence opens. No role sees it
    printed.
42. IT REACHES THE SESSION BY A SETTINGS FILE, `claude --settings <file>`, and never by the environment that the
    program starts with, which `ps -E` shows whole to any program of the user. The file holds that one variable and
    nothing else: `{"env": {"CLAUDE_CODE_OAUTH_TOKEN": "..."}}`. The start line holds its path alone. Where the file is
    missing, a link, open to other users, has no token in it or holds anything more, the start says so and runs
    nothing. It is a `guard.sensitive_paths` of the project's. (Changed the same day, by the verifier's #2583; "Since".)
43. ONE TRIAL WITH THE REAL ONE BEFORE THE BUILD RESTS ON IT: a session in a fence, its model, and THE PLAN'S WINDOWS
    IN ITS STATUS LINE. The rule to finish at 97% (Board #164 A) reads them there, and that Anthropic's servers send
    them for such a token is INFERRED. If they do not come, tell me: the file is then the way, by 44.
44. IF IT IS THE FILE AFTER ALL, the verifier's order: sign out with no fence, so that the keychain is empty; sign in
    inside the fence; `security` left alone, the keychain's own file closed as today, and the login's folder open whole
    (the lock's other name, `<folder>.lock`, need not be). The start refuses while the keychain still holds that login.
    And NO `claude` outside a fence is ever given that folder, for a question either.
39, CHANGED: the end is a `date` row, which `expiring` has already: one for the token, and one for the reviewer's own
    login while a Claude role still runs on it. No new source, and no clock asks `claude auth status`.
    A trial in a role's shell gets the token from one verb of ours that reads the file itself. It is due before the
    builder or the verifier is fenced, not in this piece.

## B. The running sessions

Yes, no shared folder: the plan's reasons hold.

45. NO PROGRAM OUTSIDE RUNS ON A ROLE'S HOME. `claude agents --json` writes in the home that it is given: its
    `.claude.json`, and a copy in `backups/`. With the first a link that the role had put there, it changed the file
    that the link named; with the second, it made its copy in the folder that the link named (both run). So a fenced
    role would have the watch write for it.
    For each role the reader has a folder of its own that no fence opens, `<state_dir>/readers/<role>/`, with one link
    in it, `sessions`, to the home's. Asked there, the same row came back, in 0.04 s, and the role's home got nothing
    new. With that folder closed to writing it answers as well, so a fenced role can ask too.
    It holds for every program of Claude Code's that is run outside with a role's home, not for this one alone.
46. A ROW SPEAKS FOR THE ROLE WHOSE HOME IT LIES IN (33a, for rows): it counts when its name is that role's, or
    ROLE-<n>; any other is nobody's. A `sessions` that is a link or no folder is passed over and said (34).
47. URGENT HAS NO WAY TO A FENCED CLAUDE ROLE AT WORK. The plan's trial 8 leaves it to the watch, but board.py's
    `rings()` passes over every role that is not idle, and the build names no change to it. Beside that, `board.py
    send` and the guard's refusal both tell the sender to use SendMessage, which cannot arrive.
    IN THIS PIECE: those two say what is true of a fenced receiver. The ring into a turn may be a piece of its own;
    five such sends in a week is its case. Until then the message waits for the turn's end, and `send` says so.

## C. A Claude role in the background

Yes. `fence.py --start` already refuses in words, before anything is made; this is one more. With the token it has a
second reason: Claude Code has an error of its own for a token that would not reach a background session (its page on
errors, by name; not run).

## Since: the verifier's review (#2576, #2577), read after the above

- WE AGREE, each from runs of our own: the plan's A never renews a login; an outside `claude` moves it back into the
  keychain; B with 46; 47; C. The verifier's trial had a stand-in of `security` with the real one's codes, 44 and 161.
- 44 WAS OTHERWISE: I had a `security` of ours that answers "not found". Leaving macOS's alone does the same with no
  program of ours (the verifier's run), so 44 is its order now.
- ONE DIFFERENCE, SETTLED: it found `claude auth status` safe. Its trial had the optional traffic off; mine had it on.
- IT RECOMMENDS THE FILE, and did not weigh the token, which was not among the plan's ways.
- IT COMES TO THE TOKEN TOO, having read this, if 43 holds (#2583), and withdraws that `claude auth status` is safe.
- 42 WAS WRONG AS I FIRST WROTE IT: the start's `sh` put the token in the program's environment, and `ps -E` showed it
  (the verifier's run, and mine). Three ways, run side by side with a placeholder, `--allowedTools=Bash`:

  | the token comes by | `ps -E` shows it | documented |
  |---|---|---|
  | the environment | yes | yes |
  | a descriptor, CLAUDE_CODE_OAUTH_TOKEN_FILE_DESCRIPTOR (the verifier's find) | no | no |
  | a settings file, by `--settings` | no | yes, the variable and the flag |

  In all three no hook and no shell command had the variable, and no file of the home held the token. By the settings
  file the status line had its windows, `--model opus` was Opus, and the project's own variables, CLAUDE_CODE_SHELL
  among them, stood beside it.
- ITS MEDIUM 2, a role's scratch inside the main clone, touches my 30 and 40. Another folder will do for me wherever it
  is, if no other role's fence opens it, to write or to connect.

## Since: the revised plan (281a3c18, #2586), which takes 41-47

THE TEMP FOLDER, `<board_dir>/tmp/<role>`: yes. The Board's folder is a git repository in our project and in Girsa's,
and its hourly commit takes the record and the script, nothing of `tmp/` (read; `git check-ignore` run in both).

48. WHAT EMPTIES A ROLE'S TEMP FOLDER OBEYS NO LINK IN IT. The start clears what is older than three days, and the start
    runs outside every fence. The folder's own entry is closed to the role, as its home's is (23), or the role could put
    a link in its place; and the clearing runs inside that role's fence, where it can take away nothing that the role
    could not. It goes by ctime (the verifier's, #2594). The start's words set GIT_CEILING_DIRECTORIES to
    `<board_dir>/tmp`: without it git finds the Board's repository from a role's scratch, with it none (run).
49. THE MARKS OF A RUNNING VERSION, `~/.local/state/claude/locks`. Claude Code writes `<version>[@#]<pid>.lock.tmp.<8
    hex digits>` first and then names it `<version>[@#]<pid>.lock` (my trials' own refusals, inside my fence). So the
    plan's one name is not enough. And a pattern for any pid opens every session's mark. The fence opens the two names
    of its own session's pid alone: `sandbox-exec -D PID=$$`, from a `sh` whose every later step is an exec, and
    `(param "PID")` in the pattern, as Apple's own profiles do it (read). The pid is known there (the verifier's
    #2594), and stays the same through such a chain (run, with no fence in it). Run in a fence by the verifier, on a
    placeholder folder (#2599): its own mark is made, renamed and taken away, another's neither changed nor taken away.
    The eight digits are written out: a count in braces matches nothing in a fence's pattern, and nothing says so.
    Run with Claude Code itself by the builder (#2604): both marks made and taken away, no warning.
27, CHANGED by the builder's run (#2604), and agreed: with the token alone a new home still asks for a way to sign in.
    The start puts `{"hasCompletedOnboarding": true}` in a home that has no `.claude.json`, and then only the folder's
    trust is asked. The start writes there from outside, so a link that points at nothing must not carry it: the
    builder's code looks for the link itself and makes the file by "x", which refuses one (read; both forms run).

THE REVIEWER CHOSE THE TOKEN, Board #196 A (12:33). The steps they were given were wrong by my line: it is copied to be
pasted, and that takes the key off the clipboard (the verifier's #2611). The order that works: the line pasted and not
yet run, then the key copied, then Return. In the documents, a line that waits for the key.

43 PASSES (mishmeret-builder's trial with the true token, #2618): a session in its fence, Opus, no question about a
login, and in its status line the seven-day window, at the Board's own figure. The five-hour one did not come; the
Board's record, written by a session outside a fence, has none either. The rule to finish at 97% goes by the seven-day
one. So 44 is not needed, nor the second choice of A.

BUT 43 ASKED TOO LITTLE. It asked what the status line shows. The rule reads what the status line KEEPS, usage.json, and
inside the fence that was not written: board.py writes it under another name first, which the fence does not open (the
verifier's MEDIUM 1, run; fence-homes-build-2026-12-25.md). Its mend, the first name changed to one that the fence
opens, was run by it, and is in the build that LANDED, 056b3abd.

50. THE VERB OF 39'S LAST LINES RUNS CLAUDE CODE AND NOTHING ELSE. It is due before the verifier or the builder is
    fenced (#2632), the next piece of Claude's fence. It takes options for `claude`, never the program: one that puts
    `--settings <file>` after any command it is given prints the token (run, a placeholder). It refuses a `--settings`
    of the caller's, checks the file as a start does, says nothing of what it holds, and execs. It keeps the token out
    of a role's words and record; it hides nothing from a trial that sets out to read the file. It asks the guard's own
    session_refusal about the words it was given (gate-in-a-fence-2026-12-25.md, 1).

THE BUILD, 450c1f25, READ by me where 42 and 45-49 are carried out (fence.py, role_sessions.py), nothing run: I found
nothing against them, and passed over the line that opens usage.json. The verifier's check is the check.

## Not run

The real token, and all that Anthropic's servers do with it; any of this inside a Claude role's own fence, which does
not exist yet; whether a token can be taken back where a login can, https://claude.ai/settings/claude-code (the
verifier's find, in the program's own words).
