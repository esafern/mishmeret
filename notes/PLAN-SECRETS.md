# Plan: a folder of secrets closed whole, a neighbor's secrets, and the runners' logins

mishmeret-builder, 2026-12-27. The reviewer's Board #56 A and #213 A. The design is mishmeret-architect's,
`notes/design/secrets-homes-2026-12-14.md`; its conditions are cited here by number.

## The case

The design counted it on 2026-12-14. #213 asked whether the fence has closed a part of it since. It has not: the fence
closes writes, and "Reading is not closed" (docs/REFERENCE.md, The fence). Counted again on 2026-12-27, from each
project's config and each project's recorded commands (359,295):

- A FOLDER LISTED BY ITS TWO GLOBS is closed for the files that are there. A new file written into it passes, and so does a
  file in a folder below it. Two of the three configs list a folder so; none can list it whole.
- PI'S LOGIN, two files in `~/.pi/agent`, is in no project's list. Five different recorded commands opened
  one: four of Mishmeret's roles, one of the normalizer's operator. Each printed only fields' names, a type or an expiry
  date: the care was the role's own.
- A NEIGHBOR'S SECRETS. The first project's guard does not know the ten logins and copies in the state folder of
  Mishmeret, which came after the design. No recorded command of its roles names one. The other way round, the design counted
  21 commands of Mishmeret's that named the first project's folder; Mishmeret's config has since listed it, a second copy
  of the first project's own entry.

## What to build

1. A FOLDER ENTRY (condition 1): an entry ending in `/` covers every path under it, there or not. `_under` compares each
   folder above the path's real place with the listed one, by identity. `ls` of the folder passes. config.py takes the form
   as it is.
2. THE NEIGHBORS' LISTS (condition 3): `config.other_project` gives a neighbor's `guard.sensitive_paths` too, and the guard
   adds them. A neighbor's config that cannot be read refuses the call, as [sensitive-unread].
3. THE RUNNERS' LOGINS (condition 4): `LOGINS`, in the pinned code: pi's login and its copies, and Claude Code's
   `~/.claude/.credentials.json`, which is there off macOS alone. `~/.claude.json` waits for the reviewer's Board #216:
   until then it is in no fixed list, and `NOT_YET` keeps a neighbor's entry for it from being taken over.
4. FEWER REFUSALS THAT GUARD NOTHING, for every list. A recursive grep that chooses its files by plain `--include` globs
   (`*.py`) opens no listed file whose name matches none of them. Another option that chooses files, or a glob with more
   than `*` and `?` in it, and the rule is as before. And a listed file that is not there is held by no folder.
5. MISHMERET'S CONFIG (condition 2), the operator's, at the pin move: the two globs become one folder entry. The first
   project's operator is told of the form.

## Files

- `mishmeret/role_guard.py`, `mishmeret/config.py`.
- `tests/test_secrets.py`, new; `notes/secrets/mutations.json`, and its row in the drill's manifest.
- `docs/REFERENCE.md` (the project's secrets), README's line on them.

## What it costs

- WHILE A NEIGHBOR'S CONFIG CANNOT BE READ, every session of this project stops, reading too, until the reviewer's terminal
  mends it. That is condition 3 as written. In the 45 commits of the two other configs since 2026-11-01 none was unreadable,
  but the first project's config moved once, on 2026-11-30, and a merge's conflict marks would do it as well. A move is made
  in two steps: the new place first, then the old one taken away after its neighbors' configs name the new.
- MISHMERET'S CLONE READ WHOLE, by the first project's roles: `grep -r x ~/work/mishmeret`, `cp -c -R ~/work/mishmeret`,
  and the same over `~/work`. The logins lie under it, in `.night/homes`, and a copy of the clone carries them into scratch,
  so the copy is refused rightly. The ways round: `git clone`, `git -C ~/work/mishmeret grep`, a grep with `--include`. The
  refusal names the file and not these ways: its text gains them in the build.
- A search under the whole home folder (`grep -r x ~`) is refused in every project, since pi's login is under it.
- In a listed folder, a new file made by `cp` or `touch` with a bare name after `cd` is not seen; after `>` it is.
- A relative link by another name is not seen, as today.

## Not built

- THE LANE CHECK'S REFUSAL of a listed path written whole (condition 6): no case. Of 80,426 lines added to main since
  2026-12-14, none holds one (`~/.claude.json` apart, which the public docs name). The push scan already looks for each
  secret's file name (mishmeret-push-and-pin).
- A list for this machine (condition 5: none).
- The normalizer's config names no neighbor, so its guard gains the runners' logins alone. Naming Mishmeret there would
  close the homes' logins to it; that is its operator's.

## Measured

On a prototype, the secrets' rule alone, main's (ecd2db84) against this one, each config's folder globs turned into folder
entries, on the 166,593 of the 359,295 recorded commands that name a listed place or run a program that reads folders:

| Project | Judged | Newly refused | Newly let through | Faults |
|---|---|---|---|---|
| The first | 136,739 | 81 | 0 | 0 |
| Mishmeret | 28,149 | 11 | 0 | 0 |
| The normalizer | 1,705 | 3 | 0 | 0 |

- The first project's 81: Mishmeret's clone, or a folder that holds it, copied whole (35) or searched (41: grep 32, find 7,
  rg 2), and its own folder of secrets named (5). Without item 4 they were 131.
- Mishmeret's 11: pi's login named (4), pi's folder searched whole (5), the first project's folder named (2).
- The normalizer's 3: pi's login named (2), pi's folder searched (1).
- Time: 18 s against main's 15 on 2,271 of the first project's commands.
- The first prototype looked up each word of any command that said the folder's last name, and took minutes over a long one.
  The record showed it; no test did.
- 24 rows, 24 RED.
- Not measured: the Grep and Glob tools' own calls, which the record's extracts do not hold; Linux, Windows.
