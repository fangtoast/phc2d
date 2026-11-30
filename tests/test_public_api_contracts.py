"""Contract tests for the documented stable Python API surface.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import inspect
import os
from pathlib import Path
import subprocess
import sys

import pytest

from phc2d import data, experiments, forward, models, replay


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
STABLE_EXPORTS = {
    data: (
        "DataRepresentationSpec",
        "TargetSpec",
        "ForwardDatasetBundle",
        "load_forward_dataset",
        "infer_dataset_schema",
    ),
    models: ("ModelSpec", "list_model_specs", "build_model"),
    forward: (
        "ForwardRunConfig",
        "load_forward_run_config",
        "run_forward_train",
        "run_forward_eval",
    ),
    experiments: ("ExperimentSpec",),
    replay: ("run_replay_mpb",),
}
REQUIRED_PARAMETERS = {
    data.DataRepresentationSpec: ("input_repr", "output_target"),
    data.TargetSpec: ("output_target",),
    data.ForwardDatasetBundle: ("rho", "Wh", "idx_train", "idx_val", "idx_test"),
    data.load_forward_dataset: ("path",),
    data.infer_dataset_schema: ("path",),
    models.ModelSpec: ("name", "family", "input_repr", "output_target"),
    models.list_model_specs: (),
    models.build_model: ("name", "kwargs"),
    forward.ForwardRunConfig: (
        "source_path",
        "raw",
        "experiment_id",
        "dataset_path",
        "representation",
        "model_name",
    ),
    forward.load_forward_run_config: ("path",),
    forward.run_forward_train: ("config_path",),
    forward.run_forward_eval: ("config_path",),
    experiments.ExperimentSpec: ("experiment_id", "family", "stage"),
    replay.run_replay_mpb: ("config_path", "solver_fn"),
}


def test_generated_reference_covers_stable_exports() -> None:
    import re

    pages = (
        REPOSITORY_ROOT / "docs/参考/API.md",
        REPOSITORY_ROOT / "docs/参考/TargetSpec.md",
    )
    directives = []
    for page in pages:
        directives.extend(re.findall(r"^::: (phc2d\.[\w.]+)$", page.read_text(encoding="utf-8"), re.MULTILINE))
    expected = {f"{module.__name__}.{name}" for module, names in STABLE_EXPORTS.items() for name in names}
    assert len(directives) == len(set(directives))
    assert set(directives) == expected


@pytest.mark.parametrize(
    ("module", "name"),
    [(module, name) for module, names in STABLE_EXPORTS.items() for name in names],
)
def test_documented_stable_exports_exist(module: object, name: str) -> None:
    assert name in module.__all__
    assert getattr(module, name) is not None


@pytest.mark.parametrize("api", REQUIRED_PARAMETERS)
def test_stable_api_required_parameters_are_preserved(api: object) -> None:
    parameters = inspect.signature(api).parameters
    for name in REQUIRED_PARAMETERS[api]:
        assert name in parameters
        if name != "kwargs":
            assert parameters[name].kind is not inspect.Parameter.VAR_KEYWORD


def test_cli_help_does_not_import_scientific_stacks() -> None:
    code = """
import sys
from phc2d.cli import main

for args in (['--help'], ['plot', '--help'], ['plot', 'bands', '--help']):
    try:
        main(args)
    except SystemExit as exc:
        assert exc.code == 0, args
    else:
        raise AssertionError(args)

for name in ('numpy', 'scipy', 'matplotlib', 'torch', 'h5py', 'mpb', 'meep'):
    assert name not in sys.modules, name
"""
    env = os.environ.copy()
    env["PYTHONPATH"] = str(REPOSITORY_ROOT / "src")
    subprocess.run([sys.executable, "-c", code], cwd=REPOSITORY_ROOT, env=env, check=True)
