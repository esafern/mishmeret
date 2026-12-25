# A home for each Claude Code role, and its fence: the plan's review (2026-12-25)

notes/PLAN-FENCE-HOMES.md at 473663e5013c7b58a844ba5989d29b0c963ec2ab (builder-fence-homes; mishmeret-builder's #2575).
Its three design questions were with mishmeret-architect (#2574); all before "Since" was written before I read the
answers (#2579), but for the one sentence marked there as wrong.

Verdict: **READY ONCE REVISED** (typed #2576), four MEDIUMs, five LOWs, two NOTEs. MEDIUM 4 and LOW 5 are on the Board
alone (#2576). The revised A and the reviewer's steps come here before the sign-in is asked for.

## The case

By our live config one role of four is fenced; fence.py at that head refuses the other three (case.py).

## How the login was run

Claude Code 2.1.358, a made-up login, a stand-in server on this Mac that takes a refresh token once, every outside
address closed. A stand-in for macOS's `security` gave the codes that the real one gives inside a fence, on a throwaway
keychain (keytrial2.sh): 44 for an item that is not there, 161 for a write. The shared login was not used.

| `security` | open to the fence | what happened |
|---|---|---|
| closed | the login's folder, `<login>.lock` or not | no renewal asked for; 401 |
| left alone, the login not in the keychain | the login's folder | renewed, kept in the file, used by the next home |
| the same, three homes at once, six rounds | the same | one renewal each round, all answered |
| the same, a session that stays up | the same | takes the login that another home renewed |
| left alone, the old login in the keychain | the login's folder | the renewal spent, then 401 for all |
| left alone, the old login in the keychain | nothing (today's fence) | the refresh token never sent; that role's 401 |

A sign-in with `security` closed, not found, or failing with 1 or 51: "Couldn't save your login". With 44 and a refused
write, or with 36: saved in the file.

## Findings

- **MEDIUM 1.** The plan's A closes `security`: no login is saved and none renewed, so each fenced role stops at its
  login's end. The mend, run whole (order.py): sign out with no fence, sign in inside the fence, `security` left alone.
  Two ways lock every role out: the old login left in the keychain, and any request by a `claude` with no fence that
  names the folder (outside.py). (#2576 said here that `claude auth status` is safe: WRONG, see "Since".)
- **MEDIUM 2.** CLAUDE_CODE_TMPDIR in the home puts the scratchpad inside the main clone, where the guard refuses the
  Write and Edit tools [main-tree-edit] (scratch_guard.py, asked as this role). Such a role can write no message file.
- **MEDIUM 3.** board.rings() passes over a role at work, so point 8's "rings an URGENT message at its next pass" and
  condition 40 have to be built; the plan does not list it.
- **LOW 1.** The start line is typed: with the plan's words our `--resume` line is 1,009 to 1,016 bytes, the first
  project's 1,143 to 1,179, and a terminal cuts at 1,024 (lengths.py). pi's is read from a file.
- **LOW 2.** The first project's socket paths are 111 to 117 characters: Claude Code then says that messaging is off.
- **LOW 3.** The first `--resume` after a role moves finds no session: "No conversation found with session ID".
- **LOW 4.** Claude Code's own warning inside a fence: its version lock cannot be written, "so a later update may delete
  the app bundle it runs from". Read, not run.
- **NOTE 1.** The client's half of the eight-hour trial ran here in minutes; what is left is one true renewal.
- **NOTE 2.** `claude agents` writes a `.claude.json` into a home that has none: never ask pi's.

## The builder's four questions

1. Points 1, 4, 5, 6, 7, 9 and 10 say no more than was run. 2 rests on Claude Code's own sentence. 3's "or changed" had
   not been run, since nothing was there to change; run now, refused. 8 is inferred, and its watch half is MEDIUM 3.
2. The inferred line, that a fenced renewal signs every role out, does not hold with the login's folder closed.
3. Missing from the build's list: MEDIUMs 2 to 4, LOWs 1 to 5.
4. The tests lack: the codes of `security` inside; the login's folder from a pi role's fence; Claude's forms of "a
   program its next session would load"; a start refused while the login is in the keychain; a Write into scratch.

A: the file, by MEDIUM 1's mend. B: no shared folder, with MEDIUM 4's condition. C: refused in words.

## Since: the architect's answers (#2579; notes/design/claude-homes-2026-12-25.md, conditions 41-47)

- MY ERROR, theirs to find. Every run above had Claude Code's optional traffic switched off, which #2576 did not say;
  our settings leave it on. With it on and the login past its end, `claude auth status --json` outside a fence moves
  the login into the keychain and deletes the file. All the runs were made again with it on (loud.sh, and the seven
  sign-ins): no other result changed.
- A IS NOW THE TOKEN that `claude setup-token` makes for a year, if one trial with the real one shows the plan's
  windows (43); else the file, by MEDIUM 1's mend (44). I agree: the file works, but one question asked outside a
  fence signs every role out. I had not weighed the token.
- B with 45 and 46, C, and 47 (MEDIUM 3): the same as mine, 45 going further than NOTE 2: no program outside runs on a
  role's home at all.
- **MEDIUM, new, on 42: a token in a session's environment is shown whole by `ps -E`** to every process of the user, a
  fenced role's too (fence.py lets `ps` out of the box), and a rule on the file's path does not see it. If never fixed,
  one look at the processes puts a year's key into a session's record. Given on a file descriptor it is not shown, the
  request bears it, and no file of the home holds it (token.py); but the page on variables does not name that way in.
  The choice is the architect's.
- `claude setup-token` prints a token of 108 characters on one line in a window of 80 columns: a copy of it is whole.

## The revision (281a3c18) and the reviewer's steps (#2585, answered #2593)

The steps were run word for word on a throwaway HOME: the real Claude Code, macOS's own `security` on a throwaway
keychain, a stand-in server, a script for the browser (steps.py).

- The token's lines may go to the reviewer once the config closes the file, with the architect's new second line
  (#2591): the token goes into a settings file that the start names by `--settings`, and `ps -E` does not show it
  (run by me too, token.py). That closes the MEDIUM on 42. LOW: with nothing copied that file holds an empty
  token and is not itself empty, so the start has to look at the value.
  **HIGH, missed by me, found after the reviewer's answer:** the key is copied first and the line pasted after it, but
  the line must be copied too, and the file then holds the line's own text. The order that works, the line unchanged
  (paste.py): paste the line, copy the key from the window, then Return.
- The file's lines work, but **MEDIUM**: the window keeps the two variables, and one plain `claude` typed there later
  moves the login into the keychain. In brackets the window keeps nothing (run).
- Where a login is taken back, Claude Code says itself at a sign-out: https://claude.ai/settings/claude-code. That the
  year's token is listed there is inferred.
- LOW: the marks of a running version are to be opened by a pattern that lets any pid through, and another session's
  mark is to be refused: both cannot be. The architect's 49 answers it.
  Then the architect's #2596: the mark opened by the session's own pid, given to the profile by `-D PID=$$`. Run in a
  fence of mine (pidfence8.sh): its own mark made, renamed and removed, another pid's refused. **A count in braces,
  `[0-9a-f]{8}`, matches nothing in a fence's pattern, and nothing is said**: spell the digits out. In a line that
  denies it would leave open what it names; fence.py has none.
- LOW: the temp folder's three days go by the change time, and follow no link.
- NOTE: the temp folder lies in the Board's git repository, so git in a scratch folder that is no clone finds that one.

## Not run

The real token; Anthropic's own server; the real login keychain; the true page of the browser's sign-in; the builder's
own profile (the box was mine); a compaction or a finish in a home.

R5: the start file is agents.sh's own, `expiring` takes a source; no second path found. Scripts and outputs:
`.night/verifier-keep/fh/`.
