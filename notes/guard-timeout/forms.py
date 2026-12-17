"""heredoc_write_refusal on each form: REFUSE or PASS expected, the guard in TREE, judged from a scratch folder that
holds `old.md` (the refusal names Edit for it, Write for a new path - mishmeret-architect's condition 4).
    python3 forms.py TREE CONFIG"""
import importlib.util
import inspect
import os
import sys
import tempfile

tree, cfg = sys.argv[1:3]
os.environ["MISHMERET_CONFIG"] = cfg
sys.path.insert(0, os.path.join(tree, "mishmeret"))
spec = importlib.util.spec_from_file_location("rg", os.path.join(tree, "mishmeret", "role_guard.py"))
rg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rg)
cwd = tempfile.mkdtemp()
open(os.path.join(cwd, "old.md"), "w").close()
takes_cwd = len(inspect.signature(rg.heredoc_write_refusal).parameters) > 1     # patch2's took the command alone
judge = (lambda c: rg.heredoc_write_refusal(c, cwd)) if takes_cwd else rg.heredoc_write_refusal
B = "\nline one\nline two\nEOF"
REFUSE = ["cat > f.md <<'EOF'" + B, "cat >> f.md <<EOF" + B, "cat <<EOF > f.md" + B, "cat <<'EOF' >> f.md" + B,
          "tee f.md <<EOF" + B, "tee -a f.md <<EOF" + B, "/bin/cat > f <<EOF" + B, "X=1 cat > f <<-EOF" + B,
          "S=/x; cat > \"$S/msg.txt\" <<'EOF'" + B, "cd /x && cat > a.py <<'PY'\nprint(1)\nPY",
          "mkdir -p d && cat > d/f <<EOF" + B, "cat >f <<EOF" + B, "cat <<< \"x\" > f", "cat <<<x >> f",
          "tee f <<< \"x\"", "nohup cat > f <<EOF" + B, "timeout 60 cat > f <<EOF" + B, "cat > old.md <<EOF" + B,
          "echo a; cat > f <<EOF" + B + "\necho b"]
PASS = ["cat <<EOF" + B, "cat <<EOF | python3" + B, "python3 - <<EOF" + B, "cat > /dev/null <<EOF" + B,
        "cat file > out", "git commit -F - <<EOF" + B, "cat <<EOF 2>/dev/null" + B,
        "cat 2>&1 <<EOF" + B, "tee <<EOF" + B, "echo x > f.md", "concat > f <<EOF" + B,
        "python3 - <<EOF > out.txt" + B, "board.py send --text-file f <<EOF" + B, "cat <<< x",
        "echo 'cat > f <<EOF'", "bash agents-morning.sh", "cat <<EOF >&2" + B, "python3 - <<'EOF'\nopen('f','w')\nEOF",
        "cat > f.md", "printf '%s' x > f.md"]
bad = 0
for want, forms in (("REFUSE", REFUSE), ("PASS", PASS)):
    for c in forms:
        why = judge(c)
        got = "REFUSE" if why else "PASS"
        bad += got != want
        said = ("Edit" if "Edit tool" in why else "Write") if why and takes_cwd else ""
        print(("ok  " if got == want else "BAD ") + got.ljust(7) + said.ljust(6) + repr(c.split("\n")[0]))
print("wrong:", bad)
