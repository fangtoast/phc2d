"""Record a submitted scale-evaluation job."""

from __future__ import annotations

from pathlib import Path

from phc2d.artifacts.evidence_paths import resolve_evidence_path as _resolve
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.evidence import (
    _read_json,
    _write_json,
)


def record_submission(
    *, campaign_dir: str | Path, shard_job_id: str, finalizer_job_id: str, repository_root: str | Path = "."
) -> None:
    campaign = _resolve(Path(repository_root).resolve(), campaign_dir)
    status = _read_json(campaign / "campaign_status.json")
    if status.get("status") != "evaluation_plan_ready":
        raise RuntimeError(f"campaign is not ready for first submission: {status.get('status')}")
    status.update(
        {
            "status": "evaluation_submitted",
            "shard_job_id": str(shard_job_id),
            "finalizer_job_id": str(finalizer_job_id),
            "next_gate": "evaluation_shards_and_finalizer_terminal",
        }
    )
    _write_json(campaign / "campaign_status.json", status)
