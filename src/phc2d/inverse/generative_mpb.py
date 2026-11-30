"""Compatibility imports for :mod:`phc2d.replay.generated_masks`."""

from phc2d.replay.generated_masks import (
    _dataset_hash as _dataset_hash,
    _freeze_identity as _freeze_identity,
    coarse_masks as coarse_masks,
    extend_refinement as extend_refinement,
    gap_record as gap_record,
    label_dataset as label_dataset,
    main as main,
    refine_mask as refine_mask,
    select_for_refinement as select_for_refinement,
    select_reference as select_reference,
    solve_mask_stage as solve_mask_stage,
    solver_config as solver_config,
)


if __name__ == "__main__":
    main()
