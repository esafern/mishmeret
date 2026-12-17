"""heredoc_write_refusal on each form: REFUSE or PASS expected, the guard in TREE.
    python3 forms.py TREE CONFIG"""
import importlib.util
import os
import sys

tree, cfg = sys.argv[1:3]
os.environ["MISHMERET_CONFIG"] = cfg
sys.path.insert(0, os.path.join(tree, "mishmeret"))
spec = importlib.util.spec_from_file_location("rg", os.path.join(tree, "mishmeret", "role_guard.py"))
rg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rg)
B = "\nline one\nline two\nEOF"
REFUSE = ["cat > f.md <<'EOF'" + B, "cat >> f.md <<EOF" + B, "cat <<EOF > f.md" + B, "cat <<'EOF' >> f.md" + B,
          "tee f.md <<EOF" + B, "tee -a f.md <<EOF" + B, "/bin/cat > f <<EOF" + B, "X=1 cat > f <<-EOF" + B,
          "S=/x; cat > \"$S/msg.txt\" <<'EOF'" + B, "cd /x && cat > a.py <<'PY'\nprint(1)\nPY",
          "mkdir -p d && cat > d/f <<EOF" + B, "cat >f <<EOF" + B]
PASS = ["cat <<EOF" + B, "cat <<EOF | python3" + B, "python3 - <<EOF" + B, "cat > /dev/null <<EOF" + B,
        "cat file > out", "cat <<< \"x\" > f", "git commit -F - <<EOF" + B, "cat <<EOF 2>/dev/null" + B,
        "cat 2>&1 <<EOF" + B, "tee <<EOF" + B, "echo x > f.md", "concat > f <<EOF" + B,
        "python3 - <<EOF > out.txt" + B, "board.py send --text-file f <<EOF" + B]
bad = 0
for want, forms in (("REFUSE", REFUSE), ("PASS", PASS)):
    for c in forms:
        got = "REFUSE" if rg.heredoc_write_refusal(c) else "PASS"
        bad += got != want
        print(("ok  " if got == want else "BAD ") + got.ljust(7) + repr(c.split("\n")[0]))
print("wrong:", bad)
