"""Evaluate one frozen EXP-FWD-031 checkpoint on a frozen test dataset.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from phc2d.forward.evaluation.held_out import (
    evaluate as evaluate_held_out,
)
from phc2d.forward.evaluation.held_out import (
    evaluation_role as evaluation_role,
)
from phc2d.forward.evaluation.held_out import (
    inspect_test_target as inspect_test_target,
)
from phc2d.forward.evaluation.held_out import (
    ready_checkpoint as ready_checkpoint,
)
from phc2d.forward.evaluation.held_out import (
    restore_split_order as restore_split_order,
)
from phc2d.forward.evaluation.held_out import (
    test_indices as test_indices,
)


def evaluate(
    run: Path,
    completed: Path,
    dataset: Path,
    dataset_sha256: str,
    grid_field: str,
    output: Path,
    *,
    external: bool = False,
    save_predictions: bool = False,
    expected_experiment: str = "EXP-FWD-031",
) -> dict:
    """Evaluate a checkpoint covered by the frozen comparison protocol."""
    if expected_experiment not in {"EXP-FWD-031", "EXP-FWD-032", "EXP-FWD-033"}:
        raise ValueError("unexpected source experiment")
    return evaluate_held_out(
        run,
        completed,
        dataset,
        dataset_sha256,
        grid_field,
        output,
        external=external,
        save_predictions=save_predictions,
        expected_experiment=expected_experiment,
    )


def main() -> None:
    parser = argparse.ArgumentParser(__doc__)
    for name in ("run", "completed", "dataset", "output"):
        parser.add_argument(f"--{name}", required=True, type=Path)
    parser.add_argument("--dataset-sha256", required=True)
    parser.add_argument("--grid-field", required=True)
    parser.add_argument("--external", action="store_true")
    parser.add_argument(
        "--save-predictions",
        action="store_true",
        help="Export de-normalized arrays in frozen sample order",
    )
    parser.add_argument(
        "--experiment-id",
        choices=["EXP-FWD-031", "EXP-FWD-032", "EXP-FWD-033"],
        default="EXP-FWD-031",
    )
    args = parser.parse_args()
    evaluate(
        args.run,
        args.completed,
        args.dataset,
        args.dataset_sha256,
        args.grid_field,
        args.output,
        external=args.external,
        save_predictions=args.save_predictions,
        expected_experiment=args.experiment_id,
    )


if __name__ == "__main__":
    main()
