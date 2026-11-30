"""Compatibility imports for the staged generator-comparison workflow."""

# ruff: noqa: F401 -- historically imported compatibility names.
from phc2d.workflows.inverse.generator_comparison.aggregate import (
    run_a2_aggregate as run_a2_aggregate,
)
from phc2d.workflows.inverse.generator_comparison.bridge_test_summary import (
    _run_a2_objective_bridge_test625_aggregate as _run_a2_objective_bridge_test625_aggregate,
)
from phc2d.workflows.inverse.generator_comparison.checkpoint_selection import (
    _postrepair_gate_failures as _postrepair_gate_failures,
    _select_postrepair_checkpoint as _select_postrepair_checkpoint,
    run_a2_postrepair_select as run_a2_postrepair_select,
)
from phc2d.workflows.inverse.generator_comparison.derive_configs import (
    run_a2_surrogate_derive_formal as run_a2_surrogate_derive_formal,
    run_a2_surrogate_derive_objective as run_a2_surrogate_derive_objective,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    EVIDENCE_STATUS as EVIDENCE_STATUS,
    METHODS as METHODS,
    SURROGATE_ABLATION_MODELS as SURROGATE_ABLATION_MODELS,
    is_objective_bridge_test625 as _is_objective_bridge_test625,
    postrepair_variants as _postrepair_variants,
    surrogate_variants as _surrogate_variants,
    target_indices as _target_indices,
)
from phc2d.workflows.inverse.generator_comparison.pilot_summary import (
    run_a2_pilot_aggregate as run_a2_pilot_aggregate,
)
from phc2d.workflows.inverse.generator_comparison.postrepair_preflight import (
    run_a2_postrepair_preflight as run_a2_postrepair_preflight,
)
from phc2d.workflows.inverse.generator_comparison.postrepair_promotion import (
    run_a2_postrepair_promote as run_a2_postrepair_promote,
)
from phc2d.workflows.inverse.generator_comparison.postrepair_replay import (
    run_a2_postrepair_pilot_replay as run_a2_postrepair_pilot_replay,
    run_a2_postrepair_smoke_replay as run_a2_postrepair_smoke_replay,
)
from phc2d.workflows.inverse.generator_comparison.postrepair_screen import (
    run_a2_postrepair_screen as run_a2_postrepair_screen,
)
from phc2d.workflows.inverse.generator_comparison.preflight import (
    run_a2_preflight as run_a2_preflight,
)
from phc2d.inverse.selection import a2_candidate_band_mre as _bands_mre, select_separated_binary_candidates as _binary_unique_separated, continuous_candidate_diagnostics as _continuous_candidate_diagnostics
from phc2d.workflows.inverse.generator_comparison.inputs import require_checkpoint_allowed as _require_checkpoint_allowed
from phc2d.workflows.inverse.generator_comparison.protocol import POSTREPAIR_EVIDENCE_STATUS as POSTREPAIR_EVIDENCE_STATUS, SolverFn as SolverFn, TRAINABLE_METHODS as TRAINABLE_METHODS
from phc2d.workflows.inverse.generator_comparison.stage_configs import method_objective_bridge_config as _method_objective_bridge_config, method_train_config as _method_train_config, postrepair_checkpoint_eval_config as _postrepair_checkpoint_eval_config, postrepair_replay_config as _postrepair_replay_config, surrogate_ablation_rerank_config as _surrogate_ablation_rerank_config, surrogate_ablation_sample_config as _surrogate_ablation_sample_config, surrogate_objective_arm_config as _surrogate_objective_arm_config, surrogate_pilot_replay_config as _surrogate_pilot_replay_config, surrogate_config as _variant_surrogate_config
from phc2d.workflows.inverse.generator_comparison.replay import run_a2_replay as run_a2_replay
from phc2d.workflows.inverse.generator_comparison.run import run_a2_benchmark as run_a2_benchmark
from phc2d.workflows.inverse.generator_comparison.sampling import (
    _candidate_manifest_arrays as _candidate_manifest_arrays,
    run_a2_sample as run_a2_sample,
)
from phc2d.workflows.inverse.generator_comparison.statistics import (
    _holm_adjust as _holm_adjust,
    _sign_test_paired as _sign_test_paired,
    _spearman_permutation as _spearman_permutation,
)
from phc2d.workflows.inverse.generator_comparison.surrogate_preflight import (
    run_a2_surrogate_preflight as run_a2_surrogate_preflight,
)
from phc2d.workflows.inverse.generator_comparison.surrogate_promotion import (
    _promotion_choice as _promotion_choice,
    run_a2_surrogate_promote as run_a2_surrogate_promote,
)
from phc2d.workflows.inverse.generator_comparison.surrogate_replay import (
    run_a2_surrogate_pilot_replay as run_a2_surrogate_pilot_replay,
    run_a2_surrogate_smoke_replay as run_a2_surrogate_smoke_replay,
)
from phc2d.workflows.inverse.generator_comparison.surrogate_screen import (
    run_a2_surrogate_sample as run_a2_surrogate_sample,
    run_a2_surrogate_screen as run_a2_surrogate_screen,
)
from phc2d.workflows.inverse.generator_comparison.training import (
    _bridge_gate_failures as _bridge_gate_failures,
    run_a2_train as run_a2_train,
)

__all__ = [
    "EVIDENCE_STATUS",
    "METHODS",
    "run_a2_aggregate",
    "run_a2_benchmark",
    "run_a2_preflight",
    "run_a2_pilot_aggregate",
    "run_a2_postrepair_pilot_replay",
    "run_a2_postrepair_preflight",
    "run_a2_postrepair_promote",
    "run_a2_postrepair_screen",
    "run_a2_postrepair_select",
    "run_a2_postrepair_smoke_replay",
    "run_a2_replay",
    "run_a2_sample",
    "run_a2_surrogate_derive_formal",
    "run_a2_surrogate_derive_objective",
    "run_a2_surrogate_pilot_replay",
    "run_a2_surrogate_promote",
    "run_a2_surrogate_sample",
    "run_a2_surrogate_screen",
    "run_a2_surrogate_smoke_replay",
    "run_a2_train",
]
