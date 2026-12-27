"""A command that names many trees is judged in each, and a ref or a folder named in another case is the one it is
(notes/PLAN-TREES-AND-NAMES.md). Placeholder paths, but where a glob or git itself is asked: a scratch folder."""
import importlib.util
import os
import subprocess

import pytest

from conftest import PKG

M, S = "/work/book", "/tmp/s"           # the main tree; a folder of no repository


@pytest.fixture
def rg():
    spec = importlib.util.spec_from_file_location("role_guard", os.path.join(PKG, "role_guard.py"))
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    return guard


def judged(rg, command, main=M):
    """The refusal of a builder's command by git's rules, where `main` is the main tree."""
    return rg.refusal("ex-builder", command, "/work/book-builder", read=lambda p: None, guarded=lambda p: False,
                      project_tree=lambda p: False,
                      main_tree=lambda p: (os.path.normpath(p) + "/").startswith(main + "/")) or ""


def test_a_git_write_in_a_loop_is_judged_in_each_tree_it_lists(rg):
    for form in (f"for t in {S} {M}; do git -C $t reset --hard; done", f"for t in {M} {S}; do git -C \"$t\" checkout -- .; done",
                 f"for t in {S} '{M}'\ndo\n  git -C ${{t}} clean -fd\ndone", f"for t in {S} {M}; do cd $t; git reset --hard; done",
                 f"for t in {S} {M}; do cd \"$t\" && git reset --hard; done", f"for t in {S} {M}; do (cd $t && git reset --hard); done",
                 f"for t in {S} {M}; do pushd $t; git reset --hard; popd; done",
                 "for t in x book; do git -C /work/$t reset --hard; done",
                 "for t in x book; do D=/work/$t; git -C $D reset --hard; done",
                 "for t in x book; do D=/work/$t; cd $D && git reset --hard; done",
                 f"for t in {S} {M}; do git --git-dir=$t/.git reset --hard; done",
                 f"for t in {S} {M}; do git --git-dir={S}/.git --work-tree=$t checkout -- .; done",
                 f"for t in {S} {M}; do GIT_WORK_TREE=$t git checkout -- .; done",
                 f"for t in $(cat f) {M}; do git -C $t reset --hard; done", f"for t in {M} `cat f g`; do git -C $t reset --hard; done",
                 f"A={S}; Z={M}; for t in $A $Z; do git -C $t reset --hard; done",
                 f"for a in x y; do for t in {S} {M}; do git -C $t reset --hard; done; done",
                 f"bash -c 'for t in {S} {M}; do git -C $t reset --hard; done'",
                 "for t in /work/{x,book}; do git -C $t reset --hard; done",
                 "git -C /work/{x,book} reset --hard", "cd /work/{x,book} && git reset --hard"):
        assert "main tree" in judged(rg, form), form
    for fine in (f"for t in {S} {S}2; do git -C $t reset --hard; done", f"for t in {S} {M}; do git -C $t status; done",
                 f"for t in {S} {M}; do echo $t; done; git -C {S} reset --hard", "git -C /work/{x,y} reset --hard",
                 "for t in $(ls); do git -C $t reset --hard; done", f"for t in {S} {M}; do git -C {S} add $t; done"):
        assert not judged(rg, fine), fine


def test_a_default_folder_is_read_with_a_loop_or_without(rg, monkeypatch):
    monkeypatch.delenv("BOOK", raising=False)
    for form in (f"git -C ${{BOOK:-{M}}} reset --hard", f"cd \"${{BOOK:-{M}}}\" && git reset --hard", f"git -C ${{BOOK-{M}}} reset --hard",
                 f"git --git-dir=${{BOOK:-{M}}}/.git --work-tree=${{BOOK:-{M}}} reset --hard", f"GIT_DIR=${{BOOK:-{M}}}/.git git reset --hard",
                 f"git -C ${{1:-{M}}} reset --hard", f"for t in {S} x; do git -C ${{BOOK:-{M}}} reset --hard; done",
                 f"for t in {S} {M}; do git -C ${{t:-{S}}} reset --hard; done", f"for t in {S} {M}; do git -C ${{t:?}} reset --hard; done",
                 f"for t in {S} {M}; do git -C ${{t-{S}}} reset --hard; done"):
        assert "main tree" in judged(rg, form), form
    for fine in (f"git -C ${{BOOK:-{S}}} reset --hard", f"for t in {S} {S}2; do git -C ${{t:-{M}}} reset --hard; done"):
        assert not judged(rg, fine), fine


def test_a_loop_reaches_the_command_that_a_wrapper_or_a_shell_runs(rg):
    for form in ("env -C $t git reset --hard", "uv run --directory $t git reset --hard", "sudo -D $t git reset --hard",
                 "bash -c \"git -C $t reset --hard\"", "bash -c \"cd $t && git reset --hard\"", "eval \"git -C $t reset --hard\"",
                 "cd $t; bash -c 'git reset --hard'", "D=$t; env -C $D git reset --hard"):
        assert "main tree" in judged(rg, f"for t in {S} {M}; do {form}; done"), form
        assert not judged(rg, f"for t in {S} {S}2; do {form}; done"), form


def test_a_glob_is_read_as_the_folders_it_names_now(rg, tmp_path):
    main = tmp_path / "book"
    for name in ("book", "other"):
        (tmp_path / name).mkdir()
    (tmp_path / "file").write_text("placeholder")
    for form in (f"git -C {tmp_path}/boo? reset --hard", f"cd {tmp_path}/b* && git reset --hard",
                 f"for t in {tmp_path}/*; do git -C $t reset --hard; done", f"for t in {tmp_path}/*/; do cd $t; git reset --hard; done"):
        assert "main tree" in judged(rg, form, str(main)), form
    for fine in (f"git -C {tmp_path}/o* reset --hard", f"for t in {tmp_path}/none*; do git -C $t reset --hard; done"):
        assert not judged(rg, fine, str(main)), fine
    assert rg._globbed(f"{tmp_path}/*") == rg._globbed(f"{tmp_path}/[!f]*") and len(rg._globbed(f"{tmp_path}/*")) == 2


def test_git_is_asked_of_each_folder_once(rg, tmp_path, monkeypatch):
    """A loop over 40 folders with three git writes in it stays inside the guard's time: one question for each folder."""
    asked, real = [], subprocess.run
    monkeypatch.setattr(rg.subprocess, "run", lambda args, **k: asked.append(args[2]) or real(args, **k))
    trees = [str(tmp_path / f"t{i}") for i in range(40)]
    assert rg.refusal("ex-builder", f"for t in {' '.join(trees)}; do git -C $t add x; git -C $t reset --hard; git -C $t clean -f; "
                                    "done", str(tmp_path)) is None
    assert sorted(a for a in asked if a in trees) == sorted(trees)
    asked.clear()                               # and again in the next judgment: a tree may be made between the two
    assert rg.check({"tool_name": "Bash", "tool_input": {"command": f"git -C {trees[0]} status"}, "cwd": str(tmp_path)}, []) == 0
    assert asked.count(trees[0]) == 1


def test_a_ref_named_in_another_case_is_the_ref_it_moves(rg, monkeypatch):
    rg.REFS = {"refs/tags/known-good": "ex-operator", "refs/tags/v*": "ex-operator"}
    rg.MAIN_REF = "refs/heads/main"
    monkeypatch.setattr(rg, "_refs_there", lambda where: ["refs/heads/main", "refs/tags/v1", "refs/tags/Verified-x"])
    monkeypatch.setattr(rg, "worktree_owner", lambda path: "ex-verifier")
    listing = [("/work/book", "refs/heads/trunk"), ("/work/book-verifier", "refs/heads/verifier-\u00e9"), ("/work/loose", None)]
    for ref, want in (("refs/heads/MAIN", ("ex-operator", "main")), ("refs/HEADS/main", ("ex-operator", "main")),
                      ("refs/heads/Trunk", ("ex-operator", "main")), ("refs/tags/Known-Good", ("ex-operator", "refs")),
                      ("refs/tags/V1", ("ex-operator", "refs")), ("refs/tags/v2", ("ex-operator", "refs")),
                      ("refs/REPLACE/0a1b", ("ex-operator", "replace")),
                      ("refs/heads/Verifier-e\u0301", ("ex-verifier", "worktree")),
                      # a glob is not folded: these are a role's own, the first there already, the others new
                      ("refs/tags/Verified-x", None), ("refs/tags/Verified-y", None), ("refs/tags/V2", None),
                      ("refs/heads/mainline", None)):
        assert rg._owner(ref, listing) == want, ref
    assert [o[:2] for o in rg._owners("REFS/heads/main", None, listing)] == [("REFS/heads/main", "ex-operator")]
    assert rg._written("symbolic-ref", ["REFS/heads/main", "refs/heads/x"], False) == ([("REFS/heads/main", None)], None)


def test_a_tree_or_a_pin_named_in_another_case_is_that_folder(rg, tmp_path, monkeypatch):
    """By the file: where the volume tells the two apart they are two folders. `_identity` stands in for this Mac's."""
    top = os.path.realpath(tmp_path)
    tree, pins, pin = f"{top}/book-verifier", f"{top}/mm/.pins", f"{top}/mm/.pins/0a1b2c3"
    rg.WORKTREES, rg.TREES = {tree: "ex-verifier"}, (f"{top}/mm",)
    monkeypatch.setattr(rg, "_identity", lambda p: p.casefold())
    monkeypatch.setattr(rg, "_running_pin", lambda: (pins, pin))
    assert rg.worktree_owner(f"{top}/Book-Verifier/notes") == "ex-verifier" and not rg.worktree_owner(f"{top}/Book-Verifier2")
    assert rg.pin_of(f"{top}/MM/.PINS/0a1b2c3/x.py") == pin and rg.pin_of(f"{top}/MM/.PINS") is None
    for role in ("ex-builder", "ex-operator"):
        for command in (f"rm -rf {top}/mm/.PINS", f"rm -rf {top}/MM", f"rm -rf {top}/mm/.Pins/0a1b2c3", f"echo x > {top}/mm/.PINS/0a1b2c3/x.py"):
            assert "[pin]" in (rg.pin_command_refusal(command, top, role=role) or ""), (role, command)
    # from another folder: a path alone (`..`), then a worktree's last part alone, as git takes both
    for name in ("../Book-Verifier", "Book-Verifier"):
        why = rg.refusal("ex-builder", f"git worktree remove {name}", f"{top}/mm", read=lambda p: None, guarded=lambda p: True,
                         main_tree=lambda p: False, project_tree=lambda p: False)
        assert "[others-worktree]" in (why or ""), name
    monkeypatch.setattr(rg, "_identity", lambda p: p)            # a volume that tells them apart
    assert rg.worktree_owner(f"{top}/Book-Verifier") is None and rg.pin_of(f"{top}/mm/.PINS/0a1b2c3/x.py") is None
