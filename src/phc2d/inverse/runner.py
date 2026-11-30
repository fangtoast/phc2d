"""Compatibility exports for runner.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.inverse.generative.evaluation import run_inverse_eval
from phc2d.inverse.generative.filtering import filter_candidate_tensor as _filter_candidate_tensor
from phc2d.inverse.generative.generator_loading import (
    find_latest_generator_checkpoint as _find_latest_generator_checkpoint,
)
from phc2d.inverse.generative.objective_training import (
    latent_input_gradient_norm as _latent_input_gradient_norm,
    objective_training_candidates as _objective_training_candidates,
    run_inverse_objective_train,
    surrogate_predict_for_objective as _surrogate_predict_for_objective,
)
from phc2d.inverse.generative.reranking import run_inverse_rerank
from phc2d.inverse.generative.sampling import run_inverse_sample
from phc2d.inverse.generative.surrogate_ranking import (
    rank_candidates_on_device as _rank_candidates_on_device,
    surrogate_error_tensor as _surrogate_error_tensor,
)
from phc2d.inverse.generative.targets import load_targets as _load_targets
from phc2d.inverse.generative.training import run_inverse_train
from phc2d.inverse.generator_models import (
    _ConditionalGenerator,
    _DirectInverseGenerator,
    _MixtureConditionalGenerator,
    _generator_kind,
    _make_generator_network,
)
from phc2d.inverse.generator_runtime import (
    MockConditionalGenerator,
    MockConditionalGenerator as _MockConditionalGenerator,
    TrainedConditionalGenerator,
    TrainedConditionalGenerator as _TrainedConditionalGenerator,
)
from phc2d.inverse.surrogate_runtime import (
    ForwardFrozenSurrogate,
    ForwardFrozenSurrogate as _ForwardFrozenSurrogate,
    MockSurrogate,
    MockSurrogate as _MockSurrogate,
    QueryFrozenSurrogate,
    QueryFrozenSurrogate as _QueryFrozenSurrogate,
    build_surrogate as _build_surrogate,
    resolve_forward_surrogate_checkpoint,
    resolve_forward_surrogate_checkpoint as _resolve_forward_surrogate_checkpoint,
    resolve_query_surrogate_checkpoint,
    resolve_query_surrogate_checkpoint as _resolve_query_surrogate_checkpoint,
)

__all__ = [
    "run_inverse_train",
    "run_inverse_objective_train",
    "run_inverse_sample",
    "run_inverse_rerank",
    "run_inverse_eval",
]
