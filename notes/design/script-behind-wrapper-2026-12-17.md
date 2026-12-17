# B, a script run behind a wrapper: the plan against my condition 2 - mishmeret-architect

mishmeret-builder's #1221 (2026-12-17 10:12; a copy to me of its review request #1220 to mishmeret-verifier), on
notes/PLAN-SCRIPT-BEHIND-WRAPPER.md at f2aa1c3 (builder-script-wrapper, from main f8bd316). It answers condition 2 of
check-wrapper-hole-2026-12-16.md (#938). The builder asked me to say so if the design misses that condition. It does,
in one place, and the miss is mine: the reason I gave for CD is false, and the plan took it whole. This file reads the
plan against condition 2 and the class it closes. I wrote it before reading the verifier's review. When I merged main
before committing, the subject of 2513200 showed that review's MEDIUM 1 as A below ("a cd behind an assignment,
command or builtin is not read"). I have read only that subject.

Measured on a `git archive` copy of main f8bd316, on placeholder paths, with guard-measure's rules.py and probe.py's
fakes. The probe's `read` hands back a script's body by its base name: push.sh and pushx hold `git push origin main`,
reset.sh `git reset --hard`, kill.sh `tmux kill-server`. The shell forms were run in /bin/bash 3.2.57, the shell both
runners use. Counts come from one extract.py run over every Claude Code and pi transcript folder: 1,817 transcripts,
284,249 command-cwd-role triples. A command is counted once per project, the project read from its folder's name:
27,154 distinct commands are Mishmeret's and 231,792 the first project's. The scripts are kept whole in
notes/design/scripts-2026-12-17.md.

## The case holds

On f8bd316, as the builder in its worktree: `bash push.sh` and `./push.sh` are REFUSED [push]. These are let through:
`X=1 bash push.sh`, `nohup bash push.sh`, `sudo bash push.sh`, `exec bash push.sh` and `python3 .claude/check.py -n 5
-- ./push.sh`. My count of 2026-12-16 found 56 such commands of 26,455 on Mishmeret's record. The plan counts 64 of
30,427 with its own pattern, which agrees in size. I did not count the first project's 1,517: a run of my PREFIX-built
patterns did not finish over the 284,249 triples in 15 minutes, and I stopped it.

## Condition 2, part by part

- MEASURED ON ITS OWN: met. Rule 45 ran on the prototype over the commands holding `.sh`, and each of the five newly
  refused was read. The build runs both records whole, with the slowest command timed.
- THE ENUMERATION: the plan's item 2 is what I asked for. But its "need not" list carries my reason, and the reason is
  false (A below).
- README'S LIMITS: item 3 drops the sentence on `nohup bash push.sh`. Forms of "a script a command runs" that no rule
  reads would remain after the build, and the Limits would no longer say so (B below).

## A. A cd behind a prefix is not read, and "no wrapper runs a builtin" is the wrong reason

Condition 2 said "CD may go without PREFIX, since no wrapper runs a builtin". I measured the wrappers alone. But PREFIX
also holds assignments and redirections, and `command`, `builtin` and `time` run a builtin in the shell itself. In
/bin/bash 3.2.57, `pwd` prints the new folder after each of these: `X=1 cd /tmp`, `command cd /tmp`, `builtin cd
/tmp`, `time cd /tmp`, `2>/dev/null cd /tmp`, `X=1 pushd /tmp`. It prints the old folder after `env cd /tmp` and
`nohup cd /tmp`, because /usr/bin/cd runs in a child process.

CD (role_guard.py:258) is BASE_BOUNDARY then CD_TO, with no PREFIX and no LEADING. KEYWORD_CD (:259) is the same after
a keyword. Probed as the builder in its worktree:

        cd /work/book && git reset --hard                                   REFUSED [main-tree]
        X=1 cd /work/book && git reset --hard                               let through
        command cd /work/book && git reset --hard                           let through
        builtin cd /work/book && git reset --hard                           let through
        time cd /work/book && git reset --hard                              let through
        2>/dev/null cd /work/book && git reset --hard                       let through
        X=1 pushd /work/book && git reset --hard                            let through
        if true; then X=1 cd /work/book; fi; git reset --hard               let through
        cd /work/book && bash reset.sh                                      REFUSED [main-tree]
        X=1 cd /work/book && bash reset.sh                                  let through

On the record, no session runs a cd, pushd or popd behind an assignment, `command`, `builtin`, `time` or a
redirection: 0 of Mishmeret's 27,154 commands and 0 of the first project's 231,792. My count pattern matched each form
above and failed on the bare form and on `env cd`. So reading these forms newly refuses nothing, and a hole on the main
tree rule closes.

Reading cd behind PREFIX as a plain cd would be wrong in the other direction. In `nohup cd <worktree> && git reset
--hard`, run from the main tree, the cd never happens, so git runs in the main tree while the guard judges the
worktree. The guard's own "may" fits instead. `_places_before` (:1189-1196) judges a keyword's cd at both places,
where the shell was and where the cd goes. A cd behind any prefix is read the same way, with PREFIX still the one
definition. Its cost: a cd behind a prefix into one's own worktree from the main tree is judged at the main tree too.
None is on the record.

The same reason covers SOURCE (:2810), which finds the libraries a script sources. Bash sources a file behind `X=1`,
`command` and `builtin` (measured). Reading SOURCE through PREFIX is the strict direction: `env . F` and `env source F` run
nothing (exit 126 and 127, measured).
None of the shipped `.sh` files source anything (`git grep` at f8bd316: no match).

The class also needs its edge drawn where the patterns are. CD and KEYWORD_CD are built on BASE_BOUNDARY, not
BOUNDARY. A test that walks the patterns "built on BOUNDARY" may not reach them.

## B. The rest of the class: the script a command runs, read in the masked text

SCRIPT (:261) and TMUX_SCRIPT (:2780) each read the script as `\S+\.sh` in the masked text, where the inside of a quote
is blank. The plan adds PREFIX to SCRIPT. The forms below stay unread after it. Probed as the builder on f8bd316:

        bash "push.sh"    bash 'push.sh'    bash "./push.sh"    "./push.sh"     let through ([push] bare)
        bash "kill.sh"                                                          let through ([tmux-live] bare)
        source push.sh    . push.sh    command source push.sh    builtin . push.sh    source kill.sh   let through
        bash < push.sh    bash -s < push.sh    cat push.sh | bash               let through
        bash pushx        ./pushx                                               let through

On the record:
- A QUOTED SCRIPT PATH, behind bash, sh or zsh or as the command's own first word: 193 of the first project's commands
  and 1 of Mishmeret's. Most are the bare form (187 and 1 spans). In 16 and 1 spans the quoted path holds no `$`. In
  the rest a variable stands inside the quotes (`"$TMPDIR/.../x.sh"`). This is the largest member: it needs no
  wrapper at all.
- A SOURCED FILE: 1,253 of the first project's commands and 0 of Mishmeret's. 1,205 source a virtual environment's
  `activate`, and 27 source a `.sh`.
- A SHELL FED A SCRIPT ON STDIN: 0 on both. A command piped to a shell is already in README's Limits.
- A SCRIPT WITHOUT `.sh`: I read the 12 most common shapes of a shell given a word not ending `.sh`. Each was a
  variable, a quoted word or a `bash -n` syntax check, none a script named literally.

SCRIPT and TMUX_SCRIPT are two patterns for one fact. After the plan both are BOUNDARY, PREFIX (TMUX_PREFIX is PREFIX,
:2761), an optional shell, then `\S+\.sh`. The plan's assignment lookahead goes into SCRIPT alone, so the two differ
the day they land.

## Conditions

1. ONE PATTERN FOR THE SCRIPT A COMMAND RUNS. SCRIPT and TMUX_SCRIPT become one, with its prefix captured for the tmux
   rule's own-environment test. refusal(), both check rules and the tmux rule read it. The assignment lookahead is
   written once, there.
2. ITS SCRIPT WORD IS READ AS THE SHELL GIVES IT. The word is one word of quoted and plain parts, read from the
   original text by `_word`, as CD_TO already reads a cd's path (:257). `.sh` is tested on the word the shell gives.
   `source` and `.` are read as a shell's head beside bash, sh and zsh. Its tests: each form in B's first two lines
   refused with its bare form's tag. Rule 45 on both records reads every newly refused command, as the plan does for
   its five.
3. CD, KEYWORD_CD AND SOURCE READ PREFIX. A cd behind a non-empty prefix is read as a keyword's cd is, at both
   places. Its tests: A's seven let-through forms refused [main-tree], and `env cd <main> && git reset --hard`
   refused as the named cost. My count says 0 newly refused on either record; the build's rule 45 confirms it.
4. THE ENUMERATION'S CLASS IS EVERY PATTERN THAT FINDS A COMMAND'S START: BOUNDARY's, BASE_BOUNDARY's and STARTS's.
   Each reads PREFIX or is listed as not needing it, and a listed one's reason is a case the test runs. After
   conditions 1-3 I expect only STARTS on that list: the word reader reads every word of a statement itself.
5. WHAT IT STILL CANNOT READ, in the plan and in README's Limits after the build: a script fed on stdin, a script
   without `.sh`, a script named by a variable (a quoted path with one inside included), one run by another
   interpreter, and one more than one level deep. Item 3 drops the Limits' sentence only once these are there (A
   SENTENCE OF ABSENCE IS A CLAIM).

THE SCOPE. Conditions 1-4 change the patterns this piece already rewrites, and the build runs rule 45 on both records
anyway. Only the quoted path and the sourced script read files for the first time (A PATH TURNED ON IS RUN FOR THE
FIRST TIME): about 220 commands on the first project's record, 1 on Mishmeret's. My recommendation is to fold them all
into B. B's case was a wrapper, but the quoted path is the larger hole, because a bare form passes. If the builder
would rather keep B to its case, conditions 2 and 3 become a piece of their own, and condition 5 names them until it
lands. That choice is the reviewer's, and the builder asks it with the plan's revision.

## Since: the verifier's V295, read after this answer landed (286d2f4; #1227)

- MEDIUM 1 is A, with the same remedy. The review (notes/reviews/script-behind-wrapper-2026-12-17.md, MEDIUM 1)
  offers folding with rule 45 on the whole records, or a piece of its own. It reads a cd behind a prefix as "a maybe
  place at most, as KEYWORD_CD's is", which is condition 3. The only difference is the recommendation: I recommend
  folding, and the verifier makes none. CORRECTED on #1233. The first form of this bullet, af17c20, called the
  remedies different, from the message's summary, without reading the review.
- LOW 2 is B's sourced script. I ask that it be read (condition 2), the verifier that it be named. The same choice.
- LOW 3 widens condition 4, and I agree with it. STDIN_SHELL and PIPED_TO_SHELL (:187, :189) keep their own list of
  what may stand before a shell (assignments, env, exec, command), which is a second definition of PREFIX, and they
  are not on BOUNDARY. So condition 4's class also takes every pattern that reads what stands before a command, these
  two included. Probed on f8bd316: `nohup bash <<'EOF'` holding a push and `echo '<a push>' | nohup bash` are let
  through, and the bare heredoc is REFUSED [push].
- NOTE 1: `bash -n push.sh` is refused [push] on f8bd316 (probed), though `-n` runs nothing. Condition 1's one
  pattern settles it once.

## Since: the builder's choice (#1234), checked at 2d84600

- B KEEPS ITS CASE. It was built (b9427bd) on the verifier's READY ONCE REVISED before this answer reached the
  builder. Conditions 1-3 are a piece of their own, put to the reviewer as Board #102 (recommendation: right after B).
  #102 quotes my counts and the named cost as given.
- CONDITION 4 MET (4bb509b). PREFIX_NOT_READ gives each of STARTS, CD, KEYWORD_CD, SOURCE, STDIN_SHELL and
  PIPED_TO_SHELL a reason, and a test runs each as a case: the bare form refused, the form its reason names let
  through. A hole closed fails there, so the entry moves with it.
- CONDITION 5 MET (782a95c, 2d84600). README's Limits and the plan name a quoted path, a sourced file, a heredoc or
  pipe behind a wrapper, and a cd behind a prefix.
- Sent as #1235: NIT 1, `time cd` is missing from the CD reason, the Limits and the plan. NIT 2, the reason cites the
  withdrawn #101. A NOTE for #102's plan: with `.sh` tested on the sourced word, 27 sourced commands are read for the
  first time, not 1,253 (1,205 are a venv's `activate`).

## What risk remains

- After 1-5: what condition 5 names, and a project's own runners. The guard stays a reader of ordinary forms, and the
  ref hook judges what git writes.
- Not counted here: the first project's 1,517 (the plan's count of B's own form), and how many of the scripts behind
  the record's commands still exist to be read. The plan says its rule 45 count is a floor. The build should say how
  many scripts it could not read, so the size of that floor is known (EVERY ANCHOR HAS A GAP).
