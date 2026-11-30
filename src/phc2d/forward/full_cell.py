"""Compatibility exports for :mod:`phc2d.forward.training.full_cell`."""

from phc2d.forward.datasets import (
    FullCellH5Dataset as _FullCellH5Dataset,
    select_full_cell_train_indices as _nested_train_indices,
    read_full_cell_contract as _read_contract,
    split_index_hash as _sha256_array,
)
from phc2d.forward.training.epochs import (
    terminal_convergence_record as _convergence_record,
    epoch_100_continue_decision as _epoch_100_continue_decision,
)
from phc2d.forward.inference import (
    evaluate_full_cell_model as _evaluate,
    forward_full_cell_model as _forward_model,
    full_cell_lane_index as _lane_index,
)
from phc2d.forward.training.history import (
    git_commit as _git_commit,
    plot_history as _plot_history,
    write_history as _write_history,
)
from phc2d.data.full_cell_mixed import file_sha256 as _sha256_checkpoint
from phc2d.forward.training.contracts import (
    resolve_full_cell_training_config as _validate_and_resolve,
)
from phc2d.forward.training.full_cell import (
    main as main,
    run_full_cell_forward as run_full_cell_forward,
)

__all__ = [
    "_epoch_100_continue_decision",
    "_nested_train_indices",
    "run_full_cell_forward",
]


if __name__ == "__main__":
    main()
