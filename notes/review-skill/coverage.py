"""Every rule line of girsa-verifier's role file (Girsa, read-only) is Girsa's (named in its /review) or maps to one
shipped R-id; every R-id of the shipped skill is mapped once. Usage: coverage.py ROLE_FILE GIRSA_SKILL SHIPPED_SKILL"""
import re, sys
role, gskill, shipped = (open(p, encoding="utf-8").read() for p in sys.argv[1:4])
learnt = role.split("LEARNT, binding")[1]
lines = re.findall(r"^- \(([\d, ]+)\)", learnt, re.M)              # each LEARNT rule line, by its number group
yours = re.findall(r"^- \*\*(.{0,40})", role.split("WHAT IS YOURS:")[1].split("WHAT IS NOT")[0], re.M)
# THE MAPPING (the plan's table): a WHAT IS YOURS bullet by its first words, a LEARNT line by its number group
MAP = {'"Does the case occur?" is every review': 1, "Checking each landing ONCE, at the pie": 2,
       "Reviews of a plan": 3, "A step's plan accepted as ready": 4, "Don't reinvent the wheel": 5,
       "A plan's measure read as run, not as p": 6, "What escapes, counted": 7,
       "15, 24, 29, 48, 50": 8, "10, 52, 53, 57, 59, 70, 74": 9, "68#1": 10, "17, 34, 61, 75": 11, "32, 43": 12,
       "16, 25, 63, 69": 13, "82": 14, "87": 15, "31, 50, 51, 56, 65, 66, 71": 16, "4, 46": 17, "7": 18,
       "17, 30": 19, "41": 20, "20, 48, 62": 21, "36": 22, "40": 23, "34": 24, "16, 27": 25, "88": 26, "63#1": 27,
       "55": 28, "44": 29, "53": 30, "28": 31, "47": 32, "79, 80": 33, "18": 34, "2, 11, 35, 38, 45, 67, 72": 35,
       "1, 58": 36, "3, 15, 52": 37, "26": 38, "27": 39, "35, 69": 40, "60": 41, "64": 42, "67#1": 43, "68#2": 44,
       "70": 45, "71": 46, "72": 47, "85": 48, "83": 49, "23, 24, 43": 50, "14": 51,
       "91": 55, "13, 40": 56, "33": 57, "50": 58, "67#2": 59, "63#2": 60, "20": 61, "81": 62, "42": 63}
# Girsa's architect lines with general forms (89 R52, 92 R53, 90 R54) are in its /review, not the role file
ARCH = {"89": 52, "92": 53, "90": 54}
seen, keys = {}, []
for g in lines:
    seen[g] = seen.get(g, 0) + 1
    keys.append(f"{g}#{seen[g]}" if lines.count(g) > 1 else g)
keys += [y.split("**")[0] for y in yours]
hit = lambda k, m: k == m or (not k[0].isdigit() and k.startswith(m))   # a number group exactly, a bullet by its start
missing = [k for k in keys if not any(hit(k, m) for m in MAP)]
stale = [m for m in MAP if not any(hit(k, m) for k in keys)]
ids = sorted(list(MAP.values()) + list(ARCH.values()))
shipped_ids = [int(n) for n in re.findall(r"^- \(R(\d+)\)", shipped, re.M)]
for a in ARCH:
    assert f"({a})" in gskill, a
print(f"role file: {len(lines)} LEARNT lines, {len(yours)} WHAT IS YOURS bullets; mapped {len(MAP)}; architect lines {len(ARCH)}")
print("unmapped:", missing); print("mapped to nothing in the file:", stale)
print("R-ids mapped twice:", sorted({i for i in ids if ids.count(i) > 1}))
print("shipped R-ids:", len(shipped_ids), "unmapped R-ids:", sorted(set(shipped_ids) - set(ids)),
      "mapped but absent:", sorted(set(ids) - set(shipped_ids)))
sys.exit(1 if missing or stale or set(ids) != set(shipped_ids) or len(ids) != len(set(ids)) else 0)
