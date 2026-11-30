"""Evaluate frozen 50k Full-Wh upgrade checkpoints and promotion gates.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
from typing import Sequence

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.forward.evaluation.coordinate_r2 import (
    coordinate_r2_statistics as coordinate_r2_statistics,
    summarize_coordinate_r2 as summarize_coordinate_r2,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.evidence import (
    _sha256_array as _sha256_array,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.inventory import (
    _last_history_epoch as _last_history_epoch,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.planning import (
    build_evaluation_cells as build_evaluation_cells,
    plan_evaluation_campaign,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.promotion import (
    finalize_evaluation_campaign,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.protocol import (
    EXPECTED_BASELINE_SOURCES as EXPECTED_BASELINE_SOURCES,
    EXPECTED_EXECUTABLE_CELLS as EXPECTED_EXECUTABLE_CELLS,
    EXPECTED_NOT_APPLICABLE_CELLS as EXPECTED_NOT_APPLICABLE_CELLS,
    EXPECTED_R2_CHECKPOINTS as EXPECTED_R2_CHECKPOINTS,
    EXPECTED_R2_NATIVE_CELLS as EXPECTED_R2_NATIVE_CELLS,
    EXPECTED_UPGRADE_SOURCES as EXPECTED_UPGRADE_SOURCES,
    LANE_TO_REPRESENTATION as LANE_TO_REPRESENTATION,
    R2_SUPPLEMENT_SEED,
    REPRESENTATION_TO_LANE as REPRESENTATION_TO_LANE,
    RESOLUTION_MODELS as RESOLUTION_MODELS,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.r2_supplement import (
    _evaluate_cell_r2 as _evaluate_cell_r2,
    finalize_r2_supplement,
    plan_r2_supplement,
    run_r2_supplement,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.report import (
    render_final_markdown_report,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.thresholds import (
    finalize_threshold_diagnostic,
    plan_threshold_diagnostic,
    run_threshold_shard,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.worker import run_evaluation_shard
from phc2d.workflows.forward.model_upgrades.held_out import DIRECT_BASELINES as DIRECT_BASELINES


# Historical R² jobs and their compatibility import use the frozen file digest.
_sha256 = file_sha256


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    plan = subparsers.add_parser("plan")
    plan.add_argument("--training-campaign", required=True)
    plan.add_argument("--baseline-inventory", required=True)
    plan.add_argument("--output-dir", required=True)
    plan.add_argument("--repository-root", default=".")
    plan.add_argument("--shard-count", type=int, default=8)
    plan.add_argument("--bootstrap-replicates", type=int, default=10_000)
    shard = subparsers.add_parser("run-shard")
    shard.add_argument("--campaign-dir", required=True)
    shard.add_argument("--shard-id", type=int, required=True)
    shard.add_argument("--repository-root", default=".")
    finalize = subparsers.add_parser("finalize")
    finalize.add_argument("--campaign-dir", required=True)
    finalize.add_argument("--repository-root", default=".")
    threshold_plan = subparsers.add_parser("plan-threshold")
    threshold_plan.add_argument("--campaign-dir", required=True)
    threshold_plan.add_argument("--repository-root", default=".")
    threshold_shard = subparsers.add_parser("run-threshold-shard")
    threshold_shard.add_argument("--threshold-dir", required=True)
    threshold_shard.add_argument("--shard-id", type=int, required=True)
    threshold_shard.add_argument("--repository-root", default=".")
    threshold_finalize = subparsers.add_parser("finalize-threshold")
    threshold_finalize.add_argument("--threshold-dir", required=True)
    threshold_finalize.add_argument("--repository-root", default=".")
    render = subparsers.add_parser("render-report")
    render.add_argument("--campaign-dir", required=True)
    render.add_argument("--threshold-dir")
    render.add_argument("--repository-root", default=".")
    r2_plan = subparsers.add_parser("plan-r2")
    r2_plan.add_argument("--parent-campaign", required=True)
    r2_plan.add_argument("--output-dir", required=True)
    r2_plan.add_argument("--repository-root", default=".")
    r2_plan.add_argument("--seed", type=int, default=R2_SUPPLEMENT_SEED)
    r2_run = subparsers.add_parser("run-r2")
    r2_run.add_argument("--campaign-dir", required=True)
    r2_run.add_argument("--repository-root", default=".")
    r2_finalize = subparsers.add_parser("finalize-r2")
    r2_finalize.add_argument("--campaign-dir", required=True)
    r2_finalize.add_argument("--repository-root", default=".")
    args = parser.parse_args(argv)
    if args.command == "plan":
        print(
            plan_evaluation_campaign(
                args.training_campaign,
                baseline_inventory=args.baseline_inventory,
                output_dir=args.output_dir,
                repository_root=args.repository_root,
                shard_count=args.shard_count,
                bootstrap_replicates=args.bootstrap_replicates,
            )
        )
    elif args.command == "run-shard":
        print(
            run_evaluation_shard(
                args.campaign_dir,
                shard_id=args.shard_id,
                repository_root=args.repository_root,
            )
        )
    elif args.command == "finalize":
        print(finalize_evaluation_campaign(args.campaign_dir, repository_root=args.repository_root))
    elif args.command == "plan-threshold":
        print(plan_threshold_diagnostic(args.campaign_dir, repository_root=args.repository_root))
    elif args.command == "run-threshold-shard":
        print(
            run_threshold_shard(
                args.threshold_dir,
                shard_id=args.shard_id,
                repository_root=args.repository_root,
            )
        )
    elif args.command == "finalize-threshold":
        print(finalize_threshold_diagnostic(args.threshold_dir, repository_root=args.repository_root))
    elif args.command == "render-report":
        print(
            render_final_markdown_report(
                args.campaign_dir,
                threshold_dir=args.threshold_dir,
                repository_root=args.repository_root,
            )
        )
    elif args.command == "plan-r2":
        print(
            plan_r2_supplement(
                args.parent_campaign,
                output_dir=args.output_dir,
                repository_root=args.repository_root,
                seed=args.seed,
            )
        )
    elif args.command == "run-r2":
        print(run_r2_supplement(args.campaign_dir, repository_root=args.repository_root))
    else:
        print(finalize_r2_supplement(args.campaign_dir, repository_root=args.repository_root))


__all__ = [
    "build_evaluation_cells",
    "finalize_evaluation_campaign",
    "finalize_r2_supplement",
    "finalize_threshold_diagnostic",
    "coordinate_r2_statistics",
    "plan_threshold_diagnostic",
    "plan_evaluation_campaign",
    "plan_r2_supplement",
    "run_evaluation_shard",
    "run_r2_supplement",
    "run_threshold_shard",
    "summarize_coordinate_r2",
]


if __name__ == "__main__":
    main()
