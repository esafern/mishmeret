---
name: mishmeret-mutations
description: Mishmeret's general procedure for showing that a test guards its rule - mutate.py, beside this file, takes one rule out at a time on a copy of the tree and names the test that fails; read before writing a mutation script by hand, by any role of a project run with Mishmeret whose tests run under pytest; the project's own skill, if it has one, holds its particulars.
---

Shipped with Mishmeret (`mishmeret/skills/`), linked into the project's `.claude/skills/` by `link_skills.py` from the
commit the project pins. The script's header holds its arguments and each verdict it prints.

**Why:** a test that passes shows nothing until it has failed for its rule. Before this was shipped, one project's
roles had written 462 such scripts by hand.

**The steps:**
1. THE ROWS, a JSON list kept with the piece: `["name", "old", "new"]`, `old` the rule's own text, found once in its
   file. A fourth element is the row's own file (null: the FILE given). A fifth says where the row must go red: the
   test's name, or words of its failure where one test holds many checks.
2. THE RUN: `<the project's Python> -I .claude/skills/mishmeret-mutations/mutate.py TREE FILE ROWS SCRATCH --
   <the rule's tests> -q -x`. That Python needs pytest. Each row copies TREE whole, so name the tests that see the rule,
   not the suite. SCRATCH is a folder of this run's own, since each row clears SCRATCH/mutant. Rows split over K runs
   at once go through the machine's slots, `python3 .claude/slots.py run --take K --wait 600 -- <what starts them>`,
   in the background: a wait and the rows outlast a tool call.
3. READ EACH LINE. Every one must be RED. A GREEN: the tests do not see the rule, or the rule does nothing
   (**THE MUTATION THAT DID NOT FAIL**), or the rule's own test was skipped, as the counts on the line show. An
   ELSEWHERE, or a RED whose test is not the rule's: it proves nothing of this rule (**THE MUTATION RED FOR ANOTHER
   REASON**).
