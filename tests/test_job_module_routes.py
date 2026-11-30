"""Check module paths embedded in Slurm worker scripts without submitting jobs."""

import ast
import hashlib
import os
from pathlib import Path
import re
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1]


def test_worker_modules_have_an_executable_entry():
    targets = set()
    for script in (ROOT / "jobs").glob("*.sh"):
        shell = script.read_text(encoding="utf-8")
        targets.update(re.findall(r"-m\s+(phc2d(?:\.\w+)+)", shell))
        targets.update(re.findall(r"(?:module|evaluator)=(phc2d(?:\.\w+)+)", shell))
    # The submitted override is an input file copied into the per-job checkout.
    targets.discard("phc2d.forward._submitted_evaluator")
    for target in sorted(targets):
        source = ROOT.joinpath("src", *target.split("."))
        entry = source / "__main__.py" if source.is_dir() else source.with_suffix(".py")
        assert entry.is_file(), target
        if entry.name != "__main__.py":
            tree = ast.parse(entry.read_text(encoding="utf-8-sig"))
            assert any(isinstance(node, ast.If) and "__main__" in ast.unparse(node.test)
                       for node in tree.body), target


@pytest.mark.parametrize(("worker", "branches"), [
    ("paracloud_single_domain_branch.sh", {
        "admission|train": "branch_ablation.campaign", "validation|test": "branch_ablation.held_out"}),
    ("paracloud_equal_mixed_branch.sh", {
        "admission|train": "branch_ablation.mixed_sources", "validation|test": "branch_ablation.held_out"}),
    ("paracloud_spectral_metrics.sh", {
        "existing": "checkpoint_comparison.spectral_metrics", "replay": "checkpoint_comparison.spectral_replay"}),
])
def test_dynamic_stage_dispatch(worker, branches):
    shell = (ROOT / "jobs" / worker).read_text(encoding="utf-8")
    for stage, owner in branches.items():
        case = shell.split(stage + ")", 1)[1].split(";;", 1)[0]
        assert "module=phc2d.workflows.forward." + owner in case


@pytest.mark.skipif(os.name != "posix", reason="Slurm workers use POSIX shell utilities")
def test_running_worker_checks_the_submitted_bytes(tmp_path):
    worker = tmp_path / "slurm_script"
    worker.write_bytes(b"#!/bin/bash\n")
    (tmp_path / "DEPLOYED_GIT_COMMIT").write_text("b" * 40)
    expected = hashlib.sha256(worker.read_bytes()).hexdigest()
    command = ["bash", ROOT / "jobs/worker_identity.sh", worker, tmp_path]
    env = {**os.environ, "PHC2D_SUBMITTED_WORKER_SHA256": expected}
    accepted = subprocess.run(command, env=env, capture_output=True, text=True)
    assert accepted.returncode == 0
    assert expected in accepted.stderr and "b" * 40 in accepted.stderr
    worker.write_bytes(b"#!/bin/bash\nexit 0\n")
    rejected = subprocess.run(command, env=env, capture_output=True, text=True)
    assert rejected.returncode == 2
