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
