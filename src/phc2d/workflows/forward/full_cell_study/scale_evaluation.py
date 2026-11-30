"""Run the frozen post-training evaluation campaign for the 50k full-cell study.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from phc2d.workflows.forward.full_cell_study.frozen_evaluation.aggregation import (
    finalize_evaluation_campaign,
)
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.evidence import _read_json
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.inventory import (
    _is_validation_checkpoint_result as _is_validation_checkpoint_result,
)
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.planning import (
    build_evaluation_cells as build_evaluation_cells,
    plan_evaluation_campaign,
)
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.protocol import (
    COMPATIBLE_RESOLUTION_MODELS as COMPATIBLE_RESOLUTION_MODELS,
    EXPECTED_CURRENT_40K as EXPECTED_CURRENT_40K,
    EXPECTED_EXECUTABLE_CELLS as EXPECTED_EXECUTABLE_CELLS,
    EXPECTED_LEGACY_ABLATION as EXPECTED_LEGACY_ABLATION,
    EXPECTED_LEGACY_MAIN as EXPECTED_LEGACY_MAIN,
    EXPECTED_NOT_APPLICABLE_CELLS as EXPECTED_NOT_APPLICABLE_CELLS,
    EXPECTED_TOTAL_CELLS as EXPECTED_TOTAL_CELLS,
)
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.submission import record_submission
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.worker import run_evaluation_shard


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    plan = subparsers.add_parser("plan")
    plan.add_argument("--campaign-dir", type=Path, required=True)
    plan.add_argument("--legacy-main-manifest", type=Path, required=True)
    plan.add_argument("--legacy-ablation-manifest", type=Path, required=True)
    plan.add_argument("--training-campaign-status", type=Path, required=True)
    plan.add_argument("--binary-dataset", type=Path, required=True)
    plan.add_argument("--graded-dataset", type=Path, required=True)
    plan.add_argument("--shard-count", type=int, default=8)
    plan.add_argument("--bootstrap-replicates", type=int, default=500)
    run = subparsers.add_parser("run-shard")
    run.add_argument("--campaign-dir", type=Path, required=True)
    run.add_argument("--shard-id", type=int, required=True)
    run.add_argument("--device", default="cuda:0")
    finalize = subparsers.add_parser("finalize")
    finalize.add_argument("--campaign-dir", type=Path, required=True)
    submission = subparsers.add_parser("record-submission")
    submission.add_argument("--campaign-dir", type=Path, required=True)
    submission.add_argument("--shard-job-id", required=True)
    submission.add_argument("--finalizer-job-id", required=True)
    status = subparsers.add_parser("status")
    status.add_argument("--campaign-dir", type=Path, required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    args = _build_parser().parse_args(argv)
    if args.command == "plan":
        print(
            plan_evaluation_campaign(
                campaign_dir=args.campaign_dir,
                legacy_main_manifest=args.legacy_main_manifest,
                legacy_ablation_manifest=args.legacy_ablation_manifest,
                training_campaign_status=args.training_campaign_status,
                binary_dataset=args.binary_dataset,
                graded_dataset=args.graded_dataset,
                shard_count=args.shard_count,
                bootstrap_replicates=args.bootstrap_replicates,
            )
        )
    elif args.command == "run-shard":
        print(run_evaluation_shard(campaign_dir=args.campaign_dir, shard_id=args.shard_id, device=args.device))
    elif args.command == "finalize":
        print(finalize_evaluation_campaign(campaign_dir=args.campaign_dir))
    elif args.command == "record-submission":
        record_submission(
            campaign_dir=args.campaign_dir,
            shard_job_id=args.shard_job_id,
            finalizer_job_id=args.finalizer_job_id,
        )
    elif args.command == "status":
        print(json.dumps(_read_json(args.campaign_dir / "campaign_status.json"), indent=2, ensure_ascii=False))


__all__ = [
    "build_evaluation_cells",
    "finalize_evaluation_campaign",
    "plan_evaluation_campaign",
    "record_submission",
    "run_evaluation_shard",
]


if __name__ == "__main__":
    main()
