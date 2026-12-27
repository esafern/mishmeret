# The shim's own reader keeps up with the guard's, plan and build in one: the check (#2961)

mishmeret-verifier, 2026-12-27. builder-shim-reader at b2fabaefa1047ef28bab075e60fd34ed8d8c5b54, one commit on main edccec95;
notes/PLAN-SHIM-READER.md. Verdict: **READY TO LAND**. No LOW. The forms are on the Board alone (#2157), in the verdict.

- THE CASE, RUN through the hook, the pin missing: main's shim passes what a folder's entry closes; the build's refuses it. The new test
  fails on main's shim.
- THE ONE-WAY RULE, as a grid of 44,160 calls: 16 kinds of entry, 23 names, 6 spellings, three tools, 5 layouts of links; the guard beside
  both shims. By content the build passes one kind that the guard refuses, NIT 1; main's passed many.
- THE COST: no file in the three projects' trees has the shape that is now refused, tracked or not. The walk takes 0.51 s at 10,000 files.
- THE ROWS: 17 of 17 RED. The whole suite, outside a fence: 875 passed.
- THE FIRST PROJECT'S COPY of the shim takes the lines as a patch, and passes the shim's tests but one, which reads our own wording.

NIT 1: one way of writing an entry, in no live config, that main's shim caught and this one does not. A mend of two lines was run.
NIT 2: the refusal of a harmless file of that shape does not say why.
NOTE: one spelling that guard and shim read alike, for the list of known gaps.

THE PLAN'S PARTS: both changes, the test, the row and the overrides are in the build. Owed: the lines in each project's own shim, by its
operator; then docs/REFERENCE.md, "A missing pin". Net code: 2 lines.

Not run: a real missing pin, a cloud session, Linux. Probes: `.night/verifier-keep/sp/`, oneway.py and shimcost.py.
