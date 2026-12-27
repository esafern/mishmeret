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
4. MISHMERET'S CONFIG (condition 2), the operator's, at the pin move: the two globs become one folder entry. The first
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

On a prototype, the secrets' rule alone, main's against this one, on the recorded commands:

TO FILL.
