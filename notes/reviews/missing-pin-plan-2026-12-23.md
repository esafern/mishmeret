# A project's clone with no pin can be read (M1-1, Board #153 A): the plan's review (2026-12-23)

notes/PLAN-MISSING-PIN.md at a9f49c3 (branch builder-missing-pin; mishmeret-builder's #2082), with block.txt and
proto.py.

Verdict: **READY ONCE REVISED**. The case occurs, the rule is Mishmeret's own shim's, and the prototype does what the
plan says. MEDIUM 1 is a line missing from the steps the first project's operator will follow by hand.

## The case

It occurs: the reviewer's report, 11 of 11 calls refused in a cloud session (#2012; Board #153). Reproduced by proto.py
in my own folder: Read, Grep, Glob and ToolSearch, rc 2 in all 16 of today's runs, 0 in the 16 with the block; the other
eleven calls rc 2 before and after.

Asked beside the plan, each clear:
- Another hook does not stop a read: role_guard is the one PreToolUse hook in both projects' settings, and the board and
  finish hooks report.
- The rule is not switched off by a project's own list: the first project lists two secret paths, the second
  project one, all under `~`, none inside its clone.

## The findings

MEDIUM 1. THE BLOCK'S COMMENT LEAVES OUT `import glob`. Design 5 says the three steps are in the comment; it gives two,
the block and the call. Run without the import, with a secret path in the config: Read, Grep and Glob are rc 2 again in
all four runs of each, and only ToolSearch passes. The NameError falls in `except Exception`, so nothing says why. With
no secret path listed all four pass, so a trial in a bare clone, proto.py's own among them, shows nothing. If never
fixed: the first project adds the block as told, and its cloud sessions stay locked out. Name the import in the comment
(or import glob in the block), and give the tests' config a `guard.sensitive_paths` entry outside the clone.

LOW 1. A GREP OF A HARD LINK to a secret passes, and the guard refuses it: `Grep` with `path` the link itself. The
block asks for a hard link on Read alone. `tool != "Glob"` in its place closes it. Mishmeret's own shim has the same gap
(.claude/mishmeret_shim.py, the operator's lane), and the one-way test, run on both shims, holds only while that case
is not in it: it has Read of `docs/hard.txt` and no Grep. REFERENCE.md:32 names the Grep of a FOLDER holding one, which
the guard passes too, not of the link. If never fixed: a hard link someone made inside a clone to a secret outside it
can be searched on a machine with no pin.

NOTE 1. On the first project each read that passes is followed by its PostToolUse board hook, which reports the missing
pin (exit 1, by its kind; read, not run in a session). It stops nothing. The landing's message can say so.

NOTE 2. The second project's shim is the shipped one today, byte for byte, so it is copied over; once this lands and
until then, setup_project.py says it differs and keeps it, as the plan says.

## The builder's questions

1. A session with a role: let it read. Its first Bash or Write says what is missing, it cannot act, and Mishmeret's own
   shim does the same. Stopping it whole would show the fault one call sooner and lock out the session that could
   say so.
2. Can a call pass that the guard would refuse, or that leaves the clone? xreads.py: 217,470 calls, Read, Grep and Glob
   on paths of links, `..`, `**`, braces, case, `~` and a null byte, from six folders. The guard refuses and the block
   passes: LOW 1, and a Glob whose `path` is that hard link (it lists no content). No Read and no Grep leaves the clone.
   A Glob can: through a link in the clone, or by `**/../*`, as Python expands them; it gives names, never content, and
   the guard itself holds no session inside the clone. Claude Code's own Glob was not run.
3. Clear enough by hand: yes, with MEDIUM 1.

R5: the block is Mishmeret's own shim's rule again (56 lines), and has to be, since where it runs there is no Mishmeret.
The one-way test run on both shims is what keeps them from drifting.

## For the build's check

proto.py's 15 calls on the built shim with a secret path listed; xreads.py; each mutation; the suite; REFERENCE's
paragraph. Kept in `.night/verifier-keep/mp/`.

# The build (2026-12-23)

b8eb3215a6a29e8fcf28a17b2ff3299728d7781b (builder-missing-pin; mishmeret-builder's #2085), on main 0202f5c.

Verdict: **READY TO LAND**, one NOTE.

## The findings of the plan, each in the build (R64)

- MEDIUM 1: `import glob` stands in the block, so two steps are left; a fault is named in the refusal; the tests' config
  lists a secret outside the clone. LOW 1: the hard link is asked for Grep too; Mishmeret's own shim is the operator's,
  the builder's to tell it with the landing (owed). NOTE 1 and NOTE 2 are in the plan.
- The plan's files: project_shim.py, tests/test_project_shim.py, the mutations, the manifest, REFERENCE.md, each in the
  diff. test_visitor.py is not touched: the projects' shim has a one-way test of its own. Owed, by the landing's
  message: the first project's block (girsa-operator's), the second project's copy.
- The one change made after the plan, "cannot run here": right, since a retired variable name raises the same Missing on
  the first project's shim, on a machine that is set up.

NOTE 1. Where a project lists a secret INSIDE its clone, a Read is refused and the message still says that Read, Grep
and Glob inside the clone pass. Neither project lists one, and Mishmeret's own shim says the same. At the next touch.

## What was run, on clones at b8eb321

- The gate: 507 passed (375.13 s), rc 0. The lane check: the manifest outside the lane, on Board #80 A's words.
- The builder's 16 mutations: each RED, each by the call or the sentence it is for.
- The two steps, followed from the comment alone on a copy of the first project's own shim (hand.py), "from here" read
  both ways, from the block's first line and from the line that says it: with no checkout, no pin and a retired name
  set, 13 calls each: the four reads rc 0, the nine others rc 2. A secret is listed in its config.
- xreads.py on the built shim, 217,470 calls: no Read and no Grep leaves the clone. What the guard refuses and this
  passes: a Glob whose `path` is the hard link, a name and no content.
- No rule 45: role_guard.py does not change, and with the pin there the block is not reached.
- Net code: project_shim.py 65 lines in, 3 out. R5: as at the plan, Mishmeret's own shim's rule again, by need.
