"""The shared core Mishmeret ships (mishmeret/briefs/; notes/design/brief-core-plan-2026-12-18.md, design item 1, step
2): a section for every kind, and the core with each kind's section handed back whole after a compaction, within
Claude Code's cap - read through board_hook's own path, start_reading_report.core_back, from the shipped files."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "mishmeret"))
import config  # noqa: E402
import start_reading_report as srr  # noqa: E402

CORE_DIR = os.path.join(ROOT, "mishmeret", "briefs")


def test_the_pin_ships_a_core_and_a_section_for_every_kind():
    assert sorted(os.listdir(CORE_DIR)) == sorted(["core.md"] + [f"{k}.md" for k in config.KINDS])


# each kind alone, and a role of two kinds - Norm's operator is its land.verifier too (the plan's question B (i))
@pytest.mark.parametrize("kinds", [[k] for k in config.KINDS] + [["operator", "verifier"]])
def test_the_core_and_each_kind_come_back_whole_within_the_cap(monkeypatch, kinds):
    monkeypatch.setattr(config, "kinds", lambda role, cfg=None: kinds)
    out = srr.core_back("a-role", "claude", CORE_DIR)
    assert len(out) <= srr.BRIEF_CAPS["claude"], len(out)
    for name in ["core.md"] + [f"{k}.md" for k in kinds]:
        text = open(os.path.join(CORE_DIR, name), encoding="utf-8").read()
        assert text in out, name
