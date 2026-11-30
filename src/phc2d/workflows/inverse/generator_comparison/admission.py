"""Check inputs and reserve output paths for generator comparisons."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any, Mapping

import yaml

from phc2d.inverse.config import config_mapping
from phc2d.runs import ensure_figures_dir, make_run_dir
from phc2d.solvers.mpb import MpbBandSolverConfig
from phc2d.workflows.inverse.generator_comparison.artifacts import to_jsonable, write_csv
from phc2d.workflows.inverse.generator_comparison.inputs import (
    EVIDENCE_STATUS,
    SURROGATE_OBJECTIVE_EVIDENCE_STATUS,
    protocol_config,
)

BRIDGE_EVIDENCE_STATUS = "single_seed_adjustment_pilot"


BRIDGE_TEST625_EVIDENCE_STATUS = "single_seed_adjustment_test625_replay"


SURROGATE_SCREEN_EVIDENCE_STATUS = "config_ready_surrogate_screen"


ALLOWED_EVIDENCE_STATUSES = (
    EVIDENCE_STATUS,
    BRIDGE_EVIDENCE_STATUS,
    BRIDGE_TEST625_EVIDENCE_STATUS,
)


SURROGATE_ABLATION_EVIDENCE_STATUSES = (
    SURROGATE_SCREEN_EVIDENCE_STATUS,
    SURROGATE_OBJECTIVE_EVIDENCE_STATUS,
)


def _output_cfg(cfg: Mapping[str, Any]) -> dict[str, Any]:
    return config_mapping(cfg.get("output"), name="output")


def _solver_payload(value: MpbBandSolverConfig) -> dict[str, Any]:
    payload = {key: item for key, item in asdict(value).items() if item is not None}
    if payload.get("grid_shape") is not None:
        payload["grid_shape"] = list(payload["grid_shape"])
    if payload.get("field_band_indices_one_based") is not None:
        payload["field_band_indices_one_based"] = list(payload["field_band_indices_one_based"])
    return payload


def _resolve_run_dir(cfg: Mapping[str, Any], run_dir: str | Path | None) -> Path:
    if run_dir is not None:
        target = Path(run_dir)
        target.mkdir(parents=True, exist_ok=True)
        return target
    output = _output_cfg(cfg)
    explicit = output.get("run_dir")
    if explicit:
        target = Path(str(explicit))
        target.mkdir(parents=True, exist_ok=True)
        return target
    return make_run_dir(
        str(protocol_config(cfg).get("id", "a2_inverse_single_seed_v1")),
        runs_dir=Path(str(output.get("runs_dir", "runs"))),
    )


def _write_standard_scaffold(run_dir: Path, cfg: Mapping[str, Any], *, stage: str) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    ensure_figures_dir(run_dir)
    (run_dir / "config.resolved.yaml").write_text(
        yaml.safe_dump(to_jsonable(cfg), sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    if not (run_dir / "history.csv").exists():
        write_csv(run_dir / "history.csv", [{"stage": stage, "status": "started"}])


def _git_revision() -> str:
    try:
        import subprocess

        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()
    except Exception:
        return "unknown"
