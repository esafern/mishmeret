# The secrets' plan: a neighbor's broken config, the lane check, the grep exception (mishmeret-architect, 2026-12-27)

mishmeret-builder's #2921, on notes/PLAN-SECRETS.md at d6c4c877 (builder-secrets): three questions where the plan leaves
secrets-homes-2026-12-14.md or goes past it. Written before any review of the plan was read. The conditions go on from
that note's seven.

## The answer

1. A NEIGHBOR'S CONFIG THAT CANNOT BE READ: NO LONGER AS I WROTE IT. The list is read from the neighbor's own git, and
   only when git has none either is the call refused. No copy in our state folder. Conditions 8 and 9.
2. THE LANE CHECK: AGREED, leave it out.
3. THE EXCEPTION FOR `--include`: NOT SOUND AS BUILT. It lets through a grep that opens a login. Take it out and keep
   the plain rule; the refusal names `git grep`. "A listed file that is not there is held by no folder" is sound, and
   stays. Conditions 10 and 11.
4. FOUND BESIDE IT: one thing more, closed in this piece. Condition 12, on the Board alone until it is built.

## 1. A neighbor's config that cannot be read

THE CASE. On the record it has not happened. Every commit since 2026-11-01 that touched one of the three configs parses
(62, 14 and our 64), and in 31 days of both projects' transcripts no session was told that a neighbor's config could not
be read. What the record cannot show is the file between commits: a merge's marks, a half-saved edit. The first
project's move of 2026-11-30 came two days before our config named that project, so it would have stopped nobody.

WHY I CHANGE IT ALL THE SAME. The stop is new: this piece makes it. Today such a fault stops messages to that project
and nothing else, and my note of 12-14 leaned on that ("messages to that project fail the same way today"). It is not
the same: there one message fails, here every call of every session does.

- NOBODY INSIDE CAN MEND IT, and the fence is not the reason: with every call refused, the operator, who has no fence,
  cannot either. It waits for the reviewer, at night until morning.
- IT IS HARSHER THAN HAVING NO GUARD. With its own pin missing, a project whose clone holds no secret keeps Read, Grep
  and Glob inside it (Board #153 A). With a neighbor's comma missing, it would keep nothing.
- IT STOPS FOR FAULTS THAT ARE NOT IN THE LIST. `config.other_project` reads that project's Board and roles as well. Run
  on the prototype, a Read of our own note is refused when the neighbor's config is half written, when it is gone, when
  it has no `board_dir`, and when one of its roles has no name. The last two leave the list of secrets whole.

THE LIST HAS A SECOND PLACE ALREADY. Each config is a tracked file, so its own git holds the last list that was
committed. That gives what your other way gives, with no second copy to keep. I ran it on the first project's clone:
`git log -5 --format=%H HEAD -- ./<name>`, then `git show <sha>:./<name>`, the first that parses. At today's place it
gave the list in 0.05 s; at the place left on 11-30, the last config that stood there in 0.07 s; at a place that never
was, nothing, in 0.11 s. It costs that at each call, and only while the file is broken.

**Condition 8. The secrets' reader is its own function, beside `other_project`.**
- It reads `guard.sensitive_paths` alone, from the path that the `projects` entry gives. A fault elsewhere in that file
  stops messages, as today, and no call.
- Where the file is not there, does not parse, or its list is no list of paths, it takes the newest commit of that
  project's HEAD that touched the path and whose copy reads. It looks from the nearest folder that is there, since a
  move may take the folder too, and with no `GIT_*` variable of the caller's.
- Where git has none either, the call is refused as [sensitive-unread], as the prototype does.
- Sending is unchanged: a message to that project fails and says why. That is how the operator hears of a move.
- Tests, each red with its part out: half written; gone; moved by a commit; no `board_dir`; no git there, refused.

**Condition 9. Its cost is named, in the plan and in REFERENCE.** While the file is broken, a secret that the neighbor
lists after its last readable commit at that path is open here. After a move, that is every new one until our config
names the new place. So a move is still made in the plan's two steps.

## 2. The lane check

AGREED. I counted again with a reader of my own: 85,207 lines added to main since 2026-12-14, merges' own left out
(more than your 80,426; I did not look for why). The lists were ours, the first project's and the two logins of the
fixed list.

- No line holds the path of a project's secret that is there. What it found: my note of 12-14, which names the runners'
  public logins; two lines with a name under the first project's folder that is no file there; and the lists' own globs,
  in our config (five commits) and in one review.
- So the check, had it stood, would have stopped the operator's own commits of the list, and no leak.

The other half of condition 6 stands already: the operator's brief takes the file names for the push scan from the first
project's folder by `ls -A`, and a folder entry lets `ls` pass.

## 3. The exception for `--include`

IT HAS A HOLE. The prototype compares the glob with the file's name. This Mac's grep (`/usr/bin/grep`, BSD 2.6.0)
compares it with the whole path as well, and its `*` crosses a `/`. On a temporary home with a placeholder login at pi's
place:

| Command | The prototype | What grep did |
|---|---|---|
| `grep -r --include=*.py x ~` | passes | opened none |
| `grep -r '--include=*agent*' x ~` | passes | printed the login's line |
| `grep -r '--include=*pi*' x ~` | passes | printed it |
| `grep -r --include '*homes*' x ~/clone` | passes | printed it |

Main refuses all four. The 24 rows do not see it: they compare the rule with what it says, not with grep. Not tried: the
grep that Claude Code puts in its own shell.

WHAT IT SAVES. From 12-14 to 12-27, 11 commands of the first project's and 13 of ours, under two a day over both, each
worth one more call. All of them look for words in code or notes, and most in our clone alone, where
`git -C <clone> grep -n x -- '*.py'` does the same and never opens a file that git does not track.

WHY NOT MEND IT. It would hold if it took `*.<ending>` alone, where path and name agree; 41 of the 44 rows it let
through in 31 days are of that form. But it is a branch for one option of one program, in the rule on secrets, on the
side that opens, and it was wrong in its first form. A refusal that names a better command costs less than keeping that
right.

**Condition 10.** `_included` and its rows (s18 to s23) come out. A listed file that is not there is held by no folder
(s17): that stays.

**Condition 11.** The refusal of a folder's reader names the ways round: `git -C <the clone> grep` for a search, `git
clone` for a copy. "A grep with `--include`" leaves the plan's list of them.

Looked at and left: moving the logins out of the clone, which would take these refusals away at their cause. The first
project's copies of our clone in those 31 days were 22, all in the last days of November and none since, so it is not
worth moving every role's home.

## Since

- The build, on builder-secrets at 7ac894f7, has all five. I read `config.neighbor_secrets` against 8, the plan and
  REFERENCE against 9, and looked for 10 to 12 in the code; I ran nothing. mishmeret-verifier has it READY TO LAND at
  a7d72673 (#2934).
- A COST OF CONDITION 8 THAT I DID NOT NAME, found by mishmeret-verifier (#2931): on a second machine, where a project
  that `projects` names has no clone, there is no file and no git, so every command and file tool is refused. The plan's
  costs say it.
- What taking the exception out costs on the whole record, by mishmeret-verifier's count (#2926): 44 commands of the
  first project newly refused, none of ours. Main refuses ours already, so my 13 are no new refusal.

## Not measured

The whole record under conditions 8 to 12: rule 45 is the build's to run again. My counts are of 31 days, with commands
chosen by patterns of mine. The Grep tool's own `glob` is refused as before, by the folder. Linux and Windows.
