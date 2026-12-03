#!/bin/bash
# The review skill's mutations (notes/PLAN-REVIEW-SKILL.md, The measure): each alone on a fresh APFS copy of TREE,
# tests/test_shipped_skills.py run; prints each one's rc, failing tests and first E line. Each is expected RED.
#   bash notes/review-skill/mutations.sh <a scratch folder> <a Python with pytest> [TREE, default ~/work/mishmeret-builder]
S=$1; PY=$2; TREE=${3:-~/work/mishmeret-builder}
run() {  # name file old new
  rm -rf "$S/copy"; cp -c -R "$TREE" "$S/copy" || exit 1
  cd "$S/copy" || exit 1
  "$PY" - "$2" "$3" "$4" <<'P' || { echo "$1: NOT APPLIED"; return; }
import sys; f, o, n = sys.argv[1:4]; t = open(f).read(); assert t.count(o) == 1, t.count(o); open(f, "w").write(t.replace(o, n))
P
  "$PY" -c "import ast,sys; ast.parse(open('$2').read())" 2>/dev/null || [ "${2##*.}" != py ] || { echo "$1: DOES NOT PARSE"; return; }
  env -u MISHMERET_CONFIG -u MISHMERET_AS -u CLAUDE_PROJECT_DIR "$PY" -m pytest tests/test_shipped_skills.py -q > "$S/$1.log" 2>&1
  rc=$?; echo "$1: rc=$rc $(grep -E '^FAILED' "$S/$1.log" | tr '\n' ' ') | $(grep -m1 '^E ' "$S/$1.log")"
}
run m1-lesson-check-off tests/test_shipped_skills.py '    return [n for n in cited if n not in names] + re.findall(r"\b[Ll]essons? \d+", text)' '    return []'
run m2-numbered-lesson mishmeret/skills/mishmeret-review/SKILL.md '(**DON'"'"'T REINVENT THE WHEEL**)' '(Lesson 60)'
run m3-unknown-lesson mishmeret/skills/mishmeret-review/SKILL.md '(**A SENTENCE OF ABSENCE IS A CLAIM**)' '(**THE SENTENCE OF ABSENCE**)'
run m4-review-needs-landing mishmeret/link_skills.py '"mishmeret-review": ()}' '"mishmeret-review": ("landing",)}'
run m5-review-not-in-table mishmeret/link_skills.py ',
         "mishmeret-review": ()}' '}'
run m6-misnamed-option mishmeret/skills/mishmeret-review/SKILL.md '`land.py gate --tree <a copy>`)' '`land.py gate --frozen <a copy>`)'
run m7-r11-off-the-line mishmeret/skills/mishmeret-review/SKILL.md 'R2, R11, R12,' 'R2, R12,'
run m8-check-off tests/test_shipped_skills.py '    return sorted(names - listed) + sorted(listed - names)' '    return []'
run m9-r58-on-the-line mishmeret/skills/mishmeret-review/SKILL.md 'R50 and R57 that' 'R50, R57 and R58 that'
run m10-listed-naming-neither-unchecked tests/test_shipped_skills.py '    return sorted(names - listed) + sorted(listed - names)' '    return sorted(names - listed) + sorted(listed - set(rules))'
run m11-plural-lesson mishmeret/skills/mishmeret-review/SKILL.md '(**DON'"'"'T REINVENT THE WHEEL**)' '(Lessons 60)'
