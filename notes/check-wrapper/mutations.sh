#!/bin/bash
# The check wrapper's mutations (notes/PLAN-CHECK-WRAPPER.md, The measure): each alone on a fresh APFS copy of TREE,
# its test file run; prints each one's rc, failing tests and first E line. Each is expected RED.
#   bash notes/check-wrapper/mutations.sh <a scratch folder> <a Python with pytest> [TREE, default ~/work/mishmeret-builder]
S=$1; PY=$2; TREE=${3:-~/work/mishmeret-builder}
run() {  # name file old new tests
  rm -rf "$S/copy"; cp -c -R "$TREE" "$S/copy" || exit 1
  cd "$S/copy" || exit 1
  "$PY" - "$2" "$3" "$4" <<'P' || { echo "$1: NOT APPLIED"; return; }
import sys; f, o, n = sys.argv[1:4]; t = open(f).read(); assert t.count(o) == 1, t.count(o); open(f, "w").write(t.replace(o, n))
P
  "$PY" -c "import ast,sys; ast.parse(open('$2').read())" 2>/dev/null || [ "${2##*.}" != py ] || { echo "$1: DOES NOT PARSE"; return; }
  env -u MISHMERET_CONFIG -u MISHMERET_AS -u CLAUDE_PROJECT_DIR "$PY" -m pytest "$5" -q > "$S/$1.log" 2>&1
  rc=$?; echo "$1: rc=$rc $(grep -E '^FAILED' "$S/$1.log" | tr '\n' ' ') | $(grep -m1 '^E ' "$S/$1.log")"
}
T=tests/test_check.py
run w1-status-lost mishmeret/check.py '    return rc

' '    return 0

' $T
run w2-stderr-not-kept mishmeret/check.py 'stderr=subprocess.STDOUT,' '' $T
run w3-signal-raw mishmeret/check.py '    return (128 - rc if rc < 0 else rc), out.name' '    return rc, out.name' $T
run w4-whole-log mishmeret/check.py 'maxlen=n' 'maxlen=None' $T
run w5-not-found-raises mishmeret/check.py '    except FileNotFoundError as e:' '    except NotImplementedError as e:' $T
run w6-any-head mishmeret/check.py '    if len(head) > 1 or any(h.startswith("-") for h in head) or not command:' '    if not command:' $T
run w7-land-runs-its-own mishmeret/land.py '    rc, log = check.run_to_log(' '    rc, log = __import__("importlib").reload(check).run_to_log(' $T
run w8-one-fixed-log mishmeret/check.py 'tempfile.NamedTemporaryFile(prefix="check-", suffix=".log", delete=False)' 'open(tempfile.gettempdir() + "/check.log", "wb")' $T
run w9-log-fault-uncaught mishmeret/check.py '    except OSError as e:            # the LOG cannot be written' '    except NotImplementedError as e:            # the LOG cannot be written' $T
run w10-not-runnable-as-log-fault mishmeret/check.py '        except OSError as e:        # not runnable' '        except PermissionError as e:        # not runnable' $T
