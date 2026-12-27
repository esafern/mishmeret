# A table of forms in a guard's verdict: the rule tried before it was suggested, 2026-12-27

mishmeret-operator's #2898 asked for a judgment on a rule: the review of a change to the guard, the fence or land.py carries a
table of the class's forms, which were run and which were not. My answer is #2900. The rule is worth having, with two changes.

THE CASE. ESCAPES.md holds verdicts of this role that each rested on sound runs of too few forms, R16 already asking for the
class: the wrapper hole (V206), a cd in a shell of its own (V317), land.py's verdict rule (V172), the fresh clone (39cf04a). The
first project's escapes.csv has three of the kind (lines 94, 129, 142), so the words name the kind of change, not our files.

TRIED ON TWO OF THE FOUR (probe.py of guard-measure, placeholder paths, each guard by `git archive`). The rows are from manuals:

| The class, its source | At | Rows | Wrongly let through | On main 38f4e468 |
|---|---|---|---|---|
| Where a cd leads: man bash on subshells, most rows | f2c968a | 32 | 13 | 0 |
| The words before a command: man env, man bash | c6c1b3a | 22 | 9 | 0 |

- Each of the 13 was run in bash 5.3: the shell stays in the main tree. Of the 9, each ran a stand-in command in 3.2 and 5.3.
- 3 more of the 32 pass at both commits: a cd that fails, and two never reached. README's Limits name them.
- The piece's own list at f2c968a, cases3.json, holds 69 cases and none of the 13 (by a pattern for `(cd`, a pipe, `&`, coproc
  and `<(`). A table filled from that list, or from memory, would have looked full.
- LIMIT: I knew the escapes when I chose the rows. It shows that the manuals hold the forms, not that I would have found them.
- NOT RUN: the other two. Their rows would be a verdict's words by the moments it can change, and the tools by the kinds of path.

SO, THE TWO CHANGES: the rows come from a source outside the change, named over the table; and the verdict gives the counts and
never says that a gap is closed, since a shell's forms have no full list. The words, as R65, are in #2900. With them and README's
count of the rules on a copy of 38f4e468: test_shipped_skills.py, test_readme_counts.py, test_own_project.py, 31 passed.

This role keeps the rule from #2900 on. Its words land after the next guard piece's check, the first trial with no answer known.
Probes: verifier-keep/r65/.
