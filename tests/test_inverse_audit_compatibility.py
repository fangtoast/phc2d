"""Migration contracts for historical audit, demo and ranking entry points."""

from __future__ import annotations

import re
import subprocess
import sys

import pytest


def test_historical_imports_point_to_the_new_owners():
    from phc2d.inverse.audit_mpb import run_case as legacy_case
    from phc2d.inverse.audit_ranking import paired_candidate_ranking as legacy_rank
    from phc2d.inverse.audit_refine import read_checked_json as legacy_read
    from phc2d.artifacts.verified_json import read_checked_json
    from phc2d.replay.comparison import paired_candidate_ranking
    from phc2d.workflows.inverse.candidate_audit.sampled_case import run_case

    assert legacy_case is run_case
    assert legacy_rank is paired_candidate_ranking
    assert legacy_read is read_checked_json


@pytest.mark.parametrize(("legacy", "canonical"), [
    ("phc2d.inverse.audit_mpb", "phc2d.workflows.inverse.candidate_audit.sampled_case"),
    ("phc2d.inverse.audit_refine", "phc2d.workflows.inverse.candidate_audit.refined_case"),
    ("phc2d.inverse.audit_perturb_refine", "phc2d.workflows.inverse.candidate_audit.offset_case"),
    ("phc2d.inverse.demo_watchdog", "phc2d.hpc.process_timeout"),
])
def test_worker_compatibility(legacy, canonical):
    def options(module):
        help_text = subprocess.check_output([sys.executable, "-m", module, "--help"], text=True)
        flags = set(re.findall(r"--[a-z][a-z-]*", help_text))
        assert "--help" in flags
        return flags

    assert options(legacy) == options(canonical)
